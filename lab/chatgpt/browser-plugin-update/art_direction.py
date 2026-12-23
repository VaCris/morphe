"""F4.3 opt-in section media research. Additive to F4.2, never promotes evidence."""
from contextual_geometry import contextual_plan, alias
from section_context import nonempty

# First-party textual research targets reviewed 2026-12-23. Exact applicability
# is advisory; no visual inspection, asset rights or interaction claims.
# sector, page, intent, roles, media purpose, URL, research question, source type
TARGETS = (
    ("hospitality","marketing-homepage","reserve",("identity","hero","editorial"),"experience","https://sunsetmancora.com/","How does the accommodation proposition connect coastal setting and room discovery?","sector_peer"),
    ("hospitality","room-detail","reserve",("hero","editorial","detail"),"experience","https://sunsetmancora.com/suite-pelicanos/","Which room attributes, terrace and surroundings need to be represented?","sector_peer"),
    ("furniture","product-detail","compare-products",("hero","detail","catalog"),"product-evidence","https://www.muuto.com/product/In-Situ-Modular-Sofa-4-Seater-Configurations?configure=true","How are variants, materials and dimensions described alongside product imagery?","sector_peer"),
    ("furniture","product-detail","evaluate-product",("hero","detail","catalog"),"product-evidence","https://www.muuto.com/product/In-Situ-Modular-Sofa-2-Seater-Configurations","What product characteristics and configurable options need truthful representation?","sector_peer"),
    ("creative-services","portfolio-index","browse-projects",("identity","hero","catalog","editorial"),"portfolio-work","https://www.pentagram.com/work","How are actual projects distinguished by discipline and client sector?","sector_peer"),
    ("creative-services","case-study","evaluate-studio",("identity","hero","editorial","detail"),"portfolio-work","https://www.pentagram.com/work/esika?page=1&rel=search","How does the documented art direction relate to identity and project outcomes?","sector_peer"),
    ("arts-culture","exhibition-page","discover-exhibition",("identity","hero","editorial"),"editorial-story","https://www.pentagram.com/work/brazil-land-and-soul?setSerializedKey=1","What described photographic consistency supports the exhibition narrative?","adjacent_case_study"),
    ("fashion-beauty","campaign-landing","discover-collection",("identity","hero","editorial"),"campaign-expression","https://www.pentagram.com/work/esika?page=1&rel=search","Which documented decisions link casting, editorial photography and brand identity?","adjacent_case_study"),
    ("arts-culture","campaign-landing","discover-exhibition",("identity","hero","editorial"),"campaign-expression","https://www.pentagram.com/work/re-source?page=0&rel=search","How is a campaign identity expressed across posters and exhibition media?","adjacent_case_study"),
)

# Role of media is a brief decision, not inferred from sector. Keep functional
# regions out of the expressive lane unless they genuinely carry media.
PURPOSES = {
    "experience": ("setting and human scale", "spatial orientation and meaningful room details", "immersive opening versus editorial sequence"),
    "product-evidence": ("accurate product and variant", "material detail, dimensions and scale", "image beside specification versus ordered detail sequence"),
    "portfolio-work": ("project-owned imagery", "project distinctions and credits", "featured project versus balanced project index"),
    "editorial-story": ("subject and narrative", "image sequence, captions and provenance", "chronological story versus thematic grouping"),
    "campaign-expression": ("original campaign motif", "message, brand constraints and media sequence", "type-led versus image-led narrative"),
}
MEDIA_ROLES = frozenset(("identity","hero","editorial","catalog","detail"))
ALIASES = {"hotel-boutique":"hospitality","hoteleria":"hospitality","mobiliario":"furniture",
           "estudio-creativo":"creative-services","artes-y-cultura":"arts-culture",
           "moda-y-belleza":"fashion-beauty","reservar":"reserve","comparar-productos":"compare-products",
           "explorar-proyectos":"browse-projects"}
def key(v):
    a=alias(v)
    return ALIASES.get(a,a)

def media_plan(records, references, patterns, context, inventory):
    """Keep legacy output intact; add a separate opt-in lane when explicit."""
    base=contextual_plan(records,references,patterns,context,inventory)
    if not any("media_purpose" in item for item in inventory):
        return base
    additions=[]
    for row,item in zip(base["rows"],inventory):
        if "media_purpose" not in item:continue
        purpose=item["media_purpose"]
        if purpose not in PURPOSES or row["role"] not in MEDIA_ROLES:
            raise ValueError("unsupported media purpose or incompatible section role")
        targets=[]
        sector,page,intent=(key(context[k]) for k in ("sector","page_type","intent"))
        for s,p,i,roles,m,url,question,kind in TARGETS:
            if (s,p,i,m)==(sector,page,intent,purpose) and row["role"] in roles:
                targets.append(dict(url=url,question=question,kind=kind,status="research_target",
                    provenance="first-party text retrieval 2026-12-23",visual_evidence=False,
                    interaction_evidence=False,reuse_rights="unverified"))
        subject,detail,compare=PURPOSES[purpose]
        additions.append(dict(section_id=row["id"],purpose=purpose,targets=targets,
            exact_peer_gap=not any(t["kind"]=="sector_peer" for t in targets),
            visual_gap=True,observed_evidence=[],quality_verified=False,
            search_questions=[subject,detail,compare],
            research_context=dict(sector=sector,page_type=page,intent=intent,role=row["role"]),
            order=["exact_sector_peer","applicable_adjacent_case_study","role_specific_discovery","original_or_authorized_media"],
            verification=["actual image crop and focal point at device widths","type and image contrast",
                "media rights and variant accuracy","preserve primary task and keyboard interaction"],
            coverage="research_pending"))
    return {**base,"art_direction":{"schema":"morphe.atlas.media-plan/1","regions":additions,"quality_verified":False}}

def review_media(regions):
    """Validate declared plans only; not an aesthetic, rights or rendering verdict."""
    errors=[];seen=set()
    for r in regions:
        ident=r.get("section_id")
        if not nonempty(ident) or ident in seen:errors.append("unique section_id required");continue
        seen.add(ident)
        if r.get("purpose") not in PURPOSES:errors.append(f"{ident}: purpose")
        for field in ("subject","focal_point","crop_wide","crop_narrow","text_relationship","asset_provenance","fallback","primary_task"):
            if not nonempty(r.get(field)):errors.append(f"{ident}: missing {field}")
        if r.get("asset_status") not in ("original-planned","original-generated","user-authorized","licensed-verified","pending"):
            errors.append(f"{ident}: invalid asset status")
        if r.get("asset_status") in ("user-authorized","licensed-verified") and not nonempty(r.get("rights_basis")):
            errors.append(f"{ident}: missing rights basis")
        if r.get("purpose")=="product-evidence" and not nonempty(r.get("variant_accuracy")):
            errors.append(f"{ident}: variant accuracy")
        options=r.get("directions",[])
        if not isinstance(options,list) or len(options)<2 or any(not isinstance(o,dict) or not all(nonempty(o.get(k)) for k in ("reading_order","media_role","tradeoff")) for o in options):
            errors.append(f"{ident}: two complete directions required")
        elif len({(o["reading_order"],o["media_role"]) for o in options})<2:
            errors.append(f"{ident}: structurally distinct directions required")
    if not seen:errors.append("at least one region required")
    return dict(status="blocked" if errors else "structural_checks_passed",errors=errors,quality_verified=False,human_review="pending")
