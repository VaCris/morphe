"""ATLAS discovery routing: deterministic leads, never observed evidence."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
LEGACY_TOPICS = (
    "sector", "product-page", "hero", "navigation", "editorial", "menu",
    "gallery", "forms", "footer", "typography", "motion", "catalog",
    "dashboard", "table", "component", "error", "pricing", "cta",
    "background", "identity", "flow", "loading", "creative-coding",
)
TOPICS = LEGACY_TOPICS + (
    "moodboard", "templates", "design-system", "motion-editor", "microinteraction",
    "fonts", "store-assets", "dark-mode", "minimalism", "alternative-web",
    "agency-portfolio", "app-prototyping",
)
CATEGORIES = (
    "inspiration-moodboards", "templates-sections", "ux-product", "motion",
    "ui-components", "typography", "product-assets",
)
SECTION_TOPICS = frozenset(("hero", "navigation", "editorial", "menu", "gallery",
                            "forms", "footer", "typography", "motion", "catalog",
                            "dashboard", "table"))
# Only explicit marketing/portfolio/catalog landing contexts receive sector galleries.
SECTOR_PAGES = frozenset(("marketing-homepage", "portfolio-homepage", "portfolio-index",
                          "catalog-homepage", "product-listing"))
PRODUCT_PAGES = frozenset(("product-feature", "operations-dashboard", "operations-table",
                           "checkout", "onboarding", "settings", "product-detail"))
FIELDS = frozenset(("id", "name", "url", "category", "consult_for", "discovery_status",
                    "registry_revision", "registry_path", "topics"))

def canonical_url(url):
    parts = urlsplit(url)
    host = parts.hostname.lower().removeprefix("www.")
    port = parts.port
    return (host, None if port in (None, 443) else port,
            parts.path.rstrip("/") or "/", parts.query)


def load_sources(path):
    records, ids, urls, ranks = [], set(), set(), set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict) or set(row) not in (FIELDS, FIELDS | {"primary_category"}):
                raise ValueError("invalid source fields")
            for key in FIELDS - {"topics"}:
                if not isinstance(row[key], str) or not row[key].strip():
                    raise ValueError("missing or invalid " + key)
            if not re.fullmatch(r"SRC-\d{3,}", row["id"]):
                raise ValueError("invalid source ID")
            if not re.fullmatch(r"[a-f0-9]{40}", row["registry_revision"]):
                raise ValueError("invalid registry revision")
            url = urlsplit(row["url"])
            if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
                raise ValueError("expected public HTTPS URL")
            if "primary_category" in row and row["primary_category"] not in CATEGORIES:
                raise ValueError("unknown primary category")
            canonical = canonical_url(row["url"])
            if row["id"] in ids or canonical in urls:
                raise ValueError("duplicate source ID or URL")
            topics = row["topics"]
            if not isinstance(topics, dict) or not topics:
                raise ValueError("source has no discovery topics")
            for topic, rank in topics.items():
                if topic not in TOPICS or type(rank) is not int or rank < 1:
                    raise ValueError("invalid topic or priority")
                if (topic, rank) in ranks:
                    raise ValueError("duplicate topic priority")
                ranks.add((topic, rank))
            ids.add(row["id"])
            urls.add(canonical)
            records.append(row)
        except ValueError as exc:
            raise ValueError(f"source line {number}: {exc}") from exc
    categorized = [r for r in records if "primary_category" in r]
    if categorized and len(categorized) != len(records):
        raise ValueError("mixed legacy and categorized source records")
    required = TOPICS if categorized else LEGACY_TOPICS
    if not records or not set(required) <= set(topic for topic, _ in ranks):
        raise ValueError("source registry lacks required discovery topics")
    return sorted(records, key=lambda r: r["id"])

def lead(record):
    return {**{k: record[k] for k in ("id", "name", "url", "category", "consult_for",
                     "discovery_status", "registry_revision", "registry_path")},
            "primary_category": record.get("primary_category"),
            "status": "discovery_lead"}


def category_leads(records, category):
    if category not in CATEGORIES:
        raise ValueError("unknown discovery category")
    return [lead(r) for r in sorted(records, key=lambda r: r["id"])
            if r.get("primary_category") == category]


def leads(records, topic):
    if topic not in TOPICS:
        raise ValueError("unknown discovery topic")
    return [
        {**lead(r), "priority": r["topics"][topic]}
        for r in sorted((r for r in records if topic in r["topics"]),
                        key=lambda r: (r["topics"][topic], r["id"]))
    ]

def route(records, sector, page_type, intent, sections=(), topics=(), categories=()):
    if any(not isinstance(v, str) or not v.strip() for v in (sector, page_type, intent)):
        raise ValueError("sector, page type and intent required")
    sections = tuple(dict.fromkeys(sections))
    topics = tuple(dict.fromkeys(topics))
    categories = tuple(dict.fromkeys(categories))
    if any(c not in CATEGORIES for c in categories):
        raise ValueError("unknown discovery category")
    if any(s not in SECTION_TOPICS for s in sections) or any(t not in TOPICS for t in topics):
        raise ValueError("unknown section or discovery topic")
    if page_type in SECTOR_PAGES:
        page_topic = "sector"
    elif page_type in PRODUCT_PAGES:
        page_topic = "product-page"
    else:
        page_topic = None
    def group(topic):
        return {"topic": topic, "status": "discovery_leads_only",
                "sources": leads(records, topic)}
    return {
        "schema": "morphe.atlas.discovery/1",
        "query": {"sector": sector, "page_type": page_type, "intent": intent},
        "source_count": len(records),
        "registry_revisions": sorted({r["registry_revision"] for r in records}),
        "categories": {c: {"category": c, "status": "discovery_leads_only",
                           "sources": category_leads(records, c)} for c in categories},
        "whole_page": group(page_topic) if page_topic else
            {"status": "unclassified_page_type", "sources": []},
        "sections": {s: group(s) for s in sections},
        "topics": {t: group(t) for t in topics},
        "research_instruction": "Use the actual sector, task and state as search criteria; inspect a small relevant subset and direct first-party examples. No lead is an inspected example.",
        "limits": [
            "Priorities are editorial discovery order, not quality scores or verified availability.",
            "Sector filtering occurs during research; registry entries do not prove individual sector coverage.",
            "Implementation libraries and community concepts are not evidence of shipped behavior.",
            "No browsing, MCP invocation, external writes or automatic knowledge promotion."
        ],
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=ROOT / "sources.jsonl")
    for name in ("sector", "page-type", "intent"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--section", action="append", default=[], choices=sorted(SECTION_TOPICS))
    parser.add_argument("--topic", action="append", default=[], choices=TOPICS)
    parser.add_argument("--category", action="append", default=[], choices=CATEGORIES)
    args = parser.parse_args()
    try:
        data = route(load_sources(args.registry), args.sector, args.page_type, args.intent,
                     args.section, args.topic, args.category)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
