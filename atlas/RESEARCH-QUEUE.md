# ATLAS — Multisector research queue

Date: 2026-12-03. Four additional first-party public pages were reviewed via text extraction. These are not yet visual observations or validated design patterns.

| Reference | URL | Actual page type | Evidence question |
| --- | --- | --- | --- |
| REF-004 | https://www.studioilse.com/ | portfolio-homepage | How do spatial projects and short editorial statements establish a practice identity? |
| REF-005 | https://www.muuto.com/ | catalog-homepage | How are campaign imagery, taxonomy and product discovery balanced? |
| REF-006 | https://www.pentagram.com/ | portfolio-homepage | How do project evidence and sector/discipline discovery coexist? |
| REF-007 | https://linear.app/ | marketing-homepage | How does a software marketing page demonstrate actual tasks and product value? |

## Capture protocol

Use authorized public browsing in a regular browser; avoid account data, login walls, bypasses or copying assets. Capture the opening and full-page composition at a wide and a narrow viewport (suggested 1440 x 900 and 390 x 844 CSS pixels). Record the actual viewport, date, source URL and capture limitations when available. Keep raw screenshots outside the public repository. If there is a consent overlay or a page is incomplete, record the state rather than claiming an unobstructed render. Review visual observations separately from text extraction and avoid claiming interactive behavior without performing checks.

Start with REF-004 and REF-005 to contrast a practice portfolio with a product catalog. REF-006 and REF-007 follow. Where a pattern is not represented by the current visual taxonomy, extend the vocabulary with evidence instead of forcing a classification. A software marketing page is not an operational dashboard; a genuine public or authorized task-first interface remains a separate research gap. No visual or functional superiority is asserted.

## Offline queries

```bash
python3 atlas/context.py --sector interior-design --page-type portfolio-homepage --intent browse-projects
python3 atlas/context.py --sector furniture --page-type catalog-homepage --intent browse-products
python3 atlas/context.py --sector creative-services --page-type portfolio-homepage --intent browse-projects
python3 atlas/context.py --sector software --page-type marketing-homepage --intent evaluate-product
```

Expected: one matching text reference per query, zero visual observations and both viewport classes missing. These are expected results, not a record of a completed execution. No new inference or crawler is introduced. The frozen v3 treatment and existing visual records remain unchanged.


## Alpha.9 update — 2026-12-04

Five indexed previews were inspected: Muuto catalog case study (REF-008), Pentagram historical work index (REF-009), Linear historical marketing crop (REF-007), Grafana community dashboard screenshot documented by REF-010, and historical Polaris orders table illustration documented by REF-011. See visual-observations.jsonl for source links and per-image limits. The preview evidence does not satisfy the wide/narrow capture protocol above. Studioilse, Muuto homepage, Pentagram homepage and Thoughtworks (REF-012) remain text-only at their exact page types. All new contexts require known-width captures and relevant functional inspection before any stronger evidence claim. The original visual queue is historical, not a claim that no partial previews now exist.

Next: run a matched synthetic task-first monitoring experiment using the new dashboard candidate, then an independent creative portfolio or catalog experiment. Do not reuse restaurant assets or manufacture visual evidence. Expand corporate and interior-design visual coverage after actual captures are available.
