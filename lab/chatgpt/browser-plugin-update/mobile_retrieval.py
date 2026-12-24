"""Local, noncanonical narrow observations. Never upgrade F4.7 evidence."""
from visual_retrieval import visual_plan, GASTRO, FURNITURE, MONITOR, alias

PROGRAM = ("culture", "event-program", "plan-visit")
# Reviewed in the synthetic F4.7 browser gallery, 2026-12-23.
# id, scope, role, public task, state, source, width, observation, constraint
MOBILE = (
    ("M48-01", GASTRO, "input", "date-selection", "open", "Salina", 320,
     "The month and cancel action fit with unavailable dates muted.",
     "Keep selected, unavailable and keyboard focus distinct. Check the shortest screen."),
    ("M48-02", GASTRO, "hero", "reservation-introduction", "default", "Salina", 390,
     "An arched image precedes time and date. The initial terrace suggested lodging.",
     "Check the subject against the service before choosing the crop."),
    ("M48-03", FURNITURE, "hero", "product-introduction", "default", "Nudo", 320,
     "The room crop cuts both ends of the sofa.",
     "Provide a complete product view. Do not stretch or recolor an unrelated variant."),
    ("M48-04", FURNITURE, "choice", "finish-selection", "default", "Nudo", 320,
     "The initial price follows the swatches below the opening.",
     "Keep price with product name before swatches and retain the photo finish label."),
    ("M48-05", MONITOR, "filters", "select-option", "open", "Pulso", 320,
     "The interval dialog separates current and unavailable options.",
     "On cancel preserve range, incident context and trigger focus."),
    ("M48-06", MONITOR, "incident", "alert-triage", "active", "Pulso / Caudal", 320,
     "Trend first pushes a degraded service below the plot. Caudal shows Investigate earlier.",
     "Keep severity and investigation before trend when triage is primary."),
    ("M48-07", PROGRAM, "hero", "program-introduction", "default", "Onda", 390,
     "A poster heading and immersive image lead into two performance dates.",
     "Keep date, venue and agenda reachable. Test independent saved states."),
    ("M48-08", PROGRAM, "choice", "select-performance", "default", "Onda", 320,
     "Two inline dates precede the separate agenda button.",
     "Avoid a hidden menu for two short dates. Verify wrap and keyboard selection."),
)

def mobile_plan(records, references, patterns, context, inventory):
    previous = visual_plan(records, references, patterns, context, inventory)
    scope = tuple(alias(context[k]) for k in ("sector", "page_type", "intent"))
    regions = []
    for item, prior in zip(inventory, previous["visual_retrieval"]["regions"]):
        state = item["state"]
        task = item.get("public_visual_task")
        approved = (context.get("public_context_confirmed") is True and
                    item["device"] == item.get("public_device") == "narrow" and
                    item.get("public_state") == state and isinstance(task, str))
        hits = []
        if approved:
            for key, match, role, code, phase, source, width, note, check in MOBILE:
                if (scope, prior["role"], task, state) == (match, role, code, phase):
                    hits.append(dict(id=key, source=source, observed_width=width,
                                     observation=note, check=check, kind="synthetic-local"))
        regions.append(dict(section_id=prior["section_id"], targets=hits,
                            external_visual_gap=prior["exact_visual_gap"],
                            public_query=None, quality_verified=False))
    return {**previous, "mobile_retrieval": dict(schema="morphe.atlas.mobile/1", regions=regions)}

def continuity(required, alternatives, chosen):
    """Compare ordered region IDs and interaction outcomes, never style labels."""
    errors = []
    def valid(xs):
        return (isinstance(xs, list) and bool(xs) and
                all(isinstance(x, str) and x.strip() == x and x for x in xs)
                and len(xs) == len(set(xs)))
    if (not isinstance(required, dict) or
        not all(valid(required.get(k)) for k in ("regions", "flows", "first_view")) or
        not set(required["first_view"]) <= set(required["regions"]) or
        not isinstance(alternatives, list) or len(alternatives) < 2 or
        type(chosen) is not int or not 0 <= chosen < len(alternatives)):
        return dict(errors=["invalid inventory or selection"], quality_verified=False)
    signatures = set()
    for i, candidate in enumerate(alternatives):
        if not isinstance(candidate, dict):
            errors.append("invalid alternative")
            continue
        if not valid(candidate.get("flows")) or not set(required["flows"]) <= set(candidate["flows"]):
            errors.append("missing flow")
        signature = []
        for device in ("wide", "narrow"):
            order = candidate.get(device)
            if not valid(order) or set(order) != set(required["regions"]):
                errors.append("region mismatch")
                continue
            signature.append(tuple(order))
            if i == chosen:
                visible = candidate.get(device + "_visible")
                if (not valid(visible) or not set(visible) <= set(order)
                        or not set(required["first_view"]) <= set(visible)):
                    errors.append("priority below fold: " + device)
        signature = tuple(signature)
        if signature in signatures:
            errors.append("same reading order")
        signatures.add(signature)
    return dict(errors=errors, quality_verified=False)
