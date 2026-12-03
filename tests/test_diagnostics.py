import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from evals.cli import main
from evals.diagnostics import provider_failure
from evals.runner import monitor

LINE = 'level=ERROR message="stream error" error.error="AI_APICallError: Free usage limit reached."\n'


class DiagnosticsTests(unittest.TestCase):
    def log(self, root, content):
        path = root / "data" / "opencode" / "log" / "opencode.log"
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")

    def test_known_quota(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.log(root, LINE)
            self.assertEqual(provider_failure(root), "free_quota_exhausted")

    def test_missing_log(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(provider_failure(Path(directory)))

    def test_not_a_provider_error(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.log(root, "level=INFO Free usage limit reached.")
            self.assertIsNone(provider_failure(root))

    def test_fail_fast(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.log(root, LINE)
            proc = Mock()
            proc.poll.return_value = None
            with patch("evals.runner.stop_process", return_value=-9) as stop:
                self.assertEqual(monitor(proc, root, 120), (-9, False, "free_quota_exhausted"))
                stop.assert_called_once_with(proc)

    def test_offline_cli_does_not_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.log(root, LINE)
            output = io.StringIO()
            with patch("evals.cli.execute", side_effect=AssertionError("unexpected inference")), contextlib.redirect_stdout(output):
                self.assertEqual(main(["diagnose", directory]), 0)
            self.assertEqual(json.loads(output.getvalue()), {"failure_code": "free_quota_exhausted", "calls": 0})

    def test_interrupt_stops_process(self):
        proc = Mock()
        with patch("evals.runner.provider_failure", side_effect=KeyboardInterrupt), patch("evals.runner.stop_process", return_value=-9) as stop:
            self.assertEqual(monitor(proc, Path("/unused"), 120), (-9, False, "interrupted"))
            stop.assert_called_once_with(proc)


if __name__ == "__main__":
    unittest.main()
