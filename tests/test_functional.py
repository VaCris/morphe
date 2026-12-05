import json
import tempfile
import unittest
from pathlib import Path
from lab.functional import Checks, bundle, digest, snapshot
from lab.pulse_contract import HOUR, ordered, series


class FunctionalTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name).resolve()
        self.project, self.run = root / 'project', root / 'run'
        self.project.mkdir()
        self.run.mkdir()
        self.data = {'index.html': b'<html><head><link rel="stylesheet" href="style.css"></head><body><script src="script.js"></script></body></html>',
                     'style.css': b'body{color:black}', 'script.js': b'console.log("synthetic")'}
        for name, data in self.data.items():
            (self.project / name).write_bytes(data)
        self.state = {'version': 6, 'project': str(self.project), 'capability_mode': 'implementation', 'state': 'checked',
                      'blockers': [], 'qa': {'status': 'no_static_errors'}, 'files': list(self.data), 'protect': [],
                      'checked': {'files': {name: digest(data) for name, data in self.data.items()}, 'protected': {}}}
        self.save()

    def save(self):
        (self.run / 'state.json').write_text(json.dumps(self.state))

    def test_snapshot_unchanged(self):
        data, before = snapshot(self.project, self.run)
        self.assertEqual(data, self.data)
        self.assertEqual(before, snapshot(self.project, self.run)[1])

    def test_changed_file(self):
        (self.project / 'script.js').write_text('changed')
        with self.assertRaises(ValueError):
            snapshot(self.project, self.run)

    def test_symlink(self):
        path = self.project / 'script.js'
        target = self.project / 'other.js'
        path.rename(target)
        path.symlink_to(target)
        with self.assertRaises(ValueError):
            snapshot(self.project, self.run)

    def test_wrong_run_or_protected(self):
        for key, value in [('project', '/other'), ('protect', ['assets']), ('state', 'prepared')]:
            original = self.state[key]
            self.state[key] = value
            self.save()
            with self.assertRaises(ValueError):
                snapshot(self.project, self.run)
            self.state[key] = original

    def test_bundle(self):
        html = bundle(self.data)
        self.assertIn('<style>body{color:black}</style>', html)
        self.assertIn('<script>console.log("synthetic")</script>', html)
        self.assertIn('Content-Security-Policy', html)
        for patch in [{'script.js': b'"</script>"'}, {'index.html': b'<head></head>'}, {'style.css': b'"</STYLE>"'}]:
            with self.assertRaises(ValueError):
                bundle({**self.data, **patch})

    def test_series(self):
        text = '\n'.join(f'{offset}\u202f{unit}: {value}\u202fms' for offset, unit, value in HOUR)
        self.assertEqual(series(text), HOUR)
        self.assertIsNone(series(text + ' unexpected'))
        self.assertTrue(ordered(list(reversed(HOUR)), HOUR))
        self.assertFalse(ordered(HOUR[:-1], HOUR))

    def test_tristate(self):
        checks = Checks()
        checks.add('a', True)
        self.assertEqual(checks.outcome(), 'pass')
        checks.add('b', None)
        self.assertEqual(checks.outcome(), 'blocked')
        checks.add('c', False)
        self.assertEqual(checks.outcome(), 'fail')
