"""F2: matched contextual transfer cases and transactional CORE opt-in."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / 'atlas'
CORE = ROOT / 'core/workflow.py'
sys.path.insert(0, str(ATLAS))
from context import assemble
from patterns import load_patterns, retrieve
from query import load_records, load_visual_records
from source_router import load_sources, route
from core import synthesis


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


class ContextualTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.references = load_records(ATLAS / 'references.jsonl')
        cls.visuals = load_visual_records(ATLAS / 'visual-observations.jsonl', cls.references)
        cls.patterns = load_patterns(ATLAS / 'patterns.jsonl', cls.visuals)
        cls.sources = load_sources(ATLAS / 'sources.jsonl')
        cls.cases = json.loads((ROOT / 'tests/fixtures/contextual-transfer-cases.json').read_text())['cases']

    def state(self, case):
        query = case['context']
        ctx = assemble(self.references, self.visuals, **query)
        groups = {s: retrieve(self.patterns, **query, section=s) for s in case['sections']}
        ids = sorted({p['id'] for group in groups.values() for p in group['patterns']})
        return {'packet': {'context': ctx, 'patterns': groups,
                           'discovery': route(self.sources, **query, sections=case['sections'])},
                'candidates': ids}

    def case(self, ident):
        return next(c for c in self.cases if c['id'] == ident)

    def review(self, ident):
        c = self.case(ident)
        return synthesis.validate_contextual_transfers(
            self.state(c), c['baseline']['submission']['pattern_decisions'], c['transfers'])

    def test_matched_control_treatment_and_exact_evidence_digests(self):
        accepted = refused = 0
        for case in self.cases:
            with self.subTest(case=case['id']):
                state = self.state(case)
                self.assertEqual(digest(state['packet']['context']), case['baseline']['context_sha256'])
                self.assertEqual(digest(state['packet']['patterns']), case['baseline']['patterns_sha256'])
                self.assertEqual(state['candidates'], case['baseline']['candidate_ids'])
                original = case['baseline']['submission']
                # Existing synthesis schema remains usable: no semantic gate
                # is claimed for free-text reference assertions.
                self.assertTrue(case['baseline']['control_accepts'])
                synthesis.validate(original, state['candidates'])
                if case['expected_allowed']:
                    verdict = synthesis.validate_contextual_transfers(state, original['pattern_decisions'], case['transfers'])
                    self.assertEqual(verdict['status'], 'structural_checks_passed')
                    self.assertFalse(verdict['quality_verified'])
                    self.assertFalse(verdict['completion_allowed'])
                    accepted += 1
                else:
                    with self.assertRaisesRegex(ValueError, case['error_contains']):
                        synthesis.validate_contextual_transfers(state, original['pattern_decisions'], case['transfers'])
                    refused += 1
        self.assertEqual((accepted, refused), (9, 9))

    def test_exact_pattern_and_explicit_gap_remain_separate(self):
        hero, forms = self.review('hospitality-pattern-and-form-gap')['sections']
        self.assertEqual(hero['selected_pattern_ids'], ['PAT-001'])
        self.assertEqual(hero['missing_recorded_viewport_classes'], [])
        self.assertTrue(forms['pattern_gap'])
        self.assertEqual(forms['citations'], [])
        self.assertEqual(forms['missing_recorded_viewport_classes'], ['wide','narrow'])
        self.assertEqual(forms['verification_status'], 'planned_not_executed')

    def test_preview_cannot_close_viewport_gap(self):
        for case in ('furniture-preview-hypothesis', 'monitoring-dashboard-candidate',
                     'commerce-table-candidate', 'portfolio-visual-preview'):
            with self.subTest(case=case):
                result = self.review(case)['sections'][0]
                self.assertEqual(result['missing_recorded_viewport_classes'], ['wide','narrow'])

    def test_captured_wide_does_not_establish_narrow(self):
        row = self.review('consulting-real-screenshot')['sections'][0]
        self.assertEqual(row['missing_recorded_viewport_classes'], ['narrow'])
        self.assertEqual(row['verification_status'], 'planned_not_executed')
        self.assertEqual(row['citations'][0]['recorded_viewports'], ['wide'])

    def test_discovery_never_enters_evidence_inventory(self):
        c = self.case('commerce-table-candidate')
        state = self.state(c)
        self.assertTrue(state['packet']['discovery']['research_queue']['sources'])
        inventory = synthesis.transfer_inventory(state)
        self.assertTrue(inventory['records'])
        self.assertFalse(any(ident.startswith('SRC-') for ident in inventory['records']))
        self.assertTrue(all(row['source_urls'] for row in inventory['records'].values()))

    def test_unknown_context_needs_no_fabricated_reference(self):
        c = self.case('unknown-bank-original')
        state = self.state(c)
        self.assertEqual(synthesis.transfer_inventory(state)['records'], {})
        row = self.review(c['id'])['sections'][0]
        self.assertTrue(row['pattern_gap'])
        self.assertEqual(row['citations'], [])

    def test_rejects_missing_duplicate_and_outside_sections(self):
        c = self.case('hospitality-pattern-and-form-gap')
        state = self.state(c)
        decisions = c['baseline']['submission']['pattern_decisions']
        rows = c['transfers']
        for invalid in ([], rows[:1], [rows[0],rows[0]], [rows[0],{**rows[1],'section':'table'}]):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                synthesis.validate_contextual_transfers(state, decisions, invalid)

    def test_selected_pattern_must_be_cited_and_rejected_pattern_cannot_be_used(self):
        c = self.case('hospitality-pattern-and-form-gap')
        state = self.state(c)
        decisions = c['baseline']['submission']['pattern_decisions']
        rows = copy.deepcopy(c['transfers'])
        rows[0].update(approach='original_hypothesis',evidence=[])
        with self.assertRaisesRegex(ValueError,'cite every selected'):
            synthesis.validate_contextual_transfers(state, decisions, rows)
        with self.assertRaisesRegex(ValueError,'pattern is not selected'):
            synthesis.validate_contextual_transfers(state, {k:{**v,'use':False} for k,v in decisions.items()}, c['transfers'])

    def test_rejects_duplicate_citations_fake_fields_and_unexecuted_assertions(self):
        c = self.case('consulting-real-screenshot')
        state = self.state(c)
        decisions = c['baseline']['submission']['pattern_decisions']
        row = c['transfers'][0]
        for invalid in (
            [{**row,'evidence':row['evidence']*2}],
            [{**row,'evidence':[{'id':'VIS-012','use_as':'interaction_verified'}]}],
            [{**row,'evidence':[{'id':'VIS-012','use_as':'wide_viewport','url':'https://example.org'}]}],
            [{**row,'verification':'TODO'}],
            [{**row,'rationale':'not applicable'}],
            [{**row,'approach':'original_hypothesis'}],
            [{**row,'evidence':[{'id':[], 'use_as':'wide_viewport'}]}],
            None,
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                synthesis.validate_contextual_transfers(state, decisions, invalid)

    def test_deterministic_read_only_and_fail_closed_inconsistent_packet(self):
        c = self.case('hospitality-pattern-and-form-gap')
        state = self.state(c)
        before = digest(state)
        self.assertEqual(synthesis.transfer_inventory(state), synthesis.transfer_inventory(state))
        synthesis.validate_contextual_transfers(state, c['baseline']['submission']['pattern_decisions'], c['transfers'])
        self.assertEqual(digest(state), before)
        bad = copy.deepcopy(state)
        bad['packet']['patterns']['hero']['patterns'][0]['section'] = 'table'
        with self.assertRaises(ValueError):
            synthesis.transfer_inventory(bad)
        bad = copy.deepcopy(state)
        bad['packet']['context']['sources'][0]['visual_observations'][0]['sector'] = 'foreign'
        with self.assertRaises(ValueError):
            synthesis.transfer_inventory(bad)


class ContextualCoreTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        base = Path(t.name)
        self.project = base/'project'
        self.run = base/'run'
        self.project.mkdir()
        self.run.mkdir(mode=0o700)
        self.case = json.loads((ROOT/'tests/fixtures/contextual-transfer-cases.json').read_text())['cases'][0]

    def cli(self,*args,data=None,ok=True):
        result = subprocess.run([sys.executable,str(CORE),'--run-dir',str(self.run),*args],
                                input=json.dumps(data) if data is not None else None,
                                text=True,capture_output=True,timeout=15)
        self.assertEqual(result.returncode==0,ok,result.stderr+result.stdout)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def prepare(self,*flags,ok=True):
        return self.cli('prepare','--project',str(self.project),'--sector','hospitality',
                        '--page-type','marketing-homepage','--intent','reserve','--section','hero',
                        '--section','forms','--brief','Synthetic booking; compare the section mechanisms.',
                        *flags,ok=ok)

    def test_opt_in_template_validates_and_persists_atomically(self):
        self.prepare('--synthesis','--contextual-transfers')
        data_path = self.run/'state.json'
        before = data_path.read_bytes()
        self.assertEqual(json.loads(before)['version'], 8)
        bad = json.loads(before)
        bad['version'] = 6
        data_path.write_text(json.dumps(bad))
        self.assertIn('F2:', self.cli('status',ok=False))
        data_path.write_bytes(before)
        template = self.cli('packet','--part','synthesis-template')['data']
        self.assertEqual([x['section'] for x in template['template']['evidence_transfers']],['hero','forms'])
        self.assertEqual(template['contextual_transfer_contract']['schema'],'morphe.synthesis.contextual-transfers/1')
        self.assertEqual(data_path.read_bytes(),before)
        base = copy.deepcopy(self.case['baseline']['submission'])
        self.cli('synthesize',data=base,ok=False)
        self.assertEqual(data_path.read_bytes(),before)
        invalid = copy.deepcopy(self.case['transfers'])
        invalid[0]['evidence'][0]['id'] = 'SRC-008'
        self.cli('synthesize',data={**base,'evidence_transfers':invalid},ok=False)
        self.assertEqual(data_path.read_bytes(),before)
        proposal = {**base,'evidence_transfers':self.case['transfers']}
        result = self.cli('synthesize',data=proposal)
        self.assertEqual(result['state'],'planned')
        self.assertEqual(result['contextual_transfer_review']['status'],'structural_checks_passed')
        self.assertFalse(result['contextual_transfer_review']['quality_verified'])
        self.assertEqual(self.cli('packet','--part','blueprint')['data'],proposal)
        (self.project/'index.html').write_text('<main><h1>Booking</h1><p>Fixture</p></main>')
        self.assertEqual(self.cli('check')['state'],'checked')
        self.assertEqual(self.cli('review',data=dict(composition='Synthetic source',content='Fixture',
                            assets='None required',interaction='Browser pending',blocking_findings=[]))['state'],'reviewed')
        finished = self.cli('finish')
        self.assertEqual(finished['state'],'candidate_pending_external_review')
        self.assertFalse(finished['completion_allowed'])

    def test_legacy_synthesis_shape_and_submission_are_unchanged(self):
        self.prepare('--synthesis')
        state = self.run/'state.json'
        before = state.read_bytes()
        self.assertEqual(json.loads(before)['version'],6)
        template = self.cli('packet','--part','synthesis-template')['data']
        self.assertNotIn('evidence_transfers',template['template'])
        self.assertNotIn('contextual_transfer_contract',template)
        self.assertEqual(state.read_bytes(),before)
        base = self.case['baseline']['submission']
        self.cli('synthesize',data={**base,'evidence_transfers':self.case['transfers']},ok=False)
        self.assertEqual(state.read_bytes(),before)
        self.assertEqual(self.cli('synthesize',data=base)['state'],'planned')

    def test_mode_is_maintainer_opt_in_and_sc01_separate(self):
        for flags in (('--contextual-transfers',),
                      ('--synthesis','--contextual-transfers','--contract-floor','missing.json')):
            with self.subTest(flags=flags):
                self.assertIn('F2:',self.prepare(*flags,ok=False))
                self.assertFalse((self.run/'state.json').exists())


if __name__ == '__main__':
    unittest.main()
