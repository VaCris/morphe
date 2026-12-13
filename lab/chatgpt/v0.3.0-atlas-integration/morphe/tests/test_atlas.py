import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "atlas" / "query.py"


def record(identifier, page_type, intents):
    return dict(id=identifier, type="reference", observed_on="2026-12-03",
                scope="public", status="observed", sector="hospitality",
                page_type=page_type, intents=intents,
                source_url="https://example.org/" + identifier,
                evidence="text_extract", observation="Synthetic observation.",
                adaptation="Candidate adaptation.", limits="No visual inspection.")


class AtlasTests(unittest.TestCase):
    def run_query(self, records, *args):
        with tempfile.TemporaryDirectory() as tmp:
            catalog = Path(tmp) / "records.jsonl"
            catalog.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), "--catalog", str(catalog),
                                   "--sector", "hospitality", *args],
                                  capture_output=True, text=True, timeout=5)

    def test_filters_page_and_intent_together(self):
        a = record("A", "marketing-homepage", ["reserve"])
        b = record("B", "product-feature", ["reserve"])
        c = record("C", "marketing-homepage", ["browse"])
        result = self.run_query([a, b, c], "--page-type", "marketing-homepage", "--intent", "reserve")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [a])

    def test_no_match_does_not_fall_back(self):
        result = self.run_query([record("A", "marketing-homepage", ["reserve"])],
                                "--page-type", "operations-dashboard")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [])

    def test_duplicate_id_rejected(self):
        a = record("A", "marketing-homepage", ["reserve"])
        result = self.run_query([a, a])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate id", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_missing_limits_rejected(self):
        a = record("A", "marketing-homepage", ["reserve"])
        del a["limits"]
        result = self.run_query([a])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("limits", result.stderr)
        self.assertEqual(result.stdout, "")
