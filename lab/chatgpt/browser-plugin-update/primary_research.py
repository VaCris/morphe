"""F4.9 primary text routes. Offline evidence only."""
from mobile_retrieval import mobile_plan, alias, GASTRO, FURNITURE, PROGRAM, MONITOR
from state_retrieval import DEVICES

REVIEWED = "2026-12-23"
WAI = "https://www.w3.org/WAI/"
ROUTES = (
 ("R49-01", GASTRO,"hero","reservation-introduction","default","service",
  "https://centralrestaurante.com.pe/en/reservations",
  "Experiences have different durations and booking constraints.",
  "Expose the actual service duration and party limits before selection. Never inherit the example limits."),
 ("R49-02", GASTRO,"input","date-selection","open","pattern",
  WAI+"ARIA/apg/patterns/dialog-modal/examples/datepicker-dialog/",
  "The example focuses the selected or current date when opened.",
  "Test calendar keys, dismissal and trigger focus. Review touch support separately."),
 ("R49-03", FURNITURE,"hero","product-introduction","default","product",
  "https://professionals.muuto.com/product/Cover-Lounge-Chair/",
  "The product description identifies material and shape. Dynamic variant fields were unresolved.",
  "Check full silhouette against the actual asset. Do not infer live prices or variant behavior."),
 ("R49-04", FURNITURE,"choice","finish-selection","selected","pattern",
  WAI+"ARIA/apg/patterns/radio/",
  "Single-choice groups outside toolbars support arrow selection.",
  "Verify the selected value, price and photo label together. No sector-specific evidence of the change."),
 ("R49-05", MONITOR,"incident","alert-triage","active","operations",
  "https://sre.google/sre-book/monitoring-distributed-systems/",
  "Symptoms and suspected causes answer different operational questions.",
  "Lead with affected service, impact and investigation. Keep unconfirmed causes separate."),
 ("R49-06", PROGRAM,"hero","program-introduction","default","calendar",
  "https://www.moma.org/calendar/",
  "Programme entries connect title, time, location and event type.",
  "Preserve location and admission constraints when narrowing the listing."),
 ("R49-07", PROGRAM,"choice","select-performance","default","calendar",
  "https://www.metmuseum.org/events",
  "Event listings identify date, time and venue.",
  "Disambiguate repeated titles before saving. This is not evidence of saved-state interaction."),
)
CHECKS = (
 ("Reflow", "reflow", "At 320 CSS px check for lost content or two-axis scrolling. Document necessary two-dimensional exceptions."),
 ("Target size", "target-size-minimum", "Check 24 by 24 CSS px or an applicable exception, including spacing. Measure the actual hit area."),
 ("Keyboard focus", "focus-not-obscured-minimum", "Check that author content never fully covers a focused component. Prefer complete visibility."),
)
def primary_plan(records, references, patterns, context, inventory):
    old = mobile_plan(records, references, patterns, context, inventory)
    scope = tuple(alias(context[k]) for k in ("sector","page_type","intent"))
    regions = []
    for item, prior in zip(inventory, old["visual_retrieval"]["regions"]):
        hits = []
        task = item.get("public_visual_task")
        if (context.get("public_context_confirmed") is True and isinstance(task,str)
            and item["device"] in DEVICES and item["device"] == item.get("public_device")
            and item["state"] == item.get("public_state")):
            for key, match, role, code, state, kind, url, note, check in ROUTES:
                if (scope,prior["role"],task,item["state"]) == (match,role,code,state):
                    hits.append(dict(id=key,kind=kind,url=url,reviewed=REVIEWED,
                        observation=note,check=check,visual_observed=False,interaction_verified=False))
        regions.append(dict(section_id=prior["section_id"],targets=hits,public_query=None,
                            external_visual_gap=prior["exact_visual_gap"]))
    return {**old,"primary_research":dict(schema="morphe.atlas.primary/1",regions=regions)}
