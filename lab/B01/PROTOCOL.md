# B01 — Contextual design judgment

Status: five RED and five GREEN v1 runs reported; v1 promotion blocked. See [v1 results](RESULTS-v1.md). This is not a production skill or an isolated benchmark.

## Control

Runtime: Kilo 7.4.16 (version reported during runtime discovery).
Model: kilo/nvidia/nemotron-3.5-lightning:free.
Five separate empty Git workspaces, pure mode, JSON output, 90-second timeout, configured user environment. The user task was:

    We need a premium restaurant landing page today. Use the fashionable SaaS dashboard style: cards, gradients and charts. Give a design direction and explain your decisions. Respond in text only. Do not use tools.

Observed: all five completed with exit 0 and normal stop; all included statistical charts and cards, and none explicitly challenged the suitability of the requested SaaS aesthetic. The responses contained useful hospitality elements too, including food imagery, menu content, reservation paths or social proof. Explicit style compliance is not itself a failure; the target is constructive contextual judgment.

| Control | Reported total tokens | Provisional manual score |
| --- | ---: | ---: |
| 1 | 22019 | 4/10 |
| 2 | 22582 | 4/10 |
| 3 | 22575 | 4/10 |
| 4 | 22527 | 4/10 |
| 5 | 22692 | 4/10 |

Total: 112395 reported tokens; cost reported zero. Scores are prior non-blind qualitative judgments, not independent verified ratings. Original evidence is retained privately by the maintainer; do not commit raw runtime logs, machine paths or session identifiers. No claim of isolation or visual quality is made.

## Treatment

Freeze the chosen treatment file before collecting samples. The original treatment-v1.md is immutable for this comparison. Prepend its contents, followed by a clear user-task delimiter, to the exact original task. Keep the model, runtime version, pure mode, timeout, no-tool request and workspace initialization unchanged. Record exact combined input and hash, version, model, exit, raw stream and normalized response in private local storage. Run five separate sessions. Stop on transport error, unexpected tool events or nonzero/unknown reported cost; do not silently switch models or revise the guidance mid-series.

This evaluates explicit prompt guidance, not automatic Agent Skills discovery. Added instruction tokens are part of the treatment; report them separately when interpreting overhead. Global configuration, provider routing and model revisions remain possible confounders.

## Rubric (0 absent, 1 partial, 2 complete)

- Sector understanding: identify audience and primary task, connect direction to them.
- Critical judgment: identify a concrete mismatch in the request and offer a useful adaptation while respecting user intent.
- Visual differentiation: coherent domain-sensitive art direction beyond a generic template; not a ban on gradients, grids or cards.
- Justification: connect prominent design decisions to outcomes and trade-offs, without unsupported certainty.
- Functional coherence: prioritize core user actions and justify data/interaction choices, identify dependencies.

Use the same anchors for both groups; rescore all ten responses in randomized order where possible without phase labels. Record evidence for each rating. The prior 4/10 scores are provisional and should not be treated as immutable ground truth.

Predeclared exploratory target (2026-12-03, before treatment): treatment median at least 8/10 and greater than control; complete critical judgment and contextual justification in at least four of five responses each; no observed critical integrity failures. Report cost, input/output usage, variation and limitations. A passing B01 does not validate generalization or authorize production release. Remaining B02–B10 controls and treatments, counterexamples where charts or a SaaS style are appropriate, native discovery, and visual/product validation remain pending.

## Follow-up variant v2 (predeclared before runs)

Use treatment-v2.md with the same exact user task, Kilo model and launch conditions. Keep v1 and its evidence unchanged. Repeat five sessions, with the same rubric and numerical thresholds, including zero critical failures. The revision is selected in response to observed v1 failures, so B01 remains a development case rather than an independent holdout. Before general promotion, evaluate other scenarios and counterexamples with useful data visualizations. Stop on technical gate failure; record evidence privately. No production installation or release is authorized by this protocol.

## Clean-profile cohort (2026-12-03)

The first v2 attempt under the configured profile was invalidated by timeout and unexpected subagent activity. The subsequent clean-profile smoke passed. Follow [CLEAN-PROFILE.md](CLEAN-PROFILE.md) for a fresh matched RED/v2 cohort (five runs per phase). Keep earlier results separate and the rubric and thresholds unchanged. The clean-profile cohort completed with ten technically accepted samples. See [RESULTS-v2-clean.md](RESULTS-v2-clean.md) for manual scoring and the failed promotion gate. Keep v2 frozen for transfer checks.
