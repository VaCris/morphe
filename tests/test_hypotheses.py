"""Offline hypothesis proposals with synthetic, renamed DOM nodes."""
import copy
import unittest

from lab import hypotheses as hyp
from test_repair import evidence


def node(name, left, right, margin='0px', minimum='0px', display='block'):
    return {'tag': 'div', 'id': '', 'class_name': name,
            'rect': {'left': left, 'right': right, 'width': right - left},
            'style': {'marginLeft': margin, 'marginRight': margin,
                      'minWidth': minimum, 'display': display}}


def report(chain, clipping=False, repeated=1):
    r = evidence('pass' if clipping else 'fail', 1 if clipping else 0)
    if not clipping:
        r['checks'][1]['status'] = 'fail'
        r['checks'][2]['status'] = 'pass'
    sample = {'ancestor_chain': {'entries': chain, 'truncated': False}, 'x': True}
    r['measurements'][0]['diagnosis'] = {'schema': 'LENS-diagnosis-v1',
        'geometry': {'nodes': 10, 'scanned': 10,
                     'clipping_samples': [sample]*repeated if clipping else [],
                     'edge_samples': [] if clipping else [sample]*repeated}}
    return r


class HypothesisTests(unittest.TestCase):
    def test_positive_margin_requires_explicit_clipping_confirmation(self):
        r = report([node('art', 40, 320), node('frame', 40, 320, '40px'),
                    node('card', 0, 280)], True)
        with self.assertRaises(ValueError):
            hyp.propose(r)
        result = hyp.propose(r, True)
        self.assertEqual(result['manifest']['variants'], [{'id': 'hypothesis-1',
            'selector': '.frame', 'property': 'margin-inline', 'value': '0'}])
        self.assertFalse(result['completion_allowed'])
        self.assertEqual(result['hypotheses'][0]['causal_status'], 'not_established')

    def test_negative_margin_at_outer_boundary(self):
        r = report([node('records', -16, 406, '-16px'), node('outer', 0, 390)])
        self.assertEqual(hyp.propose(r)['manifest']['variants'][0]['selector'], '.records')
        self.assertEqual(hyp.propose(r)['manifest']['variants'][0]['property'], 'margin-inline')

    def test_flex_grid_minimum_from_parent_context(self):
        for display in ('flex', 'grid', 'inline-flex', 'inline-grid'):
            with self.subTest(display=display):
                r = report([node('panel', 14, 716, minimum='auto'),
                            node('wrapper', 14, 376, display=display)])
                result = hyp.propose(r)
                self.assertEqual(result['manifest']['variants'][0]['selector'], '.panel')
                self.assertEqual(result['manifest']['variants'][0]['property'], 'min-width')

    def test_duplicate_samples_are_not_independent_support(self):
        r = report([node('panel', -16, 406, '-16px'), node('outer', 0, 390)], repeated=8)
        result = hyp.propose(r)
        self.assertEqual(len(result['hypotheses']), 1)
        self.assertEqual(result['hypotheses'][0]['distinct_state_support'], 1)

    def test_no_geometry_or_unsupported_semantics_abstain(self):
        r = evidence()
        self.assertEqual(hyp.propose(r)['reason'], 'unsupported_failed_checks')
        r['checks'][2]['status'] = 'pass'
        r['checks'][1]['status'] = 'fail'
        self.assertEqual(hyp.propose(r)['reason'], 'no_diagnostic_geometry')

    def test_no_guess_for_ambiguous_selector_or_non_crossing_box(self):
        for child in (node('a b', -16, 406, '-16px'), node('a', 10, 380, '-16px')):
            r = report([child, node('outer', 0, 390)])
            self.assertIsNone(hyp.propose(r)['manifest'])

    def test_incomplete_diagnostic_scan_blocks(self):
        r = report([node('panel', -16, 406, '-16px'), node('outer', 0, 390)])
        r['measurements'][0]['diagnosis']['geometry']['scanned'] = 9
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            hyp.propose(r)

    def test_bounded_deterministic_proposals_without_mutation(self):
        r = report([node('panel', -16, 406, '-16px'), node('outer', 0, 390)])
        geo = r['measurements'][0]['diagnosis']['geometry']
        template = geo['edge_samples'][0]
        geo['edge_samples'] = []
        for i in reversed(range(6)):
            sample = copy.deepcopy(template)
            sample['ancestor_chain']['entries'][0]['class_name'] = 'panel-' + str(i)
            geo['edge_samples'].append(sample)
        old = copy.deepcopy(r)
        result = hyp.propose(r)
        self.assertEqual(r, old)
        self.assertEqual(result['distinct_candidates'], 6)
        self.assertTrue(result['truncated'])
        self.assertEqual([v['selector'] for v in result['manifest']['variants']],
                         ['.panel-0', '.panel-1', '.panel-2', '.panel-3'])
