"""F4.15 scoped discovery and geometry review. Offline, no page requests."""
from semantic_research import semantic_plan
from component_discovery import valid_view
from math import isfinite

SCOPE = ("model-railways","scale-calculator","convert-length","detail","convert-length",
         "active","wide","model-size","railway-modellers","model-length","millimetres")
OBS = dict(url="https://n-club-finland.org/en/calculator.html", date="2026-12-24",
           locator="Prototype to model length, N 1:160", viewport=[1363,936],
           audience="N scale modellers converting prototype lengths",
           observed="Prototype dimension and Scale model dimension separated by a swap control.",
           before="160 mm yields 1 mm", trigger="Replace with 320 mm and Tab",
           after="2 mm", restored="160 mm and Tab yields 1 mm",
           limit="Only this N conversion. No scale selection, swap, pointer or narrow evidence.")


def direction(goal, cleared=False):
    return {"recognize-material":"photo" if cleared is True else "request-cleared-photo",
            "explain-form":"illustration", "locate":"diagram",
            "compare-values":"typography"}.get(goal,"review")


def spatial_plan(records,references,patterns,context,inventory,*,reviews=(),candidates=()):
    plan=semantic_plan(records,references,patterns,context,inventory,reviews=reviews,candidates=candidates)
    rows=[]
    for reg,prior,part in zip(plan["component_discovery"]["regions"],
                              plan["semantic_research"]["regions"],inventory,strict=True):
        row=dict(query=None,retry=None,observation=None,status="withheld")
        rows.append(row)
        if not prior["queries"]:
            continue
        key=reg["key"]
        s,page,intent,role,task,state,device,component=key
        audience=context["public_audience"]
        obj,unit=part["public_measure"]
        if tuple(key)+(audience,obj,unit)==SCOPE and valid_view(part.get("viewport"),device):
            row.update(status="observed-conversion",observation=dict(OBS,viewport=list(OBS["viewport"])))
        elif prior["interaction_verified"]:
            row.update(status="retain-interaction")
        else:
            row.update(status="inspect",query=(
                f'"{s}" {page} {audience} {component} {task} {obj} {unit} {state} '
                + {"narrow":"mobile","wide":"desktop","tablet":"tablet","responsive":"web"}[device]).replace("-"," "),
                retry=f'"{s}" {obj} "{component}" "{unit}" {task}'.replace("-"," "))
    return {**plan,"spatial_research":dict(schema="morphe.atlas.spatial/1",regions=rows)}


def silhouette(width,height,boxes):
    """Visible bounds [x,y,w,h] of non-overlapping leaves grouped by semantic role."""
    if not all(isfinite(n) and n>0 for n in (width,height)) or not boxes:
        raise ValueError("missing viewport or regions")
    cells=set()
    areas={}
    for role,rects in boxes.items():
        if not rects:
            raise ValueError("empty role")
        areas[role]=0
        for x,y,w,h in rects:
            if not (0<=x<x+w<=width+.01 and 0<=y<y+h<=height+.01):
                raise ValueError("outside viewport")
            areas[role]+=w*h
            cells.update(10*j+i for j in range(10) for i in range(10)
                         if x<(i+1)*width/10 and x+w>i*width/10
                         and y<(j+1)*height/10 and y+h>j*height/10)
    return dict(view=[width,height],mask=sorted(cells),
                shares={r:v/sum(areas.values()) for r,v in areas.items()},
                dominant=max(areas,key=areas.get))


def compare(a,b):
    if a["view"]!=b["view"] or a["shares"].keys()!=b["shares"].keys():
        raise ValueError("unmatched sample")
    i,j=set(a["mask"]),set(b["mask"])
    overlap=len(i&j)/len(i|j)
    shift=sum(abs(a["shares"][r]-b["shares"][r]) for r in a["shares"])/2
    return dict(overlap=overlap,shift=shift,same_lead=a["dominant"]==b["dominant"],
                review=overlap>=.8 and shift<=.15)
