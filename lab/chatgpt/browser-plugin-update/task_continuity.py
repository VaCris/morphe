"""F4.25 additive journey qualification and measurement; no aesthetic ranking."""
import math
from task_media_proximity import relation_audit
from editorial_balance import visible_fraction
REQUIRED=("initial","choice","detail","confirm","restore")
def text(x):return isinstance(x,str) and bool(x.strip())
def number(x):return type(x) in (int,float) and math.isfinite(x)
def journey_gap(key,view,record,role,plan):
    if not isinstance(plan,(tuple,list)) or len(plan)<2 or len(set(plan))!=len(plan) or any(not text(s) for s in plan):
        raise ValueError("invalid declared journey")
    r=record.get("journey_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True:return "unreviewed-journey"
    if r.get("key")!=key or r.get("viewport")!=view or r.get("observation_id")!=record.get("observation_id"):return "wrong-scope"
    if r.get("role")!=role or r.get("action")!=record.get("observed_action"):return "role-action-mismatch"
    steps=r.get("steps")
    if not isinstance(steps,list) or any(not isinstance(x,dict) for x in steps) or [s.get("step") for s in steps]!=list(plan):return "incomplete-or-unordered"
    for s in steps:
        if s.get("observation_id")!=record.get("observation_id") or s.get("viewport")!=view:return "cross-observation"
        if s.get("reviewed") is not True or not all(text(s.get(k)) for k in ("locator","outcome","state")):return "unverified-step"
    states={s["step"]:s["state"] for s in steps}
    for k,prior in (("initial","before"),("choice","after"),("detail","after"),("confirm","after"),("restore","restored")):
        if k in states and states[k]!=record.get(prior):return "state-mismatch"
    if "unavailable" in plan and steps[list(plan).index("unavailable")].get("blocked") is not True:return "unverified-unavailable"
    if role=="linked" and any(s.get("focal_reviewed") is not True for s in steps if s["step"] in ("initial","choice","restore")):return "unreviewed-focal"
    return None

def continuity_audit(args,view,lane,records,media_role,role,plan):
    prior=relation_audit(args,view,lane,records,media_role,role)
    rows=[]
    for record,p in zip(records,prior["relation"]["ranks"],strict=True):
        reason=("prior-"+p["reason"]) if not p["reviewed"] else (journey_gap(args[0],view,record,role,plan) or "journey-reviewed")
        rows.append(dict(rank=p["rank"],reviewed=reason=="journey-reviewed",reason=reason))
    return dict(previous=prior,journey=dict(ranks=rows,reviewed_at_3=sum(r["reviewed"] for r in rows[:3]),denominator=prior["relation"]["denominator"]))

def journey_geometry(view,steps,plan,budget):
    """Actual scroll offsets; no manufactured initial-scroll reset. Reports geometry only."""
    if not isinstance(steps,list) or [s.get("step") for s in steps]!=list(plan):raise ValueError("wrong journey order")
    vmin=budget.get("visible_min");max_travel=budget.get("max_travel")
    if not number(vmin) or not 0<vmin<=1 or not number(max_travel) or max_travel<0:raise ValueError("invalid budget")
    travel=0;last=0;rows=[]
    for s in steps:
        y=s.get("scroll_y")
        if not number(y) or y<0:raise ValueError("invalid scroll")
        travel+=abs(y-last);last=y
        fraction=visible_fraction(s["target"],view)
        gaps=[]
        if fraction+1e-6<vmin:gaps.append("target-visibility")
        if s.get("unobscured") is not True:gaps.append("obscured-target")
        if s.get("keyboard") is True and (s.get("focused") is not True or s.get("outline") is not True):gaps.append("focus")
        focal=s.get("focal")
        ratio=None;area=None
        if focal is not None:
            area=visible_fraction(focal,view)*focal[2]*focal[3];ratio=focal[2]/focal[3]
            expected=budget.get("aspect")
            if expected is not None:
                tol=budget.get("aspect_tolerance")
                if not number(expected) or expected<=0 or not number(tol) or tol<0:raise ValueError("invalid aspect")
                if abs(ratio-expected)>tol:gaps.append("focal-aspect")
        elif budget.get("aspect") is not None:gaps.append("missing-focal")
        rows.append(dict(step=s["step"],scroll_y=y,visible=fraction,focal_ratio=ratio,focal_area=area,gaps=gaps))
    return dict(steps=rows,travel=travel,travel_met=travel<=max_travel,budget_met=travel<=max_travel and not any(r["gaps"] for r in rows))
