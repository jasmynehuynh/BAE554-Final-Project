"""Grade recorded Hermes runs; missing cases stay explicitly untested."""

import csv
import json
from pathlib import Path
from checks import evaluate

ROOT = Path(__file__).resolve().parents[1]


def main():
    cases = json.loads((ROOT / "eval/cases.json").read_text(encoding="utf-8"))
    records = {case["id"]: [] for case in cases}
    details = []
    for path in sorted((ROOT / "traces").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(record, dict) or record.get("kind") != "hermes_evaluation_record":
            continue
        case = next((c for c in cases if c["id"] == record.get("case_id")), None)
        if case is None:
            continue
        try:
            output = json.loads(record["raw_response"])
        except (json.JSONDecodeError, KeyError, TypeError):
            errors = {"parse": ["Response is not a JSON object in the requested format"]}
        else:
            errors = evaluate(case, output)
        passed = not any(errors.values())
        records[case["id"]].append((record, passed))
        details.append({"record": path.name, "passed": passed, "errors": errors})
    rows = []
    print("case                         passes / runs    outcome")
    for case in cases:
        runs = records[case["id"]]
        count, passes = len(runs), sum(passed for _, passed in runs)
        repeats = {record.get("repeat") for record, _ in runs}
        positive_temp = all(type(record.get("temperature")) in (int, float)
                            and record["temperature"] > 0 for record, _ in runs)
        protocol_ready = count >= 3 and len(repeats) == count and positive_temp
        outcome = ("untested" if not count else "all passed" if passes == count
                   else "all failed" if passes == 0 else "inconsistent")
        rows.append({"case_id": case["id"], "passes": passes, "runs": count,
                     "outcome": outcome,
                     "three_runs_positive_temperature_recorded": protocol_ready})
        print(f"{case['id']:<28} {passes:>3} / {count:<5}    {outcome}")
    (ROOT / "eval/results.json").write_text(json.dumps(details, indent=2), encoding="utf-8")
    with (ROOT / "eval/results.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print("\nAutomated checks only. Manually review explanations, questions, skill loading,")
    print("tool calls and trace completeness. Recorded temperatures are operator reported.")


if __name__ == "__main__":
    main()
