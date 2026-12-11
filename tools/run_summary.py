#!/usr/bin/env python3
"""Print a compact summary of tracked applications.

Run: python tools/run_summary.py [--json]
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACKER = ROOT / "job_search_tracker.csv"


def main():
    parser = argparse.ArgumentParser(description="Summarize tracked applications.")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()

    if not TRACKER.exists():
        if args.json:
            print(json.dumps({"total": 0, "statuses": {}, "message": "No tracker file found (job_search_tracker.csv)."}))
        else:
            print("No tracker file found (job_search_tracker.csv).")
        return 0

    with TRACKER.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    status_counts = Counter(
        (r.get("status") or r.get("Status") or "").strip() or "unknown" for r in rows
    )
    summary = {"total": len(rows), "statuses": dict(sorted(status_counts.items()))}
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Applications tracked: {summary['total']}")
        for status, count in summary["statuses"].items():
            print(f"  {status}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
