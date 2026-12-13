import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
from section_evidence import load_notes, select_notes

class SectionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.context = dict(sector="hospitality", page_type="marketing-homepage", intent="reserve", section="forms")
        self.row = dict(id="SEC-001", observed_on="2026-12-13", source_url="https://example.org/", discovery_url=None,
                        capture_url=None, evidence_kind="page_text", source_context=self.context,
                        targets=[self.context], observation="Synthetic text observation", principle="Candidate",
                        contraindications=["Different task"], checks=["Inspect rendered form"], limits="No render", status="candidate")

    def load(self, *rows):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "notes.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            return load_notes(p)

    def test_exact_and_transfer_separate(self):
        transfer = {**self.row, "id":"SEC-002", "source_context":{**self.context,"page_type":"booking-search"}}
        result = select_notes(self.load(transfer,self.row),"hospitality","marketing-homepage","reserve",["forms","hero"])
        self.assertEqual([r["match"] for r in result["forms"]],["same_context","explicit_candidate_transfer"])
        self.assertEqual(result["hero"],[])
        self.assertEqual(select_notes(self.load(self.row),"software","marketing-homepage","reserve",["forms"])["forms"],[])

    def test_reject_unverified_promotion(self):
        for change in ({"status":"validated"},{"source_url":"file:///private"},{"targets":[]},
                       {"evidence_kind":"screenshot_preview"},{"capture_url":"https://example.org/image.png"},
                       {"targets":[self.context,self.context]}, {"checks":[]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.load({**self.row,**change})
        with self.assertRaises(ValueError):
            self.load(self.row,self.row)

    def test_preview_requires_provenance(self):
        row = {**self.row,"evidence_kind":"screenshot_preview","discovery_url":"https://example.org/gallery",
               "capture_url":"https://example.org/image.png"}
        self.assertEqual(self.load(row)[0]["status"],"candidate")

if __name__ == "__main__":
    unittest.main()
