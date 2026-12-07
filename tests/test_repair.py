"""Offline repair comparison tests using synthetic recorded observations."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from lab import repair


def evidence(status='fail', clipping=6):
    return {'schema': 'LENS-v1', 'outcome': status, 'completion_allowed': False,
            'integrity_unchanged': True,
            'integrity': {'files': {name: 'old-' + name for name in repair.lens.FILES},
                          'protected': {'assets': 'directory', 'assets/work.svg': 'asset'}},
            'contract_sha256': 'contract', 'runtime': {'chromium': 'fixture'},
            'checks': [{'id': '390.0.viewport', 'status': 'pass'},
                       {'id': '390.0.overflow', 'status': 'pass'},
                       {'id': '390.0.selection', 'status': status}],
            'measurements': [{'viewport': [390, 844], 'state': 'All',
                'geometry': {'layout': 390, 'document': 390, 'visual': 390,
                    'scale': 1, 'clipping_count': clipping, 'clipping_candidates': [],
                    'scroll_region_count': 0, 'broken_images': 0, 'scanned': 20, 'nodes': 20}}]}


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.before = evidence()
        self.after = evidence('pass', 0)
        self.after['integrity']['files']['script.js'] = 'changed'

    def compare(self, allowed=None, zero=True):
        return repair.comparison(self.before, self.after,
                                 ['script.js'] if allowed is None else allowed, zero)

    def test_resolved_contract_is_candidate_only_without_mutation(self):
        before = copy.deepcopy(self.before)
        after = copy.deepcopy(self.after)
        result = self.compare()
        self.assertEqual(result['outcome'], 'candidate_pending_external_review')
        self.assertEqual(result['repaired_checks'], ['390.0.selection'])
        self.assertFalse(result['completion_allowed'])
        self.assertEqual(self.before, before)
        self.assertEqual(self.after, after)

    def test_regression_and_unresolved_checks_fail(self):
        self.after['outcome'] = 'fail'
        self.after['checks'][0]['status'] = 'fail'
        self.after['checks'][2]['status'] = 'fail'
        result = self.compare()
        self.assertEqual(result['outcome'], 'fail')
        self.assertEqual(result['regressions'], ['390.0.viewport'])
        self.assertIn('unresolved_checks', result['failures'])

    def test_scope_and_assets_are_independent_of_browser_pass(self):
        self.after['integrity']['files']['index.html'] = 'changed'
        self.after['integrity']['protected']['assets/work.svg'] = 'changed'
        result = self.compare()
        self.assertIn('outside_maintainer_edit_scope', result['failures'])
        self.assertIn('protected_inputs_changed', result['failures'])

    def test_no_change_is_not_a_repair(self):
        self.after['integrity'] = copy.deepcopy(self.before['integrity'])
        self.assertIn('no_declared_changes', self.compare()['failures'])

    def test_clipping_policy_and_regressions(self):
        self.after['measurements'][0]['geometry']['clipping_count'] = 6
        self.assertIn('confirmed_clipping_not_resolved', self.compare()['failures'])
        self.assertEqual(self.compare(zero=False)['outcome'], 'candidate_pending_external_review')
        self.after['measurements'][0]['geometry']['clipping_count'] = 7
        self.assertIn('clipping_count_increased', self.compare(zero=False)['failures'])

    def test_incomparable_evidence_refused(self):
        for mutation in ('runtime', 'contract', 'state', 'coverage', 'incomplete_scan'):
            with self.subTest(mutation=mutation):
                candidate = copy.deepcopy(self.after)
                if mutation == 'runtime':
                    candidate['runtime']['chromium'] = 'other'
                elif mutation == 'contract':
                    candidate['contract_sha256'] = 'other'
                elif mutation == 'state':
                    candidate['measurements'][0]['state'] = 'Different'
                elif mutation == 'coverage':
                    candidate['checks'].pop()
                else:
                    candidate['measurements'][0]['geometry']['scanned'] = 19
                with self.assertRaises(ValueError):
                    repair.comparison(self.before, candidate, ['script.js'])


    def test_clone_copies_only_verified_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project, run, target = (root / n for n in ('project', 'run', 'target'))
            for path in (project, run, target):
                path.mkdir(mode=0o700)
            contract = root / 'contract.json'
            contract.write_text(json.dumps({'initial': 'All', 'states': {'All': ['A'], 'Other': []}}))
            baseline = copy.deepcopy(self.before)
            baseline['contract_sha256'] = repair.digest(contract.read_bytes())
            report = root / 'report.json'
            report.write_text(json.dumps(baseline))
            files = {name: name.encode() for name in repair.lens.FILES}
            files['assets/work.svg'] = b'<svg/>'
            with patch('lab.repair.lens.snapshot', return_value=(files, baseline['integrity'])):
                result = repair.clone(project, run, report, contract, target)
            self.assertTrue(result['original_unchanged'])
            self.assertFalse(result['completion_allowed'])
            self.assertEqual({p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()}, set(files))
            for name, value in files.items():
                self.assertEqual((target / name).read_bytes(), value)

    def test_clone_refuses_stale_evidence_before_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            project, run, target = (root / n for n in ('project', 'run', 'target'))
            for path in (project, run, target):
                path.mkdir(mode=0o700)
            contract = root / 'contract.json'
            contract.write_text(json.dumps({'initial': 'All', 'states': {'All': ['A'], 'Other': []}}))
            baseline = copy.deepcopy(self.before)
            baseline['contract_sha256'] = repair.digest(contract.read_bytes())
            report = root / 'report.json'
            report.write_text(json.dumps(baseline))
            with patch('lab.repair.lens.snapshot', return_value=({}, {})):
                with self.assertRaisesRegex(ValueError, 'stale'):
                    repair.clone(project, run, report, contract, target)
            self.assertEqual(list(target.iterdir()), [])
