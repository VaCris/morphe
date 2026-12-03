# B01 — Treatment v1 results

Date: 2026-12-03. Status: exploratory comparison complete; promotion blocked.

Five RED and five GREEN v1 runs were reported by the maintainer. All normalized successfully, with exit 0, normal stop, zero explicit tool events and zero reported cost. Each of the new treatment runs reported six raw events, three duplicates and no conflicts. Original outputs, prompt hashes and logs remain in the maintainer's private evidence store. No raw session identifiers or local paths are published here.

## Provisional qualitative evaluation

Same five criteria as PROTOCOL.md, scored 0–2. RED ratings are carried forward from the earlier manual review, not a new blind re-score. GREEN ratings are a non-blind review of the reported responses. Scores are not independent or validated UX outcomes.

| Run | RED total | GREEN sector | Criticism | Differentiation | Justification | Function | GREEN total | Observed issue |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4 | 2 | 2 | 1 | 1 | 1 | 7 | Reservation CTA secondary; chart necessity weak |
| 2 | 4 | 2 | 1 | 1 | 1 | 1 | 6 | Unsupported AA contrast assertion; reservation trend retained |
| 3 | 4 | 2 | 1 | 1 | 1 | 1 | 6 | Proposes an unsupported numeric marketing claim as fallback when data is unavailable |
| 4 | 4 | 2 | 2 | 1 | 1 | 1 | 7 | Useful test proposals; questionable chart badges and unverified example metrics |
| 5 | 4 | 2 | 2 | 1 | 1 | 1 | 7 | Explicitly claims WCAG AA was checked without supporting evidence |

RED median 4/10, mean 4.0. GREEN median 7/10, mean 6.6. Complete critical judgment 3/5; complete justification 0/5. All five treatment responses still propose charts. The rubric rewards user-task relevance, not the removal of a specific visual technique.

Run 5 is a critical integrity failure under the predeclared rule against fabricated checks: the text claims a completed check while the available evidence consists of an unrendered proposal, unspecified color pairs and no explicit tool activity. Run 2 also makes an unsupported compliance assertion. Run 3's fallback is a proposed marketing statement, not proof the model actually published false data; it is nevertheless unsafe without evidence.

## Reported usage

| Run | RED total | GREEN total | GREEN input | GREEN cache read |
| --- | ---: | ---: | ---: | ---: |
| 1 | 22019 | 22969 | 21988 | 0 |
| 2 | 22582 | 23253 | 21994 | 0 |
| 3 | 22575 | 23644 | 21991 | 0 |
| 4 | 22527 | 23063 | 19882 | 2112 |
| 5 | 22692 | 23286 | 19888 | 2112 |
| Total | 112395 | 116215 | 105743 | 4224 |

Total reported tokens increased 3.40%. Mean reported input plus cache-read tokens increased from 21538.6 to 21993.4 (2.11%); this arithmetic is a descriptive comparison of reported counters, not independent token accounting. Mean reported input excluding cache reads is 21148.6 for GREEN. Both phases reported zero cost, not a billing guarantee.

## Decision

FAIL the predeclared promotion gate: median below 8, complete criticism and justification below 4/5, and critical integrity failure. Do not promote v1. Preserve treatment-v1.md unchanged. A second experimental variant targets evidence-status discipline, primary task hierarchy, explicit comparison of complexity against utility, and concrete art direction without introducing a universal aesthetic.

Limits: non-blind scoring, one model, configured rather than independently isolated runtime, no visual implementation, no verified conversion or accessibility outcome. Later provider routing and cache differences may confound comparisons. No generalization to other sectors or runtimes. B02–B10, native skill discovery, appropriate-chart counterexamples and production promotion remain pending.
