"""F4.2 candidate advisory layer. Never changes F1/F2/F4.1 exact contracts."""
from source_router import context_key, intent_topics, SECTOR_PAGES, PRODUCT_PAGES
from section_context import plan, role_leads, ROLES, EXCLUSIVE, nonempty

# Reviewed research targets, not new canonical REF/VIS/PAT or observations.
# The first-party routes were retrieved as text in the 2026-12-23 F4.1 trial.
# A target is a search starting point; actual current fit and rendering are unknown.
PEERS = (
 ("commerce-operations","operations-table",("review-orders","compare-records"),("filters","records"),"https://help.shopify.com/en/manual/fulfillment/managing-orders/viewing-orders/filtering-orders","order search, independent payment and dispatch states"),
 ("infrastructure-monitoring","operations-dashboard",("monitor-health","investigate-trends"),("metrics","filters"),"https://grafana.com/docs/grafana/latest/visualizations/dashboards/use-dashboards/","time-range controls and dashboard readings"),
 ("infrastructure-monitoring","operations-dashboard",("monitor-health","investigate-trends"),("incident",),"https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/alert-list/","active alert list"),
 ("technology-consulting","marketing-homepage",("evaluate-services","contact"),("identity","hero","editorial"),"https://www.thoughtworks.com/what-we-do/technology-advisory-services","service positioning and capabilities; no visual identity claim"),
 ("productivity","onboarding",("sign-up","first useful action"),("identity","onboarding-progress","choice"),"https://www.todoist.com/help/todoist/get-started/get-started-with-todoist-OgNNJR","project purpose and initial action; no onboarding screen claim"),
 ("public-library","events-listing",("discover-and-register",),("filters","catalog"),"https://sfpl.org/events/calendar","calendar filters, public audience and topics"),
 ("public-library","events-listing",("discover-and-register",),("catalog",),"https://sfpl.org/events?page=1","agenda metadata and event listings"),
)
# Only explicit aliases; do not approximate another domain.
ALIASES={"educacion cultural y bibliotecas publicas":"public-library",
         "public library":"public-library","mobile onboarding":"onboarding"}
def alias(v):
    return ALIASES.get(context_key(v), "-".join(context_key(v).split()))

# Purpose-driven (page and task) research modes, not sector aesthetic presets.
PAGE_TOPICS={
 "operations-dashboard":("dashboard","table","design-system","typography"),
 "operations-table":("table","dashboard","design-system","typography"),
 "onboarding":("flow","app-prototyping","forms","typography"),
 "checkout":("flow","forms","component","typography"),
 "events-listing":("catalog","editorial","navigation","typography"),
 "settings":("forms","component","design-system","typography"),
}
def ranked_sources(records, role, context, topics=()):
    if role not in ROLES:return []
    by_id={r["id"]:r for r in records}
    # Identity needs both actual product shell and type alternatives; keep separate lanes
    # and retain role-eligibility instead of implying arbitrary sector match.
    page=alias(context["page_type"])
    requested=tuple(dict.fromkeys((*topics,*PAGE_TOPICS.get(page,()),*intent_topics(context["intent"]))))
    if page in SECTOR_PAGES:
        requested=tuple(dict.fromkeys((*topics,"sector","editorial","typography","identity",*requested)))
    def all_eligible(rrole):
        _, primary, support, categories, _ = ROLES[rrole]
        return [{"id": r["id"], "name":r["name"],"url":r["url"],"category":r["primary_category"],
                "status":"discovery_lead","sector_coverage":"unverified",
                "primary_matches":[t for t in primary if t in r["topics"]],
                "support_matches":[t for t in support if t in r["topics"]]}
                for r in records if r["primary_category"] in categories
                and (r["id"] not in EXCLUSIVE or EXCLUSIVE[r["id"]]==rrole)
                and set(r["topics"]) & set(primary+support)]
    candidates={r["id"]:r for r in all_eligible(role)}
    if role=="identity":
        # Explicitly contextual secondary role, no invented evidence. Font alternatives
        # remain available regardless of functional shell.
        other={"operations-dashboard":"metrics","operations-table":"records",
               "onboarding":"onboarding-progress","checkout":"input","settings":"input",
               "events-listing":"catalog"}.get(page)
        for r in (all_eligible(other) if other else []):
            candidates.setdefault(r["id"],{**r,"lane":"task_shell"})
        # Include the entire eligible identity set, not merely the top six generic galleries.
        for r in records:
            if r["primary_category"] in ("typography","inspiration-moodboards") and (
                set(r["topics"]) & {"identity","typography","fonts","sector"}):
                candidates.setdefault(r["id"],{"id":r["id"],"name":r["name"],"url":r["url"],
                    "category":r["primary_category"],"status":"discovery_lead",
                    "sector_coverage":"unverified","lane":"identity"})
    scored=[]
    for r in candidates.values():
        source=by_id[r["id"]]; matches=[t for t in requested if t in source["topics"]]
        # Ordered topic coverage, then metadata priority; no source-specific sector claim.
        score=tuple(0 if t in source["topics"] else 1 for t in requested)
        ranks=tuple(source["topics"].get(t,999) for t in requested)
        role_priority=ROLES[role][1]+ROLES[role][2]
        role_ranks=tuple(source["topics"].get(t,999) for t in role_priority)
        scored.append((score,ranks,role_ranks,r["id"],{**r,"context_matches":matches,
                      "reason":"Metadata supports "+(", ".join(matches) or "role fallback"),
                      "lane":r.get("lane","role"),"sector_coverage":"unverified"}))
    scored.sort(key=lambda x:x[:4])
    result=[x[-1] for x in scored[:4]]
    # In identity, reserve the final slot for actual type discovery if the first
    # slots are product or gallery leads; this is a research lane, not a style choice.
    if role=="identity" and not any(x["category"]=="typography" for x in result):
        font=next((x[-1] for x in scored if x[-1]["category"]=="typography"),None)
        if font:result=result[:3]+[font]
    return result

def contextual_plan(records, references, patterns, context, inventory):
    out=plan(records,context,inventory)
    sector,page,intent=(alias(context[k]) for k in ("sector","page_type","intent"))
    for row,item in zip(out["rows"],inventory):
        role=row["role"]
        # Canonical records are exact only; a page-level REF is not section evidence.
        exact=[r for r in references if r["sector"]==context["sector"] and
               r["page_type"]==context["page_type"] and context["intent"] in r["intents"]]
        peer=[]
        for s,p,intents,roles,url,purpose in PEERS:
            if sector==s and page==p and intent in tuple(alias(i) for i in intents) and role in roles:
                peer.append({"url":url,"purpose":purpose,"status":"research_target",
                             "provenance":"first-party route, text retrieval 2026-12-23",
                             "visual_evidence":False})
        # Exact historical page-context references only for identity/hero. Others require
        # exact section pattern, otherwise do not extrapolate the page observation.
        exact_patterns=[p for p in patterns if p["sector"]==context["sector"] and
            p["page_type"]==context["page_type"] and context["intent"] in p["intents"] and
            p["section"]==row["legacy_section"]]
        row["sector_targets"]=peer
        row["historical_page_context"]=[{"id":r["id"],"url":r["source_url"],
              "status":"historical_page_text_only"} for r in exact] if role in ("identity","hero") else []
        row["exact_pattern_candidates"]=[{"id":p["id"],"status":"pattern_candidate"} for p in exact_patterns]
        row["fallback_sources"]=ranked_sources(records,role,context,item.get("topics",()))
        # Task & audience inform public query, not confidential identifiers.
        row["sector_peer_query"] += " audience " + context.get("public_audience",context["audience"])
        row["search_order"]=["sector_targets_and_peer_search","exact_typed_context","functional_fallback"]
        row["sector_gap"]=not bool(peer or row["historical_page_context"] or exact_patterns)
        row["coverage"]="research_pending"
    out["schema"]="morphe.atlas.contextual-plan/2"
    return out

# Structural/declared checks only. Human aesthetic acceptance remains separate.
def geometry_review(regions, directions, protected=False):
    """Review explicit decisions rather than imposing radius/card counts on sectors."""
    errors=[]; warnings=[]
    ids=set()
    for r in regions:
        ident=r.get("id")
        if not nonempty(ident) or ident in ids:errors.append("unique region id required");continue
        ids.add(ident)
        for k in ("task","reading_order","grouping","boundary_reason","shape_reason","background_reason","responsive"):
            if not nonempty(r.get(k)):errors.append(f"{ident}: missing {k}")
        if r.get("boundary") not in ("open","divider","surface","overlay","table","protected"):
            errors.append(f"{ident}: invalid boundary")
        if r.get("shape") not in ("square","soft","round","none","protected"):
            errors.append(f"{ident}: invalid shape")
        if r.get("background") not in ("plain","media","pattern","data","protected"):
            errors.append(f"{ident}: invalid background")
        if r.get("boundary") in ("surface","overlay") and not nonempty(r.get("open_alternative")):
            errors.append(f"{ident}: compare open alternative")
        if r.get("background")=="pattern" and not nonempty(r.get("pattern_function")):
            errors.append(f"{ident}: patterned background needs a specific function")
        if r.get("shape")=="square" and r.get("boundary")=="surface":
            warnings.append(f"{ident}: inspect sharp corners against task and brand")
        if r.get("boundary")=="protected" and not protected:
            errors.append(f"{ident}: protected boundary without explicit constraint")
    if not ids:errors.append("at least one region required")
    if len(directions)<2:errors.append("compare two content-led directions")
    elif len({(d.get("reading_order"),d.get("relationships"),d.get("focal_content")) for d in directions})<2:
        errors.append("radius/color/font alone is not a composition alternative")
    if any(not all(nonempty(d.get(k)) for k in ("reading_order","relationships","focal_content","tradeoff")) for d in directions):
        errors.append("incomplete direction")
    return {"status":"blocked" if errors else "structural_checks_passed","errors":errors,"warnings":warnings,
            "quality_verified":False,"human_review":"pending"}
