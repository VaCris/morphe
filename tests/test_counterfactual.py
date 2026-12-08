"""Offline tests for bounded intervention and confirmed-clipping repair policy."""
import copy
import json
import unittest
from lab import counterfactual as cf, repair
from test_repair import evidence


def spec():
    return {'goal': 'confirmed_clipping', 'variants': [
        {'id': 'margin-zero', 'selector': '.artwork', 'property': 'margin-inline', 'value': '0'}]}


def observations(clipping=6, status='pass'):
    return {'runtime': {'chromium': 'fixture'}, 'checks': [
        {'id': '390.0.overflow', 'status': status, 'expected': 390}],
        'measurements': [{'viewport': [390, 844], 'state': 'All', 'geometry': {
            'clipping_count': clipping, 'nodes': 20, 'scanned': 20,
            'image_count': 1, 'images': [{'src': 'work.svg', 'alt': 'Art',
                'natural_width': 800, 'natural_height': 640, 'width': 200, 'height': 160,
                'object_fit': 'contain', 'complete': True}]}}]}


class CounterfactualTests(unittest.TestCase):
    def test_bounded_manifest_and_memory_only_bundle(self):
        v = cf.manifest(spec())['variants'][0]
        data = {'style.css': b'.artwork{width:100%}', 'index.html': b'html'}
        variant = cf.bundle_variant(data, v)
        self.assertEqual(data['style.css'], b'.artwork{width:100%}')
        self.assertEqual(variant['style.css'], data['style.css'] + b'\n.artwork { margin-inline: 0; }\n')
        self.assertEqual(data['index.html'], variant['index.html'])

    def test_reject_unsafe_and_duplicate_manifest(self):
        for key, value in [('selector', '.a, body'), ('value', '0;display:none'),
                           ('property', 'display'), ('id', '../bad'), ('id', 'baseline')]:
            with self.subTest(key=key, value=value):
                raw = spec()
                raw['variants'][0][key] = value
                with self.assertRaises(ValueError):
                    cf.manifest(raw)
        raw = spec()
        raw['variants'].append({**raw['variants'][0], 'id': 'duplicate'})
        with self.assertRaises(ValueError):
            cf.manifest(raw)

    def test_supported_clipping_and_negative_control(self):
        before = observations()
        self.assertEqual(cf.compare_observations(before, observations(0), 'confirmed_clipping')['outcome'],
                         'hypothesis_supported_in_measured_states')
        self.assertEqual(cf.compare_observations(before, observations(), 'confirmed_clipping')['outcome'],
                         'not_supported')

    def test_reject_hidden_images_and_regressions(self):
        before = observations()
        after = observations(0)
        after['measurements'][0]['geometry']['images'][0]['width'] = 0
        self.assertEqual(cf.compare_observations(before, after, 'confirmed_clipping')['outcome'], 'not_supported')
        self.assertEqual(cf.compare_observations(before, observations(0, 'fail'), 'confirmed_clipping')['outcome'],
                         'not_supported')

    def test_failed_check_goal_and_runtime_parity(self):
        before, after = observations(0, 'fail'), observations(0)
        self.assertEqual(cf.compare_observations(before, after, 'failed_checks')['outcome'],
                         'hypothesis_supported_in_measured_states')
        after['runtime']['chromium'] = 'other'
        with self.assertRaisesRegex(ValueError, 'Runtime mismatch'):
            cf.compare_observations(before, after, 'failed_checks')

    def test_confirmed_clipping_only_repair_policy(self):
        before, after = evidence('pass', 6), evidence('pass', 0)
        after['integrity']['files']['style.css'] = 'changed'
        with self.assertRaises(ValueError):
            repair.require_repair_baseline(before)
        repair.require_repair_baseline(before, True)
        with self.assertRaises(ValueError):
            repair.require_repair_baseline(after, True)
        with self.assertRaises(ValueError):
            repair.comparison(before, after, ['style.css'])
        result = repair.comparison(before, after, ['style.css'], True)
        self.assertEqual(result['outcome'], 'candidate_pending_external_review')
        self.assertEqual(result['repaired_checks'], [])
        self.assertFalse(result['completion_allowed'])
        unchanged_clips = copy.deepcopy(after)
        unchanged_clips['measurements'][0]['geometry']['clipping_count'] = 6
        self.assertIn('confirmed_clipping_not_resolved',
                      repair.comparison(before, unchanged_clips, ['style.css'], True)['failures'])

    def test_baseline_runtime_survives_json_roundtrip(self):
        fresh = observations()
        fresh['runtime']['viewports'] = ((1440, 900), (390, 844), (320, 568))
        recorded = json.loads(json.dumps(fresh))
        self.assertNotEqual(fresh['runtime'], recorded['runtime'])
        self.assertEqual(cf.baseline_mismatches(recorded, fresh), [])
        self.assertEqual(cf.compare_observations(recorded, observations_after(fresh),
                         'confirmed_clipping')['outcome'],
                         'hypothesis_supported_in_measured_states')

    def test_replay_still_rejects_actual_differences(self):
        fresh = observations()
        fresh['runtime']['viewports'] = ((1440, 900), (390, 844), (320, 568))
        recorded = json.loads(json.dumps(fresh))
        for field in ('runtime', 'checks', 'geometry'):
            candidate = copy.deepcopy(fresh)
            if field == 'runtime':
                candidate['runtime']['viewports'] = ((1440, 900), (390, 843), (320, 568))
            elif field == 'checks':
                candidate['checks'][0]['expected'] = 391
            else:
                candidate['measurements'][0]['geometry']['clipping_count'] += 1
            with self.subTest(field=field):
                self.assertEqual(cf.baseline_mismatches(recorded, candidate), [field])


def observations_after(before):
    after = copy.deepcopy(before)
    for m in after['measurements']:
        m['geometry']['clipping_count'] = 0
    return after
