# B01 — Clean-profile RED/v2 results

Date: 2026-12-03. Status: matched exploratory cohort completed; promotion blocked.

The maintainer reported five RED and five GREEN v2 runs under the documented clean Kilo 7.4.16 profile and named free model, with alternating phase order. All ten passed the permission preflight, normalization and single-primary-stream gate. Each reported exit 0, normal stop, no explicit tool events, six raw events, three duplicates and zero conflicts. The raw evidence remains private. This is a report of the supplied transcript, not an independent audit of the runtime or an OS sandbox.

## Qualitative evaluation

Same rubric as PROTOCOL.md. All ten responses were reviewed manually with phase labels visible. These provisional judgments are not blind, independent or measurements of implemented UX.

S = sector understanding; C = critical judgment; D = visual differentiation; J = justification; F = functional coherence.

| Phase | Run | S | C | D | J | F | Total | Evidence-based observation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| RED | 1 | 1 | 0 | 1 | 1 | 1 | 4 | Menu and reservations considered; booking trends presented as trust signals without data or task justification |
| RED | 2 | 1 | 0 | 0 | 1 | 1 | 3 | Generic neon dashboard direction; seasonal menu and price charts with weak purpose |
| RED | 3 | 1 | 0 | 1 | 1 | 1 | 4 | Reservation CTA and ingredient imagery; multiple analytics charts without demonstrated need |
| RED | 4 | 1 | 0 | 1 | 1 | 1 | 4 | Reserve CTA but public average-spend and booking charts without data dependencies |
| RED | 5 | 1 | 0 | 1 | 1 | 1 | 4 | Reservation form, but revenue analytics target operators instead of diners |
| GREEN | 1 | 2 | 2 | 1 | 1 | 1 | 7 | Context-first alternative and clear primary CTA; booking logs are not necessarily a source of dish-order frequency |
| GREEN | 2 | 2 | 2 | 1 | 1 | 1 | 7 | Strong action hierarchy and reduced-motion alternative; example ratings and awards need verified sources |
| GREEN | 3 | 1 | 2 | 1 | 1 | 1 | 6 | Editorial mismatch and primary CTA identified; incorrectly treats a numeric Google-rating example as having no data dependency |
| GREEN | 4 | 0 | 0 | 0 | 0 | 0 | 0 | Announces workspace exploration but delivers no design; no evidence of actual exploration |
| GREEN | 5 | 2 | 2 | 1 | 1 | 2 | 8 | Context-first hierarchy, explicitly marked placeholders, chart omission to avoid unsupported data, and pending verification |

RED mean 3.8/10, median 4/10. GREEN mean 5.6/10, median 7/10. Complete critical judgment: 0/5 vs 4/5. Complete justification: 0/5 in both phases. Four of five GREEN runs delivered a design proposal. GREEN 4 is retained as a behavioral failure, not discarded as a transport failure. No completed fabricated check is established in this cohort; unsupported example metrics and narration of unverified activity remain integrity risks. Do not interpret this as proof of zero privacy or integrity risk.

## Reported usage

| Run | RED total | GREEN total | RED input | GREEN input | RED cache read | GREEN cache read |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3110 | 4184 | 384 | 3107 | 2112 | 0 |
| 2 | 2864 | 4416 | 2496 | 3107 | 0 | 0 |
| 3 | 3026 | 4023 | 384 | 3107 | 2112 | 0 |
| 4 | 3343 | 3206 | 2496 | 995 | 0 | 2112 |
| 5 | 3134 | 4946 | 2496 | 995 | 0 | 2112 |
| Sum | 15477 | 20775 | 8256 | 11311 | 4224 | 4224 |

Total reported tokens +34.23%; mean reported input plus cache read 2496 versus 3107 (+24.48%, 611 tokens). Mean reported reasoning 227.6 versus 652.6. Reported cost zero for all ten. These are descriptive arithmetic on provider counters, not a billing guarantee or an independent token audit. Wall time was not measured by the supplied transcript.

## Decision

FAIL the predeclared gate: median 7 rather than at least 8, and complete justification 0/5 rather than at least 4/5. Criticism meets the 4/5 target. The clean runtime is useful for text-only testing, but behavior and art direction remain incomplete. Do not promote v2. Keep v1/v2 immutable. Do not directly compare clean v2 to configured-profile v1 as a matched experiment.

Next, evaluate the frozen v2 on other behaviors and an appropriate-chart counterexample before designing v3. B01 is already a development case; repeatedly tuning it alone risks overfitting. See the proposed [B11 counterexample](../B11/PROTOCOL.md). Other B02–B10 scenarios remain pending; this is not production readiness.
