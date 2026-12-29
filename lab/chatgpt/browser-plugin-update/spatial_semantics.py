"""Additive spatial relation review; does not modify ranking or earlier audit."""
from focus_proximity import focus_proximity_audit, view_ok
from visual_integrity import finite_rect
from task_continuity import number,text

def contract_ok(c):
    if not isinstance(c,dict) or not text(c.get("rationale")):return False
    kind=c.get("kind")
    if kind=="none":return True
    ids=c.get("ids");labels=c.get("labels")
    if not isinstance(ids,list) or len(ids)<2 or not all(text(i) for i in ids) or len(set(ids))!=len(ids):return False
    if not isinstance(labels,dict) or set(labels)!=set(ids) or not all(text(x) for x in labels.values()) or len(set(labels.values()))!=len(ids):return False
    if kind=="axis":
        bounds=c.get("bounds");dirs=c.get("directions")
        return (text(c.get("unit")) and text(c.get("frame")) and isinstance(bounds,list)
          and len(bounds)==len(ids)+1 and all(number(x) for x in bounds)
          and all(a<b for a,b in zip(bounds,bounds[1:]))
          and isinstance(dirs,list) and bool(dirs) and all(d in ("down","right","left","up") for d in dirs)
          and c.get("metric") in (True,False) and isinstance(c.get("metric"),bool))
    if kind=="topology":
        edges=c.get("edges")
        return (text(c.get("frame")) and isinstance(edges,list) and bool(edges)
            and all(isinstance(e,list) and len(e)==2 and all(text(i) and i in ids for i in e) and e[0]!=e[1] for e in edges)
            and len({tuple(e) for e in edges})==len(edges))
    return False

def observation_gap(c,o,selected):
    """Validate measured boxes plus separately reviewed readable semantics.
    No claim that metadata alone proves observed geometry or accessibility."""
    if not contract_ok(c) or c["kind"]=="none" or not isinstance(o,dict):return "invalid-spatial-contract"
    ids=c["ids"];nodes=o.get("nodes")
    if not isinstance(nodes,list) or any(not isinstance(n,dict) for n in nodes) or [n.get("id") for n in nodes]!=ids:return "wrong-reading-order"
    if any(n.get("label")!=c["labels"][n["id"]] or n.get("accessible_label")!=n["label"] or n.get("visible") is not True or not finite_rect(n.get("rect")) for n in nodes):return "missing-spatial-label-or-geometry"
    if selected not in ids or o.get("selected")!=selected or o.get("result")!=selected or o.get("marked")!=selected or o.get("non_color_cue") is not True:return "wrong-spatial-state"
    if o.get("frame")!=c["frame"] or o.get("frame_visible") is not True:return "lost-reference-frame"
    if c["kind"]=="axis":
        direction=o.get("direction")
        if direction not in c["directions"] or o.get("direction_visible") is not True or o.get("unit")!=c["unit"] or o.get("bounds")!=c["bounds"]:return "lost-axis-semantics"
        axis=0 if direction in ("left","right") else 1
        sign=1 if direction in ("right","down") else -1
        starts=[sign*(n["rect"][axis]+(n["rect"][axis+2] if sign<0 else 0)) for n in nodes]
        spans=[n["rect"][axis+2] for n in nodes]
        cross=[n["rect"][1-axis]+n["rect"][3-axis]/2 for n in nodes]
        if max(cross)-min(cross)>2:return "misaligned-axis"
        if any(b<a+s-1 for a,s,b in zip(starts,spans,starts[1:])):return "reversed-or-overlapping-axis"
        if c["metric"]:
            total=sum(spans);extent=c["bounds"][-1]-c["bounds"][0]
            if any(abs(s/total-(b-a)/extent)>.035 for s,a,b in zip(spans,c["bounds"],c["bounds"][1:])):return "distorted-metric-scale"
            if any(abs(b-a-s)>2 for a,s,b in zip(starts,spans,starts[1:])):return "discontinuous-metric-axis"
    else:
        if o.get("edges")!=c["edges"] or o.get("text_edges")!=c["edges"] or o.get("connections_reviewed") is not True:return "lost-connectivity"
        for i,a in enumerate(nodes):
            x,y,w,h=a["rect"]
            for b in nodes[i+1:]:
                xx,yy,ww,hh=b["rect"]
                if min(x+w,xx+ww)>max(x,xx) and min(y+h,yy+hh)>max(y,yy):return "overlapping-topology"
    return None

def spatial_gap(key,view,record,role,contract):
    if not view_ok(view) or not contract_ok(contract):return "invalid-spatial-contract"
    r=record.get("spatial_review")
    if not isinstance(r,dict) or r.get("reviewed") is not True:return "unreviewed-spatial-semantics"
    common=dict(key=key,viewport=view,role=role,action=record.get("observed_action"))
    if any(r.get(k)!=v for k,v in common.items()) or r.get("observation_id")!=record.get("observation_id") or r.get("kind")!=contract["kind"]:return "wrong-spatial-scope"
    if contract["kind"]=="none":
        return None if r.get("rationale")==contract["rationale"] else "unexplained-nonspatial"
    states=r.get("states"); expected=[("selected",record.get("after")),("confirmed",record.get("after")),("restored",record.get("restored"))]
    if not isinstance(states,list) or any(not isinstance(s,dict) for s in states) or [(s.get("state"),s.get("selected")) for s in states]!=expected:return "missing-spatial-states"
    for s in states:
        if any(s.get(k)!=v for k,v in common.items()) or s.get("observation_id")!=r["observation_id"] or s.get("reviewed") is not True:return "cross-spatial-observation"
        g=observation_gap(contract,s,s["selected"])
        if g:return g
    return None

def spatial_audit(args,view,lane,records,media_role,role,plan,contract):
    previous=focus_proximity_audit(args,view,lane,records,media_role,role,plan)
    ranks=[]
    for record,p in zip(records,previous["focus_proximity"]["ranks"],strict=True):
        reason=("prior-"+p["reason"]) if not p["reviewed"] else (spatial_gap(args[0],view,record,role,contract) or "spatial-reviewed")
        ranks.append(dict(rank=p["rank"],reviewed=reason=="spatial-reviewed",reason=reason))
    return dict(previous=previous,spatial=dict(ranks=ranks,reviewed_at_3=sum(r["reviewed"] for r in ranks[:3]),denominator=previous["focus_proximity"]["denominator"]))
