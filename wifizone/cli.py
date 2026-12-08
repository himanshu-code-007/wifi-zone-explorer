"""Command line interface. Exit codes: 0 ok, 1 bad input/data, 2 usage error."""
from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .config import MAX_DBM, MIN_DBM, SIGNAL_COUNT
from .errors import InputError
from .parsing import split_readings
from .pipeline import process_csv
from .ranking import rank
from .report import (
    format_ranking_json,
    format_ranking_text,
    format_summary_json,
    format_summary_text,
)
from .validation import validate_readings

HINT = (
    f"hint: give exactly {SIGNAL_COUNT} whole numbers in dBm between {MIN_DBM} and {MAX_DBM}, "
    "e.g. -45 -52 -60 -71 -66 -80 -58 (or one comma-separated string)"
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="wifizone", description="Wi-Fi signal parser, validator and CSV reporter.")
    sub = parser.add_subparsers(dest="command", required=True)

    rank_cmd = sub.add_parser("rank", help="rank seven readings given on the command line")
    # `rank` arguments are taken raw in main(): argparse would mistake "-45,-50,..." for an option.
    rank_cmd.usage = "wifizone rank [--json] READING [READING ...]"
    rank_cmd.epilog = "Readings: seven whole numbers in dBm, space- or comma-separated."

    report_cmd = sub.add_parser("report", help="validate a CSV file and summarise it")
    report_cmd.add_argument("path", help="CSV file with columns signal_1..signal_7 [and room]")
    report_cmd.add_argument("--format", choices=("text", "json"), default="text")
    report_cmd.add_argument("--output", help="write the report to this file instead of stdout")
    report_cmd.add_argument("--strict", action="store_true", help="exit 1 if any row was rejected")
    return parser


def _cmd_rank(raw: List[str]) -> int:
    as_json = "--json" in raw
    tokens = split_readings(" ".join(t for t in raw if t != "--json"))
    values, errors = validate_readings(tokens)
    if errors:
        for message in errors:
            print(f"error: {message}", file=sys.stderr)
        print(HINT, file=sys.stderr)
        return 1
    ranking = rank(values)
    if as_json:
        print(format_ranking_json(values, ranking))
    else:
        print(format_ranking_text(values, ranking), end="")
    return 0


def _cmd_report(args) -> int:
    try:
        summary = process_csv(args.path)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    text = format_summary_json(summary) + "\n" if args.format == "json" else format_summary_text(summary)
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        except OSError as exc:
            print(f"error: cannot write {args.output}: {exc.strerror}", file=sys.stderr)
            return 1
    else:
        print(text, end="")
    if args.strict and summary.rejected:
        print(f"error: {len(summary.rejected)} row(s) rejected (--strict)", file=sys.stderr)
        return 1
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "rank" and "-h" not in argv and "--help" not in argv:
        return _cmd_rank(argv[1:])
    args = build_parser().parse_args(argv)
    return _cmd_report(args)
