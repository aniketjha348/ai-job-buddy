"""Unit tests for tools/send_outreach.py."""

import contextlib
import io
import json
import os
import smtplib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import send_outreach  # noqa: E402


class SendOutreachTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmpdir.name)
        self.env_file = self.tmp / ".env"
        self.log_file = self.tmp / "outreach" / "sent_log.jsonl"

        self._patches = [
            mock.patch.object(send_outreach, "ENV_FILE", self.env_file),
            mock.patch.object(send_outreach, "LOG_FILE", self.log_file),
            mock.patch.dict(send_outreach.os.environ, {}, clear=True),
        ]
        for p in self._patches:
            p.start()

    def tearDown(self) -> None:
        for p in reversed(self._patches):
            p.stop()
        self._tmpdir.cleanup()

    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            mock.patch.object(sys, "argv", ["send_outreach.py", *argv]),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            rc = send_outreach.main()
        return rc, stdout.getvalue(), stderr.getvalue()

    def test_check_config_missing_env(self) -> None:
        rc, out, err = self._run_cli(["check-config"])
        self.assertEqual(rc, 1)
        self.assertEqual(err, "")
        payload = json.loads(out)
        self.assertFalse(payload["configured"])
        self.assertEqual(payload["missing"], ["GMAIL_ADDRESS", "GMAIL_APP_PASSWORD"])

    def test_check_config_partial_missing_from_dotenv(self) -> None:
        self.env_file.write_text("GMAIL_ADDRESS=user@gmail.com\n", encoding="utf-8")
        rc, out, _ = self._run_cli(["check-config"])
        self.assertEqual(rc, 1)
        payload = json.loads(out)
        self.assertFalse(payload["configured"])
        self.assertEqual(payload["missing"], ["GMAIL_APP_PASSWORD"])

    def test_check_config_configured_from_dotenv_strips_spaces(self) -> None:
        self.env_file.write_text(
            "# comment\n"
            'GMAIL_ADDRESS="user@gmail.com"\n'
            "GMAIL_APP_PASSWORD='abcd efgh ijkl mnop'\n",
            encoding="utf-8",
        )
        rc, out, _ = self._run_cli(["check-config"])
        self.assertEqual(rc, 0)
        payload = json.loads(out)
        self.assertTrue(payload["configured"])
        self.assertEqual(payload["gmail_address"], "user@gmail.com")
        self.assertEqual(payload["app_password_length"], 16)
        self.assertTrue(payload["env_file_exists"])

    def test_check_config_verify_login_success_and_failure(self) -> None:
        self.env_file.write_text(
            "GMAIL_ADDRESS=user@gmail.com\nGMAIL_APP_PASSWORD=abcdefghijklmnop\n",
            encoding="utf-8",
        )
        fake_server = mock.MagicMock()
        fake_server.__enter__.return_value = fake_server
        fake_server.__exit__.return_value = False

        with mock.patch.object(send_outreach, "open_smtp_client", return_value=fake_server) as mocked:
            rc, out, _ = self._run_cli(["check-config", "--verify-login"])
        self.assertEqual(rc, 0)
        mocked.assert_called_once_with("user@gmail.com", "abcdefghijklmnop", timeout=15)
        payload = json.loads(out)
        self.assertEqual(payload["smtp_login"], "ok")

        with mock.patch.object(
            send_outreach,
            "open_smtp_client",
            side_effect=smtplib.SMTPAuthenticationError(535, b"Bad credentials"),
        ):
            rc, out, _ = self._run_cli(["check-config", "--verify-login"])
        self.assertEqual(rc, 1)
        payload = json.loads(out)
        self.assertEqual(payload["smtp_login"], "failed")
        self.assertIn("Bad credentials", payload["error"])

    def test_dry_run_with_attachments(self) -> None:
        self.env_file.write_text(
            "GMAIL_ADDRESS=sender@gmail.com\nGMAIL_APP_PASSWORD=abcdefghijklmnop\n",
            encoding="utf-8",
        )
        body_file = self.tmp / "body.txt"
        body_file.write_text("Hello Hiring Team,\nPlease find my resume attached.", encoding="utf-8")
        pdf_file = self.tmp / "resume.pdf"
        pdf_file.write_bytes(b"%PDF-1.4\nfake-pdf-content")
        txt_file = self.tmp / "notes.txt"
        txt_file.write_text("extra note", encoding="utf-8")

        with mock.patch.object(send_outreach, "open_smtp_client") as smtp_mock:
            rc, out, err = self._run_cli([
                "send",
                "--to", "recruiter@example.com",
                "--cc", "lead@example.com",
                "--subject", "Application for Backend Engineer",
                "--body-file", str(body_file),
                "--attach", str(pdf_file),
                "--attach", str(txt_file),
                "--dry-run",
            ])

        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        smtp_mock.assert_not_called()
        self.assertFalse(self.log_file.exists())

        payload = json.loads(out)
        self.assertTrue(payload["dry_run"])
        self.assertEqual(payload["from"], "sender@gmail.com")
        self.assertEqual(payload["to"], "recruiter@example.com")
        self.assertEqual(payload["cc"], "lead@example.com")
        self.assertEqual(payload["subject"], "Application for Backend Engineer")
        self.assertEqual(
            payload["attachments"],
            [
                {"name": "resume.pdf", "bytes": pdf_file.stat().st_size},
                {"name": "notes.txt", "bytes": txt_file.stat().st_size},
            ],
        )
        self.assertIn("Hello Hiring Team", payload["body_preview"])

    def test_smtp_auth_plain_and_starttls_fallback(self) -> None:
        ssl_server = mock.MagicMock()

        def fake_auth(mechanism: str, callback) -> None:
            self.assertEqual(mechanism, "PLAIN")
            self.assertEqual(callback(None), "\0user@gmail.com\0secretpw")

        ssl_server.auth.side_effect = fake_auth

        with mock.patch("send_outreach.smtplib.SMTP_SSL", return_value=ssl_server) as ssl_cls:
            client = send_outreach.open_smtp_client("user@gmail.com", "secretpw", timeout=10)
        self.assertIs(client, ssl_server)
        ssl_cls.assert_called_once()
        ssl_server.auth.assert_called_once()

        # Fallback to STARTTLS (587) when SSL (465) disconnects
        starttls_server = mock.MagicMock()
        starttls_server.auth.side_effect = fake_auth
        with (
            mock.patch(
                "send_outreach.smtplib.SMTP_SSL",
                side_effect=smtplib.SMTPServerDisconnected("Connection unexpectedly closed"),
            ),
            mock.patch("send_outreach.smtplib.SMTP", return_value=starttls_server) as smtp_cls,
        ):
            client = send_outreach.open_smtp_client("user@gmail.com", "secretpw", timeout=10)
        self.assertIs(client, starttls_server)
        smtp_cls.assert_called_once_with(send_outreach.SMTP_HOST, send_outreach.SMTP_STARTTLS_PORT, timeout=10)
        self.assertEqual(starttls_server.ehlo.call_count, 2)
        starttls_server.starttls.assert_called_once()
        starttls_server.auth.assert_called_once()

    def test_send_success_logs_and_attaches_message(self) -> None:
        with mock.patch.dict(
            send_outreach.os.environ,
            {"GMAIL_ADDRESS": "me@gmail.com", "GMAIL_APP_PASSWORD": "abcd efgh ijkl mnop"},
        ):
            pdf_file = self.tmp / "cv.pdf"
            pdf_file.write_bytes(b"%PDF-1.4\n...")

            fake_server = mock.MagicMock()
            fake_server.__enter__.return_value = fake_server
            fake_server.__exit__.return_value = False

            with mock.patch.object(send_outreach, "open_smtp_client", return_value=fake_server):
                rc, out, err = self._run_cli([
                    "send",
                    "--to", "hr@example.com",
                    "--subject", "Hello",
                    "--body", "Inline body text",
                    "--attach", str(pdf_file),
                ])

        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        fake_server.send_message.assert_called_once()
        sent_msg = fake_server.send_message.call_args[0][0]
        self.assertEqual(sent_msg["From"], "me@gmail.com")
        self.assertEqual(sent_msg["To"], "hr@example.com")
        self.assertEqual(sent_msg["Subject"], "Hello")
        attachments = list(sent_msg.iter_attachments())
        self.assertEqual(len(attachments), 1)
        self.assertEqual(attachments[0].get_filename(), "cv.pdf")

        payload = json.loads(out)
        self.assertTrue(payload["sent"])
        self.assertTrue(self.log_file.is_file())
        logged = [json.loads(line) for line in self.log_file.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(logged), 1)
        self.assertEqual(logged[0]["to"], "hr@example.com")

    def test_send_error_cases(self) -> None:
        # 1. Missing credentials
        rc, _, err = self._run_cli(["send", "--to", "a@b.com", "--subject", "Hi", "--body", "Body"])
        self.assertEqual(rc, 1)
        self.assertIn("Missing GMAIL_ADDRESS", json.loads(err)["error"])

        with mock.patch.dict(
            send_outreach.os.environ,
            {"GMAIL_ADDRESS": "me@gmail.com", "GMAIL_APP_PASSWORD": "abcdefghijklmnop"},
        ):
            # 2. Neither --body nor --body-file
            rc, _, err = self._run_cli(["send", "--to", "a@b.com", "--subject", "Hi"])
            self.assertEqual(rc, 1)
            self.assertIn("Provide --body-file or --body", json.loads(err)["error"])

            # 3. Missing body file
            rc, _, err = self._run_cli([
                "send", "--to", "a@b.com", "--subject", "Hi",
                "--body-file", str(self.tmp / "missing.txt"),
            ])
            self.assertEqual(rc, 1)
            self.assertIn("Body file not found", json.loads(err)["error"])

            # 4. Missing attachment
            rc, _, err = self._run_cli([
                "send", "--to", "a@b.com", "--subject", "Hi", "--body", "Body",
                "--attach", str(self.tmp / "missing.pdf"),
            ])
            self.assertEqual(rc, 1)
            self.assertIn("Attachment not found", json.loads(err)["error"])

            # 5. SMTP failure during send
            with mock.patch.object(
                send_outreach, "open_smtp_client", side_effect=OSError("Network unreachable")
            ):
                rc, _, err = self._run_cli([
                    "send", "--to", "a@b.com", "--subject", "Hi", "--body", "Body",
                ])
            self.assertEqual(rc, 1)
            self.assertIn("Network unreachable", json.loads(err)["error"])
            self.assertFalse(self.log_file.exists())

    def test_send_rejects_crlf_in_headers_even_on_dry_run(self) -> None:
        with mock.patch.dict(
            send_outreach.os.environ,
            {"GMAIL_ADDRESS": "me@gmail.com", "GMAIL_APP_PASSWORD": "abcdefghijklmnop"},
        ):
            for flag, bad_val in (
                ("--to", "a@b.com\r\nBcc: evil@example.com"),
                ("--cc", "c@d.com\nX-Injected: 1"),
                ("--subject", "Hello\rWorld"),
            ):
                args = [
                    "send",
                    "--to", bad_val if flag == "--to" else "a@b.com",
                    "--subject", bad_val if flag == "--subject" else "Hi",
                    "--body", "Body",
                    "--dry-run",
                ]
                if flag == "--cc":
                    args.extend(["--cc", bad_val])
                rc, _, err = self._run_cli(args)
                self.assertEqual(rc, 1)
                self.assertIn("Invalid newline", json.loads(err)["error"])

    def test_send_empty_body_string_accepted(self) -> None:
        with mock.patch.dict(
            send_outreach.os.environ,
            {"GMAIL_ADDRESS": "me@gmail.com", "GMAIL_APP_PASSWORD": "abcdefghijklmnop"},
        ):
            rc, out, err = self._run_cli([
                "send", "--to", "a@b.com", "--subject", "Hi", "--body", "", "--dry-run",
            ])
        self.assertEqual(rc, 0)
        self.assertEqual(err, "")
        self.assertEqual(json.loads(out)["body_preview"], "")

    def test_utf8_piped_stdout_handles_non_cp1252_chars(self) -> None:
        env = os.environ.copy()
        env["GMAIL_ADDRESS"] = "me@gmail.com"
        env["GMAIL_APP_PASSWORD"] = "abcdefghijklmnop"
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO / "tools" / "send_outreach.py"),
                "send",
                "--to", "a@b.com",
                "--subject", "Role — Senior Engineer 🚀",
                "--body", "Café • résumé — test",
                "--dry-run",
            ],
            capture_output=True,
            env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))
        payload = json.loads(proc.stdout.decode("utf-8"))
        self.assertEqual(payload["subject"], "Role — Senior Engineer 🚀")
        self.assertIn("résumé", payload["body_preview"])


if __name__ == "__main__":
    unittest.main()
