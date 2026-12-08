"""Offline validation of the evidence-to-materialization boundary."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from lab import counterfactual as cf, materialize as mat
from test_repair import evidence


class MaterializationTests(unittest.TestCase):
    def setUp(self):
        self.data = {'index.html': b'<html/>', 'style.css': b'.art{width:100%}',
                     'script.js': b'// fixture'}
        self.reference = evidence('pass', 6)
        self.reference['integrity']['files'] = mat.fingerprints(self.data)
        self.reference['integrity']['protected'] = {}
        self.reference['measurements'][0]['geometry'].update(image_count=0, images=[])
        for check in self.reference['checks']:
            check['expected'] = 390 if check['id'].endswith(('viewport', 'overflow')) else 'All'
        self.integrity = copy.deepcopy(self.reference['integrity'])
        self.variant = {'id': 'margin-zero', 'selector': '.art',
                        'property': 'margin-inline', 'value': '0'}
        self.after = copy.deepcopy(self.reference)
        self.after['measurements'][0]['geometry']['clipping_count'] = 0
        self.record = {'schema': 'MORPHE-counterfactual-observations-v2',
                       'completion_allowed': False, 'intervention': self.variant,
                       'bundle_sha256': mat.fingerprints(cf.bundle_variant(self.data, self.variant)),
                       'observations': self.after}
        self.summary = {'schema': cf.SCHEMA, 'completion_allowed': False,
                        'outcome': 'hypothesis_supported_in_measured_states',
                        'reference_report_sha256': 'reference', 'reference_integrity': self.integrity,
                        'contract_sha256': self.reference['contract_sha256'],
                        'original_unchanged': True, 'baseline_reproduced': True,
                        'baseline_mismatches': [],
                        'manifest': {'goal': 'confirmed_clipping', 'variants': [self.variant]},
                        'variants': {'margin-zero': cf.compare_observations(
                            self.reference, self.after, 'confirmed_clipping')}}

    def validate(self, variant_id='margin-zero', confirmed=True):
        return mat.validated_intervention(
            self.reference, 'reference', self.data, self.integrity,
            self.summary, self.record, variant_id, confirmed)

    def test_exact_intervention_and_only_css_changes(self):
        original = copy.deepcopy(self.data)
        intervention, patched = self.validate()
        self.assertEqual(intervention, self.variant)
        self.assertEqual(self.data, original)
        self.assertEqual(patched['style.css'], original['style.css'] + cf.css(self.variant))
        self.assertEqual({k for k in patched if patched[k] != original[k]}, {'style.css'})

    def test_stale_or_unreproduced_baseline_refused(self):
        for key, value in [('reference_report_sha256', 'wrong'), ('baseline_reproduced', False),
                           ('original_unchanged', False), ('baseline_mismatches', ['geometry'])]:
            with self.subTest(key=key):
                old = self.summary[key]
                self.summary[key] = value
                with self.assertRaises(ValueError):
                    self.validate()
                self.summary[key] = old

    def test_explicit_variant_and_clipping_authorization(self):
        with self.assertRaises(ValueError):
            self.validate('unknown')
        with self.assertRaises(ValueError):
            self.validate(confirmed=False)

    def test_bundle_hash_mismatch_refused(self):
        self.record['bundle_sha256']['style.css'] = 'different'
        with self.assertRaisesRegex(ValueError, 'Exact tested bundle'):
            self.validate()

    def test_unsupported_result_not_accepted_by_pass_label(self):
        self.after['measurements'][0]['geometry']['clipping_count'] = 6
        with self.assertRaisesRegex(ValueError, 'recomputed observations'):
            self.validate()

    def test_manifest_intervention_validation_remains_strict(self):
        self.variant['value'] = '0;display:none'
        with self.assertRaises(ValueError):
            self.validate()

    def test_pinned_evidence_requires_exact_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve() / 'evidence.json'
            path.write_text(json.dumps({'example': True}), encoding='utf-8')
            expected = mat.digest(path.read_bytes())
            self.assertEqual(mat.pinned_json(path, expected), {'example': True})
            path.write_text(json.dumps({'example': False}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'Pinned evidence hash mismatch'):
                mat.pinned_json(path, expected)
