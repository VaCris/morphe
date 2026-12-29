"""Bounded deterministic F4.31 checks; no retrieval/ranking or locale inference."""
from decimal import Decimal
from math import isfinite, hypot
import re

def parse_quantity(label, unit, profile):
    if not isinstance(label,str) or not isinstance(unit,str) or not unit or not isinstance(profile,dict):
        return None
    d,g=profile.get("decimal"),profile.get("group")
    signs=profile.get("minus",("-","−"))
    if d not in (".",",") or g not in (None,".",","," ","\u00a0","\u202f") or g==d or profile.get("group_size")!=3 or not isinstance(signs,(tuple,list)) or not set(signs)<= {"-","−"}:
        return None
    if not label.endswith(" "+unit):return None
    s=label[:-len(unit)-1]
    sign=""
    if s and s[0] in (*signs,"+"):
        sign="-" if s[0] in signs else "+";s=s[1:]
    integer=r"(?:[0-9]+"
    if g is not None:integer+=r"|[0-9]{1,3}(?:"+re.escape(g)+r"[0-9]{3})+"
    integer+=r")"
    if not re.fullmatch(integer+r"(?:"+re.escape(d)+r"[0-9]+)?",s):return None
    return Decimal(sign+(s.replace(g,"") if g else s).replace(d,"."))

def quantity_record(label,unit,profile):
    value=parse_quantity(label,unit,profile)
    return None if value is None else {"display":label,"raw":str(value),"unit":unit}

def glyph_review(records,allowed):
    if not records or not allowed:return False
    return all(isinstance(x,dict) and x.get("familyName") in allowed and type(x.get("isCustomFont")) is bool and type(x.get("glyphCount")) is int and x["glyphCount"]>0 for x in records)

def rect(r):
    return isinstance(r,(list,tuple)) and len(r)==4 and all(type(x) in (int,float) and isfinite(x) for x in r) and r[2]>0 and r[3]>0

def distance(a,b):
    return hypot(max(0,a[0]-b[0]-b[2],b[0]-a[0]-a[2]),max(0,a[1]-b[1]-b[3],b[1]-a[1]-a[3]))

def journey_gap(o,budget):
    keys=("control","visual","result","action")
    if not all(rect(o.get(k)) for k in keys) or type(budget) not in (int,float) or not isfinite(budget) or budget<0:return "invalid-geometry"
    if o.get("order")!=list(keys) or o.get("focus_preserved") is not True or o.get("context_visible") is not True:return "discontinuity"
    if any(distance(o[a],o[b])>budget for a,b in zip(keys,keys[1:])):return "distance"
    return None

def project_photo(frame,natural,position,region):
    if not rect(frame) or not rect(region) or not isinstance(natural,(list,tuple)) or len(natural)!=2 or not all(type(x) in (int,float) and isfinite(x) and x>0 for x in natural) or not isinstance(position,(list,tuple)) or len(position)!=2 or not all(type(x) in (int,float) and isfinite(x) and 0<=x<=1 for x in position):return None
    x,y,w,h=region
    if x<0 or y<0 or x+w>1 or y+h>1:return None
    a,b,fw,fh=frame;scale=min(fw/natural[0],fh/natural[1]);pw,ph=[n*scale for n in natural]
    px=a+(fw-pw)*position[0];py=b+(fh-ph)*position[1]
    return [px+x*pw,py+y*ph,w*pw,h*ph]

def photo_gap(o,region,tolerance=2):
    if o.get("decoded") is not True or o.get("identity_reviewed") is not True or o.get("non_color_cue") is not True or o.get("cue_visible") is not True:return "missing-evidence"
    p=project_photo(o.get("frame"),o.get("natural"),o.get("position"),region)
    if p is None or not rect(o.get("cue")) or any(abs(a-b)>tolerance for a,b in zip(p,o["cue"])):return "projection"
    return None

FACETS=("sector","region","object","audience","task","state","lane","query_id")
def scoped_review(query, candidates):
    from contextual_linkage import role_review
    rows=[]
    for i,c in enumerate(candidates[:3]):
        if not isinstance(c,dict):c={}
        reason=None
        if not all(query.get(k) and query.get(k)==c.get(k) for k in FACETS):reason="scope"
        elif c.get("lane")=="fact" and c.get("evidence")!="text":reason="lane"
        elif c.get("lane")=="visual" and c.get("evidence")!="rendered":reason="lane"
        elif c.get("lane")=="interaction" and c.get("evidence")!="interaction":reason="lane"
        rows.append({"rank":i+1,"url":c.get("url"),"scope_reason":reason})
    # Keep original sequence and duplicate handling, even when scope failed.
    prior=role_review(query,candidates)
    for i,r in enumerate(rows):
        p=prior["ranks"][i] if i<len(prior["ranks"]) else {"reason":"invalid-contract"}
        r["reason"]=r.pop("scope_reason") or p.get("reason")
        r["qualified"]=r["reason"]=="reviewed"
    return {"ranks":rows,"denominator":len(rows),"qualified":sum(x["qualified"] for x in rows)}

def promotion_ready(a,b,review):
    def digest(s):return isinstance(s,str) and re.fullmatch(r"[0-9a-f]{64}",s) is not None
    return bool(a.get("kind")==b.get("kind")=="installed-independent" and all(digest(x.get("archive_sha")) and digest(x.get("brief_sha")) and x.get("generation_id") for x in (a,b)) and a["archive_sha"]!=b["archive_sha"] and a["brief_sha"]==b["brief_sha"] and a["generation_id"]!=b["generation_id"] and review.get("human_approved") is True and review.get("reviewer") and review.get("evidence"))
