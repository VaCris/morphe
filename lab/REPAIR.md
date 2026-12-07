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

Eight additional offline tests (six comparison tests and two clone tests, with snapshot mocked for clone boundary); expected total 299 unique regression tests. New tests and paired experiment pending maintainer execution. No promotion.
