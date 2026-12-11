"""Tests for tools/doctor.py."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "tools" / "doctor.py"


class DoctorTests(unittest.TestCase):
    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(TOOL), *args],
            capture_output=True,
            text=True,
        )

    def test_json_output_is_well_formed(self):
        result = self.run_tool("--json")
        self.assertIn(result.returncode, (0, 1), result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("ok", payload)
        self.assertIn("checks", payload)
        names = {check["name"] for check in payload["checks"]}
        self.assertIn("Python 3.10+", names)
        self.assertIn("Bun", names)
        self.assertIn("lualatex", names)
        self.assertIn("xelatex", names)

    def test_text_output_lists_each_check(self):
        result = self.run_tool()
        self.assertIn(result.returncode, (0, 1), result.stderr)
        self.assertIn("Python 3.10+", result.stdout)
        self.assertIn("Bun", result.stdout)


if __name__ == "__main__":
    unittest.main()
