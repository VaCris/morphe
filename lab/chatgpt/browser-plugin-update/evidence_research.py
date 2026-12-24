"""Compare reviewed evidence without sending queries or mutating earlier lanes."""
from adaptive_discovery import code
from component_discovery import valid_view
from semantic_research import qualify
from spatial_research import spatial_plan

LEVELS=("content","analogy","screen","interaction")


def retain(control, retry):
    """A later hit must strictly improve evidence for the same qualified decision."""
    def score(item):
        return LEVELS.index(item["use"]),item["source_type"]=="operator"
    best=max(control,key=score,default=None)
    challenger=max(retry,key=score,default=None)
    if challenger and (not best or score(challenger)>score(best)):
        return "upgrade",challenger
    return ("retain",best) if best else ("gap",None)


def evidence_plan(records,references,patterns,context,inventory,*,reviews=(),retry_reviews=None,candidates=()):
    prior=spatial_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    rows=[]
    for reg,base,part,old in zip(prior["component_discovery"]["regions"],
            prior["spatial_research"]["regions"],inventory,prior["semantic_research"]["regions"],strict=True):
        row=dict(status="withheld",best=None,query=None,retry=None,interaction=False)
        rows.append(row)
        if base["status"]=="withheld":
            continue
        if base["observation"]:
            row.update(status="retain-observation",best=base["observation"])
            continue
        key=reg["key"]
        obj,unit=part["public_measure"]
        args=(key,context["public_audience"],obj,unit)
        control=old["ranked"]
        row["query"]=base["query"]
        alias=part.get("public_search_term")
        permitted=(code(alias) and alias==part.get("approved_search_term") and
                   part.get("approved_search_key")==list(key))
        retry=[]
        if not old["interaction_verified"] and permitted:
            if retry_reviews is None:
                device={"narrow":"mobile","wide":"desktop","responsive":"web","tablet":"tablet"}[key[6]]
                row["retry"]=f'"{key[0]}" {alias} {obj} {unit} {device}'.replace("-"," ")
            else:
                retry=qualify(*args,retry_reviews,visual_allowed=valid_view(part.get("viewport"),key[6]))
        status,best=retain(control,retry)
        row.update(status=status,best=best,interaction=bool(best and best["use"]=="interaction"))
        if row["interaction"]:
            row["query"]=row["retry"]=None
    return {**prior,"evidence_research":dict(schema="morphe.atlas.evidence/1",regions=rows)}


def component(task):
    return {"inspect-sequence":"phase-strip","compare-dimensions":"dimension-rows",
            "recognize-symbol":"symbol-palette","inspect-portrait":"caption-disclosure"}.get(task,"review")


def crop(source,frame,subject,anchor):
    """Visible source fraction after CSS cover, with normalized focal rectangle."""
    w,h=source
    a,b=frame
    x,y,r,t=subject
    u,v=anchor
    if not (all(type(i) is int and i>0 for i in (w,h,a,b)) and
            0<=x<r<=1 and 0<=y<t<=1 and 0<=u<=1 and 0<=v<=1):
        raise ValueError("invalid crop")
    scale=max(a/w,b/h)
    dx,dy=a/(w*scale),b/(h*scale)
    left,top=(1-dx)*u,(1-dy)*v
    return dict(visible=[left,top,left+dx,top+dy],
                fits=left<=x and top<=y and left+dx>=r and top+dy>=t)
