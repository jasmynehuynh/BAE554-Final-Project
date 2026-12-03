Environmental sampling evaluation

The specification permits notebook reproduction using the project skill and
tools. This evaluation uses that method with local Ollama. It is separate from
the earlier manual Hermes Desktop development conversations.

Run the evaluation
Keep Ollama running with qwen3.5:4b installed. From the project folder, use
Python 3 to run:

python eval/run_evaluation.py

This standard-library script and evaluation.ipynb use the same implementation.
The notebook can also be opened locally in Jupyter and run from top to bottom.
For Jupyter execution, install the packages listed in eval/requirements.txt.
The local Ollama endpoint must be reachable from the notebook's computer.

The 12 synthetic cases each run three times, with fresh messages. The harness
automatically calls calculate_time on supplied task facts when durations are
known, then supplies its result with the skill text. The model does not choose
or execute tools. It proposes a plan or asks a question. Missing durations are
not invented. Task facts are supplied as structured data alongside the natural
request; expected outputs and checker labels are not passed to the model.

All scheduled work for a task must fit in the current work window. A task can
be split into blocks within that window; partial completion carried into another
day is not represented by this output contract. A task is either scheduled in
full or deferred. Different valid break placements and allowed priority orders
are accepted. Escalation wording may vary.

Settings and traces
config/eval_config.json sets the model, temperature 0.7, thinking off, context
65,536 tokens, maximum 1,024 output tokens and request timeout. Every actual
request and server response is recorded in:

traces/environmental-sampling-eval-v1.jsonl

One JSON object represents one independent case/run, including its calculator
event, messages, raw model response and request settings. The calculator has
no external side effects. No model-initiated tools are enabled. The source
hashes are recorded in eval/evaluation_manifest.json. Do not change the skill,
cases, tool, runner, output-format guide or settings while a batch is running.

Saved case/repeat pairs are skipped. Preserve existing traces and the manifest
before starting a new protocol. Do not combine different skill versions into
one reported pass rate. A protocol/source-hash mismatch stops a resumed run.

Tests and grading
Run the checker and calculator tests:

python -m unittest discover -s eval -p "test_*.py" -v

Grade already saved results without calling the model:

python eval/grade.py

The grader creates eval/results.csv and eval/results.json. It checks decision,
schedule, priority and correct calculation inputs. It labels mixed outcomes
inconsistent and missing cases untested. Checker fixtures are hand-authored
examples, not real model runs. Inspect explanation accuracy manually as well;
the model can contradict an otherwise machine-readable answer.

Legacy/manual material
The four manual-*.jsonl files are actual saved Hermes conversations extracted
read-only from its local database. They are not part of this repeated batch.
The observed-*.txt and observed-*.json files preserve earlier pasted responses
and manual review notes. They are not extra evaluation samples.
record_run.py is an optional helper for recording manually exported Hermes
runs; it is not used by the automated notebook batch.

Peer testing
Your partner must write three new requests (normal, edge, stop/escalate/refuse).
Record their exact wording, actual harness tested, tools, answers and outcomes.
Repeat twice if time permits. These classroom results remain separate from the
36-run evaluation unless explicitly added and evaluated as new cases.
