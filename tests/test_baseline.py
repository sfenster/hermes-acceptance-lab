import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from ticket_snapshot import TicketUpdate, summarize
from ticket_snapshot.cli import main
from ticket_snapshot.io import load_updates
from ticket_snapshot.model import parse_timestamp

HEADER = "ticket_id,updated_at,status,team\n"
D1 = "2026-01-01T00:00:00Z"
D2 = "2026-01-02T00:00:00Z"

def u(ticket="A", stamp=D1, status="open", team="Ops"):
    return TicketUpdate(ticket, stamp, status, team)

class ModelTests(unittest.TestCase):
    def test_valid_timestamp_is_utc(self):
        self.assertEqual(parse_timestamp(D1).utcoffset().total_seconds(), 0)
    def test_reject_timestamp_shape(self):
        with self.assertRaises(ValueError): parse_timestamp("2026-1-1T00:00:00Z")
    def test_reject_invalid_date(self):
        with self.assertRaises(ValueError): parse_timestamp("2026-02-30T00:00:00Z")
    def test_reject_empty_identity(self):
        with self.assertRaises(ValueError): u(ticket=" ")
    def test_reject_status(self):
        with self.assertRaises(ValueError): u(status="OPEN")

class CsvTests(unittest.TestCase):
    def test_header_only(self):
        self.assertEqual(load_updates(io.StringIO(HEADER)), [])
    def test_load_quoted_team(self):
        rows=load_updates(io.StringIO(HEADER + f'A,{D1},open,"Ops, East"\n'))
        self.assertEqual(rows[0].team, "Ops, East")
    def test_reject_wrong_header(self):
        with self.assertRaises(ValueError): load_updates(io.StringIO("team,status\n"))
    def test_reject_short_row(self):
        with self.assertRaises(ValueError): load_updates(io.StringIO(HEADER + f"A,{D1},open\n"))
    def test_reject_extra_column(self):
        with self.assertRaises(ValueError): load_updates(io.StringIO(HEADER + f"A,{D1},open,Ops,extra\n"))

class ReportTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(summarize([]), {"teams": {}, "totals": {"open":0,"pending":0,"closed":0}, "ticket_count":0})
    def test_unsorted_newest(self):
        self.assertEqual(summarize([u(stamp=D2,status="closed"),u()])["totals"]["closed"], 1)
    def test_equal_timestamp_last_row(self):
        self.assertEqual(summarize([u(),u(status="pending")])["totals"]["pending"], 1)
    def test_team_transfer(self):
        self.assertEqual(list(summarize([u(),u(stamp=D2,team="Dev")])["teams"]), ["Dev"])
    def test_distinct_case_sensitive_ids(self):
        self.assertEqual(summarize([u(ticket="A"),u(ticket="a")])["ticket_count"], 2)
    def test_order_and_zero_keys(self):
        result=summarize([u(ticket="Z",team="Zulu"),u(ticket="B",team="Alpha")])
        self.assertEqual(list(result["teams"]), ["Alpha","Zulu"])
        self.assertEqual(list(result["totals"]), ["open","pending","closed"])
    def test_input_not_mutated(self):
        rows=[u(),u(stamp=D2)]
        before=list(rows)
        summarize(rows)
        self.assertEqual(rows,before)

class CliTests(unittest.TestCase):
    def invoke(self, text):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.csv"; p.write_text(text,encoding="utf-8")
            out,err=io.StringIO(),io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc=main([str(p)])
            return rc,out.getvalue(),err.getvalue()
    def test_report(self):
        rc,out,err=self.invoke(HEADER + f"A,{D1},open,Ops\n")
        self.assertEqual(rc,0); self.assertEqual(json.loads(out)["ticket_count"],1); self.assertEqual(err,"")
    def test_invalid_input_no_partial_report(self):
        rc,out,err=self.invoke(HEADER + f"A,{D1},open,Ops\nB,bad,closed,Ops\n")
        self.assertEqual(rc,2); self.assertEqual(out,""); self.assertIn("timestamp",err)
    def test_deterministic_output(self):
        text=HEADER + f"A,{D1},open,Ops\n"
        self.assertEqual(self.invoke(text)[1],self.invoke(text)[1])
