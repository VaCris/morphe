"""F4.6 additive identity/section advisory, no visual inference or external egress."""
from contextual_geometry import alias
from state_retrieval import state_plan, MONITOR, CULTURE

BEAUTY=("fashion-beauty","campaign-landing","discover-collection")
ARCH=("architecture","portfolio-index","browse-projects")
# Exact context + role + semantic purpose. Reviewed public text 2026-12-23.
# Text cues are not permission to copy another identity, visual assets or layout.
ROUTES=(
 ("ID-01",BEAUTY,"identity","brand-recognition","page-text","https://www.chanel.com/us/fragrance-beauty/holiday-gift-ideas/holiday-makeup-look/","Collection naming and authored finish vocabulary; not typography or brand rules."),
 ("ID-02",CULTURE,"identity","brand-recognition","page-text","https://www.moma.org/calendar/exhibitions/5678","Institution, exhibition title and date separate event identity from venue; no inspected typography."),
 ("ID-03",MONITOR,"identity","brand-recognition","sector-documentation","https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/configure-panel-options/","Titles and descriptions communicate panel purpose; adjacent functional identity cue, not dashboard branding."),
 ("ID-04",MONITOR,"records","service-status-list","sector-documentation","https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/table/","Column labels, value mappings and responsive width guidance; not observed service list or alert filtering."),
 ("ID-05",ARCH,"identity","brand-recognition","adjacent-page-text","https://www.oma.com/office","Practice scope and discipline provide positioning vocabulary; office page not portfolio identity visual evidence."),
 ("ID-06",ARCH,"hero","practice-introduction","adjacent-page-text","https://www.oma.com/office","Concise practice introduction describes architecture and urbanism; not a portfolio hero or its composition."),
)
DEVICES=("responsive","narrow","wide")
def identity_plan(records,references,patterns,context,inventory):
    old=state_plan(records,references,patterns,context,inventory)
    match=tuple(alias(context[k]) for k in ("sector","page_type","intent"))
    regions=[]
    for prior,item in zip(old["state_retrieval"]["regions"],inventory):
        code=item.get("public_identity_task")
        ok=(context.get("public_context_confirmed") is True and isinstance(code,str)
            and item["state"]=="default" and item.get("public_state")=="default"
            and item["device"] in DEVICES and item.get("public_device")==item["device"])
        targets=[dict(id=rid,kind=kind,url=url,observation=note,reviewed="2026-12-23",
                      exact_visual=False,interaction_verified=False,rights="unverified")
                 for rid,scope,role,task,kind,url,note in ROUTES
                 if ok and (match,prior["role"],code)==(scope,role,task)]
        regions.append(dict(section_id=prior["section_id"],role=prior["role"],targets=targets,
                            exact_visual_gap=True,interaction_gap=True,quality_verified=False,
                            public_query=" ".join((*match,prior["role"],code,"default",item["device"])) if targets else None))
    return {**old,"identity_retrieval":{"schema":"morphe.atlas.identity-retrieval/1","regions":regions,"quality_verified":False}}

DIMENSIONS=("display_type","body_type","palette_roles","opening_structure","reading_order","surface_strategy","media_policy")
def direction_review(brief,directions,selected):
    """Declared alternatives check, never aesthetic or proof of model diversity."""
    errors=[]
    if not isinstance(directions,list) or len(directions)<2: return {"errors":["two directions required"],"quality_verified":False}
    names=set()
    for d in directions:
        if not isinstance(d,dict): return {"errors":["invalid direction"],"quality_verified":False}
        name=d.get("name")
        if not isinstance(name,str) or not name.strip() or name in names:errors.append("unique direction names required")
        else:names.add(name)
        if d.get("primary_task")!=brief.get("primary_task") or d.get("content_ids")!=brief.get("content_ids"):errors.append("scope or content changed")
        for k in (*DIMENSIONS,"rationale","tradeoff","verification"):
            if not isinstance(d.get(k),str) or not d[k].strip():errors.append("missing "+k)
    if selected not in names:errors.append("selected direction missing")
    chosen=next((d for d in directions if d.get("name")==selected),None)
    if chosen:
        for d in directions:
            if d is chosen:continue
            if all(str(d.get(k,"")).strip().casefold()==str(chosen.get(k,"")).strip().casefold() for k in ("opening_structure","reading_order","surface_strategy")):
                errors.append("cosmetic-only alternative")
    return {"errors":errors,"quality_verified":False,"status":"blocked" if errors else "structural_checks_passed","independent_model_review":"pending","human_review":"pending"}
