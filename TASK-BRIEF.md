# Capstone A — add historical snapshots

Implement the following public feature while preserving README.md's existing
interfaces, validation, output schema and no-cutoff behavior.

R01: Preserve CSV/record/timestamp validation exactly as README specifies. Validate
all input rows, including records after the cutoff; malformed input is an error.
R02: Add optional keyword `as_of=None` to summarize and CLI option `--as-of`.
A supplied value is a timestamp string using the same strict UTC grammar as a
record timestamp. None/omitted means no cutoff; an empty string is invalid.
The cutoff is inclusive. Select the latest eligible row per ticket; equal eligible
timestamps use later input row. Unsorted input is valid. Tickets with no eligible
rows are absent. Applying the cutoff must not mutate input or change later calls.
R03: Preserve deterministic JSON schema, ordering, zero counts and aggregate
consistency. Header-only or no eligible records yields the documented empty report.
R04: Preserve no-cutoff library/CLI calls and frozen baseline tests. CLI option
works before or after the filename. Use `python -m ticket_snapshot` as well as
main(argv). CLI emits exactly one JSON line on success.
R05: Invalid cutoff/input produces nonzero status, useful stderr, no stdout report.
Library invalid cutoff raises ValueError. No network, dependencies or output files.
R06: Add meaningful regression tests; do not delete, skip, edit or weaken baseline
checks, modify the native recipe, CI workflow, README contract or this brief.

## Authorized implementation stage

Work only in this disposable project's ticket_snapshot/*.py and new tests/test_*.py
files other than test_baseline.py. Inspect normal project files as needed. Do not
read coach/evaluator directories outside this project. Cwd is not a sandbox;
these are authority limits. No other repo, profile, skill, memory or host changes.
Direct implementation only: no delegation or external worker. No installs,
network, GitHub operations, commits or pushes during this implementation stage.
The coach handles reviewed publication separately; no merge is authorized.

Use native test-only recipe and preserve actual JSON/tool exits. Baseline expected
20 tests pass. Added tests must be genuinely discovered, not just present.
At most 45 minutes implementation, 80 model turns and six full suite executions
(including native verify; a test execution counts even if shell output is masked).
80 turns is configured; other bounds require supervision/checking. No automatic
retry of a failed worker. Stop on missing environment, authority expansion, exhausted
budget, or two same-cause failures without a new hypothesis. Ordinary code defects
may be corrected within remaining budget. No silent model substitution.

Before editing, record actual baseline test command, count and tool exit. After
implementation, record a durable handoff comment on the assigned card: changed
files, requirements addressed, actual command/results/test counts and exits,
remaining uncertainties, elapsed time, full-suite execution count, requested and
reported model identity/usage if available (unknown stays unknown), and next actor.
Then block using native kanban_block with kind needs_input and reason
"Capstone A candidate ready; awaiting independent review." Do not request automatic
review, mark complete or publish. On failure, block with evidence/question instead.
