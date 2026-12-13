<p align="center">
  <img src="docs/logo1.png" width="280" alt="oh-no-my-contributor">
</p>

<h1 align="center">Oh no, my contributor</h1>

<p align="center">
  <em>Your repo. Your name on it. No AI in the contributors graph.</em>
</p>

<p align="center">
  <a href="https://github.com/zFusions/oh-no-my-contributor/actions/workflows/test.yml"><img src="https://github.com/zFusions/oh-no-my-contributor/actions/workflows/test.yml/badge.svg" alt="tests"></a>
  <a href="https://skills.sh/zFusions/oh-no-my-contributor"><img src="https://skills.sh/b/zFusions/oh-no-my-contributor" alt="skills.sh"></a>
</p>

<p align="center">
  <img src="docs/banner.png" alt="An AI hiding behind a wall while a human takes the commit credit" width="640">
</p>

## Shhh. The commits have secrets.

*Every commit has an alibi. The code confesses anyway.*

You asked an AI to build your project. It built your project. Then it
helpfully signed its own name on every commit like a toddler drawing
on your furniture with a permanent marker.

```
feat: add login page

Co-Authored-By: ChatGPT
Generated with Claude
Signed-off-by: cursoragent
```

Now GitHub's contributors graph shows **four AIs and one human**, and
your repo looks like a group project where the group was ChatGPT.

This skill fixes that. Past *and* future.

```bash
npx skills add zFusions/oh-no-my-contributor
```

It runs like an undercover op. The cleanup rewrites history while
everyone sleeps, then the hooks work the door for good: IDs checked
at the border, AI trailers stripped on sight, suspicious commits sent
home. By morning the contributors graph shows one human and zero
witnesses. The AIs keep coding, just off the books, which is where
they should have been all along.

<details>
<summary><b style="font-size: 1.5em">What it does</b></summary>

```
scan → report → clean → protect
```

- **Scan**: read-only report of AI authors, committers, taggers and
  trailers. No git identity needed.
- **Clean**: rewrites a copy with `git-filter-repo`. AI identities
  become yours, AI trailers disappear, every commit tree is verified
  identical, `backup.git` stays untouched, push is manual with
  `--force-with-lease`.
- **Protect**: two git hooks plus an instruction block for agents.

Your code never changes. Only the fingerprints.

</details>

<details>
<summary><b style="font-size: 1.5em">The two hooks</b></summary>

**`prepare-commit-msg`** runs on every `git commit` and `git merge`,
`--no-verify` included: committer must be the owner identity recorded
at install, AI-pattern identities are rejected, AI trailers are
stripped. Humans named Claude or Gemini are safe (two-level matching).
Missing config fails closed.

**`reference-transaction`** watches every ref update and catches what
the first hook can't see: `commit-tree`, `git am`, `git tag -a`. New
commits with AI identities or AI trailers abort the transaction; old
history is never scanned and fetch/clone is untouched.

The instruction block lands in `AGENTS.md`/`CLAUDE.md` plus any
existing `GEMINI.md`, `.cursorrules`, `.windsurfrules` and
`.github/copilot-instructions.md`, so every agent that reads the repo
knows the rules before it commits.

</details>

<details>
<summary><b style="font-size: 1.5em">Checked on every agent action</b></summary>

A skill is only read when the agent decides the task matches it. To have
every git and GitHub CLI command checked anyway, register the Claude Code
PreToolUse hook once:

```bash
python install/install-agent-hook.py                  # all projects (~/.claude/settings.json)
python install/install-agent-hook.py --scope project  # this repo only (.claude/settings.json)
python install/install-agent-hook.py --uninstall
```

Before each `git commit|push|tag|merge|rebase|am|cherry-pick` or
`gh pr|issue|release|repo` call, `scripts/agent_guard.py` blocks AI
trailers (inline or in a `-F` message file), identity overrides and hook
bypasses, and otherwise reminds the agent of the rules. Your other hooks
are kept and the settings file is backed up first.

Other agents (Codex, Cursor, Gemini, Copilot) have no shared hook system:
they rely on the instruction block and the git hooks.

</details>

<details open>
<summary><b style="font-size: 1.5em">Install</b></summary>

The whole `oh-no-my-contributor/` folder is the skill. Drop it into
whichever skills directory your agent reads, or run:

```bash
npx skills add zFusions/oh-no-my-contributor
```

| Agent | Path |
|---|---|
| Claude Code | `.claude/skills/oh-no-my-contributor/` |
| Cursor / agents.md-compatible | your skills directory, or repo root |
| Anything else | keep the folder next to the project and point the agent at `SKILL.md` |

Then just say: *"clean my AI attribution"*, *"remove AI contributors
from this repo"*, or *"oh no my contributor"*.

Or run the installer directly:

```bash
bash install/install.sh        # Linux / macOS / Git Bash
powershell -File install/install.ps1   # Windows PowerShell
```

The installer **never breaks existing hooks**: if it finds
`core.hooksPath`, Husky, Lefthook or real hooks in `.git/hooks`, it
skips the git hook and warns instead of overriding. `--force` overrides
with a backup. `install/uninstall.sh` / `uninstall.ps1` removes exactly
what was added.

</details>

<details>
<summary><b style="font-size: 1.5em">Requirements</b></summary>

- `git` 2.22+
- Python 3.8+ with `git-filter-repo` (`pip install git-filter-repo`),
  only for the history cleanup, not for the guardrails

</details>

<details>
<summary><b style="font-size: 1.5em">Honest limits</b></summary>

This tool rewrites git *metadata*, never file contents. Before pushing,
the script compares the tree of **every commit** (old to new via
commit-map). Worst case: keep `backup.git` and re-clone.

- `core.hooksPath` is per-clone: on a fresh clone run
  `git config core.hooksPath .githooks` once.
- Not covered: `git fast-import`, GitHub web UI commits, deliberate
  sabotage of `.git/`. No local tool stops that.
- The gate blocks bots under their own name. `GIT_COMMITTER_*` can be
  set to your identity: seatbelt, not border wall.
- Pattern matching is heuristic: it can miss unknown tools or rarely
  flag a human. Read the dry-run report before confirming.
- Plumbing commits with AI trailers are refused, not cleaned. Use
  `git commit`/`merge` for automatic stripping.
- Windows: the exec bit may need
  `git update-index --chmod=+x .githooks/prepare-commit-msg .githooks/reference-transaction`
- Cleanup can't retract cached copies (search indexes, forks), and
  rewriting drops commit signatures.

</details>

<details>
<summary><b style="font-size: 1.5em">When not to use it</b></summary>

The failure modes are rare but real, so know them before you run:

- **Existing hook setups.** Husky, Lefthook, a custom `core.hooksPath`
  or real hooks in `.git/hooks`: the installer detects them and skips
  the git hook rather than break them. Do not pass `--force` unless
  you understand what you are overriding. If the repo already has a
  hook pipeline you depend on, this skill is not worth the conflict.
- **Blocked commits.** If `user.name`/`user.email` are unset or the
  allowlist goes missing, every commit fails closed until you fix it
  or uninstall. Rare, annoying, never destructive.
- **Dirty history + rebase.** `reference-transaction` rejects AI
  trailers in *new* commits. Rebasing old history that still contains
  them will abort. Run the cleanup first, or uninstall the hooks.
- **Shared repos.** History rewriting changes every SHA. On a repo
  with active collaborators, coordinate the force-push or don't do
  it. Solo repo: fine.
- **Signed commits.** Rewriting drops GPG/SSH signatures. If your
  repo relies on them, clean the history another way.
- **Protected branches.** Force-pushing rewritten history needs
  branch protection lifted first. GitHub UI commits are invisible to
  the hooks anyway, so the protection is partial there by nature.

If none of that applies, you're fine. If it does, uninstall takes ten
seconds and `.ohnmc.bak` files keep your pre-install copies.

</details>

<details>
<summary><b style="font-size: 1.5em">Layout</b></summary>

```
oh-no-my-contributor/
├── SKILL.md                     # agent workflow: scan → clean → protect
├── scripts/
│   ├── clean_ai_authorship.py   # verified history rewriter
│   └── agent_guard.py           # Claude Code PreToolUse guard for git/gh
├── assets/
│   ├── prepare-commit-msg.sh    # commit gate (identity + trailer strip)
│   ├── reference-transaction.sh # ref gate: catches plumbing/tag bypasses
│   └── ai-attribution-block.md  # rules injected into agent instruction files
├── install/
│   ├── install.sh / install.ps1 # idempotent, conflict-aware installer
│   ├── uninstall.sh / .ps1      # removes only what was added
│   └── install-agent-hook.py    # registers the guard in Claude Code settings
├── tests/
│   ├── test-hook.sh             # hook test matrix
│   └── test_agent_guard.py      # guard + settings installer tests
└── .github/workflows/test.yml   # CI: hooks on 3 OS, installer, cleanup script
```

</details>

<details>
<summary><b style="font-size: 1.5em">Fine print nobody reads</b></summary>

This tool rewrites git history and installs hooks that can refuse your
commits. I am not responsible for anything that happens when you run
it. Make a backup of your project first, a real one (`cp -r`), not a
vibe, and read the dry-run output before you say yes. If a hook blocks
your commit, that is the tool working as intended, not a bug to route
around.

</details>

<details>
<summary><b style="font-size: 1.5em">License</b></summary>

MIT. Do whatever you want with it, just keep your name on your commits.

</details>

