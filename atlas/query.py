"""Read-only exact-match retrieval of public ATLAS observations."""
import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


REQUIRED_TEXT = (
    "id", "type", "observed_on", "scope", "status", "sector", "page_type",
    "source_url", "evidence", "observation", "adaptation", "limits",
)


def load_records(path):
    records = []
    seen = set()
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            for key in REQUIRED_TEXT:
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f"missing or invalid {key}")
            if row["scope"] != "public" or row["type"] != "reference":
                raise ValueError("expected a public reference")
            if row["status"] != "observed" or row["evidence"] != "text_extract":
                raise ValueError("unsupported status or evidence type")
            date.fromisoformat(row["observed_on"])
            url = urlsplit(row["source_url"])
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError("expected a public HTTPS source URL")
            intents = row.get("intents")
            if not isinstance(intents, list) or not intents or not all(
                isinstance(item, str) and item.strip() for item in intents
            ):
                raise ValueError("missing or invalid intents")
            if row["id"] in seen:
                raise ValueError("duplicate id")
            seen.add(row["id"])
            records.append(row)
        except ValueError as exc:
            raise ValueError(f"line {number}: {exc}") from exc
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path(__file__).with_name("references.jsonl"))
    parser.add_argument("--sector", required=True)
    parser.add_argument("--page-type")
    parser.add_argument("--intent")
    args = parser.parse_args()
    try:
        records = load_records(args.catalog)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    matches = [row for row in records if row["sector"] == args.sector
               and (args.page_type is None or row["page_type"] == args.page_type)
               and (args.intent is None or args.intent in row["intents"])]
    print(json.dumps(matches, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
