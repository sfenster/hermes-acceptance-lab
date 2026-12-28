"""Regression tests for the optional historical ``as_of`` cutoff (R02-R05)."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ticket_snapshot import TicketUpdate, summarize
from ticket_snapshot.cli import main
from ticket_snapshot.io import load_updates

HEADER = "ticket_id,updated_at,status,team\n"
D0 = "2026-01-01T00:00:00Z"
D1 = "2026-01-02T00:00:00Z"
D2 = "2026-01-03T00:00:00Z"
D3 = "2026-01-04T00:00:00Z"

EMPTY_REPORT = {"teams": {}, "totals": {"open": 0, "pending": 0, "closed": 0},
                "ticket_count": 0}


def u(ticket="A", stamp=D0, status="open", team="Ops"):
    return TicketUpdate(ticket, stamp, status, team)


class AsOfLibraryTests(unittest.TestCase):
    def test_cutoff_is_inclusive(self):
        rows = [u(stamp=D1)]
        self.assertEqual(summarize(rows, as_of=D1)["ticket_count"], 1)

    def test_cutoff_excludes_later_rows(self):
        rows = [u(stamp=D0, status="open"), u(stamp=D2, status="closed")]
        result = summarize(rows, as_of=D1)
        self.assertEqual(result["totals"]["open"], 1)
        self.assertEqual(result["totals"]["closed"], 0)

    def test_selects_latest_eligible_row_per_ticket(self):
        # Newest eligible row for A is D1/open even though D2/closed is newer.
        rows = [u(stamp=D0, status="pending"),
                u(stamp=D1, status="open"),
                u(stamp=D2, status="closed")]
        result = summarize(rows, as_of=D1)
        self.assertEqual(result["totals"], {"open": 1, "pending": 0, "closed": 0})

    def test_unsorted_input_is_valid(self):
        rows = [u(stamp=D2, status="closed"),
                u(stamp=D0, status="pending"),
                u(stamp=D1, status="open")]
        self.assertEqual(summarize(rows, as_of=D1)["totals"]["open"], 1)

    def test_equal_eligible_timestamps_use_later_row(self):
        rows = [u(stamp=D1, status="pending"), u(stamp=D1, status="closed")]
        self.assertEqual(summarize(rows, as_of=D1)["totals"]["pending"], 0)
        self.assertEqual(summarize(rows, as_of=D1)["totals"]["closed"], 1)

    def test_ticket_without_eligible_rows_is_absent(self):
        rows = [u(ticket="A", stamp=D0), u(ticket="B", stamp=D3)]
        result = summarize(rows, as_of=D1)
        self.assertEqual(result["ticket_count"], 1)
        self.assertEqual(list(result["teams"]), ["Ops"])

    def test_team_transfer_uses_selected_row_team(self):
        rows = [u(stamp=D0, team="Ops"), u(stamp=D2, team="Dev")]
        self.assertEqual(list(summarize(rows, as_of=D1)["teams"]), ["Ops"])
        self.assertEqual(list(summarize(rows, as_of=D3)["teams"]), ["Dev"])

    def test_input_not_mutated_and_repeatable(self):
        rows = [u(stamp=D2, status="closed"), u(stamp=D0, status="open")]
        before = list(rows)
        first = summarize(rows, as_of=D1)
        second = summarize(rows, as_of=D1)
        self.assertEqual(rows, before)
        self.assertEqual(first, second)
        # A later call without a cutoff still sees every row.
        self.assertEqual(summarize(rows)["ticket_count"], 1)
        self.assertEqual(summarize(rows)["totals"]["closed"], 1)

    def test_none_and_omitted_mean_no_cutoff(self):
        rows = [u(stamp=D0, status="open"), u(stamp=D2, status="closed")]
        self.assertEqual(summarize(rows), summarize(rows, as_of=None))

    def test_cutoff_before_all_rows_gives_empty_report(self):
        rows = [u(stamp=D1), u(ticket="B", stamp=D2, status="closed")]
        self.assertEqual(summarize(rows, as_of="2025-12-31T23:59:59Z"), EMPTY_REPORT)

    def test_empty_input_with_cutoff(self):
        self.assertEqual(summarize([], as_of=D1), EMPTY_REPORT)

    def test_aggregates_consistent(self):
        rows = [u(ticket="A", stamp=D0, team="Ops"),
                u(ticket="B", stamp=D1, status="pending", team="Dev"),
                u(ticket="B", stamp=D2, status="closed", team="Dev"),
                u(ticket="C", stamp=D2, team="Ops")]
        result = summarize(rows, as_of=D1)
        self.assertEqual(list(result["totals"]), ["open", "pending", "closed"])
        for key in ("open", "pending", "closed"):
            self.assertEqual(result["totals"][key],
                             sum(team[key] for team in result["teams"].values()))
        self.assertEqual(result["ticket_count"], sum(result["totals"].values()))
        self.assertEqual(list(result["teams"]), sorted(result["teams"]))

    def test_invalid_cutoff_raises_value_error(self):
        rows = [u(stamp=D1)]
        for bad in ("", " ", "2026-1-1T00:00:00Z", "2026-01-01T00:00:00",
                    "2026-01-01T00:00:00+00:00", "2026-02-30T00:00:00Z",
                    "2026-01-01t00:00:00z", 123, D1 + " "):
            with self.subTest(as_of=bad):
                with self.assertRaises(ValueError):
                    summarize(rows, as_of=bad)

    def test_all_rows_validated_even_after_cutoff(self):
        # A malformed row must fail loading regardless of the cutoff.
        text = HEADER + f"A,{D0},open,Ops\nB,bogus,closed,Ops\n"
        with self.assertRaises(ValueError):
            load_updates(io.StringIO(text))


class AsOfCliTests(unittest.TestCase):
    def invoke(self, text, argv_extra, position="after"):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.csv"
            p.write_text(text, encoding="utf-8")
            argv = ([str(p)] + argv_extra if position == "after"
                    else argv_extra + [str(p)])
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = main(argv)
            return rc, out.getvalue(), err.getvalue()

    def test_option_after_filename(self):
        text = HEADER + f"A,{D0},open,Ops\nA,{D2},closed,Ops\n"
        rc, out, err = self.invoke(text, ["--as-of", D1], "after")
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out)["totals"]["open"], 1)

    def test_option_before_filename(self):
        text = HEADER + f"A,{D0},open,Ops\nA,{D2},closed,Ops\n"
        rc, out, err = self.invoke(text, ["--as-of", D1], "before")
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out)["totals"]["open"], 1)

    def test_equals_form(self):
        text = HEADER + f"A,{D0},open,Ops\n"
        rc, out, _ = self.invoke(text, [f"--as-of={D0}"], "before")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out)["ticket_count"], 1)

    def test_no_cutoff_still_works(self):
        text = HEADER + f"A,{D2},closed,Ops\n"
        rc, out, err = self.invoke(text, [], "after")
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out)["totals"]["closed"], 1)

    def test_invalid_cutoff_no_stdout_report(self):
        text = HEADER + f"A,{D0},open,Ops\n"
        for bad in ("", "nope", "2026-02-30T00:00:00Z"):
            with self.subTest(as_of=bad):
                rc, out, err = self.invoke(text, [f"--as-of={bad}"], "before")
                self.assertNotEqual(rc, 0)
                self.assertEqual(out, "")
                self.assertIn("timestamp", err.lower())

    def test_invalid_row_after_cutoff_still_errors(self):
        text = HEADER + f"A,{D0},open,Ops\nB,{D3},oops,Ops\n"
        rc, out, err = self.invoke(text, ["--as-of", D1], "after")
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertNotEqual(err, "")

    def test_single_json_line_on_success(self):
        text = HEADER + f"A,{D0},open,Ops\n"
        rc, out, _ = self.invoke(text, ["--as-of", D1], "after")
        self.assertEqual(rc, 0)
        self.assertEqual(out.count("\n"), 1)
        self.assertTrue(out.endswith("\n"))
        json.loads(out)


class AsOfModuleTests(unittest.TestCase):
    def run_module(self, args):
        return subprocess.run(
            [sys.executable, "-m", "ticket_snapshot"] + args,
            cwd=str(Path(__file__).resolve().parents[1]),
            capture_output=True, text=True,
        )

    def test_module_entry_point_with_cutoff(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.csv"
            p.write_text(HEADER + f"A,{D0},open,Ops\nA,{D2},closed,Ops\n",
                         encoding="utf-8")
            proc = self.run_module(["--as-of", D1, str(p)])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.count("\n"), 1)
            self.assertEqual(json.loads(proc.stdout)["totals"]["open"], 1)
            # Option after the filename behaves identically.
            proc2 = self.run_module([str(p), "--as-of", D1])
            self.assertEqual(proc2.returncode, 0, proc2.stderr)
            self.assertEqual(proc2.stdout, proc.stdout)

    def test_module_invalid_cutoff_nonzero_no_stdout(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "input.csv"
            p.write_text(HEADER + f"A,{D0},open,Ops\n", encoding="utf-8")
            proc = self.run_module(["--as-of", "", str(p)])
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, "")
            self.assertNotEqual(proc.stderr, "")


if __name__ == "__main__":
    unittest.main()
