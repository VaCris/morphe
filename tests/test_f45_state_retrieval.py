"""F4.5 synthetic state coverage, counterfactuals and portable archive checks."""
import json,sys,unittest,zipfile,re,posixpath
from pathlib import Path
from test_f43_art_direction import DATA,REFS,PAT,CASES,case
from contextual_maturity import research_plan
from state_retrieval import state_plan,ROUTES,MONITOR,CULTURE
from build_f3 import archive,sha,SKILL
import build_f44,build_f45

BEAUTY=("fashion-beauty","campaign-landing","discover-collection")
ARCH=("architecture","portfolio-index","browse-projects")
def fixture(scope,role,task,state,device="responsive"):
    ctx=dict(zip(("sector","page_type","intent"),scope))
    ctx.update(audience="PRIVATE-AUDIENCE",public_context_confirmed=True)
    inv=[dict(id="private-brand",role="identity",task="PRIVATE-BRAND",state="default",device=device),
         dict(id="private-section",role=role,task="PRIVATE-TASK",state=state,device=device,
              public_task_code=task,public_state=state,public_device=device)]
    return ctx,inv
def plan(ctx,inv):
    return state_plan(DATA,REFS,PAT,ctx,inv)
def result(ctx,inv):
    return plan(ctx,inv)["state_retrieval"]["regions"][-1]
def matched():
    cases=[
    (BEAUTY,[("identity",None),("hero",None),("editorial",None),("input","form-entry")]),
    (CULTURE,[("identity",None),("hero",None),("editorial",None),("choice","single-choice")]),
    (MONITOR,[("identity",None),("filters",None),("metrics",None),("incident","alert-triage"),("records",None),("detail","modal-detail")]),
    (ARCH,[("identity",None),("hero",None),("filters",None),("catalog",None),("detail","modal-detail")])]
    rows=[]
    for scope,items in cases:
        ctx,_=fixture(scope,"identity",None,"default")
        inv=[]
        for n,(role,task) in enumerate(items):
            inv.append(dict(id=f"region-{n}",role=role,task="Synthetic task",state="default",device="responsive",
                            public_task_code=task,public_state="default",public_device="responsive"))
        old=research_plan(DATA,REFS,PAT,ctx,inv)
        new=plan(ctx,inv)
        assert old=={k:v for k,v in new.items() if k!="state_retrieval"}
        for a,b in zip(old["contextual_maturity"]["regions"],new["state_retrieval"]["regions"]):
            rows.append(dict(scope=scope,role=a["role"],old_targets=len(a["targets"]),new_targets=[t["id"] for t in b["targets"]]))
    return rows
class F45(unittest.TestCase):
    def test_legacy_12_exact(self):
        for c in CASES:
            ctx,inv=case(c);a=research_plan(DATA,REFS,PAT,ctx,inv);b=plan(ctx,inv)
            self.assertEqual(a,{k:v for k,v in b.items() if k!="state_retrieval"})
    def test_matched_19_roles(self):
        rows=matched()
        self.assertEqual(len(rows),19)
        self.assertEqual(sum(bool(r["old_targets"]) for r in rows),8)
        self.assertEqual(sum(bool(r["old_targets"] or r["new_targets"]) for r in rows),13)
        self.assertEqual(sum(bool(r["new_targets"]) for r in rows),5)
    def test_all_routes_each_state_and_device(self):
        for rid,scope,role,task,states,kind,*_ in ROUTES:
            for state in states:
                for device in ("responsive","wide","narrow"):
                    with self.subTest(rid=rid,state=state,device=device):
                        r=result(*fixture(scope or BEAUTY,role,task,state,device))
                        self.assertIn(rid,[x["id"] for x in r["targets"]])
                        self.assertTrue(r["exact_visual_gap"] and r["interaction_gap"])
                        self.assertFalse(r["quality_verified"])
                        self.assertEqual(r["sector_context_gap"],scope is None)
                        self.assertEqual(len(r["targets"]),len({t["id"] for t in r["targets"]}))
                        self.assertTrue(all(not t["visual_verified"] and not t["interaction_verified"] and t["rights"]=="unverified" for t in r["targets"]))
    def test_state_and_task_counterfactuals(self):
        for rid,scope,role,task,states,*_ in ROUTES:
            for wrong_state in ("unknown","not-applicable"):
                self.assertFalse(result(*fixture(scope or BEAUTY,role,task,wrong_state))["targets"])
            self.assertFalse(result(*fixture(scope or BEAUTY,role,"wrong-task",states[0]))["targets"])
            self.assertFalse(result(*fixture(scope or BEAUTY,"hero",task,states[0]))["targets"])
    def test_sector_counterfactuals(self):
        for rid,scope,role,task,states,*_ in ROUTES:
            if scope:
                for i in range(3):
                    other=list(scope);other[i]="unrelated"
                    self.assertFalse(result(*fixture(other,role,task,states[0]))["targets"])
    def test_state_disambiguation(self):
        for state,expected in [("default","ST-05"),("editing","ST-05"),("invalid","ST-06"),("success","ST-06")]:
            r=result(*fixture(BEAUTY,"input","form-entry",state))
            self.assertEqual([t["id"] for t in r["targets"]],[expected])
        self.assertFalse(result(*fixture(CULTURE,"choice","visit-information","selected"))["targets"])
        self.assertFalse(result(*fixture(ARCH,"detail","ordinary-detail","open"))["targets"])
        self.assertFalse(result(*fixture(MONITOR,"records","service-filter","filtered"))["targets"])
    def test_approval_required_and_mismatches(self):
        for key,value in [("public_context_confirmed",False),("public_context_confirmed","yes")]:
            ctx,inv=fixture(MONITOR,"incident","alert-triage","active");ctx[key]=value
            r=result(ctx,inv);self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
        for key,value in [("public_state","default"),("public_device","wide"),("public_task_code",None),("public_task_code",["alert-triage"])]:
            ctx,inv=fixture(MONITOR,"incident","alert-triage","active");inv[-1][key]=value
            r=result(ctx,inv);self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
    def test_query_fixed_public_taxonomy(self):
        ctx,inv=fixture(BEAUTY,"input","form-entry","invalid")
        inv[-1]["public_task"]="PRIVATE-LEAK";ctx["public_audience"]="PRIVATE-LEAK"
        r=result(ctx,inv)
        self.assertEqual(r["public_query"],"fashion-beauty campaign-landing discover-collection input form-entry invalid responsive")
        self.assertNotIn("PRIVATE",r["public_query"])
        ctx["sector"]="PRIVATE-CLIENT"
        r=result(ctx,inv);self.assertIsNone(r["public_query"]);self.assertTrue(r["targets"]);self.assertTrue(r["sector_context_gap"])
    def test_unknown_device_and_cross_section(self):
        ctx,inv=fixture(BEAUTY,"input","form-entry","invalid","unknown")
        self.assertFalse(result(ctx,inv)["targets"])
        ctx,inv=fixture(BEAUTY,"input","form-entry","invalid")
        inv.append(dict(inv[-1],id="other",state="success"))
        rows=plan(ctx,inv)["state_retrieval"]["regions"]
        self.assertEqual([t["id"] for t in rows[1]["targets"]],["ST-06"])
        self.assertFalse(rows[2]["targets"])
    def test_registry_unique(self):
        self.assertEqual(len(ROUTES),len({r[0] for r in ROUTES}))
        self.assertTrue(all(url.startswith("https://") for *_,url,note in ROUTES))

def check(base,out):
    old=build_f44.candidate_files(base.read_bytes());new=build_f45.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f45.CONTROL_SHA256
    assert set(new)==set(old)|{build_f45.NEW}
    assert {k for k in old if old[k]!=new[k]}==build_f45.CHANGED
    assert new["LICENSE"]==old["LICENSE"] and new["NOTICE"]==old["NOTICE"]
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f45.VERSION}
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(name),href)) in new,(name,href)
    a,b=out/"f45.zip",out/"f45-repeat.zip"
    build_f45.build(base,a);build_f45.build(base,b)
    assert a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==27
        assert all(z.read(k)==v for k,v in new.items()) and SKILL in z.namelist()
        assert all(not n.startswith("/") and ".." not in n.split("/") for n in z.namelist())
        assert "Copyright" in z.read("LICENSE").decode()
    try:build_f45.build(base,a);raise AssertionError("overwrite allowed")
    except FileExistsError:pass
    try:build_f45.candidate_files(base.read_bytes()+b"x");raise AssertionError("tamper accepted")
    except ValueError:pass
    (out/"f45-matched.json").write_text(json.dumps(matched(),indent=2)+"\n")
    print("PASS F4.5 deterministic 27-path archive, unchanged license/notice, 19 section controls",sha(a.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
