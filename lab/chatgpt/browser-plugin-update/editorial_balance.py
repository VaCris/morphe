"""Additive editorial evidence and measured viewport diagnostics, never re-rank prior evidence."""
import math

ROLES={"linked","essential","incidental","none"}

def _text(v):
    return isinstance(v,str) and bool(v.strip())

def editorial_gap(key,view,record,role):
    if role not in ROLES: return "invalid-role"
    r=record.get("editorial_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True: return "unreviewed-editorial"
    if r.get("key")!=key or r.get("viewport")!=view or r.get("observation_id")!=record.get("observation_id"): return "wrong-scope"
    if r.get("role")!=role: return "role-mismatch"
    if not all(_text(r.get(k)) for k in ("locator","purpose","rationale")): return "missing-editorial-evidence"
    if role in {"linked","essential"}:
        if not _text(r.get("focal_subject")) or r.get("focal_visible") is not True: return "unverified-focal-subject"
    return None

def editorial_audit(args,view,lane,records,media_role,editorial_role):
    from state_coherence import coherence_audit
    previous=coherence_audit(args,view,lane,records,media_role)
    results=[]
    for record,rank in zip(records,previous["prior_metrics"]["ranks"],strict=True):
        reason="prior-"+rank["reason"]
        if rank["relevant"] and lane!="fact":
            reason=editorial_gap(args[0],view,record,editorial_role) or "editorial-reviewed"
        results.append({"rank":rank["rank"],"reviewed":reason=="editorial-reviewed","reason":reason})
    return {"previous":previous,"editorial":{"ranks":results,"reviewed_at_3":sum(r["reviewed"] for r in results[:3]),"denominator":previous["prior_metrics"]["denominator"]}}

def _number(v):
    return type(v) in (int,float) and math.isfinite(v)

def _rect(r):
    return isinstance(r,(list,tuple)) and len(r)==4 and all(_number(n) for n in r) and r[2]>0 and r[3]>0

def visible_fraction(rect,view):
    if not _rect(rect) or not isinstance(view,(tuple,list)) or len(view)!=2 or not all(_number(n) and n>0 for n in view): raise ValueError("invalid geometry")
    x,y,w,h=rect;vw,vh=view
    return max(0,min(x+w,vw)-max(x,0))*max(0,min(y+h,vh)-max(y,0))/(w*h)

def layout_audit(view,control,media,role,budget,focal_review=None):
    """Initial viewport relative rectangles; budgets are explicit per task, not WCAG."""
    if role not in ROLES or not isinstance(budget,dict): raise ValueError("invalid role or budget")
    gap=budget.get("max_gap_px")
    control_min=budget.get("control_min")
    media_min=budget.get("media_min")
    if not _number(control_min) or not 0<=control_min<=1: raise ValueError("invalid control budget")
    if role in {"linked","essential"} and (not _number(media_min) or not 0<media_min<=1): raise ValueError("invalid media budget")
    if role=="linked" and (not _number(gap) or gap<0): raise ValueError("invalid proximity budget")
    c=visible_fraction(control,view);m=visible_fraction(media,view) if media is not None else None
    gaps=[]
    if c+1e-6<control_min:gaps.append("control-visibility")
    distance=None
    if role in {"linked","essential"}:
        if m is None or m+1e-6<media_min:gaps.append("media-visibility")
        # Geometry does not prove recognizable content.
        if focal_review is not True:gaps.append("unreviewed-focal-subject")
    if role=="linked" and media is not None:
        x,y,w,h=control;X,Y,W,H=media
        distance=math.hypot(max(x-X-W,X-x-w,0),max(y-Y-H,Y-y-h,0))
        if distance>gap:gaps.append("control-media-distance")
    return {"control_visible":c,"media_visible":m,"distance_px":distance,
            "gaps":gaps,"budget_met":not gaps}
