"""Read-only F4.10 discovery. No browser, network, persistence or automatic queries."""
from datetime import date
from urllib.parse import urlsplit
import re
from primary_research import primary_plan, ROUTES, DEVICES
from state_retrieval import CONTEXTS
from section_context import ROLES
from contextual_geometry import alias

FIELDS = ("sector", "page_type", "intent")
STATES = ("default","selected","open","active","filtered","empty","error","invalid","loading","success","editing","closed","disabled","recovering","no-data")
# Each source supports domain content, not the example UI, geometry or open dialog.
SEEDS = (
    ("A10-01", ("astronomy","lunar-atlas","explore-phases"), "choose-phase",
     "https://science.nasa.gov/moon/moon-phases/",
     "The ordered lunar cycle has eight phases. Relate the selected name to the illuminated portion.",
     "Compare a centered scientific figure with a chronological strip. Check the longest phase name."),
    ("A10-02", ("bike-sharing","station-finder","find-bike"), "select-station",
     "https://help.citibikenyc.com/hc/en-us/articles/50429274022413-Finding-a-station",
     "The station map distinguishes accessible stations from temporary closures. Zero bikes alone does not imply closure.",
     "Compare a list-first view with a map-first view. Keep status readable without color or map access."),
    ("A10-03", ("textile-printing","pattern-preview","configure-print"), "select-repeat",
     "https://support.spoonflower.com/hc/en-us/articles/204444650-Repeat-Options",
     "Half-drop and half-brick offset different axes. Describe the actual reflection axes.",
     "Compare a large repeat sample with side-by-side swatches. Check seams and repeat scale."),
    ("A10-04", ("birding","field-log","record-sighting"), "select-species",
     "https://support.ebird.org/en/support/solutions/articles/48000960508-ebird-mobile-tips-tricks",
     "Quick entry associates a species with a running count and supports corrections.",
     "Compare a ledger with a focused counter. Preserve totals, undo and readable numerals."),
)
KNOWN = set(CONTEXTS) | {r[1] for r in ROUTES}
WORDS = re.compile(r"[a-z]+(?:-[a-z]+){0,6}")

def code(value):
    return isinstance(value,str) and len(value)<=64 and bool(WORDS.fullmatch(value))

def research_queries(key):
    """Keep exact facets in matching. Avoid internal UI labels in public searches."""
    sector,page,intent,role,task,state,device=key
    platform={"narrow":"mobile","wide":"desktop","responsive":"web","tablet":"tablet"}[device]
    section={"hero":"","choice":"options","detail":"details","input":"entry"}.get(role,role)
    issue={"default":"limitations","selected":"change selection","open":"close",
           "empty":"no results","invalid":"validation","error":"recovery"}.get(state,state)
    def terms(*parts):
        return " ".join(dict.fromkeys(" ".join(parts).replace("-"," ").split()))
    return [terms(sector,page,intent,"official guide"),
            terms(page,task,section,platform,issue,"help")]

def reviewed(candidates, key):
    """Only separately reviewed text records with identical facets are eligible."""
    result = {}
    for c in candidates:
        if not isinstance(c,dict) or c.get("key") != list(key):
            continue
        if c.get("first_party") is not True or c.get("reviewed") is not True:
            continue
        url, note = c.get("url"), c.get("note")
        if not all(isinstance(v,str) and v.strip() for v in (url,note,c.get("date"))):
            continue
        try:
            u=urlsplit(url)
            date.fromisoformat(c["date"])
            if (u.scheme!="https" or not u.hostname or "." not in u.hostname or
                u.username is not None or u.port or u.query or u.fragment or
                re.search(r"[\s\\]",url)):
                continue
        except ValueError:
            continue
        result.setdefault(url.rstrip("/"),dict(url=url,note=note,reviewed_on=c["date"],
                                               kind="reviewed-text",visual_verified=False))
    return list(result.values())

def adaptive_plan(records,references,patterns,context,inventory,*,candidates=()):
    old=primary_plan(records,references,patterns,context,inventory)
    scope=tuple(alias(context[k]) for k in FIELDS)
    rows=[]
    for item,prior in zip(inventory,old["primary_research"]["regions"]):
        role,task,state,device=(item.get(k) for k in ("role","public_visual_task","state","device"))
        key=(*scope,role,task,state,device)
        status="known-context" if scope in KNOWN else "unmapped"
        row=dict(section_id=prior["section_id"],status=status,targets=[],queries=[],
                 external_visual_gap=prior["external_visual_gap"],quality_verified=False)
        rows.append(row)
        if not (context.get("public_context_confirmed") is True and code(task)
                and isinstance(role,str) and role in ROLES and state in STATES and device in DEVICES
                and item.get("public_state")==state and item.get("public_device")==device):
            row["status"]="withheld"
            continue
        if prior["targets"]:
            row["status"]="existing-primary"
            continue
        hits=[]
        for rid,match,choice,url,note,contrast in SEEDS:
            if scope!=match:
                continue
            row["status"]="seeded-context"
            if (role,task,state) in (("hero",match[2],"default"),("choice",choice,"selected")):
                hits.append(dict(id=rid,url=url,note=note,contrast=contrast,
                    kind="domain-text",reviewed_on="2026-12-24",visual_verified=False))
        # Explicit per-request confirmation is separate from permission for historic routes.
        public=context.get("approved_discovery_scope")
        if (public==list(scope) and all(code(v) for v in scope) and
                item.get("approved_discovery_facets")==list(key[3:])):
            hits=reviewed(candidates,key)+hits
            if not hits:
                row["queries"]=research_queries(key)
        row["targets"]=list({x["url"].rstrip("/"):x for x in reversed(hits)}.values())[::-1]
    return {**old,"adaptive_discovery":dict(schema="morphe.atlas.adaptive/1",regions=rows)}

def diversity(directions):
    """Flag repeated declared structures and type pairs, never score aesthetics."""
    flags=[]
    for fields in (("opening","order"),("display","body")):
        seen={}
        for i,d in enumerate(directions):
            key=tuple(str(d.get(k,"")).strip().casefold() for k in fields)
            if not all(key):
                flags.append((i,"missing",fields))
            elif key in seen:
                flags.append((i,seen[key],fields))
            else:
                seen[key]=i
    return flags
