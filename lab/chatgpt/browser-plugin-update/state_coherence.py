"""Additive F4.22 consequence audit. Never upgrade an earlier evidence level."""
from context_drift import audit

def nonempty(value):
    return isinstance(value,str) and bool(value.strip())

def state_gap(key, record, media_role):
    """Check explicitly reviewed, scope-bound transition. No cross-source joins."""
    if media_role not in ("linked","context","none"):
        return "invalid-media-role"
    review=record.get("consequence_review")
    if not isinstance(review,dict) or review.get("reviewed") is not True:
        return "unreviewed-consequence"
    if review.get("key")!=key or review.get("observation_id")!=record.get("observation_id"):
        return "wrong-observation"
    if not all(nonempty(review.get(x)) for x in ("locator","initial","selected","restored","consequence")):
        return "missing-consequence"
    if review["initial"]==review["selected"] or review["restored"]!=review["initial"]:
        return "invalid-transition"
    if review.get("initial")!=record.get("before") or review.get("selected")!=record.get("after") or review.get("restored")!=record.get("restored"):
        return "transition-mismatch"
    if review.get("content_value")!=review["selected"] or review.get("restored_content_value")!=review["initial"]:
        return "content-mismatch"
    if media_role=="linked":
        if review.get("media_role")!="linked" or not nonempty(review.get("media_locator")):
            return "missing-linked-media"
        if review.get("media_value")!=review["selected"] or review.get("restored_media_value")!=review["initial"]:
            return "media-mismatch"
    elif review.get("media_role")!=media_role:
        return "media-role-mismatch"
    return None

def coherence_audit(args,view,lane,records,media_role):
    # Reuse F4.21 gate per rank, retain its full aggregate result unchanged.
    prior,metrics=audit(args,view,lane,records)
    ranks=[]
    for record,rank in zip(records,metrics["ranks"],strict=True):
        reason="prior-"+rank["reason"]
        if rank["relevant"] and lane!="fact":
            reason=state_gap(args[0],record,media_role) or "coherent"
        ranks.append({"rank":rank["rank"],"coherent":reason=="coherent","reason":reason})
    return {"prior":prior,"prior_metrics":metrics,"coherence":{"ranks":ranks,
        "coherent_at_3":sum(r["coherent"] for r in ranks[:3]),"denominator":metrics["denominator"]}}
