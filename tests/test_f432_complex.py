"""F4.32 complex locale, glyph, graph, polygon and evidence tests."""
import hashlib,json,posixpath,re,sys,unittest,zipfile
from pathlib import Path
from decimal import Decimal
LAB=Path(__file__).resolve().parents[1]/'lab/chatgpt/browser-plugin-update'
sys.path.insert(0,str(LAB))
from complex_region_evidence import *
import build_f432 as build

def scope_matrix():
    rows=[]
    for sector,obj,audience in [('metrology','measurement review','lab technician'),('animation production','shot dependency','editor'),('beekeeping education','frame observation','learner')]:
        for lane,evidence in [('fact','text'),('visual','rendered'),('interaction','interaction')]:
            for width in (320,390,600,768,960,1023,1440):
                q=dict(sector=sector,object=obj,audience=audience,region='working region',task='inspect',state='selected',lane=lane,query_id='frozen-'+lane,claim_id='frozen-claim',viewport=[width,900])
                lead=dict(q,url='https://example.invalid/a',source_type='sector-primary',access='direct',inspected=True,locator='specific synthetic element',locator_kind='element',source_provenance='synthetic fixture',observation_id='obs',observed_region=q['region'],evidence=evidence,trigger='select',before='a',after='b',restored='a',state_locators={k:k+' element' for k in ('before','after','restored','trigger')})
                r=evidence_review(q,[lead,dict(lead,region='elsewhere',url='https://example.invalid/b'),dict(lead,url='https://example.invalid/a?utm_source=x')])
                assert r['qualified']==1 and [x['rank'] for x in r['ranks']]==[1,2,3]
                negatives=[dict(lead,**{k:'wrong'}) for k in ('sector','object','audience','region','task','state','lane','query_id','claim_id')]+[dict(lead,evidence='snippet'),dict(lead,access='blocked'),dict(lead,inspected=False),dict(lead,source_provenance=''),dict(lead,observation_id=''),dict(lead,locator_kind='homepage'),dict(lead,locator='')]
                if lane!='fact':negatives.append(dict(lead,observed_region='elsewhere'))
                if lane=='interaction':negatives.extend([dict(lead,after='a'),dict(lead,restored='c'),dict(lead,state_locators={}),dict(lead,state_locators=dict(lead['state_locators'],after=''))])
                assert all(evidence_review(q,[x])['qualified']==0 for x in negatives)
                rows.append(dict(sector=sector,lane=lane,width=width,negative_checks=len(negatives),ranks=r['ranks']))
    return rows

class Checks(unittest.TestCase):
    def test_locale(self):
        cases=[('.',',',3,2,None,'12,34,567.250','1234567.250'),(',', '\u202f',3,3,3,'12\u202f345,678\u202f901\u202f2','12345.6789012'),('.', ' ',4,4,None,'12 3456 7890.00','1234567890.00'),(',', '.',3,3,None,'1.234.567,01','1234567.01'),('.',None,3,3,None,'1234567.00','1234567.00')]
        for d,g,p,s,f,label,raw in cases:
            profile=dict(decimal=d,group=g,primary=p,secondary=s,fraction_group_size=f)
            for sign in ('','+','-','−'):
                value=sign+label+' µm';expected=Decimal(('-' if sign in ('-','−') else '')+raw)
                self.assertEqual(parse_complex(value,'µm',profile),expected)
                self.assertEqual(quantity_record(value,'µm',profile)['display'],value)
            for bad in ('1e3 µm','−-1 µm','１ µm','1\u202e µm','1 µm ','1 cm','1'+d+'2'+d+'3 µm','1\t000 µm', '1'+d+' µm',' 1 µm'):
                self.assertIsNone(parse_complex(bad,'µm',profile))
            if g:self.assertIsNone(parse_complex('1'+g+'2 µm','µm',profile))
        self.assertIsNone(parse_complex('1,234,567.00 µm','µm',dict(decimal='.',group=',',primary=3,secondary=2)))
        self.assertIsNone(parse_complex('1,23,456.1,23 µm','µm',dict(decimal='.',group=',',primary=3,secondary=2,fraction_group_size=3)))
        self.assertEqual(str(parse_complex('−0,00 µm','µm',dict(decimal=',',group=None,primary=3,secondary=3))),'-0.00')
    def test_glyph(self):
        required=[dict(role='data',char=c,fonts=[dict(familyName='Fallback',isCustomFont=False)]) for c in '±−µΩ°²³']
        observed=[dict(role='data',char=x['char'],platform=[dict(familyName='Fallback',isCustomFont=False,glyphCount=1)]) for x in required]
        self.assertTrue(glyph_matrix(required,observed))
        self.assertFalse(glyph_matrix(required,observed[:-1]))
        self.assertFalse(glyph_matrix(required,observed+[observed[0]]))
        for k,v in [('familyName','unknown'),('glyphCount',0),('isCustomFont',True)]:
            a=dict(observed[0],platform=[dict(observed[0]['platform'][0],**{k:v})]);self.assertFalse(glyph_matrix(required,[a]+observed[1:]))
    def test_graph(self):
        n=['edit','shot','review','render'];e=[dict(id=i,**{'from':a,'to':b}) for i,a,b in [('a','edit','shot'),('b','shot','review'),('c','review','shot'),('d','review','render')]]
        seq=['a','b','c','b','d'];route=['edit','shot','review','shot','review','render']
        self.assertEqual(directed_route(n,e,seq),route)
        o=dict(sequence=seq,route=route,directed_edges=e,arrowheads_observed=True,reciprocal_separated=True,no_node_intersection=True,focus_preserved=True)
        self.assertTrue(route_review(n,e,seq,o))
        for k,v in [('sequence',['a','b','d']),('route',['edit','shot','review','render']),('arrowheads_observed',False),('reciprocal_separated',False),('focus_preserved',False),('no_node_intersection',False)]:self.assertFalse(route_review(n,e,seq,dict(o,**{k:v})))
        self.assertIsNone(directed_route(n,e,['a','d']))
        self.assertIsNone(directed_route(n,e+[e[0]],seq))
    def test_polygon(self):
        points=[[.1,.1],[.7,.1],[.7,.3],[.35,.3],[.35,.7],[.1,.7]]
        for frame in ([0,0,500,400],[10,20,500,200],[0,0,200,500]):
            for position in ([0,0],[.5,.5],[1,1]):
                p=project_polygon(frame,[1200,800],position,points)
                self.assertIsNotNone(p)
                o=dict(frame=frame,natural=[1200,800],position=position,cue_points=p,subject_id='a',cue_id='a',decoded=True,identity_reviewed=True,non_color_cue=True,cue_visible=True,fit='contain')
                self.assertTrue(polygon_review(o,points))
                self.assertFalse(polygon_review(dict(o,cue_points=p[:-1]),points))
                self.assertFalse(polygon_review(dict(o,cue_id='b'),points))
                self.assertFalse(polygon_review(dict(o,fit='cover'),points))
        for bad in ([[0,0],[1,1],[0,1],[1,0]],[[0,0],[.5,.5],[1,1]],[[0,0],[1,0],[1,1],[0,0]],[[0,0],[2,0],[1,1]],[[0,0],[1,0],[.5,0],[1,1]]):self.assertFalse(polygon_valid(bad))
    def test_scope(self):self.assertEqual(len(scope_matrix()),63)
    def test_package_guard(self):
        self.assertRaises(ValueError,build.candidate_files,b'not exact control')
def pack(base,out):
    out.mkdir(parents=True,exist_ok=True);a=out/'f432.zip';b=out/'f432-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==55
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={'README.md','SOURCE-MAP.md',build.SKILL,build.MANIFEST,'plugin.json'}
        for k in ('plugin.json',build.MANIFEST):
            m=json.loads(old.read(k));m['version']=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith('/') and '..' not in k.split('/')
            if k.endswith('.md'):
                for link in re.findall(r'\]\(([^)]+\.md)\)',z.read(k).decode()):
                    if '://' not in link and not link.startswith('#'):assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=scope_matrix();suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks);check=unittest.TextTestRunner(verbosity=2).run(suite);assert check.wasSuccessful()
    (out/'f432-contextual.json').write_text(json.dumps({'contexts':rows,'negative_role_checks':sum(x['negative_checks'] for x in rows),'unit_suites':check.testsRun,'sha256':digest},indent=2)+'\n')
    print('PASS F4.32',len(rows),'contexts',sum(x['negative_checks'] for x in rows),'role counterchecks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
