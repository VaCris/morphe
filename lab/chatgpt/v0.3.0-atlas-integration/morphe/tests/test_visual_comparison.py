import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "atlas"))
from visual_comparison import load_comparisons, select_comparisons


class VisualComparisonTests(unittest.TestCase):
    def setUp(self):
        self.ctx = dict(sector="hospitality", page_type="marketing-homepage", intent="reserve", section="hero")
        self.patterns = [dict(id=f"PAT-00{i}", sector="hospitality", page_type="marketing-homepage", section="hero", intents=["reserve"], evidence=[dict(source_url=f"https://example{i}.org/", evidence="screenshot")]) for i in (1, 2)]
        self.notes = [dict(id="SEC-001", source_url="https://example3.org/", evidence_kind="screenshot_preview", capture_url="https://example.org/capture", discovery_url="https://example.org/gallery", targets=[self.ctx])]
        self.row = dict(id="CMP-001", status="candidate", contexts=[self.ctx], question="Which structure fits?", alternatives=[dict(evidence_id=r, mechanism="Structure", use_when="Task fits", avoid_when="Task differs") for r in ("PAT-001", "PAT-002")], checks=["Inspect render"], limits="Synthetic, no outcomes")

    def load(self, *rows):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "comparisons.jsonl"
            p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            return load_comparisons(p, self.patterns, self.notes)

    def test_context_selection(self):
        rows = self.load(self.row)
        self.assertEqual(select_comparisons(rows, "hospitality", "marketing-homepage", "reserve", ["hero", "footer"]), {"hero": rows, "footer": []})
        self.assertEqual(select_comparisons(rows, "software", "marketing-homepage", "reserve", ["hero"]), {"hero": []})

    def test_section_transfer_and_text_rejection(self):
        row = {**self.row, "alternatives": [self.row["alternatives"][0], {**self.row["alternatives"][1], "evidence_id": "SEC-001"}]}
        self.assertEqual(len(self.load(row)), 1)
        self.notes[0]["targets"] = []
        with self.assertRaisesRegex(ValueError, "target context"):
            self.load(row)
        self.notes[0]["targets"] = [self.ctx]
        self.notes[0]["evidence_kind"] = "page_text"
        with self.assertRaisesRegex(ValueError, "visual section evidence"):
            self.load(row)

    def test_invalid_options_and_status(self):
        for change in ({"status": "validated"}, {"alternatives": self.row["alternatives"][:1]}, {"alternatives": [self.row["alternatives"][0]] * 2}, {"contexts": [{**self.ctx, "intent": "browse"}]}, {"checks": []}, {"alternatives": [self.row["alternatives"][0], {**self.row["alternatives"][1], "evidence_id": "PAT-999"}]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.load({**self.row, **change})
        with self.assertRaises(ValueError):
            self.load(self.row, self.row)

    def test_same_host_is_not_a_contrast(self):
        self.patterns[1]["evidence"][0]["source_url"] = "https://www.example1.org/another"
        with self.assertRaisesRegex(ValueError, "distinct source hosts"):
            self.load(self.row)

    def test_pattern_requires_visual_evidence(self):
        self.patterns[0]["evidence"][0]["evidence"] = "text_extract"
        with self.assertRaisesRegex(ValueError, "visual evidence required"):
            self.load(self.row)
