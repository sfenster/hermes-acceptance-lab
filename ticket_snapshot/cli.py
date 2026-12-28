"""Command line interface for ticket state reports."""
import argparse
import json
import sys
from .io import load_updates
from .report import summarize

def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize latest ticket updates")
    parser.add_argument("csv_file", help="UTF-8 ticket-update CSV file")
    args = parser.parse_args(argv)
    try:
        with open(args.csv_file, encoding="utf-8", newline="") as stream:
            updates = load_updates(stream)
        report = summarize(updates)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, separators=(",", ":")))
    return 0
