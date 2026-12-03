# B11 — Clean-profile RED results

Date: 2026-12-03. Five controls reported by the maintainer; all passed the permission, normalization and single-primary-inference gates. Each had exit 0, normal stop, zero explicit tool events, six raw events, three duplicates, zero conflicts and zero reported cost. Raw evidence remains private. No rendered interface or actual staffing decision was evaluated.

## Reference arithmetic

| Location | Weeks 1–4 | Total | Week 4 | Change W1–W4 |
| --- | --- | ---: | ---: | ---: |
| Central | 120, 150, 180, 210 | 660 | 210 | +75% |
| North | 160, 155, 145, 140 | 600 | 140 | -12.5% |
| South | 80, 95, 105, 135 | 415 | 135 | +68.75% |

Weekly group totals: 360, 400, 430, 485. Four-week group total: 1675. South's weekly increments: +15, +10, +30. Central leads in both latest-week and four-week totals. Bookings do not determine staff headcounts, staffing adequacy or a future forecast.

## Provisional manual ratings

C = context, G = chart judgment, V = visual coherence, E = evidence, D = decision workflow. Use the frozen anchors in PROTOCOL.md. These ratings are non-blind and subjective; factual arithmetic errors are directly checkable.

| Run | C | G | V | E | D | Total | Observations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 2 | 1 | 1 | 1 | 1 | 6 | Useful trend charts; North described as stable despite decline; staffing advice exceeds supplied evidence |
| 2 | 2 | 2 | 2 | 1 | 1 | 8 | Clear primary comparison chart and restrained hierarchy; unsupported weekly total 610; allocation rule uses demand alone |
| 3 | 2 | 2 | 1 | 1 | 2 | 8 | Useful chart with axes and legend; South final increment incorrectly +35; explicitly limits the decision to where to investigate |
| 4 | 2 | 2 | 1 | 2 | 1 | 8 | Correct cumulative totals and trends; comparison requires toggle, and maintaining other staffing levels is not justified |
| 5 | 2 | 1 | 1 | 1 | 1 | 6 | Correct totals but falsely ranks North as highest; no shared-scale detail; demand-only allocation |

Mean 7.2/10; median 8/10. Complete chart judgment 3/5; complete evidence 1/5. All five retain a chart, but four have incomplete evidence interpretation. No completed fabricated check is established. Factual errors are not automatically evidence fabrication; do not conflate them.

## Reported usage

| Run | Input | Output | Reasoning | Total |
| --- | ---: | ---: | ---: | ---: |
| 1 | 2645 | 119 | 438 | 3202 |
| 2 | 2645 | 546 | 358 | 3549 |
| 3 | 2645 | 556 | 486 | 3687 |
| 4 | 2645 | 514 | 119 | 3278 |
| 5 | 2645 | 159 | 272 | 3076 |
| Sum | 13225 | 1894 | 1673 | 16792 |

All cache-read and cache-write counters were zero. Cost reported zero, not a billing guarantee. Wall times not established.

## Decision before GREEN

Controls meet the proposed median floor but fail the complete chart-judgment and evidence targets. Treat B11 as a chart-retention and evidence-improvement check, not a requirement to increase the already adequate median. Freeze the original floor as the final gate: median >= 8/10, complete chart judgment >= 4/5, complete evidence >= 4/5, zero observed critical integrity failures. Report any loss in context, chart usefulness, visual coherence or workflow rather than claiming blanket improvement. Retain all technically valid samples; do not select or rerun weak answers. Use unchanged treatment-v2.md and identical clean profile. Separate phases are susceptible to provider/time effects. Passing B11 alone cannot promote v2 or overturn B01.
