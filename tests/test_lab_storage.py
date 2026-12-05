import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from lab.storage import Storage, LIMIT, RETENTION


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'morphe'
        self.root.mkdir()
        self.bindings = Path(self.tmp.name) / 'bindings'
        self.bindings.mkdir()
        self.store = Storage(self.root, self.bindings)
        self.ident = 'evaluations/disposable'
        self.target = self.root / self.ident
        self.target.mkdir(parents=True)
        (self.target/'log.txt').write_text('synthetic evidence')
        self.now = time.time() + 1

    def complete(self):
        self.store.mark(self.ident, False, self.now)

    def plan(self):
        return self.store.prune(self.ident, self.now + RETENTION)

    def test_stats(self):
        s = self.store.stats()
        self.assertEqual(s['warning_threshold_bytes'], LIMIT)
        self.assertEqual(s['retention_days'], 30)
        self.assertGreater(s['groups']['evaluations'], 0)
        self.assertFalse(s['warning'])
        self.assertFalse(self.store.registry.exists())

    def test_unknown_is_never_pruned(self):
        self.assertEqual(self.store.listing()[0]['status'], 'unclassified')
        with self.assertRaisesRegex(ValueError, 'Unclassified'):
            self.plan()
        self.assertTrue(self.target.exists())

    def test_retention_and_dry_run(self):
        self.complete()
        with self.assertRaisesRegex(ValueError, 'Retention'):
            self.store.prune(self.ident, self.now + RETENTION - 1)
        self.assertTrue(self.plan()['dry_run'])
        self.assertTrue(self.target.exists())

    def test_exact_confirmation(self):
        self.complete(); plan = self.plan()
        with self.assertRaisesRegex(ValueError, 'Confirmation'):
            self.store.prune(self.ident, self.now + RETENTION, 'wrong')
        self.assertTrue(self.target.exists())
        self.assertTrue(self.store.prune(self.ident, self.now + RETENTION, plan['confirmation'])['deleted'])
        self.assertFalse(self.target.exists())
        self.assertEqual(self.store.records(), {})

    def test_protected_reference(self):
        self.complete(); plan = self.plan()
        self.store.mark(self.ident, True, self.now)
        with self.assertRaisesRegex(ValueError, 'protected'):
            self.store.prune(self.ident, self.now + RETENTION, plan['confirmation'])
        with self.assertRaisesRegex(ValueError, 'Protected'):
            self.complete()

    def test_visual_lab_always_protected(self):
        p = self.root/'visual-lab/pulse'
        p.mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'protected by policy'):
            self.store.mark('visual-lab/pulse', False, self.now)
        self.assertTrue(p.exists())

    def test_mutation_invalidates_plan(self):
        self.complete(); plan = self.plan()
        (self.target/'log.txt').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'changed'):
            self.store.prune(self.ident, self.now + RETENTION, plan['confirmation'])

    def test_binding_blocks_after_registration(self):
        self.complete(); plan = self.plan()
        p = self.bindings/'fixture.json'
        p.write_text(json.dumps({'project': str(self.target/'child'), 'run': '/synthetic'})); p.chmod(0o600)
        with self.assertRaisesRegex(ValueError, 'binding'):
            self.store.prune(self.ident, self.now + RETENTION, plan['confirmation'])
        self.assertTrue(self.target.exists())

    def test_unbound_run_blocks(self):
        p = self.root/'runs/run-synthetic/state.json'
        p.parent.mkdir(parents=True)
        p.write_text(json.dumps({'project': str(self.target)})); p.chmod(0o600)
        with self.assertRaisesRegex(ValueError, 'binding'):
            self.complete()

    def test_unknown_run_fails_closed(self):
        (self.root/'runs/pending').mkdir(parents=True)
        with self.assertRaises(OSError):
            self.complete()

    def test_traversal_and_symlink_refused(self):
        for ident in ('../disposable', 'evaluations/../disposable', '/evaluations/disposable', 'atlas/disposable'):
            with self.assertRaises(ValueError):
                self.store.mark(ident, False, self.now)
        (self.target/'link').symlink_to(Path(self.tmp.name))
        with self.assertRaisesRegex(ValueError, 'Unsafe entry'):
            self.complete()
        self.assertTrue(self.target.exists())

    def test_registry_permissions(self):
        self.complete()
        self.assertEqual(self.store.registry.stat().st_mode & 0o777, 0o600)
        self.store.registry.chmod(0o644)
        with self.assertRaisesRegex(ValueError, 'Invalid private metadata'):
            self.plan()


if __name__ == '__main__':
    unittest.main()
