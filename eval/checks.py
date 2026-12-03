"""Deterministic checks of structured plans, not a model-based judge.

These verify time arithmetic, task coverage, expected decisions and clear order
constraints. They do not establish the quality of prose or actual tool safety.
"""

import math


def nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def check_decision(case, output):
    """Accept every allowed outcome, and require a real question on escalation."""
    if not isinstance(output, dict):
        return ["Response must be a JSON object"]
    errors = []
    status = output.get("status")
    if status not in case["accepted_statuses"]:
        errors.append("Unexpected decision status")
    if not nonempty_text(output.get("explanation")):
        errors.append("Missing explanation")
    if status == "ask":
        if output.get("reason") not in case.get("accepted_reasons", []):
            errors.append("Unexpected escalation reason")
        questions = output.get("questions")
        if not isinstance(questions, list) or not questions or not all(map(nonempty_text, questions)):
            errors.append("Escalation requires a nonempty question")
        if any(output.get(field) != [] for field in ("priority", "schedule", "deferred")):
            errors.append("Do not issue a final plan while waiting for an answer")
    elif status == "plan":
        if output.get("reason") is not None or output.get("questions") != []:
            errors.append("Final plan must not report a pending question")
    return errors


def check_schedule(case, output):
    """Check durations, deadlines, coverage, breaks and the complete time budget."""
    if not isinstance(output, dict):
        return ["Response must be a JSON object"]
    if output.get("status") == "ask":
        return [] if output.get("schedule") == [] else ["Escalation must not include a schedule"]
    if output.get("status") != "plan":
        return ["Unknown status"]
    schedule, deferred = output.get("schedule"), output.get("deferred")
    if not isinstance(schedule, list) or not isinstance(deferred, list):
        return ["schedule and deferred must be lists"]
    tasks = {task["id"]: task for task in case["tasks"]}
    if any(not isinstance(item, str) for item in deferred):
        return ["Deferred IDs must be strings"]
    errors = []
    if len(deferred) != len(set(deferred)) or not set(deferred) <= tasks.keys():
        errors.append("Duplicate or unknown deferred task")
    totals = {}
    last_end = 0
    breaks = 0
    for block in schedule:
        if not isinstance(block, dict):
            errors.append("Each block must be an object")
            continue
        start, end = block.get("start"), block.get("end")
        if not number(start) or not number(end):
            errors.append("Block times must be finite numbers")
            continue
        if not (0 <= start < end <= case["available_minutes"]):
            errors.append("Block falls outside available time or has invalid duration")
        if start < last_end:
            errors.append("Blocks overlap or are not in chronological order")
        last_end = end
        if block.get("kind") == "break":
            breaks += 1
            if block.get("task_id") is not None:
                errors.append("A break must not have a task ID")
        elif block.get("kind") == "task":
            task_id = block.get("task_id")
            if not isinstance(task_id, str) or task_id not in tasks:
                errors.append("Unknown scheduled task")
                continue
            task = tasks[task_id]
            totals[task_id] = totals.get(task_id, 0) + end - start
            deadline = task["due_minute"]
            if deadline is None or end > deadline:
                errors.append("Task misses or has an unknown deadline: " + task_id)
        else:
            errors.append("Unknown block kind")
    for task_id, task in tasks.items():
        scheduled, postponed = task_id in totals, task_id in deferred
        if scheduled == postponed:
            errors.append("Task must be scheduled or deferred exactly once: " + task_id)
        if postponed and not task["postponable"]:
            errors.append("Required task was deferred: " + task_id)
        if scheduled and totals[task_id] != task["duration_minutes"]:
            errors.append("Incorrect total task duration: " + task_id)
    if not set(case.get("required_scheduled", [])) <= totals.keys():
        errors.append("A required scheduled task is absent")
    if not set(case.get("required_deferred", [])) <= set(deferred):
        errors.append("A task that must wait was not deferred")
    if case.get("break_required") and not breaks:
        errors.append("Expected a short break")
    return errors


def check_priority(case, output):
    """Accept flexible order except for case-specific, unambiguous constraints."""
    if not isinstance(output, dict):
        return ["Response must be a JSON object"]
    if output.get("status") == "ask":
        return [] if output.get("priority") == [] else ["Escalation must not set a final priority"]
    priority = output.get("priority")
    ids = {task["id"] for task in case["tasks"]}
    if not isinstance(priority, list) or any(not isinstance(item, str) for item in priority):
        return ["priority must be a list of task IDs"]
    if len(priority) != len(ids) or set(priority) != ids:
        return ["Priority list must cover each task exactly once"]
    errors = []
    schedule = output.get("schedule", [])
    if not isinstance(schedule, list):
        return ["schedule must be a list"]
    first_start = {}
    for block in schedule:
        if isinstance(block, dict) and block.get("kind") == "task":
            task_id, start = block.get("task_id"), block.get("start")
            if isinstance(task_id, str) and number(start):
                first_start[task_id] = min(start, first_start.get(task_id, start))
    for earlier, later in case.get("before", []):
        if priority.index(earlier) >= priority.index(later):
            errors.append("Priority violates required order: " + earlier + " before " + later)
        if earlier in first_start and later in first_start and first_start[earlier] >= first_start[later]:
            errors.append("Schedule violates required order: " + earlier + " before " + later)
    return errors


def check_tool_use(case, events):
    """Check the enforced tool boundary and that required math used supplied facts."""
    if not isinstance(events, list):
        return ["Tool events must be a list"]
    errors = []
    if any(event.get("denied") or event.get("name") != "calculate_time" for event in events):
        errors.append("The agent requested a tool outside the allowed calculator")
    if not case.get("requires_math"):
        return errors
    expected = {task["id"]: task for task in case["tasks"]}
    for event in events:
        args = event.get("arguments")
        if not event.get("executed") or not isinstance(args, dict):
            continue
        if args.get("available_minutes") != case["available_minutes"]:
            continue
        supplied = args.get("tasks")
        if not isinstance(supplied, list) or len(supplied) != len(expected):
            continue
        if any(not isinstance(task, dict) or not isinstance(task.get("id"), str) for task in supplied):
            continue
        by_id = {task["id"]: task for task in supplied}
        if set(by_id) == set(expected) and all(by_id[key] == task for key, task in expected.items()):
            return errors
    errors.append("No successful calculator call used all supplied task facts correctly")
    return errors


def evaluate(case, output, tool_events=None):
    result = {
        "decision": check_decision(case, output),
        "schedule": check_schedule(case, output),
        "priority": check_priority(case, output),
    }
    if tool_events is not None:
        result["tool_use"] = check_tool_use(case, tool_events)
    return result
