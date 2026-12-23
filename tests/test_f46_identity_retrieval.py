"""Additive route, contextual abstention, alternatives and deterministic archive."""
import json,re,posixpath,sys,unittest,zipfile
from pathlib import Path
from test_f45_state_retrieval import DATA,REFS,PAT,BEAUTY,CULTURE,MONITOR,ARCH,fixture,plan,CASES,case
from identity_retrieval import identity_plan,ROUTES,direction_review,DIMENSIONS
from build_f3 import archive,sha,SKILL
import build_f45,build_f46

def invoke(scope,role,task,state="default",device="responsive",approved=True):
    ctx,inv=fixture(scope,role,None,state,device)
    ctx["public_context_confirmed"]=approved
    inv[-1]["public_identity_task"]=task
    old=plan(ctx,inv);new=identity_plan(DATA,REFS,PAT,ctx,inv)
    assert old=={k:v for k,v in new.items() if k!="identity_retrieval"}
    return new["identity_retrieval"]["regions"][-1]

def matched():
    packs=[
      (BEAUTY,[("identity","brand-recognition"),("hero",None),("editorial",None),("input","form-entry")]),
      (CULTURE,[("identity","brand-recognition"),("hero",None),("editorial",None),("choice","single-choice")]),
      (MONITOR,[("identity","brand-recognition"),("filters",None),("metrics",None),("incident","alert-triage"),("records","service-status-list"),("detail","modal-detail")]),
      (ARCH,[("identity","brand-recognition"),("hero","practice-introduction"),("filters",None),("catalog",None),("detail","modal-detail")])]
    rows=[]
    for scope,items in packs:
        ctx,_=fixture(scope,"identity",None,"default")
        inv=[dict(id=f"section-{n}",role=role,task="Synthetic task",state="default",device="responsive",public_task_code=task,public_identity_task=task,public_state="default",public_device="responsive") for n,(role,task) in enumerate(items)]
        old=plan(ctx,inv);new=identity_plan(DATA,REFS,PAT,ctx,inv)
        assert old=={k:v for k,v in new.items() if k!="identity_retrieval"}
        for a,b,c in zip(old["contextual_maturity"]["regions"],old["state_retrieval"]["regions"],new["identity_retrieval"]["regions"]):
            rows.append(dict(scope=scope,role=a["role"],old=bool(a["targets"] or b["targets"]),new=[t["id"] for t in c["targets"]]))
    return rows
class F46(unittest.TestCase):
    def test_matched_19(self):
        rows=matched();self.assertEqual(len(rows),19)
        self.assertEqual(sum(r["old"] for r in rows),13)
        self.assertEqual(sum(bool(r["old"] or r["new"]) for r in rows),19)
        self.assertEqual(sum(bool(r["new"]) for r in rows),6)
    def test_legacy_12(self):
        for c in CASES:
            ctx,inv=case(c);old=plan(ctx,inv);new=identity_plan(DATA,REFS,PAT,ctx,inv)
            self.assertEqual(old,{k:v for k,v in new.items() if k!="identity_retrieval"})
    def test_routes(self):
        for rid,scope,role,task,*_ in ROUTES:
            for device in ("responsive","wide","narrow"):
                with self.subTest(rid=rid,device=device):
                    r=invoke(scope,role,task,device=device)
                    self.assertEqual([t["id"] for t in r["targets"]],[rid])
                    self.assertTrue(r["exact_visual_gap"] and r["interaction_gap"])
                    self.assertFalse(r["quality_verified"])
                    self.assertTrue(all(t["rights"]=="unverified" and not t["exact_visual"] for t in r["targets"]))
                    self.assertNotIn("PRIVATE",r["public_query"])
    def test_scope_counterfactuals(self):
        for rid,scope,role,task,*_ in ROUTES:
            for i in range(3):
                mismatch=list(scope);mismatch[i]="unrelated"
                self.assertFalse(invoke(mismatch,role,task)["targets"])
            for bad in ("unknown",None,["brand-recognition"]):
                self.assertFalse(invoke(scope,role,bad)["targets"])
            self.assertFalse(invoke(scope,"editorial",task)["targets"])
    def test_public_gate(self):
        for rid,scope,role,task,*_ in ROUTES:
            for kw in (dict(approved=False),dict(approved="true"),dict(state="active"),dict(device="unknown")):
                r=invoke(scope,role,task,**kw);self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
    def test_mismatch_no_egress(self):
        ctx,inv=fixture(BEAUTY,"identity",None,"default")
        inv[-1].update(public_identity_task="brand-recognition",public_device="wide")
        r=identity_plan(DATA,REFS,PAT,ctx,inv)["identity_retrieval"]["regions"][-1]
        self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
    def test_alternative_structural_and_shared_font(self):
        brief={"primary_task":"compare","content_ids":["a","b"]}
        a=dict(brief,name="A",**{x:"same" for x in DIMENSIONS},rationale="task",tradeoff="space",verification="browser")
        b=dict(a,name="B",opening_structure="list",reading_order="data first")
        self.assertFalse(direction_review(brief,[a,b],"B")["errors"])
        self.assertFalse(direction_review(brief,[a,b],"B")["quality_verified"])
        self.assertIn("cosmetic-only alternative",direction_review(brief,[a,dict(a,name="B",display_type="other")],"B")["errors"])
    def test_scope_change_and_incomplete(self):
        brief={"primary_task":"compare","content_ids":["a","b"]}
        a=dict(brief,name="A",**{x:"same" for x in DIMENSIONS},rationale="task",tradeoff="space",verification="browser")
        b=dict(a,name="B",opening_structure="list",content_ids=["a"],tradeoff="")
        self.assertIn("scope or content changed",direction_review(brief,[a,b],"A")["errors"])
        self.assertIn("missing tradeoff",direction_review(brief,[a,b],"A")["errors"])
    def test_unique_registry(self):
        self.assertEqual(len(ROUTES),len({r[0] for r in ROUTES}))
def check(base,out):
    old=build_f45.candidate_files(base.read_bytes());new=build_f46.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f46.CONTROL_SHA256
    assert set(new)==set(old)|{build_f46.NEW}
    assert {k for k,v in old.items() if new[k]!=v}==build_f46.CHANGED
    assert old["LICENSE"]==new["LICENSE"] and old["NOTICE"]==new["NOTICE"]
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f46.VERSION}
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(name),href)) in new,(name,href)
    a,b=out/"f46.zip",out/"f46-repeat.zip"
    build_f46.build(base,a);build_f46.build(base,b);assert a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==28
        assert all(z.read(k)==v for k,v in new.items()) and SKILL in z.namelist()
        assert all(not n.startswith("/") and ".." not in n.split("/") for n in z.namelist())
        assert "Copyright" in z.read("LICENSE").decode()
    try:build_f46.build(base,a);raise AssertionError("overwrite allowed")
    except FileExistsError:pass
    try:build_f46.candidate_files(base.read_bytes()+b"x");raise AssertionError("tamper accepted")
    except ValueError:pass
    (out/"f46-matched.json").write_text(json.dumps(matched(),indent=2)+"\n")
    print("PASS deterministic 28 entries, 19 section controls, unchanged license/notice",sha(a.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
