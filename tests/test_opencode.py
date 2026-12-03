"""Synthetic fixtures; no network, model calls or personal session IDs."""
import json
import unittest

from evals.adapters.opencode import normalize


def event(kind, part, session="synthetic"):
    return json.dumps({"type": kind, "sessionID": session, "part": part})


def step(text="MORPHE_READY", reason="stop", tokens=None, cost=0):
    if tokens is None:
        tokens = {"total": 131209, "input": 129408, "output": 9,
                  "reasoning": 0, "cache": {"read": 1792, "write": 0}}
    return [event("step_start", {}), event("text", {"text": text}),
            event("step_finish", {"reason": reason, "tokens": tokens, "cost": cost})]


class OpenCodeTests(unittest.TestCase):
    def test_smoke_shape(self):
        result = normalize(step(), 0)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["response"], "MORPHE_READY")
        self.assertEqual(result["usage"]["total"], 131209)
        self.assertEqual(result["usage"]["input"], 129408)
        self.assertEqual(result["usage"]["cache_read"], 1792)
        self.assertEqual(result["reported_cost"], 0)

    def test_multiple_steps(self):
        result = normalize(step("A", "tool-calls", cost=0.1) + step("B", cost=0.2), 0)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["response"], "AB")
        self.assertEqual(result["step_count"], 2)
        self.assertEqual(result["usage"]["total"], 262418)
        self.assertAlmostEqual(result["reported_cost"], 0.3)

    def test_missing_metrics_are_not_zero(self):
        result = normalize(step(tokens={}, cost=None), 0)
        self.assertEqual(result["status"], "success")
        self.assertTrue(all(value is None for value in result["usage"].values()))
        self.assertIsNone(result["reported_cost"])

    def test_partial_metrics_are_unknown(self):
        result = normalize(step("A", "tool-calls") + step("B", tokens={"output": 2}), 0)
        self.assertIsNone(result["usage"]["input"])
        self.assertEqual(result["usage"]["output"], 11)

    def test_truncated_stream(self):
        self.assertEqual(normalize(step()[:-1], 0)["status"], "failed")

    def test_nonzero_exit(self):
        self.assertEqual(normalize(step(), 1)["status"], "failed")

    def test_error_event_with_zero_exit(self):
        self.assertEqual(normalize(step() + [event("error", {})], 0)["status"], "failed")

    def test_malformed_json(self):
        self.assertEqual(normalize(step() + ["not json"], 0)["status"], "failed")

    def test_mixed_sessions(self):
        self.assertEqual(normalize(step() + [event("text", {"text": "x"}, "other")], 0)["status"], "failed")

    def test_unexpected_finish(self):
        self.assertEqual(normalize(step(reason="length"), 0)["status"], "failed")

    def test_blank_response(self):
        self.assertEqual(normalize(step(" "), 0)["status"], "failed")

    def test_tool_events(self):
        events = step()
        events.insert(2, event("tool_use", {}))
        self.assertEqual(normalize(events, 0)["tool_event_count"], 1)

    def test_empty_stream(self):
        self.assertEqual(normalize([], 0)["status"], "failed")


if __name__ == "__main__":
    unittest.main()
