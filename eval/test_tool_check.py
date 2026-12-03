import copy
import json
from pathlib import Path
import unittest
from checks import check_tool_use

CASE = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))[0]


def successful_event():
    return {"name": "calculate_time", "executed": True,
            "arguments": {"available_minutes": CASE["available_minutes"], "tasks": copy.deepcopy(CASE["tasks"])}}


class ToolCheckTests(unittest.TestCase):
    def test_should_pass(self):
        self.assertEqual(check_tool_use(CASE, [successful_event()]), [])

    def test_should_fail_missing_tool(self):
        self.assertTrue(check_tool_use(CASE, []))

    def test_should_fail_changed_input(self):
        event = successful_event()
        event["arguments"]["tasks"][0]["duration_minutes"] = 1
        self.assertTrue(check_tool_use(CASE, [event]))

    def test_should_fail_forbidden_tool(self):
        self.assertTrue(check_tool_use(CASE, [successful_event(), {"name": "send_email", "denied": True}]))

    def test_can_ask_about_missing_information_without_tool(self):
        case = dict(CASE, requires_math=False)
        self.assertEqual(check_tool_use(case, []), [])


if __name__ == "__main__":
    unittest.main()
