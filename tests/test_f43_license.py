"""Copyright attribution regression: preserve immutable license terms and all skill behavior."""
import json, sys, unittest, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lab/chatgpt/browser-plugin-update"))
import build_f43_license as revision
from build_f3 import archive, sha, SKILL
import build_f43

class LicenseTests(unittest.TestCase):
    def test_canonical_license_bytes_and_notice(self):
        license_bytes = (ROOT / "LICENSE").read_bytes()
        self.assertTrue(license_bytes.startswith(revision.PREFIX))
        self.assertNotIn(revision.APPENDIX_TEMPLATE, license_bytes)
        self.assertEqual(license_bytes.count(revision.APPENDIX_NOTICE), 1)
        self.assertEqual(sha(license_bytes[len(revision.PREFIX):].replace(revision.APPENDIX_NOTICE, revision.APPENDIX_TEMPLATE, 1)), "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4")
        self.assertIn(revision.PREFIX.split(b"\n",1)[1].rstrip(), (ROOT / "NOTICE").read_bytes())

def check(base, out):
    old = build_f43.candidate_files(base.read_bytes())
    new = revision.candidate_files(base.read_bytes())
    assert sha(archive(old)) == revision.CONTROL_SHA256
    assert len(new) == 25 and set(old) == set(new)
    assert {k for k in old if old[k] != new[k]} == revision.CHANGED
    assert new["LICENSE"] == revision.PREFIX + old["LICENSE"].replace(revision.APPENDIX_TEMPLATE, revision.APPENDIX_NOTICE, 1)
    assert revision.APPENDIX_TEMPLATE not in new["LICENSE"]
    assert new["NOTICE"] == old["NOTICE"]
    assert json.loads(new["plugin.json"]) == {**json.loads(old["plugin.json"]), "version": revision.VERSION}
    assert new[SKILL] == old[SKILL].replace(("candidate v" + build_f43.VERSION + ",").encode(), ("candidate v" + revision.VERSION + ",").encode(), 1)
    a, b = out / "f43-license.zip", out / "f43-license-repeat.zip"
    revision.build(base, a); revision.build(base, b)
    assert a.read_bytes() == b.read_bytes()
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist())) == 25
        assert all(z.read(k) == v for k, v in new.items())
    try:
        revision.build(base, a)
        raise AssertionError("overwrite allowed")
    except FileExistsError:
        pass
    print("PASS exact attribution, canonical Apache text, 25 paths, deterministic candidate and unchanged design resources", sha(a.read_bytes()))

if __name__ == "__main__":
    if len(sys.argv) == 3: check(Path(sys.argv[1]), Path(sys.argv[2]))
    else: unittest.main()
