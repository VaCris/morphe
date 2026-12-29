"""Bounded deterministic F4.32 validators; no retrieval engine or locale inference."""
from decimal import Decimal
import re,math
from localized_continuity import scoped_review,project_photo,rect

def parse_complex(label,unit,profile):
    if not isinstance(label,str) or not isinstance(unit,str) or not unit or not isinstance(profile,dict) or any(ord(c)<32 or ord(c) in range(0x202a,0x202f) or ord(c) in range(0x2066,0x206a) for c in label):return None
    d,g=profile.get('decimal'),profile.get('group')
    p,s=profile.get('primary'),profile.get('secondary')
    f=profile.get('fraction_group_size')
    signs=profile.get('minus', ['-','−'])
    if d not in ('.',',') or g not in (None,'.',',',' ','\u00a0','\u202f') or d==g or type(p)!=int or type(s)!=int or not 1<=p<=4 or not 1<=s<=4 or (f is not None and (type(f)!=int or not 1<=f<=4 or g is None)) or not isinstance(signs,(list,tuple)) or any(x not in ('-','−') for x in signs):return None
    if not label.endswith(' '+unit):return None
    t=label[:-len(unit)-1];sign=''
    if t and t[0] in (*signs,'+'):
        sign='-' if t[0] in signs else '+';t=t[1:]
    parts=t.split(d)
    if len(parts)>2:return None
    def digits(x):return re.fullmatch('[0-9]+',x) is not None
    ints=parts[0].split(g) if g else [parts[0]]
    if not all(digits(x) for x in ints):return None
    if len(ints)>1 and not (len(ints[-1])==p and 1<=len(ints[0])<=s and all(len(x)==s for x in ints[1:-1])):return None
    dec=''
    if len(parts)==2:
        fs=parts[1].split(g) if g else [parts[1]]
        if not all(digits(x) for x in fs):return None
        if len(fs)>1 and (f is None or not all(len(x)==f for x in fs[:-1]) or not 1<=len(fs[-1])<=f):return None
        dec='.'+''.join(fs)
    return Decimal(sign+''.join(ints)+dec)

def quantity_record(label,unit,profile):
    v=parse_complex(label,unit,profile)
    return None if v is None else dict(display=label,raw=str(v),unit=unit)

def glyph_matrix(contract,observations):
    """Each isolated single codepoint must have exactly one observed glyph in a declared font."""
    if not isinstance(contract,list) or not contract or not isinstance(observations,list):return False
    expected={}
    for x in contract:
        if not isinstance(x,dict):return False
        role,ch,fonts=x.get('role'),x.get('char'),x.get('fonts')
        if not isinstance(role,str) or not role or not isinstance(ch,str) or len(ch)!=1 or not isinstance(fonts,list) or not fonts or any(not isinstance(f,dict) or not isinstance(f.get('familyName'),str) or type(f.get('isCustomFont')) is not bool for f in fonts):return False
        k=(role,ch)
        if k in expected:return False
        expected[k]=[(f['familyName'],f['isCustomFont']) for f in fonts]
    seen=set()
    for o in observations:
        if not isinstance(o,dict):return False
        k=(o.get('role'),o.get('char'));actual=o.get('platform')
        if k not in expected or k in seen or not isinstance(actual,list) or len(actual)!=1:return False
        v=actual[0]
        if not isinstance(v,dict) or type(v.get('glyphCount')) is not int or v['glyphCount']!=1 or type(v.get('isCustomFont')) is not bool or (v.get('familyName'),v.get('isCustomFont')) not in expected[k]:return False
        seen.add(k)
    return seen==set(expected)

def directed_route(nodes,edges,sequence):
    if not isinstance(nodes,list) or not nodes or any(not isinstance(n,str) or not n for n in nodes) or len(set(nodes))!=len(nodes) or not isinstance(edges,list) or not isinstance(sequence,list) or not sequence:return None
    lookup={}
    for e in edges:
        if not isinstance(e,dict):return None
        i,a,b=e.get('id'),e.get('from'),e.get('to')
        if not isinstance(i,str) or not i or i in lookup or a not in nodes or b not in nodes:return None
        lookup[i]=(a,b)
    route=[]
    for i in sequence:
        if not isinstance(i,str) or i not in lookup:return None
        a,b=lookup[i]
        if route and route[-1]!=a:return None
        if not route:route.append(a)
        route.append(b)
    return route

def route_review(nodes,edges,sequence,observed):
    route=directed_route(nodes,edges,sequence)
    if route is None or not isinstance(observed,dict):return False
    return observed.get('sequence')==sequence and observed.get('route')==route and observed.get('directed_edges')==edges and observed.get('arrowheads_observed') is True and observed.get('reciprocal_separated') is True and observed.get('no_node_intersection') is True and observed.get('focus_preserved') is True

def orientation(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def crossing(a,b,c,d):
    eps=1e-10
    def on(a,b,p):return abs(orientation(a,b,p))<=eps and min(a[0],b[0])-eps<=p[0]<=max(a[0],b[0])+eps and min(a[1],b[1])-eps<=p[1]<=max(a[1],b[1])+eps
    def opposite(x,y):return (x>eps and y<-eps) or (x<-eps and y>eps)
    return (opposite(orientation(a,b,c),orientation(a,b,d)) and opposite(orientation(c,d,a),orientation(c,d,b))) or any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)))

def polygon_valid(points):
    if not isinstance(points,list) or not 3<=len(points)<=128 or any(not isinstance(p,(list,tuple)) or len(p)!=2 or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in p) for p in points):return False
    if len(set(map(tuple,points)))!=len(points):return False
    n=len(points);area=sum(points[i][0]*points[(i+1)%n][1]-points[i][1]*points[(i+1)%n][0] for i in range(n))
    if abs(area)<1e-9:return False
    # Collinear adjacent edges may be redundant but must not reverse/overlap.
    for i in range(n):
        a,b,c=points[i-1],points[i],points[(i+1)%n]
        if abs(orientation(a,b,c))<1e-10 and sum((b[j]-a[j])*(c[j]-b[j]) for j in range(2))<0:return False
        for j in range(i+1,n):
            if j==i+1 or (i==0 and j==n-1):continue
            if crossing(points[i],points[(i+1)%n],points[j],points[(j+1)%n]):return False
    return True

def project_polygon(frame,natural,position,points):
    if not polygon_valid(points):return None
    painted=project_photo(frame,natural,position,[0,0,1,1])
    if painted is None:return None
    x,y,w,h=painted
    return [[x+u*w,y+v*h] for u,v in points]

def polygon_review(o,points,tolerance=2):
    if not isinstance(o,dict) or any(o.get(k) is not True for k in ('decoded','identity_reviewed','non_color_cue','cue_visible')) or not isinstance(o.get('subject_id'),str) or not o.get('subject_id') or o.get('cue_id')!=o.get('subject_id') or o.get('fit')!='contain':return False
    expected=project_polygon(o.get('frame'),o.get('natural'),o.get('position'),points)
    actual=o.get('cue_points')
    return expected is not None and isinstance(actual,list) and len(actual)==len(expected) and all(isinstance(a,(list,tuple)) and len(a)==2 and all(type(v) in (int,float) and math.isfinite(v) and abs(v-e)<=tolerance for v,e in zip(a,b)) for a,b in zip(actual,expected))

def evidence_review(query,candidates):
    if not isinstance(query,dict) or not isinstance(candidates,list):return dict(ranks=[],denominator=0,qualified=0)
    prior=scoped_review(query,candidates)
    for r,c in zip(prior['ranks'],candidates):
        if not r['qualified']:continue
        reason=None
        if not all(isinstance(c.get(k),str) and c[k].strip() for k in ('source_provenance','observation_id','locator','claim_id')) or c.get('claim_id')!=query.get('claim_id'):reason='missing-claim-provenance'
        elif c.get('locator_kind') not in ('section','paragraph','element','timestamp'):reason='non-specific-locator'
        elif c.get('lane') in ('visual','interaction') and c.get('observed_region')!=query.get('region'):reason='unobserved-region'
        elif c.get('lane')=='interaction' and (not isinstance(c.get('state_locators'),dict) or set(c['state_locators'])!={'before','after','restored','trigger'} or any(not isinstance(x,str) or not x.strip() for x in c['state_locators'].values())):reason='missing-state-locators'
        if reason:r['reason']=reason;r['qualified']=False
    prior['qualified']=sum(r['qualified'] for r in prior['ranks'])
    return prior
