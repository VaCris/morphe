import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_atlas_visual import reference, visual

SCRIPT = Path(__file__).resolve().parents[1] / "atlas" / "context.py"


class AtlasContextTests(unittest.TestCase):
    def query(self, references, observations, intent="reserve", page="marketing-homepage"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, rows in [("references.jsonl", references), ("visual.jsonl", observations)]:
                (root / name).write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
            return subprocess.run([
                sys.executable, str(SCRIPT), "--catalog", str(root / "references.jsonl"),
                "--visual-catalog", str(root / "visual.jsonl"), "--sector", "hospitality",
                "--page-type", page, "--intent", intent,
            ], capture_output=True, text=True, timeout=5)

    def read(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_groups_contrasting_sources_and_viewports(self):
        refs = [dict(reference(), intents=["reserve"]), dict(reference(), id="R2")]
        rows = [visual("V2", "narrow"), dict(visual("V3", opening="functional-split"),
                 source_reference_id="R2"), visual("V1")]
        data = self.read(self.query(refs, rows))
        self.assertEqual([s["reference_id"] for s in data["sources"]], ["R1", "R2"])
        a, b = data["sources"]
        self.assertEqual([v["id"] for v in a["visual_observations"]], ["V1", "V2"])
        self.assertEqual(a["missing_viewports"], [])
        self.assertEqual(b["missing_viewports"], ["narrow"])
        self.assertEqual(data["opening_patterns"], ["functional-split", "immersive-overlay"])
        self.assertEqual(a["visual_observations"][0]["limits"], "Static screenshot only.")

    def test_visual_intent_does_not_claim_text_match(self):
        data = self.read(self.query([reference()], [visual()]))
        self.assertIsNone(data["sources"][0]["text_observation"])
        self.assertEqual(data["sources"][0]["source_url"], "https://example.org/")

    def test_text_only_reports_missing_visual_evidence(self):
        data = self.read(self.query([reference()], [visual()], intent="discover"))
        source = data["sources"][0]
        self.assertEqual(source["text_observation"]["id"], "R1")
        self.assertEqual(source["visual_observations"], [])
        self.assertEqual(source["missing_viewports"], ["wide", "narrow"])
        self.assertEqual(data["opening_patterns"], [])

    def test_no_match_does_not_fallback(self):
        data = self.read(self.query([reference()], [visual()], page="operations-dashboard"))
        self.assertEqual(data["status"], "no_matches")
        self.assertEqual(data["sources"], [])

    def test_other_sector_excluded(self):
        data = self.read(self.query([dict(reference(), sector="finance")], [visual()]))
        self.assertEqual(data["sources"], [])

    def test_invalid_parent_fails_before_output(self):
        result = self.query([reference()], [dict(visual(), source_reference_id="missing")])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source_reference_id", result.stderr)
        self.assertEqual(result.stdout, "")
