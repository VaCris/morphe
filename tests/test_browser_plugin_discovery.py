"""Browser adaptation: the static lookup must match the canonical runtime."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    'browser_plugin_update', ROOT / 'lab/chatgpt/browser-plugin-update/build_candidate.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class BrowserPluginDiscoveryTests(unittest.TestCase):
    def test_topic_and_category_parity(self):
        rows = builder.load_sources(ROOT / 'atlas/sources.jsonl')
        index = builder.index(rows)
        topics = {
            k: ids.split(', ') for k, ids in re.findall(r'^\| ([a-z-]+) \| (SRC-\d+[^|]*) \|$', index, re.M)
        }
        self.assertEqual(len(topics), 35)
        self.assertEqual(topics, {t: [r['id'] for r in builder.leads(rows, t)] for t in builder.TOPICS})
        sections = re.split(r'^### ([a-z-]+)$', index, flags=re.M)
        categories = {k: re.findall(r'^\| (SRC-\d+) \|', v, re.M)
                      for k, v in zip(sections[1::2], sections[2::2])}
        self.assertEqual(categories, {c: [r['id'] for r in builder.category_leads(rows, c)]
                                     for c in builder.CATEGORIES})
        self.assertEqual(sum(map(len, categories.values())), 59)
        for row in rows:
            self.assertIn(row['url'], index)
            self.assertIn(row['registry_revision'], index)
        self.assertIn('not observed design examples', index)
        self.assertIn('never direct visual', builder.DISCOVERY_RULE)
        self.assertIn('No Python or CORE CLI is required', builder.DISCOVERY_RULE)

    def test_refuse_unknown_base_without_creating_output(self):
        with tempfile.TemporaryDirectory() as d:
            base, output = Path(d) / 'base', Path(d) / 'candidate'
            base.mkdir()
            (base / 'private.txt').write_text('synthetic unrelated file')
            with self.assertRaises(ValueError):
                builder.build(base, output)
            self.assertFalse(output.exists())
            self.assertEqual((base / 'private.txt').read_text(), 'synthetic unrelated file')

    def test_public_archive_and_installed_layout(self):
        public = set(builder.BASE_FILES)
        generated = builder.MANIFESTS[1]
        self.assertEqual(len(public), 16)
        self.assertEqual(builder.baseline_manifest_paths(public), [builder.MANIFESTS[0]])
        self.assertEqual(builder.baseline_manifest_paths(public | {generated}), builder.MANIFESTS)
        with self.assertRaises(ValueError):
            builder.baseline_manifest_paths(public - {builder.MANIFESTS[0]} | {generated})
        with self.assertRaises(ValueError):
            builder.baseline_manifest_paths(public | {Path('unknown.txt')})
