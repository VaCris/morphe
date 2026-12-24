import json,sys,zipfile,unittest,posixpath,re
from pathlib import Path
from test_f47_visual_retrieval import DATA,REFS,PAT,fixture
from mobile_retrieval import mobile_plan
from primary_research import primary_plan,ROUTES,CHECKS
from build_f3 import SKILL
import build_f48,build_f49

def probe(row,device="narrow",approved=True,**changes):
    key,scope,role,task,state=row[:5]
    ctx,inv=fixture(scope,role,None,state,device)
    ctx["public_context_confirmed"]=approved
    inv[-1].update(public_visual_task=task)
    inv[-1].update(changes)
    previous=mobile_plan(DATA,REFS,PAT,ctx,inv)
    new=primary_plan(DATA,REFS,PAT,ctx,inv)
    hit=new.pop("primary_research")["regions"][-1]
    assert new==previous
    return hit

class Primary(unittest.TestCase):
    def test_primary(self):
        self.assertEqual(len({r[6] for r in ROUTES}),7)
        self.assertEqual(len(CHECKS),3)
        for row in ROUTES:
            for device in ("narrow","responsive","wide"):
                r=probe(row,device)
                self.assertEqual([x["id"] for x in r["targets"]],[row[0]])
                self.assertFalse(r["targets"][0]["visual_observed"])
                self.assertFalse(r["targets"][0]["interaction_verified"])
                self.assertIsNone(r["public_query"])
                if device=="narrow":self.assertTrue(r["external_visual_gap"])

    def test_abstain(self):
        for row in ROUTES:
            for opts in (dict(approved=1),dict(approved=False),dict(public_visual_task=None),
                         dict(public_state="wrong"),dict(public_device="wide"),dict(public_visual_task="private")):
                self.assertFalse(probe(row,**opts)["targets"])
            for other in ROUTES:
                if other[1]!=row[1]:
                    self.assertFalse(probe((row[0],other[1],*row[2:]))["targets"])

def check(base,out):
    old=build_f48.candidate_files(base.read_bytes())
    a,b=out/"f49.zip",out/"repeat-f49.zip"
    digest=build_f49.build(base,a)
    assert build_f49.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==32
        assert set(z.namelist())==set(old)|{build_f49.GUIDE}
        assert {k for k in old if old[k]!=z.read(k)}=={SKILL,build_f48.MANIFEST,"plugin.json","README.md","SOURCE-MAP.md"}
        for path in ("plugin.json",build_f48.MANIFEST):
            p=json.loads(old[path])
            p["version"]="0.1.0-beta.3.9"
            assert json.loads(z.read(path))==p
        assert b"0.1.0-beta.3.9" in z.read(SKILL) and b"PRIMARY-RESEARCH.md" in z.read(SKILL)
        for path in z.namelist():
            if path.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(path).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(path),link)) in z.namelist()
        for row in ROUTES:assert row[6].encode() in z.read(build_f49.GUIDE)
    (out/"f49-primary.json").write_text(json.dumps([probe(r) for r in ROUTES],indent=2)+"\n")
    print("PASS F4.9 primary research",digest)
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
