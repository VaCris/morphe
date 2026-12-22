"""Regression checks for the CI coverage floor; no external dependencies."""

import json
import unittest

from scripts.verify_regression_baseline import BASELINE, verify


class RegressionBaselineTests(unittest.TestCase):
    py_spec = {"format": "unittest", "minimum": 2, "skips": ["test_browser (T.test_browser)"]}
    py_log = "test_one (T.test_one) ... ok\ntest_browser (T.test_browser) ... skipped 'opt-in'\nRan 2 tests in 0.001s\n\nOK (skipped=1)\n"
    node_spec = {"format": "node", "minimum": 2}
    node_log = "# tests 2\n# pass 2\n# fail 0\n# cancelled 0\n# skipped 0\n# todo 0\n"

    def test_accepts_known_skip_and_floor(self):
        self.assertEqual(verify(self.py_spec, self.py_log), 2)

    def test_accepts_new_coverage(self):
        self.assertEqual(verify(self.py_spec, self.py_log.replace("Ran 2", "Ran 3")), 3)

    def test_rejects_lost_coverage(self):
        with self.assertRaises(ValueError):
            verify(self.py_spec, self.py_log.replace("Ran 2", "Ran 1"))

    def test_rejects_substituted_skip(self):
        with self.assertRaises(ValueError):
            verify(self.py_spec, self.py_log.replace("test_browser", "test_other"))

    def test_rejects_missing_or_duplicate_summary(self):
        for log in ("", self.py_log * 2, self.py_log.replace("OK", "FAILED")):
            with self.subTest(log=log), self.assertRaises(ValueError):
                verify(self.py_spec, log)

    def test_requires_browser_pass_by_identity(self):
        spec = {"format": "unittest", "minimum": 1, "skips": [], "required_passes": ["test_browser (T.test_browser)"]}
        log = "test_browser (T.test_browser) ... ok\nRan 1 test in 0.001s\nOK\n"
        self.assertEqual(verify(spec, log), 1)
        with self.assertRaises(ValueError):
            verify(spec, log.replace("test_browser", "test_other"))

    def test_accepts_clean_node_summary(self):
        self.assertEqual(verify(self.node_spec, self.node_log), 2)

    def test_rejects_node_nonpasses(self):
        for field in ("fail", "cancelled", "skipped", "todo"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(self.node_spec, self.node_log.replace(f"# {field} 0", f"# {field} 1"))

    def test_rejects_node_missing_summary_or_pass_count(self):
        for log in (self.node_log.replace("# todo 0", ""), self.node_log.replace("# pass 2", "# pass 1")):
            with self.subTest(log=log), self.assertRaises(ValueError):
                verify(self.node_spec, log)

    def test_manifest_covers_all_previous_opt_in_skips(self):
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        suites = baseline["suites"]
        self.assertEqual(set(suites["root_python"]["skips"]),
                         set(suites["core_contract_browser"]["required_passes"]) |
                         set(suites["core_realization_browser"]["required_passes"]))
        self.assertEqual(suites["portable"]["skips"], suites["portable_browser"]["required_passes"])
        self.assertEqual(sum(suites[k]["minimum"] for k in ("root_python", "root_node", "portable_browser", "rc1")),
                         baseline["distinct_tests"])


if __name__ == "__main__":
    unittest.main()
