"""Matched synthetic F4.4 routing and structural gates, not model outputs."""
import json,sys,unittest,zipfile,re,posixpath
from pathlib import Path
from test_f43_art_direction import DATA,REFS,PAT,CASES,case,run
from contextual_maturity import research_plan,synthesis_review,TARGETS
import build_f44,build_f43_license
from build_f3 import archive,sha,SKILL
def sample(t,role):
    s,p,i,_,_,_,_=t
    ctx=dict(sector=s,page_type=p,intent=i,audience="private audience",public_audience="general audience")
    inv=[dict(id="brand",role="identity",task="private brand",state="default",device="responsive"),
         dict(id="region",role=role,task="private task",state="private state",device="responsive",
              public_task="compare offerings",public_state="default",public_device="responsive")]
    return ctx,inv
def contract(inv):
    identity={k:"declared identity rationale" for k in ("type_roles","color_roles","geometry","spacing","component_states","media_policy","continuity")}
    sections=[]
    for i in inv:
        plan={k:"declared viewport decision" for k in ("reading_order","primary_action","focus_order","fallback","crop","focal_subject","text_safe_area")}
        sections.append(dict(section_id=i["id"],primary_task=i["task"],identity_relation="shared identity",selected_direction="image then details",rejected_direction="details then image",tradeoff="readability",verification="render and check focus",evidence=[dict(kind="gap",basis="no inspected section",limit="no visual claim")],responsive={d:dict(plan) for d in ("wide","narrow")}))
    return sections,identity
class MaturityTests(unittest.TestCase):
    def test_12_legacy_exact(self):
        for c in CASES:
            ctx,inv=case(c)
            actual=research_plan(DATA,REFS,PAT,ctx,inv)
            self.assertEqual({k:v for k,v in actual.items() if k!="contextual_maturity"},run(ctx,inv))
    def test_exact_8_routes_every_role_and_typed_status(self):
        for t in TARGETS:
            for role in t[3]:
                with self.subTest(url=t[4],role=role):
                    ctx,inv=sample(t,role)
                    result=research_plan(DATA,REFS,PAT,ctx,inv)
                    row=result["contextual_maturity"]["regions"][1]
                    self.assertEqual([x["url"] for x in row["targets"]],[t[4]])
                    self.assertEqual(row["exact_page_text"],t[5]=="page")
                    self.assertTrue(row["exact_visual_gap"] and row["interaction_gap"])
                    self.assertFalse(row["quality_verified"])
                    self.assertEqual(row["targets"][0]["rights"],"unverified")
    def test_matched_eight_contexts_preserve_control(self):
        for t in TARGETS:
            ctx,inv=sample(t,t[3][0])
            control=run(ctx,inv)
            treatment=research_plan(DATA,REFS,PAT,ctx,inv)
            self.assertEqual(control,{k:v for k,v in treatment.items() if k!="contextual_maturity"})
            row=treatment["contextual_maturity"]["regions"][1]
            self.assertTrue(row["targets"])
            self.assertTrue(row["exact_visual_gap"])
    def test_counterfactual_context_and_role(self):
        for t in TARGETS:
            for field in ("sector","page_type","intent"):
                ctx,inv=sample(t,t[3][0]);ctx[field]="unrelated"
                self.assertFalse(research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"][1]["targets"])
            ctx,inv=sample(t,"validation-error")
            self.assertFalse(research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"][1]["targets"])
    def test_public_query_no_implicit_private_fields(self):
        ctx,inv=sample(TARGETS[0],"hero")
        rows=research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"]
        self.assertIsNone(rows[0]["public_query"])
        self.assertNotIn("private",rows[1]["public_query"])
        for key in ("public_task","public_state","public_device"):
            ctx,inv=sample(TARGETS[0],"hero");del inv[1][key]
            self.assertIsNone(research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"][1]["public_query"])
        ctx,inv=sample(TARGETS[0],"hero");del ctx["public_audience"]
        self.assertIsNone(research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"][1]["public_query"])
    def test_independent_role_same_sector(self):
        ctx,inv=sample(TARGETS[2],"filters")
        inv.append(dict(inv[1],id="other",role="contact"))
        rows=research_plan(DATA,REFS,PAT,ctx,inv)["contextual_maturity"]["regions"]
        self.assertTrue(rows[1]["targets"]);self.assertFalse(rows[2]["targets"])
    def test_valid_structural_not_quality(self):
        ctx,inv=sample(TARGETS[0],"hero");inv[1]["media_purpose"]="campaign-expression"
        r=synthesis_review(inv,*contract(inv))
        self.assertEqual(r["status"],"structural_checks_passed")
        self.assertFalse(r["rendered"] or r["quality_verified"])
        self.assertEqual(r["human_review"],"pending")
    def test_contract_missing_section(self):
        _,inv=sample(TARGETS[0],"hero");regions,identity=contract(inv)
        self.assertEqual(synthesis_review(inv,regions[:1],identity)["status"],"blocked")
    def test_task_and_alternative_preservation(self):
        _,inv=sample(TARGETS[0],"hero")
        for change in (dict(primary_task="other"),dict(rejected_direction="image then details"),dict(evidence=[])):
            regions,identity=contract(inv);regions[1].update(change)
            self.assertEqual(synthesis_review(inv,regions,identity)["status"],"blocked")
    def test_responsive_media_requirements(self):
        _,inv=sample(TARGETS[0],"hero");inv[1]["media_purpose"]="campaign-expression"
        for field in ("crop","focal_subject","text_safe_area","focus_order","primary_action","fallback"):
            regions,identity=contract(inv);del regions[1]["responsive"]["narrow"][field]
            self.assertEqual(synthesis_review(inv,regions,identity)["status"],"blocked")
    def test_identity_and_typed_evidence(self):
        _,inv=sample(TARGETS[0],"hero")
        regions,identity=contract(inv);del identity["continuity"]
        self.assertEqual(synthesis_review(inv,regions,identity)["status"],"blocked")
        regions,identity=contract(inv);regions[0]["evidence"][0]["kind"]="quality_verified"
        self.assertEqual(synthesis_review(inv,regions,identity)["status"],"blocked")

def check(base,out):
    old=build_f43_license.candidate_files(base.read_bytes());new=build_f44.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f44.CONTROL_SHA256
    assert set(new)==set(old)|{build_f44.NEW}
    assert {k for k in old if old[k]!=new[k]}==build_f44.CHANGED
    assert new["LICENSE"]==old["LICENSE"] and new["NOTICE"]==old["NOTICE"]
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f44.VERSION}
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):
                    assert posixpath.normpath(posixpath.join(posixpath.dirname(name),href)) in new,(name,href)
    a,b=out/"f44.zip",out/"f44-repeat.zip"
    build_f44.build(base,a);build_f44.build(base,b)
    assert a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==26
        assert all(z.read(k)==v for k,v in new.items()) and SKILL in z.namelist()
    try:build_f44.build(base,a);raise AssertionError("overwrite allowed")
    except FileExistsError:pass
    try:build_f44.candidate_files(base.read_bytes()+b"x");raise AssertionError("tamper accepted")
    except ValueError:pass
    print("PASS F4.4 deterministic 26-path archive, original license, links and rollback",sha(a.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
