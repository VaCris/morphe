"""Explicit, project-scoped private ATLAS feedback. No public catalog writes."""
import argparse
import json
import os
import stat
import sys
import tempfile
from datetime import date
from pathlib import Path

from patterns import SECTIONS

FIELDS = {"id", "project_key", "recorded_on", "sector", "page_type", "intent",
          "section", "kind", "status", "observation", "proposal", "evidence", "limits"}
STATES = {"candidate", "observed", "rejected"}
KINDS = {"principle", "antipattern", "preference"}

def validate(row, project_key):
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError("record must contain exactly the template fields")
    for key in FIELDS - {"evidence"}:
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError("missing or invalid " + key)
    if row["project_key"] != project_key:
        raise ValueError("mixed-project or mismatched project key")
    date.fromisoformat(row["recorded_on"])
    if row["status"] not in STATES or row["kind"] not in KINDS or row["section"] not in SECTIONS:
        raise ValueError("invalid status, kind or section")
    if (not isinstance(row["evidence"], list) or not row["evidence"] or
        not all(isinstance(x, str) and x.strip() for x in row["evidence"])):
        raise ValueError("evidence must be a nonempty list of traceable references")
    return row

def private_path(path):
    raw = Path(path).expanduser()
    if not raw.is_absolute() or raw.is_symlink():
        raise ValueError("use an absolute, non-symlink ledger path")
    path = raw.resolve()
    parent = path.parent
    if not parent.is_dir() or path.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("ledger must be outside the skill directory in an existing private directory")
    if any((p / ".git").exists() for p in (parent, *parent.parents)):
        raise ValueError("ledger must be outside Git checkouts")
    if os.name != "posix":
        raise ValueError("private permission checks currently require POSIX; export a draft instead")
    if parent.stat().st_uid != os.getuid() or parent.stat().st_mode & 0o077:
        raise ValueError("ledger directory must be owned by the user and private (0700)")
    if path.exists():
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("ledger must be a user-owned private regular file (0600)")
    return path

def load(path, project_key):
    path = private_path(path)
    if not path.exists():
        raise ValueError("ledger not found")
    rows, seen = [], set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = validate(json.loads(line), project_key)
            if row["id"] in seen:
                raise ValueError("duplicate record id")
            seen.add(row["id"])
            rows.append(row)
        except ValueError as exc:
            raise ValueError(f"ledger line {number}: {exc}") from exc
    return rows

def select(rows, sector, page_type, intent, sections):
    return [r for r in rows if (r["sector"], r["page_type"], r["intent"]) ==
            (sector, page_type, intent) and r["section"] in sections]

def record(path, project_key, row):
    row = validate(row, project_key)
    path = private_path(path)
    lock = path.with_name(path.name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    temp = None
    try:
        rows = load(path, project_key) if path.exists() else []
        if any(r["id"] == row["id"] for r in rows):
            raise ValueError("duplicate record id")
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".atlas-", delete=False) as handle:
            temp = Path(handle.name)
            os.chmod(temp, 0o600)
            for item in [*rows, row]:
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        temp = None
        return {"status": "recorded", "id": row["id"], "count": len(rows) + 1,
                "promotion": "none"}
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)

def template():
    return dict(id="", project_key="", recorded_on="", sector="", page_type="", intent="",
                section="", kind="principle", status="candidate", observation="", proposal="",
                evidence=[], limits="")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("template")
    for name in ("validate", "record"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--project-key", required=True)
        if name == "record":
            cmd.add_argument("--ledger", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "template":
            result = template()
        else:
            row = validate(json.load(sys.stdin), args.project_key)
            result = record(args.ledger, args.project_key, row) if args.command == "record" else {"status": "valid_draft", "id": row["id"], "promotion": "none"}
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
