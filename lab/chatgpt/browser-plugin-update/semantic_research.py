"""Offline decision checks for manually inspected evidence. No external requests."""
from adaptive_discovery import code
from component_discovery import valid_view
from audience_research import audience_plan, compare_paths
from task_research import rank_sources

# 2026-12-24. PDF sheet numbers include the cover. Observations only, no assets.
NOTES = (
    ("film-photography", "film-rolls", "calculate-exposures", "film-photographers",
     "count-frames", "remaining-frames", "film-roll", "frames",
     "https://downloads.canon.com/cpr/pdf/Manuals/EOSREBELT2_manual.pdf",
     "PDF 15, bottom left. The LCD sketch pairs the film symbol with a count of 24.",
     "Label remaining frames separately from aperture and planned capacity. No web state verified."),
    ("sewing", "machine-settings", "set-speed", "sewing-machine-users",
     "adjust-speed", "speed-control", "sewing-speed", "relative-level",
     "https://download.brother.com/welcome/doch100952/888_v60_v61_v62_v63_v64_v65_om04en.pdf",
     "PDF 15, upper right. A horizontal speed selector shows slower and faster directions.",
     "Keep both directions legible. Do not infer RPM, stitch length or a web slider."),
)


def present(row, *fields):
    return all(isinstance(row.get(f), str) and row[f].strip() for f in fields)


def qualify(key, audience, obj, unit, records, *, visual_allowed=True):
    """Return distinct sources by supported use. Never upgrade a diagram into UI proof."""
    found = []
    for r in records:
        if not isinstance(r, dict) or (r.get("audience"), r.get("object"), r.get("unit")) != (audience, obj, unit):
            continue
        if not present(r, "audience_evidence", "action_evidence", "unit_evidence", "locator"):
            continue
        ranked = rank_sources(key, [r])
        if not ranked:
            continue
        medium = r.get("medium")
        if medium not in ("text", "diagram", "screen", "interaction"):
            continue
        use = "content"
        if medium == "diagram" and present(r, "visual_observation"):
            use = "analogy"
        if medium in ("screen", "interaction") and present(r, "visual_observation"):
            size = r.get("viewport")
            if (visual_allowed and valid_view(size,key[6])
                    and r.get("observed_device")==key[6] and r.get("observed_state")==key[5]
                    and r.get("viewport_reviewed") is True):
                use = "screen"
                if medium=="interaction" and present(r, "before", "after", "trigger", "restored"):
                    if r["before"]==r["restored"] and r["before"]!=r["after"]:
                        use = "interaction"
        item = dict(ranked[0], use=use, locator=r["locator"])
        for f in ("audience_evidence","action_evidence","unit_evidence","visual_observation",
                  "viewport","observed_device","observed_state","before","trigger","after","restored"):
            if f in r:
                item[f] = r[f]
        found.append(item)
    found.sort(key=lambda x: (("interaction","screen","analogy","content").index(x["use"]),
                             x["source_type"]!="operator"))
    distinct = {}
    for item in found:
        distinct.setdefault(item["url"].rstrip("/"), item)
    return list(distinct.values())


def semantic_plan(records, references, patterns, context, inventory, *, reviews=(), candidates=()):
    prior = audience_plan(records, references, patterns, context, inventory, candidates=candidates, reviews=reviews)
    rows = []
    audience = context.get("public_audience")
    for region, audience_row, part in zip(prior["component_discovery"]["regions"],
                                         prior["audience_research"]["regions"], inventory, strict=True):
        row = dict(status="withheld", queries=[], recovery_query=None, ranked=[], analogies=[],
                   visual_gap=audience_row["visual_gap"], interaction_verified=False)
        rows.append(row)
        pair = part.get("public_measure")
        if (not audience_row["queries"] or not isinstance(pair,list) or len(pair)!=2
                or pair!=part.get("approved_measure") or not all(map(code,pair))):
            continue
        obj,unit = pair
        key = region["key"]
        sector,page,intent,role,task,state,device,component = key
        words = " ".join(x.replace("-", " ") for x in pair)
        row.update(status="keep-control", queries=[q+" "+words for q in audience_row["queries"]])
        for note in NOTES:
            if note[:8]==(sector,page,intent,audience,task,component,obj,unit):
                row["analogies"].append(dict(url=note[8], observation=note[9], limit=note[10],
                                             medium="diagram", date="2026-12-24"))
        row["ranked"] = qualify(key,audience,obj,unit,reviews,visual_allowed=valid_view(part.get("viewport"),device))
        if not row["ranked"]:
            # A domain-neutral phrase needs a fresh reader and object review.
            row["recovery_query"] = f'{obj} "{component}" "{unit}" {task}'.replace("-", " ")
        if row["ranked"]:
            use = row["ranked"][0]["use"]
            row["status"] = use
            row["interaction_verified"] = use=="interaction"
            if use in ("screen","interaction"):
                row["visual_gap"] = False
    return {**prior, "semantic_research":dict(schema="morphe.atlas.measure/1", regions=rows)}


def check_journeys(control, treatment):
    """Compare costs at each endpoint, including undo and return to useful focus."""
    losses = []
    for path in ("pointer", "keyboard"):
        for phase in ("choose","correct","return"):
            key = path+"/"+phase
            a,b = control[key], treatment[key]
            if not present(a,"result","focus") or not present(b,"result","focus"):
                raise ValueError("missing endpoint")
            if (a["result"],a["focus"])!=(b["result"],b["focus"]):
                losses.append((key,"endpoint"))
            if set(a["cost"])!={"activations","travel","disclosures"}:
                raise ValueError("missing metric")
            losses.extend((key,metric,delta) for metric,delta in compare_paths(a["cost"],b["cost"]))
    return losses
