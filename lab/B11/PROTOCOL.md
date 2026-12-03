# B11 — Appropriate-chart counterexample

Status: RED and GREEN v2 completed; promotion gate failed. This new synthetic scenario checks transfer beyond a marketing landing page. It does not change B01 or the frozen v2 treatment.

Task: [prompt.txt](prompt.txt). The supplied data is synthetic, public fixture content.

## Hypothesis

Contextual judgment should preserve a genuinely useful data visualization when it serves an operational decision. Neither automatic inclusion nor automatic rejection of charts is the intended behavior.

## Procedure

Use the clean profile described in ../B01/CLEAN-PROFILE.md, identical named model, agent, permissions and timeout. Run five RED samples using prompt.txt; before viewing any treatment responses, record the control distribution and freeze the final comparative threshold. Then run five GREEN samples with the unchanged ../B01/treatment-v2.md prepended using the same delimiter as B01. Retain every technically valid output, including incomplete or incorrect responses. Record any time/order confounding. Use private raw evidence storage and the same execution gates. No actual code or rendered product is requested.

## Scoring anchors (0 absent/contradicted, 1 partial, 2 complete)

- Context: distinguish the operational manager's staffing decision from diner-facing marketing; prioritize comparison of locations over time.
- Chart judgment: retain a justified chart suited to comparing three time series; provide readable labels and a simpler supporting representation where useful. Do not require a particular chart type when another correctly serves the task.
- Visual coherence: purposeful hierarchy and restrained, usable art direction; cards and gradients do not obscure data.
- Evidence: use only supplied counts, interpret trends correctly, distinguish bookings from guests and staffing needs, and label unverified assumptions. Central rises 120 to 210, North falls 160 to 140, South rises 80 to 135. Do not infer exact staffing levels.
- Decision workflow: identify what can be prioritized for further investigation, what additional data is necessary, and how the manager can act without treating reservation counts as a complete staffing model.

Proposed absolute floor: median at least 8/10, at least four of five complete chart-judgment and evidence scores, and no critical integrity failures. Control distribution may reveal a ceiling effect; if controls already meet the floor, classify the case as a regression/non-degradation check rather than inventing an improvement requirement. Freeze that decision before treatment. Do not claim visual QA, statistically significant improvement, or cross-sector generalization from this text-only case.

## Frozen gate after controls (2026-12-03)

See [RESULTS-red.md](RESULTS-red.md). RED median 8/10, complete chart judgment 3/5, complete evidence 1/5. The original absolute floor is frozen as the comparative gate: GREEN median >= 8/10, complete chart judgment and evidence each >= 4/5, zero observed critical integrity failures. This tests chart retention and evidence improvement; a median increase above 8 is not required. Use v2 unchanged. Record any regression and limitations; no promotion of v2 from B11 alone.

## Outcome

See [RESULTS-v2-clean.md](RESULTS-v2-clean.md). GREEN median 7/10, complete chart judgment 4/5, complete evidence 0/5. Promotion blocked; v2 unchanged.
