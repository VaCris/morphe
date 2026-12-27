"""F4.28 spatial semantics qualification, counterexamples and reproducible ZIP."""
import copy,json,posixpath,re,sys,unittest,zipfile
from pathlib import Path
import test_f421_drift as drift
from task_continuity import continuity_audit
from visual_integrity import integrity_audit,footprint,cover_subjects,focus_check,travel
import build_f428 as build
from spatial_semantics import spatial_audit,observation_gap
from focus_proximity import focus_proximity_audit,settled_focus,proximity,edge_gap

def holdouts():
    prev=drift.HOLDOUTS
    try:
        drift.HOLDOUTS=[('geological-collection','core-description-review','record-observation','collection-reviewers','core-interval','centimetres','interval-selector','record-observation','core-description','core-annotation','choose-interval'),('botanical-conservatory','path-planner','compare-route','garden-visitors','garden-route','minutes','route-selector','compare-route','route-detail','garden-route-plan','choose-route'),('book-conservation','treatment-review','choose-treatment','conservators','treatment','count','treatment-selector','choose-treatment','treatment-detail','book-repair','choose-treatment')]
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
            order=['choice','note','confirm']
            seq=[]
            for direction,target in [('Tab',x) for x in order]+[('Shift+Tab',x) for x in reversed(order[:-1])]:
                seq.append(dict(common,direction=direction,target=target,active_before=target,active_after=target,settled=True,before_rect=[10,20,90,30],after_rect=[10,20,90,30],before_scroll=100,after_scroll=100,unchanged_value=True,unchanged_selection=True,outline=True,hits=[True]*5,reveal='none'))
            a=dict(common,locator='synthetic control',state='b',selector=[0,0,80,30],result=[0,120,90,30],confirm=[0,230,100,30],focal=f['control'],observation_id='matched-control')
            b=dict(common,locator='synthetic candidate',state='b',selector=[0,0,80,30],result=[0,55,90,30],confirm=[0,110,100,30],focal=f['candidate'])
            x=dict(common,sequence=seq,order=order,control=a,candidate=b,budget=dict(minimum=.98,max_segments=[140,140],max_segment_increase=0))
            valid['focus_proximity_review']=x
            ids=['a','b','c'];labels={'a':'Alpha','b':'Beta','c':'Gamma'}
            kind={'geological-collection':'axis','botanical-conservatory':'topology','book-conservation':'none'}[key[0]]
            contract=dict(kind=kind,rationale='synthetic domain contract',ids=ids,labels=labels,frame='reference frame',unit='cm',bounds=[0,20,50,100],directions=['right','down'],metric=True,edges=[['a','b'],['a','c']])
            sr=dict(common,kind=kind,rationale=contract['rationale'])
            states=[]
            for state,chosen in [('selected','b'),('confirmed','b'),('restored','a')]:
                wide=view[0]>=850
                direction='down' if wide else 'right'
                boxes=[[0,0,20,20],[0,20,20,30],[0,50,20,50]] if wide else [[0,0,20,20],[20,0,30,20],[50,0,50,20]]
                nodes=[dict(id=i,label=labels[i],accessible_label=labels[i],visible=True,rect=rect) for i,rect in zip(ids,boxes)]
                states.append(dict(common,state=state,selected=chosen,result=chosen,marked=chosen,non_color_cue=True,frame=contract['frame'],frame_visible=True,direction=direction,direction_visible=True,unit='cm',bounds=contract['bounds'],nodes=nodes,edges=contract['edges'],text_edges=contract['edges'],connections_reviewed=True))
            sr['states']=states;valid['spatial_review']=sr
            def audit(records,lane='interaction'):
                result=spatial_audit(args,view,lane,records,media,role,plan,contract)
                assert result['previous']==focus_proximity_audit(args,view,lane,records,media,role,plan)
                return result['spatial']['reviewed_at_3']
            assert audit([valid])==1
            bad=[dict(valid,spatial_review=None),dict(valid,focus_proximity_review=None)]
            for k,v in [('reviewed',False),('key',['other']),('viewport',[1,1]),('observation_id','wrong'),('role','wrong'),('action','wrong'),('kind','wrong')]:
                bad.append(dict(valid,spatial_review=dict(sr,**{k:v})))
            if kind=='none':
                bad.append(dict(valid,spatial_review=dict(sr,rationale='')))
            else:
                for k,v in [('reviewed',False),('viewport',[1,1]),('observation_id','wrong'),('key',['wrong']),('role','wrong'),('action','wrong'),('state','wrong'),('selected','c'),('result','c'),('marked','c'),('non_color_cue',False),('frame','other'),('frame_visible',False),('nodes',list(reversed(states[0]['nodes'])))]:
                    q=copy.deepcopy(states);q[0][k]=v;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                for k,v in [('label','wrong'),('accessible_label','wrong'),('visible',False),('rect',[0,0,0,0])]:
                    q=copy.deepcopy(states);q[0]['nodes'][0][k]=v;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                bad.append(dict(valid,spatial_review=dict(sr,states=states[:-1])))
                if kind=='axis':
                    for k,v in [('direction','up'),('direction_visible',False),('unit','m'),('bounds',[0,30,60,100])]:
                        q=copy.deepcopy(states);q[0][k]=v;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                    q=copy.deepcopy(states);q[0]['nodes'][1]['rect']=q[0]['nodes'][0]['rect'];bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                    q=copy.deepcopy(states);q[0]['nodes'][1]['rect'][0 if view[0]>=850 else 1]+=5;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                    q=copy.deepcopy(states);q[0]['nodes'][0]['rect'][3 if view[0]>=850 else 2]=10;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
                else:
                    for k,v in [('edges',[['b','a']]),('text_edges',[]),('connections_reviewed',False)]:
                        q=copy.deepcopy(states);q[0][k]=v;bad.append(dict(valid,spatial_review=dict(sr,states=q)))
            assert all(audit([m])==0 for m in bad)
            assert audit([valid],'fact')==0 and audit([dict(valid,access_status='blocked')])==0
            rows.append(dict(key=key,viewport=view,role=role,qualified=True,prior_preserved=True,rejected=len(bad)+2))
    return rows

class Integrity(unittest.TestCase):
    def test_matrix(self):self.assertEqual(len(matrix()),252)
    def test_geometry(self):
        self.assertEqual(edge_gap([0,0,10,10],[0,30,10,10]),20)
        view=[390,844]
        x=dict(target='note',active_before='note',active_after='note',settled=True,before_rect=[10,790,350,100],after_rect=[10,744,350,100],before_scroll=100,after_scroll=146,unchanged_value=True,unchanged_selection=True,reveal='nearest',outline=True,hits=[True]*5)
        self.assertIsNone(settled_focus(view,x))
        self.assertEqual(settled_focus(view,dict(x,active_after='other')),'unstable-focus')
        self.assertEqual(settled_focus(view,dict(x,before_rect=[10,0,350,900])),'oversized-focus-exception')
        self.assertEqual(settled_focus(view,dict(x,after_rect=[10,700,350,100],after_scroll=190)),'unnecessary-or-excessive-reveal')
        self.assertEqual(settled_focus(view,dict(x,before_rect=[10,100,350,100],after_rect=[10,54,350,100])),'unnecessary-or-excessive-reveal')
        self.assertIsNone(settled_focus(view,dict(x,before_rect=[10,100,350,100],after_rect=[10,100,350,100],after_scroll=100,reveal='none')))

def pack(base,out):
    a,b=out/'f428.zip',out/'f428-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==51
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
    (out/'f428-spatial.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS F4.28',len(rows),'contexts',sum(r['rejected'] for r in rows),'negative checks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
