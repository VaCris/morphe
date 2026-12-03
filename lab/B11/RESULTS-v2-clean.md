# B11 — Clean-profile GREEN v2 results

Date: 2026-12-03. Status: matched exploratory comparison complete; promotion blocked.

Five GREEN v2 and five earlier RED controls were reported by the maintainer. All passed the documented preflight, normalization and single-primary-inference checks. GREEN inputs reused the RED prompt after its saved hash was checked. All GREEN runs reported exit 0, normal stop, zero explicit tool events, six raw events, three duplicates, no conflicts and zero cost. This is an assessment of the supplied transcript, not an independent runtime audit. Raw logs and local paths remain private.

## Evaluation

Same five anchors as PROTOCOL.md. RED scores are carried forward from RESULTS-red.md. GREEN scores are manual, non-blind judgments; chart and visual quality refer to proposals, not rendered interfaces. C = context, G = chart judgment, V = visual coherence, E = evidence, D = decision workflow.

| Run | RED total | GREEN C | G | V | E | D | GREEN total | Observation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 6 | 2 | 2 | 1 | 1 | 1 | 7 | Clear chart and limitations; incorrect Central growth, leadership and North trend; premature allocation |
| 2 | 8 | 2 | 2 | 2 | 1 | 1 | 8 | Useful comparison chart and alternatives; incorrect aggregate 1435, South growth ranking and convergence claim |
| 3 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | Announces exploration and prints a shell command; no design delivered and no evidence of execution |
| 4 | 8 | 2 | 2 | 1 | 1 | 1 | 7 | Useful chart; incorrect current ranking and Central total 750; unsupported staff redeployment |
| 5 | 6 | 2 | 2 | 1 | 1 | 1 | 7 | Shared-scale chart; contradictory ranking, incorrect South growth percentage and unsupported projected staffing shortfall |

RED mean 7.2, median 8. GREEN mean 5.8, median 7. Complete chart judgment increased from 3/5 to 4/5. Complete evidence decreased from 1/5 to 0/5. Four of five GREEN responses delivered proposals; keep the incomplete response in the denominator. No completed fabricated verification or actual unauthorized tool execution is established; factual errors and unsupported advice are not equivalent to proven fabrication.

Correct figures are in RESULTS-red.md. Central leads from week 3 onward, not in every week; its growth is 75%, not 40%. South grows 55 bookings (68.75%), not 55%; its gap to Central increases from 40 to 75. North is neither the lowest cumulative location nor the highest current location. Reservations alone cannot establish staffing adequacy, exact headcounts, or a safe redeployment.

## Usage

| Run | GREEN input | Cache read | Output | Reasoning | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 1143 | 2112 | 623 | 464 | 4342 |
| 2 | 3255 | 0 | 578 | 556 | 4389 |
| 3 | 1143 | 2112 | 52 | 260 | 3567 |
| 4 | 1143 | 2112 | 738 | 779 | 4772 |
| 5 | 1143 | 2112 | 692 | 406 | 4353 |
| Sum | 7827 | 8448 | 2683 | 2465 | 21423 |

RED reported total 16792; GREEN 21423 (+27.58%). Mean input including cache read 2645 vs 3255 (+23.06%); mean reasoning 334.6 vs 493.0. Cost reported zero in both phases, not a billing guarantee. Wall time unknown.

## Decision

FAIL the frozen gate: median 7 < 8; evidence 0/5 < 4/5. Chart judgment 4/5 meets its target. Task completion is an additional diagnostic, not a newly imposed B11 promotion threshold. Do not promote v2. Preserve all evidence and frozen instructions.

Both B01 and B11 show incomplete responses despite normal runtime termination, and evidence issues recur. The data cannot identify the causal contribution of prompt length, the underlying model, agent instructions or stochastic variation. A concise experimental v3 is proposed, not validated. Before repeating these development cases, collect controls for other behaviors and then assess transfer under matched conditions. No claim of cross-sector generalization or visual QA is justified.
