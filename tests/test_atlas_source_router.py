"""Check canonical registry, mirrored candidate, category indexes and executable routing."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "atlas"
LAB = ROOT / "lab/chatgpt/v0.3.0-atlas-integration/morphe/atlas"
sys.path.insert(0, str(ATLAS))
from source_router import CATEGORIES, TOPICS, category_leads, leads, load_sources, route

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.records = load_sources(ATLAS / "sources.jsonl")
    def test_mirrored_assets(self):
        for n in ("source_router.py", "sources.jsonl", "SOURCES.md"):
            self.assertEqual((ATLAS/n).read_bytes(), (LAB/n).read_bytes())
    def test_canonical_markdown_and_category_views(self):
        md=(ATLAS/"SOURCES.md").read_text()
        rows=[]
        for line in md.splitlines():
            if line.startswith("| SRC-"):
                identifier, link, category, purpose, status=[v.strip() for v in line.split("|")[1:-1]]
                name,url=re.fullmatch(r"\[(.+)\]\((https://[^)]+)\)",link).groups()
                rows.append((identifier,name,url,category,purpose,status))
        keys=("id","name","url","category","consult_for","discovery_status")
        self.assertEqual(rows,[tuple(r[k] for k in keys) for r in self.records])
        self.assertEqual(len(rows),59)
        seen=[]
        for c in CATEGORIES:
            idx=(ATLAS/"sources"/c/"README.md").read_text()
            ids=re.findall(r"^\| (SRC-\d+) \|",idx,re.M)
            self.assertEqual(ids,[r["id"] for r in category_leads(self.records,c)])
            seen.extend(ids)
        self.assertEqual(len(seen),len(set(seen)))
        self.assertEqual(set(seen),{r["id"] for r in self.records})
    def test_all_resources_route_as_leads_not_patterns(self):
        found={r["id"] for topic in TOPICS for r in leads(self.records,topic)}
        self.assertEqual(found,{r["id"] for r in self.records})
        data=route(self.records,"software","operations-dashboard","review-records",["dashboard"],["design-system"],["ui-components"])
        self.assertEqual(data["topics"]["design-system"]["sources"][0]["id"],"SRC-041")
        self.assertNotIn("SRC-037",{r["id"] for r in data["whole_page"]["sources"]})
        for key in ("topics","categories","sections"):
            self.assertTrue(all(r["status"]=="discovery_lead" for group in data[key].values() for r in group["sources"]))
    def test_latest_batch_routes(self):
        self.assertEqual(leads(self.records,"alternative-web")[0]["id"],"SRC-054")
        self.assertEqual(leads(self.records,"minimalism")[0]["id"],"SRC-055")
        self.assertEqual(leads(self.records,"dark-mode")[0]["id"],"SRC-056")
        self.assertIn("SRC-053",{r["id"] for r in leads(self.records,"templates")})
        self.assertIn("SRC-057",{r["id"] for r in leads(self.records,"alternative-web")})

    def test_agency_and_app_prototyping_are_distinct_leads(self):
        self.assertEqual(leads(self.records,'agency-portfolio')[0]['id'],'SRC-058')
        self.assertEqual(leads(self.records,'app-prototyping')[0]['id'],'SRC-059')
        self.assertEqual(leads(self.records,'agency-portfolio')[0]['primary_category'],'inspiration-moodboards')
        self.assertEqual(leads(self.records,'app-prototyping')[0]['primary_category'],'ux-product')
        self.assertNotEqual(self.records[49]['url'],self.records[57]['url'])
