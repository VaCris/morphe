"""Opt-in counterfactual rendered tests using trusted synthetic fixtures."""
import os
import json
import unittest
from lab import counterfactual as cf, lens
from lab.test_lens_browser import CONTRACT, fixture


class CounterfactualBrowserTests(unittest.TestCase):
    def evaluate(self, data):
        return lens.evaluate(data, CONTRACT, os.environ.get('MORPHE_CHROMIUM'))

    def test_margin_intervention_and_negative_control(self):
        data = fixture('figure{margin:1em 40px;overflow:hidden}')
        baseline = self.evaluate(data)
        recorded = json.loads(json.dumps(baseline))
        self.assertEqual(cf.baseline_mismatches(recorded, baseline), [])
        negative = self.evaluate(cf.bundle_variant(data, {
            'selector': 'figure', 'property': 'overflow', 'value': 'visible'}))
        positive = self.evaluate(cf.bundle_variant(data, {
            'selector': 'figure', 'property': 'margin-inline', 'value': '0'}))
        self.assertEqual(cf.compare_observations(baseline, negative, 'confirmed_clipping')['outcome'],
                         'not_supported')
        self.assertEqual(cf.compare_observations(baseline, positive, 'confirmed_clipping')['outcome'],
                         'hypothesis_supported_in_measured_states')
        self.assertIn(b'margin:1em 40px', data['style.css'])
