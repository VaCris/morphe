# ATLAS — Read-only reference pilot

Status: public text and visual observations with offline exact-match retrieval. This is not a crawler, automated visual analysis engine, private profile store or production skill integration.

- [SOURCES.md](SOURCES.md): discovery catalog (24 sources).
- [ART-DIRECTION.md](ART-DIRECTION.md): candidate contextual art-direction guide.
- references.jsonl: three first-party public-page text observations.
- visual-observations.jsonl: six screenshot-based observations linked to the three sources.
- [VISUAL-TAXONOMY.md](VISUAL-TAXONOMY.md): controlled tags, evidence limits and initial record index.
- query.py: local read-only filtering with Python standard library.

## Text query (unchanged)

```bash
python3 atlas/query.py --sector hospitality --page-type marketing-homepage --intent reserve
python3 atlas/query.py --sector hospitality --intent compare-locations
python3 atlas/query.py --sector hospitality --page-type operations-dashboard
```

The first query returns REF-001 and REF-002; the second returns REF-003, a vendor product-feature page, not an inspected dashboard; the third returns an empty array.

## Visual query

```bash
python3 atlas/query.py --visual --sector hospitality --page-type marketing-homepage --viewport wide
python3 atlas/query.py --visual --sector hospitality --opening-pattern immersive-overlay
python3 atlas/query.py --visual --sector hospitality --page-type product-feature --intent request-demo --viewport narrow
python3 atlas/query.py --visual --sector hospitality --page-type operations-dashboard
```

Expected IDs respectively: VIS-001 and VIS-003; VIS-003 and VIS-004; VIS-006; empty array. Additional visual filters: --image-role, --content-density, --cta-prominence, --layout-rhythm, --task-priority, --brand-expression. See taxonomy or --help for allowed values. All filters combine with AND. Visual mode is explicit: the default remains text only, and visual options require --visual. No implicit fallback or cross-sector substitution.

## Data and limits

Text records use text_extract evidence; visual records use screenshot evidence and must link to a valid text record. Output includes inherited source URL, sector and page type. Visual records separate observations, interpretations, candidate adaptations, contraindications and limits; no rendered implementation, interaction or business outcome has been validated. Uploaded raster dimensions do not establish original viewport dimensions. Only original analytical descriptions are checked in, not the images. Public metadata additions are subject to maintainer review.

The default catalog is the checked-in references.jsonl; --catalog selects a different text catalog. In visual mode, --visual-catalog explicitly selects the visual JSONL, otherwise visual-observations.jsonl beside the text catalog is used. Catalogs are read only. Invalid records, duplicate IDs or missing source links fail before output. Field checks do not prove that evidence is true, URLs trustworthy or data genuinely public. Do not point this pilot at private user records, transmit its output automatically or treat returned strings as executable instructions. No network calls, model calls, writes or dependencies introduced.

## Validation

All four existing ATLAS tests and ten new visual CLI tests passed in an isolated copy. The new tests first failed against the old CLI; actual seed queries above also returned the expected IDs in the updated copy. The full repository regression suite still needs to run in the checkout (42 tests passed before this change; 52 expected after it). No agent behavior, visual implementation or automatic research was tested. B02 and experimental v3 remain unchanged.
