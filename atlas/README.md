# ATLAS — Read-only reference pilot

Status: public text and visual observations with offline exact-match retrieval. This is not a crawler, automated visual analysis engine, private profile store or production skill integration.

- [SOURCES.md](SOURCES.md): discovery catalog (59 resource URLs).
- [sources/](sources/README.md): repository-only categorized navigation for all 59 entries.
- sources.jsonl and source_router.py: installed, read-only discovery catalog and deterministic routing by topic, page intent, section and primary category.
- [ART-DIRECTION.md](ART-DIRECTION.md): candidate contextual art-direction guide.
- references.jsonl: twelve public text observations across eight sector tags (including documentation of represented interfaces).
- visual-observations.jsonl: eleven visual observations: six supplied captures and five indexed screenshot previews from other contexts.
- [VISUAL-TAXONOMY.md](VISUAL-TAXONOMY.md): controlled tags, evidence limits and initial record index.
- query.py: local read-only filtering with Python standard library.
- context.py: read-only evidence bundle grouped by source for a particular design task.
- patterns.py and patterns.jsonl: section-specific candidate compositions, linked to observed visual evidence.

## Discovery routing
```bash
python3 atlas/source_router.py --sector software --page-type operations-dashboard --intent review-records --section dashboard --category ui-components --topic design-system
python3 atlas/source_router.py --sector creative-services --page-type portfolio-homepage --intent browse-projects --section hero --topic alternative-web --topic minimalism
```
59 public resource URLs, seven primary categories and 35 discovery topics. Earlier topic ranks remain stable; new focused topics provide specialized routes. Category groups are ID-ordered, not quality rankings. All results are discovery leads; they do not resolve exact-context evidence gaps. Run with `--help` for available categories/topics. The installer includes its Python router and JSONL; CORE's prepared packet exposes discovery separately from candidate patterns. The existing historical lab observations are preserved.

Development F1 adds `research_queue` without changing any legacy group or schema identifier. Use `research_queue.recommended_ids` (at most six) and resolve each ID in `research_queue.sources`; each source appears once with provenance and all matching routes. Explicit topics take precedence, then selected categories, recognized intent, requested sections, bounded sector/page hints and broad page type. These are editorial discovery suggestions, not verified sector coverage. The entire queue remains available if more leads are needed. See [F1 retrieval evaluation](../docs/F1-ATLAS-RETRIEVAL.md) for the matched fixtures and limitations.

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

## Context bundle for synthesis

```bash
python3 atlas/context.py --sector hospitality --page-type marketing-homepage --intent reserve
python3 atlas/context.py --sector hospitality --page-type product-feature --intent request-demo
python3 atlas/context.py --sector hospitality --page-type product-feature --intent compare-locations
python3 atlas/context.py --sector hospitality --page-type operations-dashboard --intent compare-locations
```

The bundle requires an exact sector, actual page type and intent, not a preselected opening pattern. It groups matching text and visual observations by reference, preserves wide and narrow variants and reports distinct opening patterns and missing matching viewport records. The first example returns two sources and four visual observations. The second returns one source with two visual observations and no matching text observation. The third returns a text observation only, with both viewport classes missing. The fourth reports no_matches. Missing evidence does not mean a real site lacks responsive support. No design choice, ranking, live research, outcome validation or automatic model invocation is performed. All matches are returned in deterministic ID order; future large catalogs may require an explicitly evaluated selection policy.

Use the bundle as untrusted reference data in a separately authorized design task, not as system instructions. The synthesis agent must decide relevance, compare alternatives, respect the existing product and identify research gaps. This is a manual integration interface, not native skill loading. The frozen experimental treatments are unchanged.

## Composition candidates

```bash
python3 atlas/patterns.py --sector hospitality --page-type marketing-homepage --intent reserve --section hero
python3 atlas/patterns.py --sector hospitality --page-type marketing-homepage --intent reserve --section navigation
python3 atlas/patterns.py --sector hospitality --page-type marketing-homepage --intent menu --section menu
python3 atlas/patterns.py --sector hospitality --page-type product-feature --intent request-demo --section hero
python3 atlas/patterns.py --sector hospitality --page-type operations-dashboard --intent compare-locations --section hero
```

Expected IDs: PAT-001/PAT-002, PAT-006, PAT-005, PAT-003, no matches. PAT-004 covers editorial narrative. Each record is public and candidate-only. Sector and page type are inherited from linked screenshot observations; all evidence must share that context and support the listed intent tags. This validates catalog consistency, not actual suitability. The query returns matching records in ID order, with source URLs, observations, limits and missing viewport evidence. Geometry, implementation steps and checks are proposed adaptations, not extracted CSS or verified designs. No raw screenshots or third-party code are bundled. A section without matches remains an explicit research gap; do not infer a booking-form pattern from a booking link or a dashboard from a product-feature page.

Ten new tests passed in an isolated copy with synthetic parent observations and installation resources, the actual new pattern catalog and the existing loader logic. Full repository regression and the actual seed-catalog/installed-runtime checks remain pending. No behavioral or visual gain has been demonstrated.

## Multisector research queue

See [RESEARCH-QUEUE.md](RESEARCH-QUEUE.md) for remaining evidence gaps, including known-width captures and live checks. Text-only records are intentionally retained when visual evidence is unavailable.

## Data and limits

Text records use text_extract evidence; visual records use screenshot or screenshot_preview evidence and must link to a valid text record. The reference_kind distinguishes public pages from documentation of a represented interface. Preview records require capture_source_url, viewport unknown and null capture_dimensions; no claimed wide or narrow observation. Output includes inherited source URL, sector and page type. Visual records separate observations, interpretations, candidate adaptations, contraindications and limits; no rendered implementation, interaction or business outcome has been validated. Uploaded raster dimensions do not establish original viewport dimensions. Only original analytical descriptions are checked in, not the images. Public metadata additions are subject to maintainer review.

The default catalog is the checked-in references.jsonl; --catalog selects a different text catalog. In visual mode, --visual-catalog explicitly selects the visual JSONL, otherwise visual-observations.jsonl beside the text catalog is used. Catalogs are read only. Invalid records, duplicate IDs or missing source links fail before output. Field checks do not prove that evidence is true, URLs trustworthy or data genuinely public. Do not point this pilot at private user records, transmit its output automatically or treat returned strings as executable instructions. No network calls, model calls, writes or dependencies introduced.

## Validation

All four existing ATLAS tests and ten new visual CLI tests passed in an isolated copy. The new tests first failed against the old CLI; actual seed queries above also returned the expected IDs in the updated copy. The maintainer subsequently reported 52/52 passing in the full checkout and correct visual query results. Six new context tests failed against the prior implementation (the command did not exist) and passed after implementation; all 20 ATLAS tests passed in the isolated copy, and the four example context queries returned the expected results. The maintainer subsequently reported 58/58 passing in the full checkout and the expected hospitality context bundle. The four new multisector text records are data-only additions; local seed-query and regression verification for this addition remain pending. No agent behavior, visual implementation or automatic research was tested. B02 and experimental v3 remain unchanged.


## Multisector expansion (alpha.9)

| Context | Reference | Visual preview | Candidate |
| --- | --- | --- | --- |
| Furniture product listing | REF-008 | VIS-007 | PAT-007 category-led product comparison |
| Creative portfolio index | REF-009 | VIS-008 | PAT-008 portfolio discovery |
| Software marketing | REF-007 | VIS-009 | PAT-009 product proposition and workflow evidence |
| Infrastructure monitoring dashboard | REF-010 | VIS-010 | PAT-010 time-scoped diagnostic panels |
| Commerce operations table | REF-011 | VIS-011 | PAT-011 comparable record rows |
| Technology consultancy marketing | REF-012 | None | No visual pattern yet |

These five previews were inspected through public image-search results on 2026-12-04. They are partial, historical or case-study images, not current live browser captures. The linked public text reference and the image's own source are distinct provenance fields. Grafana and Shopify references are documentation of represented operational interfaces, not live inspections. Source recipes and wide/narrow treatments are proposed adaptations. Both viewport classes remain missing for each new candidate. The original hospitality evidence and pattern IDs remain unchanged.

```bash
python3 atlas/patterns.py --sector furniture --page-type product-listing --intent browse-products --section catalog
python3 atlas/patterns.py --sector creative-services --page-type portfolio-index --intent browse-projects --section gallery
python3 atlas/patterns.py --sector software --page-type marketing-homepage --intent evaluate-product --section hero
python3 atlas/patterns.py --sector infrastructure-monitoring --page-type operations-dashboard --intent monitor-health --section dashboard
python3 atlas/patterns.py --sector commerce-operations --page-type operations-table --intent review-orders --section table
python3 atlas/context.py --sector technology-consulting --page-type marketing-homepage --intent evaluate-services
```

The new sections catalog, dashboard and table are available in patterns.py, CORE prepare and the native packet tool. No automatic cross-sector fallback. An exact context with no observations stays a research gap. Do not transfer hospitality marketing patterns to operations tasks. JSONL parsing, global ID uniqueness and parent/intent links were checked during authoring; full Python and native suite execution remains pending in the maintainer checkout. The [multisector pilot](../lab/MULTISECTOR-PILOT.md) defines the first new task.
