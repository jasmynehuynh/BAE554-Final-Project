Calculation tool

schedule_math.py provides calculate_time(available_minutes, tasks). It validates
numeric inputs and returns work totals, mandatory-work shortfall, deadline order
and an earliest-deadline calculation without breaks. It does not invent missing
durations, determine sampling protocols, or change any task.

The notebook harness invokes this read-only tool automatically when all task
durations are known. The model receives the result as task context. It does not
select tools or execute commands. Hermes Desktop development sessions are a
separate prototype; the saved sessions show no tool calls.
