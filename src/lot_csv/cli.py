"""Command line for lot-csv."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

from . import __version__
from .check import audit, parse_date


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="lot-csv",
        description="Check a lot and expiry CSV for expired, short-dated and missing dates.",
    )
    p.add_argument("--version", action="version", version=f"lot-csv {__version__}")
    p.add_argument("file")
    p.add_argument("--today", help="comparison date as YYYY-MM-DD (default: the system date)")
    p.add_argument("--warn-days", type=int, default=30, help="short-dated warning window in days (default 30)")
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    p.add_argument("--format", choices=("text", "json"), default="text")
    a = p.parse_args(argv)
    try:
        today = parse_date(a.today) if a.today else date.today()
        if today is None:
            raise ValueError("today is empty")
        findings, summary = audit(Path(a.file), today=today, warn_days=a.warn_days)
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.format == "json":
        json.dump({"summary": summary, "findings": [f.__dict__ for f in findings]}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(
            f"{summary['rows']} row(s), today {summary['today']}, warn {summary['warn_days']}d: "
            f"{summary['errors']} error(s), {summary['warnings']} warning(s)"
        )
        for f in findings:
            print(f"  {f.line()}")
    errors = any(f.level == "error" for f in findings)
    warnings = any(f.level == "warning" for f in findings)
    if errors or (a.strict and warnings):
        return 1
    return 0
