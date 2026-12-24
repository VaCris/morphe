"""Offline F4.12 mirror. Human-reviewed observations, no crawler or source execution."""
from difflib import SequenceMatcher
from itertools import combinations
from component_discovery import component_plan
from adaptive_discovery import code
from datetime import date
from urllib.parse import urlsplit
import re

# Page numbers count the PDF cover. These records never close a viewport gap.
OBSERVATIONS = (
 ("R12-01", ("curling","end-score","count-points","hero","count-points","default","house-diagram"),
  "https://www.curling.ca/wp-content/uploads/2026/02/Getting-Started-in-Curling-Workbook.pdf", "PDF 13",
  "The house illustration and explanation of the two counting stones share a reading area.",
  "Link a numbered diagram to a persistent distance order. Avoid relying on handle colour."),
 ("R12-02", ("printing","paper-sizes","compare-formats","hero","compare-formats","default","size-chart"),
  "https://papersizelab.com/downloads/paper-size-chart-a0-a6-multilingual.pdf", "PDF 8",
  "Formats occupy rows and measurement units occupy separate columns.",
  "Compare width and height in parallel. Keep the unit in the heading and the selected value."),
 ("R12-03", ("maritime","signal-flags","identify-letter","hero","identify-letter","default","flag-alphabet"),
  "https://www.nationalww2museum.org/sites/default/files/2021-01/20-0537_Scout_Week_2021_Activity_Guide.pdf", "PDF 14",
  "Each flag is paired with a letter and spoken name.",
  "Make the symbol itself selectable. Keep letter and name adjacent. Supply a shape description."),
 ("R12-04", ("printing","paper-sizes","compare-formats","choice","choose-format","selected","format-picker"),
  "https://papersizelab.com/#converter", "Desktop A4 to A3 to A4",
  "The format selection changed the comparison and the dimensions together, then restored them.",
  "Synchronize selected row, unit and result. This observation does not establish touch behavior."),
)


def brief_queries(key):
    sector,page,intent,role,task,state,device,component=key
    platform={"narrow":"mobile","wide":"desktop","responsive":"web","tablet":"tablet"}[device]
    # Deduplicate whole phrases rather than dropping words from a technical term.
    def join(*phrases):
        return " ".join(dict.fromkeys(p.replace("-"," ") for p in phrases))
    return [join(sector,page,intent,component,"worked example"),
            join(sector,page,task,component,platform,{"selected":"change selection",
                 "open":"return to selection","default":"example"}.get(state,state))]


def rank_sources(key, records):
    """A review of the actual task is necessary in addition to matching the domain."""
    exact, adjacent = {}, {}
    for r in records:
        if not isinstance(r,dict) or r.get("reviewed") is not True:
            continue
        if r.get("key") != list(key) or r.get("outcome")!=key[2]:
            continue
        if not all(isinstance(r.get(k),str) and r[k].strip() for k in ("action","result","limit")):
            continue
        if r["action"]!=key[4] or r.get("source_type") not in ("operator","editorial"):
            continue
        if r["source_type"]=="operator" and r.get("first_party") is not True:
            continue
        if not isinstance(r.get("url"),str) or not isinstance(r.get("date"),str):
            continue
        try:
            u=urlsplit(r["url"])
            date.fromisoformat(r["date"])
            if (u.scheme!="https" or not u.hostname or "." not in u.hostname
                    or u.username is not None or u.port is not None or u.query or u.fragment
                    or re.search(r"[\s\\]",r["url"])):
                continue
        except ValueError:
            continue
        lane=exact if r["source_type"]=="operator" else adjacent
        lane.setdefault(r["url"].rstrip("/"),dict(url=r["url"],result=r["result"],limit=r["limit"],
            date=r["date"],source_type=r["source_type"]))
    return list(exact.values())+[v for k,v in adjacent.items() if k not in exact]


def task_plan(records,references,patterns,context,inventory,*,candidates=(),reviews=()):
    old=component_plan(records,references,patterns,context,inventory,candidates=candidates)
    rows=[]
    for prior in old["component_discovery"]["regions"]:
        row=dict(leads=[],ranked=[],queries=[],visual_gap=prior["visual_gap"],quality_verified=False)
        rows.append(row)
        if prior["status"]=="withheld":
            continue
        key=tuple(prior["key"])
        if not all(code(v) for v in key):
            continue
        row["ranked"]=rank_sources(key,reviews)
        for rid,match,url,method,observed,transfer in OBSERVATIONS:
            if key[:6]+key[7:]==match and (method.startswith("PDF") or key[6]=="wide"):
                row["leads"].append(dict(id=rid,url=url,method=method,date="2026-12-24",
                        observation=observed,proposal=transfer,viewport_match=False))
        if prior["queries"] or not row["ranked"]:
            row["queries"]=brief_queries(key)
    return {**old,"task_research":dict(schema="morphe.atlas.task/1",regions=rows)}


def similarities(batch):
    """Compare observed reading orders and controls at a common viewport."""
    results=[]
    for a,b in combinations(batch,2):
        if a["sector"]==b["sector"] or a["viewport"]!=b["viewport"]:
            continue
        def normalize(xs):
            return [" ".join(x.casefold().split()) for x in xs if isinstance(x,str) and x.strip()]
        x,y=normalize(a["order"]),normalize(b["order"])
        if min(len(x),len(y))<3 or not all(v.get(k) for v in (a,b) for k in ("control","detail")):
            raise ValueError("incomplete structural comparison")
        ratio=SequenceMatcher(None,x,y,autojunk=False).ratio()
        pair=all(normalize([a[k]])==normalize([b[k]]) for k in ("control","detail"))
        results.append(dict(sectors=[a["sector"],b["sector"]],viewport=a["viewport"],
            order_overlap=round(ratio,3),shared_control_detail=pair,review=pair or ratio>=0.8))
    return results
