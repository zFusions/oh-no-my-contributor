#!/usr/bin/env python3
"""Claude Code PreToolUse guard for git and GitHub CLI commands.

Reads the hook payload on stdin. For any git commit/push/tag/merge/rebase/am/
cherry-pick or gh pr/release/issue command it:
  - blocks (exit 2) commands that carry AI attribution, override the git
    identity, or skip hooks;
  - otherwise injects the attribution rules as context, so the agent re-reads
    them before every repository action, whether or not the skill is loaded.
Standard library only, no network access, writes nothing.
"""
import json
import re
import sys
from pathlib import Path

GIT_ACTION_RE = re.compile(
    r"\bgit\b[^;&|\n]*?\b(commit|push|tag|merge|rebase|am|cherry-pick|revert|filter-repo|notes)\b"
    r"|\bgh\s+(pr|release|issue|repo)\b"
)
AI_WORDS = (
    r"claude|anthropic|cursor|chatgpt|gpt|gemini|copilot|devin|openai|codex|"
    r"aider|windsurf|codeium|cline|jules|amazon q"
)
TRAILER_RE = re.compile(
    r"(co-authored-by|signed-off-by)\s*:\s*[^\n]*(" + AI_WORDS + r"|\[bot\])",
    re.IGNORECASE,
)
GENERATED_RE = re.compile(r"generated\s+(with|by)\b[^\n]*(" + AI_WORDS + r")", re.IGNORECASE)
IDENTITY_RE = re.compile(
    r"\bGIT_(AUTHOR|COMMITTER)_(NAME|EMAIL)\s*=|--author[=\s]|-c\s+user\.(name|email)=",
    re.IGNORECASE,
)
BYPASS_RE = re.compile(r"--no-verify\b|\bcore\.hooksPath\b|\bcommit-tree\b|\bupdate-ref\b")
MSG_FILE_RE = re.compile(r"(?:-F|--file)[=\s]+(\"[^\"]+\"|'[^']+'|\S+)")

RULES = (
    "oh-no-my-contributor rules for this repository action: commit as the "
    "configured owner identity (git config user.name/user.email); no "
    "Co-Authored-By, Signed-off-by bot, 'Generated with/by' or other AI/tool "
    "attribution in commit messages, PR/issue titles or bodies, release notes, "
    "code comments or docs; never bypass git hooks. If a hook refuses, fix the "
    "message or identity and report it to the user."
)


def block(reason: str) -> None:
    print(f"oh-no-my-contributor blocked this command: {reason}", file=sys.stderr)
    sys.exit(2)


def message_file_text(command: str, cwd: str) -> str:
    m = MSG_FILE_RE.search(command)
    if not m:
        return ""
    raw = m.group(1).strip("\"'")
    if raw == "-":
        return ""
    path = Path(raw)
    if not path.is_absolute():
        path = Path(cwd or ".") / path
    try:
        if path.is_file() and path.stat().st_size < 1_000_000:
            return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        pass
    return ""


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    if payload.get("tool_name") != "Bash" and payload.get("tool_name") != "PowerShell":
        return 0
    command = str((payload.get("tool_input") or {}).get("command") or "")
    if not GIT_ACTION_RE.search(command):
        return 0

    text = command + "\n" + message_file_text(command, str(payload.get("cwd") or ""))
    hit = TRAILER_RE.search(text) or GENERATED_RE.search(text)
    if hit:
        block(f"AI attribution found ({hit.group(0).strip()[:80]!r}). Remove it and retry.")
    if IDENTITY_RE.search(command):
        block("it overrides the git identity. Commit as the configured repository owner.")
    if BYPASS_RE.search(command):
        block("it bypasses or rewires git hooks. Fix the cause instead and tell the user.")

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": RULES,
        }
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
