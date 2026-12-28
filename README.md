# Ticket Snapshot

Python 3.13, standard library only. This baseline summarizes current ticket state.
The requested feature is historical snapshots; see TASK-BRIEF.md.

## Existing public interfaces

- `ticket_snapshot.TicketUpdate(ticket_id, updated_at, status, team)` is a frozen
  validated record. Its positional fields and validation remain compatible.
- `ticket_snapshot.io.load_updates(text_stream)` returns a list of TicketUpdate.
- `ticket_snapshot.summarize(updates)` accepts a list of these records without
  changing that list or its records. A new optional keyword may extend it.
- `python -m ticket_snapshot INPUT.csv` writes one compact JSON line on success.
  `ticket_snapshot.cli.main(argv=None)` returns 0 on success, 2 for input errors.
  Argument-parser errors may raise SystemExit(2). Preserve both entry points.

CSV must have exactly this header, in this order, with no additional fields:
`ticket_id,updated_at,status,team`. Header-only input is valid; an empty file is
invalid. Standard CSV quoting is supported, blank physical lines ignored, and
wrong field counts rejected. Decode as UTF-8. IDs and teams must contain at
least one non-whitespace character; preserve their exact spelling (including
surrounding whitespace), case and Unicode. Status is exactly `open`, `pending`
or `closed`. Timestamp is exactly `YYYY-MM-DDTHH:MM:SSZ`, ASCII digits, with a
valid calendar date/time (years 0001–9999; no leap seconds/offsets/fractions).
Every record must validate, even if it would later be excluded by a cutoff.
No partial stdout report on any input, decoding, file or cutoff error.

Selection without cutoff: choose the latest timestamp per ticket, independently
of input order. If timestamps tie, choose the later input list item (CSV data row).
Ticket IDs are case-sensitive. Use only that selected row's team/status, so a
team transfer does not leave a ticket counted in its previous team.

Output shape, including empty input:

```json
{"teams":{},"totals":{"open":0,"pending":0,"closed":0},"ticket_count":0}
```

For nonempty results, `teams` maps team names to the same three status keys/counts.
Team keys use Python string sort order; status keys always open, pending, closed.
Top-level key order is teams, totals, ticket_count. Counts and ticket_count are
integers; totals equal sums across teams and ticket_count equals sum of totals.
Do not include teams with no selected tickets. Emit Unicode directly, not forced
ASCII escapes; one trailing newline. No output files or network calls.

## Verification

From project root:

```
/Users/scottfenstermaker/.pyenv/versions/3.13.3/bin/python3 -m unittest discover -s tests -v
```

Native test-only recipe: `hermes verify --json`. The recipe uses the same command.
GitHub Actions uses Python 3.13 (patch release may differ) and the same discovery.
Existing tests/test_baseline.py is the frozen compatibility suite. Put new
regression tests in additional test files. No dependencies or installation needed.
