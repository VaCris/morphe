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
