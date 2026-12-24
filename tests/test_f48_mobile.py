import json, posixpath, re, sys, unittest, zipfile
from pathlib import Path
from test_f47_visual_retrieval import DATA, REFS, PAT, fixture, visual_plan
from mobile_retrieval import MOBILE, mobile_plan, continuity
from build_f3 import sha, SKILL
import build_f47, build_f48

def probe(row, device="narrow", approved=True, change=None):
    key, scope, role, task, state = row[:5]
    ctx, inv = fixture(scope, role, None, state, device)
    ctx["public_context_confirmed"] = approved
    inv[-1].update(public_visual_task=task)
    inv[-1].update(change or {})
    old = visual_plan(DATA, REFS, PAT, ctx, inv)
    new = mobile_plan(DATA, REFS, PAT, ctx, inv)
    added = new.pop("mobile_retrieval")
    assert new == old
    return added["regions"][-1]

class Mobile(unittest.TestCase):
    def test_routes(self):
        for row in MOBILE:
            with self.subTest(key=row[0]):
                r = probe(row)
                self.assertEqual([t["id"] for t in r["targets"]], [row[0]])
                self.assertTrue(r["external_visual_gap"])
                self.assertFalse(r["quality_verified"])
                self.assertIsNone(r["public_query"])

    def test_abstain(self):
        for row in MOBILE:
            for opts in (dict(device="wide"), dict(device="responsive"), dict(approved=1),
                         dict(approved=False), dict(change={"public_state":"wrong"}),
                         dict(change={"public_device":"wide"}), dict(change={"public_visual_task":"unknown"})):
                self.assertFalse(probe(row, **opts)["targets"])
            for other in MOBILE:
                if row[1] != other[1]:
                    self.assertFalse(probe((row[0],other[1],*row[2:]))["targets"])

    def test_structure(self):
        req = dict(regions=["incident","plot"], flows=["filter","investigate"], first_view=["incident"])
        a = dict(wide=req["regions"], narrow=req["regions"], flows=req["flows"],
                 wide_visible=["incident"], narrow_visible=["incident"])
        b = dict(a, narrow=["plot","incident"], narrow_visible=["plot"])
        self.assertFalse(continuity(req,[a,b],0)["errors"])
        for pair, selected in (([a,b],1), ([a,dict(a,color="red")],0),
                               ([a,dict(b,flows=["filter"])],0), ([a,dict(b,wide=["plot"])],0),
                               ([a,b],False), ([a],0)):
            self.assertTrue(continuity(req,pair,selected)["errors"])

def check(base, out):
    one, two = out/"f48.zip", out/"f48-repeat.zip"
    old = build_f47.candidate_files(base.read_bytes())
    digest = build_f48.build(base, one)
    assert build_f48.build(base,two) == digest and one.read_bytes() == two.read_bytes()
    with zipfile.ZipFile(one) as z:
        assert z.testzip() is None and len(z.namelist()) == 31
        assert set(z.namelist()) == set(old) | {build_f48.GUIDE,build_f48.MANIFEST}
        assert {k for k in old if old[k]!=z.read(k)} == {SKILL,"README.md","SOURCE-MAP.md","plugin.json"}
        a,b = [json.loads(z.read(p)) for p in ("plugin.json",build_f48.MANIFEST)]
        assert a["version"] == b["version"] == "0.1.0-beta.3.8"
        assert b["skills"] == "./skills" and a["name"] == b["name"] == "morphe"
        assert a["extensions"]["com.openai"]["interface"] == b["interface"]
        assert a["version"] in z.read(SKILL).decode() and b"MOBILE-CONTINUITY.md" in z.read(SKILL)
        assert b"Copyright" in z.read("LICENSE")
        for path in z.namelist():
            assert not path.startswith("/") and ".." not in path.split("/")
            if path.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(path).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(path),link)) in z.namelist()
        for row in MOBILE:
            assert row[0].encode() in z.read(build_f48.GUIDE)
    results = [probe(row) for row in MOBILE]
    assert len(results)==8 and all(r["targets"] and r["external_visual_gap"] for r in results)
    (out/"f48-mobile.json").write_text(json.dumps(results,indent=2)+"\n")
    print("PASS F4.8 reproducible import", digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
