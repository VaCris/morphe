"""F4.29 quantitative semantics qualification, counterexamples and reproducible ZIP."""
import copy,json,posixpath,re,sys,unittest,zipfile
from pathlib import Path
import test_f421_drift as drift
from task_continuity import continuity_audit
from visual_integrity import integrity_audit,footprint,cover_subjects,focus_check,travel
import build_f429 as build
from quantitative_semantics import quantitative_audit,point_gap,topology_gap,position,axis_contract,proximity_gap
from spatial_semantics import spatial_audit,observation_gap
from focus_proximity import focus_proximity_audit,settled_focus,proximity,edge_gap

def holdouts():
    prev=drift.HOLDOUTS
    try:
        drift.HOLDOUTS=[('sensor-calibration','core-description-review','record-observation','collection-reviewers','core-interval','centimetres','interval-selector','record-observation','core-description','core-annotation','choose-interval'),('textile-workshop','path-planner','compare-route','garden-visitors','garden-route','minutes','route-selector','compare-route','route-detail','garden-route-plan','choose-route'),('paper-archive','treatment-review','choose-treatment','conservators','treatment','count','treatment-selector','choose-treatment','treatment-detail','book-repair','choose-treatment')]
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
            kind={'sensor-calibration':'axis','textile-workshop':'topology','paper-archive':'none'}[key[0]]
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
            # Legacy spatial review remains valid, independently of the new point representation.
            newkind='points' if kind=='axis' else kind
            proximity_contract=dict(media_role='editorial',rationale='context only') if kind=='none' else dict(media_role='task-linked',max_gap=80)
            qc=dict(kind=newkind,rationale='scoped quantitative contract',ids=ids,labels=labels,frame='reference frame',unit='Pa',transform='log10',raw={'a':1,'b':10,'c':1000},segments=[{'domain':[1,1000],'range':[0,1]}],directions=['right','down'],direction_label='increasing substance',edges=[['a','b'],['a','c']],proximity=proximity_contract)
            if newkind=='points':qc['labels']={'a':'1 Pa','b':'10 Pa','c':'1000 Pa'}
            qs=[]
            for state,chosen in [('selected','b'),('confirmed','b'),('restored','a')]:
                wide=view[0]>=850;direction='down' if wide else 'right'
                centers=[[10,10],[10,110],[10,310]] if wide else [[10,10],[110,10],[310,10]]
                boxes=[[10,10,40,40],[10,100,40,40],[110,100,40,40]]
                nodes=[dict(id=i,label=qc['labels'][i],accessible_label=qc['labels'][i],visible=True,center=p,raw=qc['raw'][i],rect=rect) for i,p,rect in zip(ids,centers,boxes)]
                paths=[dict(edge=['a','b'],points=[[30,50],[30,60],[30,90],[30,100]],marker_end_visible=True,marker_start=False,orient='auto'),dict(edge=['a','c'],points=[[50,30],[70,30],[130,70],[130,100]],marker_end_visible=True,marker_start=False,orient='auto')]
                qs.append(dict(common,state=state,selected=chosen,result=chosen,marked=chosen,non_color_cue=True,frame=qc['frame'],direction=direction,direction_label=qc['direction_label'],direction_visible=True,unit='Pa',transform='log10',start=centers[0],end=centers[-1],breaks=[],nodes=nodes,text_edges=qc['edges'],paths=paths,selector=[10,10,100,30],visual=[10,50,100,80],confirm=[10,150,100,40],editorial_preserved=True,nonspatial_reviewed=True))
            qr=dict(common,kind=newkind,states=qs);valid['quantitative_review']=qr
            def audit(records,lane='interaction',qcontract=qc):
                result=quantitative_audit(args,view,lane,records,media,role,plan,contract,qcontract)
                assert result['previous']==spatial_audit(args,view,lane,records,media,role,plan,contract)
                return result['quantitative']['reviewed_at_3']
            assert audit([valid])==1
            bad=[dict(valid,quantitative_review=None),dict(valid,focus_proximity_review=None)]
            if kind!='axis':bad.append(dict(valid,spatial_review=None))
            for k,v in [('reviewed',False),('key',['other']),('viewport',[1,1]),('observation_id','wrong'),('role','wrong'),('action','wrong'),('kind','wrong'),('states',qs[:-1])]:
                bad.append(dict(valid,quantitative_review=dict(qr,**{k:v})))
            def mutate(fn):
                q=copy.deepcopy(qs);fn(q[0]);bad.append(dict(valid,quantitative_review=dict(qr,states=q)))
            for k,v in [('reviewed',False),('key',['other']),('viewport',[1,1]),('observation_id','wrong'),('role','wrong'),('action','wrong'),('state','wrong'),('selected','c')]:
                mutate(lambda s,k=k,v=v:s.update({k:v}))
            if kind=='none':
                for k,v in [('nonspatial_reviewed',False),('editorial_preserved',False)]:mutate(lambda s,k=k,v=v:s.update({k:v}))
            else:
                for k,v in [('result','c'),('marked','c'),('non_color_cue',False),('frame','wrong'),('visual',[1000,1000,50,50])]:mutate(lambda s,k=k,v=v:s.update({k:v}))
                for k,v in [('label','wrong'),('accessible_label','wrong'),('visible',False)]:mutate(lambda s,k=k,v=v:s['nodes'][0].update({k:v}))
                if kind=='axis':
                    for k,v in [('direction','up'),('direction_label','wrong'),('direction_visible',False),('unit','m'),('transform','linear'),('start',[0,0]),('end',[0,0]),('breaks',[{}])]:mutate(lambda s,k=k,v=v:s.update({k:v}))
                    mutate(lambda s:s['nodes'][1].update(raw=99))
                    mutate(lambda s:s['nodes'][1].update(center=[10,160] if wide else [160,10]))
                    assert audit([valid],qcontract=dict(qc,transform='linear'))==0
                    assert audit([valid],qcontract=dict(qc,raw={'a':1,'b':99,'c':1000}))==0
                else:
                    for k,v in [('text_edges',[]),('paths',qs[0]['paths'][:1])]:mutate(lambda s,k=k,v=v:s.update({k:v}))
                    for k,v in [('marker_end_visible',False),('marker_start',True),('orient','wrong'),('edge',['b','a']),('points',list(reversed(qs[0]['paths'][0]['points'])))]:mutate(lambda s,k=k,v=v:s['paths'][0].update({k:v}))
                    mutate(lambda s:s['paths'][0]['points'].__setitem__(0,[0,0]))
                    mutate(lambda s:s['paths'][0]['points'].__setitem__(1,[130,120]))
            assert all(audit([m])==0 for m in bad)
            assert audit([valid],'fact')==0 and audit([dict(valid,access_status='blocked')])==0
            rows.append(dict(key=key,viewport=view,role=role,kind=newkind,qualified=True,prior_preserved=True,rejected=len(bad)+2+(2 if kind=='axis' else 0)))
    return rows

class Integrity(unittest.TestCase):
    def test_matrix(self):self.assertEqual(len(matrix()),252)
    def test_transforms_and_break(self):
        c=dict(kind='points',ids=['a','b','c'],labels={'a':'1 Pa','b':'10 Pa','c':'1000 Pa'},rationale='test',frame='reference',direction_label='increases',unit='Pa',transform='log10',raw={'a':1,'b':10,'c':1000},segments=[dict(domain=[1,1000],range=[0,1])],directions=['right','left','up','down'])
        self.assertTrue(axis_contract(c));self.assertAlmostEqual(position(c,10),1/3)
        self.assertFalse(axis_contract(dict(c,raw={'a':0,'b':10,'c':1000})))
        self.assertFalse(axis_contract(dict(c,transform='arbitrary')))
        self.assertFalse(axis_contract(dict(c,labels={'a':'1 Pa','b':'99 Pa','c':'1000 Pa'})))
        self.assertAlmostEqual(position(dict(c,transform='sqrt'),10),(10**.5-1)/(1000**.5-1))
        b=dict(c,transform='linear',raw={'a':1,'b':10,'c':1000},segments=[dict(domain=[1,10],range=[0,.4]),dict(domain=[100,1000],range=[.6,1])],break_label='gap 10–100')
        self.assertTrue(axis_contract(b));self.assertEqual(position(b,10),.4)
        self.assertFalse(axis_contract(dict(b,raw={'a':1,'b':20,'c':1000})))
        for d,a,z,pts,gap in [('right',[0,0],[100,0],[[0,0],[40,0],[100,0]],[[40,0],[60,0]]),('left',[100,0],[0,0],[[100,0],[60,0],[0,0]],[[60,0],[40,0]]),('up',[0,100],[0,0],[[0,100],[0,60],[0,0]],[[0,60],[0,40]]),('down',[0,0],[0,100],[[0,0],[0,40],[0,100]],[[0,40],[0,60]])]:
            o=dict(direction=d,direction_label=b['direction_label'],direction_visible=True,unit='Pa',frame=b['frame'],transform='linear',start=a,end=z,breaks=[dict(label=b['break_label'],visible=True,start=gap[0],end=gap[1])],nodes=[dict(id=i,raw=b['raw'][i],label=b['labels'][i],accessible_label=b['labels'][i],visible=True,center=p) for i,p in zip(b['ids'],pts)],selected='b',result='b',marked='b',non_color_cue=True)
            self.assertIsNone(point_gap(b,o,'b'));self.assertEqual(point_gap(b,dict(o,breaks=[]),'b'),'lost-axis-break')
            q=copy.deepcopy(o);q['breaks'][0]['start']=a;self.assertEqual(point_gap(b,q,'b'),'distorted-axis-break')
    def test_proximity(self):
        c=dict(media_role='task-linked',max_gap=100)
        o=dict(selector=[0,0,50,50],visual=[0,60,50,50],confirm=[0,120,50,40])
        self.assertIsNone(proximity_gap(c,o,[390,844]))
        self.assertEqual(proximity_gap(c,dict(o,confirm=[0,0,50,20]),[390,844]),'linked-media-after-confirm')
        self.assertIsNone(proximity_gap(dict(media_role='editorial',rationale='not linked'),dict(editorial_preserved=True),[390,844]))
def pack(base,out):
    a,b=out/'f429.zip',out/'f429-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==52
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={'README.md','SOURCE-MAP.md',build.SKILL,build.MANIFEST,'plugin.json'}
        for k in ('plugin.json',build.MANIFEST):
            m=json.loads(old.read(k));m['version']=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith('/') and '..' not in k.split('/')
            if k.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+\.md)\)',z.read(k).decode()):
                    if '://' not in link and not link.startswith('#'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix();assert len(rows)==252;Integrity().test_transforms_and_break();Integrity().test_proximity()
    (out/'f429-quantitative.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('PASS F4.29',len(rows),'contexts',sum(r['rejected'] for r in rows),'negative checks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
