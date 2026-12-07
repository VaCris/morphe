# LENS v1 — rendered evidence pilot

Status: alpha.15 candidate, maintainer-only, optional Chromium/Playwright. Not installed into the agent skill, not an automatic repair tool, not a CORE completion gate. The historical PULSE functional evaluator remains unchanged.

## Invocation

From the checkout with the existing Playwright environment:
```sh
python -m lab.lens --trusted-local --project "$PROJECT" --run "$RUN" --output "$EMPTY_PRIVATE_DIR" --contract "$FILTER_JSON"
```

Use only explicitly reviewed local synthetic source. Execute in an isolated environment without secrets or privileged access. Use a foreground time limit (e.g. GNU timeout) for browser runs. No automatic package/browser installation. Optional --chromium selects an existing executable. The output directory must be canonical, private, empty, user-owned and disjoint from the checkout, project and RUN. The RUN must be the currently bound CORE v6 implementation, checked/reviewed/candidate with no blockers. Exactly index.html, style.css, script.js are supported; optional protected image trees are bounded and fingerprinted. Non-image protected files are refused in this pilot.

LENS serves only the fingerprinted in-memory bundle through Playwright's exact URL interception at morphe.invalid; there is no live server. Offline context, CSP, blocked service workers and WebSockets reduce accidental networking but are not a security boundary. Only intercepted denied requests are counted; a CSP-blocked request may never reach interception. This delivery mode is not production HTTP validation. Generated scripts must not be treated as trusted merely because CORE passed. The browser itself can fail or be unavailable. No fallback that silently changes delivery mode.

The optional contract is a separate maintainer-authored JSON file:
```json
{"initial":"All","states":{"All":["Record A","Record B"],"Ready":["Record B"],"Needs action":["Record A"]}}
```
Only native button filters with exclusive aria-pressed and exact visible item labels are supported initially. This is not a generic tab, menu or grid contract. No contract means filter behavior remains pending. Enter and Space are exercised via direct focus, not a complete Tab or assistive technology traversal.

Report fields include checked fingerprints before/after, state hash, contract hash, browser versions, viewport geometry, document overflow, visible IMG load state and proportions, internal scroll regions, candidate clipping by hidden/clip ancestors, contract visibility and selection, intercepted denied requests and viewport screenshots with hashes. Geometry is bounded to 5000 elements, candidate lists to 100; unscanned nodes prevent a complete image check. Internal scroll is not automatically a failure. Clipping is heuristic: transforms, intentional crops, masks, text fragments and paint can require human inspection. No blanket claims of correct responsive layout, contrast, access, or aesthetics. A pass means only the explicit checks passed; pending review remains. Exit 0=pass, 1=fail, 2=blocked; completion_allowed remains false. Original projects, state and protected files are not changed by evaluator; reviewed scripts run in isolated browser context. The before/after fingerprint check is not a general filesystem security guarantee.

## Tests

```sh
python3 -m unittest discover -s tests -p test_lens.py -v
python -m unittest lab.test_lens_browser -v
```

Browser tests use authored minimal synthetic fixtures for C01 figure margin clipping, contradictory pressed/selected state despite correct visible items, and O01 narrow document overflow versus intentional internal scroll. Fixture screenshots and private historical runs stay outside the public checkout. The browser integration must be executed locally; navigation to the intercepted origin was blocked by administrator policy in the assistant's environment.

## Historical evidence and interpretation

Alpha.14 regression: 275 unique tests passed. In the C01 alpha.13.1 vs alpha.14 pair both rendered filters displayed the expected titles, but alpha.13.1 invoked a forbidden bash tool (trace refused), and alpha.14 retained contradictory ARIA attributes and figure-margin clipping. Source tokens alone did not establish effective container queries. O01-R01 (300 s) timed out for both; the control remained prepared and the treatment wrote HTML only. O01-R02 (900 s, reversed order) accepted both on first pass without assistance (380.102 s control, 318.613 s treatment). Independent isolated in-memory browser evaluation found both had correct filtering and pressed state at 1440, 390 and 320 CSS px, but the control had 16 px document overflow at narrow widths. Treatment required more intentional table scroll. Those observations are not a general superiority claim. New LENS tests have not yet run in the maintained checkout. Repeat historical evaluation without regenerating or modifying the outputs; preserve the original launcher refusals. No promotion.
