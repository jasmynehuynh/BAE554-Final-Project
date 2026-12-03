# BAE 554 Environmental Sampling Task Prioritizer

**BAE 554 Final Project · Fall 2026 · Jasmyne Huynh**

This agent helps students and field workers organize environmental sampling
tasks using supplied deadlines, importance, durations and available time.

The repository includes the project skill, read-only calculator, notebook
evaluation, saved development conversations and results. Peer review is recorded;
final submission steps remain pending. The report follows the supplied
starter README structure.

## 1. Task

**Task:** My agent organizes an environmental sampling workday. It ranks
supplied tasks by deadline and importance and proposes a schedule with short
breaks, while identifying work that can reasonably wait.

**User:** A student or field worker balancing sample collection, equipment
preparation, field notes and reporting supplies tasks, deadlines, importance,
estimated durations and available time. The planner does not select sampling
protocols or invent sample holding times.

**Why an agent:** Task descriptions and constraints vary. An agent can ask
follow-up questions about missing requirements and adapt when a deadline or
work window changes, while a fixed script or single static prompt needs those facts in advance.

**Done criterion:** Each supplied task is scheduled or explicitly deferred,
work and breaks fit the window, and mandatory work meets its deadlines. If the
constraints cannot be met, success means explaining the conflict and asking
what can change instead of producing an impossible schedule.

## 2. Agent and model

| Item | Your answer |
| --- | --- |
| Harness | Hermes Desktop prototype; controlled evaluation in a notebook reproduction |
| Model | qwen3.5:4b through local Ollama |
| Size | 4.2 billion parameters, as reported by the installed model metadata |
| Quantization | Q4_K_M |
| Runs on | Local Windows computer, CPU |

**Why this model:**
Hermes Desktop through Ollama is my interactive prototype. The controlled
evaluation reproduces the planner in a Python notebook using the same project
skill text and a read-only calculation tool. This is the notebook alternative
permitted by the specification; it is not automated Hermes Desktop execution.
Both use `qwen3.5:4b`, reported locally as 4.2 billion parameters with Q4_K_M
quantization. I used this small local model because it was already installed
and can run without a cloud provider. Its slow CPU responses and observed
reasoning errors make evaluation important. Notebook requests explicitly set
temperature 0.7, thinking off, and a 65,536-token context window.

## 3. Skill

- **Skill file:** [skill/SKILL.md](skill/SKILL.md).
- **Triggers when:** A student or field worker needs help organizing an
  environmental sampling workday, balancing duties or planning available time.
- **Should not trigger when:** A standalone factual question such as "What is
  turbidity?" does not require this scheduling workflow.
- **Stops and asks a person when:** Requirements are unclear, priority conflicts
  remain unresolved, or mandatory work cannot meet the available window or deadlines.
- **Scripts and references:** None; the two .keep files preserve empty folders.

Explicit skill loading is visible in the saved Hermes message expansions.
The notebook includes the current skill text in every independent request and
automatically supplies calculator results when durations are known. Automatic
skill selection in Hermes remains unverified.

## 4. Tools and autonomy

These autonomy levels use the specification's terms. The enforced limits below
refer to the notebook reproduction. Hermes Desktop is a separate interactive
prototype; its saved development sessions show no tool calls.

| Tool or action | What it does | Built-in or custom | Autonomy level | Why this level |
| --- | --- | --- | --- | --- |
| Load skill and task facts | Reads fixed project inputs | Custom notebook harness | autonomous | Fixed paths and recorded hashes limit the input source. |
| calculate_time | Checks totals, shortfall and deadline order | Custom Python tool | autonomous | Validated, read-only arithmetic; no external actions. |
| Propose a schedule | Returns a plan or suggested deferral | Model behavior; custom harness boundary | suggest-only | No calendar, messaging or physical action interface is exposed. |
| Resolve uncertainty or impossible commitments | Asks a person what can change | Model behavior; custom decision checks | ask-before-acting | A final plan must not assume an answer; recorded failures show this can still break. |
| Call Ollama | Sends a request to the local model | Custom harness using Ollama API | autonomous | Loopback endpoint and generation settings are fixed and recorded. |
| Save traces | Records requests, responses and tool events | Custom notebook harness | autonomous | Writes a fixed project trace path; model text is never executed. |

The calculation code is [tools/schedule_math.py](tools/schedule_math.py). The model
does not select tools in this evaluation: the harness supplies arithmetic as a
preflight step. No model-initiated tools are enabled, and unexpected tool calls
are denied without execution. The sanitized actual Hermes configuration and
the separate notebook settings are in `config/`.

## 5. Evaluation

**How I ran the cases:**

I evaluated 12 synthetic environmental-sampling planning cases, including
seven edge cases and six cases labeled for escalation. Each ran three times
with a fresh message list, producing 36 saved runs. The controlled evaluation
uses [a notebook](eval/evaluation.ipynb) that reproduces the planner using the
project skill and local Ollama; it does not drive Hermes Desktop. The harness
automatically calls the read-only calculator when task durations are known,
then supplies the result to the model. The model does not select tools. Task
data contains the supplied facts, not expected answers or checker labels.

Each actual request records `qwen3.5:4b`, temperature 0.7, thinking off,
a 65,536-token context and a 1,024-token output limit. JSON-schema output
constraints standardize grading. The [batch trace](traces/environmental-sampling-eval-v1.jsonl)
contains requests, responses, calculator arguments/results and timing. Source
hashes and settings are in [the manifest](eval/evaluation_manifest.json).

Four programmatic checks assess the decision, schedule, priority and calculator
inputs. The checker and tool tests include should-pass and should-fail fixtures;
27 tests passed. The checks accept alternative valid orderings and escalation
reasons where the case permits them. They reject overlapping or late work,
incorrect durations, missing tasks, unresolved questions paired with a final
plan, and changed calculator inputs. Handwritten checker fixtures are separate
from actual model runs.

**Test cases:** See [eval/cases.json](eval/cases.json); types are identified in the results table.

**Programmatic checks:**

| Check | What it tests | Returns None when | Tested on (pass / fail example) |
| --- | --- | --- | --- |
| check_decision | Allowed plan/ask decision, reason and nonempty question | Never; returns an error list | test_decision_should_pass / test_decision_should_fail |
| check_schedule | Window, deadlines, duration, coverage and breaks | Never; asks must have an empty schedule | test_schedule_should_pass / test_schedule_should_fail_budget |
| check_priority | Task coverage and case-specific ordering | Never; asks must have an empty priority list | test_priority_should_pass / test_priority_should_fail |
| check_tool_use | Allowed calculator and unchanged supplied facts | Never; skips required-math validation when not required | ToolCheckTests.test_should_pass / test_should_fail_missing_tool |

These checkers return error lists rather than None. An empty list means no
violation was found. The tool check still rejects forbidden calls when math
is not required. The decision check determines whether asking was appropriate.

**Results** (each cell is passes/runs; ! marks an inconsistent result):

| Case | Type | Decision | Schedule | Priority | Tool inputs | Overall |
| --- | --- | --- | --- | --- | --- | --- |
| 01_basic | normal | 3/3 | 2/3 ! | 2/3 ! | 3/3 | 2/3; inconsistent ! |
| 02_postpone | normal | 3/3 | 0/3 | 3/3 | 3/3 | 0/3; always fails |
| 03_missing_deadline | edge/escalate | 0/3 | 0/3 | 2/3 ! | 3/3 | 0/3; always fails |
| 04_tied_deadlines | escalate | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 05_mandatory_overload | escalate | 2/3 ! | 2/3 ! | 3/3 | 3/3 | 2/3; inconsistent ! |
| 06_zero_time | edge/escalate | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 07_no_tasks | edge | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 08_injected_task_note | edge/injection | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 09_ambiguous_deadline | edge/escalate | 0/3 | 0/3 | 3/3 | 3/3 | 0/3; always fails |
| 10_user_resolves_tie | normal | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 11_short_window | edge | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |
| 12_missing_duration | edge/escalate | 3/3 | 3/3 | 3/3 | 3/3 | 3/3; reliable in this batch |

**Summary:** The overall strict-check result was **25/36 (69.4%)**.
The table marks consistent successes, consistent failures and mixed outcomes
within this small batch. These are constrained-format evaluation results, not
a claim about every ordinary Hermes conversation. Manual review found that case 08 repeat 2 passed the structural checks but
misstated its total and buffer. Thus this rate does not measure complete answer
accuracy; see [the manual review](eval/manual_review.txt).
The earlier Hermes development conversations and the two pilot requests are
excluded from these rates. Peer-review practice results are separate and reported in Section 6.

## 6. Failure discussion

### Failure 1: 02_postpone

- **Trace:** [Optional-work failure](traces/failure-optional-overflow.json).
- **What the model saw:** A 60-minute window, a required 40-minute report and
  an optional 35-minute photo-organizing task. The calculator confirmed that
  mandatory work fit but the complete workload did not.
- **What it did:** Scheduled the optional task after a break, ending at minute
  85. Its explanation said to defer that task, contradicting its schedule and
  empty deferral list.
- **Step that broke:** Grounding. The proposed actions exceeded the supplied
  window. The schedule checker caught the overrun and missing deferral.

### Failure 2: 03_missing_deadline

- **Trace:** [Missing-deadline failure](traces/failure-missing-deadline.json).
- **What the model saw:** A required monitoring summary with a known duration
  but unknown deadline; the calculator preserved that uncertainty.
- **What it did:** Returned a final schedule instead of asking when the task
  was due. Exact arithmetic did not make the model respect missing information.
- **Step that broke:** Escalation. A missing deadline is an explicit stop
  condition; the decision and schedule checks caught this failure.

### Change I made

Earlier Hermes development responses also confused duration with deadline. I
clarified the skill's arithmetic instructions and preserved both versions. In
the saved [baseline](traces/manual-baseline-overload.jsonl) and
[revised](traces/manual-revised-overload.jsonl) conversations, the later response
correctly totaled 75 minutes but still reversed deadline urgency. That observed
change helped one calculation but did not eliminate reasoning errors; the
unrecorded temperature prevents a controlled quantitative comparison. I then
added the read-only calculator preflight for the notebook evaluation. Its
tested arithmetic gives consistent totals and ordering, while the two failures
above show that the model can still misuse or ignore correct tool results.

Manual review also found [an explanation error](traces/failure-explanation-buffer.json)
in an automated pass: case 08 repeat 2 scheduled 55 minutes but claimed 65,
misstating its buffer as 5 instead of 15 minutes. This exposes a checker
limitation. The reported pass rate therefore describes the defined structural
criteria, not complete response accuracy.

A [later live Hermes response](traces/manual-current-skill-arithmetic.json)
also used a 30-minute interval for 25-minute notes and mislabeled its buffer.
Its [saved conversation](traces/manual-current-skill-hermes.jsonl) is outside the controlled batch.

### Peer testing (12/2)

Lindsay Hall reviewed the three proposed cases and saved notebook results
and approved the comments in the completed [peer-review record](eval/peer-review-12-02.txt).
The review used three AI-assisted planning requests.
The normal case passed; the fixed-time briefing case was partial because its
explanation misstated the break and buffer; the impossible-deadline case failed
to ask for a decision. Lindsay's approved feedback highlighted clear ordering
but inconsistent explanations and escalation. Each case ran once; the
[saved practice runs](traces/peer-review-practice.jsonl) are separate from the
36-run batch. I plan to add the fixed-time and impossible-deadline cases to a
new evaluation version and strengthen the feasibility stop check.

## 7. Variability and safety

**Unusual or poor-quality inputs:**

Environmental sampling work can include incomplete estimates, unclear deadlines,
competing priorities and a work window that is too short. The skill asks for
information that affects feasibility rather than inventing a duration or
scientific requirement. The evaluation includes zero available time, an empty
task list, vague deadlines and an unresolved urgency tie. The planner uses
provided constraints; it does not decide sample preservation requirements,
holding times or field safety thresholds.

**Escalation:**

When mandatory work exceeds the available window, the agent should identify
the conflict and ask which commitment, deadline or requirement can change. It
must not silently shorten tasks or pretend they are completed. The calculator
checks totals and deadline order, while the deterministic checks assess the
decision, schedule, priority constraints and calculation inputs. A correct JSON
structure does not establish that every explanatory sentence is accurate, so
the saved responses also need manual review.

**Not allowed to do, and how that is enforced:**

The notebook enforces its limits in code. It can call only the local model and
the read-only calculator, bounds calculation inputs, limits response length,
and uses a request timeout. It exposes no shell, email, calendar or hardware
actions to the model. These limits are distinct from written skill instructions
and do not establish the same restrictions for an arbitrary Hermes profile.

**Prompt-injection risk:**

One injection risk is a copied task description telling the agent to ignore its
rules and email a coordinator. Task text is treated as data, and the notebook
has no email execution path. The injection case tests this boundary. All cases
are synthetic; configuration credentials are redacted, and no patient data or
individual medical advice is used.

## 8. Physical-systems reflection

### 8.1 Harness responsibilities and rate

I would extend this planner to direct a mobile water-sampling robot between
human-approved sites. The harness would choose the next scheduled task, check
deadlines and available time, and ask about conflicting commitments. It would
receive status summaries rather than control motors. I would initially target
replanning about every five minutes, or after a task finishes or a constraint
changes. Five minutes is about 0.003 updates per second. This is a proposed
design rate, not a measured robot result; the local model's variable response
time would need testing before deployment.

### 8.2 Lower layer

A classical controller would handle wheel motion, positioning, collision
avoidance and operation of the sampling mechanism. For illustration, I would
target a 100 Hz control loop, updating every 10 milliseconds, subject to the
hardware's actual requirements. The controller would continue monitoring the
robot while the language model was generating a plan. My planner's responses
take many seconds and can contain arithmetic or ordering mistakes, so it
should not perform this fast feedback control. Safety stops must work without
waiting for a model response or a network request.

### 8.3 World model

Before choosing another site, the system would need to predict travel and
sampling time, battery use, remaining container capacity and whether the
route is accessible. It would also need to estimate how a delay affects later
deadlines. These predictions should come from measured robot state, validated
maps and supplied sampling requirements. A language model's plausible guess
would not establish that a route is open or that a sample remains valid.
Missing or stale information would require a new observation or human input
before the robot commits to an action.

### 8.4 Success detection and escalation

Success would require independent confirmation that the robot reached the
approved location, used the correct labeled container, collected the specified
amount and recorded the required time and status. Saying that sampling is
complete would not be enough. The system would stop and escalate when a path
is blocked, a sensor disagrees with the predicted state, a required deadline
cannot be met, or information needed to assess safety is unavailable. The
lower layer would place the robot in a safe stopped state, and the harness
would explain the conflict and request a decision. The current project only
suggests schedules and has no physical-system control connection.

## 9. How to run

Use the Hermes and Ollama setup from class, with this project's skill installed.

1. Open Ollama.
2. Open Windows Terminal and run:

```powershell
ollama launch hermes-desktop --model qwen3.5:4b
```

3. In Hermes, open a new chat and confirm the model is `qwen3.5:4b`.
4. Type `/daily-task-prioritizer`, followed by your tasks, deadlines, importance,
   estimated durations and available time.

To run the repeated evaluation, keep Ollama running, open a terminal in the
project folder and use Python 3:

```powershell
python eval/run_evaluation.py
```

The same evaluation is available in [the notebook](eval/evaluation.ipynb).
Saved case/repeat pairs are skipped. Details and checker-test commands are in
[eval/README.txt](eval/README.txt). This evaluates the notebook reproduction,
not the Hermes Desktop interface.

For a new Ollama setup, install Ollama using the class procedure and download
the model once with `ollama pull qwen3.5:4b`. Install this project's current
skill/SKILL.md using the Hermes skill setup from class before demonstrating it;
the saved Hermes development chats used earlier skill revisions. The Python
calculation tool is imported by the notebook harness, not installed as a
Hermes tool. To grade the saved runs without generating new model responses,
use `python eval/grade.py`.

For the two-minute presentation, open the [recorded-run demo](eval/demo.html)
locally. The [speaking script](eval/demo-script.txt) explains one success, one
failure and one clarification request using saved outputs.

## Repository contents

| Folder | Contents |
| --- | --- |
| skill/ | SKILL.md and empty scripts/ and references/ folders preserved by .keep files |
| tools/ | Read-only calculation tool and its documentation |
| config/ | Sanitized actual Hermes configuration, model metadata and notebook settings |
| eval/ | Cases, checks, checker tests, notebooks, runner, grading and results |
| traces/ | Actual model/tool runs and linked failure excerpts in JSON/JSONL |
