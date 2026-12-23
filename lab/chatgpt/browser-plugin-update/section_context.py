"""F4.1 advisory, section-aware research planning. No crawling or evidence promotion.

The static ChatGPT guide is generated from these rules. The CORE/F3 router and
REF/VIS/PAT applicability contracts remain unchanged.
"""
from source_router import CATEGORIES, TOPICS, SECTION_TOPICS, context_key

# Role, exact legacy section (or None), primary topics, supporting topics,
# allowed primary categories, task-specific search vocabulary.
# Editorial research affordances based on the canonical source metadata, not
# assertions that a site contains any sector or an inspected implementation.
ROLES = {
    "identity": (None, ("identity", "typography"), ("fonts", "sector"), ("typography", "inspiration-moodboards"), "brand identity typography hierarchy"),
    "navigation": ("navigation", ("navigation", "menu"), ("flow",), ("templates-sections", "ux-product", "ui-components"), "navigation information architecture"),
    "hero": ("hero", ("hero", "sector"), ("editorial", "cta"), ("templates-sections", "inspiration-moodboards"), "opening value proposition primary action"),
    "editorial": ("editorial", ("editorial", "sector"), ("gallery",), ("inspiration-moodboards", "templates-sections"), "content narrative service presentation"),
    "catalog": ("catalog", ("catalog", "product-page"), ("gallery", "table"), ("ux-product", "templates-sections", "inspiration-moodboards", "ui-components"), "browse compare product information"),
    "pricing": (None, ("pricing", "cta"), ("product-page",), ("templates-sections", "ux-product", "inspiration-moodboards"), "pricing comparison total cost"),
    "footer": ("footer", ("footer",), ("navigation",), ("templates-sections", "inspiration-moodboards"), "footer navigation contact"),
    "contact": ("forms", ("forms", "cta"), ("flow",), ("ux-product", "ui-components", "templates-sections"), "contact lead form validation"),
    "onboarding-progress": (None, ("flow", "app-prototyping"), ("navigation", "forms"), ("ux-product", "ui-components"), "onboarding steps orientation progress back navigation"),
    "input": ("forms", ("forms",), ("component", "flow"), ("ux-product", "ui-components"), "form input labels validation keyboard"),
    "choice": ("forms", ("forms", "component"), ("flow",), ("ux-product", "ui-components"), "choice selector accessible selection"),
    "confirmation": (None, ("flow", "forms"), ("component",), ("ux-product", "ui-components"), "review confirmation next action"),
    "metrics": ("dashboard", ("dashboard", "table"), ("design-system",), ("ux-product", "ui-components"), "metrics chart trends units data density"),
    "filters": (None, ("forms", "component"), ("table", "dashboard"), ("ux-product", "ui-components"), "search filters sort active selections"),
    "records": ("table", ("table", "dashboard"), ("component",), ("ux-product", "ui-components"), "records table comparison status actions"),
    "detail": (None, ("product-page", "component"), ("flow", "table"), ("ux-product", "ui-components"), "record detail drill down context return"),
    "incident": (None, ("dashboard", "error"), ("table", "component"), ("ux-product", "ui-components"), "incident severity timeline recovery"),
    "empty": (None, ("flow", "component"), ("error",), ("ux-product", "ui-components"), "empty state no results recovery"),
    "validation-error": (None, ("forms", "error"), ("component",), ("ux-product", "ui-components"), "inline validation error correction"),
    "not-found": (None, ("error",), ("navigation",), ("templates-sections", "ux-product", "ui-components"), "404 page not found recovery"),
    "motion": ("motion", ("microinteraction", "motion"), ("loading",), ("motion", "ux-product"), "state transition feedback reduced motion"),
    "store-assets": (None, ("store-assets",), (), ("product-assets",), "app store screenshot framing"),
}
# Narrow specialists must not leak into semantically unrelated error states.
EXCLUSIVE = {"SRC-023": "not-found", "SRC-047": "store-assets"}
# Exact sector aliases affect direct research vocabulary, not colors/fonts or
# declarations about a library's sector coverage. Unknown sectors retain the
# user-provided description; no default industry or nearest-sector match.
SECTOR_TERMS = {
    "technology consulting": "consultancy capabilities case studies client inquiry",
    "infrastructure monitoring": "observability service health latency alert triage",
    "productivity": "personal task planning workspace first useful action",
    "commerce operations": "order fulfillment payment status inventory operations",
    "hospitality": "guest experience reservation availability dining accommodation",
    "banking": "financial account verification transaction clarity",
    "healthcare": "patient access appointment privacy care navigation",
    "education": "learning course discovery progress enrollment",
    "furniture": "product materials dimensions comparison delivery",
    "creative services": "portfolio work outcomes inquiry",
}

def nonempty(v):
    return isinstance(v, str) and bool(v.strip())

def role_leads(records, role, extra_topics=(), limit=4):
    """Bounded role-compatible leads; retain reasons, not evidence or ranking of quality."""
    if role not in ROLES:
        raise ValueError("unclassified role: describe task and research manually")
    if not isinstance(limit, int) or not 1 <= limit <= 6:
        raise ValueError("limit must be 1..6")
    if any(t not in TOPICS for t in extra_topics):
        raise ValueError("unknown topic")
    _, primary, support, cats, _ = ROLES[role]
    matches = []
    for r in records:
        if r["primary_category"] not in cats or (r["id"] in EXCLUSIVE and EXCLUSIVE[r["id"]] != role):
            continue
        p = [(j, r["topics"][t], t) for j, t in enumerate(primary) if t in r["topics"]]
        s = [(j, r["topics"][t], t) for j, t in enumerate(support) if t in r["topics"]]
        if not p and not s:
            continue  # a category alone is not a task match
        tier, best = (0, min(p)) if p else (1, min(s))
        relevant_extra = sorted(set(extra_topics) & set(primary + support) & set(r["topics"]))
        key = (tier, best[0], best[1], -len(relevant_extra), cats.index(r["primary_category"]), r["id"])
        matches.append((key, {"id": r["id"], "name": r["name"], "url": r["url"],
            "category": r["primary_category"], "status": "discovery_lead",
            "primary_matches": [x[2] for x in p], "support_matches": [x[2] for x in s],
            "context_topics": relevant_extra, "sector_coverage": "unverified"}))
    matches.sort(key=lambda x: x[0])
    return [r for _, r in matches[:limit]]

def plan(records, context, inventory):
    """One research row for each distinct actual section/state, even if roles repeat."""
    required = ("sector", "page_type", "intent", "audience")
    if any(not nonempty(context.get(k)) for k in required):
        raise ValueError("sector, page_type, intent and audience required")
    if not inventory or not any(x.get("role") == "identity" for x in inventory):
        raise ValueError("inventory requires global identity and actual section roles")
    ids = set()
    rows = []
    for item in inventory:
        if any(not nonempty(item.get(k)) for k in ("id", "role", "task", "state", "device")):
            raise ValueError("id, role, task, state and device required")
        if item["id"] in ids:
            raise ValueError("duplicate section id")
        ids.add(item["id"])
        role = item["role"]
        if role not in ROLES:
            # Extensible roles: a specified public research question is required;
            # never silently map to an unrelated known role.
            if not nonempty(item.get("research_question")):
                raise ValueError("unknown role needs a specific research_question")
            legacy, leads, vocab = None, [], item["research_question"]
        else:
            legacy, _, _, _, vocab = ROLES[role]
            leads = role_leads(records, role, item.get("topics", ()))
        # Public descriptors only; private brand names, customer content and
        # secrets must be redacted before external research.
        sector = context["sector"]
        sector_words = SECTOR_TERMS.get(context_key(sector), "")
        public_task = item.get("public_task", item["task"])
        if not nonempty(public_task):
            raise ValueError("public_task must be nonempty")
        query = " ".join(v.replace("-", " ") for v in
            (sector, sector_words, context["page_type"], context["intent"], vocab, public_task, item["state"], item["device"]) if v)
        rows.append({"id": item["id"], "role": role, "task": item["task"], "state": item["state"],
            "device": item["device"], "legacy_section": legacy,
            "sector_peer_query": query, "functional_query": " ".join((context["page_type"], vocab, public_task, item["state"], item["device"])),
            "leads": leads, "coverage": "research_pending",
            "observed_evidence": [], "limits": "Discovery leads and search phrases only; no inspected section or verified fit."})
    return {"schema": "morphe.atlas.section-plan/1", "context": {k: context[k] for k in required},
            "rows": rows, "status": "research_pending", "quality_verified": False}

def validate_rules(records):
    ids = {r["id"] for r in records}
    assert set(EXCLUSIVE) <= ids
    for role, (section, primary, support, cats, vocab) in ROLES.items():
        assert section is None or section in SECTION_TOPICS, role
        assert set(primary + support) <= set(TOPICS), role
        assert set(cats) <= set(CATEGORIES), role
        assert primary and vocab and role_leads(records, role), role
    assert all(r in ROLES for r in EXCLUSIVE.values())
