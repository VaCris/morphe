"""F4.31 deterministic regression and packaging checks."""
import hashlib,json,posixpath,re,sys,unittest,zipfile
from decimal import Decimal
from pathlib import Path
LAB=Path(__file__).resolve().parents[1]/'lab/chatgpt/browser-plugin-update'
sys.path.insert(0,str(LAB))
from localized_continuity import *
import build_f431 as build

def scope_matrix():
    rows=[]
    for sector,obj,audience in [('tidal datum','water level','surveyors'),('archive appraisal','files','archivists'),('textile conservation','damage','conservators')]:
        for lane,evidence in [('fact','text'),('visual','rendered'),('interaction','interaction')]:
            for width in (320,390,600,768,960,1023,1440):
                q=dict(sector=sector,object=obj,audience=audience,region='regional',task='inspect',state='selected',lane=lane,query_id='frozen-'+lane,viewport=[width,900])
                lead=dict(q,url='https://example.invalid/a',source_type='sector-primary',access='direct',inspected=True,locator='synthetic',observation_id='obs',evidence=evidence,trigger='select',before='a',after='b',restored='a')
                result=scoped_review(q,[lead,dict(lead,region='wrong',url='https://example.invalid/b'),dict(lead,url='https://example.invalid/a?utm_source=x')])
                assert result['qualified']==1 and [x['rank'] for x in result['ranks']]==[1,2,3]
                negatives=[dict(lead,**{k:'wrong'}) for k in FACETS]+[dict(lead,evidence='snippet'),dict(lead,access='blocked'),dict(lead,inspected=False)]
                if lane=='interaction':negatives.extend([dict(lead,after='a'),dict(lead,restored='c')])
                assert all(scoped_review(q,[x])['qualified']==0 for x in negatives)
                rows.append(dict(sector=sector,lane=lane,width=width,negative_checks=len(negatives),ranks=result['ranks']))
    return rows

class Checks(unittest.TestCase):
    def test_locale(self):
        for d,g in [('.',','),(',','.'),(',',' '),(',','\u00a0'),(',','\u202f'),('.',None)]:
            profile=dict(decimal=d,group=g,group_size=3)
            for sign in ('','+','-','−'):
                for value in ('0','1234','1234567'):
                    string=(value[:-3]+g+value[-3:] if g and len(value)==4 else value)
                    label=sign+string+d+'50 m'
                    expected=Decimal(('-' if sign in ('-','−') else '')+value+'.50')
                    self.assertEqual(parse_quantity(label,'m',profile),expected)
                    self.assertEqual(quantity_record(label,'m',profile)['display'],label)
            for bad in ('1e3 m','1, m','−-1 m','１ m','1\u202e m','1 m ','1 cm','1'+d+'2'+d+'3 m','1\t000 m'):
                self.assertIsNone(parse_quantity(bad,'m',profile))
            if g:self.assertIsNone(parse_quantity('12'+g+'34 m','m',profile))
        self.assertIsNone(parse_quantity('−1 m','m',dict(decimal='.',group=',',group_size=3,minus=['-'])))
    def test_glyph(self):
        good=[dict(familyName='Fallback',isCustomFont=False,glyphCount=1)]
        self.assertTrue(glyph_review(good,{'Fallback'}))
        for k,v in [('familyName','Unknown'),('glyphCount',0),('isCustomFont',None)]:
            self.assertFalse(glyph_review([dict(good[0],**{k:v})],{'Fallback'}))
    def test_journey(self):
        o=dict(control=[0,0,100,40],visual=[0,50,100,100],result=[0,160,100,25],action=[0,195,100,48],order=['control','visual','result','action'],focus_preserved=True,context_visible=True)
        self.assertIsNone(journey_gap(o,20))
        for k,v in [('action',[0,500,100,48]),('focus_preserved',False),('context_visible',False),('order',['visual']),('visual',[0,0,0,100])]:
            self.assertIsNotNone(journey_gap(dict(o,**{k:v}),20))
    def test_photo(self):
        for f in ([0,0,500,400],[10,20,500,200],[0,0,200,500]):
            for pos in ([0,0],[.5,.5],[1,1]):
                for region in ([.02,.25,.30,.48],[.5,.4,.05,.08],[.8,.5,.02,.12]):
                    cue=project_photo(f,[1200,800],pos,region)
                    o=dict(frame=f,natural=[1200,800],position=pos,cue=cue,decoded=True,identity_reviewed=True,non_color_cue=True,cue_visible=True)
                    self.assertIsNone(photo_gap(o,region))
                    self.assertIsNotNone(photo_gap(dict(o,cue=[0,0,1,1]),region))
        self.assertIsNone(project_photo([0,0,500,400],[1200,800],[2,0],[0,0,.5,.5]))
        self.assertIsNone(project_photo([0,0,500,400],[1200,800],[.5,.5],[.9,0,.5,.5]))
    def test_scope(self):self.assertEqual(len(scope_matrix()),63)
    def test_promotion(self):
        a=dict(kind='installed-independent',archive_sha='a'*64,brief_sha='c'*64,generation_id='a')
        b=dict(a,archive_sha='b'*64,generation_id='b')
        r=dict(human_approved=True,reviewer='human',evidence='review')
        self.assertTrue(promotion_ready(a,b,r))
        self.assertFalse(promotion_ready(a,dict(b,kind='fixture'),r))
        self.assertFalse(promotion_ready(a,dict(b,generation_id='a'),r))
        self.assertFalse(promotion_ready(a,b,dict(r,human_approved=False)))
def pack(base,out):
    out.mkdir(parents=True,exist_ok=True);a=out/'f431.zip';b=out/'f431-repeat.zip'
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==54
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
    (out/'f431-contextual.json').write_text(json.dumps({'contexts':rows,'negative_role_checks':sum(x['negative_checks'] for x in rows),'unit_suites':check.testsRun,'sha256':digest},indent=2)+'\n')
    print('PASS F4.31',len(rows),'contexts',sum(x['negative_checks'] for x in rows),'role counterchecks',digest)
if __name__=='__main__':
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
