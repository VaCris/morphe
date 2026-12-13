"""Read-only section evidence and explicitly scoped candidate adaptations."""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

KINDS = {"page_text", "vendor_documentation", "screenshot_preview"}
CONTEXT = {"sector", "page_type", "intent", "section"}
FIELDS = {"id", "observed_on", "source_url", "discovery_url", "capture_url",
          "evidence_kind", "source_context", "targets", "observation", "principle",
          "contraindications", "checks", "limits", "status"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def https(value):
    if not nonempty(value):
        return False
    url = urlsplit(value)
    return url.scheme == "https" and bool(url.hostname) and not url.username and not url.password


def context_valid(value):
    return isinstance(value, dict) and set(value) == CONTEXT and all(nonempty(v) for v in value.values())


def load_notes(path):
    rows, seen = [], set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or set(row) != FIELDS:
                raise ValueError("invalid record fields")
            if not nonempty(row["id"]) or not re.fullmatch(r"SEC-\d{3,}", row["id"]) or row["id"] in seen:
                raise ValueError("invalid or duplicate ID")
            if row["status"] != "candidate" or row["evidence_kind"] not in KINDS:
                raise ValueError("invalid status or evidence kind")
            date.fromisoformat(row["observed_on"])
            if not https(row["source_url"]) or any(row[k] is not None and not https(row[k]) for k in ("discovery_url", "capture_url")):
                raise ValueError("invalid evidence URL")
            if row["evidence_kind"] == "screenshot_preview":
                if not row["discovery_url"] or not row["capture_url"]:
                    raise ValueError("preview requires discovery and capture provenance")
            elif row["capture_url"] is not None:
                raise ValueError("text or documentation cannot claim a capture")
            if not context_valid(row["source_context"]):
                raise ValueError("invalid source context")
            if not isinstance(row["targets"], list) or not row["targets"] or not all(context_valid(t) for t in row["targets"]):
                raise ValueError("explicit target contexts required")
            if len({tuple(sorted(t.items())) for t in row["targets"]}) != len(row["targets"]):
                raise ValueError("duplicate target context")
            for key in ("observation", "principle", "limits"):
                if not nonempty(row[key]):
                    raise ValueError("missing " + key)
            for key in ("contraindications", "checks"):
                if not isinstance(row[key], list) or not row[key] or not all(nonempty(v) for v in row[key]):
                    raise ValueError("missing " + key)
            seen.add(row["id"])
            rows.append(row)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"section evidence line {number}: {exc}") from exc
    return sorted(rows, key=lambda row: row["id"])


def select_notes(rows, sector, page_type, intent, sections):
    result = {}
    for section in dict.fromkeys(sections):
        target = dict(sector=sector, page_type=page_type, intent=intent, section=section)
        result[section] = [dict(row, match="same_context" if row["source_context"] == target else "explicit_candidate_transfer")
                           for row in rows if target in row["targets"]]
    return result
