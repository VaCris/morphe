import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'atlas'))


def observation(identifier, viewport, page_type='marketing-homepage', intents=None):
    return dict(id=identifier, sector='hospitality', page_type=page_type,
                intents=intents or ['reserve'], viewport=viewport,
                source_url='https://example.org/', observation='Synthetic composition',
                limits='Synthetic static capture; no interaction evidence')


def pattern(identifier='PAT-001', section='hero'):
    return dict(id=identifier, type='composition_pattern', scope='public', status='candidate',
                section=section, title='Synthetic composition', evidence_ids=['VIS-001', 'VIS-002'],
                intents=['reserve'], purpose='Expose the action',
                wide='Text beside media', narrow='Stack text then media',
                implementation=['Use a shared layout container'],
                contraindications=['No suitable media'], checks=['Inspect actual action visibility'],
                limits='Candidate, not a validated outcome')


class PatternTests(unittest.TestCase):
    def setUp(self):
        from patterns import load_patterns, retrieve
        self.load = load_patterns
        self.retrieve = retrieve
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'patterns.jsonl'
        self.visuals = [observation('VIS-001', 'wide'), observation('VIS-002', 'narrow')]

    def rows(self, *rows):
        self.path.write_text('\n'.join(json.dumps(row) for row in rows), encoding='utf-8')
        return self.load(self.path, self.visuals)

    def test_exact_section_and_context(self):
        rows = self.rows(pattern('PAT-002', 'editorial'), pattern())
        result = self.retrieve(rows, 'hospitality', 'marketing-homepage', 'reserve', 'hero')
        self.assertEqual(result['status'], 'matches_found')
        self.assertEqual([r['id'] for r in result['patterns']], ['PAT-001'])
        self.assertEqual(result['patterns'][0]['missing_viewports'], [])
        self.assertEqual(result['patterns'][0]['evidence'][0]['source_url'], 'https://example.org/')

    def test_no_silent_fallback(self):
        rows = self.rows(pattern())
        for sector, page, intent, section in [('software','marketing-homepage','reserve','hero'),
                ('hospitality','operations-dashboard','reserve','hero'),
                ('hospitality','marketing-homepage','browse','hero'),
                ('hospitality','marketing-homepage','reserve','footer')]:
            with self.subTest(section=section, intent=intent, page=page, sector=sector):
                result = self.retrieve(rows, sector, page, intent, section)
                self.assertEqual(result['status'], 'no_matches')
                self.assertEqual(result['patterns'], [])

    def test_missing_viewport_is_explicit(self):
        rows = self.rows(dict(pattern(), evidence_ids=['VIS-001']))
        self.assertEqual(rows[0]['missing_viewports'], ['narrow'])

    def test_unknown_evidence_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unknown evidence'):
            self.rows(dict(pattern(), evidence_ids=['VIS-999']))

    def test_cross_context_rejected(self):
        self.visuals[1]['page_type'] = 'operations-dashboard'
        with self.assertRaisesRegex(ValueError, 'mixed evidence context'):
            self.rows(pattern())

    def test_unsupported_intent_rejected(self):
        self.visuals[1]['intents'] = ['discover']
        with self.assertRaisesRegex(ValueError, 'unsupported intent'):
            self.rows(pattern())

    def test_duplicate_id_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate id'):
            self.rows(pattern(), pattern())

    def test_private_or_promoted_or_incomplete_rejected(self):
        for changes in [dict(scope='private'), dict(status='validated'), dict(checks=[]),
                        dict(section='unknown'), dict(evidence_ids=['VIS-001','VIS-001'])]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.rows(dict(pattern(), **changes))


class SeedPatternTests(unittest.TestCase):
    def test_seed_queries(self):
        for page, intent, section, expected in [
                ('marketing-homepage','reserve','hero',['PAT-001','PAT-002']),
                ('marketing-homepage','reserve','navigation',['PAT-006']),
                ('marketing-homepage','menu','menu',['PAT-005']),
                ('product-feature','request-demo','hero',['PAT-003']),
                ('operations-dashboard','compare-locations','hero',[])]:
            with self.subTest(page=page, section=section):
                result = subprocess.run([sys.executable, str(ROOT/'atlas/patterns.py'),
                    '--sector','hospitality','--page-type',page,'--intent',intent,'--section',section],
                    capture_output=True, text=True, timeout=5)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([r['id'] for r in json.loads(result.stdout)['patterns']], expected)

    def test_install_includes_pattern_catalog_and_query(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            result = subprocess.run(['node',str(ROOT/'scripts/morphe-alpha.mjs'),
                'install','--project',tmp],capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            script = project/'.agents/skills/morphe-alpha/atlas/patterns.py'
            result = subprocess.run([sys.executable,str(script),'--sector','hospitality',
                '--page-type','marketing-homepage','--intent','reserve','--section','hero'],
                cwd=project,capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([r['id'] for r in json.loads(result.stdout)['patterns']], ['PAT-001','PAT-002'])
