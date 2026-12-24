"""F4.18 offline state-aware discovery and tablet orientation qualification."""
from adaptive_discovery import code
from component_discovery import valid_view
from evidence_research import evidence_plan,retain,LEVELS
from semantic_research import qualify,present

def orientation(view):
    if not (isinstance(view,list) and len(view)==2 and all(type(n) is int and n>0 for n in view)):
        return None
    return "portrait" if view[1]>view[0] else "landscape" if view[0]>view[1] else "square"


def scoped_records(key,view,records,*,fresh=False):
    """Keep separately reviewed content. Only new, directly observed states support visual use."""
    result=[]
    for r in records:
        if not isinstance(r,dict):
            continue
        item=dict(r)
        if item.get("medium") in ("screen","interaction"):
            measured=item.get("viewport")
            orient_ok=key[6]!="tablet" or (orientation(measured) is not None and orientation(measured)==orientation(view))
            direct=(item.get("observed_component")==key[7] and item.get("observed_action")==key[4]
                    and item.get("source_kind") in ("interactive-tool","operator-interface")
                    and present(item,"observation_id","locator"))
            if not orient_ok or (fresh and not direct):
                item["medium"]="text"
        result.append(item)
    return result


def scoped_qualify(args,view,records,*,fresh=False):
    key=args[0]
    results=[]
    for record in scoped_records(key,view,records,fresh=fresh):
        for item in qualify(*args,[record],visual_allowed=valid_view(view,key[6])):
            if item["use"] in ("screen","interaction"):
                for field in ("observed_component","observed_action","source_kind","observation_id"):
                    if field in record:item[field]=record[field]
                item["orientation"]=orientation(record["viewport"])
            results.append(item)
    results.sort(key=lambda item:(-LEVELS.index(item["use"]),item["source_type"]!="operator"))
    unique={}
    for item in results:unique.setdefault(item["url"].rstrip("/"),item)
    return list(unique.values())


def precision_plan(records,references,patterns,context,inventory,*,reviews=(),retry_reviews=None,candidates=()):
    """Retain the earlier lanes as controls, make one new approved retry authoritative."""
    prior=evidence_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    rows=[]
    for reg,old,part in zip(prior["component_discovery"]["regions"],prior["evidence_research"]["regions"],inventory,strict=True):
        row=dict(status="withheld",query=None,retry=None,best=None,interaction=False,orientation=None)
        rows.append(row)
        if old["status"]=="withheld":
            continue
        key=reg["key"]
        view=part.get("viewport")
        row["orientation"]=orientation(view)
        if old["status"]=="retain-observation":
            row.update(status=old["status"],best=old["best"])
            continue
        args=(key,context["public_audience"],*part["public_measure"])
        visual=valid_view(view,key[6])
        incumbent=scoped_qualify(args,view,reviews)
        row["query"]=old["query"]
        alias=part.get("public_search_term")
        phrase=part.get("public_state_phrase")
        approved=(code(alias) and alias==part.get("approved_search_term")
                  and code(phrase) and phrase==part.get("approved_state_phrase")
                  and part.get("approved_search_key")==list(key)
                  and part.get("approved_state_key")==list(key))
        challenger=[]
        if not any(r["use"]=="interaction" for r in incumbent) and approved:
            if retry_reviews is None:
                platform={"narrow":"mobile","tablet":"tablet","wide":"desktop","responsive":"web"}[key[6]]
                suffix=" "+orientation(view) if key[6]=="tablet" and visual else ""
                row["retry"]=f'"{key[0]}" {alias} {phrase} {part["public_measure"][0]} {part["public_measure"][1]} {platform}{suffix}'.replace("-"," ")
            else:
                challenger=scoped_qualify(args,view,retry_reviews,fresh=True)
        status,best=retain(incumbent,challenger)
        row.update(status=status,best=best,interaction=bool(best and best["use"]=="interaction"))
        if row["interaction"]:row["query"]=row["retry"]=None
    return {**prior,"precision_research":dict(schema="morphe.atlas.precision/1",regions=rows)}
