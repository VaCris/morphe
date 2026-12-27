"""Additive F4.24 same-observation source review and per-state geometry."""
import math
from editorial_balance import editorial_audit, layout_audit, visible_fraction, ROLES

STATES=("initial","selected","restored")
def _text(v): return isinstance(v,str) and bool(v.strip())
def _number(v): return type(v) in (int,float) and math.isfinite(v)
def _positive(v): return _number(v) and v>0

def relation_gap(key,view,record,role):
    r=record.get("relation_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True: return "unreviewed-relation"
    if r.get("key")!=key or r.get("viewport")!=view or r.get("observation_id")!=record.get("observation_id"): return "wrong-scope"
    if r.get("role")!=role: return "role-mismatch"
    if not all(_text(r.get(k)) for k in ("control_locator","action","rationale")): return "missing-relation"
    if r["action"]!=record.get("observed_action"): return "action-mismatch"
    if role in ("linked","essential"):
        if not all(_text(r.get(k)) for k in ("media_locator","focal_subject")): return "missing-media"
        if r.get("focal_reviewed") is not True: return "unreviewed-focal"
    if role=="linked":
        if not all(_text(r.get(k)) for k in STATES): return "missing-state"
        if (r["initial"],r["selected"],r["restored"])!=(record.get("before"),record.get("after"),record.get("restored")): return "state-mismatch"
        if r["initial"]==r["selected"] or r["initial"]!=r["restored"]: return "invalid-restoration"
    return None

def relation_audit(args,view,lane,records,media_role,role):
    prior=editorial_audit(args,view,lane,records,media_role,role)
    rows=[]
    for record,e,c in zip(records,prior["editorial"]["ranks"],prior["previous"]["coherence"]["ranks"],strict=True):
        reason="prior-"+e["reason"]
        if e["reviewed"]:
            if role=="linked" and (media_role!="linked" or not c["coherent"]): reason="prior-consequence"
            else: reason=relation_gap(args[0],view,record,role) or "relation-reviewed"
        rows.append({"rank":e["rank"],"reviewed":reason=="relation-reviewed","reason":reason})
    return {"previous":prior,"relation":{"ranks":rows,"reviewed_at_3":sum(x["reviewed"] for x in rows[:3]),"denominator":prior["editorial"]["denominator"]}}

def _intersection(r,view):
    v=visible_fraction(r,view)
    return v*r[2]*r[3]

def geometry_audit(view,states,role,budget):
    """Meaningful rects per state; geometry is not focal recognition or WCAG."""
    if role not in ROLES or not isinstance(states,dict) or set(states)!=set(STATES) or not isinstance(budget,dict):
        raise ValueError("invalid state scope")
    required=role in ("linked","essential")
    min_area=budget.get("focal_area_min")
    if required and not _positive(min_area): raise ValueError("missing focal area budget")
    details={}
    for state in STATES:
        s=states[state]
        if not isinstance(s,dict): raise ValueError("invalid state")
        control=s.get("control"); media=s.get("media"); focal=s.get("focal")
        previous=layout_audit(view,control,media,role,budget,s.get("focal_reviewed"))
        gaps=list(previous["gaps"]); area=None
        if required:
            if focal is None: gaps.append("missing-focal-geometry")
            else:
                area=_intersection(focal,view)
                if media is None or focal[0]<media[0]-1e-6 or focal[1]<media[1]-1e-6 or focal[0]+focal[2]>media[0]+media[2]+1e-6 or focal[1]+focal[3]>media[1]+media[3]+1e-6:
                    gaps.append("focal-outside-media")
                if area+1e-6<min_area: gaps.append("focal-footprint")
                if visible_fraction(focal,view)+1e-6<budget["media_min"]: gaps.append("focal-visibility")
                if role=="linked":
                    x,y,w,h=control; X,Y,W,H=focal
                    distance=math.hypot(max(x-X-W,X-x-w,0),max(y-Y-H,Y-y-h,0))
                    if distance>budget["max_gap_px"]: gaps.append("control-focal-distance")
        details[state]={"previous":previous,"focal_visible_area":area,"gaps":gaps,"budget_met":not gaps}
    return {"states":details,"budget_met":all(v["budget_met"] for v in details.values())}
