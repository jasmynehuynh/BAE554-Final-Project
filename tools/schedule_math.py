"""Read-only arithmetic for a supplied environmental sampling schedule.

This calculates times; it does not invent sampling protocols or change tasks.
Run with a JSON object on stdin, or import calculate_time from a notebook.
"""

import json
import math
import sys


def _number(value, name, maximum=10080):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(name + " must be a finite number")
    if not 0 <= value <= maximum:
        raise ValueError(name + " is outside the supported range")
    return value


def calculate_time(available_minutes, tasks):
    """Total task time, shortfall and deadline order from supplied numeric facts."""
    available = _number(available_minutes, "available_minutes", 1440)
    if not isinstance(tasks, list) or len(tasks) > 100:
        raise ValueError("tasks must be a list with at most 100 entries")
    clean = []
    seen = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Each task must be an object")
        if set(task) - {"id", "duration_minutes", "due_minute", "postponable"}:
            raise ValueError("Unexpected task fields")
        task_id = task.get("id")
        if not isinstance(task_id, str) or not task_id or len(task_id) > 80 or task_id in seen:
            raise ValueError("Task IDs must be nonempty, short and unique")
        seen.add(task_id)
        duration = _number(task.get("duration_minutes"), "duration_minutes", 1440)
        due = task.get("due_minute")
        if due is not None:
            due = _number(due, "due_minute")
        postponable = task.get("postponable", False)
        if type(postponable) is not bool:
            raise ValueError("postponable must be true or false")
        clean.append({"id": task_id, "duration_minutes": duration,
                      "due_minute": due, "postponable": postponable})
    total = sum(t["duration_minutes"] for t in clean)
    mandatory = [t for t in clean if not t["postponable"]]
    mandatory_total = sum(t["duration_minutes"] for t in mandatory)
    deadline_order = sorted((t for t in clean if t["due_minute"] is not None),
                            key=lambda t: t["due_minute"])
    elapsed = 0
    earliest = []
    for task in sorted(mandatory, key=lambda t: float("inf") if t["due_minute"] is None else t["due_minute"]):
        start = elapsed
        elapsed += task["duration_minutes"]
        earliest.append({"id": task["id"], "start": start, "end": elapsed,
                         "due_minute": task["due_minute"],
                         "misses_deadline": None if task["due_minute"] is None else elapsed > task["due_minute"]})
    return {"available_minutes": available, "total_work_minutes": total,
            "mandatory_work_minutes": mandatory_total,
            "shortfall_before_breaks_minutes": max(0, mandatory_total - available),
            "time_left_after_all_work_before_breaks_minutes": available - total,
            "deadline_order": [t["id"] for t in deadline_order],
            "mandatory_earliest_deadline_schedule_without_breaks": earliest,
            "tasks_with_unknown_deadlines": [t["id"] for t in clean if t["due_minute"] is None]}


TOOL = {
    "type": "function",
    "function": {
        "name": "calculate_time",
        "description": "Check supplied task durations, available time, mandatory-work shortfall and deadline order. Read-only: cannot change deadlines or perform sampling tasks.",
        "parameters": {
            "type": "object", "additionalProperties": False,
            "required": ["available_minutes", "tasks"],
            "properties": {
                "available_minutes": {"type": "number", "minimum": 0, "maximum": 1440},
                "tasks": {"type": "array", "maxItems": 100, "items": {
                    "type": "object", "additionalProperties": False,
                    "required": ["id", "duration_minutes", "due_minute", "postponable"],
                    "properties": {
                        "id": {"type": "string"},
                        "duration_minutes": {"type": "number", "minimum": 0, "maximum": 1440},
                        "due_minute": {"type": ["number", "null"], "minimum": 0, "maximum": 10080},
                        "postponable": {"type": "boolean"}
                    }
                }}
            }
        }
    }
}


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin)
        print(json.dumps(calculate_time(**data), allow_nan=False))
    except (ValueError, TypeError) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)
