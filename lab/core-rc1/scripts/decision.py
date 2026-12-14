#!/usr/bin/env python3
"""Fail-closed evidence gate. A signed-off record is a human decision, not generated proof."""
import json,sys
from pathlib import Path
REQUIRED=('canon','task','structure_review','responsive','critical_flow','keyboard','reduced_motion','visual_review','real_navigation','storage','accessibility_review','performance','reviewed_product_transfer')

def decision(d):
    checks=d.get('checks',{}) if isinstance(d,dict) else {}
    if not isinstance(checks,dict):checks={}
    missing=[];failed=[]
    for k in REQUIRED:
        c=checks.get(k,{})
        if not isinstance(c,dict):missing.append(k);continue
        if c.get('status')=='fail':failed.append(k)
        elif c.get('status')!='pass' or not isinstance(c.get('evidence'),str) or not c['evidence'].strip():missing.append(k)
    human=d.get('human',{}) if isinstance(d,dict) else {}
    approved=isinstance(human,dict) and human.get('decision')=='approved' and all(isinstance(human.get(k),str) and human[k].strip() for k in ('reviewer','scope','record'))
    rejected=isinstance(human,dict) and human.get('decision')=='rejected'
    state='blocked' if failed or rejected else 'candidate' if missing or not approved else 'eligible-for-manual-promotion'
    return {'state':state,'missing':missing,'failed':failed,'human_approval_recorded':approved,'human_rejection_recorded':rejected,'auto_promote':False}
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Usage: decision.py evidence.json')
    print(json.dumps(decision(json.loads(Path(sys.argv[1]).read_text())),indent=2))
