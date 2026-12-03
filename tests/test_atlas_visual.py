import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "atlas" / "query.py"


def reference():
    return dict(id="R1", type="reference", observed_on="2026-12-03",
                scope="public", status="observed", sector="hospitality",
                page_type="marketing-homepage", intents=["discover"],
                source_url="https://example.org/", evidence="text_extract",
                observation="Synthetic reference.", adaptation="Candidate.",
                limits="Text only.")


def visual(identifier="V1", viewport="wide", opening="immersive-overlay"):
    return dict(id=identifier, type="visual_observation", scope="public",
                status="observed", observed_on="2026-12-03",
                source_reference_id="R1", evidence="screenshot",
                viewport=viewport, capture_dimensions=[400, 2000],
                opening_pattern=opening, image_role="atmosphere",
                content_density="mixed", cta_prominence="opening",
                layout_rhythm="editorial-sequence", task_priority="brand-and-booking",
                brand_expression="expressive", intents=["reserve"],
                observation="Visible image and button.", inference="Possible effect.",
                adaptation="Candidate adaptation.", contraindications="Urgent task.",
                limits="Static screenshot only.")


class VisualAtlasTests(unittest.TestCase):
    def query(self, observations, *args, visual_mode=True):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "references.jsonl"
            catalog = Path(tmp) / "visual.jsonl"
            parent.write_text(json.dumps(reference()) + "\n", encoding="utf-8")
            catalog.write_text("\n".join(json.dumps(r) for r in observations), encoding="utf-8")
            command = [sys.executable, str(SCRIPT), "--catalog", str(parent),
                       "--sector", "hospitality"]
            if visual_mode:
                command += ["--visual", "--visual-catalog", str(catalog)]
            return subprocess.run(command + list(args), capture_output=True, text=True, timeout=5)

    def test_join_and_combined_filters(self):
        result = self.query([visual(), visual("V2", "narrow"), visual("V3", opening="editorial-fragmented")],
                            "--page-type", "marketing-homepage", "--intent", "reserve",
                            "--viewport", "wide", "--opening-pattern", "immersive-overlay")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads(result.stdout)
        self.assertEqual([r["id"] for r in rows], ["V1"])
        self.assertEqual(rows[0]["source_url"], "https://example.org/")
        self.assertEqual(rows[0]["sector"], "hospitality")
        self.assertEqual(rows[0]["evidence"], "screenshot")
        self.assertEqual(rows[0]["limits"], "Static screenshot only.")

    def test_no_match_no_fallback(self):
        result = self.query([visual()], "--page-type", "operations-dashboard")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])

    def test_other_visual_filters(self):
        for flag, value in [("--image-role", "product-evidence"),
                            ("--content-density", "sparse"),
                            ("--cta-prominence", "later"),
                            ("--layout-rhythm", "stacked-modules"),
                            ("--task-priority", "evaluate-and-demo"),
                            ("--brand-expression", "restrained")]:
            with self.subTest(flag=flag):
                result = self.query([visual()], flag, value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), [])

    def test_unknown_parent_fails_closed(self):
        result = self.query([dict(visual(), source_reference_id="missing")])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source_reference_id", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_duplicate_id_fails_closed(self):
        result = self.query([visual(), visual()])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate id", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_invalid_taxonomy_rejected(self):
        result = self.query([dict(visual(), opening_pattern="unknown")])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("opening_pattern", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_limits_rejected(self):
        row = visual()
        del row["limits"]
        result = self.query([row])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("limits", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_invalid_dimensions_rejected(self):
        result = self.query([dict(visual(), capture_dimensions=[True, 0])])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("capture_dimensions", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_visual_filter_requires_visual_mode(self):
        result = self.query([], "--viewport", "wide", visual_mode=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--visual", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_private_record_rejected(self):
        result = self.query([dict(visual(), scope="private")])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("public", result.stderr)
        self.assertEqual(result.stdout, "")
