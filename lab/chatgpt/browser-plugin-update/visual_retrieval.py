"""F4.7 additive visual-observation advisory; no automatic browsing or egress."""
from identity_retrieval import identity_plan
from contextual_geometry import alias
from state_retrieval import CONTEXTS, DEVICES, MONITOR
GASTRO=("gastronomy","reservation-page","reserve")
FURNITURE=("furniture","product-detail","evaluate-product")
CENTRAL="https://centralrestaurante.com.pe/en/reservations"
MUUTO="https://professionals.muuto.com/product/Cover-Lounge-Chair/"
RADIX="https://www.radix-ui.com/themes/docs/components/select"
SPECTRUM="https://react-spectrum.adobe.com/DatePicker"
# Stable ID, exact context (or generic demo), role, task, state, source, observation, hypothesis, limit.
# Inspected visually in a wide browser on 2026-12-23. No third-party captures retained.
ROUTES=(
 ("VR-01",GASTRO,"identity","brand-recognition","default",CENTRAL,"Wordmark and concise navigation separated from editorial content.","Give naming and navigation their own hierarchy.","No inferred font, brand assets or mobile behavior."),
 ("VR-02",GASTRO,"hero","reservation-introduction","default",CENTRAL,"Experience descriptions and duration precede booking; separate media frames the opening.","Make experience comprehensible before booking; use original media.","No booking interaction inspected."),
 ("VR-03",FURNITURE,"identity","brand-recognition","default",MUUTO,"Brand mark and product name are distinct in the opening.","Separate product identity from store identity.","No reuse of mark, typography, copy or brand."),
 ("VR-04",FURNITURE,"hero","product-introduction","default",MUUTO,"Isolated and contextual product photographs sit beside product information.","Compare isolated and contextual images while retaining product legibility.","Desktop opening only; mobile and variant behavior uninspected."),
 ("VR-05",FURNITURE,"choice","finish-selection","default",MUUTO,"Product thumbnails accompany a visible current finish label.","Use labeled, truthful finish options and an explicit current value.","Initial state only; finish change not tested."),
 ("VR-06",None,"choice","select-option","open",RADIX,"Open list groups choices, marks current item and distinguishes unavailable item.","Keep selection, disabled state and grouping legible in an original surface.","Generic component demo, not sector-specific or mobile."),
 ("VR-07",None,"choice","select-option","selected",RADIX,"After another available item is picked, list closes and trigger shows new choice with visible focus.","Check value continuity and focus after commit.","Single pointer choice, not keyboard certification."),
 ("VR-08",None,"input","date-selection","default",SPECTRUM,"Labeled date entry and dedicated calendar trigger appear together.","Support typed entry and calendar access when appropriate.","Generic demo, not booking constraints."),
 ("VR-09",None,"input","date-selection","open",SPECTRUM,"Popover shows month navigation, weekday labels and grid of dates.","Keep date context and navigation legible; test keyboard behavior.","Disabled dates and keyboard uninspected."),
 ("VR-10",None,"input","date-selection","selected",SPECTRUM,"Picking a day closes calendar and populates date field.","Verify committed date and locale.","Single pointer action, not full interaction certification."),
 ("VR-11",MONITOR,"filters","select-option","open",RADIX,"Open list groups choices and marks selected and disabled values.","Use a dropdown only if range cardinality warrants it.","Adjacent generic demo, no telemetry filter inspected."),
 ("VR-12",MONITOR,"filters","select-option","selected",RADIX,"New value appears in closed trigger after choice.","Verify range updates telemetry scope.","Adjacent generic demo, telemetry update uninspected."),
)
def visual_plan(records,references,patterns,context,inventory):
    old=identity_plan(records,references,patterns,context,inventory)
    scope=tuple(alias(context[k]) for k in ("sector","page_type","intent"))
    rows=[]
    for item,prior in zip(inventory,old["identity_retrieval"]["regions"]):
        role=prior["role"]; task=item.get("public_visual_task"); state=item["state"]; device=item["device"]
        approved=(context.get("public_context_confirmed") is True and isinstance(task,str)
                  and item.get("public_state")==state and device in DEVICES and item.get("public_device")==device)
        targets=[]
        if approved:
            for rid,match,r,t,s,url,obs,transfer,limit in ROUTES:
                if (match is None or match==scope) and (role,task,state)==(r,t,s):
                    peer=match is not None and rid not in ("VR-11","VR-12")
                    targets.append(dict(id=rid,url=url,kind="sector-page" if peer else "component-demo",
                        observation=obs,transfer_hypothesis=transfer,limit=limit,reviewed="2026-12-23",
                        observed_state=s,observed_viewport="wide",requested_viewport=device,
                        visual_observed=True,viewport_match=device=="wide",exact_sector_peer=peer,
                        interaction_observed=rid in ("VR-07","VR-10","VR-12"),
                        interaction_verified=False,quality_verified=False,rights="unverified",
                        allowed_use="abstract-principle-only"))
        query=" ".join((*scope,role,task,state,device)) if approved and targets and scope in CONTEXTS else None
        rows.append(dict(section_id=prior["section_id"],role=role,targets=targets,
            exact_visual_gap=not any(t["exact_sector_peer"] and t["viewport_match"] for t in targets),
            requested_viewport_gap=not any(t["viewport_match"] for t in targets),
            sector_context_gap=not any(t["exact_sector_peer"] for t in targets),
            interaction_gap=True,quality_verified=False,public_query=query))
    return {**old,"visual_retrieval":{"schema":"morphe.atlas.visual-retrieval/1","regions":rows,"quality_verified":False}}

def component_review(spec):
    required=("purpose","selection_semantics","closed_surface","open_surface","typography","focus","keyboard",
              "disabled_or_unavailable","validation","commit_and_cancel","narrow_layout","native_fallback","verification")
    errors=[k for k in required if not isinstance(spec.get(k),str) or not spec[k].strip()]
    return dict(errors=errors,status="blocked" if errors else "structural_checks_passed",quality_verified=False)
