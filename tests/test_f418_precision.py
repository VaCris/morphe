"""Matched discovery controls and F4.18 package tests."""
from pathlib import Path
import json,sys,unittest,zipfile,posixpath,re
from test_f417_viewport import case,DATA,REFS,PAT
from contextual_precision import precision_plan,orientation
from evidence_research import evidence_plan
from build_f3 import SKILL
import build_f417,build_f418 as build

SCOPES=[
('architectural-conservation','photographic-record','review-documentation','building-surveyors','photographic-record','views','record-checklist','check-views','coverage-summary','building-photographic-survey','mark-survey-views'),
('floriculture','flower-inspection','inspect-detail','flower-growers','bloom-image','percent','detail-zoom','adjust-zoom','image-detail','flower-inspection-photo','zoom-flower-detail'),
('horology','movement-frequency','compare-oscillations','watchmakers','beat-rate','vibrations-per-hour','rate-selector','choose-rate','frequency-summary','watch-beat-rate-calculator','select-beat-rate')]

def matrix():
    rows=[]
    for s,p,i,a,o,u,c,t,d,term,phrase in SCOPES:
        for role,state,task,part,state_phrase in [
            ('hero','default',i,'overview','overview-of-record'),
            ('choice','selected',t,c,phrase),
            ('detail','active',i,d,'inspect-current-result')]:
            for device,view in [('narrow',[390,844]),('tablet',[600,960]),('tablet',[768,1024]),('tablet',[960,600]),('tablet',[1023,768]),('tablet',[768,768]),('wide',[1440,900])]:
                ctx,inv=case((s,p,i),(role,state,None,part),device)
                key=[s,p,i,role,task,state,device,part]
                ctx.update(public_audience=a,approved_audience=a)
                inv[-1].update(viewport=view,public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                    public_measure=[o,u],approved_measure=[o,u],public_search_term=term,approved_search_term=term,
                    approved_search_key=key,public_state_phrase=state_phrase,approved_state_phrase=state_phrase,approved_state_key=key)
                def go(control=(),retry=None):
                    result=precision_plan(DATA,REFS,PAT,ctx,inv,reviews=control,retry_reviews=retry)
                    row=result.pop("precision_research")["regions"][-1]
                    assert result==evidence_plan(DATA,REFS,PAT,ctx,inv,reviews=control)
                    return row,result["evidence_research"]["regions"][-1]
                fact=dict(key=key,audience=a,object=o,unit=u,action=task,outcome=i,source_type='operator',
                    first_party=True,reviewed=True,date='2026-12-24',url='https://example.org/fact',locator='fixture',
                    action_evidence='fixture',unit_evidence='fixture',audience_evidence='fixture',medium='text',result='test',limit='test only')
                live=dict(fact,medium='interaction',url='https://example.org/interaction',observed_device=device,
                    observed_state=state,viewport=view,viewport_reviewed=True,visual_observation='test',
                    before='a',after='b',trigger='touch',restored='a',observed_component=part,observed_action=task,
                    source_kind='interactive-tool',observation_id='fixture-1')
                row,old=go([fact])
                assert state_phrase.replace('-',' ') in row['retry'] and s.replace('-',' ') in row['retry']
                if device=='tablet':assert row['retry'].endswith('tablet '+orientation(view))
                up=go([fact],[live])[0]
                assert up['interaction'] and up['best']['observation_id']=='fixture-1'
                assert up['best']['orientation']==orientation(view) and go([live])[0]['retry'] is None
                assert go([fact],[])[0]['retry'] is None
                # A report or listing with a matching key still cannot establish a visible state.
                patches=[dict(source_kind='listing'),dict(source_kind='report'),dict(observed_component='other'),
                         dict(observed_action='other'),dict(observation_id=''),dict(observed_state='wrong'),
                         dict(viewport=[0,800]),dict(reviewed=False)]
                if device=='tablet':patches.append(dict(viewport=[960,600] if orientation(view)!='landscape' else [600,960]))
                for patch in patches:
                    hit=dict(live,**patch)
                    res,_=go([fact],[hit])
                    assert not res['interaction'] and res['best']['url']==fact['url'],patch
                if device=='tablet':
                    other=dict(live,viewport=[960,600] if orientation(view)!='landscape' else [600,960])
                    assert not go([other])[0]['interaction']
                for field in ('approved_state_key','approved_state_phrase','approved_search_term','approved_measure','approved_component'):
                    value=inv[-1].pop(field)
                    assert go([fact])[0]['retry'] is None and not go([fact],[live])[0]['interaction']
                    inv[-1][field]=value
                rows.append(dict(key=key,view=view,old=old['retry'],retry=row['retry'],rejected=len(patches),blocked=5,upgrade=True))
    return rows

class Precision(unittest.TestCase):
    def test_matrix(self):
        rows=matrix()
        self.assertEqual(len(rows),63)
        self.assertEqual(sum(r['rejected'] for r in rows),549)
    def test_orientation(self):
        self.assertEqual(orientation([768,1024]),'portrait')
        self.assertEqual(orientation([1023,768]),'landscape')
        self.assertEqual(orientation([768,768]),'square')
        for v in ([0,10],[True,5],None,[10,1.2]):self.assertIsNone(orientation(v))

def check(base,out):
    a,b=out/"f418.zip",out/"f418-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f417.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==41
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.18"
            assert m==json.loads(z.read(k))
        assert b"CONTEXTUAL-PRECISION.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert b"F4.18" in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f418-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.18",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
