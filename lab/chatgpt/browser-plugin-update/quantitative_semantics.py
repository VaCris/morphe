"""F4.29 bounded quantitative and directed-path review. No ranking mutation."""
import math,re
from spatial_semantics import spatial_audit
from focus_proximity import focus_proximity_audit, view_ok
from task_continuity import number,text
from visual_integrity import finite_rect

DIRECTIONS={'right':(0,1),'left':(0,-1),'down':(1,1),'up':(1,-1)}
TRANSFORMS={'linear':lambda x:x,'log10':math.log10,'sqrt':math.sqrt}
def pair(x):return isinstance(x,(list,tuple)) and len(x)==2 and all(number(n) for n in x)
def ids_ok(c):
    ids=c.get('ids')
    return isinstance(ids,list) and len(ids)>=2 and all(text(x) for x in ids) and len(set(ids))==len(ids) and isinstance(c.get('labels'),dict) and set(c['labels'])==set(ids) and all(text(x) for x in c['labels'].values()) and len(set(c['labels'].values()))==len(ids)
def transform(c,x):
    if not number(x) or not isinstance(c.get('transform'),str) or c.get('transform') not in TRANSFORMS:raise ValueError('unsupported transform')
    if c['transform']=='log10' and x<=0 or c['transform']=='sqrt' and x<0:raise ValueError('outside domain')
    y=TRANSFORMS[c['transform']](x)
    if not number(y):raise ValueError('nonfinite transform')
    return y
def label_value(label,unit):
    # Bounded canonical numeric labels; localized/compound notations require an explicit new parser.
    m=re.fullmatch(r'([+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?) +'+re.escape(unit),label)
    return float(m[1]) if m else None

def axis_contract(c):
    if not ids_ok(c) or not all(text(c.get(k)) for k in ('unit','frame','direction_label','rationale')):return False
    if not isinstance(c.get('directions'),list) or not c['directions'] or any(not isinstance(d,str) or d not in DIRECTIONS for d in c['directions']):return False
    raw=c.get('raw');segments=c.get('segments')
    if not isinstance(raw,dict) or set(raw)!=set(c['ids']) or not isinstance(segments,list) or not segments:return False
    if any(not isinstance(s,dict) or not pair(s.get('domain')) or not pair(s.get('range')) for s in segments):return False
    try:
        if any(transform(c,s['domain'][0])>=transform(c,s['domain'][1]) or not 0<=s['range'][0]<s['range'][1]<=1 for s in segments):return False
        if segments[0]['range'][0]!=0 or segments[-1]['range'][1]!=1:return False
        if any(a['domain'][1]>=b['domain'][0] or a['range'][1]>=b['range'][0] for a,b in zip(segments,segments[1:])):return False
        if any(not number(raw[x]) or label_value(c['labels'][x],c['unit'])!=raw[x] or not any(lo<=raw[x]<=hi for lo,hi in (s['domain'] for s in segments)) for x in c['ids']):return False
        values=[transform(c,raw[x]) for x in c['ids']]
        return all(a<b for a,b in zip(values,values[1:])) and (len(segments)==1 or text(c.get('break_label')))
    except (ValueError,TypeError,OverflowError):return False
def position(c,x):
    for s in c['segments']:
        a,b=s['domain'];lo,hi=s['range']
        if a<=x<=b:return lo+(hi-lo)*(transform(c,x)-transform(c,a))/(transform(c,b)-transform(c,a))
    raise ValueError('value in excluded domain')
def point_gap(c,o,selected):
    if not isinstance(c,dict) or not axis_contract(c) or not isinstance(o,dict):return 'invalid-point-contract'
    d=o.get('direction')
    if not isinstance(d,str) or d not in c['directions'] or o.get('direction_label')!=c['direction_label'] or o.get('direction_visible') is not True or o.get('unit')!=c['unit'] or o.get('frame')!=c['frame'] or o.get('transform')!=c['transform']:return 'lost-axis-meaning'
    a,b=o.get('start'),o.get('end')
    if not pair(a) or not pair(b):return 'missing-measured-track'
    axis,sign=DIRECTIONS[d];extent=sign*(b[axis]-a[axis]);cross=1-axis
    if extent<24 or abs(a[cross]-b[cross])>2:return 'invalid-axis-track'
    breaks=o.get('breaks')
    if not isinstance(breaks,list) or len(breaks)!=len(c['segments'])-1:return 'lost-axis-break'
    for gap,l,r in zip(breaks,c['segments'],c['segments'][1:]):
        if not isinstance(gap,dict) or gap.get('visible') is not True or gap.get('label')!=c.get('break_label') or not pair(gap.get('start')) or not pair(gap.get('end')):return 'lost-axis-break'
        for pt,want in [(gap['start'],l['range'][1]),(gap['end'],r['range'][0])]:
            if abs(pt[cross]-a[cross])>2 or abs(sign*(pt[axis]-a[axis])/extent-want)>max(.012,1.5/extent):return 'distorted-axis-break'
    nodes=o.get('nodes')
    if not isinstance(nodes,list) or any(not isinstance(n,dict) for n in nodes) or [n.get('id') for n in nodes]!=c['ids']:return 'wrong-point-order'
    if selected not in c['ids'] or any(o.get(k)!=selected for k in ('selected','result','marked')) or o.get('non_color_cue') is not True:return 'wrong-point-state'
    for n in nodes:
        i=n['id'];p=n.get('center')
        if n.get('visible') is not True or n.get('label')!=c['labels'][i] or n.get('accessible_label')!=n['label'] or not number(n.get('raw')) or n['raw']!=c['raw'][i] or not pair(p):return 'wrong-point-value'
        if abs(p[cross]-a[cross])>2 or abs(sign*(p[axis]-a[axis])/extent-position(c,c['raw'][i]))>max(.012,1.5/extent):return 'distorted-point-scale'
    if any(sign*(q['center'][axis]-p['center'][axis])<2 for p,q in zip(nodes,nodes[1:])):return 'overlapping-points'
    return None

def inside(p,r,t=0):
    x,y,w,h=r;return x+t<p[0]<x+w-t and y+t<p[1]<y+h-t
def boundary(p,r,tol=2):
    x,y,w,h=r
    return x-tol<=p[0]<=x+w+tol and y-tol<=p[1]<=y+h+tol and min(abs(p[0]-x),abs(p[0]-x-w),abs(p[1]-y),abs(p[1]-y-h))<=tol
def topology_gap(c,o,selected):
    if not isinstance(c,dict) or not ids_ok(c) or not text(c.get('frame')) or not isinstance(o,dict):return 'invalid-path-contract'
    edges=c.get('edges')
    if not isinstance(edges,list) or not edges or any(not isinstance(e,list) or len(e)!=2 or any(i not in c['ids'] for i in e) or e[0]==e[1] for e in edges) or len({tuple(e) for e in edges})!=len(edges):return 'invalid-path-contract'
    nodes=o.get('nodes')
    if not isinstance(nodes,list) or any(not isinstance(n,dict) for n in nodes) or [n.get('id') for n in nodes]!=c['ids']:return 'wrong-node-order'
    if any(n.get('label')!=c['labels'][n['id']] or n.get('accessible_label')!=n['label'] or n.get('visible') is not True or not finite_rect(n.get('rect')) for n in nodes):return 'lost-node'
    if selected not in c['ids'] or any(o.get(k)!=selected for k in ('selected','result','marked')) or o.get('non_color_cue') is not True or o.get('frame')!=c['frame']:return 'wrong-path-state'
    rects={n['id']:n['rect'] for n in nodes};paths=o.get('paths')
    for i,a in enumerate(nodes):
        x,y,w,h=a['rect']
        for b in nodes[i+1:]:
            xx,yy,ww,hh=b['rect']
            if min(x+w,xx+ww)>max(x,xx) and min(y+h,yy+hh)>max(y,yy):return 'overlapping-nodes'
    if o.get('text_edges')!=edges or not isinstance(paths,list) or any(not isinstance(p,dict) for p in paths) or [p.get('edge') for p in paths]!=edges:return 'lost-path'
    for p in paths:
        a,b=p['edge'];pts=p.get('points')
        if not isinstance(pts,list) or len(pts)<4 or not all(pair(q) for q in pts) or p.get('marker_end_visible') is not True or p.get('marker_start') is not False or p.get('orient')!='auto':return 'unverified-arrow'
        if not boundary(pts[0],rects[a]) or not boundary(pts[-1],rects[b]):return 'wrong-path-endpoints'
        if inside(pts[1],rects[a]) or inside(pts[-2],rects[b]):return 'reversed-path-tangent'
        if any(inside(q,r,1) for q in pts[1:-1] for i,r in rects.items() if i not in (a,b)):return 'path-through-unrelated-node'
        if any(inside(q,rects[a],1) or inside(q,rects[b],1) for q in pts[1:-1]):return 'path-through-endpoint-node'
        if math.dist(pts[0],pts[1])<.5 or math.dist(pts[-2],pts[-1])<.5:return 'degenerate-path'
    return None

def proximity_gap(c,o,view):
    if not view_ok(view) or not isinstance(c,dict) or not isinstance(o,dict):return 'invalid-proximity'
    role=c.get('media_role')
    if role=='editorial':return None if text(c.get('rationale')) and o.get('editorial_preserved') is True else 'lost-editorial-context'
    if role!='task-linked' or not number(c.get('max_gap')) or c['max_gap']<0:return 'invalid-proximity-contract'
    boxes=[o.get(k) for k in ('selector','visual','confirm')]
    if not all(finite_rect(x) for x in boxes):return 'missing-proximity-geometry'
    s,v,a=boxes
    gap=math.hypot(max(0,s[0]-v[0]-v[2],v[0]-s[0]-s[2]),max(0,s[1]-v[1]-v[3],v[1]-s[1]-s[3]))
    if gap>c['max_gap']+2:return 'linked-media-too-far'
    if view[0]<850 and v[1]>a[1]+2:return 'linked-media-after-confirm'
    return None

def review_gap(key,view,record,role,c):
    r=record.get('quantitative_review')
    if not isinstance(c,dict) or not isinstance(r,dict) or r.get('reviewed') is not True:return 'unreviewed-quantitative'
    common=dict(key=key,viewport=view,role=role,action=record.get('observed_action'),observation_id=record.get('observation_id'))
    if any(r.get(k)!=v for k,v in common.items()) or r.get('kind')!=c.get('kind'):return 'wrong-quantitative-scope'
    states=r.get('states');expected=[('selected',record.get('after')),('confirmed',record.get('after')),('restored',record.get('restored'))]
    if not isinstance(states,list) or any(not isinstance(s,dict) for s in states) or [(s.get('state'),s.get('selected')) for s in states]!=expected:return 'missing-quantitative-states'
    for s in states:
        if any(s.get(k)!=v for k,v in common.items()) or s.get('reviewed') is not True:return 'cross-quantitative-observation'
        kind=c['kind']
        g=point_gap(c,s,s['selected']) if kind=='points' else topology_gap(c,s,s['selected']) if kind=='topology' else None if kind=='none' and text(c.get('rationale')) and s.get('nonspatial_reviewed') is True else 'invalid-quantitative-kind'
        if g:return g
        g=proximity_gap(c.get('proximity'),s,view)
        if g:return g
    return None

def quantitative_audit(args,view,lane,records,media_role,role,plan,legacy_contract,contract):
    # Point geometry is a new lane; F4.28 interval gate is not applicable.
    # The untouched legacy result remains visible. All pre-F4.28 gates still required.
    previous=spatial_audit(args,view,lane,records,media_role,role,plan,legacy_contract)
    focus=focus_proximity_audit(args,view,lane,records,media_role,role,plan)
    point=contract.get('kind')=='points'
    prior=focus['focus_proximity'] if point else previous['spatial']
    ranks=[]
    for record,p in zip(records,prior['ranks'],strict=True):
        reason=('prior-'+p['reason']) if not p['reviewed'] else (review_gap(args[0],view,record,role,contract) or 'quantitative-reviewed')
        ranks.append(dict(rank=p['rank'],reviewed=reason=='quantitative-reviewed',reason=reason))
    return dict(previous=previous,legacy_spatial_applicable=not point,quantitative=dict(ranks=ranks,reviewed_at_3=sum(r['reviewed'] for r in ranks[:3]),denominator=prior['denominator']))
