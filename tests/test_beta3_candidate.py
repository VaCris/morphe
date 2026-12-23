"""F4 safety checks; real pinned artifacts are exercised in CI's package step."""
import hashlib
import importlib.util
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("verify_beta3_candidate",ROOT/"scripts/verify_beta3_candidate.py")
f4=importlib.util.module_from_spec(spec);spec.loader.exec_module(f4)

class CandidateGuardTests(unittest.TestCase):
    def test_source_version_and_published_status(self):
        self.assertEqual(json.loads((ROOT/"package.json").read_text())["version"],f4.VERSION)
        self.assertTrue(json.loads((ROOT/"package.json").read_text())["private"])
        self.assertIn(f4.VERSION, (ROOT/"experimental/morphe-alpha/SKILL.md").read_text())
        # Source-based candidate must not change the historical install instructions.
        for p in ("README.md","README.es.md"):
            self.assertIn("releases/tag/v"+f4.OLD_VERSION,(ROOT/p).read_text())
            self.assertIn("morphe-alpha-"+f4.OLD_VERSION+".tgz",(ROOT/p).read_text())

    def test_altered_published_input_is_refused_before_build(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);old=d/"old.tgz";zip_path=d/"old.zip";out=d/"candidate"
            old.write_bytes(b"bad");zip_path.write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError,"tarball checksum"):
                f4.verify(old,zip_path,out)
            self.assertFalse(out.exists())

    def test_tar_traversal_duplicate_and_link_members_rejected(self):
        for case in ("traversal","duplicate","symlink"):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as d:
                path=Path(d)/"bad.tgz"
                with tarfile.open(path,"w:gz") as z:
                    names=["package/../escape"] if case=="traversal" else ["package/x"]*(2 if case=="duplicate" else 1)
                    for name in names:
                        i=tarfile.TarInfo(name)
                        if case=="symlink":
                            i.type=tarfile.SYMTYPE;i.linkname="/tmp/not-allowed";z.addfile(i)
                        else:
                            i.size=1;z.addfile(i,io.BytesIO(b"x"))
                with self.assertRaises(ValueError):
                    f4.package_members(path,f4.VERSION)

if __name__=="__main__": unittest.main()
