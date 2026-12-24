"""F4.5 opt-in state-aware advisory; no crawl, automatic egress or evidence promotion."""
from contextual_maturity import research_plan, TARGETS
from contextual_geometry import alias

MONITOR = ("infrastructure-monitoring","operations-dashboard","monitor-health")
CULTURE = ("arts-culture","exhibition-page","discover-exhibition")
CONTEXTS = frozenset(tuple(t[:3]) for t in TARGETS)
DEVICES = ("responsive","narrow","wide","tablet")
# Stable route IDs, scope, role, task code, actual/public state, source kind, URL, reviewed observation.
# None scope is strictly functional guidance, never a sector peer.
G = "https://grafana.com/docs/grafana/latest/"
W = "https://www.w3.org/WAI/"
ROUTES = (
 ("ST-01",MONITOR,"incident","alert-triage",("default","active","recovering","no-data","error"),"sector-documentation",G+"visualizations/panels-visualizations/visualizations/alert-list/","Distinguishes firing, pending, recovering, normal, no data and error."),
 ("ST-02",MONITOR,"records","alert-filter",("default","filtered","empty"),"sector-documentation",G+"visualizations/panels-visualizations/visualizations/alert-list/","Alert filtering by name, label and state; zero-instance behavior. Not generic service records."),
 ("ST-03",MONITOR,"detail","alert-detail",("default","open"),"sector-documentation",G+"alerting/monitor-status/view-alert-state/","Rule and instance details, health and history; no observed modal behavior."),
 ("ST-04",CULTURE,"choice","visit-information",("default",),"adjacent-sector-page","https://www.moma.org/visit/","Admission, hours and ticket entry; no observed slot picker or reservation."),
 ("ST-05",None,"input","form-entry",("default","editing"),"functional-guidance",W+"tutorials/forms/validation/","Input constraints and accessible validation guidance; not a newsletter reference."),
 ("ST-06",None,"input","form-entry",("invalid","success"),"functional-guidance",W+"tutorials/forms/notifications/","Correctable errors and submission feedback."),
 ("ST-07",None,"validation-error","form-entry",("invalid",),"functional-guidance",W+"tutorials/forms/notifications/","Field and overall validation feedback."),
 ("ST-08",None,"confirmation","form-entry",("success",),"functional-guidance",W+"tutorials/forms/notifications/","Clearly indicate successful submission."),
 ("ST-09",None,"choice","single-choice",("default","selected","unselected"),"functional-guidance",W+"ARIA/apg/patterns/radio/","Exclusive selection and keyboard behavior; only for genuine radio-group semantics."),
 ("ST-10",None,"detail","modal-detail",("default","open","closed"),"functional-guidance",W+"ARIA/apg/patterns/dialog-modal/","Modal focus containment, dismissal and focus restoration; not a mandate to use a modal."),
 ("ST-11",None,"empty","result-status",("empty",),"functional-guidance",W+"WCAG22/Understanding/status-messages.html","Announce result-count or no-result status without moving focus; no visual template."),
 ("ST-12",None,"records","result-status",("loading","filtered","empty","error"),"functional-guidance",W+"WCAG22/Understanding/status-messages.html","Status messages communicate progress, results and errors without unnecessary focus changes."),
 ("ST-13",None,"filters","result-status",("filtered","empty"),"functional-guidance",W+"WCAG22/Understanding/status-messages.html","Announce updated result counts and no-result feedback."),
)
def state_plan(records,references,patterns,context,inventory):
    """Add one lane per actual section. Legacy results remain untouched and local-only."""
    old=research_plan(records,references,patterns,context,inventory)
    match=tuple(alias(context[k]) for k in ("sector","page_type","intent"))
    regions=[]
    for row,item in zip(old["contextual_maturity"]["regions"],inventory):
        role=row["role"]; state=item["state"]; task=item.get("public_task_code")
        approved=(context.get("public_context_confirmed") is True and
                  isinstance(task,str) and item.get("public_state")==state and
                  item.get("public_device")==item["device"] and item["device"] in DEVICES)
        targets=[]
        if approved:
            for rid,scope,r,t,states,kind,url,note in ROUTES:
                if (scope is None or scope==match) and (role,task)==(r,t) and state in states:
                    targets.append(dict(id=rid,kind=kind,url=url,observation=note,reviewed="2026-12-23",
                        visual_verified=False,interaction_verified=False,rights="unverified"))
        targets.sort(key=lambda t:(t["kind"]=="functional-guidance",t["id"]))
        # Fixed vocabulary only. Unknown contexts never sent; no user text or brand/audience is copied.
        # Functional guidance works locally for unknown sectors, without a query suggestion.
        known_task=any(r==role and t==task and state in states for _,_,r,t,states,*_ in ROUTES)
        query=" ".join((*match,role,task,state,item["device"])) if approved and known_task and match in CONTEXTS else None
        regions.append(dict(section_id=row["section_id"],role=role,targets=targets,
            sector_context_gap=not any(t["kind"]!="functional-guidance" for t in targets),
            exact_visual_gap=True,interaction_gap=True,quality_verified=False,
            public_query=query,query_status="ready" if query else "manual_or_missing_public_facets",
            legacy_text_scope="page_or_role_only_not_state_evidence"))
    return {**old,"state_retrieval":{"schema":"morphe.atlas.state-retrieval/1","regions":regions,"quality_verified":False}}

