"""F1 matched fixtures: additive discovery without changing beta.2 groups."""
import hashlib
import json
import random
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "atlas"
LAB = ROOT / "lab/chatgpt/v0.3.0-atlas-integration/morphe/atlas"
sys.path.insert(0, str(ATLAS))
from source_router import CATEGORIES, TOPICS, canonical_url, load_sources, route


class ResearchQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_sources(ATLAS / "sources.jsonl")
        cls.cases = json.loads((ROOT / "tests/fixtures/atlas-research-cases.json").read_text())["cases"]

    def queue(self, **kwargs):
        args = dict(sector="software", page_type="operations-dashboard", intent="unknown")
        return route(self.records, **{**args, **kwargs})["research_queue"]

    def test_frozen_legacy_payload_and_coverage_for_all_cases(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                data = route(self.records, **case["query"])
                queue = data.pop("research_queue")
                digest = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                                    separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(digest, case["baseline"]["legacy_sha256"])
                old_ids = {r["id"] for group in [*data["topics"].values(), *data["sections"].values(),
                                                *data["categories"].values(), data["whole_page"]]
                           for r in group["sources"]}
                new_ids = {r["id"] for r in queue["sources"]}
                self.assertLessEqual(old_ids, new_ids)
                self.assertEqual(queue["legacy_occurrences"], case["baseline"]["occurrences"])
                self.assertEqual(queue["legacy_unique_sources"], case["baseline"]["unique"])
                self.assertEqual(queue["duplicate_occurrences"],
                                 case["baseline"]["occurrences"] - case["baseline"]["unique"])
                self.assertEqual(queue["context_added_sources"], len(new_ids - old_ids))

    def test_predetermined_specialist_precedence(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                queue = route(self.records, **case["query"])["research_queue"]
                self.assertEqual(next(iter(queue["recommended_ids"]), None), case["expected_first"])
                self.assertEqual(queue["recommended_ids"], [r["id"] for r in queue["sources"][:6]])

    def test_all_ids_and_urls_unique_with_all_categories_topics(self):
        q = self.queue(topics=TOPICS, categories=CATEGORIES)
        rows = q["sources"]
        self.assertEqual(len(rows), 59)
        self.assertEqual(len({r["id"] for r in rows}), 59)
        self.assertEqual(len({canonical_url(r["url"]) for r in rows}), 59)
        self.assertEqual({r["id"] for r in rows}, {r["id"] for r in self.records})
        self.assertTrue({"SRC-044", "SRC-045", "SRC-046", "SRC-050", "SRC-058"}
                        <= {r["id"] for r in rows})

    def test_preserves_provenance_and_all_matching_routes(self):
        q = self.queue(intent="compare records", sections=["dashboard"], topics=["design-system"],
                       categories=["ui-components"])
        row = next(r for r in q["sources"] if r["id"] == "SRC-041")
        original = next(r for r in self.records if r["id"] == "SRC-041")
        for key in ("url", "registry_revision", "registry_path", "primary_category", "discovery_status"):
            self.assertEqual(row[key], original[key])
        self.assertEqual(row["status"], "discovery_lead")
        self.assertTrue({"explicit_topic", "intent_topic", "section", "category", "whole_page"}
                        <= {m["kind"] for m in row["matches"]})
        self.assertEqual(q["sector_coverage"], "unverified")

    def test_distinct_tasks_change_results_and_bilingual_aliases(self):
        a = self.queue(intent="DÁRK-MODE")
        b = self.queue(intent="modo oscuro")
        c = self.queue(intent="minimalismo")
        self.assertEqual(a, b)
        self.assertEqual(a["recommended_ids"][0], "SRC-056")
        self.assertEqual(c["recommended_ids"][0], "SRC-055")
        self.assertNotEqual(a["recommended_ids"], c["recommended_ids"])

    def test_unknown_context_does_not_trigger_hidden_fallback(self):
        q = self.queue(sector="hospitality", page_type="unknown-page", intent="not a dark mode request")
        self.assertEqual(q["status"], "no_matching_leads")
        self.assertEqual(q["intent_topics"], [])
        self.assertEqual(q["sector_topic_hints"], [])
        self.assertEqual(q["sources"], [])

    def test_sector_hints_are_page_bound_and_not_evidence(self):
        q = self.queue(sector="hospitality", page_type="marketing-homepage")
        p = self.queue(sector="hospitality", page_type="operations-dashboard")
        self.assertEqual(q["sector_topic_hints"], ["menu", "gallery"])
        self.assertEqual(p["sector_topic_hints"], [])
        self.assertEqual(q["sector_coverage"], "unverified")
        self.assertTrue(all(r["status"] == "discovery_lead" for r in q["sources"]))

    def test_explicit_topics_interleave_specialists_without_category_filtering(self):
        q = self.queue(topics=["app-prototyping", "fonts"], categories=["motion"])
        self.assertEqual(q["recommended_ids"][:2], ["SRC-059", "SRC-048"])
        self.assertTrue(any(r["primary_category"] == "motion" for r in q["sources"]))

    def test_category_precedes_inferred_intent_but_does_not_drop_it(self):
        q = self.queue(intent="fuentes", categories=["motion"])
        self.assertEqual(q["sources"][0]["primary_category"], "motion")
        self.assertIn("SRC-048", {r["id"] for r in q["sources"]})

    def test_determinism_deduplicated_inputs_no_catalog_mutation(self):
        before = json.dumps(self.records, sort_keys=True)
        shuffled = self.records[:]
        random.Random(21).shuffle(shuffled)
        args = dict(sector="hospitality", page_type="marketing-homepage", intent="reserve",
                    sections=["hero", "hero"], topics=["forms", "forms"],
                    categories=["ux-product", "ux-product"])
        self.assertEqual(route(self.records, **args), route(shuffled, **args))
        self.assertEqual(json.dumps(self.records, sort_keys=True), before)

    def test_portable_router_and_cli_parity(self):
        self.assertEqual((ATLAS / "source_router.py").read_bytes(), (LAB / "source_router.py").read_bytes())
        for root in (ATLAS, LAB):
            result = subprocess.run([sys.executable, str(root / "source_router.py"),
                                     "--sector", "software", "--page-type", "onboarding",
                                     "--intent", "microinteracciones", "--category", "motion"],
                                    capture_output=True, text=True, check=True, timeout=10)
            q = json.loads(result.stdout)["research_queue"]
            self.assertEqual(q["recommended_ids"][0], "SRC-036")

    def test_full_portable_packets_preserve_every_preexisting_field(self):
        cases = json.loads((ROOT / "tests/fixtures/atlas-research-cases.json").read_text())["packet_baselines"]
        for case in cases:
            query = case["query"]
            args = [sys.executable, str(LAB / "packet.py"), "--sector", query["sector"],
                    "--page-type", query["page_type"], "--intent", query["intent"]]
            for section in query["sections"]:
                args.extend(["--section", section])
            with self.subTest(query=query):
                result = subprocess.run(args, capture_output=True, text=True, check=True, timeout=10)
                data = json.loads(result.stdout)
                data["discovery"].pop("research_queue")
                digest = hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                                    separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(digest, case["sha256"])

    def test_legacy_records_without_category_remain_usable(self):
        rows = [{k: v for k, v in r.items() if k != "primary_category"} for r in self.records]
        data = route(rows, "software", "operations-dashboard", "review-records",
                     sections=["dashboard"], categories=["ux-product"])
        self.assertEqual(data["categories"]["ux-product"]["sources"], [])
        self.assertEqual(data["research_queue"]["recommended_ids"][0], "SRC-008")
        self.assertTrue(all(r["primary_category"] is None for r in data["research_queue"]["sources"]))


if __name__ == "__main__":
    unittest.main()
