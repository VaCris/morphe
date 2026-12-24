"""Regression tests for contradictory viewport labels, tablet and delivery."""
from pathlib import Path
import json,sys,unittest,zipfile,posixpath,re
from test_f416_evidence import SCOPES,case,DATA,REFS,PAT,evidence_plan
from component_discovery import valid_view
from semantic_research import qualify
from build_f3 import SKILL
import build_f416,build_f417 as build

REPORTED=[
('topographic-cartography','elevation-viewer','inspect-elevation','map-readers','terrain-height','metres','height-filter','set-threshold','elevation-summary','elevation-map'),
('track-cycling','gearing-table','calculate-rollout','track-cyclists','gear-development','metres','sprocket-selector','choose-sprocket','rollout-distance','gear-ratio-calculator'),
('digital-cinema','projection-guide','compare-formats','projectionists','image-raster','pixels','format-selector','choose-format','frame-size','dcp-aspect-ratio')]
from component_discovery import valid_view

WIDTHS=(320,480,481,768,1023,1024,1440)

def matrix():
    rows=[]
    for s,p,i,a,o,u,c,t,d,term in [*SCOPES,*REPORTED]:
        for role,state,task,part in [('hero','default',i,'overview'),('choice','selected',t,c),('detail','active',i,d)]:
            for device in ['narrow','tablet','wide','responsive']:
                ctx,inv=case((s,p,i),(role,state,None,part),device)
                ctx.update(public_audience=a,approved_audience=a)
                key=[s,p,i,role,task,state,device,part]
                inv[-1].update(viewport=[{'narrow':390,'tablet':768,'wide':1440,'responsive':390}[device],800],
                    public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                    public_measure=[o,u],approved_measure=[o,u],public_search_term=term,
                    approved_search_key=key,approved_search_term=term)
                content=dict(key=key,audience=a,object=o,unit=u,action=task,outcome=i,source_type='operator',
                    first_party=True,reviewed=True,date='2026-12-24',url='https://example.org/content',
                    locator='fixture',action_evidence='test',unit_evidence='test',audience_evidence='test',
                    medium='text',result='synthetic',limit='test only')
                live=dict(content,medium='interaction',url='https://example.org/source',
                    observed_device=device,observed_state=state,viewport_reviewed=True,
                    visual_observation='test',before='a',after='b',trigger='click',restored='a')
                def go(control=(),retry=None):
                    res=evidence_plan(DATA,REFS,PAT,ctx,inv,reviews=control,retry_reviews=retry)
                    return res["evidence_research"]["regions"][-1],res["semantic_research"]["regions"][-1]
                assert go()[0]['retry']
                if device=='tablet':
                    assert 'tablet' in go()[0]['retry']
                for w in WIDTHS:
                    r=dict(live,viewport=[w,800])
                    expected=valid_view([w,800],device)
                    result=qualify(key,a,o,u,[r])[0]
                    assert result["use"]==('interaction' if expected else 'content')
                    new,old=go([content],[r])
                    assert new["interaction"]==expected
                    assert go([r])[0]["interaction"]==expected
                    # Duplicate URL may not elevate a conflicting capture.
                    bad=dict(r,observed_state='wrong')
                    assert go([bad],[r])[0]["interaction"]==expected
                    rows.append(dict(key=key,width=w,expected=expected,actual=new["interaction"]))
                target=inv[-1]["viewport"]
                inv[-1]["viewport"]=[0,800]
                matching=dict(live,viewport=target)
                assert not go([matching])[0]["interaction"] and not go([content],[matching])[0]["interaction"]
                inv[-1]["viewport"]=target
                for bad in ([0,800],[-1,800],[True,800],[390,0],[390,2.5],None):
                    assert not go([dict(live,viewport=bad)])[0]["interaction"]
    return rows

class Viewport(unittest.TestCase):
    def test_matrix(self):
        rows=matrix()
        self.assertEqual(len(rows),504)
        self.assertEqual(sum(r["actual"] for r in rows),126)
    def test_boundary(self):
        for w,d in [(480,"narrow"),(481,"tablet"),(768,"tablet"),(1023,"tablet"),(1024,"wide")]:
            self.assertEqual([x for x in ("narrow","tablet","wide","responsive") if valid_view([w,800],x)],[d])

def check(base,out):
    a,b=out/"f417.zip",out/"f417-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f416.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==40
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.17"
            assert m==json.loads(z.read(k))
        assert b"VIEWPORT-EDITORIAL.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert b"F4.17" in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f417-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.17",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
