"""Offline orchestration decisions and evidence checks."""
import copy
import tempfile
import unittest
from pathlib import Path

from lab import counterfactual as cf, materialize as mat, orchestrate as orch
from test_repair import evidence
import test_materialize


class OrchestrationTests(unittest.TestCase):
    def test_healthy_is_not_blocked(self):
        self.assertEqual(orch.triage(evidence('pass', 0)),
                         'no_repair_needed_in_measured_states')

    def test_clipping_needs_confirmation(self):
        self.assertEqual(orch.triage(evidence('pass', 6)), 'clipping_review_required')
        self.assertEqual(orch.triage(evidence('fail', 6)), 'clipping_review_required')
        self.assertEqual(orch.triage(evidence('pass', 6), True), 'evaluate')
        with self.assertRaises(ValueError):
            orch.triage(evidence('pass', 0), True)

    def test_failed_checks_and_multiple_options(self):
        self.assertEqual(orch.triage(evidence('fail', 0)), 'evaluate')
        self.assertEqual(orch.decision([]), 'no_supported_intervention')
        self.assertEqual(orch.decision([{}]), 'intervention_supported')
        self.assertEqual(orch.decision([{}, {}]), 'multiple_supported_interventions')

    def records(self, directory, supported=True):
        fixture = test_materialize.MaterializationTests()
        fixture.setUp()
        summary = copy.deepcopy(fixture.summary)
        record = copy.deepcopy(fixture.record)
        manifest = summary['manifest']
        summary['manifest_sha256'] = 'manifest-pin'
        if not supported:
            record['observations'] = copy.deepcopy(fixture.reference)
            summary['variants']['margin-zero'] = cf.compare_observations(
                fixture.reference, record['observations'], 'confirmed_clipping')
            summary['outcome'] = 'not_supported'
        (directory / 'baseline').mkdir()
        (directory / 'margin-zero').mkdir()
        mat.write_json(directory / 'baseline' / 'observations.json', {
            'schema': 'MORPHE-counterfactual-observations-v2', 'completion_allowed': False,
            'intervention': None, 'bundle_sha256': mat.fingerprints(fixture.data),
            'observations': fixture.reference})
        mat.write_json(directory / 'margin-zero' / 'observations.json', record)
        return (fixture.reference, 'reference', fixture.data, fixture.integrity,
                summary, directory, manifest, 'manifest-pin', True)

    def test_supported_record_is_recomputed_and_pinned(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp).resolve()
            args = self.records(directory)
            options = orch.verified_options(*args)
            self.assertEqual(len(options), 1)
            self.assertEqual(options[0]['intervention']['id'], 'margin-zero')
            self.assertEqual(options[0]['variant_sha256'],
                             mat.digest((directory / 'margin-zero' / 'observations.json').read_bytes()))

    def test_refuted_intervention_is_not_an_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(orch.verified_options(*self.records(Path(tmp).resolve(), False)), [])

    def test_missing_variant_or_wrong_manifest_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.records(Path(tmp).resolve())
            args[4]['manifest_sha256'] = 'wrong'
            with self.assertRaisesRegex(ValueError, 'evidence mismatch'):
                orch.verified_options(*args)
            args[4]['manifest_sha256'] = 'manifest-pin'
            args[4]['variants'].clear()
            with self.assertRaisesRegex(ValueError, 'Incomplete'):
                orch.verified_options(*args)

    def test_forged_supported_label_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.records(Path(tmp).resolve(), False)
            args[4]['variants']['margin-zero']['outcome'] = 'hypothesis_supported_in_measured_states'
            args[4]['outcome'] = 'hypothesis_supported_in_measured_states'
            with self.assertRaisesRegex(ValueError, 'Variant comparison mismatch'):
                orch.verified_options(*args)
