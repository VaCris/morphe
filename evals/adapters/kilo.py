"""Offline Kilo JSONL adapter (observed in Kilo 7.4.16)."""
import argparse
import json
from pathlib import Path

from evals.adapters.opencode import normalize as normalize_opencode


def normalize(lines, exit_code):
    """Deduplicate identical known parts by session, message, kind and part ID.

    Ignore envelope timestamps when identifying retransmissions. Conflicting
    versions of the same part are unsupported and fail closed: a streaming
    update is not necessarily an identical retransmission.
    """
    seen = {}
    retained = []
    duplicates = 0
    conflicts = 0
    raw_count = 0
    for line in lines:
        if not line.strip():
            continue
        raw_count += 1
        try:
            event = json.loads(line)
        except (ValueError, TypeError):
            retained.append(line)
            continue
        if isinstance(event, dict) and event.get("type") in (
            "step_start", "step_finish", "text", "tool_use"
        ):
            part = event.get("part")
            if isinstance(part, dict):
                key = (event.get("sessionID"), part.get("messageID"),
                       event["type"], part.get("id"))
                if all(isinstance(value, str) and value for value in key):
                    canonical = json.dumps(part, sort_keys=True, ensure_ascii=False)
                    if key in seen:
                        if seen[key] == canonical:
                            duplicates += 1
                        else:
                            conflicts += 1
                        continue
                    seen[key] = canonical
        retained.append(line)

    result = normalize_opencode(retained, exit_code)
    result.update(runtime="kilo", raw_event_count=raw_count,
                  duplicate_event_count=duplicates, conflicting_event_count=conflicts)
    if conflicts:
        result["problems"].append("conflicting payloads for a Kilo part ID")
        result["status"] = "failed"
    return result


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
