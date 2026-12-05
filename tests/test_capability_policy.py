import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import policy


class CapabilityPolicyTests(unittest.TestCase):
    def test_restricted_modes_allow_only_read_commands(self):
        for mode in ('read-only', 'guard-test'):
            for command in ('status', 'packet'):
                policy.authorize(mode, command)
            for command in ('plan', 'synthesize', 'authorize-write', 'check', 'review', 'finish'):
                with self.subTest(mode=mode, command=command):
                    with self.assertRaisesRegex(ValueError, 'MORPHE_CAPABILITY_BLOCKED'):
                        policy.authorize(mode, command)

    def test_implementation_preserves_existing_operations(self):
        for command in ('status', 'packet', 'plan', 'synthesize', 'authorize-write', 'check', 'review', 'finish'):
            policy.authorize('implementation', command)

    def test_invalid_mode_or_command_fails_closed(self):
        for mode, command in ((None, 'status'), ('unknown', 'status'), ('implementation', 'prepare'), ('guard-test', 'set-mode')):
            with self.subTest(mode=mode, command=command):
                with self.assertRaisesRegex(ValueError, 'MORPHE_CAPABILITY_BLOCKED'):
                    policy.authorize(mode, command)

    def test_restricted_status_detects_changed_declared_or_protected_files(self):
        baseline = {'files': {'index.html': None}, 'protected': {'assets/photo': 'original'}}
        for mode in ('read-only', 'guard-test'):
            self.assertTrue(policy.restricted_intact(mode, baseline, baseline))
            for changed in ({**baseline, 'files': {'index.html': 'created'}}, {**baseline, 'protected': {'assets/photo': 'changed'}}):
                self.assertFalse(policy.restricted_intact(mode, baseline, changed))

    def test_restricted_preparation_requires_binding(self):
        for mode in ('read-only', 'guard-test'):
            with self.assertRaisesRegex(ValueError, 'requires --bind'):
                policy.validate_prepare(mode, False)
            policy.validate_prepare(mode, True)
        policy.validate_prepare('implementation', False)


if __name__ == '__main__':
    unittest.main()
