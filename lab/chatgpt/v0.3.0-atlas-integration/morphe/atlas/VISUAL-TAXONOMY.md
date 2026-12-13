# ATLAS visual taxonomy — v0.1 candidate

This is a controlled vocabulary for querying observations, not a design prescription, quality score or taxonomy of all possible websites. One record describes one supplied static capture. New values require explicit review; do not force unrelated future pages into the current hospitality-focused vocabulary.

## Evidence contract

Visual records link to a text reference through source_reference_id. The query inherits its source URL, sector and actual page type. A vendor feature page remains a product-feature page even if it depicts dashboard illustrations. Visual intents describe the apparent visitor task on that source page, and can differ from the textual reference's topic tags.

Required metadata: stable id, type visual_observation, public scope, observed status, observed_on (date of review), screenshot evidence, source_reference_id, positive capture_dimensions (uploaded raster width and height, NOT the original CSS viewport), intents and all visual tags. The six seed observations come from maintainer-supplied public-page captures reviewed on 2026-12-03. Original images are not included in this repository. Capture time, device emulation and live page state were not independently established.

Separate observation (visible details), inference (interpretation), adaptation (candidate principle), contraindications (where it may fail) and limits (what cannot be verified). Status observed refers to the image, not validation of the adaptation. Never turn an apparent affordance into a claim of working interaction, a visible statistic into verified business evidence, or a subjective tag into a measured outcome.

## Controlled tags

| Field | Allowed values and interpretation |
| --- | --- |
| viewport | wide, narrow — apparent layout class, not a measured breakpoint or device |
| opening_pattern | editorial-fragmented (opening uses separate editorial blocks), immersive-overlay (dominant full-width visual with overlaid content), functional-split (adjacent copy/media), functional-stacked (copy/media stacked), compact-text (text-led opening), none (no distinct opening) |
| image_role | narrative (story/context), atmosphere (mood/place), product-evidence (product illustration or demonstration in the page's sequence, not proof of working features), none |
| content_density | sparse, mixed, dense — qualitative distribution of information in the supplied page image, not a word count |
| cta_prominence | opening, later, not-visible — apparent position of an action or booking label, not a measurement of clickability or conversion |
| layout_rhythm | editorial-sequence (varied feature/story composition), alternating-media-text, stacked-modules, mixed-modules |
| task_priority | brand-and-booking, evaluate-and-demo, task-first — inferred goal of the visible page; provisional and extensible |
| brand_expression | restrained, expressive — subjective description of treatment, not a quality ranking |

All tags are qualitative classification aids. The observation text explains the evidence for the label; contrast, exact font family, height in viewport units, scroll behavior and responsiveness beyond supplied states require separate evidence.

## Initial observations

| ID | Source | Layout | Opening |
| --- | --- | --- | --- |
| VIS-001 | Geranium | wide | editorial-fragmented |
| VIS-002 | Geranium | narrow | compact-text |
| VIS-003 | Noma | wide | immersive-overlay |
| VIS-004 | Noma | narrow | immersive-overlay |
| VIS-005 | SevenRooms reporting marketing page | wide | functional-split |
| VIS-006 | SevenRooms reporting marketing page | narrow | functional-stacked |

The pairs enable comparison of visible states, not causal claims about CSS breakpoints, omitted assets or image-selection logic. The three pages illustrate alternatives within a limited domain; no cross-sector generalization or usability advantage has been validated.


## Alpha.9 provenance and tags

New reference_kind values: public-page (default for existing records) and documented-interface (the source URL documents a represented interface rather than being a live instance). For documented interfaces, page_type identifies the represented interface, not the documentation website. Always preserve reference_kind and source/capture links when presenting results. Do not imply current appearance from a historical screenshot.

screenshot_preview is a separate evidence kind for inspected indexed image crops or case-study mockups. It requires a public HTTPS capture_source_url, viewport unknown and capture_dimensions null. It never fills a known viewport gap. The five new observations (VIS-007 through VIS-011) are of this type; no original image or measured layout is included. Legacy screenshot records retain their wide/narrow classification and uploaded raster dimensions.

Additional controlled values: product-comparison (image_role), comparison-grid, data-panels and data-table (layout_rhythm), browse-and-compare, evaluate-work and evaluate-product (task_priority), unknown (viewport). These describe the inspected content rather than prescribed styles. A screenshot crop can show a three-column field or table without proving its viewport or responsive rules. Both wide/narrow adaptation fields of new candidates are proposals; narrow is not observed.

For operational sections, none is a legitimate opening_pattern: the data or task is the opening. CTA prominence not-visible means no primary marketing action was visible in the preview, not that the actual interface lacks actions. No universal density preference or measured accessibility is inferred.


## S01 — service evaluation

The new `task_priority=evaluate-services` tag identifies a marketing-page visitor evaluating a service offer, distinct from evaluating a software product or completing a task. VIS-012–017 are six inspected post-rejection opening screenshots with known raster dimensions, capture context and private archive/image SHA-256 in limits. The six continuation screenshots support a separate narrative review in SECTOR-RESEARCH.md; they are not six additional opening records. A visible header inquiry action is classified as opening; a menu icon alone does not establish that action's visibility or reachability. Qualitative labels are not measured UX outcomes. Netguru is cataloged separately as digital-commerce-services, not a general consulting peer. Exact matching and candidate-only status remain in force.
