"""Structural review of declared F4.1 design evidence, not an aesthetic validator."""
from section_context import nonempty

# New contracts deliberately only exist in the experimental portable adapter.
def review(plan, design):
    errors, warnings = [], []
    def need(condition, msg):
        if not condition:
            errors.append(msg)
    identity = design.get("identity", {})
    for k in ("positioning", "audience", "concept", "composition", "color_roles", "typography_roles", "media_strategy"):
        need(nonempty(identity.get(k)), "identity: " + k)
    rows = design.get("sections", [])
    planned = {r["id"]: r for r in plan["rows"]}
    actual = [r.get("id") for r in rows]
    need(len(actual) == len(set(actual)) and set(actual) == set(planned), "section coverage differs from inventory")
    for r in rows:
        ident = r.get("id")
        if ident not in planned:
            continue
        for k in ("decision", "reason", "verification"):
            need(nonempty(r.get(k)), f"{ident}: {k}")
        status = r.get("evidence_status")
        need(status in ("research_pending", "original_hypothesis", "text_context", "observed_section"), f"{ident}: evidence status")
        refs = r.get("observations", [])
        if status in ("research_pending", "original_hypothesis"):
            need(not refs, f"{ident}: unsupported observation")
        else:
            need(bool(refs), f"{ident}: missing observation")
        for obs in refs:
            need(not str(obs.get("id", "")).startswith("SRC-"), f"{ident}: discovery lead is not observation")
            need(obs.get("section_id") == ident, f"{ident}: cross-section observation")
            need(obs.get("kind") in ("text", "visual", "interaction"), f"{ident}: evidence type")
            if status == "observed_section":
                need(obs.get("kind") in ("visual", "interaction"), f"{ident}: text is not visual observation")
            if status == "text_context":
                need(obs.get("kind") == "text", f"{ident}: wrong evidence kind")
            need(all(nonempty(obs.get(k)) for k in ("url", "observation", "principle", "adaptation", "limit")), f"{ident}: transfer trace")
        if status in ("research_pending", "original_hypothesis", "text_context"):
            warnings.append(f"{ident}: visual section evidence pending")
    typography = design.get("typography", {})
    need(nonempty(typography.get("role")), "type: missing role")
    candidates = typography.get("candidates", [])
    names = [c.get("family") for c in candidates]
    protected = typography.get("protected_family")
    if protected:
        need(len(candidates) >= 2 and all(c.get("family") == protected for c in candidates)
             and len({c.get("treatment") for c in candidates}) == len(candidates)
             and all(nonempty(c.get("treatment")) for c in candidates), "type: compare distinct treatments of protected family")
    else:
        need(len(candidates) >= 2 and len(set(names)) == len(names), "type: compare at least two distinct candidate families")
    for c in candidates:
        need(all(nonempty(c.get(k)) for k in ("family", "reason", "license_status", "fallback")), "type: candidate reason, license and fallback")
        need(c.get("license_status") in ("local_only", "verified_for_distribution", "unknown"), "type: invalid license status")
    choice = typography.get("selected", {})
    need(choice.get("family") in names and nonempty(choice.get("reason")), "type: selection rationale")
    if choice.get("family") in ("system-ui", "sans-serif", "serif"):
        need(nonempty(choice.get("platform_reason")), "type: generic family requires contextual rationale")
    if protected:
        need(choice.get("family") == protected, "type: protected family changed")
    if choice.get("distributed"):
        need(any(c.get("family")==choice.get("family") and c.get("license_status")=="verified_for_distribution" for c in candidates), "type: distribution license not verified")
    fonts = typography.get("render_checks", [])
    if fonts:
        need({v.get("width") for v in fonts} >= {320,390,768,1440}, "type: missing viewport")
        for v in fonts:
            need(v.get("actual_family") == choice.get("family") or (v.get("actual_family") == choice.get("allowed_fallback") and nonempty(v.get("fallback_reason"))), "type: undeclared fallback")
            need(v.get("glyphs_checked") is True and v.get("overflow") is False, "type: glyphs or overflow not checked")
    else:
        warnings.append("type: actual platform fonts and viewports pending")
    directions = design.get("directions", [])
    need(len(directions) >= 2, "compare materially distinct directions")
    for d in directions:
        need(all(nonempty(d.get(k)) for k in ("id", "reading_path", "focal_content", "relations", "tradeoff")), "direction: missing mechanism")
    need(len({d.get("id") for d in directions}) == len(directions), "duplicate direction")
    if directions and len({(d.get("reading_path"),d.get("focal_content"),d.get("relations")) for d in directions}) < len(directions):
        need(nonempty(design.get("repetition_reason")), "repetition requires structural review")
        warnings.append("repeated structure: human review required")
    need(design.get("selected_direction") in {d.get("id") for d in directions} and nonempty(design.get("selection_reason")), "direction selection rationale")
    # Never equate declared records (including render check claims) with live QA.
    return {"schema":"morphe.f41.preflight/1", "status":"blocked" if errors else "structural_checks_passed",
            "errors":errors,"warnings":warnings,"quality_verified":False,"human_review":"pending"}
