"""Record a REAL Hermes response and its exported trace for later grading.

Example, from the project folder:
python eval/record_run.py --case 01_basic --repeat 1 --model qwen3.5:4b \
    --temperature 0.7 --response work/response.txt --trace work/hermes-export.json

The caller must verify the actual model and sampling settings in Hermes. This
script records those settings; it does not configure or independently verify them.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", required=True)
    parser.add_argument("--repeat", type=int, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--temperature", type=float, required=True)
    parser.add_argument("--response", type=Path, required=True)
    parser.add_argument("--trace", type=Path, required=True)
    args = parser.parse_args()
    cases = json.loads((ROOT / "eval/cases.json").read_text(encoding="utf-8"))
    case = next((c for c in cases if c["id"] == args.case), None)
    if case is None:
        parser.error("Unknown test case")
    if args.repeat < 1 or not 0 < args.temperature <= 2:
        parser.error("repeat must be positive and temperature must be above 0 and at most 2")
    response = args.response.read_text(encoding="utf-8-sig")
    trace_text = args.trace.read_text(encoding="utf-8-sig")
    # Accept a JSON document or JSONL export without rewriting its contents.
    try:
        json.loads(trace_text)
    except json.JSONDecodeError:
        lines = [line for line in trace_text.splitlines() if line.strip()]
        if not lines:
            parser.error("Trace export is empty")
        try:
            for line in lines:
                json.loads(line)
        except json.JSONDecodeError:
            parser.error("Trace must be valid JSON or JSONL")
    stem = f"{case['id']}_run{args.repeat}"
    traces = ROOT / "traces"
    traces.mkdir(exist_ok=True)
    export_suffix = ".jsonl" if args.trace.suffix.lower() == ".jsonl" else ".json"
    export_path = traces / f"{stem}.hermes{export_suffix}"
    record_path = traces / f"{stem}.json"
    if export_path.exists() or record_path.exists():
        parser.error("This case/repeat already exists; use a new repeat number")
    export_path.write_text(trace_text, encoding="utf-8")
    record = {
        "kind": "hermes_evaluation_record", "case_id": case["id"],
        "repeat": args.repeat, "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": args.model, "temperature": args.temperature,
        "settings_source": "operator reported; verify against the Hermes export/config",
        "case_request": case["request"],
        "format_instruction": (ROOT / "eval/response_format.txt").read_text(encoding="utf-8"),
        "raw_response": response, "hermes_export": export_path.name,
    }
    record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"Saved {record_path.name} and its original Hermes export")


if __name__ == "__main__":
    main()
