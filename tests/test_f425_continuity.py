"""F4.25 additive evidence, geometry and deterministic package tests."""
import copy,json,posixpath,re,sys,unittest,zipfile
from itertools import chain
from pathlib import Path
import test_f421_drift as drift
import test_f424_proximity as old
from task_media_proximity import relation_audit
from task_continuity import continuity_audit,journey_geometry,REQUIRED
import build_f425 as build

def holdouts():
    prev=drift.HOLDOUTS
    try:
        drift.HOLDOUTS=[
          ('handweaving','sample-editor','choose-weave','beginner-weavers','weave-structure','pattern','structure-selector','choose-weave','drawdown','weaving-drawdown','change-structure'),
          ('stained-glass-exhibition','visitor-schedule','choose-session','museum-visitors','guided-session','minutes','session-selector','choose-session','session-detail','stained-glass-visit','choose-session'),
          ('seed-library','packet-catalog','choose-packet','community-gardeners','seed-packet','count','packet-selector','choose-packet','collection-detail','seed-library-packet','choose-packet')]
        yield from drift.holdouts()
    finally:drift.HOLDOUTS=prev

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in chain(drift.fixtures(),drift.holdouts(),old.holdouts(),holdouts()):
        args=(key,ctx['public_audience'],*inv[-1]['public_measure'])
        live=drift.reviewed(live,key)
        for role,media in (('linked','linked'),('essential','context'),('incidental','context'),('none','none')):
            common=dict(reviewed=True,key=key,observation_id=live['observation_id'])
            e=dict(common,viewport=view,role=role,locator='synthetic',purpose='synthetic',rationale='synthetic',focal_subject='synthetic',focal_visible=True)
            c=dict(common,locator='synthetic',initial='a',selected='b',restored='a',consequence='synthetic',content_value='b',restored_content_value='a',media_role=media,media_locator='synthetic',media_value='b',restored_media_value='a')
            r=dict(common,viewport=view,role=role,control_locator='synthetic',action=live['observed_action'],rationale='synthetic',media_locator='synthetic',focal_subject='synthetic',focal_reviewed=True,initial='a',selected='b',restored='a')
            plan=(*REQUIRED,'unavailable') if role=='none' else REQUIRED
            steps=[dict(step=s,observation_id=live['observation_id'],viewport=view,reviewed=True,locator='synthetic '+s,outcome='synthetic',state='a' if s in ('initial','restore','unavailable') else 'b',focal_reviewed=True,blocked=True) for s in plan]
            j=dict(common,viewport=view,role=role,action=live['observed_action'],steps=steps)
            valid=dict(live,editorial_review=e,consequence_review=c,relation_review=r,journey_review=j)
            def audit(records,lane='interaction'):
                result=continuity_audit(args,view,lane,records,media,role,plan)
                assert result['previous']==relation_audit(args,view,lane,records,media,role)
                return result['journey']['reviewed_at_3']
            assert audit([valid])==1 and audit([valid,valid])==1
            invalid=[dict(valid,journey_review=None),dict(valid,relation_review=None),dict(valid,access_status='blocked')]
            for k,v in [('reviewed',False),('key',['wrong']),('viewport',[1,1]),('observation_id','other'),('role','wrong'),('action','wrong'),('steps',steps[:-1]),('steps',list(reversed(steps)))]:
                invalid.append(dict(valid,journey_review=dict(j,**{k:v})))
            for at,k,v in [(0,'observation_id','other'),(1,'viewport',[1,1]),(2,'reviewed',False),(2,'locator',''),(3,'outcome',''),(3,'state','wrong'),(4,'state','b')]:
                bad=copy.deepcopy(steps);bad[at][k]=v;invalid.append(dict(valid,journey_review=dict(j,steps=bad)))
            if role=='linked':
                bad=copy.deepcopy(steps);bad[1]['focal_reviewed']=False;invalid.append(dict(valid,journey_review=dict(j,steps=bad)))
            if role=='none':
                bad=copy.deepcopy(steps);bad[-1]['blocked']=False;invalid.append(dict(valid,journey_review=dict(j,steps=bad)))
            assert all(audit([v])==0 for v in invalid) and audit([valid],'fact')==0
            rows.append(dict(key=key,viewport=view,role=role,prior_preserved=True,qualified=True,rejected=len(invalid)+1))
    return rows

class Continuity(unittest.TestCase):
    def test_matrix(self):self.assertEqual(len(matrix()),1008)
    def test_geometry(self):
        plan=['choice','confirm','restore'];view=[320,700]
        b=dict(visible_min=.999,max_travel=1000,aspect=1.7,aspect_tolerance=.03)
        steps=[dict(step=s,scroll_y=y,target=[20,300,100,50],focal=[20,40,170,100],unobscured=True,keyboard=True,focused=True,outline=True) for s,y in zip(plan,[100,200,0])]
        ok=journey_geometry(view,steps,plan,b);assert ok['budget_met'] and ok['travel']==400
        for k,v,g in [('target',[20,690,100,50],'target-visibility'),('unobscured',False,'obscured-target'),('focused',False,'focus'),('outline',False,'focus'),('focal',[20,40,240,100],'focal-aspect'),('focal',None,'missing-focal')]:
            bad=copy.deepcopy(steps);bad[1][k]=v
            x=journey_geometry(view,bad,plan,b)
            assert not x['budget_met'] and g in x['steps'][1]['gaps']
        assert not journey_geometry(view,steps,plan,dict(b,max_travel=399))['budget_met']
        with self.assertRaises(ValueError):journey_geometry(view,list(reversed(steps)),plan,b)

def pack(base,out):
    a,b=out/'f425.zip',out/'f425-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as oldzip,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==48 and len(set(z.namelist()))==48
        assert set(z.namelist())==set(oldzip.namelist())|{build.GUIDE}
        assert {k for k in oldzip.namelist() if z.read(k)!=oldzip.read(k)}=={'README.md','SOURCE-MAP.md',build.SKILL,build.MANIFEST,'plugin.json'}
        for k in ('plugin.json',build.MANIFEST):
            m=json.loads(oldzip.read(k));m['version']=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith('/') and '..' not in k.split('/')
            if k.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+\.md)\)',z.read(k).decode()):
                    if '://' not in link and not link.startswith('#'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix();assert len(rows)==1008;Continuity().test_geometry()
    (out/'f425-continuity.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS F4.25',len(rows),'combinations',sum(r['rejected'] for r in rows),'negative checks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
