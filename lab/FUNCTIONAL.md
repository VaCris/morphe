# Alpha.11 — Functional Evidence pilot

This maintainer-only evaluator complements CORE and Execution Intelligence; it never changes the installed skill, CORE schema, bound state, or candidate source. It reads the three declared files and checked fingerprints of a version 6 implementation, with no protected paths, and compares source and state digests before and after a completed evaluation. It does not verify the binding registry or approve a production release. Keep private inputs and reports outside the public checkout.

## Scope and operation

Python 3.10+ with optional Playwright 1.57.0 and an existing compatible Chromium executable (tested Chromium 144.0.7559.96). Install browser tooling only with explicit maintainer approval, preferably in a separate private virtual environment. The evaluator does not install dependencies or launch a model. Run only previously reviewed, synthetic local HTML/CSS/JS. Offline browser contexts, route abort and a restrictive document CSP reduce network exposure, but this is not an OS sandbox; use a separately isolated machine or environment for untrusted code. No automatic browser downloads.

    python -m lab.functional --project /canonical/private/project --run /canonical/private/run --adapter text-table --chromium /path/to/chromium --trusted-local

Exit 0: tested checks pass (not production approval); exit 1: at least one tested check fails; exit 2: blocked or unsupported. Exceptions block the evaluation rather than claiming a pass. Reports are JSON to stdout; redirect to a new private file if persistence is authorized. No screenshot capture or automatic upload.

The initial pilot supports two explicit historical PULSE adapters: list-canvas and text-table. Choose the adapter after inspecting the interface; do not guess from the experimental condition. The in-memory delivery substitutes the two exact direct links with inline resource content and injects CSP. This evaluates the known self-contained synchronous fixture, not actual HTTP serving, module execution, general CSS/JS imports or arbitrary framework apps. Unsupported resource formats are refused. Browser interactions run at 1440x900; the 390x844 and 320x568 mobile emulations check layout viewport, scale and document overflow only. One keyboard select interaction is exercised, not a complete accessibility audit.

CR-012 and CR-013 here are scenario-specific evidence identifiers, not universal CORE source rules. Expected service rows, missing measurement, status filter, independent time window and trend preservation are checked against the shared PULSE brief. Text trend adapters compare six exact relative interval/unit/value tuples, forward or reversed. Canvas adapter observes labels and marker draw coordinates from actual execution; exact series values are blocked because coordinates alone do not establish their meaning. No injection of telemetry or impossible empty filter. Relative-time explanation, summary semantics, empty results with different fixtures, HTTP delivery, complete contrast/accessibility, visual quality and independent review remain pending.

## Observed exploratory replay

The maintainer's LAB-R01B completed the authorized recovery lifecycle in two invocations with the same session, first-pass incomplete and final candidate pending external review. This supports a single deliberately staged recovery case, not general reliability.

For PULSE alpha.10.1 the six supplied original source hashes were verified against checked fingerprints. Temporary reconstructed copies used corresponding state data with the project path adjusted to the temporary directory. Actual Chromium replay of the final evaluator: list-canvas 20 pass, 12 fail, 3 blocked; text-table 27 pass, 2 fail. Counts are not comparable scores because the adapters have different evidence granularity. Control fails initial time labels, canvas bounds, specific filters and the six-hour interaction with a runtime exception. Treatment passes these tested text/data behaviors but uses a 980px mobile layout viewport at both narrow sizes. Both fail the partial contract. No causal or creative superiority is established.

## Verification

    python -m unittest discover -s tests -p test_functional.py -v
    MORPHE_CHROMIUM=/path/to/chromium python -m unittest lab.test_functional_browser -v

Seven isolated standard-library unit tests and two optional synthetic browser integration tests passed in the authoring environment. Full repository regression and replay against original local RUN directories are pending. Keep the full baseline protocol and frozen experiments unchanged. Do not pool assisted with first-pass samples.

## Maintainer replay — LAB-F01 (2026-12-06)

The original alpha.10.1 PULSE projects were evaluated without reconstruction on Ubuntu 26.04.1, Python 3.14.4, Playwright 1.61.0 and Chromium Headless Shell 149.0.7827.55. The maintainer reported 195 Python, four gate, 59 native and two optional browser tests passing (260 distinct tests). Both historical runs returned exit 1: control 20 pass / 12 fail / 3 blocked; treatment 27 pass / 2 fail. Control reproduced incorrect initial time labels, off-canvas markers, three broken specific filters and JavaScript exceptions. Treatment reproduced a 980px layout viewport at 390px and 320px mobile widths. All six original source digests and both CORE state digests remained unchanged. This independently reproduces the earlier partial evaluation; neither product is approved. Private traces and paths remain outside Git. No full accessibility, actual HTTP delivery or visual review claim is made.
