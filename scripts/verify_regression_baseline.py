"""Fail closed when a regression suite loses coverage or skips a required test."""

import argparse
import json
import re
from pathlib import Path

BASELINE = Path(__file__).resolve().parents[1] / "docs/baselines/beta.2-regression.json"


def one(pattern, log):
    matches = re.findall(pattern, log, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one summary matching {pattern!r}")
    return matches[0]


def verify(spec, log):
    minimum = spec["minimum"]
    if spec["format"] == "unittest":
        total = int(one(r"^Ran (\d+) tests? in [\d.]+s\s*$", log))
        skipped = one(r"^OK(?: \(skipped=(\d+)\))?\s*$", log)
        actual_skips = re.findall(r"^(.+?) \.\.\. skipped .+$", log, re.MULTILINE)
        expected = spec.get("skips", [])
        if int(skipped or 0) != len(expected) or sorted(actual_skips) != sorted(expected):
            raise ValueError("Unexpected missing, additional or substituted skips")
        passed = set(re.findall(r"^(.+?) \.\.\. ok\s*$", log, re.MULTILINE))
        missing = set(spec.get("required_passes", [])) - passed
        if missing:
            raise ValueError(f"Required opt-in passes missing: {sorted(missing)}")
        if re.search(r"^FAILED\b", log, re.MULTILINE):
            raise ValueError("Failed unittest summary")
    elif spec["format"] == "node":
        counts = {key: int(one(rf"^# {key} (\d+)\s*$", log))
                  for key in ("tests", "pass", "fail", "cancelled", "skipped", "todo")}
        total = counts["tests"]
        if counts["pass"] != total or any(counts[k] for k in ("fail", "cancelled", "skipped", "todo")):
            raise ValueError("Node suite had failures, cancellations, skips or TODOs")
    else:
        raise ValueError("Unsupported suite format")
    if total < minimum:
        raise ValueError(f"Coverage floor violated: {total} < {minimum}")
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite")
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(BASELINE.read_text(encoding="utf-8"))["suites"][args.suite]
        total = verify(spec, args.log.read_text(encoding="utf-8"))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"FAIL {args.suite}: {exc}\n")
    print(f"PASS {args.suite}: {total} tests (minimum {spec['minimum']})")


if __name__ == "__main__":
    main()
