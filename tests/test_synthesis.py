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

if __name__ == '__main__': unittest.main()
