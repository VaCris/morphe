"""F4.20: review-gated acquisition, bounded alternate queries and lane metrics."""
from adaptive_precision import approved_host, words, staged_plan
from contextual_precision import scoped_qualify
from evidence_research import retain

def alternate(part,key):
    return approved_host(dict(public_operator_host=part.get("public_alternate_host"),
        approved_operator_host=part.get("approved_alternate_host"),
        approved_operator_key=part.get("approved_alternate_key")),key)

def accessible(record):
    # A snippet/failed/open-but-unreviewed result is never evidence.
    return (isinstance(record,dict) and record.get("access_status")=="inspected"
            and record.get("access_reviewed") is True
            and isinstance(record.get("access_locator"),str)
            and bool(record["access_locator"].strip())
            and record.get("access_locator")==record.get("locator"))

def evaluate(args,view,lane,items):
    # Measure the original first three results, not a filtered denominator.
    # Repeated URLs earn no additional relevant rank.
    accepted=[]; hits=[]; seen=set()
    for record in items:
        if not accessible(record):
            hits.append(False);continue
        incoming=dict(record,medium="text") if lane=="fact" else record
        eligible=scoped_qualify(args,view,[incoming],fresh=True)
        if not eligible:
            hits.append(False);continue
        item=eligible[0]; url=item["url"].rstrip("/")
        relevant=item["use"]=="content" if lane=="fact" else item["use"]=="interaction"
        hits.append(relevant and url not in seen)
        seen.add(url);accepted.append(item)
    return accepted,dict(returned=len(items),inspected=sum(map(accessible,items)),
        relevant_at_3=sum(hits[:3]),denominator=min(3,len(items)),
        first_relevant=next((i+1 for i,h in enumerate(hits) if h),None))

def relevance_plan(records,references,patterns,context,inventory,*,reviews=(),rounds=None,candidates=()):
    prior=staged_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    rounds={} if rounds is None else rounds
    if not isinstance(rounds,dict) or any(type(i) is not int or not 0<=i<len(inventory) for i in rounds):
        raise ValueError("invalid round index")
    rows=[]
    for i,(reg,old,part) in enumerate(zip(prior["component_discovery"]["regions"],
            prior["staged_research"]["regions"],inventory,strict=True)):
        row=dict(status=old["status"],best=old["best"],interaction=old["interaction"],
                 pending=None,completed=[],budget=3)
        rows.append(row); supplied=rounds.get(i,[])
        def invalid():
            row.update(status="invalid-rounds",best=old["best"],interaction=old["interaction"],pending=None,completed=[])
        if not isinstance(supplied,list) or len(supplied)>3:
            invalid();continue
        if not old["pending"]:
            if supplied:invalid()
            continue
        key=reg["key"];view=part.get("viewport")
        args=(key,context["public_audience"],*part["public_measure"])
        host=approved_host(part,key); alt=alternate(part,key)
        state=words(part["public_search_term"],part["public_state_phrase"])
        fact=words(key[0],part["public_measure"][0],"official")
        # A constrained factual query does not imply permission to repeat that host.
        if host:fact+=" site:"+host
        fallback=words(key[0],part["public_search_term"],part["public_state_phrase"],"guide")
        if alt and alt!=host:fallback=state+" site:"+alt
        queue=[("fact",fact),("interaction",state),("interaction-retry",fallback)]
        if row["best"]:queue=queue[1:]
        seen=set();queue=[(l,q) for l,q in queue if not(q in seen or seen.add(q))]
        n=0
        for lane,q in queue:
            if row["interaction"]:break
            if n==len(supplied):
                row.update(status="pending",pending=dict(lane=lane,query=q));break
            batch=supplied[n]
            if not isinstance(batch,dict) or batch.get("lane")!=lane or batch.get("query")!=q or not isinstance(batch.get("reviews"),list):
                invalid();break
            items=batch["reviews"]; eligible,metrics=evaluate(args,view,lane,items)
            status,best=retain([row["best"]] if row["best"] else [],eligible)
            row.update(status=status,best=best,interaction=bool(best and best["use"]=="interaction"))
            row["completed"].append(dict(lane=lane,query=q,**metrics));n+=1
        if n<len(supplied):invalid()
        elif not row["pending"] and not row["interaction"] and row["status"]!="invalid-rounds":
            row["status"]="retain" if row["best"] else "exhausted"
    return {**prior,"relevance_research":dict(schema="morphe.atlas.relevance/1",regions=rows)}
