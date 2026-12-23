"""F4.1 deterministic research and declared-design gates; not model evaluation."""
import copy
import hashlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "lab/chatgpt/browser-plugin-update"), str(ROOT / "atlas")]
import build_f41
import build_f3
from source_router import load_sources, route
from section_context import ROLES, EXCLUSIVE, plan, role_leads, validate_rules
from f41_preflight import review

DATA = load_sources(ROOT / "atlas/sources.jsonl")
CASES = json.loads((ROOT / "tests/fixtures/f41-section-cases.json").read_text())
def inventory(case):
    return [dict(id=i,role=r,task=t,state=s,device="responsive") for i,r,t,s in case["regions"]]
def design_for(p):
    return {
        "identity": {k:"Contextual design decision for the synthetic task" for k in
                     ("positioning","audience","concept","composition","color_roles","typography_roles","media_strategy")},
        "sections":[dict(id=r["id"],decision="Proposed behavior",reason="Supports the task",verification="Inspect actual UI",
                         evidence_status="original_hypothesis",observations=[]) for r in p["rows"]],
        "typography":{"role":"headings","candidates":[
            dict(family="A",reason="Measured compactness",license_status="local_only",fallback="serif"),
            dict(family="B",reason="Editorial proposition",license_status="unknown",fallback="sans-serif")],
            "selected":dict(family="A",reason="Retained for the brief"),"render_checks":[]},
        "directions":[dict(id="A",reading_path="overview then action",focal_content="task",relations="persistent navigation",tradeoff="less atmosphere"),
                      dict(id="B",reading_path="story then action",focal_content="media",relations="adjacent narrative",tradeoff="less dense")],
        "selected_direction":"A","selection_reason":"Task priority"
    }

class SectionTests(unittest.TestCase):
    def test_registry_validation(self):
        validate_rules(DATA)
        self.assertEqual(len(DATA),59)
        self.assertEqual(len(ROLES),22)

    def test_case_coverage_and_status(self):
        for c in CASES:
            with self.subTest(case=c["name"]):
                p=plan(DATA,c["context"],inventory(c))
                self.assertEqual(len(p["rows"]),len(inventory(c)))
                self.assertEqual(p["status"],"research_pending")
                self.assertFalse(p["quality_verified"])
                for r in p["rows"]:
                    self.assertEqual(r["coverage"],"research_pending")
                    self.assertFalse(r["observed_evidence"])
                    self.assertEqual(len(r["leads"]),len({x["id"] for x in r["leads"]}))
                    self.assertLessEqual(len(r["leads"]),4)
                    self.assertTrue(all(x["status"]=="discovery_lead" and x["sector_coverage"]=="unverified" for x in r["leads"]))

    def test_context_counterfactual(self):
        for c in CASES:
            a=plan(DATA,c["context"],inventory(c))
            for field, value in (("sector",c["swap"]),("page_type","different-page"),("intent","different-intent")):
                b=plan(DATA,{**c["context"],field:value},inventory(c))
                with self.subTest(case=c["name"],field=field):
                    self.assertTrue(all(x["sector_peer_query"]!=y["sector_peer_query"] for x,y in zip(a["rows"],b["rows"])))
                    self.assertEqual(len(a["rows"]),len(b["rows"]))
                    # No invented claim of sector specificity just to force new IDs.
                    self.assertTrue(all(x["coverage"]=="research_pending" for x in b["rows"]))
    def test_task_and_state_counterfactual(self):
        c=CASES[2]; a=inventory(c); b=copy.deepcopy(a); b[2]["state"]="invalid"; b[2]["task"]="correct invalid data"
        x,y=plan(DATA,c["context"],a),plan(DATA,c["context"],b)
        self.assertNotEqual(x["rows"][2]["functional_query"],y["rows"][2]["functional_query"])
        self.assertEqual(x["rows"][1],y["rows"][1])
    def test_distinct_role_queues(self):
        self.assertNotEqual(role_leads(DATA,"identity"),role_leads(DATA,"metrics"))
        self.assertNotEqual(role_leads(DATA,"navigation"),role_leads(DATA,"input"))
        self.assertNotEqual(role_leads(DATA,"records"),role_leads(DATA,"not-found"))
    def test_exclusive_sources(self):
        for role in ROLES:
            ids={r["id"] for r in role_leads(DATA,role,limit=6)}
            for source, owner in EXCLUSIVE.items():
                if role != owner:self.assertNotIn(source,ids)
        self.assertIn("SRC-023",{x["id"] for x in role_leads(DATA,"not-found")})
        self.assertIn("SRC-047",{x["id"] for x in role_leads(DATA,"store-assets")})
    def test_broad_topic_does_not_override_role(self):
        self.assertEqual(role_leads(DATA,"input"),role_leads(DATA,"input",["dark-mode","hero","fonts"]))
    def test_unknown_role_explicit_gap(self):
        c=CASES[0]; inv=inventory(c)+[dict(id="odd",role="specific-new",task="evaluate",state="default",device="wide")]
        with self.assertRaises(ValueError):plan(DATA,c["context"],inv)
        inv[-1]["research_question"]="custom task pattern"
        row=plan(DATA,c["context"],inv)["rows"][-1]
        self.assertEqual(row["leads"],[]);self.assertIn("custom task pattern",row["sector_peer_query"])
    def test_unknown_context_no_fabrication(self):
        c=CASES[0]; p=plan(DATA,{**c["context"],"sector":"unclassified industry"},inventory(c))
        self.assertIn("unclassified industry",p["rows"][0]["sector_peer_query"])
        self.assertEqual(p["rows"][0]["coverage"],"research_pending")
    def test_duplicate_and_missing_inventory(self):
        c=CASES[0]; inv=inventory(c)
        with self.assertRaises(ValueError):plan(DATA,c["context"],inv[1:])
        with self.assertRaises(ValueError):plan(DATA,c["context"],inv+[inv[0]])
    def test_guide_generated_role_parity(self):
        md=build_f41.section_guide(DATA)
        rows=md.split("## Role lookup (generated)\n",1)[1].split("\n## ",1)[0].splitlines()
        found={x.strip("|").strip().split(" | ")[0]:x.strip("|").strip().split(" | ")[-1].split(", ") for x in rows[2:] if x.startswith("| ")}
        self.assertEqual(set(found),set(ROLES))
        for k,v in found.items():self.assertEqual(v,[x["id"] for x in role_leads(DATA,k)])
    def test_legacy_queue_unchanged(self):
        d=route(DATA,"hospitality","onboarding","prototipado de apps",("forms",),("app-prototyping",),("ux-product",))
        self.assertEqual(d["research_queue"]["recommended_ids"][0],"SRC-059")
        self.assertEqual(d["source_count"],59)

class PreflightTests(unittest.TestCase):
    def setUp(self):
        c=CASES[2]; self.plan=plan(DATA,c["context"],inventory(c))
        self.design=design_for(self.plan)
    def test_pending_hypotheses_not_quality(self):
        d=review(self.plan,self.design)
        self.assertEqual(d["status"],"structural_checks_passed")
        self.assertFalse(d["quality_verified"]);self.assertEqual(d["human_review"],"pending")
        self.assertTrue(d["warnings"])
    def test_incomplete_section(self):
        self.design["sections"].pop()
        self.assertEqual(review(self.plan,self.design)["status"],"blocked")
    def test_src_not_observed_section(self):
        d=self.design["sections"][0];d["evidence_status"]="observed_section"
        d["observations"]=[dict(id="SRC-003",kind="visual",section_id=d["id"],url="https://example.com",observation="example",principle="example",adaptation="example",limit="example")]
        self.assertIn(f"{d['id']}: discovery lead is not observation",review(self.plan,self.design)["errors"])
    def test_cross_section_and_text_not_visual(self):
        d=self.design["sections"][0];d["evidence_status"]="observed_section"
        d["observations"]=[dict(id="local",kind="text",section_id="other",url="https://example.com",observation="example",principle="example",adaptation="example",limit="example")]
        e=review(self.plan,self.design)["errors"]
        self.assertIn(f"{d['id']}: cross-section observation",e)
        self.assertIn(f"{d['id']}: text is not visual observation",e)
    def test_unsupported_observation(self):
        self.design["sections"][0]["observations"]=[{}]
        self.assertEqual(review(self.plan,self.design)["status"],"blocked")
    def test_generic_requires_rationale(self):
        d=self.design["typography"];d["candidates"][0]["family"]="system-ui";d["selected"]["family"]="system-ui"
        self.assertEqual(review(self.plan,self.design)["status"],"blocked")
        d["selected"]["platform_reason"]="Native controls in a protected platform"
        self.assertEqual(review(self.plan,self.design)["status"],"structural_checks_passed")
    def test_protected_family_allowed(self):
        d=self.design["typography"];d["protected_family"]="A"
        d["candidates"]=[dict(d["candidates"][0],treatment="condensed hierarchy"),dict(d["candidates"][0],treatment="normal hierarchy")]
        self.assertEqual(review(self.plan,self.design)["status"],"structural_checks_passed")
    def test_font_distribution_license(self):
        self.design["typography"]["selected"]["distributed"]=True
        self.assertIn("type: distribution license not verified",review(self.plan,self.design)["errors"])
    def test_font_fallback_and_viewports(self):
        d=self.design["typography"]
        d["render_checks"]=[dict(width=w,actual_family="B",glyphs_checked=True,overflow=False) for w in [320,390,768,1440]]
        self.assertIn("type: undeclared fallback",review(self.plan,self.design)["errors"])
        d["selected"]["allowed_fallback"]="B"
        for v in d["render_checks"]:v["fallback_reason"]="Tested declared fallback"
        self.assertEqual(review(self.plan,self.design)["status"],"structural_checks_passed")
        self.assertFalse(review(self.plan,self.design)["quality_verified"])
        d["render_checks"].pop();self.assertIn("type: missing viewport",review(self.plan,self.design)["errors"])
    def test_repeat_without_reason_and_justified(self):
        self.design["directions"][1]=dict(self.design["directions"][0],id="B")
        self.assertEqual(review(self.plan,self.design)["status"],"blocked")
        self.design["repetition_reason"]="Protected operational ordering"
        self.assertEqual(review(self.plan,self.design)["status"],"structural_checks_passed")
    def test_no_auto_approval_even_declared_render(self):
        self.assertFalse(review(self.plan,self.design)["quality_verified"])

def archive_check(base, out):
    """CI entrypoint: compare the complete original control and new installable archive."""
    base_bytes=base.read_bytes()
    old=build_f3.candidate_files(base_bytes)
    new=build_f41.candidate_files(base_bytes)
    assert build_f3.sha(build_f3.archive(old))==build_f41.CONTROL_SHA256
    assert set(old)<=set(new) and set(new)-set(old)==build_f41.NEW
    assert {n for n in old if old[n]!=new[n]}==build_f41.CHANGED
    assert len(new)==22
    assert json.loads(new["plugin.json"]) == {**json.loads(old["plugin.json"]),"version":build_f41.VERSION}
    assert "skills/morphe/SKILL.md" in new
    assert set(n.rsplit("/",1)[-1] for n in build_f41.NEW)<=set(re.findall(r"references/([A-Z0-9-]+\.md)",new["skills/morphe/SKILL.md"].decode()))
    for name in new:
        if name.endswith(".md"):
            from posixpath import normpath, dirname, join
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):
                    assert normpath(join(dirname(name),href)) in new, (name,href)
    manifest=json.loads(new["plugin.json"])["extensions"]["com.openai"]["interface"]
    for key in ("composerIcon","composerIconDark","logo","logoDark"):
        assert manifest[key].removeprefix("./") in new
    assert not any(n.endswith((".py",".js",".mjs",".cjs",".sh",".exe",".woff",".woff2")) for n in new)
    one,two=out/"f41.zip",out/"f41-repeat.zip"
    build_f41.build(base,one);build_f41.build(base,two)
    assert one.read_bytes()==two.read_bytes()
    with zipfile.ZipFile(one) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==22
        assert all(z.read(n)==new[n] for n in new)
    try:build_f41.build(base,one);raise AssertionError("overwrote archive")
    except FileExistsError:pass
    try:build_f41.candidate_files(base_bytes+b"tamper");raise AssertionError("accepted changed baseline")
    except ValueError:pass
    print("PASS F4.1 immutable baseline, 22 paths, plugin identity, all links, CRC, deterministic ZIP and overwrite/tamper rejection")
    print("SHA256",hashlib.sha256(one.read_bytes()).hexdigest())

if __name__=="__main__":
    if len(sys.argv)==3:archive_check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
