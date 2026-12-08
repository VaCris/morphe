"""Optional diagnosis browser tests; no live networking."""
import os
import unittest
from lab import lens
from lab.test_lens_browser import fixture, CONTRACT


class DiagnosisBrowserTests(unittest.TestCase):
    def evaluate(self, data, diagnosis=True):
        return lens.evaluate(data, CONTRACT, os.environ.get('MORPHE_CHROMIUM'),
                             diagnosis=diagnosis)

    def test_intermediate_figure_and_actual_clipping_ancestor(self):
        # A default figure margin is distinct from the ancestor's clip rule.
        report = self.evaluate(fixture('figure{margin:1em 40px}', stale=True))
        initial = report['measurements'][0]['diagnosis']
        sample = next(x for x in initial['geometry']['clipping_samples']
                      if x['element']['tag'] == 'img')
        chain = sample['ancestor_chain']['entries']
        self.assertEqual([x['tag'] for x in chain], ['img', 'figure', 'section'])
        self.assertEqual(chain[1]['style']['marginLeft'], '40px')
        self.assertEqual(chain[2]['style']['overflowX'], 'hidden')
        self.assertGreater(sample['outside_px']['right'], 0)
        self.assertEqual(initial['causal_status'], 'not_established')
        filtered = report['measurements'][1]['diagnosis']
        self.assertIn('unexpected_aria_selected', [x['issue'] for x in filtered['selection_issues']])

    def test_outer_scroll_boundary_crosses_requested_viewport(self):
        report = self.evaluate(fixture('@media(max-width:640px){.scroll{max-width:none;width:calc(100% + 16px)}}'))
        mobile = next(x for x in report['measurements'] if x['viewport'][0] == 320)
        geometry = mobile['diagnosis']['geometry']
        sample = next(x for x in geometry['edge_samples'] if x['element']['class_name'] == 'scroll')
        self.assertEqual(geometry['requested_width'], 320)
        self.assertGreater(sample['outside_px']['right'], 0)
        self.assertEqual(sample['element']['style']['overflowX'], 'auto')

    def test_intentional_internal_scroll_does_not_trigger_diagnosis_or_change_checks(self):
        data = fixture()
        normal = self.evaluate(data, False)
        extra = self.evaluate(data)
        self.assertEqual(normal['checks'], extra['checks'])
        self.assertEqual(normal['outcome'], extra['outcome'])
        self.assertTrue(all(x['diagnosis']['geometry'] is None for x in extra['measurements']))
        self.assertTrue(all(x['diagnosis']['selection_issues'] == [] for x in extra['measurements']))
