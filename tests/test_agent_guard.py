import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parent.parent / "scripts" / "agent_guard.py"


def run(command, cwd=".", tool="Bash"):
    payload = json.dumps({"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd})
    return subprocess.run([sys.executable, str(GUARD)], input=payload, capture_output=True, text=True, encoding="utf-8")


class GuardTests(unittest.TestCase):
    def test_non_git_command_passes_silently(self):
        r = run("ls -la")
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_clean_commit_gets_rules_context(self):
        r = run('git commit -m "fix: typo"')
        self.assertEqual(r.returncode, 0)
        self.assertIn("additionalContext", r.stdout)

    def test_ai_coauthor_blocked(self):
        r = run('git commit -m "fix" -m "Co-Authored-By: Claude <noreply@anthropic.com>"')
        self.assertEqual(r.returncode, 2)

    def test_generated_with_blocked_in_gh_pr(self):
        r = run('gh pr create --title x --body "Generated with [Claude Code](https://claude.com)"')
        self.assertEqual(r.returncode, 2)

    def test_human_coauthor_allowed(self):
        r = run('git commit -m "fix" -m "Co-authored-by: Alice <alice@example.com>"')
        self.assertEqual(r.returncode, 0)

    def test_message_file_checked(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "msg.txt").write_text("feat: x\n\nCo-Authored-By: Devin <1+devin-ai-integration[bot]@users.noreply.github.com>\n", encoding="utf-8")
            self.assertEqual(run("git commit -F msg.txt", cwd=d).returncode, 2)

    def test_identity_override_blocked(self):
        self.assertEqual(run('git commit --author="Bot <b@x.io>" -m x').returncode, 2)
        self.assertEqual(run("GIT_AUTHOR_NAME=x git commit -m x").returncode, 2)
        self.assertEqual(run('git -c user.email=a@b.c commit -m x').returncode, 2)

    def test_hook_bypass_blocked(self):
        self.assertEqual(run('git commit --no-verify -m x').returncode, 2)

    def test_powershell_tool_covered(self):
        self.assertEqual(run('git commit -m "x" -m "Generated with ChatGPT"', tool="PowerShell").returncode, 2)

    def test_bad_payload_ignored(self):
        r = subprocess.run([sys.executable, str(GUARD)], input="not json", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)


class InstallerTests(unittest.TestCase):
    def test_install_idempotent_and_uninstall(self):
        inst = GUARD.parent.parent / "install" / "install-agent-hook.py"
        with tempfile.TemporaryDirectory() as d:
            settings = Path(d, ".claude", "settings.json")
            settings.parent.mkdir()
            settings.write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "other"}]}]}}), encoding="utf-8")
            for _ in range(2):
                subprocess.run([sys.executable, str(inst), "--scope", "project"], cwd=d, check=True, capture_output=True)
            groups = json.loads(settings.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
            self.assertEqual(len(groups), 2)
            subprocess.run([sys.executable, str(inst), "--scope", "project", "--uninstall"], cwd=d, check=True, capture_output=True)
            groups = json.loads(settings.read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
            self.assertEqual(groups[0]["hooks"][0]["command"], "other")
            self.assertEqual(len(groups), 1)


if __name__ == "__main__":
    unittest.main()
