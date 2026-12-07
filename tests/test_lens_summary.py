"""Offline summary regressions; no browser or private artifacts."""
import copy
import unittest

from lab.lens_summary import summarize


def report(width=390, document=406, clipping=0, status='fail'):
    geo = {'layout': document, 'document': document, 'visual': width,
           'scale': 1, 'clipping_count': clipping,
           'clipping_candidates': [{'element': {'tag': 'img'}}] if clipping else [],
           'scroll_region_count': 1, 'broken_images': 0, 'scanned': 12, 'nodes': 12}
    return {'schema': 'LENS-v1', 'completion_allowed': False, 'outcome': status,
            'integrity_unchanged': True, 'checks': [
                {'id': '390.0.viewport', 'status': status, 'observed': document, 'expected': width},
                {'id': '390.0.overflow', 'status': status, 'observed': document, 'expected': width}],
            'measurements': [{'viewport': [width, 844], 'state': 'All', 'geometry': geo}],
            'pending': ['independent review']}


class LensSummaryTests(unittest.TestCase):
    def test_mobile_expanded_layout_preserves_recorded_failure(self):
        data = report()
        before = copy.deepcopy(data)
        result = summarize(data)
        state = result['states'][0]
        self.assertEqual(state['document_excess_px'], 16)
        self.assertEqual(state['overflow_status'], 'fail')
        self.assertEqual(state['viewport_status'], 'fail')
        self.assertEqual(result['check_counts'], {'pass': 0, 'fail': 2, 'blocked': 0})
        self.assertEqual(result['nonpassing_checks']['overflow'][0]['id'], '390.0.overflow')
        self.assertFalse(result['completion_allowed'])
        self.assertEqual(before, data)

    def test_scroll_and_clipping_do_not_relabel_a_pass(self):
        result = summarize(report(document=390, clipping=6, status='pass'))
        self.assertEqual(result['outcome'], 'pass')
        self.assertTrue(result['clipping_review_required'])
        self.assertEqual(result['clipping_observations'], 6)
        self.assertEqual(result['states'][0]['scroll_regions'], 1)
        self.assertEqual(result['first_clipping_example']['candidate']['element']['tag'], 'img')
        self.assertFalse(result['completion_allowed'])

    def test_blocked_report_retains_refusal_without_geometry(self):
        result = summarize({'schema': 'LENS-v1', 'completion_allowed': False,
                            'outcome': 'blocked', 'error': 'Evidence unavailable'})
        self.assertEqual(result['outcome'], 'blocked')
        self.assertEqual(result['error'], 'Evidence unavailable')
        self.assertIsNone(result['clipping_review_required'])
        self.assertEqual(result['states'], [])

    def test_reject_approval_inconsistent_outcome_or_duplicate_check(self):
        for mutation in ('approval', 'outcome', 'duplicate', 'missing_geometry'):
            data = report()
            if mutation == 'approval':
                data['completion_allowed'] = True
            elif mutation == 'outcome':
                data['outcome'] = 'pass'
            elif mutation == 'duplicate':
                data['checks'].append(data['checks'][0])
            else:
                data['measurements'] = []
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                summarize(data)
