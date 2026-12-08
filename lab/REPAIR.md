# Evidence-guided repair v1 — alpha.16 pilot

Alpha.15.1: maintainer regression 291 unique tests passed (219 Python, 4 gate, 62 native, 6 browser). All four historical summaries retain their recorded outcomes, contract hashes, source report hashes and postflight integrity; mobile excess is now reported as 16 px, not masked by layout expansion.

## Design

This is a maintainer-only experiment outside the installed skill. No new CORE mode, native tools, recovery exceptions, permission changes or automatic repair. Clone an explicitly reviewed synthetic baseline from its original bound RUN and original LENS report, not from arbitrary summary prose. The clone has no binding until the maintainer prepares a fresh ordinary implementation RUN. Existing deliverables are allowed by CORE prepare and fingerprinted as its baseline. Keep historical launcher outcomes immutable. A scope allowlist is a postflight acceptance check, not an expanded or narrowed runtime permission boundary. The original RUN and project must never be edited.

```sh
python3 -m lab.repair clone --project "$ORIGINAL" --run "$ORIGINAL_RUN" \
  --report "$BASELINE_REPORT" --contract "$CONTRACT" --target "$EMPTY_PRIVATE_COPY"
python3 -m lab.repair compare --project "$COPY" --run "$NEW_RUN" \
  --before "$BASELINE_REPORT" --after "$CANDIDATE_REPORT" \
  --allow-file index.html --allow-file style.css --allow-file script.js --require-zero-clipping
```

Clone uses LENS snapshot, compares exact state/file/protected fingerprints and contract hash to the original completed failing report, copies only declared files and protected local images, and checks original integrity again. It does not install, bind, run the browser or invoke a model. On an I/O failure a partial clone may exist; do not reuse it. Compare checks the candidate snapshot and fresh CORE baseline against the recorded evidence and requires its own candidate_pending_external_review state. It requires identical browser/runtime, contract hash, measured states and check IDs; no blocked checks, no unresolved checks, no regressions, no protected changes, no file changes outside the maintainer scope, at least one changed file, no increase in per-state clipping counts. Optional zero-clipping is only for a maintainer-confirmed accidental-crop case, never a universal design requirement. Exit 0 means clone succeeded or candidate passed the specified comparison, 1 means comparison failed, 2 means blocked. completion_allowed always false. Source report hashes are identifiers, not signatures. Use only trusted local historical evidence; comparing arbitrary JSON cannot authenticate provenance.

## First paired repair experiment: C01-RP01

Frozen baseline C01 alpha.14, 15 selection failures, 54 clipping observations across 15 states, six protected assets. Two byte-identical clones, same original brief, same explicit repair goal (selection consistency and accidental clipping), same model/runtime/budget, same CORE workflow (ordinary PLAN, no new synthesis or redesign), separate fresh RUNs. Control gets the goal only; treatment gets an additional compact, maintainer-reviewed observation packet from LENS, not an implementation patch. No assistant repair, no recovery on refusal, no changes to evaluator. Require launcher acceptance separately from repair comparison. Run LENS on both completed candidates with the exact original filter contract and Chromium/Playwright version. Preserve original reports and traces. Store new reports, diffs, screenshots and execution summaries outside checkout. Inspect all titles, disciplines, descriptions, artwork associations, visual system, interaction and original geometry independently; automatic check pass cannot certify that they are preserved. Do not hide or remove content to resolve clipping. Pair is exploratory; both conditions may pass, and neither establishes a general treatment effect. O01 overflow is a distinct follow-up holdout; do not tune against it before collecting C01 results.

Eight additional offline tests (six comparison tests and two clone tests, with snapshot mocked for clone boundary); expected total 299 unique regression tests. Maintainer regression passed 299 unique tests. No promotion.


## RP01 results (alpha.16)

C01: both launchers accepted first pass, control 101/101 checks but 54 clipping observations remained; treatment 86/101 and 54 clipping observations remained. Both failed REPAIR. The control replaced aria-selected with aria-pressed; treatment added aria-pressed but kept aria-selected. Both removed overflow:hidden from the figure, not the margin-induced displacement relative to the clipping card. O01: treatment first-pass accepted, 80/80 LENS, all 16 viewport/overflow failures resolved, no recorded regressions. Control changed the negative margins but was trace-refused: invalid PLAN commitment and forbidden bash, so no rendered comparison. Original integrity and pair parity passed. O01 treatment retained exact HTML and JS hashes; the CSS edit preserves the table's internal horizontal scroll. No universal benefit of the treatment is established by two exploratory pairs. No historical outcome is reclassified.

## Alpha.16.1 diagnostic evidence pilot

Use LENS with the optional `--diagnosis` flag on an explicitly reviewed synthetic project and fresh private output directory. Observations are attached to each measured state, not new acceptance checks. Exact selection violations distinguish wrong pressed state, unexpected aria-selected and unavailable controls. On geometric failures, re-observe DOM rectangles, computed widths, margins, padding, overflow and intermediate ancestors. At most 5000 DOM nodes, eight samples per kind, eight ancestors per chain. Samples can be incomplete; a measured rectangle crossing the requested viewport is a candidate, not causal proof. Internal scroll/clip boundaries within that viewport suppress descendant edge candidates. The diagnostic data does not establish CSS declaration provenance, complete visual coverage or root cause. No style mutation, counterfactual experiment, automatic repair, permission change or approval. Causal status remains not_established. Next experiment: compare diagnostic observations against known original defects before testing whether they improve model repair. Existing LENS-v1 comparison criteria remain unchanged. Two new offline tests and three opt-in browser tests; expected regression total 304 unique tests, pending execution. 


## Alpha.16.1 validation and RP02 results

304 unique tests passed. Four historical replays retained all 362 checks and geometric observations; the diagnostic chain exposed a 40 px horizontal figure margin in C01 and a -16 px table wrapper margin in O01. RP02 used the failed RP01 treatment as baseline. Control: accepted first pass, 101/101 checks, 54 clipping observations unchanged. Treatment: trace-refused after one edit oldString mismatch; no forbidden tools and no official rendered comparison. Neither passed REPAIR. Historical control remains unchanged. Do not retry merely because the failure was recoverable.

## Alpha.16.2 — counterfactual pilot

The separate C01 in-memory pilot evaluated the accepted RP02 control, a negative overflow:visible intervention and margin-inline:0. All three ran 101/101 checks at identical Chromium 149.0.7827.55 / Playwright 1.61.0, with 54/54/0 repeated clipping observations respectively; 45 screenshot hashes verified. Image inventory and dimensions, HTML, JS and six asset fingerprints were preserved. Original integrity matched. This supports the specific intervention in the measured states, not general causal reasoning.

`python3 -m lab.counterfactual --trusted-local --project PROJECT --run RUN --report REPORT --contract CONTRACT --manifest MANIFEST --output EMPTY_PRIVATE_DIR`

The JSON manifest contains exactly goal (confirmed_clipping or failed_checks) and variants (one to four objects with id, selector, property and value). Only a single simple tag/class/ID selector and explicitly allowlisted CSS property/value pairs are accepted. A fresh baseline evaluation must match the original check results, geometry and runtime exactly. Each variant appends one rule to the in-memory CSS bytes; no persistent project edits, no model, no new authorization. All existing checks must pass, there must be no increase in per-state clipping, complete image inventory including dimensions must be unchanged, and the explicit goal must be met. Exit 0 means at least one hypothesis supported in measured states, 1 none supported, 2 blocked. Separate schema, never official LENS-v1 or launcher acceptance. This pilot is deliberately conservative: image resizing may be legitimate but will not be accepted as preservation here.

REPAIR now permits a LENS-pass baseline with positive clipping observations only with explicit maintainer confirmation: clone --confirmed-clipping and compare --require-zero-clipping. Existing fail baseline path remains unchanged. This is not blanket crop prohibition; require independent review before confirmation. No automatic persistent repair, no automatic hypotheses, no recovery exception. Six new offline tests and one browser regression: expected total 311 unique tests, pending maintainer execution.


## Alpha.16.2.1 — historical JSON parity fix

Alpha.16.2 maintainer regression passed 311 unique tests. Both CLI replays blocked before interventions because live LENS runtime.viewports is a tuple of tuples while historical JSON represents it as a list of lists. Independent archive comparison verified exact historical report hashes, 181 checks and geometry measurements across 27 states, identical serialized runtime, both manifest hashes and all 27 screenshot hashes. The blocked outcomes are retained, not reclassified. Runtime equality now compares exact canonical JSON representation; checks and geometry remain strictly compared, with mismatch categories recorded. Added two offline tests and extended the existing browser regression to compare live output to its JSON round trip. Expected regression total 313 unique tests; full CLI replay and regression pending. No permission or acceptance-policy changes.
