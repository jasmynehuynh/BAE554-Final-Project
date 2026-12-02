Running and saving evaluations

Opening Hermes normally is described in README Section 9. These instructions
are for the course evaluation, not for starting an ordinary planning chat.

1. Use the 12 synthetic cases in cases.json. Keep the model and skill version
   fixed for a set of runs. Verify a temperature above zero in Hermes; the
   recorder's temperature argument does not set Hermes's sampling parameters.
2. Open a fresh Hermes conversation for each independent run. Request the
   format in response_format.txt, then supply the case's request. Explicitly
   load daily-task-prioritizer and save evidence that it loaded. Test natural
   triggering separately from explicit skill loading.
3. Save the final response and export the complete Hermes conversation/tool
   trace. In the project folder, create work/ and use it for local files, for
   example work/response.txt and work/hermes-export.json. Review exports for
   secrets or private information before recording or committing them.
4. Record the actual completed run from a terminal in the project folder:

python eval/record_run.py --case 01_basic --repeat 1 --model qwen3.5:4b --temperature 0.7 --response work/response.txt --trace work/hermes-export.json

Substitute the real case ID, repeat number, model, temperature and filenames.
The command preserves the export in traces/ and records the raw final response.
It does not invoke Hermes or independently verify the reported settings.
Use a new repeat number for each run; existing records are not overwritten.

5. Run every case at least three times. Twelve cases require at least 36 runs.
   Keep baseline and revised skill runs in separate evaluation copies so their
   results are not pooled. Record the exact skill version and settings.
6. Test the checker code and grade the saved runs:

python -m unittest discover -s eval -p test_checks.py -v
python eval/grade.py

The grader writes eval/results.csv and eval/results.json. Missing cases are
untested, not passes. Mixed results are marked inconsistent. Manually review
explanation accuracy, skill-loading activity, tool calls and trace completeness.
Checker unit-test fixtures are not real agent runs.

There is no script that automatically invokes Hermes for all cases in this
project yet. Match the evaluation workflow to the full project specification.
