import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import binding


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.env = patch.dict(os.environ, {'XDG_STATE_HOME': str(root / 'state')})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.project = root / 'project'
        self.project.mkdir()
        self.run = root / 'run'
        self.run.mkdir(mode=0o700)
        self.other = root / 'other'
        self.other.mkdir(mode=0o700)

    def test_resolve_binding(self):
        self.assertIsNone(binding.lookup(self.project))
        binding.bind(self.project, self.run)
        self.assertEqual(binding.lookup(self.project), self.run)
        self.assertEqual(binding.resolve(self.project, None), self.run)
        self.assertEqual(binding.path_for(self.project).stat().st_mode & 0o777, 0o600)

    def test_second_run_is_rejected(self):
        binding.bind(self.project, self.run)
        with self.assertRaisesRegex(ValueError, 'already bound'):
            binding.bind(self.project, self.other)
        with self.assertRaisesRegex(ValueError, 'authorized run'):
            binding.resolve(self.project, self.other)
        self.assertEqual(binding.lookup(self.project), self.run)

    def test_project_isolation(self):
        binding.bind(self.project, self.run)
        project2 = self.project.parent / 'project2'
        project2.mkdir()
        self.assertEqual(binding.resolve(project2, self.other), self.other)
        binding.bind(project2, self.other)
        self.assertEqual(binding.lookup(project2), self.other)

    def test_missing_binding_without_explicit_run(self):
        with self.assertRaisesRegex(ValueError, 'No authorized run'):
            binding.resolve(self.project, None)

    def test_missing_run_does_not_silently_rebind(self):
        binding.bind(self.project, self.run)
        self.run.rmdir()
        with self.assertRaisesRegex(ValueError, 'missing'):
            binding.lookup(self.project)

    def test_binding_refuses_symlink(self):
        binding.bind(self.project, self.run)
        path = binding.path_for(self.project)
        path.unlink()
        path.symlink_to(self.other / 'missing')
        with self.assertRaisesRegex(ValueError, 'private regular'):
            binding.lookup(self.project)

    def test_gate_requires_plan(self):
        with self.assertRaisesRegex(ValueError, 'PLAN'):
            binding.authorize_path(self.project, {'state': 'prepared', 'files': ['index.html']}, 'index.html')

    def test_gate_allows_declared_paths_after_plan(self):
        state = {'state': 'planned', 'files': ['index.html']}
        self.assertEqual(binding.authorize_path(self.project, state, 'index.html'), 'index.html')
        self.assertEqual(binding.authorize_path(self.project, state, str(self.project/'index.html')), 'index.html')

    def test_gate_rejects_undeclared_and_escape(self):
        state = {'state': 'planned', 'files': ['index.html']}
        for path in ('assets/credit.txt', '../index.html', str(self.other/'index.html')):
            with self.assertRaises(ValueError):
                binding.authorize_path(self.project, state, path)

    def test_gate_rejects_symlink(self):
        (self.project/'index.html').symlink_to(self.other/'target.html')
        with self.assertRaisesRegex(ValueError, 'Symlink'):
            binding.authorize_path(self.project, {'state': 'planned', 'files': ['index.html']}, 'index.html')

    def test_exact_diagnostics(self):
        self.assertEqual(binding.difference({'PAT-001', 'PAT-002'}, {'PAT-001', 'PAT-999'}),
                         "missing=['PAT-002']; unexpected=['PAT-999']")


if __name__ == '__main__':
    unittest.main()
