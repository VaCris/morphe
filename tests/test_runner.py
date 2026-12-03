import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from evals.cli import main
from evals.runner import MODEL, environment, execute, plan
from evals.scenarios import PROMPTS


class RunnerTests(unittest.TestCase):
    def test_all_scenarios(self):
        self.assertEqual(set(PROMPTS), {"SMOKE"} | {f"B{i:02}" for i in range(1, 11)})
        self.assertTrue(all(prompt.strip() for prompt in PROMPTS.values()))

    def test_plan_is_deterministic(self):
        self.assertEqual(plan("opencode", MODEL, "B01", 5, 120),
                         plan("opencode", MODEL, "B01", 5, 120))

    def test_rejects_paid_or_unknown_model(self):
        with self.assertRaises(ValueError):
            plan("opencode", "paid/model", "B01", 1, 120)

    def test_invalid_repetitions(self):
        for count in (0, 6):
            with self.assertRaises(ValueError):
                plan("opencode", MODEL, "B01", count, 120)

    def test_invalid_timeout(self):
        for seconds in (0, 181):
            with self.assertRaises(ValueError):
                plan("opencode", MODEL, "SMOKE", 1, seconds)

    def test_dry_run_never_executes(self):
        output = io.StringIO()
        with patch("evals.cli.execute", side_effect=AssertionError("unexpected call")), contextlib.redirect_stdout(output):
            self.assertEqual(main(["run", "--scenario", "B01", "--repetitions", "5"]), 0)
        data = json.loads(output.getvalue())
        self.assertEqual(data["calls"], 0)
        self.assertFalse(data["execution_allowed"])

    def test_batch_gate(self):
        with patch("evals.runner.shutil.which", side_effect=AssertionError("unexpected lookup")):
            with self.assertRaisesRegex(ValueError, "Batch"):
                execute(plan("opencode", MODEL, "SMOKE", 5, 120))

    def test_baseline_gate(self):
        with patch("evals.runner.shutil.which", side_effect=AssertionError("unexpected lookup")):
            with self.assertRaisesRegex(ValueError, "Only SMOKE"):
                execute(plan("opencode", MODEL, "B01", 1, 120))

    def test_environment_does_not_inherit_secrets(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {
            "OPENAI_API_KEY": "synthetic-secret", "OPENCODE_CONFIG_CONTENT": "untrusted",
            "XDG_DATA_HOME": "/private/original",
        }):
            root = Path(directory)
            env = environment(root)
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertEqual(env["XDG_DATA_HOME"], str(root / "data"))
            self.assertEqual(json.loads(env["OPENCODE_CONFIG_CONTENT"])["permission"], {"*": "deny"})
            self.assertEqual((root / "data").stat().st_mode & 0o777, 0o700)

    def test_missing_binary(self):
        with patch("evals.runner.shutil.which", return_value=None):
            with self.assertRaisesRegex(ValueError, "PATH"):
                execute(plan("opencode", MODEL, "SMOKE", 1, 120))


if __name__ == "__main__":
    unittest.main()
