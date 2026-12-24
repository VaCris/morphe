"""F4.16 matched controls and negative transfers."""
from pathlib import Path
import json,sys,unittest,zipfile,posixpath,re
from test_f415_spatial import case,DATA,REFS,PAT,spatial_plan
from evidence_research import evidence_plan,component,crop
from build_f3 import SKILL
import build_f415,build_f416 as build

SCOPES=[
    ('lunar-astronomy','phase-guide','read-illumination','stargazers','lunar-disc','percent',
     'phase-selector','choose-phase','lit-fraction','moon-phase-simulator'),
    ('print-production','paper-guide','read-dimensions','print-designers','paper-sheet','millimetres',
     'format-picker','choose-format','sheet-size','paper-size-chart'),
    ('maritime-signalling','flag-alphabet','identify-flag','sailing-students','signal-flag','letters',
     'flag-picker','choose-flag','code-word','nautical-flag-alphabet')]


def matrix():
    rows=[]
    for s,p,i,a,o,u,c,t,d,term in SCOPES:
        for role,state,task,part in [('hero','default',i,'overview'),('choice','selected',t,c),('detail','active',i,d)]:
            for device in ['narrow','wide']:
                ctx,inv=case((s,p,i),(role,state,None,part),device)
                ctx.update(public_audience=a,approved_audience=a)
                key=[s,p,i,role,task,state,device,part]
                inv[-1].update(public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                    public_measure=[o,u],approved_measure=[o,u],public_search_term=term,
                    approved_search_key=key,approved_search_term=term)

                def go(control=(),retry=None):
                    result=evidence_plan(DATA,REFS,PAT,ctx,inv,reviews=control,retry_reviews=retry)
                    row=result.pop("evidence_research")["regions"][-1]
                    assert result==spatial_plan(DATA,REFS,PAT,ctx,inv,reviews=control)
                    return row

                base=dict(key=key,audience=a,object=o,unit=u,action=task,outcome=i,source_type='operator',
                    first_party=True,reviewed=True,date='2026-12-24',url='https://example.org/original',
                    locator='fixture',action_evidence='test',unit_evidence='test',audience_evidence='test',
                    medium='text',result='synthetic',limit='test only')
                screen=dict(base,medium='screen',observed_device=device,observed_state=state,
                    viewport=inv[-1]['viewport'],viewport_reviewed=True,visual_observation='fixture')
                live=dict(screen,medium='interaction',url='https://example.org/retry',
                    before='a',after='b',trigger='click',restored='a')
                start=go([base])
                assert go([base],[])["retry"] is None
                assert term.replace('-',' ') in start['retry'] and s.replace('-',' ') in start['retry']
                assert go([base],[live])['interaction']
                assert go([live])['retry'] is None
                negatives=[dict(live,**change) for change in (
                    dict(key=['tourism']+key[1:]),dict(object='other'),dict(unit='other'),
                    dict(audience='other'),dict(action='other'),dict(observed_state='wrong'),
                    dict(observed_device='wrong'),dict(reviewed=False),dict(restored='b'))]
                for hit in negatives+[dict(base,url=live['url']),dict(screen,url=live['url'])]:
                    keep=go([screen],[hit])
                    assert keep['status']=='retain' and keep['best']['url']==base['url']
                    assert not keep['interaction'] and keep['retry'] is None
                assert go([],negatives[:5])['status']=='gap'
                for field in ('approved_search_key','approved_search_term','approved_measure','approved_component'):
                    saved=inv[-1].pop(field)
                    assert go()['retry'] is None and not go([],[live])['interaction']
                    inv[-1][field]=saved
                rows.append(dict(key=key,retry=start['retry'],retained=11,upgrade=True,withheld=4))
    return rows


class Evidence(unittest.TestCase):
    def test_matches(self):
        self.assertEqual(len(matrix()),18)

    def test_component(self):
        self.assertEqual([component(t) for t in ['inspect-sequence','compare-dimensions',
            'recognize-symbol','inspect-portrait','unknown']],
            ['phase-strip','dimension-rows','symbol-palette','caption-disclosure','review'])

    def test_crops(self):
        self.assertFalse(crop((512,600),(600,120),(.2,.1,.8,.5),(.5,.5))['fits'])
        self.assertTrue(crop((512,600),(512,600),(.2,.1,.8,.5),(.5,.5))['fits'])
        with self.assertRaises(ValueError):
            crop((0,600),(180,100),(0,0,1,1),(0,0))

def check(base,out):
    a,b=out/"f416.zip",out/"f416-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f415.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==39
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.16"
            assert m==json.loads(z.read(k))
        assert b"EVIDENCE-RESEARCH.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert b"F4.16" in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f416-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.16",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
