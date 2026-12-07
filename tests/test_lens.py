"""LENS input and integrity contracts, no browser dependency."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from lab import lens


class LensTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name).resolve()
        self.project = root / 'project'
        self.run = root / 'run'
        self.project.mkdir()
        self.run.mkdir(mode=0o700)
        self.files = {name: name.encode() for name in lens.FILES}
        for name, value in self.files.items():
            (self.project / name).write_bytes(value)
        self.state = {'version': 6, 'project': str(self.project), 'entry': 'index.html',
                      'capability_mode': 'implementation', 'state': 'checked',
                      'blockers': [], 'qa': {'status': 'no_static_errors'},
                      'files': list(lens.FILES), 'protect': [], 'protected_baseline': {},
                      'checked': {'files': {k: lens.digest(v) for k, v in self.files.items()},
                                  'protected': {}}}
        self.save()
        mock = patch('lab.lens.binding.lookup', return_value=self.run)
        self.binding = mock.start()
        self.addCleanup(mock.stop)

    def save(self):
        (self.run / 'state.json').write_text(json.dumps(self.state), encoding='utf-8')

    def add_asset(self):
        (self.project / 'assets').mkdir()
        data = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 640"/>'
        (self.project / 'assets/work.svg').write_bytes(data)
        protected = {'assets': 'directory', 'assets/work.svg': lens.digest(data)}
        self.state['protect'] = ['assets']
        self.state['checked']['protected'] = protected
        self.state['protected_baseline'] = protected
        self.save()
        return data

    def test_checked_three_files_and_read_only_snapshot(self):
        data, before = lens.snapshot(self.project, self.run)
        self.assertEqual(data, self.files)
        self.assertEqual(before, lens.snapshot(self.project, self.run)[1])
        self.assertEqual(before['protected'], {})

    def test_wrong_binding_refused(self):
        self.binding.return_value = None
        with self.assertRaisesRegex(ValueError, 'authorized RUN'):
            lens.snapshot(self.project, self.run)

    def test_changed_deliverable_refused(self):
        (self.project / 'style.css').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'checked fingerprints'):
            lens.snapshot(self.project, self.run)

    def test_protected_image_exact_snapshot_and_extra_asset_refused(self):
        data = self.add_asset()
        bundle, before = lens.snapshot(self.project, self.run)
        self.assertEqual(bundle['assets/work.svg'], data)
        self.assertEqual(before['protected']['assets'], 'directory')
        (self.project / 'assets/extra.svg').write_bytes(data)
        with self.assertRaisesRegex(ValueError, 'checked fingerprints'):
            lens.snapshot(self.project, self.run)

    def test_protected_symlink_refused(self):
        self.add_asset()
        (self.project / 'assets/alias.svg').symlink_to('work.svg')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            lens.snapshot(self.project, self.run)

    def test_protected_executable_refused_even_if_checked(self):
        self.add_asset()
        (self.project / 'assets/extra.js').write_text('/* example */')
        digest = lens.digest(b'/* example */')
        self.state['checked']['protected']['assets/extra.js'] = digest
        self.state['protected_baseline']['assets/extra.js'] = digest
        self.save()
        with self.assertRaisesRegex(ValueError, 'image files'):
            lens.snapshot(self.project, self.run)

    def test_unchecked_or_blocked_state_refused(self):
        for stage, blockers in [('planned', []), ('checked', ['static_qa_failed'])]:
            self.state.update(state=stage, blockers=blockers)
            self.save()
            with self.assertRaisesRegex(ValueError, 'Checked implementation'):
                lens.snapshot(self.project, self.run)

    def test_filter_contract_exact_and_initial_covers_union(self):
        valid = {'initial': 'All', 'states': {'All': ['A', 'B'], 'Ready': ['B']}}
        self.assertEqual(lens.filter_contract(valid), valid)
        for invalid in [
            {'initial': 'Ready', 'states': valid['states']},
            {'initial': 'All', 'states': {'All': ['A','A'], 'Ready': ['A']}},
            {**valid, 'role': 'tab'},
            {'initial': 'Missing', 'states': valid['states']},
        ]:
            with self.assertRaises(ValueError):
                lens.filter_contract(invalid)
