"""Compare visually grounded alternatives without ranking or promoting them."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

CONTEXT = {"sector", "page_type", "intent", "section"}
FIELDS = {"id", "status", "contexts", "question", "alternatives", "checks", "limits"}
OPTION = {"evidence_id", "mechanism", "use_when", "avoid_when"}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def strings(value):
    return isinstance(value, list) and bool(value) and all(text(v) for v in value)


def valid_context(value):
    return isinstance(value, dict) and set(value) == CONTEXT and all(text(v) for v in value.values())


def host(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("invalid visual source URL")
    return parsed.hostname.lower().removeprefix("www.")


def load_comparisons(path, patterns, notes):
    index = {r["id"]: r for r in [*patterns, *notes]}
    if len(index) != len(patterns) + len(notes):
        raise ValueError("duplicate evidence ID")
    rows, seen = [], set(index)
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or set(row) != FIELDS:
                raise ValueError("invalid comparison fields")
            identifier = row["id"]
            if not text(identifier) or not re.fullmatch(r"CMP-\d{3,}", identifier) or identifier in seen:
                raise ValueError("invalid or duplicate comparison ID")
            if row["status"] != "candidate" or not text(row["question"]) or not text(row["limits"]) or not strings(row["checks"]):
                raise ValueError("candidate status, question, limits and checks required")
            contexts = row["contexts"]
            if not isinstance(contexts, list) or not contexts or not all(valid_context(c) for c in contexts):
                raise ValueError("explicit comparison contexts required")
            if len({tuple(sorted(c.items())) for c in contexts}) != len(contexts) or len({c["section"] for c in contexts}) != 1:
                raise ValueError("duplicate or mixed-section contexts")
            options = row["alternatives"]
            if not isinstance(options, list) or len(options) < 2:
                raise ValueError("at least two alternatives required")
            used_ids, used_hosts = set(), set()
            for option in options:
                if not isinstance(option, dict) or set(option) != OPTION or not all(text(v) for v in option.values()):
                    raise ValueError("invalid alternative")
                eid = option["evidence_id"]
                if eid in used_ids or eid not in index:
                    raise ValueError("duplicate or unknown evidence ID")
                evidence = index[eid]
                if eid.startswith("PAT-"):
                    if not all(c["sector"] == evidence["sector"] and c["page_type"] == evidence["page_type"] and c["section"] == evidence["section"] and c["intent"] in evidence["intents"] for c in contexts):
                        raise ValueError("pattern context mismatch")
                    visuals = evidence["evidence"]
                    if not visuals or not all(v.get("evidence") in ("screenshot", "screenshot_preview") for v in visuals):
                        raise ValueError("visual evidence required")
                    hosts = {host(v["source_url"]) for v in visuals}
                elif eid.startswith("SEC-"):
                    if evidence["evidence_kind"] != "screenshot_preview" or not evidence["capture_url"] or not evidence["discovery_url"]:
                        raise ValueError("visual section evidence required")
                    if not all(c in evidence["targets"] for c in contexts):
                        raise ValueError("section transfer not authorized by target context")
                    hosts = {host(evidence["source_url"])}
                else:
                    raise ValueError("unsupported comparison evidence")
                if used_hosts & hosts:
                    raise ValueError("alternatives must reference distinct source hosts")
                used_ids.add(eid)
                used_hosts.update(hosts)
            seen.add(identifier)
            rows.append(row)
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"comparison line {number}: {exc}") from exc
    return sorted(rows, key=lambda r: r["id"])


def select_comparisons(rows, sector, page_type, intent, sections):
    return {section: [r for r in rows if dict(sector=sector, page_type=page_type, intent=intent, section=section) in r["contexts"]]
            for section in dict.fromkeys(sections)}
