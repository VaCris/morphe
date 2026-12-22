import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ATLAS = Path(__file__).resolve().parents[1] / "atlas"
sys.path.insert(0, str(ATLAS))
from source_router import TOPICS, CATEGORIES, SECTION_TOPICS, load_sources, leads, route, category_leads
from packet import bundle

class SourceRouterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_sources(ATLAS / "sources.jsonl")

    def test_registry_matches_current_source_markdown(self):
        import re
        rows = []
        for line in (ATLAS / "SOURCES.md").read_text(encoding="utf-8").splitlines():
            if line.startswith("| SRC-"):
                identifier, link, category, purpose, status = [s.strip() for s in line.split("|")[1:-1]]
                name, url = re.fullmatch(r"\[(.+)\]\((https://[^)]+)\)", link).groups()
                rows.append((identifier, name, url, category, purpose, status))
        self.assertEqual(len(rows), 59)
        self.assertEqual(rows, [(r["id"], r["name"], r["url"], r["category"],
                                  r["consult_for"], r["discovery_status"]) for r in self.records])

    def test_all_sources_routable_and_all_topics_covered(self):
        self.assertEqual({r["id"] for r in self.records}, {f"SRC-{i:03d}" for i in range(1, 60)})
        self.assertEqual({r["id"] for t in TOPICS for r in leads(self.records, t)},
                         {r["id"] for r in self.records})
        self.assertTrue(all(leads(self.records, t) for t in TOPICS))
        self.assertTrue(all(leads(self.records, s) for s in SECTION_TOPICS))
        self.assertTrue(all(r["status"] == "discovery_lead" for t in TOPICS for r in leads(self.records,t)))

    def test_specialist_precedence(self):
        expected = {"hero":"SRC-013", "navigation":"SRC-022", "footer":"SRC-024",
                    "error":"SRC-023", "forms":"SRC-008", "typography":"SRC-003",
                    "motion":"SRC-011", "pricing":"SRC-025", "background":"SRC-001"}
        for topic, identifier in expected.items():
            self.assertEqual(leads(self.records, topic)[0]["id"], identifier)

    def test_sector_whole_page_and_operational_separation(self):
        page = route(self.records,"interior-design","portfolio-homepage","browse-projects",["gallery"])
        self.assertEqual(page["whole_page"]["topic"], "sector")
        self.assertEqual([r["id"] for r in page["whole_page"]["sources"][:5]],
                         ["SRC-020","SRC-028","SRC-002","SRC-026","SRC-025"])
        operations = route(self.records,"infrastructure-monitoring","operations-dashboard","monitor-health",["dashboard"])
        self.assertEqual(operations["whole_page"]["topic"], "product-page")
        self.assertNotIn("SRC-013", [r["id"] for r in operations["whole_page"]["sources"]])
        unknown = route(self.records,"x","unknown-page","y",["forms"])
        self.assertEqual(unknown["whole_page"]["status"], "unclassified_page_type")
        self.assertTrue(unknown["sections"]["forms"]["sources"])

    def test_gap_remains_and_topics_separate(self):
        data = bundle(ATLAS, "hospitality", "marketing-homepage", "reserve", ["forms"], topics=["error","pricing"])
        self.assertEqual(data["exact"]["sections"]["forms"]["status"], "no_matches")
        self.assertIn({"kind":"section","section":"forms","status":"no_matches"},data["research_gaps"])
        self.assertEqual(data["discovery"]["topics"]["error"]["sources"][0]["id"], "SRC-023")
        self.assertNotIn("visual_observations",data["discovery"]["sections"]["forms"])

    def test_reject_invalid_registry(self):
        for change in ({"id":self.records[1]["id"]}, {"url":"http://example.org/"},
                       {"topics":{"nonexistent":1}}, {"topics":{"sector":True}},
                       {"topics":{"sector":self.records[1]["topics"]["sector"]}}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as d:
                p = Path(d)/"sources.jsonl"
                p.write_text("\n".join(json.dumps(r) for r in [{**self.records[0], **change}, *self.records[1:]]), encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_sources(p)

    def test_categories_partition_catalog_and_new_specific_topics(self):
        ids = [r["id"] for c in CATEGORIES for r in category_leads(self.records,c)]
        self.assertEqual(len(ids),59)
        self.assertEqual(set(ids),{r["id"] for r in self.records})
        expected = {"moodboard":"SRC-033","motion-editor":"SRC-035","fonts":"SRC-048",
                    "store-assets":"SRC-047","dark-mode":"SRC-056","minimalism":"SRC-055",
                    "alternative-web":"SRC-054","design-system":"SRC-041","templates":"SRC-044"}
        for topic, identifier in expected.items():
            with self.subTest(topic=topic):
                self.assertEqual(leads(self.records,topic)[0]["id"],identifier)

    def test_explicit_category_and_section_remain_separate(self):
        data = bundle(ATLAS,"x","operations-dashboard","review-records",["dashboard"],
                      topics=["design-system"],categories=["ui-components","ui-components"])
        self.assertEqual(list(data["discovery"]["categories"]),["ui-components"])
        ids = {r["id"] for r in data["discovery"]["categories"]["ui-components"]["sources"]}
        self.assertEqual(len(ids),10)
        self.assertTrue({"SRC-041","SRC-043","SRC-046"} <= ids)
        self.assertNotIn("SRC-056",ids)
        self.assertEqual(data["exact"]["sections"]["dashboard"]["status"],"no_matches")

    def test_bad_category_and_normalized_url_duplicate(self):
        with self.assertRaises(ValueError):
            route(self.records,"x","x","x",categories=["unknown"])
        for change in ({"primary_category":"unknown"}, {"url":self.records[1]["url"].rstrip("/")},
                       {"url":self.records[1]["url"].replace("https://","https://www.")}):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"sources.jsonl"
                p.write_text("\n".join(json.dumps(r) for r in [{**self.records[0],**change},*self.records[1:]]))
                with self.assertRaises(ValueError):
                    load_sources(p)

    def test_cli_topic_and_determinism(self):
        args = [sys.executable,str(ATLAS/"source_router.py"),"--sector","hospitality",
                "--page-type","marketing-homepage","--intent","reserve","--section","hero","--topic","error"]
        a = subprocess.run(args,capture_output=True,text=True,timeout=10)
        b = subprocess.run(args,capture_output=True,text=True,timeout=10)
        self.assertEqual(a.returncode,0,a.stderr)
        self.assertEqual(a.stdout,b.stdout)
        self.assertEqual(json.loads(a.stdout)["topics"]["error"]["sources"][0]["id"],"SRC-023")

if __name__ == "__main__":
    unittest.main()
