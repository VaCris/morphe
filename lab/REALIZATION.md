# REALIZATION — maintainer-only experimental lab

Version candidate: alpha.17.1. This is not installed in the agent skill, not a CORE completion gate, not a repair authorization and not an aesthetic score. Two independently reviewed modules are preserved byte-for-byte from the BR02 validation archive (see atlas/SECTOR-RESEARCH.md).

- `lab.realization.evaluate(contract, rows)` evaluates explicit geometry/task requirements from supplied measurements. `compare(contract, before, after)` reports repairs, regressions and advisory losses; it does not authenticate inputs or grant write authority.
- `lab.realization_browser.collect_checked(project, run, contract, selectors, capture, executable=None, expected_integrity=None)` uses the existing LENS-bound source snapshot before and after collecting, with an empty private capture directory separate from project, RUN and repository. Pass canonical owned `Path` objects. It returns a report; the caller may save JSON in the evidence directory. `collect` is only for reviewed in-memory diagnostic variants; never relabel these as checked originals.
- `MORPHE-realization-contract-v1` defines 1–8 unique viewport widths, internal target fragment, optional composition (breakpoint, wide/narrow spatial relation and minimum horizontal gutter), optional nav height, required initial CTA widths and reduced-motion check.
- `MORPHE-realization-selectors-v1` maps explicit nav, primary, header and heading roles, plus wrapper/copy/media if composition is declared. The selector grammar is intentionally narrow. Do not infer selectors or requirements from arbitrary prose; maintainer review is required. Contracts must correspond to the actual approved brief/blueprint.
- The v1 browser collector supports visible static navigation and a native internal anchor only. Direct focus+Enter is not full keyboard traversal; a center hit is not a full occlusion test. Computed scroll-behavior is not complete motion accessibility. No external links, forms, arbitrary flows or collapsed menu contract. Offline interception and CSP are not an OS sandbox. Execute only reviewed synthetic bundles.

## Regression

`python3 -m unittest discover -s tests -v` runs offline tests and leaves the six DOM tests opt-in. With the existing Playwright environment, set `MORPHE_REALIZATION_DOM_TESTS=1` and `PLAYWRIGHT_BROWSERS_PATH` before running discovery using the environment's Python. Also run the existing Kilo gate/native and lab browser suites. BR02 provides exact intercepted delivery evidence for five known cases; the DOM tests use synthetic page content, not a substitute for BR02.

Keep evaluator results and supplemental checks separate. Compare only equivalent contracts, observations, bundles and runtimes; inspect advisory losses independently. No automatic promotion from a passing report. Future work: structured blueprint contract authoring and review, followed by broader task and interaction coverage.


## Alpha.17.1 publication — 2026-12-08

Published commit c3e7bbd5295fa56adb0f769e17118cd26f03fc7b on feat/m1-opencode-normalizer; package version 0.1.0-alpha.17.1. The maintainer reported 379/379 successful regression tests (300 Python including REALIZATION, 4 gate, 65 native, 10 browser). The first postflight failed closed because pnpm had generated an untracked 114-byte pnpm-lock.yaml. Its recorded SHA-256 was 17c814b167307942d3609c7b9d916ceddb85839573ab39baa114e30edb132a1a. The maintainer moved exactly that pinned file to private evidence, without adding it to the commit or changing ignore rules. Staged patch SHA-256 824148b438cbcf5328fb4929002da7d8b43707902540d947623cf6f4db867adb remained unchanged, final postflight passed against the pinned regression log, and normal push succeeded. GitHub commit file inventory and current package version independently checked; local filesystem and final tree hash are reported by maintainer. No new browser replay, model calls or production approval implied.

## SC01 — contract authoring and pre-write review (proposed, not implemented)

### Problem and design decision

Current CORE v6 synthesize() validates creative decisions, transitions through synthesized, immediately installs the plan, and transitions to planned. binding.authorize_path() then permits declared writes. The headless launcher expects complete first-pass implementation and treats failed tools as terminal trace failures. A review document added after this transition cannot establish a pre-write contract. A model-generated contract alone is not independent approval: the model can omit important requirements, select misleading roles, or narrow viewport coverage.

Use an explicit maintainer opt-in pilot and a two-phase lifecycle. Preserve existing v6 runs and behavior. Introduce a distinguishable new protocol version for the opt-in path so old installed CORE cannot silently interpret it. Do not silently migrate historical state. A subsequent integration must deliberately support that version in LENS snapshot and checked REALIZATION collection. No native approve capability exposed to the model; the existing one-shot headless launcher is not a valid runner for the paused mode until an independently reviewed two-phase launcher exists.

Proposed flow: PREPARED -> SYNTHESIZED_PENDING_CONTRACT_REVIEW -> PLANNED -> CHECKED -> REVIEWED -> CANDIDATE_PENDING_EXTERNAL_REVIEW. In the paused state, write/edit authorization, CHECK, REVIEW, FINISH, direct PLAN and resubmission must be denied. Store the validated synthesis, not a write-authorizing plan. The maintainer reviews an explicit contract and selector mapping before approving the exact synthesis and baseline. Approval and plan registration must be atomic under the RUN lock. Rejected proposals remain evidence; revisions require a fresh explicitly authorized run for the first pilot. No automatic approval, silent coercion, or automatic promotion.

### Contract provenance and authority

The maintainer defines an independent task floor at prepare time: agreed viewport pairs, required content and links, internal primary action and any mandatory visibility or motion requirements. Synthesis proposes additional implementation-specific relations, gutters and role selectors; it may choose no composition relation when appropriate. It cannot remove or weaken the task floor. Keep the existing REALIZATION contract and selector schemas for evaluation, reusing their validators rather than inventing a conflicting schema. Do not force an internal-anchor contract on unsupported page types. Explicit abstention is required for unsupported navigation or tasks. For the first pilot, static marketing pages with native internal anchors only.

Approval should bind a canonical digest of the brief, declared/protected baseline, task floor, synthesis, contract and selectors, plus project/run identity and protocol version. Keep a separate hash of exact approved JSON bytes for evidence transport. A reviewed mapping need not match an element before implementation because the DOM may not exist yet. At render time the collector verifies unique actual role matches, containment and activation; selector matching is not semantic correctness. No generic prose-to-contract extraction or autonomous semantic approval in SC01.

### Acceptance tests before any version bump

1. Existing v6 path remains unchanged; prior RUNs continue to be readable with their compatible runtime.
2. Opt-in requires a bound implementation run and synthesis; absent or malformed task floor fails closed.
3. Valid synthesis enters the paused state; no declared writes or later workflow operations are authorized before approval.
4. Wrong run, stale baseline, changed protected asset, invalid schema, changed synthesis digest, weaker task floor or incorrect approval digest are rejected without advancing state.
5. Valid explicitly reviewed approval atomically installs PLAN and pins the contract. The model has no native approval or replacement operation.
6. Repeat approval or attempted post-write contract change fails closed; checked collection requires the exact approved contract and role selectors.
7. Negative control: a generated DOM using a different wrapper or hiding a promised CTA still fails realization even if CSS tokens exist. Positive control: equivalent layout implemented using different CSS techniques passes the same geometric contract.
8. Unsupported tasks abstain; no claims of complete accessibility, security isolation or aesthetic validation.

First implement and test the paused state, schema validation and immutable approval binding in an isolated synthetic CLI experiment, then adapt native status/launcher and browser provenance in separate reviewed steps. Do not run a fresh model experiment until the pause and approval lifecycle is verified. This is cooperative enforcement within authorized CORE/native operations, not protection against arbitrary code running with the maintainer's OS privileges. Keep alpha.17.1 frozen until implementation and complete regression.
