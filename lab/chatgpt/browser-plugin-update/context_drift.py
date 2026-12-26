"""F4.21: audit reviewed facets and canonical identity before accepting discovery.

Offline cooperative mirror; never infer review from snippets or issue searches.
"""
from urllib.parse import urlsplit, urlunsplit
from adaptive_precision import approved_host, words
from adaptive_discovery import code
from relevance_research import accessible, relevance_plan, evaluate
from contextual_precision import scoped_qualify
from evidence_research import retain

FACETS = ("sector", "object", "purpose", "audience")

def reviewed_facets(record, expected):
    review = record.get("context_review")
    if not isinstance(review, dict) or review.get("reviewed") is not True:
        return "unreviewed-context"
    for facet, value in zip(FACETS, expected, strict=True):
        entry = review.get(facet)
        if not isinstance(entry, dict) or entry.get("value") != value:
            return "drift-" + facet
        if not isinstance(entry.get("evidence"), str) or not entry["evidence"].strip():
            return "missing-" + facet
    return None

def canonical(url):
    # No speculative path, query, www or cross-domain equivalence.
    if not isinstance(url, str):
        return None
    try:
        u = urlsplit(url)
        if (u.scheme != "https" or not u.hostname or "." not in u.hostname
                or u.username is not None or u.port is not None or u.query or u.fragment
                or any(c.isspace() or c == "\\" for c in url)):
            return None
        return urlunsplit(("https", u.hostname.lower(), u.path.rstrip("/"), "", ""))
    except ValueError:
        return None

def identity(record):
    url = canonical(record.get("url"))
    mirror = record.get("mirror_review")
    if (url and isinstance(mirror, dict) and mirror.get("reviewed") is True
            and canonical(mirror.get("observed_url")) == url
            and isinstance(mirror.get("evidence"), str) and mirror["evidence"].strip()
            and canonical(mirror.get("primary_url"))):
        return canonical(mirror["primary_url"])
    return url

def audit(args, view, lane, records, seen=None):
    key, audience, obj, unit = args
    expected = (key[0], obj, key[2], audience)
    seen = set() if seen is None else seen
    accepted, ranks, slots = [], [], {}
    for rank, record in enumerate(records, 1):
        reason, item = "access", None
        if accessible(record):
            reason = reviewed_facets(record, expected)
            if reason is None:
                eligible = scoped_qualify(args, view,
                    [dict(record, medium="text") if lane=="fact" else record], fresh=True)
                if eligible:
                    item = eligible[0]
                    if lane == "fact" and item["use"] != "content":
                        reason = "wrong-use"
                    elif lane != "fact" and item["use"] != "interaction":
                        reason = "wrong-use"
                else:
                    reason = "wrong-scope"
        relevant = False
        if item is not None and reason in (None, "wrong-use"):
            source = identity(record)
            if not source:
                reason = "invalid-identity"
            else:
                # Distinct evidence levels for the same source are not duplicates.
                token = (source, item["use"])
                # Count relevance only for the requested lane, but preserve
                # separately qualified weaker observations as F4.20 did.
                if reason is None:
                    if token in seen:
                        reason = "duplicate"
                    else:
                        seen.add(token)
                        relevant = True
                if token not in slots:
                    slots[token] = len(accepted)
                    accepted.append(item)
                elif (accepted[slots[token]]["source_type"] != "operator"
                      and item["source_type"] == "operator"):
                    accepted[slots[token]] = item
        ranks.append(dict(rank=rank, relevant=relevant, reason=reason or "accepted"))
    hits = [r["relevant"] for r in ranks]
    return accepted, dict(returned=len(records), denominator=min(3,len(records)),
        relevant_at_3=sum(hits[:3]), first_relevant=next((i+1 for i,h in enumerate(hits) if h),None),
        ranks=ranks)

def reformulate(key, part, audience):
    # All values originate in independently approved public fields from earlier gates.
    obj, unit = part["public_measure"]
    phrase = part["public_state_phrase"]
    if not all(map(code, (key[0], key[2], obj, unit, audience, phrase))):
        return None
    terms = words(key[0], obj, key[2], audience)
    return terms + " " + words(part["public_search_term"], phrase, "guide")

def drift_plan(records,references,patterns,context,inventory,*,reviews=(),rounds=None,candidates=()):
    prior = relevance_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    rounds = {} if rounds is None else rounds
    if not isinstance(rounds,dict) or any(type(i) is not int or not 0<=i<len(inventory) for i in rounds):
        raise ValueError("invalid round index")
    rows=[]
    for i,(reg,old,part) in enumerate(zip(prior["component_discovery"]["regions"],
            prior["relevance_research"]["regions"],inventory,strict=True)):
        row=dict(status=old["status"],best=old["best"],interaction=old["interaction"],
                 pending=None,completed=[],budget=3,incumbent_review="legacy")
        rows.append(row)
        supplied=rounds.get(i,[])
        def invalid():
            row.update(status="invalid-rounds",best=old["best"],interaction=old["interaction"],
                       pending=None,completed=[],incumbent_review="legacy")
        if not isinstance(supplied,list) or len(supplied)>3:
            invalid();continue
        if not old["pending"]:
            if supplied:invalid()
            continue
        key=reg["key"];view=part.get("viewport");audience=context["public_audience"]
        args=(key,audience,*part["public_measure"])
        host=approved_host(part,key)
        fact=words(key[0],part["public_measure"][0],"official") + (" site:"+host if host else "")
        state=words(part["public_search_term"],part["public_state_phrase"])
        retry=reformulate(key,part,audience)
        queue=[("fact",fact),("interaction",state),("interaction-retry",retry)]
        if row["best"]:queue=queue[1:]
        queries=set()
        queue=[(l,q) for l,q in queue if q and not(q in queries or queries.add(q))]
        n=0;seen=set()
        for lane,q in queue:
            if row["interaction"]:break
            if n==len(supplied):
                row.update(status="pending",pending=dict(lane=lane,query=q));break
            batch=supplied[n]
            if (not isinstance(batch,dict) or batch.get("lane")!=lane or batch.get("query")!=q
                    or not isinstance(batch.get("reviews"),list)):
                invalid();break
            eligible,metrics=audit(args,view,lane,batch["reviews"],seen)
            _,control=evaluate(args,view,lane,batch["reviews"])
            status,best=retain([row["best"]] if row["best"] else [],eligible)
            row.update(status=status,best=best,interaction=bool(best and best["use"]=="interaction"))
            if status=="upgrade":row["incumbent_review"]="context-reviewed"
            row["completed"].append(dict(lane=lane,query=q,control=control,**metrics));n+=1
        if n<len(supplied):invalid()
        elif not row["pending"] and not row["interaction"] and row["status"]!="invalid-rounds":
            row["status"]="retain" if row["best"] else "exhausted"
    return {**prior,"context_drift":dict(schema="morphe.atlas.drift/1",regions=rows)}
