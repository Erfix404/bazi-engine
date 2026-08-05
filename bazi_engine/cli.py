#!/usr/bin/env python3
"""bazi — BaZi Four Pillars CLI.

Usage:
  bazi "1990-06-15 10:30" --offset 5.5 --gender male
  bazi "1984-02-05 08:00" --offset 8 --gender female --format text
  bazi "1990-06-15" --offset 5.5 --json

Positional arg: a date in YYYY-MM-DD or YYYY-MM-DD HH:MM (24h). The time
zone is applied via --offset (hours east of UTC). Output: text report or
JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime

from .report import build_chart, render_text


def parse_datetime(s: str) -> datetime:
    s = s.strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"cannot parse date: {s!r} (use YYYY-MM-DD [HH:MM])")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bazi", description=__doc__)
    ap.add_argument("birth", help="YYYY-MM-DD [HH:MM]")
    ap.add_argument("--offset", type=float, default=0.0,
                    help="timezone offset in hours east of UTC (default 0)")
    ap.add_argument("--gender", default="unknown",
                    choices=("male", "female", "unknown", "m", "f"),
                    help="gender for luck-pillar direction")
    ap.add_argument("--format", choices=("text", "json"), default="text")
    ap.add_argument("--luck", type=int, default=8, help="luck pillars count")
    ap.add_argument("--annual", type=int, default=10, help="annual pillars count")
    args = ap.parse_args(argv)

    try:
        birth = parse_datetime(args.birth)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    chart = build_chart(birth, args.offset, args.gender,
                        luck_count=args.luck, annual_count=args.annual)
    if args.format == "json":
        json.dump(chart, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print(render_text(chart))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())