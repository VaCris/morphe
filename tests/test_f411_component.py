"""Matched controls, negative transfer and package contract."""
import json,posixpath,re,sys,unittest,zipfile
from pathlib import Path
from test_f410_adaptive import DATA,REFS,PAT,fixture,adaptive_plan,CASES
from component_discovery import component_plan,compare,preservation
from build_f3 import SKILL
import build_f411 as build
import build_f410

SCOPES=[
 ("braille","cell-reader","read-letter"),
 ("tides","tide-table","compare-heights"),
 ("handweaving","weave-draft","compare-twills"),
 ("ceramics","kiln-log","review-firing"),
 ("beekeeping","hive-log","check-colony")]
REGIONS=[("hero","default",None,"overview"),("choice","selected","single-choice","selector"),
         ("detail","open","modal-detail","summary")]

def case(scope=SCOPES[0],region=REGIONS[0],device="narrow"):
    role,state,ctrl,component=region
    task=scope[2] if role=="hero" else "choose-option" if role=="choice" else "open-summary"
    ctx,inv=fixture(scope,role,ctrl,state,device)
    ctx["approved_discovery_scope"]=list(scope)
    inv[-1].update(public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                   approved_component=component,public_component=component,
                   viewport=[390,800] if device=="narrow" else [1440,800])
    return ctx,inv

def evaluate(ctx,inv,records=()):
    actual=component_plan(DATA,REFS,PAT,ctx,inv,candidates=records)
    rows=actual.pop("component_discovery")["regions"]
    old=adaptive_plan(DATA,REFS,PAT,ctx,inv)
    before=old["adaptive_discovery"]["regions"][-1]["queries"]
    for plan in (old,actual):
        for region in plan["adaptive_discovery"]["regions"]:
            region.pop("queries")
    assert actual==old
    assert "PRIVATE" not in json.dumps(rows)
    return before,rows

def matrix():
    result=[]
    for s in SCOPES:
        for d in ("narrow","wide"):
            for region in REGIONS:
                old,new=evaluate(*case(s,region,d))
                r=new[-1]
                assert len(old)==len(r["queries"])==2 and not r["visual"]
                assert all(q.startswith(s[0]+" ") for q in r["queries"])
                assert region[-1] in r["queries"][1]
                result.append(dict(key=r["key"],before=old,after=r["queries"]))
    return result

def sample(key):
    return dict(key=key,method="viewport-inspection",first_party=True,reviewed=True,
                date="2026-12-24",url="https://fixture.example/test",note="synthetic",
                viewport=[390,800],observed_state="default",observed_component="overview",
                observation="synthetic crop",limitation="local fixture",evidence_id="fixture-one")

class ComponentTests(unittest.TestCase):
    def test_queries(self):
        rows=matrix()
        self.assertEqual(len(rows),30)
        self.assertFalse(any(r["before"][1].startswith(r["key"][0]+" ") for r in rows))
        self.assertEqual(rows[0]["after"][1],"braille overview cell reader read letter mobile limitations help")

    def test_independent(self):
        ctx,inv=case()
        inv.append(dict(inv[-1],id="two",public_component="diagram",approved_component="diagram"))
        key=evaluate(ctx,inv)[1][1]["key"]
        a=sample(key)
        rows=evaluate(ctx,inv,[a,a,dict(a,method="text")])[1]
        self.assertEqual([len(rows[1][k]) for k in ("text","visual","queries")],[1,1,0])
        self.assertFalse(rows[1]["visual"][0]["interaction_verified"])
        self.assertTrue(rows[2]["visual_gap"])
        self.assertEqual(len(rows[2]["queries"]),2)
        self.assertFalse(rows[2]["text"])

    def test_provenance(self):
        ctx,inv=case()
        key=evaluate(ctx,inv)[1][-1]["key"]
        a=sample(key)
        for k in range(8):
            changed=key.copy()
            changed[k]="unrelated"
            self.assertFalse(evaluate(ctx,inv,[dict(a,key=changed)])[1][-1]["visual"])
        for edit in [dict(observed_state="open"),dict(viewport=[320,568]),dict(viewport=[True,800]),
                     dict(observed_component="chart"),dict(method="text"),dict(first_party=False),
                     dict(reviewed=False),dict(date="invalid"),dict(url="file:///tmp/x"),
                     dict(evidence_id=""),dict(limitation=""),dict(observation=None)]:
            row=evaluate(ctx,inv,[dict(a,**edit)])[1][-1]
            self.assertTrue(row["visual_gap"])
            self.assertFalse(row["visual"])
        self.assertEqual(len(evaluate(ctx,inv,[dict(a,method="text")])[1][-1]["queries"]),1)

    def test_privacy(self):
        for edit in [dict(approved_component=None),dict(public_component="a@b"),
                     dict(public_state="open"),dict(public_device="wide"),dict(approved_discovery_facets=[])]:
            ctx,inv=case()
            inv[-1].update(edit)
            self.assertEqual(evaluate(ctx,inv)[1][-1]["status"],"withheld")
        for edit in [dict(public_context_confirmed=1),dict(approved_discovery_scope=[])]:
            ctx,inv=case()
            ctx.update(edit)
            self.assertFalse(evaluate(ctx,inv)[1][-1]["queries"])

    def test_seed_does_not_cover_component(self):
        for scope,_ in CASES:
            ctx,inv=case(scope)
            before,rows=evaluate(ctx,inv)
            self.assertFalse(before)
            self.assertEqual(len(rows[-1]["queries"]),2)

    def test_directions(self):
        a=dict(sector="sea",opening="plot",order="time first",control="tabs",detail="modal",media="line",type_pair="A")
        b=dict(sector="loom",opening="swatch",order="draft first",control="Tabs ",detail="modal",media="textile",type_pair="B")
        self.assertEqual(compare([a,b])[0]["repeated"],["control","detail"])
        self.assertFalse(compare([a,dict(b,control="toggle")]))
        self.assertFalse(compare([a,a]))
        self.assertTrue(compare([a,dict(b,opening="plot",order="time first",detail="inline")]))
        self.assertTrue(compare([a,dict(b,opening="plot",media="line",detail="inline")]))
        self.assertTrue(compare([{}])[0]["missing"])

    def test_loss(self):
        self.assertEqual(preservation(["time","height"],[["time"],["time","height"]]),[["height"],[]])

def check(base,out):
    a,b=out/"f411.zip",out/"f411-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f410.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==34
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.11"
            assert m==json.loads(z.read(k))
        assert b"COMPONENT-DISCOVERY.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert b"Both searches MUST retain the sector" in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    report=dict(paired=matrix(),external_visual_claims=0)
    (out/"f411-discovery.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS F4.11",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
