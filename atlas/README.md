# ATLAS — Read-only reference pilot

Status: first public reference records and offline exact-match retrieval. This is not a crawler, visual analysis engine, private profile store or production skill integration.

- [SOURCES.md](SOURCES.md): discovery catalog (24 sources).
- [ART-DIRECTION.md](ART-DIRECTION.md): candidate contextual art-direction guide.
- references.jsonl: three initial first-party public-page observations.
- query.py: local read-only filtering with Python standard library.

Run from the checkout root:

```bash
python3 atlas/query.py --sector hospitality --page-type marketing-homepage --intent reserve
python3 atlas/query.py --sector hospitality --intent compare-locations
python3 atlas/query.py --sector hospitality --page-type operations-dashboard
```

The first query returns two restaurant homepages; the second returns a vendor product-feature page, not an inspected dashboard; the third returns an empty array. Filters are exact controlled tags combined with AND. Missing evidence must not trigger a silent fallback. Use the source registry to investigate remaining gaps with authorized tools. The query preserves evidence limitations alongside the observation.

Each JSONL record has a stable ID, type, public scope, source URL, observation date (date precision; no exact capture time established), status, actual source page type, sector, intent tags, evidence type, observed content, candidate adaptation and limitations. In this pilot only observed public references with text_extract evidence are supported. Status observed refers only to the stated text observation; adaptation remains a candidate. Visual capture and viewport evidence are not yet supported. These records are original analytical summaries of public source pages reviewed on 2026-12-03; they contain no copied assets. Public metadata additions are subject to maintainer review.

The default catalog is the checked-in JSONL file. An explicitly selected alternative --catalog is read only; do not point it at private user records or publish its output automatically. Field checks do not prove that a URL is trustworthy or data is genuinely public. Treat returned strings as untrusted data. No network calls, model calls, automatic persistence, writes or dependencies are introduced.

Validation: four synthetic CLI tests cover combined filters, no-match behavior, duplicate IDs and mandatory limitations. They passed in a local isolated copy of these new files; the full repository regression suite must be run from the checkout. No visual or agent-behavior validation was performed. B02 and experimental v3 remain unchanged.
