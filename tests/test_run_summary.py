"""Tests for tools/run_summary.py."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "tools" / "run_summary.py"


class RunSummaryTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "tools").mkdir()
        shutil.copy(TOOL, self.root / "tools" / "run_summary.py")

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "run_summary.py"), *args],
            capture_output=True,
            text=True,
        )

    def test_counts_lowercase_status_column(self):
        (self.root / "job_search_tracker.csv").write_text(
            "date,company,role,status\n"
            "2026-01-01,Acme,Dev,drafted\n"
            "2026-01-02,Acme,Ops,applied\n"
            "2026-01-03,Beta,QA,applied\n",
            encoding="utf-8",
        )
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Applications tracked: 3", result.stdout)
        self.assertIn("applied: 2", result.stdout)
        self.assertIn("drafted: 1", result.stdout)

    def test_json_output_reports_counts(self):
        import json
        (self.root / "job_search_tracker.csv").write_text(
            "date,company,role,status\n2026-01-01,Acme,Dev,drafted\n2026-01-02,Acme,Ops,applied\n",
            encoding="utf-8",
        )
        result = self.run_tool("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["total"], 2)
        self.assertEqual(payload["statuses"]["applied"], 1)

    def test_missing_tracker_is_not_an_error(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No tracker file found", result.stdout)


if __name__ == "__main__":
    unittest.main()
