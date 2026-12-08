"""Exact diagnostic classification, independent of Chromium."""
import unittest
from lab.lens_diagnosis import selection_issues


class DiagnosisTests(unittest.TestCase):
    def test_stale_and_redundant_attributes_are_distinct(self):
        check = {'status': 'fail', 'expected': 'Identity', 'observed': {
            'All': {'native': True, 'pressed': 'true', 'selected': 'false'},
            'Identity': {'native': True, 'pressed': 'false', 'selected': 'true'}}}
        issues = selection_issues(check)
        self.assertEqual([(x['control'], x['issue']) for x in issues], [
            ('All', 'pressed_mismatch'), ('All', 'unexpected_aria_selected'),
            ('Identity', 'pressed_mismatch'), ('Identity', 'unexpected_aria_selected')])
        check['observed']['All']['pressed'] = 'false'
        check['observed']['Identity']['pressed'] = 'true'
        self.assertEqual([x['issue'] for x in selection_issues(check)],
                         ['unexpected_aria_selected', 'unexpected_aria_selected'])

    def test_missing_controls_and_no_failure(self):
        self.assertEqual(selection_issues(None), [])
        self.assertEqual(selection_issues({'status': 'pass'}), [])
        self.assertEqual(selection_issues({'status': 'fail', 'expected': 'All',
                         'observed': {'All': None}}),
                         [{'control': 'All', 'issue': 'missing_duplicate_or_hidden'}])
