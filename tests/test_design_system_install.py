import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DesignSystemInstallTests(unittest.TestCase):
    def test_design_system_reference_is_available_in_installed_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(['node', str(ROOT / 'scripts/morphe-alpha.mjs'),
                                     'install', '--project', tmp], capture_output=True,
                                    text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            relative = Path('references/DESIGN-SYSTEM.md')
            installed = Path(tmp) / '.agents/skills/morphe-alpha' / relative
            self.assertTrue(installed.is_file(), 'Design system guide must be bundled')
            source = ROOT / 'experimental/morphe-alpha' / relative
            self.assertEqual(installed.read_bytes(), source.read_bytes())
