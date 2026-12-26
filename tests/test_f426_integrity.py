"""F4.26 controlled integrity qualification, counterexamples and reproducible ZIP."""
import copy,json,posixpath,re,sys,unittest,zipfile
from pathlib import Path
import test_f421_drift as drift
from task_continuity import continuity_audit
from visual_integrity import integrity_audit,footprint,cover_subjects,focus_check,travel
import build_f426 as build

def holdouts():
    prev=drift.HOLDOUTS
    try:
        drift.HOLDOUTS=[('amateur-astronomy','eyepiece-calculator','compare-field','beginner-astronomers','eyepiece','degrees','eyepiece-selector','compare-field','angular-field','visual-astronomy-field','change-eyepiece'),('wetland-reserve','route-planner','choose-route','nature-visitors','walking-route','minutes','route-selector','choose-route','route-detail','wetland-itinerary','choose-route'),('repair-cafe','intake-preparation','prepare-item','community-visitors','repair-category','item','category-selector','prepare-item','fault-detail','repair-cafe-intake','choose-category')]
        yield from drift.holdouts()
    finally:drift.HOLDOUTS=prev

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in holdouts():
        args=(key,ctx['public_audience'],*inv[-1]['public_measure']);live=drift.reviewed(live,key)
        for role,media in [('linked','linked'),('essential','context'),('incidental','context'),('none','none')]:
            common=dict(reviewed=True,key=key,observation_id=live['observation_id'],viewport=view,role=role,action=live['observed_action'])
            e=dict(common,locator='synthetic',purpose='synthetic',rationale='synthetic',focal_subject='synthetic',focal_visible=True)
            c=dict(common,locator='synthetic',initial='a',selected='b',restored='a',consequence='synthetic',content_value='b',restored_content_value='a',media_role=media,media_locator='synthetic',media_value='b',restored_media_value='a')
            r=dict(common,control_locator='synthetic control',rationale='synthetic',media_locator='synthetic',focal_subject='synthetic',focal_reviewed=True,initial='a',selected='b',restored='a')
            plan=('initial','error','correction','choice','detail','confirm','restore','unavailable')
            steps=[dict(step=s,observation_id=live['observation_id'],viewport=view,reviewed=True,locator='synthetic '+s,outcome='synthetic',state='a' if s in ('initial','restore','unavailable','error','correction') else 'b',focal_reviewed=True,blocked=True) for s in plan]
            j=dict(common,steps=steps)
            path=[dict(s,scroll=40+i*10,keyboard=True,rect=[10,20,90,30],hits=[True]*5,focused=True,outline=True) for i,s in enumerate(steps)]
            f=dict(reviewed=True,locator='synthetic',control=[0,0,340,340],candidate=[0,0,340,340],minimum=.98)
            photo=dict(reviewed=True,recognizable_reviewed=True,locator='synthetic',natural=[1500,1000],frame=[0,0,500,400],position=[.63,.5],subjects={'bird':[.37,.46,.09,.15],'hide':[.73,.17,.19,.49]},minimum=.98)
            q=dict(common,path=path,start_scroll=40,footprint=f,photo=photo)
            valid=dict(live,editorial_review=e,consequence_review=c,relation_review=r,journey_review=j,integrity_review=q)
            def audit(records,lane='interaction'):
                result=integrity_audit(args,view,lane,records,media,role,plan)
                assert result['previous']==continuity_audit(args,view,lane,records,media,role,plan)
                return result['integrity']['reviewed_at_3']
            assert audit([valid])==1
            bad=[dict(valid,integrity_review=None)]
            for k,v in [('reviewed',False),('key',['other']),('viewport',[1,1]),('observation_id','wrong'),('role','wrong'),('action','wrong'),('start_scroll',None),('start_scroll',-1),('path',path[:-1]),('path',list(reversed(path)))]:bad.append(dict(valid,integrity_review=dict(q,**{k:v})))
            for at,k,v in [(0,'observation_id','other'),(1,'viewport',[1,1]),(2,'reviewed',False),(2,'locator',''),(3,'scroll',float('nan')),(4,'rect',[20,view[1]-5,100,50]),(4,'hits',[True,True,True,True,False]),(4,'focused',False),(4,'outline',False),(1,'outcome',''),(2,'outcome','')]:
                badpath=copy.deepcopy(path);badpath[at][k]=v;bad.append(dict(valid,integrity_review=dict(q,path=badpath)))
            if role=='linked':
                bad.extend([dict(valid,integrity_review=dict(q,footprint=dict(f,candidate=[0,0,201,201]))),dict(valid,integrity_review=dict(q,footprint=None))])
            if role=='essential':
                bad.extend([dict(valid,integrity_review=dict(q,photo=dict(photo,frame=[0,0,400,500]))),dict(valid,integrity_review=dict(q,photo=dict(photo,recognizable_reviewed=False)))])
            assert all(audit([x])==0 for x in bad)
            assert audit([valid],'fact')==0 and audit([dict(valid,access_status='blocked')])==0
            rows.append(dict(key=key,viewport=view,role=role,qualified=True,prior_preserved=True,rejected=len(bad)+2))
    return rows

class Integrity(unittest.TestCase):
    def test_matrix(self):self.assertEqual(len(matrix()),252)
    def test_geometry(self):
        self.assertFalse(footprint([0,0,340,340],[0,0,201,201])['met'])
        self.assertTrue(footprint([0,0,340,340],[0,0,340,340])['met'])
        subjects={'bird':[.37,.46,.09,.15],'hide':[.73,.17,.19,.49]}
        self.assertFalse(cover_subjects([1500,1000],[0,0,400,500],[.55,.5],subjects)['met'])
        self.assertTrue(cover_subjects([1500,1000],[0,0,500,400],[.63,.5],subjects)['met'])
        self.assertFalse(focus_check([390,844],[5,800,350,60],[True]*5,True,True)['met'])
        self.assertFalse(focus_check([390,844],[5,100,350,60],[True]*4+[False],True,True)['met'])
        self.assertTrue(focus_check([390,844],[5,100,350,60],[True]*5,True,True)['met'])
        self.assertEqual(travel(400,[{'step':'error','scroll':450},{'step':'correction','scroll':420},{'step':'confirm','scroll':500}],['error','correction','confirm'])['travel'],160)
        with self.assertRaises(ValueError):travel(400,[{'step':'confirm','scroll':500}],['error','confirm'])

def pack(base,out):
    a,b=out/'f426.zip',out/'f426-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==49
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={'README.md','SOURCE-MAP.md',build.SKILL,build.MANIFEST,'plugin.json'}
        for k in ('plugin.json',build.MANIFEST):
            m=json.loads(old.read(k));m['version']=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith('/') and '..' not in k.split('/')
            if k.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+\.md)\)',z.read(k).decode()):
                    if '://' not in link and not link.startswith('#'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix();assert len(rows)==252;Integrity().test_geometry()
    (out/'f426-integrity.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS F4.26',len(rows),'contexts',sum(r['rejected'] for r in rows),'negative checks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
