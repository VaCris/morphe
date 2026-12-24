"""F4.7 paired routing and deterministic archive integrity."""
import json,re,posixpath,unittest,sys,zipfile
from pathlib import Path
from test_f46_identity_retrieval import DATA,REFS,PAT,ARCH,MONITOR,fixture,CASES,case
from identity_retrieval import identity_plan
from visual_retrieval import visual_plan,ROUTES,GASTRO,FURNITURE,component_review
import build_f46,build_f47
from build_f3 import archive,sha,SKILL

def invoke(scope,role,task,state,device="wide",approved=True):
    ctx,inv=fixture(scope,role,None,state,device)
    ctx["public_context_confirmed"]=approved
    inv[-1]["public_visual_task"]=task
    old=identity_plan(DATA,REFS,PAT,ctx,inv);new=visual_plan(DATA,REFS,PAT,ctx,inv)
    assert old=={k:v for k,v in new.items() if k!="visual_retrieval"}
    return new["visual_retrieval"]["regions"][-1]

def matched():
    packs=[
      (ARCH,[("identity","brand-recognition","default",None),("hero","practice-introduction","default",None),("filters",None,"default",None),("catalog",None,"default",None),("detail","modal-detail","open",None)]),
      (MONITOR,[("identity","brand-recognition","default",None),("metrics",None,"default",None),("filters",None,"default",None),("incident","alert-triage","active",None),("records","service-status-list","default",None),("detail","modal-detail","open",None)]),
      (GASTRO,[("identity","brand-recognition","default","brand-recognition"),("hero",None,"default","reservation-introduction"),("editorial",None,"default",None),("detail",None,"default",None),("choice","single-choice","selected",None),("input","form-entry","invalid",None)]),
      (FURNITURE,[("identity","brand-recognition","default","brand-recognition"),("hero",None,"default","product-introduction"),("detail",None,"default",None),("catalog",None,"default",None),("choice","single-choice","selected","finish-selection")])]
    rows=[]
    for scope,items in packs:
        ctx,_=fixture(scope,"identity",None,"default","wide")
        inv=[dict(id=f"section-{n}",role=r,task="Synthetic task",state=s,device="wide",public_task_code=t,public_identity_task=t,public_visual_task=v,public_state=s,public_device="wide") for n,(r,t,s,v) in enumerate(items)]
        old=identity_plan(DATA,REFS,PAT,ctx,inv);new=visual_plan(DATA,REFS,PAT,ctx,inv)
        assert old=={k:v for k,v in new.items() if k!="visual_retrieval"}
        for a,b,c,d in zip(old["contextual_maturity"]["regions"],old["state_retrieval"]["regions"],old["identity_retrieval"]["regions"],new["visual_retrieval"]["regions"]):
            rows.append(dict(scope=scope,role=a["role"],old=bool(a["targets"] or b["targets"] or c["targets"]),new=[t["id"] for t in d["targets"]],exact_visual_gap=d["exact_visual_gap"]))
    return rows
class F47(unittest.TestCase):
    def test_matched_22(self):
        rows=matched();self.assertEqual(len(rows),22)
        self.assertEqual(sum(r["old"] for r in rows),18)
        self.assertEqual(sum(bool(r["old"] or r["new"]) for r in rows),22)
        self.assertEqual(sum(not r["exact_visual_gap"] for r in rows),4)
    def test_legacy_12(self):
        for c in CASES:
            ctx,inv=case(c);old=identity_plan(DATA,REFS,PAT,ctx,inv)
            self.assertEqual(old,{k:v for k,v in visual_plan(DATA,REFS,PAT,ctx,inv).items() if k!="visual_retrieval"})
    def test_routes_and_viewports(self):
        for rid,scope,role,task,state,*_ in ROUTES:
            for device in ("wide","narrow","responsive"):
                with self.subTest(rid=rid,device=device):
                    r=invoke(scope or GASTRO,role,task,state,device);t=next(t for t in r["targets"] if t["id"]==rid)
                    self.assertEqual(t["viewport_match"],device=="wide")
                    self.assertEqual(r["requested_viewport_gap"],device!="wide")
                    self.assertEqual(r["exact_visual_gap"],not (t["exact_sector_peer"] and device=="wide"))
                    self.assertTrue(t["visual_observed"] and r["interaction_gap"])
                    self.assertFalse(t["quality_verified"] or t["interaction_verified"])
                    self.assertEqual(t["rights"],"unverified")
    def test_scope_role_task_state_abstention(self):
        for rid,scope,role,task,state,*_ in ROUTES:
            if scope:
                for i in range(3):
                    other=list(scope);other[i]="unrelated"
                    self.assertNotIn(rid,[t["id"] for t in invoke(other,role,task,state)["targets"]])
            for bad in (None,["unknown"],"unknown"):
                self.assertFalse(invoke(scope or GASTRO,role,bad,state)["targets"])
            self.assertFalse(invoke(scope or GASTRO,"editorial",task,state)["targets"])
            self.assertFalse(invoke(scope or GASTRO,role,task,"unknown")["targets"])
    def test_public_gate(self):
        for rid,scope,role,task,state,*_ in ROUTES:
            for val in (False,"true",None,1):
                r=invoke(scope or GASTRO,role,task,state,approved=val)
                self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
            ctx,inv=fixture(scope or GASTRO,role,None,state,"wide")
            inv[-1].update(public_visual_task=task,public_device="narrow")
            r=visual_plan(DATA,REFS,PAT,ctx,inv)["visual_retrieval"]["regions"][-1]
            self.assertFalse(r["targets"]);self.assertIsNone(r["public_query"])
    def test_unknown_sector_local_demo(self):
        r=invoke(("PRIVATE-BRAND","unknown","unknown"),"choice","select-option","open")
        self.assertEqual([t["id"] for t in r["targets"]],["VR-06"])
        self.assertTrue(r["sector_context_gap"] and r["exact_visual_gap"]);self.assertIsNone(r["public_query"])
    def test_private_task_not_exposed(self):
        ctx,inv=fixture(GASTRO,"hero",None,"default","wide");inv[-1]["public_visual_task"]="reservation-introduction"
        r=visual_plan(DATA,REFS,PAT,ctx,inv)["visual_retrieval"]["regions"][-1]
        self.assertNotIn("PRIVATE",r["public_query"])
        self.assertEqual(r["public_query"],"gastronomy reservation-page reserve hero reservation-introduction default wide")
    def test_demos_not_sector_peers(self):
        for role,task,state in [("filters","select-option","open"),("filters","select-option","selected"),("input","date-selection","open")]:
            r=invoke(MONITOR,role,task,state);self.assertTrue(r["targets"] and r["exact_visual_gap"] and r["sector_context_gap"])
    def test_component_contract(self):
        fields=("purpose","selection_semantics","closed_surface","open_surface","typography","focus","keyboard","disabled_or_unavailable","validation","commit_and_cancel","narrow_layout","native_fallback","verification")
        spec={k:"declared" for k in fields};self.assertEqual(component_review(spec)["status"],"structural_checks_passed")
        self.assertFalse(component_review(spec)["quality_verified"])
        for k in fields:self.assertEqual(component_review({**spec,k:" "})["errors"],[k])
    def test_unique_registry(self):
        self.assertEqual(len(ROUTES),len({r[0] for r in ROUTES}))
def check(base,out):
    old=build_f46.candidate_files(base.read_bytes());new=build_f47.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f47.CONTROL_SHA256
    assert set(new)==set(old)|{build_f47.NEW}
    assert {k for k,v in old.items() if new[k]!=v}==build_f47.CHANGED
    assert old["LICENSE"]==new["LICENSE"] and old["NOTICE"]==new["NOTICE"]
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f47.VERSION}
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(name),href)) in new,(name,href)
    a,b=out/"f47.zip",out/"f47-repeat.zip"
    build_f47.build(base,a);build_f47.build(base,b);assert a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==29
        assert all(z.read(k)==v for k,v in new.items()) and SKILL in z.namelist()
        assert "Copyright" in z.read("LICENSE").decode()
        assert all(not n.startswith("/") and ".." not in n.split("/") for n in z.namelist())
    try:build_f47.build(base,a);raise AssertionError("overwrite allowed")
    except FileExistsError:pass
    try:build_f47.candidate_files(base.read_bytes()+b"x");raise AssertionError("tamper accepted")
    except ValueError:pass
    rows=matched();assert len(rows)==22 and sum(r["old"] for r in rows)==18
    assert sum(bool(r["old"] or r["new"]) for r in rows)==22
    (out/"f47-matched.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS deterministic 29 entries, 22 matched regions, unchanged license/notice",sha(a.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
