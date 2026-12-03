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
    for path in sorted((ROOT / "traces").iterdir()):
        if not path.is_file() or path.suffix not in (".json", ".jsonl"):
            continue
        data = path.read_text(encoding="utf-8")
        saved = ([json.loads(line) for line in data.splitlines() if line.strip()]
                 if path.suffix == ".jsonl" else [json.loads(data)])
        for line_number, record in enumerate(saved, start=1):
            if not isinstance(record, dict) or record.get("kind") not in ("hermes_evaluation_record", "sampling_evaluation_record"):
                continue
            case = next((c for c in cases if c["id"] == record.get("case_id")), None)
            if case is None:
                continue
            if record.get("run_error"):
                errors = {"execution": [record["run_error"]]}
            else:
                try:
                    raw = record["raw_response"].strip()
                    # Fencing does not change the meaning of an otherwise valid JSON answer.
                    if raw.startswith("```") and raw.endswith("```"):
                        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
                    output = json.loads(raw)
                except (json.JSONDecodeError, KeyError, TypeError, IndexError, AttributeError):
                    errors = {"parse": ["Response is not a JSON object in the requested format"]}
                else:
                    events = record.get("tool_events") if record["kind"] == "sampling_evaluation_record" else None
                    errors = evaluate(case, output, events)
            passed = not any(errors.values())
            records[case["id"]].append((record, passed))
            details.append({"record": path.name, "line": line_number,
                            "case_id": case["id"], "repeat": record.get("repeat"),
                            "passed": passed, "errors": errors})
    rows = []
    print("case                         passes / runs    outcome")
    for case in cases:
        runs = records[case["id"]]
        count, passes = len(runs), sum(passed for _, passed in runs)
        repeats = {record.get("repeat") for record, _ in runs}
        positive_temp = all(type(record.get("temperature")) in (int, float)
                            and record["temperature"] > 0 for record, _ in runs)
        signatures = {(record.get("batch_id"), record.get("skill_sha256"), record.get("tool_sha256")) for record, _ in runs}
        protocol_ready = count >= 3 and len(repeats) == count and positive_temp and len(signatures) == 1 and all(not record.get("run_error") for record, _ in runs)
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
    print("\nAutomated checks only. Manually review explanations, questions and trace completeness.")
    print("Notebook records include request temperatures; legacy Hermes records use operator-reported settings.")


if __name__ == "__main__":
    main()
