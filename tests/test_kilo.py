"""Synthetic events modeled on the observed Kilo smoke shape."""
import json
import unittest

from evals.adapters.kilo import normalize


def event(kind, part_id, **payload):
    return {"type": kind, "timestamp": 100, "sessionID": "synthetic",
            "part": {"id": part_id, "messageID": "msg-1", **payload}}


def smoke():
    return [event("step_start", "start"),
            event("text", "text", text="MORPHE_READY"),
            event("step_finish", "finish", reason="stop", cost=0,
                  tokens={"total": 21559, "input": 21509, "output": 8,
                          "reasoning": 42, "cache": {"read": 0, "write": 0}})]


def run(events, exit_code=0):
    return normalize([json.dumps(value) for value in events], exit_code)


class KiloTests(unittest.TestCase):
    def test_observed_duplicate_shape(self):
        raw = []
        for part in smoke():
            raw.extend([part, {**part, "timestamp": 101}])
        result = run(raw)
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["runtime"], "kilo")
        self.assertEqual(result["response"], "MORPHE_READY")
        self.assertEqual(result["raw_event_count"], 6)
        self.assertEqual(result["duplicate_event_count"], 3)
        self.assertEqual(result["event_count"], 3)
        self.assertEqual(result["step_count"], 1)
        self.assertEqual(result["usage"]["total"], 21559)
        self.assertEqual(result["usage"]["input"], 21509)
        self.assertEqual(result["reported_cost"], 0)

    def test_without_duplicates(self):
        result = run(smoke())
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["duplicate_event_count"], 0)

    def test_same_text_different_part_is_preserved(self):
        events = smoke()
        events.insert(2, event("text", "text-2", text="MORPHE_READY"))
        result = run(events)
        self.assertEqual(result["response"], "MORPHE_READYMORPHE_READY")
        self.assertEqual(result["duplicate_event_count"], 0)

    def test_conflicting_part_fails(self):
        events = smoke()
        events.insert(2, event("text", "text", text="different"))
        result = run(events)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["conflicting_event_count"], 1)

    def test_other_session_not_deduplicated(self):
        events = smoke()
        events.insert(2, {**events[1], "sessionID": "other"})
        self.assertEqual(run(events)["status"], "failed")

    def test_truncated_fails(self):
        self.assertEqual(run(smoke()[:-1])["status"], "failed")

    def test_nonzero_exit_fails(self):
        self.assertEqual(run(smoke(), 124)["status"], "failed")

    def test_invalid_json_fails(self):
        self.assertEqual(normalize(["not-json"], 0)["status"], "failed")

    def test_without_part_identity_not_deduplicated(self):
        events = smoke()
        events[1]["part"].pop("id")
        events.insert(2, events[1])
        self.assertEqual(run(events)["duplicate_event_count"], 0)


if __name__ == "__main__":
    unittest.main()
