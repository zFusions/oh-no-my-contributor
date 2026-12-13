#!/usr/bin/env python3
"""Register scripts/agent_guard.py as a Claude Code PreToolUse hook.

    python install/install-agent-hook.py                 # user scope: ~/.claude/settings.json
    python install/install-agent-hook.py --scope project # ./.claude/settings.json
    python install/install-agent-hook.py --uninstall
    python install/install-agent-hook.py --dry-run

The settings file is backed up (*.ohnmc.bak) before any change, other hooks are
kept, and running it twice installs one entry. Standard library only.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

GUARD = (Path(__file__).resolve().parent.parent / "scripts" / "agent_guard.py")
MARK = "agent_guard.py"


def settings_path(scope: str) -> Path:
    if scope == "project":
        return Path.cwd() / ".claude" / "settings.json"
    return Path.home() / ".claude" / "settings.json"


def strip_ours(groups: list) -> list:
    kept = []
    for group in groups:
        hooks = [h for h in group.get("hooks", []) if MARK not in str(h.get("command", ""))]
        if hooks:
            kept.append({**group, "hooks": hooks})
    return kept


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Install the oh-no-my-contributor Claude Code hook")
    ap.add_argument("--scope", choices=["user", "project"], default="user")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    path = settings_path(args.scope)
    data = {}
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8") or "{}")
        except ValueError as exc:
            print(f"Refusing to edit {path}: invalid JSON ({exc}). Fix it first.", file=sys.stderr)
            return 1
        if not isinstance(data, dict):
            print(f"Refusing to edit {path}: top level is not an object.", file=sys.stderr)
            return 1

    hooks = data.setdefault("hooks", {})
    groups = strip_ours(hooks.get("PreToolUse", []))
    if not args.uninstall:
        command = f'"{sys.executable}" "{GUARD.as_posix()}"'
        groups.append({"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": command}]})
    if groups:
        hooks["PreToolUse"] = groups
    else:
        hooks.pop("PreToolUse", None)
    if not hooks:
        data.pop("hooks", None)

    rendered = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    action = "Removing" if args.uninstall else "Installing"
    print(f"{action} oh-no-my-contributor PreToolUse hook in {path}")
    if args.dry_run:
        print(rendered)
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".ohnmc.bak"))
    path.write_text(rendered, encoding="utf-8")
    print("Done. Restart Claude Code (or open /hooks) for the change to apply.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
