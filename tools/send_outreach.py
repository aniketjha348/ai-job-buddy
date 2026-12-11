#!/usr/bin/env python3
"""Send tailored outreach emails with resume attachments via Gmail SMTP + App Password.

Usage:
  python tools/send_outreach.py check-config [--verify-login]
  python tools/send_outreach.py send --to <email> --subject <subj> --body-file <path> [--attach <pdf> ...] [--cc <email>] [--dry-run]

Credentials are read from environment variables or `.env` at the repo root:
  GMAIL_ADDRESS=you@gmail.com
  GMAIL_APP_PASSWORD=xxxx xxxx xxxx xxxx
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import smtplib
import ssl
import sys
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
LOG_FILE = ROOT / "outreach" / "sent_log.jsonl"
SMTP_HOST = "smtp.gmail.com"
SMTP_SSL_PORT = 465
SMTP_STARTTLS_PORT = 587


def smtp_auth_plain(server: smtplib.SMTP, address: str, app_pw: str) -> None:
    """Authenticate via AUTH PLAIN (avoids AUTH LOGIN disconnects on Gmail SMTP)."""
    server.auth("PLAIN", lambda _challenge=None: f"\0{address}\0{app_pw}")


def open_smtp_client(address: str, app_pw: str, timeout: int = 15) -> smtplib.SMTP:
    """Connect and authenticate to Gmail SMTP, trying SSL (465) then STARTTLS (587)."""
    ctx = ssl.create_default_context()
    try:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_SSL_PORT, context=ctx, timeout=timeout)
        smtp_auth_plain(server, address, app_pw)
        return server
    except (smtplib.SMTPServerDisconnected, OSError, ssl.SSLError):
        server = smtplib.SMTP(SMTP_HOST, SMTP_STARTTLS_PORT, timeout=timeout)
        server.ehlo()
        server.starttls(context=ctx)
        server.ehlo()
        smtp_auth_plain(server, address, app_pw)
        return server


def load_dotenv(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key:
            values[key] = val
    return values


def get_credentials() -> tuple[str, str]:
    dotenv = load_dotenv(ENV_FILE)
    address = (os.environ.get("GMAIL_ADDRESS") or dotenv.get("GMAIL_ADDRESS") or "").strip()
    app_pw = (os.environ.get("GMAIL_APP_PASSWORD") or dotenv.get("GMAIL_APP_PASSWORD") or "").replace(" ", "").strip()
    return address, app_pw


def cmd_check_config(verify_login: bool) -> int:
    address, app_pw = get_credentials()
    missing = []
    if not address:
        missing.append("GMAIL_ADDRESS")
    if not app_pw:
        missing.append("GMAIL_APP_PASSWORD")

    if missing:
        print(json.dumps({
            "configured": False,
            "missing": missing,
            "env_file": str(ENV_FILE),
            "instructions": (
                "Create a 16-char Google App Password at https://myaccount.google.com/apppasswords "
                "(requires 2-Step Verification) and add GMAIL_ADDRESS and GMAIL_APP_PASSWORD to .env"
            ),
        }, indent=2))
        return 1

    result: dict[str, object] = {
        "configured": True,
        "gmail_address": address,
        "app_password_length": len(app_pw),
        "env_file_exists": ENV_FILE.is_file(),
    }

    if verify_login:
        try:
            with open_smtp_client(address, app_pw, timeout=15):
                pass
            result["smtp_login"] = "ok"
        except Exception as exc:
            result["smtp_login"] = "failed"
            result["error"] = str(exc)
            print(json.dumps(result, indent=2))
            return 1

    print(json.dumps(result, indent=2))
    return 0


def append_log(entry: dict[str, object]) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def cmd_send(args: argparse.Namespace) -> int:
    address, app_pw = get_credentials()
    if not address or not app_pw:
        print(json.dumps({
            "sent": False,
            "error": "Missing GMAIL_ADDRESS or GMAIL_APP_PASSWORD in environment or .env. Run check-config first.",
        }), file=sys.stderr)
        return 1

    for field_name, value in (("to", args.to), ("cc", args.cc), ("subject", args.subject)):
        if value is not None and ("\r" in value or "\n" in value):
            print(
                json.dumps({"sent": False, "error": f"Invalid newline in --{field_name} header"}),
                file=sys.stderr,
            )
            return 1

    if args.body_file:
        body_path = Path(args.body_file)
        if not body_path.is_file():
            print(json.dumps({"sent": False, "error": f"Body file not found: {body_path}"}), file=sys.stderr)
            return 1
        body = body_path.read_text(encoding="utf-8")
    elif args.body is not None:
        body = args.body
    else:
        print(json.dumps({"sent": False, "error": "Provide --body-file or --body"}), file=sys.stderr)
        return 1

    attachments: list[Path] = []
    for raw_att in args.attach or []:
        att = Path(raw_att)
        if not att.is_file():
            print(json.dumps({"sent": False, "error": f"Attachment not found: {att}"}), file=sys.stderr)
            return 1
        attachments.append(att)

    msg = EmailMessage()
    msg["From"] = address
    msg["To"] = args.to
    if args.cc:
        msg["Cc"] = args.cc
    msg["Subject"] = args.subject
    msg.set_content(body)

    for att in attachments:
        ctype, _ = mimetypes.guess_type(str(att))
        maintype, subtype = (ctype.split("/", 1) if ctype else ("application", "octet-stream"))
        msg.add_attachment(
            att.read_bytes(),
            maintype=maintype,
            subtype=subtype,
            filename=att.name,
        )

    if args.dry_run:
        print(json.dumps({
            "dry_run": True,
            "from": address,
            "to": args.to,
            "cc": args.cc,
            "subject": args.subject,
            "attachments": [{"name": a.name, "bytes": a.stat().st_size} for a in attachments],
            "body_preview": body[:400],
        }, indent=2, ensure_ascii=False))
        return 0

    try:
        with open_smtp_client(address, app_pw, timeout=30) as server:
            server.send_message(msg)
    except Exception as exc:
        print(json.dumps({"sent": False, "error": str(exc)}), file=sys.stderr)
        return 1

    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "from": address,
        "to": args.to,
        "cc": args.cc,
        "subject": args.subject,
        "attachments": [str(a) for a in attachments],
    }
    append_log(log_entry)
    print(json.dumps({"sent": True, **log_entry}, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Send outreach emails with tailored resume via Gmail App Password.")
    sub = p.add_subparsers(dest="command", required=True)

    chk = sub.add_parser("check-config", help="Verify GMAIL_ADDRESS and GMAIL_APP_PASSWORD are configured.")
    chk.add_argument("--verify-login", action="store_true", help="Test SMTP SSL login against smtp.gmail.com:465.")

    snd = sub.add_parser("send", help="Send an outreach email with optional PDF attachments.")
    snd.add_argument("--to", required=True, help="Recipient email address.")
    snd.add_argument("--cc", default=None, help="Optional CC email address.")
    snd.add_argument("--subject", required=True, help="Email subject line.")
    snd.add_argument("--body-file", default=None, help="Path to UTF-8 text file containing email body.")
    snd.add_argument("--body", default=None, help="Inline email body text.")
    snd.add_argument("--attach", action="append", default=[], help="Path to attachment (repeatable, e.g. tailored CV PDF).")
    snd.add_argument("--dry-run", action="store_true", help="Validate inputs and preview payload without sending.")
    return p


def _configure_utf8_stdio() -> None:
    """Ensure stdout/stderr use UTF-8 so non-cp1252 characters don't fail on Windows."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "check-config":
        return cmd_check_config(args.verify_login)
    if args.command == "send":
        return cmd_send(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
