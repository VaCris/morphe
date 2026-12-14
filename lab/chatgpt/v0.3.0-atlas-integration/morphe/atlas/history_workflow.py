#!/usr/bin/env python3
"""Experimental local prepare/register/gate orchestration. No network or publication."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENGINE = ROOT / "history" / "MORPHE-EXPERIMENT-STORE.py"
BRIDGE = ROOT / "history" / "MORPHE-ATLAS-HISTORY.py"


def bridge_module():
    spec = importlib.util.spec_from_file_location("morphe_history_bridge", BRIDGE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", default="~/.local/share/morphe/experiment-store-v1")
    commands = parser.add_subparsers(dest="command", required=True)
    pre = commands.add_parser("prepare")
    delivery = commands.add_parser("deliver")
    for command in (pre, delivery):
        command.add_argument("--experiment", required=True)
        command.add_argument("--revision", required=True)
    pre.add_argument("--related", action="append", default=[])
    pre.add_argument("packet_args", nargs=argparse.REMAINDER)
    for role in ("prototype", "evidence", "research", "desktop", "mobile"):
        delivery.add_argument("--" + role, required=True, type=Path)
    delivery.add_argument("--extra", action="append", default=[], type=Path)
    args = parser.parse_args()
    try:
        bridge = bridge_module()
        store = bridge.load_store(ENGINE, args.store)
        if args.command == "prepare":
            flags = args.packet_args
            if not flags or flags[0] != "--":
                raise ValueError("ATLAS packet arguments must follow --")
            packet = subprocess.run(
                [sys.executable, "-B", str(ROOT / "packet.py"), *flags[1:]],
                check=True, capture_output=True,
            ).stdout
            with store.locked():
                context = bridge.prepare(store, packet, args.experiment, args.revision, args.related)
            sys.stdout.buffer.write(bridge.encode(context))
        else:
            with store.locked():
                # Reject stale or invalid context before registering an immutable revision.
                raw = args.research.read_bytes()
                context = json.loads(raw)
                related = [h["experiment"] for h in context["history"] if h["relationship"] == "explicit_analogy"]
                current = bridge.prepare(store, bridge.encode(context["atlas_packet"]),
                                         args.experiment, args.revision, related)
                if context != current:
                    raise ValueError("history context stale or invalid; prepare again before registration")
                evidence = json.loads(args.evidence.read_bytes())
                if evidence.get("history_context_sha256") != hashlib.sha256(raw).hexdigest():
                    raise ValueError("evidence does not bind the history context")
                store.register(args)
                result = bridge.gate(store, args.experiment, args.revision)
                if result["prototype_sha256"] != hashlib.sha256(args.prototype.read_bytes()).hexdigest():
                    raise ValueError("working prototype differs from the archived candidate")
                print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError, AssertionError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
