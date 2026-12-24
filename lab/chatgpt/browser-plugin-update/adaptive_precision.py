"""F4.19: sequential fact/state discovery with exact reviewed evidence gates.

No searches are sent by this module. Results are explicit, reviewed batches.
Previous plans remain unchanged controls. Search text never qualifies a source.
"""
import re
from adaptive_discovery import code
from contextual_precision import precision_plan, scoped_qualify
from evidence_research import retain

HOST = re.compile(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}")

def approved_host(part, key):
    host = part.get("public_operator_host")
    if (isinstance(host, str) and len(host) <= 253 and HOST.fullmatch(host)
            and host == part.get("approved_operator_host")
            and part.get("approved_operator_key") == list(key)
            and host.rsplit(".",1)[-1] not in ("local","internal","invalid","test","localhost","onion")):
        return host
    return None

def words(*parts):
    return " ".join(dict.fromkeys(" ".join(parts).replace("-", " ").split()))

def queries(part, key, host):
    alias, phrase = part["public_search_term"], part["public_state_phrase"]
    obj = part["public_measure"][0]
    fact = words(key[0],obj,"official")
    state = words(alias,phrase)
    fallback = words(key[0],alias,"guide")
    if host:
        fact += " site:"+host
        fallback = state+" site:"+host
    return [("fact",fact),("interaction",state),("interaction-retry",fallback)]

def staged_plan(records,references,patterns,context,inventory,*,reviews=(),rounds=None,candidates=()):
    """One outstanding search per region, max three completed searches.

    rounds maps inventory index to ordered {lane, query, reviews} batches.
    Missing batch is pending; an empty reviews list is a completed search.
    """
    prior=precision_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    if rounds is None: rounds={}
    if not isinstance(rounds,dict) or any(type(i) is not int or not 0<=i<len(inventory) for i in rounds):
        raise ValueError("invalid round index")
    rows=[]
    for i,(reg,old,part) in enumerate(zip(prior["component_discovery"]["regions"],
                prior["precision_research"]["regions"],inventory,strict=True)):
        row=dict(status=old["status"],best=old["best"],interaction=old["interaction"],
                 pending=None,completed=[],budget=3,operator_host=None)
        rows.append(row)
        supplied=rounds.get(i,[])
        if not isinstance(supplied,list) or len(supplied)>3:
            row["status"]="invalid-rounds";continue
        if not old["retry"]:
            if supplied:row["status"]="invalid-rounds"
            continue
        key=reg["key"]
        view=part.get("viewport")
        args=(key,context["public_audience"],*part["public_measure"])
        host=approved_host(part,key);row["operator_host"]=host
        queue=queries(part,key,host)
        # Keep reviewed facts. Do not spend a fact search if a qualified incumbent exists.
        if row["best"]:queue=queue[1:]
        # Deduplicate exact queries before budgeting.
        seen=set();queue=[(lane,q) for lane,q in queue if not (q in seen or seen.add(q))]
        n=0
        for lane,q in queue:
            if row["interaction"]:break
            if n>=len(supplied):
                row["pending"]=dict(lane=lane,query=q);row["status"]="pending";break
            batch=supplied[n]
            if (not isinstance(batch,dict) or batch.get("lane")!=lane or batch.get("query")!=q
                    or not isinstance(batch.get("reviews"),list)):
                row["status"]="invalid-rounds";break
            incoming=batch["reviews"]
            if lane=="fact":
                # A text acquisition query is not a visual observation, whatever its result advertises.
                incoming=[dict(r,medium="text") for r in incoming if isinstance(r,dict)]
            eligible=scoped_qualify(args,view,incoming,fresh=True)
            incumbent=[row["best"]] if row["best"] else []
            status,best=retain(incumbent,eligible)
            row.update(status=status,best=best,interaction=bool(best and best["use"]=="interaction"))
            row["completed"].append(dict(lane=lane,query=q,eligible=len(eligible)))
            n+=1
        if n<len(supplied):
            row.update(status="invalid-rounds",pending=None)
        elif row["pending"] is None and not row["interaction"] and row["status"]!="invalid-rounds":
            row["status"]="exhausted" if not row["best"] else "retain"
        if row["status"]=="invalid-rounds":
            # A malformed transcript cannot authorize a fresh transfer.
            row.update(best=old["best"],interaction=old["interaction"],pending=None,completed=[])
    return {**prior,"staged_research":dict(schema="morphe.atlas.staged/1",regions=rows)}
