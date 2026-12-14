"""A content-led art-direction contract, not a style generator or originality rank."""
import argparse
import itertools
import json
from pathlib import Path

RELATIONS={'sequence','overlap','adjacent','contained','reveal','compare','persistent'}
DISPOSITIONS={'retain','combine','relocate','omit'}
AXES=('focal_content','reading_path','relations','task_mechanism','media_function')

def review(plan):
    errors=[];warnings=[]
    def need(ok,msg):
        if not ok: errors.append(msg)
    def prose(s): return isinstance(s,str) and len(s.strip())>=20
    need(plan.get('schema')=='morphe.art-direction/1','invalid schema')
    for k in ('audience','task','business_goal','question'):
        need(prose(plan.get(k)),f'brief missing {k}')
    content=plan['content'];ids=[c['id'] for c in content];known=set(ids)
    need(len(ids)==len(known) and bool(known),'unique content inventory required')
    required={c['id'] for c in content if c['required'] is True}
    for c in content: need(prose(c.get('purpose')) and type(c['required']) is bool,'content purpose and required flag')
    ds=plan['directions'];need(len(ds)==3 and len({d['id'] for d in ds})==3,'three independent direction IDs')
    for d in ds:
        label=d['id']
        for k in ('concept','task_mechanism','media_function','typography_rationale','color_rationale','tradeoff','mobile_reflow','motion_rationale','reduced_motion','rejection_risk'):
            need(prose(d.get(k)),f'{label}: missing {k}')
        dispositions=d['dispositions']
        need(set(dispositions)==known and all(v in DISPOSITIONS for v in dispositions.values()),f'{label}: disposition for every content item')
        need(all(dispositions.get(x) in ('retain','combine','relocate') for x in required),f'{label}: required content omitted')
        path=d['reading_path'];visible={k for k,v in dispositions.items() if v!='omit'}
        need(isinstance(path,list) and len(path)==len(set(path)) and set(path)==visible,f'{label}: reading path must cover retained content')
        need(d['focal_content'] in visible,f'{label}: focal content unavailable')
        need(bool(d['relations']),f'{label}: spatial relationships missing')
        for edge in d['relations']:
            need(len(edge)==3 and edge[0] in visible and edge[2] in visible and edge[0]!=edge[2] and edge[1] in RELATIONS,f'{label}: invalid relationship')
        decisions=d['decisions']
        for topic in ('opening','evidence','close'):
            x=decisions.get(topic,{})
            need(prose(x.get('observation')) and prose(x.get('application')) and prose(x.get('limit')) and bool(x.get('evidence_ids')),f'{label}: {topic} lacks observed evidence/application/limit')
        need(prose(d.get('primary_action')) and prose(d.get('fallback_action')),f'{label}: action and accessible fallback required')
    pairs=[]
    for a,b in itertools.combinations(ds,2):
        aa,bb=a['id'],b['id'];key='|'.join(sorted((aa,bb)))
        def canonical_edges(d): return {tuple(x) for x in d['relations']}
        different=[k for k in ('focal_content','reading_path') if a[k]!=b[k]]
        if canonical_edges(a)!=canonical_edges(b): different.append('relations')
        # Free text is NOT used as numerical evidence of a distinct mechanism.
        if not different: warnings.append(f'{key}: same declared structural grammar')
        review=plan.get('pair_reviews',{}).get(key,{})
        need(prose(review.get('visible_difference')) and prose(review.get('protected_commonality')),f'{key}: pair review required')
        pairs.append({'pair':key,'different_structural_fields':different,'review_required':not bool(different)})
    selection=plan.get('selection',{})
    need(selection.get('id') in {d['id'] for d in ds},'selection missing')
    need(prose(selection.get('reason')) and prose(selection.get('counterargument')),'selection reason and counterargument required')
    return {'schema':'morphe.art-direction-review/1','status':'blocked' if errors else 'plan_ready_for_render','errors':errors,'warnings':warnings,'pairs':pairs,'limits':'Declared relationships and reviewer attestations only; do not infer rendered composition, originality, or approval. Structural similarity prompts review; protected flows may be shared.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);a=p.parse_args()
    try: r=review(json.loads(a.plan.read_text()))
    except (KeyError,ValueError,TypeError,AttributeError) as e: r={'status':'blocked','errors':[str(e)]}
    print(json.dumps(r,indent=2,ensure_ascii=False));return int(r['status']=='blocked')
if __name__=='__main__': raise SystemExit(main())
