"""Additive F4.26 diagnostics. Numeric proxies do not certify visual quality."""
from task_continuity import continuity_audit,number,text
from editorial_balance import visible_fraction

def finite_rect(r):
    return isinstance(r,(tuple,list)) and len(r)==4 and all(number(x) for x in r) and r[2]>0 and r[3]>0

def ratio_ok(x):
    return number(x) and 0<x<=1

def footprint(control,candidate,minimum=.98):
    if not finite_rect(control) or not finite_rect(candidate) or not ratio_ok(minimum):raise ValueError("invalid footprint")
    width=candidate[2]/control[2];height=candidate[3]/control[3]
    return dict(width=width,height=height,area=width*height,met=min(width,height,width*height)>=minimum-1e-9)

def cover_subjects(natural,frame,position,subjects,minimum=.98):
    """Normalized source boxes; excludes border radius, occlusion, and recognizability."""
    if not isinstance(natural,(tuple,list)) or len(natural)!=2 or not all(number(x) and x>0 for x in natural) or not finite_rect(frame) or not isinstance(position,(tuple,list)) or len(position)!=2 or not all(number(x) and 0<=x<=1 for x in position) or not ratio_ok(minimum) or not isinstance(subjects,dict) or not subjects:raise ValueError("invalid crop")
    iw,ih=natural;w,h=frame[2:];scale=max(w/iw,h/ih);sw,sh=iw*scale,ih*scale
    left=(sw-w)*position[0]/sw;top=(sh-h)*position[1]/sh;right=left+w/sw;bottom=top+h/sh
    covered={}
    for name,box in subjects.items():
        if not text(name) or not finite_rect(box) or min(box[:2])<0 or box[0]+box[2]>1+1e-9 or box[1]+box[3]>1+1e-9:raise ValueError("invalid subject")
        x,y,bw,bh=box;covered[name]=max(0,min(right,x+bw)-max(left,x))*max(0,min(bottom,y+bh)-max(top,y))/(bw*bh)
    return dict(crop=[left,top,right-left,bottom-top],coverage=covered,met=all(v>=minimum-1e-9 for v in covered.values()))

def focus_check(view,rect,hits,focused,outline,minimum=.98):
    if not finite_rect(rect) or not ratio_ok(minimum) or not isinstance(hits,list) or len(hits)<5 or any(type(x) is not bool for x in hits):raise ValueError("invalid focus evidence")
    fraction=visible_fraction(rect,view)
    return dict(fraction=fraction,hit_count=sum(hits),met=fraction>=minimum-1e-9 and all(hits) and focused is True and outline is True)

def travel(start,steps,plan):
    if not number(start) or start<0 or not isinstance(steps,list) or not isinstance(plan,(list,tuple)) or [s.get("step") for s in steps]!=list(plan):raise ValueError("invalid path")
    total=0;last=start
    for step in steps:
        y=step.get("scroll")
        if not number(y) or y<0:raise ValueError("invalid scroll")
        total+=abs(y-last);last=y
    return dict(start=start,end=last,travel=total)

def integrity_gap(key,view,record,role,plan):
    r=record.get("integrity_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True:return "unreviewed-integrity"
    if r.get("key")!=key or r.get("viewport")!=view or r.get("observation_id")!=record.get("observation_id") or r.get("action")!=record.get("observed_action") or r.get("role")!=role:return "wrong-integrity-scope"
    evidence=r.get("path")
    if not isinstance(evidence,list) or any(not isinstance(x,dict) or x.get("reviewed") is not True or x.get("observation_id")!=record.get("observation_id") or x.get("viewport")!=view or not text(x.get("locator")) for x in evidence):return "unreviewed-path"
    try:travel(r.get("start_scroll"),evidence,plan)
    except (ValueError,TypeError):return "invalid-path"
    for step in evidence:
        if step.get("keyboard") is True:
            try:x=focus_check(view,step.get("rect"),step.get("hits"),step.get("focused"),step.get("outline"))
            except (ValueError,TypeError):return "invalid-focus"
            if not x["met"]:return "clipped-or-obscured-focus"
    if "error" in plan and ("correction" not in plan or list(plan).index("error")>=list(plan).index("correction") or any(not text(evidence[list(plan).index(s)].get("outcome")) for s in ("error","correction"))):return "unverified-recovery"
    if role=="linked":
        f=r.get("footprint")
        if not isinstance(f,dict) or f.get("reviewed") is not True or not text(f.get("locator")):return "missing-footprint"
        try: result=footprint(f.get("control"),f.get("candidate"),f.get("minimum"))
        except (ValueError,TypeError):return "invalid-footprint"
        if not result["met"]:return "footprint-shrink"
    if role=="essential":
        photo=r.get("photo")
        if not isinstance(photo,dict) or photo.get("reviewed") is not True or not text(photo.get("locator")) or photo.get("recognizable_reviewed") is not True:return "unreviewed-subjects"
        try:result=cover_subjects(photo.get("natural"),photo.get("frame"),photo.get("position"),photo.get("subjects"),photo.get("minimum"))
        except (ValueError,TypeError):return "invalid-subjects"
        if not result["met"]:return "subject-cropped"
    return None

def integrity_audit(args,view,lane,records,media_role,role,plan):
    previous=continuity_audit(args,view,lane,records,media_role,role,plan)
    ranks=[]
    for record,p in zip(records,previous["journey"]["ranks"],strict=True):
        reason=("prior-"+p["reason"]) if not p["reviewed"] else (integrity_gap(args[0],view,record,role,plan) or "integrity-reviewed")
        ranks.append(dict(rank=p["rank"],reviewed=reason=="integrity-reviewed",reason=reason))
    return dict(previous=previous,integrity=dict(ranks=ranks,reviewed_at_3=sum(x["reviewed"] for x in ranks[:3]),denominator=previous["journey"]["denominator"]))
