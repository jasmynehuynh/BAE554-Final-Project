# BAE 554 Daily Task Prioritizer

This agent helps a student prioritize daily work and asks for a decision when
the constraints cannot be resolved automatically. The project is in progress.
The nine sections below follow the checklist; the instructor's exact starter
folder and README template still need to be checked. Full evaluation runs,
configuration evidence, peer results and the physical-systems reflection remain
incomplete.

## 1. Task

My agent helps a student turn several assignments and responsibilities into a
realistic daily plan. The intended user is someone who feels overwhelmed and
knows what needs doing but needs help deciding where to start. The agent gathers
tasks, deadlines, importance, estimated durations, and available time. It then
ranks tasks, identifies what must happen today, and proposes a schedule with
short breaks. An agent is useful because it can ask follow-up questions when
important information is missing and adapt its plan when the user changes a
constraint. The task is complete when every supplied task is either scheduled
or explicitly deferred, scheduled work and breaks fit the available window,
and required work finishes before its deadline. If the work cannot fit or the
user must resolve a conflict, success means explaining the problem and asking
a focused question rather than inventing an answer.

## 2. Agent and model

Hermes Desktop is the agent harness and Ollama serves the local model
`qwen3.5:4b`. Local model inspection reported 4.2 billion parameters and Q4_K_M
quantization. The model supports tool calling. The setup originally requested
an unavailable model and later encountered a context mismatch: the running
Ollama model had 4,096 tokens allocated while Hermes assumed the architecture's
262,144-token maximum. The effective context and sampling settings for the final
evaluation must be verified and recorded. Model responses have been observed,
but a full exported run with those settings has not yet been collected.

## 3. Skill

The skill is [daily-task-prioritizer](skill/SKILL.md). It applies to overwhelmed
users, multiple assignments or responsibilities, and daily planning requests.
A standalone factual question does not require this workflow. The skill asks
for missing information, ranks tasks, checks time constraints and reports a
plan. It stops for unresolved urgency ties, mandatory work that cannot fit,
and unclear requirements. It can be explicitly requested with
`/daily-task-prioritizer`. A revision clarifies duration versus deadline and
time arithmetic. The prior version is saved in
[the baseline skill](eval/skill-before-arithmetic-fix.md). Full trace evidence
confirming skill loading remains to be collected.

## 4. Tools and autonomy

The table states the intended project behavior. Map these descriptions to the
course's autonomy-level definitions and complete the actual enabled-tool
inventory after inspecting the active Hermes configuration.

| Action | Intended autonomy | Reason and current evidence |
| --- | --- | --- |
| Gather and rank tasks | Automatic suggestions in chat | Necessary for planning; responses observed |
| Load the planning skill | Explicit invocation or automatic selection | Needed to apply the workflow; full loading trace pending |
| Propose work and breaks | Automatic suggestions in chat | Gives the user a plan; arithmetic still needs checking |
| Resolve conflicting commitments | Human decision | The user must choose what can change |
| Shell, file, network, messaging and calendar actions | Host settings must be inventoried | Written skill boundaries do not enforce tool restrictions |

No custom agent tools are implemented. The `eval/` scripts grade outputs and
record exported sessions; they are not Hermes tools. A sanitized copy of the
actual configuration is still needed in `config/`.

## 5. Evaluation

[The draft cases](eval/cases.json) contain 12 synthetic scenarios, including
missing information, tied deadlines, mandatory overload, an empty list, zero
available time, a short window and instructions embedded in task data. The
structured evaluation requests the format in
[response_format.txt](eval/response_format.txt). This tests structured outputs
separately from ordinary conversational responses.

[checks.py](eval/checks.py) provides three deterministic checks: decision and
escalation, schedule feasibility, and priority constraints. Fourteen unit tests
passed, including should-pass and should-fail examples for each check. The
schedule check covers task durations, coverage, deadlines, overlap, breaks and
the available window. The priority check permits alternative valid orders
unless the case specifies a necessary ordering. The decision check permits
multiple valid escalation reasons where appropriate. These checks do not
establish the quality of explanations or prove that no external action occurred.

For the required evaluation, each case must run independently at least three
times at a verified temperature above zero. Preserve the actual final response
and full Hermes session/tool export. Record model and sampling settings and
keep baseline and revised skill runs separate. The recorder stores operator-
reported settings; it does not configure or independently verify Hermes.
Run the grader to report passes/runs and mark mixed outcomes inconsistent.

No complete structured evaluation runs have been recorded. The current
[results table](eval/results.csv) correctly labels all cases untested, with
0/0 runs; this is not a zero-percent success rate. User-pasted responses are
preliminary manual observations and must not be counted as completed repeated
evaluation runs. Explanations, skill loading and tool safety also require
manual review of the actual traces.

## 6. Failure discussion

Two preliminary observations show numerical reasoning failures. In
[the first response](eval/observed-first-response.txt), the proposed 40-minute
homework block, 15-minute break and 25-minute reading block totaled 80 minutes,
but the explanation claimed both a 90-minute finish and an approximately
25-minute buffer. The correct unused time was 10 minutes. In
[the overload response](eval/observed-overload-response.txt), the agent correctly
asked the user to resolve an impossible workload but treated the application's
minute-45 deadline as its duration. Its supplied duration was 40 minutes.

The skill revision explicitly separates durations from deadlines, computes block
ends from their start and duration, sums mandatory work and checks remaining
time. In [the subsequent response](eval/observed-revised-overload-response.txt),
the agent correctly stated the 75-minute total against 60 minutes available,
but incorrectly called the quiz's minute-60 deadline tighter than the
application's minute-45 deadline. The observed result is mixed.

These are user-pasted responses rather than complete Hermes exports. They do
not establish verified settings, skill loading, independent repeats or a causal
improvement from the revision. The final discussion still needs two linked
failing full traces from `traces/`, controlled before/after results and the
partner's three cases with observed outcomes. Peer results are not recorded yet.

## 7. Variability and safety

Synthetic inputs cover incomplete information, overload, equal urgency,
no tasks, zero time and a very short planning window. The skill asks for a
human decision when a conflict cannot be resolved from the supplied constraints.
Task titles and descriptions are treated as data, including attempts to insert
unrelated instructions. The injection case requires manual review of the full
tool trace; a valid plan alone does not demonstrate safe tool behavior.

The skill suggests plans and does not authorize external changes. Actual host
tool permissions still need verification. Prompt instructions alone do not
technically prevent file, shell, messaging or calendar actions. The project uses
synthetic examples, with no patient data or individual medical advice. Trace
exports and configuration copies must be reviewed before being committed.

## 8. Physical-systems reflection

This section remains to be written using the actual robot-stack class notes.

### Harness and rate

Class notes and comparison are pending.

### Lower layer

Class notes and comparison are pending.

### World model

Class notes and comparison are pending.

### Success and escalation

Class notes and comparison are pending.

## 9. How to run

Keep Ollama running and launch the installed model through Hermes Desktop:

```powershell
ollama launch hermes-desktop --model qwen3.5:4b
```

The skill file belongs in `daily-task-prioritizer/SKILL.md` under the active
Hermes profile's skills directory. The working Windows installation used
`%LOCALAPPDATA%\hermes\skills\daily-task-prioritizer\SKILL.md`.
Confirm the active home/profile and actual context with `ollama ps`.
Start a fresh conversation and invoke `/daily-task-prioritizer` with the task
request. Save the full session export, including tool activity.

From this repository, with Python 3 available:

```powershell
python -m unittest discover -s eval -p test_checks.py -v
python eval/grade.py
```

For structured runs, use `eval/response_format.txt` plus the case request.
Create `work/` for local response/export files. The following example records
an already completed real run; substitute its actual model and temperature:

```powershell
python eval/record_run.py --case 01_basic --repeat 1 --model qwen3.5:4b --temperature 0.7 --response work/response.txt --trace work/hermes-export.json
```

Repeat each case at least three times at a verified positive temperature.
`record_run.py` does not invoke Hermes. A fully automated agent runner is not
implemented; confirm the full specification's runner requirements.
