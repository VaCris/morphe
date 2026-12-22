"""ATLAS discovery routing: deterministic leads, never observed evidence."""
import argparse
import json
import re
import unicodedata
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


# Exact normalized aliases only: no substring search, embeddings or inferred
# source-level sector claims. Priorities remain editorial and reviewable.
INTENT_TOPICS = {
    "reserve": ("forms", "flow"),
    "booking": ("forms", "flow"),
    "reservar": ("forms", "flow"),
    "reserva": ("forms", "flow"),
    "contact": ("forms", "cta"),
    "contacto": ("forms", "cta"),
    "sign up": ("forms", "flow"),
    "registro": ("forms", "flow"),
    "checkout": ("flow", "forms"),
    "browse projects": ("gallery", "editorial"),
    "explorar proyectos": ("gallery", "editorial"),
    "evaluate studio": ("gallery", "editorial"),
    "browse products": ("catalog", "gallery"),
    "compare products": ("catalog", "table"),
    "comparar productos": ("catalog", "table"),
    "review records": ("table", "dashboard"),
    "compare records": ("table", "dashboard"),
    "review orders": ("table", "dashboard"),
    "compare locations": ("dashboard", "table"),
    "monitor health": ("dashboard", "table"),
    "investigate trends": ("dashboard", "table"),
    "reporting": ("dashboard", "table"),
    "revisar registros": ("table", "dashboard"),
    "comparar registros": ("table", "dashboard"),
    "microinteracciones": ("microinteraction",),
    "microinteractions": ("microinteraction",),
    "modo oscuro": ("dark-mode",),
    "minimalismo": ("minimalism",),
    "fuentes": ("fonts",),
    "tipografia": ("typography",),
    "capturas de app store": ("store-assets",),
    "app store screenshots": ("store-assets",),
    "prototipado de apps": ("app-prototyping",),
    "sistema de diseno": ("design-system",),
    "editor de animacion": ("motion-editor",),
    "recuperar error": ("error",),
    "not found": ("error",),
}
# These are topic suggestions for known sector/page combinations, not
# observations that any lead covers a sector. Never use them on unknown pages.
SECTOR_PAGE_HINTS = {
    ("hospitality", "marketing-homepage"): ("menu", "gallery"),
    ("interior design", "portfolio-homepage"): ("gallery", "editorial"),
    ("creative services", "portfolio-homepage"): ("gallery", "editorial"),
    ("creative services", "portfolio-index"): ("gallery", "editorial"),
    ("furniture", "catalog-homepage"): ("catalog", "gallery"),
    ("furniture", "product-listing"): ("catalog", "gallery"),
    ("infrastructure monitoring", "operations-dashboard"): ("dashboard", "table"),
    ("commerce operations", "operations-table"): ("table", "dashboard"),
}
RECOMMENDED_LIMIT = 6


def context_key(value):
    normalized = unicodedata.normalize("NFKD", value.casefold())
    return " ".join(re.findall(r"[a-z0-9]+", "".join(
        char for char in normalized if not unicodedata.combining(char))))


def intent_topics(intent):
    key = context_key(intent)
    if key in INTENT_TOPICS:
        return INTENT_TOPICS[key]
    return tuple(topic for topic in TOPICS if context_key(topic) == key)


def research_queue(records, sector, page_type, intent, page_topic, sections, topics, categories):
    """One candidate per validated source ID; retain every matching route."""
    task_topics = intent_topics(intent)
    sector_topics = SECTOR_PAGE_HINTS.get((context_key(sector), page_type), ())
    # Order within a tier is editorial priority, then requested topic order.
    signals = (
        ("explicit_topic", topics),
        ("intent_topic", task_topics),
        ("section", sections),
        ("sector_hint", sector_topics),
        ("whole_page", (page_topic,) if page_topic else ()),
    )
    candidates = []
    legacy_occurrences = legacy_unique = 0
    for row in records:
        matches = []
        best = {}
        for kind, keys in signals:
            for index, topic in enumerate(keys):
                if topic in row["topics"]:
                    priority = row["topics"][topic]
                    matches.append({"kind": kind, "key": topic, "priority": priority})
                    best[kind] = min(best.get(kind, (priority, index)), (priority, index))
        category = row.get("primary_category")
        category_index = categories.index(category) if category in categories else None
        if category_index is not None:
            matches.append({"kind": "category", "key": category})
        old = sum(m["kind"] in ("explicit_topic", "section", "whole_page", "category")
                  for m in matches)
        legacy_occurrences += old
        legacy_unique += bool(old)
        if not matches:
            continue
        # Explicit topics outrank categories; category selections outrank
        # inferred routes. Context sorts within a selected category, never
        # hides a specialist matching an explicit topic in another category.
        if "explicit_topic" in best:
            order = (0, *best["explicit_topic"], category_index is None,
                     category_index if category_index is not None else 0)
        elif category_index is not None:
            context = next(((i, *best[kind]) for i, (kind, _) in enumerate(signals[1:])
                            if kind in best), (len(signals), 0, 0))
            order = (1, *context, category_index)
        else:
            order = next((i + 2, *best[kind]) for i, (kind, _) in enumerate(signals[1:])
                         if kind in best)
        candidates.append(((*order, row["id"]), {**lead(row), "matches": matches}))
    ordered = [row for _, row in sorted(candidates, key=lambda item: item[0])]
    return {
        "schema": "morphe.atlas.research-queue/1",
        "status": "discovery_leads_only" if ordered else "no_matching_leads",
        "method": "explicit_topics_then_categories_then_context_editorial_priority",
        "intent_topics": list(task_topics),
        "sector_topic_hints": list(sector_topics),
        "sector_coverage": "unverified",
        "legacy_occurrences": legacy_occurrences,
        "legacy_unique_sources": legacy_unique,
        "duplicate_occurrences": legacy_occurrences - legacy_unique,
        "unique_sources": len(ordered),
        "context_added_sources": len(ordered) - legacy_unique,
        "recommended_ids": [row["id"] for row in ordered[:RECOMMENDED_LIMIT]],
        "sources": ordered,
        "limits": [
            "One entry per registry ID; distinct paths of the same provider are distinct resources.",
            "The first six are a bounded research starting point, not a quality or coverage score.",
            "Intent aliases and sector/page topic hints are editorial suggestions, not evidence of source availability or sector fit.",
            "All legacy groups remain available; no discovery lead closes exact-evidence gaps.",
        ],
    }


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
        "research_queue": research_queue(records, sector, page_type, intent, page_topic,
                                          sections, topics, categories),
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
