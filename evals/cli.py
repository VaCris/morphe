"""MORPHÉ evaluation CLI: offline plans and explicitly authorized smoke runs."""
import argparse
import json
from pathlib import Path
from evals.diagnostics import provider_failure

from evals.runner import MODEL, execute, plan
from evals.scenarios import PROMPTS


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List synthetic scenarios")
    diagnose = sub.add_parser("diagnose", help="Inspect existing private runtime log without model calls")
    diagnose.add_argument("directory", type=Path)
    run = sub.add_parser("run", help="Plan an evaluation; no model calls by default")
    run.add_argument("--runtime", choices=["opencode"], default="opencode")
    run.add_argument("--model", default=MODEL)
    run.add_argument("--scenario", required=True, choices=PROMPTS)
    run.add_argument("--repetitions", type=int, default=1)
    run.add_argument("--timeout", type=int, default=120)
    mode = run.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Print plan without calls (default)")
    mode.add_argument("--execute", action="store_true", help="Run one isolated-config smoke test")
    args = parser.parse_args(argv)
    if args.command == "list":
        print("\n".join(PROMPTS))
        return 0
    if args.command == "diagnose":
        if not args.directory.is_dir():
            parser.error("Evidence directory not found")
        print(json.dumps({"failure_code": provider_failure(args.directory), "calls": 0}, indent=2))
        return 0
    try:
        spec = plan(args.runtime, args.model, args.scenario, args.repetitions, args.timeout)
        if not args.execute:
            print(json.dumps({**spec, "status": "planned", "calls": 0,
                              "execution_allowed": args.scenario == "SMOKE" and args.repetitions == 1},
                             indent=2, ensure_ascii=False))
            return 0
        root, result = execute(spec)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps({"evidence_directory": str(root), "status": result["status"],
                      "pilot_passed": result["pilot_passed"], "usage": result["usage"],
                      "failure_code": result["failure_code"],
                      "reported_cost": result["reported_cost"], "warnings": result["pilot_warnings"],
                      "isolation_verified": False}, indent=2))
    return 0 if result["pilot_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
