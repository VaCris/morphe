"""Bounded iteration with measured fixture observations; no browser or source writes."""
import copy
import unittest
from unittest.mock import patch

from lab import iterate as it, hypotheses
from test_progress import observations

A = {'id': 'hypothesis-1', 'selector': '.panel', 'property': 'min-width', 'value': '0'}
B = {'id': 'hypothesis-2', 'selector': '.scroll', 'property': 'margin-inline', 'value': '0'}


def proposal(*variants):
    return {'outcome': 'proposed', 'manifest': {'goal': 'failed_checks', 'variants': list(variants)}}


class IterationTests(unittest.TestCase):
    def setUp(self):
        self.data = {'index.html': b'html', 'style.css': b'css', 'script.js': b'js'}
        self.root = observations()

    def render(self, bundle, label):
        css = bundle['style.css']
        return observations((390 if b'min-width: 0' in css else 718,
                             320 if b'margin-inline: 0' in css else 335))

    def test_repropose_after_partial_and_complete_root(self):
        original = copy.deepcopy(self.data)
        with patch.object(hypotheses, 'propose_experimental_geometry',
                          side_effect=[proposal(A, B), proposal(B)]) as propose:
            result = it.search(self.data, self.root, self.render)
        self.assertEqual(result['outcome'], 'complete_in_measured_states')
        self.assertEqual(result['evaluations'], 3)
        self.assertEqual(len(result['rounds']), 2)
        self.assertEqual([x['intervention'] for x in result['selected']], [A, B])
        self.assertEqual(propose.call_args_list[1].args[0]['measurements'][0]['geometry']['document'], 390)
        self.assertEqual(self.data, original)
        self.assertFalse(result['completion_allowed'])
        self.assertFalse(result['write_authorized'])

    def test_round_limit_keeps_partial_experimental_only(self):
        with patch.object(hypotheses, 'propose_experimental_geometry', return_value=proposal(A, B)):
            result = it.search(self.data, self.root, self.render, max_rounds=1)
        self.assertEqual(result['outcome'], 'round_limit_reached')
        self.assertEqual(result['final_comparison']['outcome'], 'partial_progress')
        self.assertEqual(result['materialization'], 'not_authorized')

    def test_evaluation_limit_does_not_exceed_budget(self):
        with patch.object(hypotheses, 'propose_experimental_geometry', return_value=proposal(A, B)):
            result = it.search(self.data, self.root, self.render, max_evaluations=1)
        self.assertEqual(result['outcome'], 'evaluation_limit_reached')
        self.assertEqual(result['evaluations'], 1)

    def test_no_progress_and_regression_not_selected(self):
        for observed, expected in [(self.root, 'no_progress'), (observations((390, 350)), 'rejected_regression')]:
            with self.subTest(expected=expected), patch.object(
                    hypotheses, 'propose_experimental_geometry', return_value=proposal(A)):
                result = it.search(self.data, self.root, lambda *_: observed)
                self.assertEqual(result['outcome'], 'no_progress')
                self.assertEqual(result['rounds'][0]['variants'][0]['outcome'], expected)
                self.assertEqual(result['selected'], [])

    def test_previously_applied_intervention_not_repeated(self):
        with patch.object(hypotheses, 'propose_experimental_geometry', return_value=proposal(A)):
            result = it.search(self.data, self.root, self.render)
        self.assertEqual(result['outcome'], 'no_progress')
        self.assertEqual(result['evaluations'], 1)
        self.assertEqual(result['rounds'][1]['variants'][0]['outcome'], 'already_applied')

    def test_healthy_and_abstention_do_not_render(self):
        def never(*args):
            self.fail('Unexpected rendering')
        self.assertEqual(it.search(self.data, observations((390, 320)), never)['outcome'],
                         'no_repair_needed_in_measured_states')
        with patch.object(hypotheses, 'propose_experimental_geometry',
                          return_value={'outcome': 'no_hypothesis'}):
            self.assertEqual(it.search(self.data, self.root, never)['outcome'], 'abstained')

    def test_invalid_limits_and_semantic_failures_refused(self):
        for kwargs in ({'max_rounds': 0}, {'max_rounds': 5}, {'max_evaluations': 17},
                       {'max_evaluations': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                it.search(self.data, self.root, self.render, **kwargs)
        root = copy.deepcopy(self.root)
        root['checks'][2]['status'] = 'fail'
        with self.assertRaisesRegex(ValueError, 'Unsupported baseline'):
            it.search(self.data, root, self.render)

    def test_experimental_hypotheses_refuse_unreviewed_clipping_and_healthy(self):
        for root in (observations((390, 320)), observations()):
            if root['outcome'] == 'fail':
                root['measurements'][0]['geometry']['clipping_count'] = 1
            with self.assertRaises(ValueError):
                hypotheses.propose_experimental_geometry(root)
