"""F4.27 additive review. Geometry is a diagnostic, not conformance or ranking."""
import math
from visual_integrity import integrity_audit,finite_rect,focus_check,footprint
from task_continuity import number,text
from editorial_balance import visible_fraction

def view_ok(view):
    return isinstance(view,(tuple,list)) and len(view)==2 and all(number(x) and x>0 for x in view)

def edge_gap(a,b):
    if not finite_rect(a) or not finite_rect(b):raise ValueError("invalid box")
    dx=max(0,a[0]-b[0]-b[2],b[0]-a[0]-a[2]);dy=max(0,a[1]-b[1]-b[3],b[1]-a[1]-a[3])
    return math.hypot(dx,dy)

def settled_focus(view,s):
    """Viewport-only reveal policy, starting after native focus, no nested-scroll inference."""
    if not view_ok(view) or not isinstance(s,dict):return "invalid-focus"
    if s.get("settled") is not True or not text(s.get("target")) or s.get("active_before")!=s.get("target") or s.get("active_after")!=s.get("target"):return "unstable-focus"
    a,b=s.get("before_rect"),s.get("after_rect")
    y,z=s.get("before_scroll"),s.get("after_scroll")
    if not finite_rect(a) or not finite_rect(b) or not number(y) or not number(z) or min(y,z)<0:return "invalid-focus-geometry"
    if s.get("unchanged_value") is not True or s.get("unchanged_selection") is not True:return "changed-editor"
    if a[2]>view[0] or a[3]>view[1] or b[2]>view[0] or b[3]>view[1]:
        # Explicit exceptions remain unqualified in the full-containment gate.
        return "oversized-focus-exception"
    if abs(a[0]-b[0])>2 or abs(a[1]-(z-y)-b[1])>2 or abs(a[2]-b[2])>1 or abs(a[3]-b[3])>1:return "unmatched-focus-geometry"
    delta=z-y
    need=a[1] if a[1]<0 else max(0,a[1]+a[3]-view[1])
    if s.get("reveal")=="none":
        if abs(delta)>1:return "unsolicited-scroll"
    elif s.get("reveal")=="nearest":
        if abs(need)<1e-6 or abs(delta-need)>2:return "unnecessary-or-excessive-reveal"
    else:return "invalid-reveal"
    try:r=focus_check(view,b,s.get("hits"),True,s.get("outline"))
    except (TypeError,ValueError):return "invalid-focus-evidence"
    return None if r["met"] else "clipped-or-obscured-settled-focus"

def proximity(view,control,candidate,budget):
    if not view_ok(view) or not isinstance(budget,dict):raise ValueError("invalid scope")
    for r in (control,candidate):
        if not isinstance(r,dict) or not all(finite_rect(r.get(k)) for k in ("selector","result","confirm","focal")):raise ValueError("invalid geometry")
    minimum=budget.get("minimum")
    area=footprint(control["focal"],candidate["focal"],minimum)
    old=[edge_gap(control["selector"],control["result"]),edge_gap(control["result"],control["confirm"])]
    new=[edge_gap(candidate["selector"],candidate["result"]),edge_gap(candidate["result"],candidate["confirm"])]
    limits=budget.get("max_segments");tolerance=budget.get("max_segment_increase")
    if not isinstance(limits,list) or len(limits)!=2 or not all(number(x) and x>=0 for x in limits) or not number(tolerance) or tolerance<0:raise ValueError("invalid budget")
    met=area["met"] and all(n<=l+1e-9 and n<=o+tolerance+1e-9 for n,o,l in zip(new,old,limits))
    return dict(control=old,candidate=new,footprint=area,met=met)

def proximity_gap(key,view,record,role):
    r=record.get("focus_proximity_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True:return "unreviewed-focus-proximity"
    if r.get("key")!=key or r.get("viewport")!=view or r.get("role")!=role or r.get("observation_id")!=record.get("observation_id") or r.get("action")!=record.get("observed_action"):return "wrong-focus-proximity-scope"
    seq=r.get("sequence");order=r.get("order")
    if not isinstance(order,list) or len(order)<2 or not all(text(x) for x in order) or len(set(order))!=len(order) or not isinstance(seq,list) or any(not isinstance(x,dict) for x in seq):return "unreviewed-sequence"
    expected=[("Tab",x) for x in order]+[("Shift+Tab",x) for x in reversed(order[:-1])]
    if [(x.get("direction"),x.get("target")) for x in seq]!=expected:return "wrong-focus-order"
    for s in seq:
        if s.get("reviewed") is not True or s.get("observation_id")!=r["observation_id"] or s.get("viewport")!=view or s.get("key")!=key or s.get("role")!=role or s.get("action")!=record.get("observed_action"):return "cross-focus-observation"
        gap=settled_focus(view,s)
        if gap:return gap
    if role=="linked":
        a,b=r.get("control"),r.get("candidate")
        for x in (a,b):
            if not isinstance(x,dict) or x.get("key")!=key or x.get("viewport")!=view or x.get("role")!=role or x.get("state")!=record.get("after") or x.get("action")!=record.get("observed_action") or x.get("reviewed") is not True or not text(x.get("observation_id")) or not text(x.get("locator")):return "wrong-proximity-scope"
        if b["observation_id"]!=r["observation_id"]:return "cross-proximity-observation"
        previous=record["integrity_review"]["footprint"]
        if previous["control"]!=a.get("focal") or previous["candidate"]!=b.get("focal"):return "cross-footprint"
        try:p=proximity(view,a,b,r.get("budget"))
        except (TypeError,ValueError):return "invalid-proximity-budget"
        if not p["met"]:return "proximity-or-footprint-regression"
    return None

def focus_proximity_audit(args,view,lane,records,media_role,role,plan):
    previous=integrity_audit(args,view,lane,records,media_role,role,plan)
    ranks=[]
    for record,p in zip(records,previous["integrity"]["ranks"],strict=True):
        reason=("prior-"+p["reason"]) if not p["reviewed"] else (proximity_gap(args[0],view,record,role) or "focus-proximity-reviewed")
        ranks.append(dict(rank=p["rank"],reviewed=reason=="focus-proximity-reviewed",reason=reason))
    return dict(previous=previous,focus_proximity=dict(ranks=ranks,reviewed_at_3=sum(r["reviewed"] for r in ranks[:3]),denominator=previous["integrity"]["denominator"]))
