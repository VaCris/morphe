import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / 'atlas'
sys.path.insert(0, str(ATLAS))
from query import load_records, load_visual_records
from context import assemble
from patterns import load_patterns, retrieve


class MultisectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = load_records(ATLAS / 'references.jsonl')
        cls.visuals = load_visual_records(ATLAS / 'visual-observations.jsonl', cls.refs)
        cls.patterns = load_patterns(ATLAS / 'patterns.jsonl', cls.visuals)

    def test_new_candidates_are_exact_and_preview_provenance_survives(self):
        cases = [
            ('furniture', 'product-listing', 'browse-products', 'catalog', 'PAT-007'),
            ('creative-services', 'portfolio-index', 'browse-projects', 'gallery', 'PAT-008'),
            ('software', 'marketing-homepage', 'evaluate-product', 'hero', 'PAT-009'),
            ('infrastructure-monitoring', 'operations-dashboard', 'investigate-trends', 'dashboard', 'PAT-010'),
            ('commerce-operations', 'operations-table', 'review-orders', 'table', 'PAT-011'),
        ]
        for sector, page, intent, section, identifier in cases:
            with self.subTest(identifier=identifier):
                data = retrieve(self.patterns, sector, page, intent, section)
                self.assertEqual([p['id'] for p in data['patterns']], [identifier])
                p = data['patterns'][0]
                self.assertEqual(p['status'], 'candidate')
                self.assertEqual(p['missing_viewports'], ['wide', 'narrow'])
                self.assertEqual(p['evidence'][0]['evidence'], 'screenshot_preview')
                self.assertEqual(p['evidence'][0]['viewport'], 'unknown')
                self.assertTrue(p['evidence'][0]['capture_source_url'].startswith('https://'))

    def test_dashboard_is_documented_not_live_and_not_marketing(self):
        result = assemble(self.refs, self.visuals, 'infrastructure-monitoring',
                          'operations-dashboard', 'monitor-health')
        source = result['sources'][0]
        self.assertEqual(source['reference_id'], 'REF-010')
        self.assertEqual(source['reference_kind'], 'documented-interface')
        self.assertIsNone(source['visual_observations'][0]['capture_dimensions'])
        self.assertEqual(source['missing_viewports'], ['wide', 'narrow'])
        for sector, page, intent, section in [
            ('hospitality','operations-dashboard','compare-locations','dashboard'),
            ('software','operations-dashboard','evaluate-product','dashboard'),
            ('infrastructure-monitoring','marketing-homepage','monitor-health','hero'),
            ('commerce-operations','product-listing','review-orders','catalog'),
        ]:
            self.assertEqual(retrieve(self.patterns, sector, page, intent, section)['status'], 'no_matches')

    def test_corporate_text_only_does_not_create_visual_pattern(self):
        result = assemble(self.refs, self.visuals, 'technology-consulting',
                          'marketing-homepage', 'evaluate-services')
        self.assertEqual(result['sources'][0]['reference_id'], 'REF-012')
        self.assertEqual(result['sources'][0]['visual_observations'], [])
        self.assertEqual(result['sources'][0]['missing_viewports'], ['wide','narrow'])
        self.assertEqual(retrieve(self.patterns, 'technology-consulting',
                         'marketing-homepage','evaluate-services','hero')['patterns'], [])

    def test_preview_cannot_claim_viewport_or_dimensions_or_omit_provenance(self):
        raw = next(x for x in self.visuals if x['id'] == 'VIS-007')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'visual.jsonl'
            for changes in ({'viewport':'wide'}, {'capture_dimensions':[512,512]},
                            {'capture_source_url':None}, {'capture_source_url':'file:///private/a.png'},
                            {'capture_source_url':'https://user:secret@example.org/image'}):
                with self.subTest(changes=changes):
                    path.write_text(json.dumps({**raw, **changes}))
                    with self.assertRaises(ValueError):
                        load_visual_records(path, self.refs)

    def test_preview_filter_does_not_match_known_wide(self):
        base = [sys.executable, str(ATLAS/'query.py'), '--visual', '--sector','furniture',
                '--page-type','product-listing','--intent','browse-products','--viewport']
        for viewport, ids in [('wide',[]),('narrow',[]),('unknown',['VIS-007'])]:
            p = subprocess.run(base+[viewport], capture_output=True,text=True,timeout=5)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual([x['id'] for x in json.loads(p.stdout)], ids)

    def test_installed_core_accepts_dashboard_section_and_retrieves_only_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root/'project'
            project.mkdir()
            run = root/'run'
            run.mkdir(mode=0o700)
            install = subprocess.run(['node',str(ROOT/'scripts/morphe-alpha.mjs'),
                'install','--project',str(project)],capture_output=True,text=True,timeout=10)
            self.assertEqual(install.returncode,0,install.stderr)
            core = project/'.agents/skills/morphe-alpha/core/workflow.py'
            result = subprocess.run([sys.executable,str(core),'--run-dir',str(run),'prepare',
                '--project',str(project),'--sector','infrastructure-monitoring',
                '--page-type','operations-dashboard','--intent','monitor-health','--section','dashboard',
                '--brief','Synthetic monitoring dashboard','--require','style.css','--require','script.js'],
                cwd=project,capture_output=True,text=True,timeout=10)
            self.assertEqual(result.returncode,0,result.stderr)
            data=json.loads(result.stdout)
            self.assertEqual(data['candidate_ids'],['PAT-010'])
            self.assertEqual(data['packet']['patterns']['dashboard']['patterns'][0]['missing_viewports'],['wide','narrow'])
            self.assertFalse(data['completion_allowed'])

if __name__ == '__main__':
    unittest.main()
