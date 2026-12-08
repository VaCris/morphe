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
            if row.get("reference_kind", "public-page") not in ("public-page", "documented-interface"):
                raise ValueError("invalid reference_kind")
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


VISUAL_TAGS = {
    "viewport": ("wide", "narrow", "unknown"),
    "opening_pattern": ("editorial-fragmented", "immersive-overlay", "functional-split", "functional-stacked", "compact-text", "none"),
    "image_role": ("narrative", "atmosphere", "product-evidence", "product-comparison", "none"),
    "content_density": ("sparse", "mixed", "dense"),
    "cta_prominence": ("opening", "later", "not-visible"),
    "layout_rhythm": ("editorial-sequence", "alternating-media-text", "stacked-modules", "mixed-modules", "comparison-grid", "data-panels", "data-table"),
    "task_priority": ("brand-and-booking", "evaluate-and-demo", "task-first", "browse-and-compare", "evaluate-work", "evaluate-product", "evaluate-services"),
    "brand_expression": ("restrained", "expressive"),
}

VISUAL_TEXT = (
    "id", "type", "scope", "status", "observed_on", "source_reference_id",
    "evidence", "observation", "inference", "adaptation", "contraindications", "limits",
)


def load_visual_records(path, references):
    parents = {row["id"]: row for row in references}
    seen = set(parents)
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            for key in VISUAL_TEXT:
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f"missing or invalid {key}")
            if row["scope"] != "public" or row["type"] != "visual_observation":
                raise ValueError("expected a public visual observation")
            if row["status"] != "observed" or row["evidence"] not in ("screenshot", "screenshot_preview"):
                raise ValueError("unsupported status or evidence type")
            date.fromisoformat(row["observed_on"])
            for key, choices in VISUAL_TAGS.items():
                if row.get(key) not in choices:
                    raise ValueError(f"missing or invalid {key}")
            dimensions = row.get("capture_dimensions")
            if row["evidence"] == "screenshot_preview":
                if row["viewport"] != "unknown" or "capture_dimensions" not in row or dimensions is not None:
                    raise ValueError("preview must not claim viewport or original dimensions")
                source = row.get("capture_source_url")
                if not isinstance(source, str):
                    raise ValueError("preview requires capture_source_url")
                url = urlsplit(source)
                if url.scheme != "https" or not url.hostname or url.username or url.password:
                    raise ValueError("invalid capture_source_url")
            elif row["viewport"] == "unknown" or not isinstance(dimensions, list) or len(dimensions) != 2 or not all(
                type(value) is int and value > 0 for value in dimensions
            ):
                raise ValueError("invalid capture_dimensions or screenshot viewport")
            intents = row.get("intents")
            if not isinstance(intents, list) or not intents or not all(
                isinstance(item, str) and item.strip() for item in intents
            ):
                raise ValueError("missing or invalid intents")
            parent = parents.get(row["source_reference_id"])
            if parent is None:
                raise ValueError("unknown source_reference_id")
            if row["id"] in seen:
                raise ValueError("duplicate id")
            seen.add(row["id"])
            records.append({**row, **{key: parent[key] for key in ("sector", "page_type", "source_url")},
                            "reference_kind": parent.get("reference_kind", "public-page")})
        except ValueError as exc:
            raise ValueError(f"visual line {number}: {exc}") from exc
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path(__file__).with_name("references.jsonl"))
    parser.add_argument("--sector", required=True)
    parser.add_argument("--page-type")
    parser.add_argument("--intent")
    parser.add_argument("--visual", action="store_true")
    parser.add_argument("--visual-catalog", type=Path)
    for key, choices in VISUAL_TAGS.items():
        parser.add_argument("--" + key.replace("_", "-"), choices=choices)
    args = parser.parse_args()
    visual_filters = {key: getattr(args, key) for key in VISUAL_TAGS if getattr(args, key) is not None}
    if not args.visual and (visual_filters or args.visual_catalog is not None):
        parser.error("visual filters require --visual")
    try:
        records = load_records(args.catalog)
        if args.visual:
            path = args.visual_catalog or args.catalog.with_name("visual-observations.jsonl")
            records = load_visual_records(path, records)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    matches = [row for row in records if row["sector"] == args.sector
               and (args.page_type is None or row["page_type"] == args.page_type)
               and (args.intent is None or args.intent in row["intents"])
               and all(row.get(key) == value for key, value in visual_filters.items())]
    print(json.dumps(matches, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
