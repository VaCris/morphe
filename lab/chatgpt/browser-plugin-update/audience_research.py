"""F4.13 lab mirror. No automatic browsing, profiling or installation."""
from adaptive_discovery import code
from task_research import task_plan, rank_sources, similarities

# Text reviewed 2026-12-24. Sector, page, intent, audience, component, URL, observed content, boundary.
LEADS = (
 ("mineralogy","mohs-scale","compare-hardness","museum-visitors","mineral-chart",
  "https://www.nps.gov/articles/mohs-hardness-scale.htm",
  "Glass at 5.5 is a reference next to mineral hardness numbers.",
  "Expose all decisive values. The scale is ordinal."),
 ("philately","stamp-perforations","match-gauge","stamp-collectors","perforation-gauge",
  "https://brixtonchrome.com/pages/correctly-measuring-perforations",
  "Partial alignment can suggest an incorrect gauge.",
  "Check the whole sample. Enlargement is not a physical ruler."),
 ("contemporary-dance","festival-programme","plan-evening","festival-audience","performance-schedule",
  "https://topfloorfestival.com/en-evenings",
  "Evening events and exceptions to reservation requirements address visitors.",
  "Confirm duration separately before deriving end times."),
 ("glassblowing","demonstrations","choose-session","museum-visitors","demonstration-times",
  "https://sandwichglassmuseum.org/pages/glassblowing-demonstrations",
  "The museum describes start times, approximate duration and questions after the demonstration.",
  "Keep time and duration visible when the photograph is cropped."),
 ("violin-making","instrument-repair","choose-service","instrument-owners","repair-services",
  "https://benningviolins.com/restorations-repairs/",
  "Service descriptions distinguish instrument work from bow repairs and include appointment guidance.",
  "Describe service scope. An illustrative detail cannot diagnose an instrument."),
)


def audience_plan(records, references, patterns, context, inventory, *, candidates=(), reviews=()):
    """Keep the original plans for comparison. Only the new lane is audience-qualified."""
    old = task_plan(records, references, patterns, context, inventory, candidates=candidates)
    audience = context.get("public_audience")
    allowed = (code(audience) and context.get("approved_audience") == audience
               and context.get("public_context_confirmed") is True)
    rows = []
    for prior in old["component_discovery"]["regions"]:
        row = dict(status="withheld", queries=[], ranked=[], leads=[], visual_gap=prior["visual_gap"])
        rows.append(row)
        if not allowed or prior["status"] == "withheld":
            continue
        key = prior["key"]
        if not all(code(x) for x in key):
            continue
        sector, page, intent, role, task, state, device, part = key
        platform = {"narrow":"mobile","wide":"desktop","responsive":"web","tablet":"tablet"}[device]
        def phrase(*parts):
            return " ".join(dict.fromkeys(x.replace("-", " ") for x in parts))
        # Keep broad discovery independent of the component-specific refinement.
        row.update(status="uncovered", queries=[
            phrase(sector, page, audience, intent),
            phrase(sector, page, audience, task, part, platform,
                   {"default":"overview","selected":"change selection","open":"return to selection"}.get(state,state))])
        eligible = [r for r in reviews if isinstance(r,dict) and r.get("audience")==audience
                    and isinstance(r.get("audience_evidence"),str) and r["audience_evidence"].strip()]
        ranked = rank_sources(key, eligible)
        row["ranked"] = ranked
        if ranked:
            row["status"] = "reviewed-" + ranked[0]["source_type"]
        for s,p,i,a,c,url,note,limit in LEADS:
            if ((sector,page,intent,audience,part)==(s,p,i,a,c)
                    and role=="hero" and task==intent and state=="default"):
                row["leads"].append(dict(url=url,observed=note,limit=limit,method="text",
                                         date="2026-12-24",viewport_match=False))
                if not ranked:
                    row["status"]="text-lead"
    return {**old, "audience_research":dict(schema="morphe.atlas.audience/1",regions=rows)}


def compare_paths(before, after):
    """Guard each destination and modality independently. Absent data cannot pass."""
    if not before or not after or set(before)!=set(after):
        raise ValueError("different task coverage")
    losses=[]
    for path, budget in before.items():
        now=after[path]
        if any(type(v) is not int or v<0 for v in (now,budget)):
            raise ValueError("unmeasured path")
        if now>budget:
            losses.append((path,now-budget))
    return losses


def review_batch(batch):
    pairs=similarities(batch)
    return dict(pairs=pairs, order_alerts=sum(x["order_overlap"]>=.8 for x in pairs),
                control_alerts=sum(x["shared_control_detail"] for x in pairs),
                review=sum(x["review"] for x in pairs))
