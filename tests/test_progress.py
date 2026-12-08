"""Partial progress tests: strict acceptance is unchanged."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from lab import progress as p
from lab.functional import digest


def observations(widths=(718, 335)):
    checks, measurements = [], []
    for w, actual in zip((390, 320), widths):
        for suffix in ('viewport', 'overflow'):
            checks.append({'id': f'{w}.0.{suffix}', 'status': 'pass' if actual == w else 'fail',
                           'expected': w, 'observed': actual})
        checks.append({'id': f'{w}.0.items', 'status': 'pass',
                       'expected': {'A': 1}, 'observed': {'A': 1}})
        measurements.append({'viewport': [w, 844], 'state': 'All', 'geometry': {
            'layout': actual, 'document': actual, 'visual': w, 'scale': 1,
            'clipping_count': 0, 'broken_images': 0, 'nodes': 20, 'scanned': 20,
            'image_count': 1, 'images': [{'src': 'work.svg', 'alt': 'Art',
                'natural_width': 800, 'natural_height': 640, 'width': 200, 'height': 160,
                'object_fit': 'contain', 'complete': True}]}})
    return {'outcome': 'pass' if widths == (390, 320) else 'fail',
            'runtime': {'chromium': 'fixture'}, 'checks': checks,
            'measurements': measurements, 'denied_requests': []}


def record(obs, css='b'):
    return {'schema': p.RECORD_SCHEMA, 'completion_allowed': False,
            'bundle_sha256': {'index.html': 'a'*64, 'style.css': css*64, 'script.js': 'c'*64},
            'observations': obs}


class ProgressTests(unittest.TestCase):
    def test_both_orders_and_strict_policy(self):
        root, final = observations(), observations((390, 320))
        for partial in (observations((390, 335)), observations((718, 320))):
            with self.subTest(partial=partial['checks']):
                result = p.compare(root, partial)
                self.assertEqual(result['outcome'], 'partial_progress')
                self.assertEqual(result['strict_counterfactual_outcome'], 'not_supported')
                self.assertFalse(result['completion_allowed'])
                self.assertEqual(result['materialization'], 'not_authorized')
                self.assertEqual(p.compare(partial, final)['outcome'], 'complete_in_measured_states')
        self.assertEqual(p.compare(root, final)['outcome'], 'complete_in_measured_states')

    def test_no_progress_and_reintroduced_failure(self):
        root = observations()
        self.assertEqual(p.compare(root, root)['outcome'], 'no_progress')
        self.assertEqual(p.compare(observations((390, 320)), root)['outcome'], 'rejected_regression')

    def test_same_failure_count_can_hide_regression(self):
        a, b = observations((390, 335)), observations((718, 320))
        result = p.compare(a, b)
        self.assertEqual(result['outcome'], 'rejected_regression')
        self.assertEqual(len(result['repaired_checks']), 2)
        self.assertEqual(len(result['regressions']), 2)

    def test_partial_repair_with_worse_unresolved_geometry_rejected(self):
        result = p.compare(observations(), observations((390, 350)))
        self.assertEqual(result['outcome'], 'rejected_regression')
        self.assertEqual(len(result['repaired_checks']), 2)
        self.assertEqual(len(result['severity_regressions']), 1)

    def test_non_geometry_observation_change_rejected(self):
        after = observations((390, 320))
        after['checks'][2]['observed'] = {'A': 2}
        self.assertEqual(p.compare(observations(), after)['outcome'], 'rejected_regression')

    def test_image_clip_and_request_regressions(self):
        for defect in ('image', 'clip', 'broken', 'request'):
            after = observations((390, 320))
            g = after['measurements'][0]['geometry']
            if defect == 'image':
                g['images'][0]['width'] = 0
            elif defect == 'clip':
                g['clipping_count'] = 1
            elif defect == 'broken':
                g['broken_images'] = 1
            else:
                after['denied_requests'] = ['https://example.invalid/']
            with self.subTest(defect=defect):
                self.assertEqual(p.compare(observations(), after)['outcome'], 'rejected_regression')

    def test_unsupported_baseline_and_incomplete_scan_blocked(self):
        for defect in ('selection', 'clip', 'scan', 'nan', 'blocked', 'outcome'):
            before = observations()
            g = before['measurements'][0]['geometry']
            if defect == 'selection':
                before['checks'][2]['status'] = 'fail'
            elif defect == 'clip':
                g['clipping_count'] = 1
            elif defect == 'scan':
                g['scanned'] = 19
            elif defect == 'nan':
                g['scale'] = float('nan')
            elif defect == 'blocked':
                before['checks'][0]['status'] = 'blocked'
            else:
                before['outcome'] = 'pass'
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                p.compare(before, observations((390, 320)))

    def test_noncomparable_coverage_expectations_runtime_blocked(self):
        for defect in ('coverage', 'expected', 'runtime', 'state'):
            after = observations((390, 320))
            if defect == 'coverage':
                after['checks'].pop()
            elif defect == 'expected':
                after['checks'][0]['expected'] = 999
            elif defect == 'runtime':
                after['runtime']['chromium'] = 'other'
            else:
                after['measurements'][0]['state'] = 'Other'
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                p.compare(observations(), after)

    def test_bundle_scope_and_real_css_change_required(self):
        a = record(observations())
        b = record(observations((390, 320)), 'd')
        original = copy.deepcopy((a, b))
        self.assertEqual(p.compare_records(a, b)['outcome'], 'complete_in_measured_states')
        self.assertEqual((a, b), original)
        b['bundle_sha256']['style.css'] = a['bundle_sha256']['style.css']
        with self.assertRaisesRegex(ValueError, 'without CSS change'):
            p.compare_records(a, b)
        b['bundle_sha256']['index.html'] = 'f'*64
        with self.assertRaisesRegex(ValueError, 'Non-CSS'):
            p.compare_records(a, b)

    def test_pinned_record_requires_exact_bytes_and_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'record.json'
            raw = json.dumps(record(observations())).encode()
            path.write_bytes(raw)
            self.assertEqual(p.load_record(path, digest(raw)), json.loads(raw))
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                p.load_record(path, 'wrong')
            wrong = json.loads(raw)
            wrong['completion_allowed'] = True
            path.write_text(json.dumps(wrong))
            with self.assertRaisesRegex(ValueError, 'Experimental'):
                p.load_record(path, digest(path.read_bytes()))
