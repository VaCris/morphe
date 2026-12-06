import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import synthesis as s


def sample():
    return {'alternatives': [{'name': 'Table first', 'layout': 'Table above trend', 'benefit': 'Find degraded service early', 'tradeoff': 'Trend below fold'}, {'name': 'Split detail', 'layout': 'Table beside trend', 'benefit': 'Compare context simultaneously', 'tradeoff': 'Requires wider screen'}], 'selected': 'Table first', 'selection_reason': 'Identification precedes investigation in the task', 'blueprint': {k: 'Concrete proposed ' + k for k in s.BLUEPRINT_FIELDS}, 'pattern_decisions': {'PAT-010': {'use': False, 'reason': 'Four records fit a single table and explicit time scope'}}, 'technical_commitments': []}


class SynthesisTests(unittest.TestCase):
    def test_valid_rejection_and_plan_projection(self):
        data = sample()
        plan = s.validate(data, ['PAT-010'])
        self.assertEqual(plan['layout'], data['blueprint']['layout'])
        self.assertFalse(plan['pattern_decisions']['PAT-010']['use'])
        self.assertNotIn('visual_system', plan)

    def test_placeholder_rejected(self):
        for reason in ('Not used', ' NOT USED. ', 'No aplica', 'TBD', '   '):
            data = sample(); data['pattern_decisions']['PAT-010']['reason'] = reason
            with self.assertRaisesRegex(ValueError, 'CR-006'):
                s.validate(data, ['PAT-010'])

    def test_missing_or_invented_candidate(self):
        for ids in ([], ['PAT-999'], ['PAT-010','PAT-011']):
            with self.assertRaisesRegex(ValueError, 'CR-006'):
                s.validate(sample(), ids)

    def test_no_matches_does_not_force_pattern(self):
        data = sample(); data['pattern_decisions'] = {}
        self.assertEqual(s.validate(data, [])['pattern_decisions'], {})

    def test_duplicate_layout(self):
        data = sample(); data['alternatives'][1]['layout'] = 'TABLE ABOVE TREND!'
        with self.assertRaisesRegex(ValueError, 'different layout'):
            s.validate(data, ['PAT-010'])

    def test_invalid_selection_and_alternative_count(self):
        data = sample(); data['selected'] = 'Unknown'
        with self.assertRaisesRegex(ValueError, 'select an exact'):
            s.validate(data, ['PAT-010'])
        data = sample(); data['alternatives'].pop()
        with self.assertRaisesRegex(ValueError, 'two or three'):
            s.validate(data, ['PAT-010'])

    def test_incomplete_blueprint(self):
        data = sample(); del data['blueprint']['initial_state']
        with self.assertRaisesRegex(ValueError, 'Blueprint'):
            s.validate(data, ['PAT-010'])

    def test_template_uses_actual_context_and_gaps(self):
        state = {'brief':'Synthetic', 'files':['index.html'], 'required_text':[], 'candidates':[], 'packet':{'context':{'query':{'sector':'test'}},'patterns':{'hero':{'patterns':[]}}}}
        packet = s.template(state)
        self.assertEqual(packet['sections_without_matches'], ['hero'])
        self.assertEqual(packet['template']['pattern_decisions'], {})
        self.assertEqual(packet['template']['blueprint']['initial_state'], '')
        self.assertEqual(packet['context'], {'sector':'test'})

    def test_template_preserves_observation_provenance_without_changing_submission(self):
        pattern = {key: 'proposal' for key in ('id', 'section', 'purpose', 'wide', 'narrow', 'limits')}
        pattern.update(id='PAT-008', section='gallery', implementation=['Candidate geometry'],
                       contraindications=['Small catalog'], checks=['Inspect narrow layout'],
                       missing_viewports=['wide', 'narrow'],
                       evidence=[{'id': 'VIS-008', 'source_url': 'https://example.invalid/work',
                                  'capture_source_url': 'https://example.invalid/crop',
                                  'evidence': 'screenshot_preview', 'viewport': 'unknown',
                                  'observation': 'Repeated visual groups', 'limits': 'No live test'}])
        state = {'brief': 'Synthetic', 'files': ['index.html'], 'required_text': [],
                 'candidates': ['PAT-008'], 'packet': {'context': {'query': {}},
                 'patterns': {'gallery': {'patterns': [pattern]}}}}
        packet = s.template(state)
        self.assertEqual(packet['candidates'][0]['evidence'], pattern['evidence'])
        self.assertEqual(packet['candidates'][0]['implementation'], pattern['implementation'])
        self.assertEqual(packet['candidates'][0]['missing_viewports'], ['wide', 'narrow'])
        self.assertTrue(packet['direction_guidance'])
        self.assertEqual(set(packet['template']), set(sample()))
        self.assertEqual(packet['template']['alternatives'][0], {k: '' for k in s.ALTERNATIVE_FIELDS})
        self.assertNotIn('direction_guidance', packet['template'])

    def test_context_retains_text_only_reference_without_inventing_pattern(self):
        source = {'reference_id': 'REF-020', 'source_url': 'https://example.invalid/corporate',
                  'reference_kind': 'public-page',
                  'text_observation': {'id': 'REF-020', 'evidence': 'text_extract',
                                       'observation': 'Service information precedes contact',
                                       'limits': 'No visual inspection'},
                  'visual_observations': [], 'missing_viewports': ['wide', 'narrow']}
        state = {'brief': 'Synthetic', 'files': ['index.html'], 'required_text': [],
                 'candidates': [], 'packet': {'context': {'query': {}, 'status': 'matches_found',
                 'sources': [source], 'limits': ['Exact context only']},
                 'patterns': {'hero': {'patterns': []}}}}
        packet = s.template(state)
        self.assertEqual(packet['reference_context']['sources'], [
            {**source, 'visual_ids_in_candidates': []}])
        self.assertEqual(packet['reference_context']['limits'], ['Exact context only'])
        self.assertEqual(packet['candidate_ids'], [])
        self.assertEqual(packet['sections_without_matches'], ['hero'])
        self.assertEqual(packet['template']['pattern_decisions'], {})

    def test_context_preserves_unpatterned_visual_provenance_without_duplication(self):
        covered = {'id': 'VIS-001', 'evidence': 'screenshot', 'viewport': 'wide'}
        preview = {'id': 'VIS-002', 'evidence': 'screenshot_preview', 'viewport': 'unknown',
                   'capture_source_url': 'https://example.invalid/preview',
                   'observation': 'Visible hierarchy', 'limits': 'Viewport unknown'}
        source = {'reference_id': 'REF-001', 'source_url': 'https://example.invalid/work',
                  'reference_kind': 'public-page', 'text_observation': None,
                  'visual_observations': [covered, preview], 'missing_viewports': ['narrow']}
        context = {'status': 'matches_found', 'sources': [source]}
        original = copy.deepcopy(context)
        result = s.reference_context(context, [{'evidence': [covered]}])
        self.assertEqual(result['sources'][0]['visual_ids_in_candidates'], ['VIS-001'])
        self.assertEqual(result['sources'][0]['visual_observations'], [preview])
        self.assertIsNone(result['sources'][0]['text_observation'])
        self.assertEqual(result['sources'][0]['missing_viewports'], ['narrow'])
        self.assertEqual(context, original)

    def test_context_no_matches_does_not_fabricate_evidence(self):
        self.assertEqual(s.reference_context({'status': 'no_matches', 'sources': []}, []),
                         {'status': 'no_matches', 'sources': [], 'limits': []})



    def test_protected_inputs_bounded_inventory_has_no_inferred_metadata(self):
        state = {'protect': ['assets'], 'protected_baseline': {
            'assets': 'directory', 'assets/missing.svg': None,
            **{f'assets/{n:02}.svg': 'digest' for n in range(30)}
        }}
        original = copy.deepcopy(state)
        result = s.protected_inputs(state)
        self.assertEqual(result['declared_roots'], ['assets'])
        self.assertEqual(result['file_count'], 30)
        self.assertEqual(result['sample_paths'], [f'assets/{n:02}.svg' for n in range(24)])
        self.assertEqual(result['omitted_count'], 6)
        self.assertIn('dimensions', result['limits'])
        self.assertNotIn('aspect_ratio', result)
        self.assertEqual(state, original)

    def test_composition_guidance_preserves_existing_submission_and_no_match(self):
        state = {'brief': 'Synthetic task', 'files': ['index.html'], 'required_text': [],
                 'candidates': [], 'packet': {'context': {'query': {}},
                 'patterns': {'table': {'patterns': []}}}}
        packet = s.template(state)
        self.assertEqual(packet['protected_inputs']['file_count'], 0)
        self.assertEqual(packet['protected_inputs']['sample_paths'], [])
        guidance = packet['composition_guidance']
        for key in ('before_synthesis', 'alternatives.layout', 'selection_reason',
                    'blueprint.layout', 'blueprint.media', 'blueprint.typography',
                    'blueprint.responsive', 'blueprint.initial_state', 'blueprint.verification'):
            self.assertTrue(guidance[key])
        self.assertIn('observed intrinsic proportions or unknown', guidance['blueprint.media'])
        self.assertIn('result count', guidance['blueprint.layout'])
        self.assertIn('matched wide/narrow', guidance['blueprint.verification'])
        self.assertEqual(set(packet['template']), set(sample()))
        self.assertEqual(packet['template']['blueprint'], {k: '' for k in s.BLUEPRINT_FIELDS})
        self.assertEqual(packet['template']['pattern_decisions'], {})
        self.assertEqual(packet['sections_without_matches'], ['table'])

if __name__ == '__main__': unittest.main()
