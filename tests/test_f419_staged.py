"""Matched search rounds, strict qualification and the packaged F4.19 guide."""
import json,sys,unittest,zipfile,posixpath,re
from pathlib import Path
from test_f417_viewport import case,DATA,REFS,PAT
from contextual_precision import precision_plan
from adaptive_precision import staged_plan,approved_host
from build_f3 import SKILL
import build_f418,build_f419 as build

SCOPES=[
("coffee-sensory-training","aroma-record","record-aromas","coffee-tasters","aroma-descriptors","count","aroma-checklist","choose-aroma","aroma-summary","coffee-cupping-aroma-checklist","mark-aroma-notes"),
("mineral-collections","specimen-viewer","inspect-specimen","mineral-curators","specimen-image","percent","image-zoom","adjust-zoom","specimen-detail","mineral-specimen-image-viewer","zoom-crystal-detail"),
("bearing-education","dimension-catalogue","compare-dimensions","mechanical-students","bearing-diameter","millimeters","bearing-selector","choose-bearing","dimension-summary","bearing-dimension-selector","select-bearing-size")]

def fixtures():
    for s,p,i,a,o,u,c,t,d,term,phrase in SCOPES:
        for role,state,task,part,ph in [("hero","default",i,"overview","open-overview"),("choice","selected",t,c,phrase),("detail","active",i,d,"inspect-current-result")]:
            for device,view in [("narrow",[390,844]),("tablet",[600,960]),("tablet",[768,1024]),("tablet",[960,600]),("tablet",[1023,768]),("tablet",[768,768]),("wide",[1440,900])]:
                ctx,inv=case((s,p,i),(role,state,None,part),device)
                key=[s,p,i,role,task,state,device,part]
                ctx.update(public_audience=a,approved_audience=a)
                inv[-1].update(viewport=view,public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                    public_measure=[o,u],approved_measure=[o,u],public_search_term=term,approved_search_term=term,
                    approved_search_key=key,public_state_phrase=ph,approved_state_phrase=ph,approved_state_key=key,
                    public_operator_host="example.org",approved_operator_host="example.org",approved_operator_key=key)
                fact=dict(key=key,audience=a,object=o,unit=u,action=task,outcome=i,source_type="operator",
                    first_party=True,reviewed=True,date="2026-12-24",url="https://example.org/fact",locator="fixture",
                    action_evidence="fixture",unit_evidence="fixture",audience_evidence="fixture",medium="text",result="test",limit="synthetic")
                live=dict(fact,medium="interaction",url="https://example.org/interaction",observed_device=device,
                    observed_state=state,viewport=view,viewport_reviewed=True,visual_observation="test",
                    before="a",after="b",trigger="touch",restored="a",observed_component=part,observed_action=task,
                    source_kind="interactive-tool",observation_id="fixture-1")
                yield ctx,inv,key,view,fact,live

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in fixtures():
        idx=len(inv)-1
        def go(control=(),batches=None):
            r=staged_plan(DATA,REFS,PAT,ctx,inv,reviews=control,rounds={idx:batches} if batches is not None else None)
            row=r.pop("staged_research")["regions"][-1]
            assert r==precision_plan(DATA,REFS,PAT,ctx,inv,reviews=control)
            return row
        start=go()
        assert start["pending"]["lane"]=="fact" and start["pending"]["query"].endswith("site:example.org")
        batch=lambda row, hits:dict(row["pending"],reviews=hits)
        f=batch(start,[live])  # a fact search cannot establish interaction
        nextrow=go(batches=[f]);assert nextrow["best"]["use"]=="content" and not nextrow["interaction"]
        assert nextrow["pending"]["lane"]=="interaction" and "tablet portrait" not in nextrow["pending"]["query"]
        control=go([fact]);assert control["pending"]["lane"]=="interaction"
        hit=go([fact],[batch(control,[live])]);assert hit["interaction"] and hit["pending"] is None
        empty=go([fact],[batch(control,[])])
        assert empty["pending"]["lane"]=="interaction-retry" and "site:example.org" in empty["pending"]["query"]
        exhausted=go([fact],[batch(control,[]),batch(empty,[])])
        assert exhausted["best"]["url"]==fact["url"] and exhausted["pending"] is None
        recovered=go([fact],[batch(control,[]),batch(empty,[live])]);assert recovered["interaction"]
        assert go([fact],[dict(batch(control,[live]),query="unapproved query")])["status"]=="invalid-rounds"
        extra=go([fact],[batch(control,[live]),batch(empty,[live])])
        assert extra["status"]=="invalid-rounds" and not extra["interaction"] and extra["best"]["url"]==fact["url"]
        corrupt=go(batches=[f,dict(batch(nextrow,[live]),query="unapproved")])
        assert corrupt["status"]=="invalid-rounds" and corrupt["best"] is None and not corrupt["interaction"]
        patches=[dict(source_kind="listing"),dict(source_kind="report"),dict(observed_component="other"),
                 dict(observed_action="other"),dict(observation_id=""),dict(observed_state="wrong"),
                 dict(viewport=[0,800]),dict(reviewed=False)]
        if key[6]=="tablet":patches.append(dict(viewport=[960,600] if view[1]>=view[0] else [600,960]))
        for patch in patches:
            invalid=dict(live,**patch)
            result=go([fact],[batch(control,[invalid]),batch(empty,[invalid])])
            assert not result["interaction"] and result["best"]["url"]==fact["url"],patch
        blocked=0
        for field in ("approved_state_key","approved_state_phrase","approved_search_term","approved_measure","approved_component"):
            value=inv[-1].pop(field)
            assert go([fact])["pending"] is None and not go([fact],[batch(control,[live])])["interaction"]
            inv[-1][field]=value;blocked+=1
        rows.append(dict(key=key,view=view,fact=start["pending"]["query"],state=control["pending"]["query"],
            retry=empty["pending"]["query"],rejected=len(patches),blocked=blocked,valid=True,exhaustion=True))
    return rows

class Staged(unittest.TestCase):
    def test_matrix(self):
        a=matrix();self.assertEqual(len(a),63);self.assertEqual(sum(x["rejected"] for x in a),549)
    def test_hostname_and_budget(self):
        ctx,inv,key,view,fact,live=next(fixtures())
        p=inv[-1]
        for x in ("https://example.org","example.org/path","a.local","127.0.0.1","example.org site:evil.org","x.internal","localhost"):
            p.update(public_operator_host=x,approved_operator_host=x)
            self.assertIsNone(approved_host(p,key))
        p.update(public_operator_host="example.org",approved_operator_host="wrong.org")
        self.assertIsNone(approved_host(p,key))
        idx=len(inv)-1
        def go(batches=None):
            return staged_plan(DATA,REFS,PAT,ctx,inv,rounds={idx:batches} if batches is not None else None)["staged_research"]["regions"][-1]
        batches=[]
        for lane in ("fact","interaction","interaction-retry"):
            r=go(batches);self.assertEqual(r["pending"]["lane"],lane);self.assertNotIn("site:",r["pending"]["query"])
            batches.append(dict(r["pending"],reviews=[]))
        self.assertEqual(go(batches)["status"],"exhausted")
        self.assertEqual(go(batches+[batches[0]])["status"],"invalid-rounds")

def check(base,out):
    a,b=out/"f419.zip",out/"f419-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f418.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==42
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k]);m["version"]=build.VERSION;assert m==json.loads(z.read(k))
        assert build.VERSION.encode() in z.read(SKILL) and b"STAGED-DISCOVERY.md" in z.read(SKILL)
        assert z.read("LICENSE")==old["LICENSE"] and z.read("NOTICE")==old["NOTICE"]
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f419-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.19",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
