"""F4.4 opt-in research and synthesis advisory. Preserves F4.3, not live crawling."""
from art_direction import media_plan
from section_context import nonempty
from contextual_geometry import alias

# Public first-party page text reviewed 2026-12-23. No visual or interaction observation.
# Scope is page/role/task specific; documentation is never an actual interface.
TARGETS = (
 ("fashion-beauty","campaign-landing","discover-collection",("hero","editorial","catalog"),"https://www.chanel.com/us/fragrance-beauty/holiday-gift-ideas/holiday-makeup-look/","page","Collection narrative, looks and associated products"),
 ("arts-culture","exhibition-page","discover-exhibition",("hero","editorial"),"https://www.moma.org/calendar/exhibitions/5678","page","Exhibition title, date, location, curatorial narrative and credited installation imagery"),
 ("architecture","portfolio-index","browse-projects",("catalog","filters"),"https://www.oma.com/projects","page","Project index and status, typology and program filters"),
 ("gastronomy","reservation-page","reserve",("editorial","detail","choice"),"https://centralrestaurante.com.pe/en/reservations","page","Experiences, duration, party limits and booking path"),
 ("automotive","product-listing","compare-products",("catalog","filters","detail"),"https://www.porsche.com/international/models/911/configure/","page","Model variants, technical attributes and configuration entry"),
 ("furniture","product-detail","evaluate-product",("detail","catalog"),"https://professionals.muuto.com/product/In-Situ-Modular-Sofa-Modules/?configure=true","page","Configuration, seating modules and separate accessories"),
 ("payment-services","operations-dashboard","review-transactions",("metrics","records","detail"),"https://support.stripe.com/questions/find-what-transactions-were-included-in-or-impacted-a-payout-amount?locale=es-419","documentation","Payout summary and transaction breakdown; not a dashboard capture"),
 ("infrastructure-monitoring","operations-dashboard","monitor-health",("metrics","filters"),"https://grafana.com/docs/grafana/latest/visualizations/dashboards/use-dashboards/","documentation","Time range scopes, units and control behavior described in documentation"),
)
DEVICES=("narrow","wide")
def research_plan(records, references, patterns, context, inventory):
    """Add a separate, disclosure-safe query lane; legacy output remains exactly intact."""
    base=media_plan(records,references,patterns,context,inventory)
    match=tuple(alias(context[k]) for k in ("sector","page_type","intent"))
    regions=[]
    for row,item in zip(base["rows"],inventory):
        # A caller must mark each descriptor public. Never inherit task/audience or brand.
        public=[item.get(k) for k in ("public_task","public_state","public_device")]
        audience=context.get("public_audience")
        approved=all(nonempty(x) for x in (*public,audience))
        targets=[]
        for s,p,i,roles,url,kind,question in TARGETS:
            if match==(s,p,i) and row["role"] in roles:
                targets.append(dict(url=url,kind=kind,question=question,reviewed="2026-12-23",
                    evidence="first_party_text",visual_verified=False,interaction_verified=False,
                    rights="unverified"))
        query=" ".join((*match,row["role"],*public,audience)) if approved else None
        # Exact text targets are not verified sector visual evidence.
        regions.append(dict(section_id=row["id"],role=row["role"],targets=targets,
            exact_page_text=any(t["kind"]=="page" for t in targets),
            exact_visual_gap=True,interaction_gap=True,public_query=query,
            query_status="ready" if approved else "public_descriptors_required",
            historical_context_ids=[x["id"] for x in row["historical_page_context"]],
            pattern_ids=[x["id"] for x in row["exact_pattern_candidates"]],
            fallback_ids=[x["id"] for x in row["fallback_sources"]],
            required_observations=["exact page and section","viewport and reading order","typography and framing","task states and interactions"],
            quality_verified=False))
    return {**base,"contextual_maturity":{"schema":"morphe.atlas.maturity/1","regions":regions,"quality_verified":False}}

def synthesis_review(inventory, regions, identity):
    """Declared contract only. Block omissions; do not infer quality from strings."""
    errors=[]
    fields=("type_roles","color_roles","geometry","spacing","component_states","media_policy","continuity")
    if not all(nonempty(identity.get(k)) for k in fields):
        errors.append("incomplete identity contract")
    expected={i["id"]:i for i in inventory}
    seen=set()
    for r in regions:
        ident=r.get("section_id")
        if not isinstance(ident,str) or ident not in expected or ident in seen:
            errors.append("unknown or duplicate section");continue
        seen.add(ident)
        for k in ("primary_task","identity_relation","selected_direction","rejected_direction","tradeoff","verification"):
            if not nonempty(r.get(k)):errors.append(f"{ident}: missing {k}")
        if r.get("selected_direction")==r.get("rejected_direction"):
            errors.append(f"{ident}: alternatives identical")
        if r.get("primary_task")!=expected[ident]["task"]:
            errors.append(f"{ident}: primary task changed")
        if not isinstance(r.get("evidence"),list) or not r["evidence"]:
            errors.append(f"{ident}: evidence or explicit gap required")
        elif any(not isinstance(e,dict) or e.get("kind") not in {"gap","first_party_text","historical_pattern","observed_visual","observed_interaction"}
                 or not nonempty(e.get("basis")) or not nonempty(e.get("limit"))
                 for e in r["evidence"]):
            errors.append(f"{ident}: invalid evidence declaration")
        responsive=r.get("responsive")
        if not isinstance(responsive,dict) or set(responsive)!=set(DEVICES):
            errors.append(f"{ident}: both viewport plans required");continue
        for device in DEVICES:
            d=responsive[device]
            fields=("reading_order","primary_action","focus_order","fallback")
            if "media_purpose" in expected[ident]:fields+=("crop","focal_subject","text_safe_area")
            if not isinstance(d,dict) or not all(nonempty(d.get(k)) for k in fields):
                errors.append(f"{ident}: incomplete {device} plan")
    if seen != set(expected):errors.append("missing sections")
    return dict(status="blocked" if errors else "structural_checks_passed",errors=errors,
                quality_verified=False,rendered=False,human_review="pending",independent_model_review="pending")
