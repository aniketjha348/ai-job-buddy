#!/usr/bin/env python3
"""Quick prerequisite check for AI Job Search.

Run: python tools/doctor.py [--json]
"""
import argparse
import json
import shutil
import sys


def collect_checks():
    checks = [
        ("Python 3.10+", sys.version_info >= (3, 10), f"{sys.version.split()[0]}"),
        ("Bun", shutil.which("bun") is not None, shutil.which("bun") or "missing"),
        ("lualatex", shutil.which("lualatex") is not None, shutil.which("lualatex") or "missing"),
        ("xelatex", shutil.which("xelatex") is not None, shutil.which("xelatex") or "missing"),
        ("pdftotext (optional)", shutil.which("pdftotext") is not None, shutil.which("pdftotext") or "missing"),
        ("pdfinfo (optional)", shutil.which("pdfinfo") is not None, shutil.which("pdfinfo") or "missing"),
    ]
    try:
        import pypdf  # noqa: F401
        checks.append(("pypdf (optional)", True, "installed"))
    except Exception:
        checks.append(("pypdf (optional)", False, "missing - ATS text check degrades"))
    return checks


def main():
    parser = argparse.ArgumentParser(description="Check AI Job Search prerequisites.")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()

    checks = collect_checks()
    failed = False
    rows = []
    for name, ok, detail in checks:
        optional = "optional" in name
        status = "OK" if ok else ("OPTIONAL MISSING" if optional else "MISSING")
        if not ok and not optional:
            failed = True
        rows.append({"name": name, "ok": ok, "optional": optional, "status": status, "detail": detail})

    if args.json:
        print(json.dumps({"ok": not failed, "checks": rows}, indent=2))
    else:
        for row in rows:
            print(f"[{row['status']}] {row['name']}: {row['detail']}")
        if failed:
            print("\nSome required tools are missing. See SETUP.md for install instructions.")
        else:
            print("\nAll required tools are available.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
