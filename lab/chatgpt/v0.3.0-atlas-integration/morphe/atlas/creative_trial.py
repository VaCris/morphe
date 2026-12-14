"""Matched prospective comparison. Report human observations, never automatic promotion."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

CRITERIA=('originality','identity','composition','ux','sector_fit','typography','text_economy','components')
CONDITIONS=('brief_sha256','content_sha256','assets_sha256','stack','agent','model_settings','budget','viewports','environment')
HEX=re.compile(r'[0-9a-f]{64}\Z')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def review(root,protocol,feedback=None,protocol_sha=None):
    if protocol.get('schema')!='morphe.creative-trial/1': raise ValueError('invalid trial schema')
    if not isinstance(protocol.get('question'),str) or len(protocol['question'].strip())<20: raise ValueError('specific hypothesis required')
    if not isinstance(protocol.get('primary'),list) or not protocol['primary'] or not set(protocol['primary'])<=set(CRITERIA): raise ValueError('primary criteria required')
    arms=protocol['arms'];ids=[a['id'] for a in arms]
    if len(arms)!=2 or len(set(ids))!=2 or {a['role'] for a in arms}!={'control','treatment'}: raise ValueError('two distinct comparison arms required')
    for a in arms:
        c=a['conditions']
        if set(c)!=set(CONDITIONS) or any(not c[x] for x in CONDITIONS): raise ValueError('all matched conditions required')
        if any(not isinstance(c[x],str) or not HEX.fullmatch(c[x]) for x in CONDITIONS[:3]): raise ValueError('invalid condition hashes')
        if not isinstance(a.get('intervention'),str) or len(a['intervention'].strip())<20: raise ValueError('intervention description required')
    differences=[k for k in CONDITIONS if arms[0]['conditions'][k]!=arms[1]['conditions'][k]]
    if differences: return {'status':'unmatched','differences':differences,'limits':'Do not attribute outcomes to intervention.'}
    if arms[0]['intervention']==arms[1]['intervention']: raise ValueError('interventions must differ')
    bindings={}
    for a in arms:
        s=a.get('artifact')
        if not s: continue
        p=(root/s['path']).resolve(strict=True)
        if not p.is_relative_to(root) or not p.is_file() or digest(p)!=s['sha256']: raise ValueError('artifact path/hash mismatch')
        bindings[a['id']]=s['sha256']
    if len(set(bindings.values()))!=len(bindings): raise ValueError('same artifact in both arms')
    if len(bindings)!=2:
        return {'status':'awaiting_artifacts','limits':'No claim of preregistration timestamp or independent execution from JSON alone.'}
    if feedback is None:
        return {'status':'awaiting_human','artifacts':bindings,'limits':'Matched declared conditions and distinct bytes only; no creative gain demonstrated.'}
    if not protocol_sha or feedback.get('protocol_sha256')!=protocol_sha: raise ValueError('feedback protocol hash mismatch')
    ratings=feedback['ratings']
    if set(ratings)!=set(ids): raise ValueError('feedback must address both arms')
    for i,r in ratings.items():
        if r['artifact_sha256']!=bindings[i]: raise ValueError('feedback artifact hash mismatch')
        s=r['scores']
        if not isinstance(s,dict) or not set(s)<=set(CRITERIA) or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=10 for v in s.values()): raise ValueError('invalid score')
    control=next(a['id'] for a in arms if a['role']=='control');treatment=next(a['id'] for a in arms if a['role']=='treatment')
    a,b=ratings[control]['scores'],ratings[treatment]['scores']
    common=[k for k in CRITERIA if k in a and k in b]
    return {'status':'human_comparison_recorded','scope':'complete' if set(common)==set(CRITERIA) else 'partial','delta':{k:b[k]-a[k] for k in common},'primary_missing':[k for k in protocol['primary'] if k not in common],'blinding_claim':feedback.get('blinding','not_recorded'),'limits':'One comparison with declared controls. No causal claim, imputed scores, automatic approval or generalization.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('protocol',type=Path);p.add_argument('--feedback',type=Path);a=p.parse_args()
    try: r=review(a.protocol.resolve().parent,json.loads(a.protocol.read_text()),json.loads(a.feedback.read_text()) if a.feedback else None,digest(a.protocol))
    except (OSError,KeyError,ValueError,TypeError,AttributeError) as e: r={'status':'blocked','error':str(e)}
    print(json.dumps(r,indent=2,ensure_ascii=False));return int(r['status'] in ('blocked','unmatched'))
if __name__=='__main__': raise SystemExit(main())
