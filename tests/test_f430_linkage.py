"""F4.30 independent bounded checks; earlier suites remain in place."""
import copy,hashlib,json,posixpath,re,sys,tempfile,unittest,zipfile
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]/'lab/chatgpt/browser-plugin-update'
sys.path.insert(0,str(LAB))
from contextual_linkage import *
import build_f430 as build
VIEWS=[[320,900],[390,900],[600,900],[768,900],[960,900],[1023,900],[1440,900]]
def roles():
    for sector,obj,audience,region,task,state in [('aerobiology','pollen observations','researcher','axis','compare','selected'),('seed bank','accession provenance','conservator','branch','inspect','confirmed'),('architecture','terrazzo sample','architect','gallery','choose','selected')]:
        for lane in ('fact','visual','interaction'):
            for view in VIEWS:
                q=dict(zip(FACETS,(sector,obj,audience,region,task,state)),lane=lane,viewport=view)
                lead=dict(q,url='https://example.invalid/primary',source_type='sector-primary',access='direct',inspected=True,locator='synthetic',observation_id='obs',evidence={'fact':'text','visual':'rendered','interaction':'interaction'}[lane],trigger='select',before='a',after='b',restored='a')
                base=[lead,dict(lead,url='https://example.invalid/adjacent',source_type='supporting'),dict(lead,url='https://example.invalid/primary?utm_source=x')]
                x=role_review(q,base);assert x['reviewed_at_3']==1 and x['denominator']==3 and x['ranks'][2]['reason']=='duplicate-source'
                variants=[dict(lead,**{k:'other'}) for k in FACETS]+[dict(lead,access='blocked'),dict(lead,inspected=False),dict(lead,locator=''),dict(lead,source_type='supporting'),dict(lead,url='javascript:bad'),dict(lead,evidence='snippet')]
                if lane!='fact':variants+=[dict(lead,viewport=[0,0]),dict(lead,observation_id='')]
                if lane=='interaction':variants+=[dict(lead,trigger=''),dict(lead,restored='c'),dict(lead,after='a')]
                assert all(role_review(q,[m])['reviewed_at_3']==0 for m in variants)
                assert role_review(q,[dict(lead,mirror_group='m'),dict(lead,url='https://else.invalid',mirror_group='m')])['reviewed_at_3']==1
                yield {'sector':sector,'lane':lane,'viewport':view,'reviewed':1,'denominator':3,'negative_checks':len(variants)+2}
def axis():
    return dict(unit='granos/m³',notation={'decimal':',','group':'.','group_size':3},transform='linear',direction_label='increases',break_label='5–100',segments=[dict(domain=[0,5],range=[0,.55]),dict(domain=[100,1000],range=[.65,1])],items=[dict(id=i,name=i,raw=v,label=l+' granos/m³') for i,v,l in [('zero',0,'0'),('one',1.5,'1,5'),('two',1.5,'1,5'),('peak',1000,'1.000')]])
def axis_obs(c,direction,selected):
    a,b={'right':([0,20],[300,20]),'left':([300,20],[0,20]),'up':([20,300],[20,0]),'down':([20,0],[20,300])}[direction]
    pt=lambda t:[a[i]+(b[i]-a[i])*t for i in range(2)]
    return dict(direction=direction,direction_label=c['direction_label'],direction_visible=True,unit=c['unit'],transform=c['transform'],start=a,end=b,breaks=[dict(start=pt(.55),end=pt(.65),label=c['break_label'],visible=True)],marks=[dict(g,center=pt(g['position']),count=len(g['ids']),count_visible=True,active=selected in g['ids']) for g in axis_plan(c)],selected=selected,result=selected,non_color_cue=True,selectable_ids=[x['id'] for x in c['items']])
def branch():
    return dict(nodes={'o':'Origin','i':'Intake','a':'Reserve','b':'Distribution','c':'Review'},edges=[['o','i'],['i','a'],['i','b'],['i','c']],routes={'a':['o','i','a'],'b':['o','i','b'],'c':['o','i','c']})
def branch_obs(c,state,selected):
    route=c['routes'].get(selected,[])
    return dict(state=state,selected=selected,confirmed=selected if state=='confirmed' else None,edges=c['edges'],text_edges=c['edges'],labels=c['nodes'],highlighted=[list(e) for e in zip(route,route[1:])],route_text=route,preview_explicit=True,non_color_cue=True)
def photo():
    return dict(natural=[1000,667],subjects={'cream':[.052,.267,.27,.43],'green':[.367,.267,.27,.43],'clay':[.683,.267,.27,.43]})
def photo_obs(c,selected):
    f=[0,0,500,400];w=500;h=333.5;p=[0,(400-h)/2,w,h]
    cue=None
    if selected:
        x,y,a,b=c['subjects'][selected];cue=[p[0]+w*x,p[1]+h*y,w*a,h*b]
    return dict(frame=f,painted=p,natural=c['natural'],fit='contain',decoded=True,identity_reviewed=True,visible_subjects=list(c['subjects']),selected=selected,cue=cue,cue_id=selected,non_color_cue=True)
class Checks(unittest.TestCase):
    def test_role_matrix(self):self.assertEqual(len(list(roles())),63)
    def test_localization(self):
        n={'decimal':',','group':'.','group_size':3}
        self.assertEqual(localized('1.234,50 m','m',n),Decimal('1234.50'))
        for bad in ('1,234.50 m','12.34 m','1.23.456 m','1, m','1e3 m','nan m','1.000 cm',' 1 m','1 000 m'):
            self.assertIsNone(localized(bad,'m',n))
        self.assertEqual(localized('-2,5 m','m',n),Decimal('-2.5'))
        self.assertIsNone(localized('1,5 m','m',dict(n,group=',')))
    def test_axis(self):
        c=axis();self.assertEqual(len(axis_plan(c)),3)
        for d in ('right','left','up','down'):
            for i in ['zero','one','two','peak']:
                o=axis_obs(c,d,i);self.assertIsNone(axis_gap(c,o,i))
                for k,v in [('result','bad'),('direction','bad'),('breaks',[]),('selectable_ids',['one']),('non_color_cue',False)]:
                    self.assertIsNotNone(axis_gap(c,dict(o,**{k:v}),i))
                for k,v in [('ids',['one']),('count',1),('center',[99,99]),('label','1.5 granos/m³'),('active',not o['marks'][1]['active'])]:
                    bad=copy.deepcopy(o);bad['marks'][1][k]=v;self.assertIsNotNone(axis_gap(c,bad,i))
        self.assertIsNone(axis_plan(dict(c,transform='log10')))
        for k,v in [('raw',2),('label','1.5 granos/m³'),('id','zero')]:
            bad=copy.deepcopy(c);bad['items'][1][k]=v;self.assertIsNone(axis_plan(bad))
    def test_branch(self):
        c=branch()
        for state,i in [('initial',None),('restored',None)]+[(s,i) for s in ('selected','confirmed') for i in c['routes']]:
            o=branch_obs(c,state,i);self.assertIsNone(branch_gap(c,o,state,i))
            for k,v in [('state','bad'),('selected','bad'),('text_edges',[]),('labels',{}),('confirmed','bad'),('highlighted',[['i','o']]),('route_text',['i','o'])]:
                self.assertIsNotNone(branch_gap(c,dict(o,**{k:v}),state,i))
        self.assertIsNotNone(branch_gap(dict(c,routes={'a':['o','a'],'b':['o','i','b']}),branch_obs(c,'selected','a'),'selected','a'))
    def test_photo_action(self):
        c=photo()
        for i in [None,*c['subjects']]:
            o=photo_obs(c,i);self.assertIsNone(photo_gap(c,o,i))
            for k,v in [('decoded',False),('painted',[10,0,500,400]),('fit','cover'),('visible_subjects',['cream']),('identity_reviewed',False),('cue',[0,0,20,20])]:
                self.assertIsNotNone(photo_gap(c,dict(o,**{k:v}),i))
        o=dict(detail=[0,0,120,24],action=[0,34,100,48],focus_preserved=True,context_preserved=True)
        self.assertIsNone(action_gap(dict(max_detail_action=64),o))
        for k,v in [('focus_preserved',False),('context_preserved',False),('action',[0,200,100,48])]:
            self.assertIsNotNone(action_gap(dict(max_detail_action=64),dict(o,**{k:v})))
def pack(base,out):
    out.mkdir(parents=True,exist_ok=True);a=out/'f430.zip';b=out/'f430-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==53
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={'README.md','SOURCE-MAP.md',build.SKILL,build.MANIFEST,'plugin.json'}
        for k in ('plugin.json',build.MANIFEST):
            m=json.loads(old.read(k));m['version']=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith('/') and '..' not in k.split('/')
            if k.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+\.md)\)',z.read(k).decode()):
                    if '://' not in link and not link.startswith('#'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=list(roles());suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks);check=unittest.TextTestRunner(verbosity=2).run(suite);assert check.wasSuccessful()
    (out/'f430-contextual.json').write_text(json.dumps({'contexts':rows,'negative_role_checks':sum(x['negative_checks'] for x in rows),'unit_suites':check.testsRun,'sha256':digest},indent=2)+'\n')
    print('PASS F4.30',len(rows),'contexts',sum(x['negative_checks'] for x in rows),'role counterchecks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
