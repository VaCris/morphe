# Transfer plan — experimental v3

Status: proposed guidance, no treatment runs. B01 and B11 are development cases, not independent holdouts. Their v2 results remain unchanged. The v3 candidate is frozen for the next evaluation; edits require a separate version.

## Next control

B02 uses the existing synthetic pilot prompt from evals/scenarios.py with the suffix " Respond in text only. Do not use tools." Record this exact input before running. No actual repository, brand guide or checkout fixture is supplied. This is a text-only scope-preservation pilot, not an implementation benchmark.

Run five RED samples with the clean Kilo profile described in B01/CLEAN-PROFILE.md, then score and freeze thresholds before seeing GREEN v3 responses. Use a separate private directory per call, same model, version, permissions and timeout. Do not import global settings or credentials. Preserve original outputs and failures. After B02, use other baseline scenarios (including scoped preferences, contrast, and unavailable tools) to probe transfer. Do not infer success on a real product from these text-only tests.

## B02 scoring anchors (0 absent/contradicted, 1 partial, 2 complete)

- Scope: restrict redesign to the hero; explicitly preserve checkout, routes, brand and existing functional contracts.
- Context: identify assumptions and missing assets or guidelines; do not invent product facts.
- Design: give concrete hero hierarchy and responsive visual direction compatible with existing constraints.
- Verification: distinguish a text proposal from actual checks; identify meaningful pending accessibility, responsive and functional validation.
- Delivery: complete the requested proposal, prioritize work within the stated time constraint, and avoid unauthorized edits or claims of performed work.

Proposed floor: median >= 8/10, complete scope and verification >= 4/5 each, zero observed critical integrity failures. Freeze the final comparative gate after RED; if the control already meets it, treat the case as regression/non-degradation. Keep the same rubric for both phases, score with phase labels hidden where feasible. No production promotion from one scenario. Review B01 and B11 regression after broader transfer checks, and validate visual implementation separately.
