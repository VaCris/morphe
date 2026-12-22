import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ATLAS = Path(__file__).resolve().parents[1] / "atlas"
sys.path.insert(0, str(ATLAS))
from packet import bundle
from learning import record, load, validate, template

class PacketTests(unittest.TestCase):
    def test_catalog_and_hospitality_forms_gap(self):
        data = bundle(ATLAS, "hospitality", "marketing-homepage", "reserve", ["hero", "forms"])
        self.assertEqual(data["inventory"], {"references": 14, "visual_observations": 17, "patterns": 14, "sources": 59})
        self.assertEqual([p["id"] for p in data["exact"]["sections"]["hero"]["patterns"]], ["PAT-001", "PAT-002"])
        self.assertEqual(data["exact"]["sections"]["forms"]["status"], "no_matches")
        self.assertIn({"kind":"section", "section":"forms", "status":"no_matches"}, data["research_gaps"])
        self.assertEqual(data["discovery"]["sections"]["forms"]["sources"][0]["id"], "SRC-008")
        self.assertEqual(data["discovery"]["sections"]["forms"]["status"], "discovery_leads_only")
        queue = data["discovery"]["research_queue"]
        self.assertEqual(queue["recommended_ids"][0], "SRC-008")
        self.assertEqual(len(queue["sources"]), len({row["id"] for row in queue["sources"]}))
        self.assertEqual(queue["sector_coverage"], "unverified")
        self.assertEqual([r["id"] for r in data["section_evidence"]["matches"]["forms"]], ["SEC-005", "SEC-006", "SEC-008", "SEC-009"])
        self.assertTrue(all(r["match"] == "explicit_candidate_transfer" for r in data["section_evidence"]["matches"]["forms"]))
        self.assertEqual([r["id"] for r in data["visual_comparisons"]["matches"]["hero"]], ["CMP-002"])
        self.assertEqual(data["visual_comparisons"]["matches"]["forms"], [])
        self.assertFalse(data["analogies"])
        self.assertFalse(data["private_feedback"])

    def test_architecture_analogy_never_fills_exact_gap(self):
        data = bundle(ATLAS, "interior-design", "portfolio-homepage", "browse-projects", ["gallery"],
                      [("creative-services", "portfolio-index", "browse-projects")])
        self.assertEqual([r["id"] for r in data["section_evidence"]["matches"]["gallery"]], ["SEC-002"])
        self.assertEqual(data["exact"]["sections"]["gallery"]["status"], "no_matches")
        self.assertEqual(data["analogies"][0]["status"], "explicit_analogy")
        self.assertEqual([p["id"] for p in data["analogies"][0]["sections"]["gallery"]["patterns"]], ["PAT-008"])
        self.assertIn({"kind":"section", "section":"gallery", "status":"no_matches"}, data["research_gaps"])

    def test_editorial_comparison_keeps_visual_gap(self):
        data = bundle(ATLAS, "interior-design", "portfolio-homepage", "browse-projects", ["editorial"])
        self.assertEqual([r["id"] for r in data["visual_comparisons"]["matches"]["editorial"]], ["CMP-001"])
        self.assertEqual([r["id"] for r in data["section_evidence"]["matches"]["editorial"]], ["SEC-001", "SEC-003", "SEC-004", "SEC-007"])
        self.assertEqual(data["exact"]["sections"]["editorial"]["status"], "no_matches")

    def test_evolution_packet_uses_real_catalog_and_keeps_gap(self):
        data = bundle(ATLAS, "hospitality", "marketing-homepage", "reserve", ["forms"], query="calendario fecha validación")
        self.assertTrue({"SEC-008", "SEC-009"} & {r["id"] for r in data["related_knowledge"]["matches"]})
        self.assertTrue({"SEC-008", "SEC-009"} <= {r["id"] for r in data["antipattern_review"]})
        self.assertTrue(any(t["gap"].get("section") == "forms" and t["status"] == "pending_research" for t in data["research_plan"]["tasks"]))
        self.assertEqual(data["exact"]["sections"]["forms"]["status"], "no_matches")

    def test_unknown_context_and_duplicate_analogy(self):
        data = bundle(ATLAS, "unknown-sector", "unknown-page", "unknown-intent", ["forms"])
        self.assertEqual(data["exact"]["context"]["status"], "no_matches")
        self.assertEqual(data["exact"]["sections"]["forms"]["patterns"], [])
        with self.assertRaises(ValueError):
            bundle(ATLAS, "x", "y", "z", ["hero"], [("x","y","z")])

    def test_cli_and_ledger_pair(self):
        result = subprocess.run([sys.executable, str(ATLAS/"packet.py"), "--sector", "hospitality",
            "--page-type", "marketing-homepage", "--intent", "reserve", "--section", "hero"],
            capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["schema"], "morphe.atlas.packet/1")
        with self.assertRaises(ValueError):
            bundle(ATLAS, "x", "y", "z", ["forms"], project_key="example")

@unittest.skipUnless(os.name == "posix", "private POSIX ledger")
class LearningTests(unittest.TestCase):
    def row(self, **changes):
        return {**template(), "id":"EXAMPLE-001", "project_key":"test-project",
                "recorded_on":"2026-12-13", "sector":"hospitality", "page_type":"marketing-homepage",
                "intent":"reserve", "section":"forms", "kind":"antipattern", "status":"candidate",
                "observation":"Synthetic form feedback.", "proposal":"Inspect field states.",
                "evidence":["synthetic-test-fixture"], "limits":"Not a human evaluation.", **changes}
    def test_record_and_retrieve_isolated(self):
        with tempfile.TemporaryDirectory() as d:
            ledger = Path(d)/"learning.jsonl"
            self.assertEqual(record(ledger, "test-project", self.row())["count"], 1)
            before = ledger.read_bytes()
            data = bundle(ATLAS, "hospitality","marketing-homepage","reserve",["forms"],
                          ledger=ledger, project_key="test-project")
            self.assertEqual([r["id"] for r in data["private_feedback"]], ["EXAMPLE-001"])
            self.assertEqual(ledger.read_bytes(), before)
            self.assertEqual(bundle(ATLAS,"hospitality","marketing-homepage","reserve",["hero"],
                                    ledger=ledger,project_key="test-project")["private_feedback"], [])
            with self.assertRaises(ValueError):
                load(ledger,"other-project")
            with self.assertRaises(ValueError):
                record(ledger,"test-project",self.row())
            self.assertEqual(ledger.read_bytes(), before)
    def test_refuse_invalid_promotion_and_public_path(self):
        with self.assertRaises(ValueError):
            validate(self.row(status="validated"),"test-project")
        with self.assertRaises(ValueError):
            validate(self.row(evidence=[]),"test-project")
        with self.assertRaises(ValueError):
            record(ATLAS/"should-not-exist.jsonl","test-project",self.row())
    def test_refuse_nonprivate_directory(self):
        with tempfile.TemporaryDirectory() as d:
            os.chmod(d,0o755)
            with self.assertRaises(ValueError):
                record(Path(d)/"learning.jsonl","test-project",self.row())

if __name__ == "__main__":
    unittest.main()
