"""Tests of the real calculation tool, separate from model evaluation runs."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from schedule_math import calculate_time


class ScheduleMathTests(unittest.TestCase):
    def test_deadline_is_not_duration(self):
        result = calculate_time(60, [
            {"id": "A", "duration_minutes": 40, "due_minute": 45, "postponable": False},
            {"id": "B", "duration_minutes": 35, "due_minute": 60, "postponable": False}])
        self.assertEqual(result["total_work_minutes"], 75)
        self.assertEqual(result["shortfall_before_breaks_minutes"], 15)
        self.assertEqual(result["deadline_order"], ["A", "B"])
        self.assertEqual(result["mandatory_earliest_deadline_schedule_without_breaks"][0]["end"], 40)

    def test_optional_work_does_not_make_mandatory_work_overloaded(self):
        result = calculate_time(60, [
            {"id": "A", "duration_minutes": 40, "due_minute": 60, "postponable": False},
            {"id": "B", "duration_minutes": 35, "due_minute": 10080, "postponable": True}])
        self.assertEqual(result["mandatory_work_minutes"], 40)
        self.assertEqual(result["shortfall_before_breaks_minutes"], 0)

    def test_deadline_conflict_even_when_total_fits(self):
        result = calculate_time(100, [
            {"id": "A", "duration_minutes": 40, "due_minute": 30, "postponable": False}])
        self.assertTrue(result["mandatory_earliest_deadline_schedule_without_breaks"][0]["misses_deadline"])

    def test_empty_list(self):
        self.assertEqual(calculate_time(0, [])["total_work_minutes"], 0)

    def test_unknown_deadline_remains_unknown(self):
        result = calculate_time(90, [{"id": "A", "duration_minutes": 40, "due_minute": None}])
        self.assertEqual(result["tasks_with_unknown_deadlines"], ["A"])

    def test_invalid_input_is_rejected(self):
        for value in (-1, True, float("nan"), "60"):
            with self.assertRaises(ValueError):
                calculate_time(value, [])

    def test_unknown_duration_is_not_invented(self):
        with self.assertRaises(ValueError):
            calculate_time(90, [{"id": "A", "duration_minutes": None, "due_minute": 80}])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_time(90, [{"id": "A", "duration_minutes": 10}] * 2)


if __name__ == "__main__":
    unittest.main()
