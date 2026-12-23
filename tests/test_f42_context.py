"""F4.2 advisory tests, distinct from live model and aesthetic acceptance."""
import copy,json,sys,tempfile,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"lab/chatgpt/browser-plugin-update"),str(ROOT/"atlas")]
import build_f42,build_f41
from build_f3 import archive,sha
from source_router import load_sources
from query import load_records,load_visual_records
from patterns import load_patterns
from contextual_geometry import contextual_plan,geometry_review,ranked_sources
from section_context import ROLES,EXCLUSIVE
DATA=load_sources(ROOT/"atlas/sources.jsonl")
REFS=load_records(ROOT/"atlas/references.jsonl")
VIS=load_visual_records(ROOT/"atlas/visual-observations.jsonl",REFS)
PAT=load_patterns(ROOT/"atlas/patterns.jsonl",VIS)
CASES=json.loads((ROOT/"tests/fixtures/f42-context-cases.json").read_text())
def case(c):
    name,sector,page,intent,aud,role,task=c
    context=dict(sector=sector,page_type=page,intent=intent,audience=aud)
    inv=[dict(id="identity",role="identity",task="express identity for "+task,state="default",device="responsive"),
         dict(id="task",role=role,task=task,state="selected",device="responsive")]
    return context,inv
def get(c):
    return contextual_plan(DATA,REFS,PAT,*case(c))
def region(**kw):
    return dict(id="opening",task="read proposition",reading_order="headline to action",grouping="related title and action",
        boundary="surface",boundary_reason="shared task area",shape="soft",shape_reason="consistent brand geometry",
        background="plain",background_reason="focus text",responsive="stack without overflow",
        open_alternative="open layout considered but group separates task",**kw)
def directions():
    return [dict(reading_order="headline then action",relationships="open narrative",focal_content="statement",tradeoff="less dense"),
        dict(reading_order="comparison then action",relationships="parallel records",focal_content="records",tradeoff="less narrative")]
class F42(unittest.TestCase):
    def test_all_12_contexts(self):
        for c in CASES:
            with self.subTest(case=c[0]):
                p=get(c)
                self.assertEqual(len(p["rows"]),2)
                self.assertFalse(p["quality_verified"])
                for r in p["rows"]:
                    self.assertEqual(r["coverage"],"research_pending")
                    self.assertEqual(r["observed_evidence"],[])
                    self.assertEqual(r["search_order"][0],"sector_targets_and_peer_search")
                    self.assertEqual(len({x["id"] for x in r["fallback_sources"]}),len(r["fallback_sources"]))
                    self.assertTrue(all(x["sector_coverage"]=="unverified" for x in r["fallback_sources"]))
    def test_counterfactual_sector(self):
        p=get(CASES[0]); c=CASES[0].copy();c[1]="banking"
        b=get(c)
        self.assertNotEqual(p["rows"][1]["sector_targets"],b["rows"][1]["sector_targets"])
        self.assertTrue(b["rows"][1]["sector_gap"])
    def test_sector_first_first_party(self):
        for c in CASES[:5]:
            with self.subTest(c=c[0]):
                p=get(c);self.assertTrue(p["rows"][1]["sector_targets"])
                self.assertTrue(all(not x["visual_evidence"] for x in p["rows"][1]["sector_targets"]))
    def test_same_sector_different_page_intent(self):
        p=get(CASES[0]);c=CASES[0].copy();c[2]="operations-dashboard";c[3]="monitor-health";c[5]="metrics"
        q=get(c)
        self.assertFalse(q["rows"][1]["sector_targets"])
        self.assertNotEqual(p["rows"][0]["fallback_sources"],q["rows"][0]["fallback_sources"])
    def test_identity_leads_differ_by_task(self):
        keys=[tuple(x["id"] for x in get(c)["rows"][0]["fallback_sources"]) for c in CASES[:5]]
        self.assertGreaterEqual(len(set(keys)),4)
    def test_unknown_gap(self):
        p=get(CASES[-1]);self.assertTrue(all(x["sector_gap"] for x in p["rows"]))
    def test_legacy_exact_pattern_scope(self):
        p=get(CASES[5]);self.assertFalse(p["rows"][0]["exact_pattern_candidates"])
        self.assertTrue(p["rows"][1]["exact_pattern_candidates"])
        self.assertFalse(get(CASES[-1])["rows"][1]["exact_pattern_candidates"])
    def test_exclusive_leads(self):
        for role in ROLES:
            for c in CASES:
                ctx,_=case(c)
                ids={x["id"] for x in ranked_sources(DATA,role,ctx)}
                for id,owner in EXCLUSIVE.items():
                    if role!=owner:self.assertNotIn(id,ids)
    def test_specific_role_rejection(self):
        p=get(CASES[1]);ctx,inv=case(CASES[1]);inv[1]["role"]="validation-error"
        q=contextual_plan(DATA,REFS,PAT,ctx,inv)
        self.assertTrue(p["rows"][1]["sector_targets"]);self.assertFalse(q["rows"][1]["sector_targets"])
    def test_geometry_valid(self):
        self.assertEqual(geometry_review([region()],directions())["status"],"structural_checks_passed")
        self.assertFalse(geometry_review([region()],directions())["quality_verified"])
    def test_geometry_pattern_justification(self):
        r=region();r["background"]="pattern"
        self.assertEqual(geometry_review([r],directions())["status"],"blocked")
        r["pattern_function"]="plot coordinates"
        self.assertEqual(geometry_review([r],directions())["status"],"structural_checks_passed")
    def test_geometry_no_automatic_rounding(self):
        r=region();r["shape"]="square";r["shape_reason"]="align industrial instrument"
        res=geometry_review([r],directions());self.assertEqual(res["status"],"structural_checks_passed");self.assertTrue(res["warnings"])
    def test_geometry_open_allowed(self):
        r=region();r["boundary"]="open";r.pop("open_alternative")
        self.assertEqual(geometry_review([r],directions())["status"],"structural_checks_passed")
    def test_geometry_box_alternative_required(self):
        r=region();r.pop("open_alternative")
        self.assertEqual(geometry_review([r],directions())["status"],"blocked")
    def test_geometry_same_layout_rejected(self):
        d=directions()[0];self.assertEqual(geometry_review([region()],[d,{**d,"tradeoff":"different colors"}])["status"],"blocked")
    def test_geometry_protected(self):
        r=region();r["boundary"]="protected"
        self.assertEqual(geometry_review([r],directions())["status"],"blocked")
        self.assertEqual(geometry_review([r],directions(),protected=True)["status"],"structural_checks_passed")
    def test_geometry_unique(self):
        self.assertEqual(geometry_review([region(),region()],directions())["status"],"blocked")
def archive_check(base,out):
    old=build_f41.candidate_files(base.read_bytes());new=build_f42.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f42.CONTROL_SHA256
    assert len(new)==24 and set(new)==set(old)|build_f42.NEW
    assert {k for k in old if old[k]!=new[k]}==build_f42.CHANGED
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f42.VERSION}
    from posixpath import normpath,dirname,join
    import re
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):assert normpath(join(dirname(name),href)) in new,(name,href)
    one,two=out/"f42.zip",out/"f42-repeat.zip";build_f42.build(base,one);build_f42.build(base,two)
    assert one.read_bytes()==two.read_bytes()
    with zipfile.ZipFile(one) as z:
        assert len(z.namelist())==len(set(z.namelist()))==24 and z.testzip() is None
        assert all(z.read(k)==v for k,v in new.items())
    try:build_f42.build(base,one);raise AssertionError("overwrite")
    except FileExistsError:pass
    try:build_f42.candidate_files(base.read_bytes()+b"tamper");raise AssertionError("tamper")
    except ValueError:pass
    print("PASS F4.2 immutable control, 24 files, deterministic build, links, integrity, overwrite/tamper rejection",sha(one.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:archive_check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
