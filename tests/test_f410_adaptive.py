"""Paired regressions and two domains deliberately excluded from the plugin."""
import json,sys,unittest,zipfile,posixpath,re
from pathlib import Path
from test_f49_primary import DATA,REFS,PAT,fixture,ROUTES,primary_plan
from adaptive_discovery import adaptive_plan,diversity,SEEDS
from build_f3 import SKILL
import build_f410 as build
import build_f49

CASES=[
 (("astronomy","lunar-atlas","explore-phases"),"choose-phase"),
 (("bike-sharing","station-finder","find-bike"),"select-station"),
 (("textile-printing","pattern-preview","configure-print"),"select-repeat"),
 (("birding","field-log","record-sighting"),"select-species")]
UNSEEN=[
 (("rail","departures-board","track-train"),"https://www.nationalrail.co.uk/help-and-assistance/how-to-use-live-departures-and-arrivals/",
 "Origin and destination constrain the relevant services."),
 (("libraries","library-catalog","find-book"),"https://catalog.loc.gov/",
 "Catalog search provides access to Library of Congress records.")]

def run_case(scope,role,task,state,device="narrow",code=None,candidates=(),approval=True,opt=True,changes=None):
    ctx,inv=fixture(scope,role,code,state,device)
    ctx["public_context_confirmed"]=approval
    if opt:
        ctx["approved_discovery_scope"]=list(scope)
        inv[-1]["approved_discovery_facets"]=[role,task,state,device]
    inv[-1].update(public_visual_task=task)
    inv[-1].update(changes or {})
    old=primary_plan(DATA,REFS,PAT,ctx,inv)
    new=adaptive_plan(DATA,REFS,PAT,ctx,inv,candidates=candidates)
    delta=new.pop("adaptive_discovery")
    assert old==new
    assert "PRIVATE" not in json.dumps(delta)
    return delta["regions"][-1],old

def paired():
    rows=[]
    for scope,choice in CASES:
        for device in ("wide","narrow"):
            for role,state,code,task in (("hero","default",None,scope[2]),("choice","selected","single-choice",choice),("detail","open","modal-detail","open-summary")):
                r,old=run_case(scope,role,task,state,device,code,opt=False)
                before=[t["id"] for k in ("state_retrieval","identity_retrieval","visual_retrieval","mobile_retrieval","contextual_maturity","primary_research") for t in old[k]["regions"][-1]["targets"]]
                rows.append(dict(scope=scope,role=role,state=state,device=device,before=before,
                                 added=[t["id"] for t in r["targets"]],visual_gap=r["external_visual_gap"]))
    return rows

def holdout(scope,url,note):
    facets=("hero",scope[-1],"default","narrow")
    record=dict(key=list(scope+facets),url=url,note=note,reviewed=True,first_party=True,date="2026-12-24")
    args=scope,*facets
    plan,_=run_case(*args)
    result,_=run_case(*args,candidates=[record,record])
    return args,record,plan,result

class TestAdaptive(unittest.TestCase):
    def test_pairs(self):
        rows=paired()
        self.assertEqual(len(rows),24)
        self.assertEqual(sum(bool(r["before"]) for r in rows),16)
        self.assertEqual(sum(bool(r["added"]) for r in rows),16)
        self.assertEqual(sum(bool(r["before"] or r["added"]) for r in rows),24)
        self.assertTrue(all(r["visual_gap"] for r in rows))
        for r in rows:
            self.assertEqual(bool(r["added"]),r["role"]!="detail")

    def test_generalization(self):
        for case in UNSEEN:
            args,record,plan,result=holdout(*case)
            self.assertEqual(plan["status"],"unmapped")
            self.assertEqual(len(plan["queries"]),2)
            self.assertFalse(plan["targets"])
            self.assertEqual(len(result["targets"]),1)
            self.assertTrue(result["external_visual_gap"])
            self.assertFalse(result["queries"])
            for edit in (dict(reviewed=False),dict(first_party=1),dict(key=[]),dict(date="bad"),
                         dict(url="file:///bad"),dict(url="https://invalid.example/?private=1"),
                         dict(key=record["key"][:-1]+["wide"])):
                self.assertFalse(run_case(*args,candidates=[dict(record,**edit)])[0]["targets"])
            for opts in (dict(approval=False),dict(approval=1),dict(opt=False),
                         dict(changes={"public_device":"wide"}),dict(changes={"public_state":"open"}),
                         dict(changes={"approved_discovery_facets":[]})):
                r,_=run_case(*args,candidates=[record],**opts)
                self.assertFalse(r["targets"] or r["queries"])

    def test_public_language(self):
        for scope,_,_ in UNSEEN:
            mobile=run_case(scope,"hero",scope[2],"default")[0]["queries"]
            wide=run_case(scope,"hero",scope[2],"default","wide")[0]["queries"]
            self.assertEqual(mobile[0],wide[0])
            self.assertIn("mobile limitations",mobile[1])
            self.assertIn("desktop limitations",wide[1])
            for q in mobile+wide:
                self.assertFalse(set(q.split()) & {"hero","narrow","wide","default"})
                self.assertEqual(len(q.split()),len(set(q.split())))
            detail=run_case(scope,"detail","open-summary","open","narrow","modal-detail")[0]
            self.assertIn("details mobile close",detail["queries"][1])
            self.assertFalse(detail["targets"])

    def test_existing(self):
        for _,scope,role,task,state,*_ in ROUTES:
            r,_=run_case(scope,role,task,state)
            self.assertEqual(r["status"],"existing-primary")
            self.assertFalse(r["queries"] or r["targets"])

    def test_miss(self):
        for scope,choice in CASES:
            for role,task,state in (("hero",choice,"default"),("choice",choice,"open"),
                                    ("choice",choice,"selected")):
                r,_=run_case(scope,role,task,state,approval=state!="selected")
                self.assertFalse(r["targets"])
            self.assertFalse(run_case(scope,"choice",choice,"selected",changes={"public_state":"open"})[0]["targets"])
            self.assertFalse(run_case(scope,"hero","bad@domain","default")[0]["queries"])

    def test_style(self):
        a=dict(opening="map",order="map then list",display="Serif",body="Sans")
        b=dict(opening="ledger",order="counter then list",display="Grotesk",body="Sans")
        self.assertFalse(diversity([a,b]))
        self.assertEqual(len(diversity([a,dict(a,color="blue",display="serif")])),2)

def check(base,out):
    a,b=out/"f410.zip",out/"f410-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f49.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==33
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.10"
            assert m==json.loads(z.read(k))
        assert b"ADAPTIVE-DISCOVERY.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        for seed in SEEDS:assert seed[3].encode() in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    report=dict(paired=paired(),holdout=[holdout(*c)[2:] for c in UNSEEN])
    (out/"f410-discovery.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS F4.10",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
