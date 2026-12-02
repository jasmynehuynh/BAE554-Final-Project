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
