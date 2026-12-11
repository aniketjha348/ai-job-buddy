#!/usr/bin/env python3
"""Check for unfilled profile placeholders.

Run: python tools/check_profile.py [--json]
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [ROOT / "CLAUDE.md"] + sorted((ROOT / ".claude" / "skills" / "job-application-assistant").glob("*.md"))
pattern = re.compile(r"\[[A-Z][A-Z0-9_]*\]")


def find_placeholders():
    findings = []
    for path in FILES:
        if not path.exists():
            continue
        for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if pattern.search(line):
                findings.append({
                    "file": path.relative_to(ROOT).as_posix(),
                    "line": i,
                    "text": line.strip(),
                })
    return findings


def main():
    parser = argparse.ArgumentParser(description="Report unfilled profile placeholders.")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()

    findings = find_placeholders()
    if args.json:
        print(json.dumps({"clean": not findings, "findings": findings}, indent=2))
    else:
        if findings:
            for finding in findings:
                print(f"{finding['file']}:{finding['line']}: {finding['text']}")
        else:
            print("No placeholder tokens found in profile files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
