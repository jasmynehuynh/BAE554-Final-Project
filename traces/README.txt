Saved project conversations

These four JSONL files were extracted read-only from the local Hermes session
database. Each file contains one JSON object with the saved messages and selected
session metadata. The original Hermes chats were not changed. This is a custom
SQLite extraction, not the output of the Hermes export command. Field selection
and omissions are documented in each file's provenance block.

manual-natural-planning.jsonl: the initial planning request and two greetings.
manual-explicit-planning.jsonl: feasible plan with the baseline skill loaded.
manual-baseline-overload.jsonl: overload response with duration/deadline confusion.
manual-revised-overload.jsonl: revised skill loaded, correct total, wrong urgency.

Skill loading is confirmed by the full skill text expanded into the saved user
message in the three explicit tests. No tool calls are recorded. The first
natural-language session does not establish automatic skill loading.
Both baseline and revised overload requests use the same task instruction.
The baseline and revised skill bodies match the saved project versions exactly.
The saved session model is qwen3.5:4b. Temperature is not recorded, so it cannot
be verified for these conversations. Do not count them as the completed three-
repeat positive-temperature evaluation. See manifest.json for file hashes.

Review exported files before sharing. Keep future structured evaluation records
separate from these manual observations; eval/grade.py does not grade these files.

manual-current-skill-arithmetic.json records a later owner-pasted Hermes
answer with contradictory timing. Its provenance and manual Partial outcome
are documented in the JSON. It is outside the 36-run notebook evaluation.

manual-current-skill-hermes.jsonl preserves the selected two-message current
Hermes test exchange, read-only from the local database. Its expanded skill
text matches the current project skill. Configuration and unrelated sessions
were omitted. No tool calls or temperature setting are recorded. It remains
separate from the controlled 36-run batch.

The current-skill missing-duration exchange is also included in that file.
It asked for the missing estimate and supplied no final schedule (manual Pass).
Both current-skill exchanges are outside the official 36-run batch.
