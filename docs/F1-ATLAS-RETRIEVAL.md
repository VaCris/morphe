# F1 — contextual ATLAS discovery / recuperación contextual

Development-only proposal for beta.3. No new catalogue entries, external provider connections, live source inspection, npm publication, or changes to the installed beta.2 ChatGPT plugin. The discovery registry remains 59 URLs, seven categories and 35 topics.

## F1.1 — baseline and hypothesis

The control is develop commit `b95f3aebf952fae7058e5da9e5096ee477421cf1` (the beta.2 router, unchanged by F0). The old router returns useful independent groups, but repeated sources can appear under several routes. Sector and intent are retained as a brief; the old group lists are not ordered by intent. The hypothesis is that a bounded, deterministic, cross-group queue can reduce repeated research visits and expose relevant topic specialists without altering any existing field.

[Matched fixtures](../tests/fixtures/atlas-research-cases.json) freeze canonical JSON SHA-256 digests of all legacy discovery results for 14 predetermined synthetic inputs, and six complete portable packets produced with the exact control router, evidence catalogues and packet implementation. The baseline has no global rank, so the comparison uses an explicitly defined proxy: concatenate explicit topic groups, section groups, category groups and the whole-page group, keeping first occurrence. The expected first lead for 13 nonempty cases and an empty unknown-context case were selected from the existing editorial metadata before implementing the queue. This is a targeted technical test, not independent search relevance or design-quality evaluation.

## F1.2 — bounded contextual ordering

New discovery packets add `research_queue` (schema `morphe.atlas.research-queue/1`) to the existing `morphe.atlas.discovery/1` payload. The old whole-page, category, section and topic groups and their order are untouched.

1. Explicit topics, using editorial priorities and request order for ties.
2. Explicit categories, ordering by matching intent, section, sector/page hint and page topic.
3. Recognized intent topics, then requested sections, sector/page hints and whole-page discovery.

Intent normalization recognizes exact controlled aliases (including accents/case, Spanish or English where defined) and exact canonical topic names. There is no open-ended semantic parser. Sector hints are limited to known sector/page combinations, remain optional discovery guidance and never claim a source has verified sector coverage. Unknown page types still have no whole-page route. Unknown intent with no matching filters produces an empty queue when no contextual route applies.

## F1.3 — deduplication and bounded research

`sources` includes every unique validated source ID matching an original or contextual route, with all original provenance, lead status and explicit match reasons. Distinct resource URLs of a single provider remain separate. `recommended_ids` is the first at-most-six unique sources, a starting point rather than a hard cap. All other sources remain accessible. Inspect actual examples and keep exact gaps open; no browsing or promotion occurs by routing.

Legacy grouped views remain available to older consumers: the serialized payload is additive and can grow, so this change deduplicates **research candidates**, not total JSON size. Existing prepared packets are read unchanged; when the queue is absent, use existing groups and manually deduplicate IDs. No source-level sector matching or verified website availability is implied.

## F1.4 — matched technical results (local)

| Metric | Control | F1 |
| --- | ---: | ---: |
| Nonempty briefs with intended specialist first (proxy vs queue) | 4/13 | 13/13 |
| Empty unknown-context case | 1/1 | 1/1 |
| Legacy occurrences across all fixtures | 367 | 367 retained in groups |
| Duplicate occurrences in legacy views | 114 | 0 in unique queue |
| Unique candidates summed per input | 253 | 286 |
| Additional context candidates | 0 | 33 |
| Legacy discovery payloads unchanged | — | 14/14 |
| Complete portable packets unchanged after removing new field | — | 6/6 |

All 59 source IDs remain available, and all records maintain the discovery-lead status. The 13 added regression tests cover controlled routing, unique IDs/URLs, old payload digests, exact packet evidence and gaps, deterministic output, provenance, no unknown fallback, and portable CLI parity. Existing CORE, native Kilo bridge, portable packet and installer tests also exercise the additive field, including a previously prepared legacy packet. No claim of improved human visual decisions or correctness of live external content is made.

## F1.5 — integration and verification

The reviewed PR must pass the complete regression gate prior to merging exclusively into develop. Run it again on the resulting integration commit and compare the main reference, beta.2 tag, pre-release metadata and all five asset digests against the original values. Keep human evaluation and the subsequent ChatGPT static adaptation/parity work (F3) separate. The published beta.2 skill ZIP is never rebuilt or replaced by this phase.
