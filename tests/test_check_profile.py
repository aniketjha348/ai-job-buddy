"""Tests for tools/check_profile.py."""
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "tools" / "check_profile.py"


class CheckProfileTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "tools").mkdir()
        shutil.copy(TOOL, self.root / "tools" / "check_profile.py")
        skills = self.root / ".claude" / "skills" / "job-application-assistant"
        skills.mkdir(parents=True)
        self.skills = skills

    def run_tool(self, *args):
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "check_profile.py"), *args],
            capture_output=True,
            text=True,
        )

    def test_reports_all_caps_placeholders(self):
        (self.root / "CLAUDE.md").write_text("Name: [YOUR_NAME]\nCompany: [COMPANY]\n", encoding="utf-8")
        (self.skills / "01-candidate-profile.md").write_text("Field: [FIELD]\n", encoding="utf-8")
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[YOUR_NAME]", result.stdout)
        self.assertIn("[COMPANY]", result.stdout)
        self.assertIn("[FIELD]", result.stdout)

    def test_json_output_reports_findings(self):
        import json
        (self.root / "CLAUDE.md").write_text("Name: [YOUR_NAME]\n", encoding="utf-8")
        result = self.run_tool("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["clean"])
        self.assertEqual(payload["findings"][0]["file"], "CLAUDE.md")

    def test_clean_profile_has_no_findings(self):
        (self.root / "CLAUDE.md").write_text("Name: Aniket\n", encoding="utf-8")
        (self.skills / "01-candidate-profile.md").write_text("Field: Engineering\n", encoding="utf-8")
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No placeholder tokens found", result.stdout)


if __name__ == "__main__":
    unittest.main()
