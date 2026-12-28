"""F4.30 additive, bounded lab checks. No source crawling or rank mutation."""
import math,re
from decimal import Decimal,InvalidOperation
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode

FACETS=('sector','object','audience','region','task','state')
def txt(x):return isinstance(x,str) and bool(x.strip())
def num(x):return type(x) in (int,float) and math.isfinite(x)
def vec(x,n):return isinstance(x,(list,tuple)) and len(x)==n and all(num(v) for v in x)
def rect(x):return vec(x,4) and x[2]>0 and x[3]>0
def same(a,b,tol=1.5):return vec(a,len(b)) and all(abs(x-y)<=tol for x,y in zip(a,b))
def canonical(url):
    if not txt(url):return None
    try:
        u=urlsplit(url)
        if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:return None
        host=u.hostname.lower();port=u.port
        if port and port!={'http':80,'https':443}[u.scheme]:host+=f':{port}'
        q=sorted((k,v) for k,v in parse_qsl(u.query,keep_blank_values=True) if not k.lower().startswith('utm_') and k.lower() not in ('fbclid','gclid'))
        return urlunsplit((u.scheme,host,u.path.rstrip('/') or '/',urlencode(q),''))
    except (ValueError,TypeError):return None

def role_review(contract,leads):
    """Retain input ranks, denominator and all rejections, not a replacement ranker."""
    if not isinstance(contract,dict) or not all(txt(contract.get(k)) for k in FACETS) or contract.get('lane') not in ('fact','visual','interaction') or not isinstance(leads,list):return {'valid':False,'ranks':[],'reviewed_at_3':0,'denominator':0}
    lane=contract['lane'];seen=set();mirrors=set();rows=[]
    for i,x in enumerate(leads[:3],1):
        if not isinstance(x,dict):x={}
        url=canonical(x.get('url'));m=x.get('mirror_group');duplicate=bool(url in seen or txt(m) and m in mirrors)
        if url:seen.add(url)
        if txt(m):mirrors.add(m)
        reason='reviewed'
        if not url:reason='invalid-url'
        elif duplicate:reason='duplicate-source'
        elif x.get('access')!='direct' or x.get('inspected') is not True or not txt(x.get('locator')):reason='uninspected'
        elif x.get('source_type')!='sector-primary':reason='adjacent-only'
        elif any(x.get(k)!=contract[k] for k in FACETS):reason='scope-mismatch'
        elif lane=='fact' and x.get('evidence') not in ('text','rendered','interaction'):reason='wrong-evidence'
        elif lane in ('visual','interaction') and (x.get('evidence') not in (('rendered','interaction') if lane=='visual' else ('interaction',)) or not vec(contract.get('viewport'),2) or x.get('viewport')!=contract['viewport'] or not txt(x.get('observation_id'))):reason='unobserved-viewport'
        elif lane=='interaction' and (not all(txt(x.get(k)) for k in ('before','after','restored','trigger')) or x['before']==x['after'] or x['before']!=x['restored']):reason='unobserved-action'
        rows.append({'rank':i,'url':url,'reviewed':reason=='reviewed','reason':reason})
    return {'valid':True,'ranks':rows,'reviewed_at_3':sum(r['reviewed'] for r in rows),'denominator':len(rows)}

def localized(label,unit,notation):
    if not txt(label) or not txt(unit) or not isinstance(notation,dict):return None
    d,g=notation.get('decimal'),notation.get('group')
    if (d,g) not in (('.',','),(',','.')) or notation.get('group_size')!=3 or not label.endswith(' '+unit):return None
    value=label[:-len(unit)-1];dd,gg=re.escape(d),re.escape(g)
    if not re.fullmatch(r'[+-]?(?:[0-9]+|[0-9]{1,3}(?:'+gg+r'[0-9]{3})+)(?:'+dd+r'[0-9]+)?',value):return None
    try:return Decimal(value.replace(g,'').replace(d,'.'))
    except InvalidOperation:return None

def transform(kind,x):
    if not num(x):raise ValueError('invalid number')
    if kind=='linear':return x
    if kind=='log10' and x>0:return math.log10(x)
    if kind=='sqrt' and x>=0:return math.sqrt(x)
    raise ValueError('invalid transform/domain')
def axis_plan(c):
    if not isinstance(c,dict) or not txt(c.get('unit')) or not txt(c.get('direction_label')) or not isinstance(c.get('items'),list) or len(c['items'])<2 or not isinstance(c.get('segments'),list) or not c['segments']:return None
    try:
        seg=c['segments'];kind=c.get('transform')
        for s in seg:
            if not isinstance(s,dict) or not vec(s.get('domain'),2) or not vec(s.get('range'),2):return None
            a,b=s['domain'];x,y=s['range']
            if not transform(kind,a)<transform(kind,b) or not 0<=x<y<=1:return None
        if seg[0]['range'][0]!=0 or seg[-1]['range'][1]!=1 or any(a['domain'][1]>=b['domain'][0] or a['range'][1]>=b['range'][0] for a,b in zip(seg,seg[1:])) or len(seg)>1 and not txt(c.get('break_label')):return None
        grouped={};ids=set()
        for item in c['items']:
            if not isinstance(item,dict) or not txt(item.get('id')) or item['id'] in ids or not txt(item.get('name')) or not num(item.get('raw')) or localized(item.get('label'),c['unit'],c.get('notation'))!=Decimal(str(item['raw'])):return None
            ids.add(item['id']);v=item['raw']
            match=next((s for s in seg if s['domain'][0]<=v<=s['domain'][1]),None)
            if not match:return None
            lo,hi=match['domain'];a,b=match['range'];p=a+(b-a)*(transform(kind,v)-transform(kind,lo))/(transform(kind,hi)-transform(kind,lo))
            group=grouped.setdefault(v,{'raw':v,'position':p,'ids':[],'label':item['label']})
            if group['label']!=item['label']:return None
            group['ids'].append(item['id'])
        return [grouped[k] for k in sorted(grouped)]
    except (ValueError,TypeError,OverflowError,InvalidOperation):return None

def axis_gap(c,o,selected):
    groups=axis_plan(c)
    if groups is None or not isinstance(o,dict):return 'invalid-axis'
    if o.get('direction_label')!=c['direction_label'] or o.get('direction_visible') is not True or o.get('unit')!=c['unit'] or o.get('transform')!=c['transform']:return 'axis-meaning'
    a,b=o.get('start'),o.get('end')
    if not vec(a,2) or not vec(b,2):return 'track'
    axis=0 if abs(b[0]-a[0])>=abs(b[1]-a[1]) else 1;delta=b[axis]-a[axis];cross=1-axis
    if abs(delta)<24 or abs(a[cross]-b[cross])>1.5:return 'track'
    orient=('right' if delta>0 else 'left') if axis==0 else ('down' if delta>0 else 'up')
    if o.get('direction')!=orient:return 'direction'
    def point(pos):
        p=list(a);p[axis]+=delta*pos;return p
    tol=max(1.5,.012*abs(delta))
    breaks=o.get('breaks');seg=c['segments']
    if not isinstance(breaks,list) or len(breaks)!=len(seg)-1:return 'break'
    for x,l,r in zip(breaks,seg,seg[1:]):
        if not isinstance(x,dict) or x.get('visible') is not True or x.get('label')!=c['break_label'] or not same(x.get('start'),point(l['range'][1]),tol) or not same(x.get('end'),point(r['range'][0]),tol):return 'break'
    marks=o.get('marks');ids=[i for g in groups for i in g['ids']]
    if not isinstance(marks,list) or len(marks)!=len(groups) or selected not in ids or o.get('selected')!=selected or o.get('result')!=selected or o.get('non_color_cue') is not True or o.get('selectable_ids')!=[x['id'] for x in c['items']]:return 'selection'
    prev=None
    for m,g in zip(marks,groups):
        if not isinstance(m,dict) or m.get('ids')!=g['ids'] or m.get('label')!=g['label'] or m.get('count')!=len(g['ids']) or m.get('count_visible') is not True or m.get('active')!=(selected in g['ids']) or not same(m.get('center'),point(g['position']),tol):return 'point'
        if prev is not None and abs(m['center'][axis]-prev)<2:return 'merged-unequal'
        prev=m['center'][axis]
    return None

def branch_gap(c,o,state,selected):
    if not isinstance(c,dict) or not isinstance(o,dict):return 'invalid-branch'
    nodes=c.get('nodes');edges=c.get('edges');routes=c.get('routes')
    if not isinstance(nodes,dict) or not nodes or not all(txt(k) and txt(v) for k,v in nodes.items()) or not isinstance(edges,list) or not edges or not isinstance(routes,dict) or len(routes)<2:return 'invalid-branch'
    if any(not isinstance(e,list) or len(e)!=2 or any(not txt(n) or n not in nodes for n in e) or e[0]==e[1] for e in edges) or len({tuple(e) for e in edges})!=len(edges):return 'invalid-branch'
    route_edges={}
    for k,r in routes.items():
        if not txt(k) or not isinstance(r,list) or len(r)<2 or any(not txt(n) or n not in nodes for n in r) or len(set(r))!=len(r):return 'invalid-route'
        path=[list(e) for e in zip(r,r[1:])]
        if any(e not in edges for e in path):return 'invalid-route'
        route_edges[k]=path
    if {tuple(e) for p in route_edges.values() for e in p}!={tuple(e) for e in edges}:return 'uncovered-edge'
    if o.get('state')!=state or o.get('selected')!=selected or o.get('edges')!=edges or o.get('text_edges')!=edges or o.get('labels')!=nodes:return 'branch-scope'
    if state in ('initial','restored'):
        if selected is not None or o.get('confirmed') is not None or o.get('highlighted')!=[] or o.get('preview_explicit') is not True or o.get('route_text')!=[]:return 'false-preview'
    elif state in ('selected','confirmed'):
        if not txt(selected) or selected not in routes or o.get('confirmed')!=(selected if state=='confirmed' else None) or o.get('highlighted')!=route_edges[selected] or o.get('route_text')!=routes[selected] or o.get('non_color_cue') is not True:return 'wrong-route'
    else:return 'unknown-state'
    return None

def contains(a,b,tol=1.5):
    return rect(a) and rect(b) and a[0]-tol<=b[0] and a[1]-tol<=b[1] and b[0]+b[2]<=a[0]+a[2]+tol and b[1]+b[3]<=a[1]+a[3]+tol

def photo_gap(c,o,selected):
    if not isinstance(c,dict) or not isinstance(o,dict) or not vec(c.get('natural'),2) or min(c['natural'])<=0 or not isinstance(c.get('subjects'),dict) or not c['subjects']:return 'invalid-photo'
    subjects=c['subjects'];natural=c['natural']
    if any(not txt(k) or not contains([0,0,1,1],r,0) for k,r in subjects.items()):return 'invalid-subject'
    frame=o.get('frame');painted=o.get('painted')
    if o.get('decoded') is not True or o.get('natural')!=natural or not rect(frame) or not rect(painted) or not contains(frame,painted) or o.get('fit')!='contain' or o.get('identity_reviewed') is not True:return 'image-evidence'
    scale=min(frame[2]/natural[0],frame[3]/natural[1]);w=natural[0]*scale;h=natural[1]*scale
    expected=[frame[0]+(frame[2]-w)/2,frame[1]+(frame[3]-h)/2,w,h]
    if not same(painted,expected):return 'painted-geometry'
    if o.get('selected')!=selected or o.get('visible_subjects')!=list(subjects):return 'subject-state'
    if selected is None:return None if o.get('cue') is None else 'false-cue'
    if not txt(selected) or selected not in subjects or o.get('non_color_cue') is not True or o.get('cue_id')!=selected:return 'wrong-subject'
    x,y,w,h=subjects[selected];a,b,p,q=painted
    if not same(o.get('cue'),[a+x*p,b+y*q,w*p,h*q]):return 'cue-geometry'
    return None

def action_gap(c,o):
    if not isinstance(c,dict) or not isinstance(o,dict) or not num(c.get('max_detail_action')) or c['max_detail_action']<0 or not all(rect(o.get(k)) for k in ('detail','action')):return 'invalid-action'
    a,b=o['detail'],o['action']
    gap=math.hypot(max(0,a[0]-b[0]-b[2],b[0]-a[0]-a[2]),max(0,a[1]-b[1]-b[3],b[1]-a[1]-a[3]))
    if gap>c['max_detail_action']+1.5:return 'action-gap'
    return None if o.get('focus_preserved') is True and o.get('context_preserved') is True else 'action-continuity'
