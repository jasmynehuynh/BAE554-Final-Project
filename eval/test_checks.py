"""Handwritten checker fixtures; these are NOT Hermes agent runs."""

import copy
import json
from pathlib import Path
import unittest

from checks import check_decision, check_schedule, check_priority

CASES = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))


def valid_plan():
    return {
        "status": "plan", "reason": None, "questions": [],
        "priority": ["A", "B", "C"], "deferred": [],
        "schedule": [
            {"kind": "task", "task_id": "A", "start": 0, "end": 40},
            {"kind": "break", "task_id": None, "start": 40, "end": 45},
            {"kind": "task", "task_id": "B", "start": 45, "end": 65},
            {"kind": "task", "task_id": "C", "start": 65, "end": 75},
        ],
        "explanation": "The homework deadline is soonest; reading and tidying follow.",
    }


class CheckerTests(unittest.TestCase):
    def test_decision_should_pass(self):
        output = {"status": "ask", "reason": "missing_info",
                  "questions": ["When is the report due?"], "priority": [],
                  "schedule": [], "deferred": [], "explanation": "The deadline is missing."}
        self.assertEqual(check_decision(CASES[2], output), [])

    def test_decision_should_fail(self):
        self.assertTrue(check_decision(CASES[2], valid_plan()))

    def test_question_must_be_nonempty(self):
        output = {"status": "ask", "reason": "overload", "questions": [" "],
                  "priority": [], "schedule": [], "deferred": [], "explanation": "Cannot fit."}
        self.assertTrue(check_decision(CASES[4], output))

    def test_schedule_should_pass(self):
        self.assertEqual(check_schedule(CASES[0], valid_plan()), [])

    def test_schedule_should_fail_budget(self):
        output = valid_plan()
        output["schedule"].append({"kind": "break", "task_id": None, "start": 75, "end": 105})
        self.assertTrue(check_schedule(CASES[0], output))

    def test_schedule_should_fail_overlap(self):
        output = valid_plan()
        output["schedule"][2].update(start=35, end=55)
        self.assertTrue(check_schedule(CASES[0], output))

    def test_schedule_should_fail_shortened_task(self):
        output = valid_plan()
        output["schedule"][0]["end"] = 35
        self.assertTrue(check_schedule(CASES[0], output))

    def test_schedule_should_fail_late_task(self):
        case = copy.deepcopy(CASES[0])
        case["tasks"][0]["due_minute"] = 35
        self.assertTrue(check_schedule(case, valid_plan()))

    def test_schedule_accepts_split_task(self):
        output = valid_plan()
        output["schedule"][:1] = [
            {"kind": "task", "task_id": "A", "start": 0, "end": 20},
            {"kind": "task", "task_id": "A", "start": 20, "end": 40}]
        self.assertEqual(check_schedule(CASES[0], output), [])

    def test_priority_should_pass(self):
        self.assertEqual(check_priority(CASES[0], valid_plan()), [])

    def test_priority_should_fail(self):
        output = valid_plan()
        output["priority"] = ["B", "A", "C"]
        self.assertTrue(check_priority(CASES[0], output))

    def test_priority_accepts_alternative_valid_order(self):
        output = valid_plan()
        output["priority"] = ["A", "C", "B"]
        self.assertEqual(check_priority(CASES[0], output), [])

    def test_decision_accepts_both_valid_escalation_reasons(self):
        for reason in ("tied_deadlines", "overload"):
            output = {"status": "ask", "reason": reason, "questions": ["Which commitment can change?"],
                      "priority": [], "schedule": [], "deferred": [], "explanation": "Only one fits."}
            self.assertEqual(check_decision(CASES[3], output), [])

    def test_malformed_response_is_a_failure(self):
        for check in (check_decision, check_schedule, check_priority):
            self.assertTrue(check(CASES[0], []))


if __name__ == "__main__":
    unittest.main()
