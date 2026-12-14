"""Real checked-in ATLAS packet + synthetic private-store fixture, no real archive."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "atlas"
ENGINE = ROOT / "history" / "MORPHE-EXPERIMENT-STORE.py"
FLOW = ROOT / "history_workflow.py"


class HistoryWorkflow(unittest.TestCase):
    def test_real_packet_and_delivery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = root / "private"
            archive = root / "archive"
            registry = archive / "lab/experiments/registry.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({
                "schema": "morphe.experiment-registry/v1",
                "experiments": [
                    {"id": "EXP-91", "evaluations": [{"ratings": {"originality": 0}, "scope": "partial"}]},
                    {"id": "EXP-92", "status": "prototype_located_bytes_unavailable",
                     "evaluations": [{"binding": "conflict_or_unverified"}]}
                ]
            }))
            prototype_old = archive / "lab/experiments/EXP-91/R1/prototype.html"
            prototype_old.parent.mkdir(parents=True)
            prototype_old.write_text("<!doctype html><title>old fixture</title>")
            def digest(p):
                return hashlib.sha256(p.read_bytes()).hexdigest()
            (archive / "manifest.json").write_text(json.dumps({
                "schema": "morphe.archive-manifest/v1",
                "files": [{"path": p.relative_to(archive).as_posix(), "bytes": p.stat().st_size,
                           "sha256": digest(p)} for p in (registry, prototype_old)]
            }))
            def run(script, *args, ok=True):
                proc = subprocess.run([sys.executable, "-B", str(script), "--store", str(store),
                                       *map(str, args)], capture_output=True, text=True)
                self.assertEqual(proc.returncode == 0, ok, proc.stdout + proc.stderr)
                return proc.stdout
            run(ENGINE, "bootstrap", "--archive", archive)
            run(ENGINE, "bootstrap", "--archive", archive)
            run(ENGINE, "verify")
            flags = ["--", "--sector", "technology-consulting", "--page-type",
                     "marketing-homepage", "--intent", "evaluate-services", "--section", "hero"]
            target = ["--experiment", "EXP-91", "--revision", "R2"]
            prep = ["prepare", *target, "--related", "EXP-92", *flags]
            text = run(FLOW, *prep)
            c = json.loads(text)
            self.assertEqual(text, run(FLOW, *prep))
            self.assertEqual(c["atlas_packet"]["schema"], "morphe.atlas.packet/1")
            self.assertEqual(c["atlas_packet"]["exact"]["context"]["query"]["sector"], "technology-consulting")
            self.assertTrue(c["atlas_packet"]["exact"]["context"]["sources"])
            self.assertEqual([r["experiment"] for r in c["history"]], ["EXP-91", "EXP-92"])
            self.assertEqual(c["history"][0]["historical_records"][0]["record"]["evaluations"][0]["ratings"], {"originality": 0})
            self.assertEqual(c["history"][1]["historical_records"][0]["record"]["evaluations"][0]["binding"], "conflict_or_unverified")
            run(FLOW, "prepare", "--experiment", "EXP-91", "--revision", "R1", *flags, ok=False)
            run(FLOW, "prepare", *target, "--related", "EXP-99", *flags, ok=False)
            ctx = root / "context.json"
            ctx.write_text(text)
            proto = root / "candidate.html"
            proto.write_text("<!doctype html><title>synthetic candidate</title>")
            image = root / "signature-only.png"
            image.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            evidence = root / "evidence.json"
            meta = {"experiment": "EXP-91", "revision": "R2", "artifact_sha256": digest(proto)}
            def set_evidence(context_hash):
                evidence.write_text(json.dumps({**meta, "history_context_sha256": context_hash}))
            args = ["deliver", *target, "--prototype", proto, "--evidence", evidence,
                    "--research", ctx, "--desktop", image, "--mobile", image]
            set_evidence("0" * 64)
            run(FLOW, *args, ok=False)
            self.assertFalse((store / "revisions/EXP-91/R2/record.json").exists())
            set_evidence(digest(ctx))
            ctx.write_text(json.dumps({**c, "catalog_sha256": "0" * 64}))
            set_evidence(digest(ctx))
            run(FLOW, *args, ok=False)
            self.assertFalse((store / "revisions/EXP-91/R2/record.json").exists())
            ctx.write_text(text)
            set_evidence(digest(ctx))
            self.assertIn('"status": "PASS"', run(FLOW, *args))
            run(FLOW, *prep, ok=False)
            evaluation = root / "rating.json"
            evaluation.write_text(json.dumps({**meta, "ratings": {"originality": 2}}))
            run(ENGINE, "evaluate", *target, "--file", evaluation)
            catalog = json.loads(run(ENGINE, "catalog"))
            self.assertEqual(catalog["new_revisions"][0]["evaluations"][0]["payload"]["ratings"], {"originality": 2})
            run(ENGINE, "verify")
            blob = store / "objects" / digest(proto)[:2] / digest(proto)
            blob.chmod(0o600)
            blob.write_bytes(b"tampered")
            run(ENGINE, "verify", ok=False)


if __name__ == "__main__":
    unittest.main()
