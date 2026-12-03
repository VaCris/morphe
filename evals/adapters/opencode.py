"""Offline normalizer for OpenCode JSONL events (observed in 1.19.6)."""
import argparse
import json
import math
from pathlib import Path

TOKEN_PATHS = {
    "total": ("total",),
    "input": ("input",),
    "output": ("output",),
    "reasoning": ("reasoning",),
    "cache_read": ("cache", "read"),
    "cache_write": ("cache", "write"),
}


def token_value(part, path):
    value = part.get("tokens")
    for key in path:
        if not isinstance(value, dict):
            return None
        value = value.get(key)
    return value if type(value) is int and value >= 0 else None


def normalize(lines, exit_code):
    """Summarize one run. Missing metrics stay null; success is transport only."""
    sessions, problems, fragments, finishes = set(), [], [], []
    event_count = starts = open_steps = tool_events = 0
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except (ValueError, TypeError):
            problems.append(f"invalid JSON at line {number}")
            continue
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            problems.append(f"invalid event at line {number}")
            continue
        event_count += 1
        kind = event["type"]
        session = event.get("sessionID")
        if isinstance(session, str) and session:
            sessions.add(session)
        else:
            problems.append(f"missing session ID at line {number}")
        if kind == "error":
            problems.append(f"runtime error at line {number}")
        if kind not in ("step_start", "step_finish", "text", "tool_use"):
            continue
        part = event.get("part")
        if not isinstance(part, dict):
            problems.append(f"invalid part at line {number}")
            continue
        if kind == "step_start":
            starts += 1
            open_steps += 1
            if open_steps > 1:
                problems.append(f"overlapping step at line {number}")
        elif kind == "step_finish":
            if open_steps != 1:
                problems.append(f"unmatched finish at line {number}")
            else:
                open_steps -= 1
            finishes.append(part)
        elif kind == "text":
            if not isinstance(part.get("text"), str):
                problems.append(f"invalid text at line {number}")
            else:
                fragments.append(part["text"])
        elif kind == "tool_use":
            tool_events += 1

    if len(sessions) != 1:
        problems.append("expected exactly one session")
    if not starts or not finishes or open_steps != 0 or starts != len(finishes):
        problems.append("incomplete step lifecycle")
    reason = finishes[-1].get("reason") if finishes else None
    if reason != "stop":
        problems.append("missing normal stop")
    response = "".join(fragments)
    if not response.strip():
        problems.append("missing response text")
    if exit_code != 0:
        problems.append("nonzero process exit")
    usage = {}
    for name, path in TOKEN_PATHS.items():
        values = [token_value(part, path) for part in finishes]
        usage[name] = sum(values) if values and all(v is not None for v in values) else None
    costs = [part.get("cost") for part in finishes]
    cost = math.fsum(costs) if costs and all(
        type(v) in (int, float) and math.isfinite(v) and v >= 0 for v in costs
    ) else None
    return {
        "runtime": "opencode",
        "status": "success" if not problems else "failed",
        "exit_code": exit_code,
        "response": response,
        "finish_reason": reason,
        "event_count": event_count,
        "step_count": len(finishes),
        "tool_event_count": tool_events,
        "usage": usage,
        "reported_cost": cost,
        "problems": problems,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args()
    with args.events.open(encoding="utf-8") as stream:
        result = normalize(stream, args.exit_code)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
