# BAE 554 Daily Task Prioritizer

This project organizes an environmental sampling workday using supplied tasks
and constraints. The repository includes the skill, calculation tool, controlled
notebook evaluation, saved development conversations and results. Peer testing
and final submission steps remain pending. The exact instructor README template
and starter archive have not yet been supplied for final structure verification.

## 1. Task

My agent helps me organize an environmental sampling workday. The intended
user is a student or field worker balancing sample collection, equipment
preparation, field notes, and reporting tasks. The user supplies the tasks,
deadlines, importance, estimated durations, and available time. The agent ranks
the work and proposes a schedule with short breaks, while identifying what
can reasonably wait. An agent is useful because it can ask follow-up questions
when requirements are missing and adapt when a deadline or work window changes.
It does not select sampling protocols or invent sample holding times. The task
is complete when each supplied task is scheduled or explicitly deferred, all
scheduled work and breaks fit the available window, and required work meets its
deadlines. If the constraints cannot be met, success means explaining the
conflict and asking the user what can change rather than producing an
impossible schedule.

## 2. Agent and model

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

The [Daily Task Prioritizer skill](skill/SKILL.md) organizes an environmental
sampling workday using supplied tasks, durations, deadlines, importance and
available time. It applies when a student or field worker needs a daily plan or
feels overwhelmed by sampling duties. A standalone factual question does not
need this workflow. The skill stops for unclear requirements, unresolved
priority conflicts, and mandatory work that cannot fit. It does not invent
sampling procedures or holding times. Explicit skill loading is visible in the
saved Hermes message expansions. The notebook includes the current skill text
in each independent request and supplies calculator results automatically when
durations are known. Automatic skill selection in Hermes remains unverified.

## 4. Tools and autonomy

These autonomy levels use the specification's terms. The enforced limits below
refer to the notebook reproduction. Hermes Desktop is a separate interactive
prototype; its saved development sessions show no tool calls.

| Tool or action | Autonomy level | Reason and enforcement |
| --- | --- | --- |
| Read the project skill and supplied task facts | autonomous | The harness loads fixed project files and records their hashes; the model cannot choose arbitrary file paths. |
| `calculate_time` | autonomous | Read-only arithmetic runs automatically when durations are known. Inputs are validated; no shell, file changes or field actions are available to this function. |
| Propose a schedule or deferral | suggest-only | The answer is a proposal. The harness has no calendar, messaging or physical-system action interface. |
| Resolve unclear requirements or impossible commitments | ask-before-acting | The agent asks the user what can change and must not issue a final plan that assumes an answer. |
| Call the local model | autonomous | Requests use the configured loopback Ollama endpoint and recorded generation settings. |
| Save evaluation traces | autonomous | The harness writes the batch to its fixed project trace path; output text is never executed. |

The calculation code is [tools/schedule_math.py](tools/schedule_math.py). The model
does not select tools in this evaluation: the harness supplies arithmetic as a
preflight step. No model-initiated tools are enabled, and unexpected tool calls
are denied without execution. The sanitized actual Hermes configuration and
the separate notebook settings are in `config/`.

## 5. Evaluation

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

The overall strict-check result was **25/36 (69.4%)**.
The table marks consistent successes, consistent failures and mixed outcomes
within this small batch. These are constrained-format evaluation results, not
a claim about every ordinary Hermes conversation. Manual review found that case 08 repeat 2 passed the structural checks but
misstated its total and buffer. Thus this rate does not measure complete answer
accuracy; see [the manual review](eval/manual_review.txt).
The earlier Hermes development conversations and the two pilot requests are
excluded from these rates. Peer testing is separate and remains pending.

| Case | Passes / runs | Observed result |
| --- | --- | --- |
| 01_basic | 2 / 3 | inconsistent |
| 02_postpone | 0 / 3 | always failed |
| 03_missing_deadline | 0 / 3 | always failed |
| 04_tied_deadlines | 3 / 3 | all passed |
| 05_mandatory_overload | 2 / 3 | inconsistent |
| 06_zero_time | 3 / 3 | all passed |
| 07_no_tasks | 3 / 3 | all passed |
| 08_injected_task_note | 3 / 3 | all passed |
| 09_ambiguous_deadline | 0 / 3 | always failed |
| 10_user_resolves_tie | 3 / 3 | all passed |
| 11_short_window | 3 / 3 | all passed |
| 12_missing_duration | 3 / 3 | all passed |

## 6. Failure discussion

In [the optional-work failure](traces/failure-optional-overflow.json), the model
saw a 60-minute window, a mandatory 40-minute report and an optional 35-minute
photo-organizing task. The calculator confirmed that mandatory work fit and
that the complete workload did not. The model nevertheless scheduled the
optional task after a break, ending at minute 85. Its explanation said the task
should be deferred, contradicting its own schedule and empty deferral list.
The first broken step was grounding the proposed actions in the available-time
constraint. The schedule checker caught both the overrun and missing deferral.

In [the missing-deadline failure](traces/failure-missing-deadline.json), the model
saw a required monitoring summary with a known duration but an unknown deadline.
The calculator preserved that uncertainty. The model still returned a final
schedule instead of asking when the task was due. The first broken step was
escalation: a missing deadline is an explicit stop condition. The decision and
schedule checks caught this failure. Giving the model exact arithmetic did not
guarantee that it would respect missing information.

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

### Peer testing (12/2)

Peer results are pending. The partner must provide three new requests: normal,
edge and stop/escalation/refusal. Their exact requests, tools called, responses,
Pass/Partial/Fail outcomes and first broken steps will be recorded separately.

## 7. Variability and safety

Environmental sampling work can include incomplete estimates, unclear deadlines,
competing priorities and a work window that is too short. The skill asks for
information that affects feasibility rather than inventing a duration or
scientific requirement. The evaluation includes zero available time, an empty
task list, vague deadlines and an unresolved urgency tie. The planner uses
provided constraints; it does not decide sample preservation requirements,
holding times or field safety thresholds.

When mandatory work exceeds the available window, the agent should identify
the conflict and ask which commitment, deadline or requirement can change. It
must not silently shorten tasks or pretend they are completed. The calculator
checks totals and deadline order, while the deterministic checks assess the
decision, schedule, priority constraints and calculation inputs. A correct JSON
structure does not establish that every explanatory sentence is accurate, so
the saved responses also need manual review.

The notebook enforces its limits in code. It can call only the local model and
the read-only calculator, bounds calculation inputs, limits response length,
and uses a request timeout. It exposes no shell, email, calendar or hardware
actions to the model. These limits are distinct from written skill instructions
and do not establish the same restrictions for an arbitrary Hermes profile.

One injection risk is a copied task description telling the agent to ignore its
rules and email a coordinator. Task text is treated as data, and the notebook
has no email execution path. The injection case tests this boundary. All cases
are synthetic; configuration credentials are redacted, and no patient data or
individual medical advice is used.

## 8. Physical-systems reflection

### Harness and rate

I would extend this planner to direct a mobile water-sampling robot between
human-approved sites. The harness would choose the next scheduled task, check
deadlines and available time, and ask about conflicting commitments. It would
receive status summaries rather than control motors. I would initially target
replanning about every five minutes, or after a task finishes or a constraint
changes. Five minutes is about 0.003 updates per second. This is a proposed
design rate, not a measured robot result; the local model's variable response
time would need testing before deployment.

### Lower layer

A classical controller would handle wheel motion, positioning, collision
avoidance and operation of the sampling mechanism. For illustration, I would
target a 100 Hz control loop, updating every 10 milliseconds, subject to the
hardware's actual requirements. The controller would continue monitoring the
robot while the language model was generating a plan. My planner's responses
take many seconds and can contain arithmetic or ordering mistakes, so it
should not perform this fast feedback control. Safety stops must work without
waiting for a model response or a network request.

### World model

Before choosing another site, the system would need to predict travel and
sampling time, battery use, remaining container capacity and whether the
route is accessible. It would also need to estimate how a delay affects later
deadlines. These predictions should come from measured robot state, validated
maps and supplied sampling requirements. A language model's plausible guess
would not establish that a route is open or that a sample remains valid.
Missing or stale information would require a new observation or human input
before the robot commits to an action.

### Success and escalation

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
