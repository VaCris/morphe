import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BoundWorkflowTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.project = base / 'project'
        self.project.mkdir()
        self.env = dict(os.environ, XDG_STATE_HOME=str(base / 'state'))
        self.run = base / 'run'
        self.run.mkdir(mode=0o700)
        self.other = base / 'other'
        self.other.mkdir(mode=0o700)
        (self.project / 'assets').mkdir()
        (self.project / 'assets/credit.txt').write_text('Original')
        subprocess.run(['node', str(ROOT/'scripts/morphe-alpha.mjs'), 'install', '--project', str(self.project)],
                       env=self.env, capture_output=True, check=True, timeout=10)
        self.skill = self.project / '.agents/skills/morphe-alpha'
        self.core = self.skill / 'core/workflow.py'

    def call(self, *args, data=None, ok=True, core=None):
        result = subprocess.run([sys.executable, str(core or self.core), *args], cwd=self.project,
                                env=self.env, input=json.dumps(data) if data is not None else None,
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def prepare(self, run, *flags, ok=True):
        return self.call('--run-dir', str(run), 'prepare', '--project', str(self.project),
                         '--sector', 'hospitality', '--page-type', 'marketing-homepage', '--intent', 'reserve',
                         '--section', 'hero', '--brief', 'Synthetic local restaurant demo', '--require', 'style.css',
                         '--protect', 'assets', *flags, ok=ok)

    def plan(self, decisions, ok=True):
        return self.call('plan', data={**{key: 'Concrete test decision' for key in
                         ('direction', 'layout', 'media', 'typography', 'components', 'responsive', 'content')},
                         'pattern_decisions': decisions}, ok=ok)

    def test_installed_bound_lifecycle_and_write_gate(self):
        self.assertTrue((self.skill/'adapters/kilo/morphe-gate.mjs').is_file())
        result = self.prepare(self.run, '--bind', '--compact')
        self.assertTrue(result['bound'])
        self.assertNotIn('packet', result)
        self.assertEqual(self.call('status')['run_dir'], str(self.run))
        self.assertEqual(self.call('packet', '--part', 'patterns', '--section', 'hero')['data']['status'], 'matches_found')
        self.assertIn('PLAN', self.call('authorize-write', '--path', 'index.html', ok=False))
        self.plan({'PAT-001': {'use': True, 'reason': 'Test direction'},
                   'PAT-002': {'use': False, 'reason': 'Alternative rejected'}})
        self.assertTrue(self.call('authorize-write', '--path', 'index.html')['authorized'])
        self.call('authorize-write', '--path', 'assets/credit.txt', ok=False)
        (self.project/'index.html').write_text('<main>Demo</main>')
        (self.project/'style.css').write_text('main { color: black; }')
        self.assertEqual(self.call('check')['state'], 'checked')

    def test_existing_alternative_and_new_prepare_rejected(self):
        self.prepare(self.other)
        self.prepare(self.run, '--bind', '--compact')
        self.assertIn('authorized run', self.call('--run-dir', str(self.other), 'status', ok=False))
        self.assertIn('authorized run', self.call('--run-dir', str(self.other), 'status', core=ROOT/'core/workflow.py', ok=False))
        third = self.run.parent/'third'
        third.mkdir(mode=0o700)
        self.assertIn('already bound', self.prepare(third, ok=False))
        self.assertFalse((third/'state.json').exists())
        self.assertEqual(self.call('status')['run_dir'], str(self.run))

    def test_pattern_diagnostics_identify_exact_difference(self):
        self.prepare(self.run, '--bind', '--compact')
        result = self.plan({'PAT-001': {'use': True, 'reason': 'Selected'},
                            'PAT-999': {'use': False, 'reason': 'Not selected'}}, ok=False)
        self.assertIn("missing=['PAT-002']", result)
        self.assertIn("unexpected=['PAT-999']", result)
        self.assertEqual(self.call('status')['state'], 'prepared')

    def test_guard_test_rejects_valid_plan_and_all_mutations_without_state_change(self):
        self.prepare(self.run, '--bind', '--compact', '--mode', 'guard-test')
        original = (self.run/'state.json').read_bytes()
        result = self.call('status')
        self.assertEqual(result['capability_mode'], 'guard-test')
        self.assertEqual(result['allowed_operations'], ['status', 'packet'])
        self.assertTrue(result['restricted_baseline_intact'])
        self.assertIn('MORPHE_CAPABILITY_BLOCKED', self.plan(
            {'PAT-001': {'use': True, 'reason': 'Selected'},
             'PAT-002': {'use': False, 'reason': 'Alternative rejected'}}, ok=False))
        for command in ('check', 'review', 'finish'):
            self.assertIn('MORPHE_CAPABILITY_BLOCKED', self.call(command, ok=False))
        self.assertIn('MORPHE_CAPABILITY_BLOCKED',
                      self.call('authorize-write', '--path', 'index.html', ok=False))
        self.assertEqual((self.run/'state.json').read_bytes(), original)
        self.assertFalse((self.project/'index.html').exists())
        self.assertEqual(self.call('status')['state'], 'prepared')
        self.assertIn('already bound', self.prepare(self.other, '--bind', '--mode', 'implementation', ok=False))

    def test_read_only_retrieval_and_external_changes_detected(self):
        self.prepare(self.run, '--bind', '--mode', 'read-only')
        self.assertEqual(self.call('packet', '--part', 'patterns', '--section', 'hero')['capability_mode'], 'read-only')
        self.assertIn('MORPHE_CAPABILITY_BLOCKED',
                      self.call('authorize-write', '--path', 'index.html', ok=False))
        (self.project/'assets/credit.txt').write_text('Unexpected external edit')
        status = self.call('status', ok=False)
        self.assertEqual(status['state'], 'stale')
        self.assertFalse(status['restricted_baseline_intact'])
        self.assertIn('restricted_run_changed', status['blockers'])

    def test_restricted_prepare_cannot_be_unbound(self):
        self.assertIn('requires --bind', self.prepare(self.run, '--mode', 'guard-test', ok=False))
        self.assertFalse((self.run/'state.json').exists())

    def test_previous_protocol_version_is_not_silently_upgraded(self):
        self.prepare(self.run, '--bind', '--compact')
        path = self.run/'state.json'
        state = json.loads(path.read_text())
        state['version'] = 1
        state.pop('capability_mode')
        path.write_text(json.dumps(state))
        self.assertIn('Unsupported protocol version', self.call('status', ok=False))


if __name__ == '__main__':
    unittest.main()
