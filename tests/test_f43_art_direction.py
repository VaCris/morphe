"""Matched deterministic cue/routing tests; not independent visual generation."""
import json,sys,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"lab/chatgpt/browser-plugin-update"),str(ROOT/"atlas")]
from test_f42_context import DATA,REFS,PAT,CASES,case
from contextual_geometry import contextual_plan
from art_direction import media_plan,review_media,TARGETS,PURPOSES
import build_f43,build_f42
from build_f3 import archive,sha
def baseline(c):
    return contextual_plan(DATA,REFS,PAT,*case(c))
def build_case(s,p,i,role,purpose):
    ctx=dict(sector=s,page_type=p,intent=i,audience="public audience")
    inv=[dict(id="identity",role="identity",task="brand",state="default",device="responsive"),
         dict(id="media",role=role,task="primary task",state="default",device="responsive",media_purpose=purpose)]
    return ctx,inv
def run(ctx,inv):
    return media_plan(DATA,REFS,PAT,ctx,inv)
def declared():
    return dict(section_id="picture",purpose="product-evidence",subject="chair",focal_point="whole product",crop_wide="full",crop_narrow="full",text_relationship="side by side",asset_provenance="original lab",asset_status="original-planned",fallback="description",primary_task="compare",variant_accuracy="show only actual variant",directions=[dict(reading_order="image then specifications",media_role="primary",tradeoff="longer"),dict(reading_order="specifications then image",media_role="support",tradeoff="less immersive")])
class F43(unittest.TestCase):
    def test_legacy_12_exact(self):
        for c in CASES:
            self.assertEqual(run(*case(c)),baseline(c))
    def test_all_exact_target_routes(self):
        for s,p,i,roles,m,url,q,kind in TARGETS:
            for role in roles:
                with self.subTest(s=s,p=p,i=i,role=role):
                    ctx,inv=build_case(s,p,i,role,m)
                    result=run(ctx,inv)
                    row=result["art_direction"]["regions"][0]
                    self.assertIn(url,[t["url"] for t in row["targets"]])
                    self.assertTrue(row["visual_gap"])
                    self.assertEqual(row["exact_peer_gap"],kind!="sector_peer")
                    self.assertEqual(row["observed_evidence"],[])
                    self.assertFalse(row["quality_verified"])
                    for t in row["targets"]:
                        self.assertFalse(t["visual_evidence"])
                        self.assertFalse(t["interaction_evidence"])
                        self.assertEqual(t["reuse_rights"],"unverified")
                    self.assertEqual({k:v for k,v in result.items() if k!="art_direction"},contextual_plan(DATA,REFS,PAT,ctx,inv))
    def test_counterfactual_dimensions(self):
        s,p,i,roles,m,*_=TARGETS[0]
        for field in ("sector","page_type","intent"):
            ctx,inv=build_case(s,p,i,roles[0],m);ctx[field]="unknown"
            row=run(ctx,inv)["art_direction"]["regions"][0]
            self.assertFalse(row["targets"]);self.assertTrue(row["exact_peer_gap"])
        ctx,inv=build_case(s,p,i,roles[0],"product-evidence")
        self.assertFalse(run(ctx,inv)["art_direction"]["regions"][0]["targets"])
    def test_role_mismatch(self):
        ctx,inv=build_case("hospitality","marketing-homepage","reserve","detail","experience")
        self.assertFalse(run(ctx,inv)["art_direction"]["regions"][0]["targets"])
    def test_functional_region_rejected(self):
        for role in ("metrics","input","validation-error","navigation","store-assets"):
            ctx,inv=build_case("hospitality","marketing-homepage","reserve",role,"experience")
            with self.assertRaises(ValueError):run(ctx,inv)
    def test_unsupported_purpose(self):
        ctx,inv=build_case("hospitality","marketing-homepage","reserve","hero","automatic")
        with self.assertRaises(ValueError):run(ctx,inv)
    def test_aliases_and_independent_lanes(self):
        ctx,inv=build_case("hotelería","marketing-homepage","reservar","hero","experience")
        inv.append(dict(id="form",role="input",task="dates",state="default",device="responsive"))
        plan=run(ctx,inv)
        self.assertEqual(len(plan["art_direction"]["regions"]),1)
        self.assertTrue(plan["art_direction"]["regions"][0]["targets"])
        self.assertEqual(len(plan["rows"]),3)
    def test_purposes_differ(self):
        self.assertEqual(len(set(PURPOSES.values())),len(PURPOSES))
    def test_valid_review(self):
        r=review_media([declared()]);self.assertEqual(r["status"],"structural_checks_passed");self.assertFalse(r["quality_verified"])
    def test_required_media_fields(self):
        for k in ("subject","focal_point","crop_wide","crop_narrow","text_relationship","asset_provenance","fallback","primary_task","variant_accuracy"):
            r=declared();del r[k];self.assertEqual(review_media([r])["status"],"blocked")
    def test_rights_basis(self):
        for status in ("user-authorized","licensed-verified","downloaded"):
            r=declared();r["asset_status"]=status
            self.assertEqual(review_media([r])["status"],"blocked")
    def test_no_palette_only(self):
        r=declared();r["directions"]=[r["directions"][0],{**r["directions"][0],"tradeoff":"other color"}]
        self.assertEqual(review_media([r])["status"],"blocked")
    def test_unique(self):
        self.assertEqual(review_media([declared(),declared()])["status"],"blocked")
    def test_empty(self):
        self.assertEqual(review_media([])["status"],"blocked")
def check_archive(base,out):
    old=build_f42.candidate_files(base.read_bytes());new=build_f43.candidate_files(base.read_bytes())
    assert sha(archive(old))==build_f43.CONTROL_SHA256
    assert len(new)==25 and set(new)==set(old)|build_f43.NEW
    assert {k for k in old if old[k]!=new[k]}==build_f43.CHANGED
    assert json.loads(new["plugin.json"])=={**json.loads(old["plugin.json"]),"version":build_f43.VERSION}
    import re,posixpath
    for name in new:
        if name.endswith(".md"):
            for href in re.findall(r"\]\(([^)]+\.md)\)",new[name].decode()):
                if "://" not in href and not href.startswith("#"):assert posixpath.normpath(posixpath.join(posixpath.dirname(name),href)) in new,(name,href)
    a,b=out/"f43.zip",out/"f43-repeat.zip"
    build_f43.build(base,a);build_f43.build(base,b)
    assert a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert len(z.namelist())==len(set(z.namelist()))==25 and z.testzip() is None
        assert all(z.read(k)==v for k,v in new.items())
        assert "skills/morphe/SKILL.md" in z.namelist()
    try:build_f43.build(base,a);raise AssertionError("overwrite")
    except FileExistsError:pass
    try:build_f43.candidate_files(base.read_bytes()+b"tamper");raise AssertionError("tamper")
    except ValueError:pass
    print("PASS F4.3 immutable control, 25 files, deterministic build, links, integrity, overwrite/tamper rejection",sha(a.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)==3:check_archive(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
