---
name: session-handoff
description: Cross-tool session handoff between Claude Code and OpenCode. Saves structured context (1-3k tokens) to .handoff/current.md instead of replaying a full transcript, and resumes from it in a fresh session. Use when the user says "save handoff", "resume from handoff", "handoff to opencode/claude", "handoff status", when finishing a phase (research to implement, implement to review), or when switching tools mid-task.
metadata:
  author: FlavioAmurrioCS
  license: MIT
  compatibility: opencode, claude-code
  tags: [handoff, context, session, claude-code, opencode]
---

# Session Handoff

Structured context transfer between **Claude Code** and **OpenCode**. Writes a
small Markdown file capturing the minimum state needed to continue — no
transcript replay.

| Full transcript | Handoff |
|---|---|
| 50k–200k+ tokens | 1–3k tokens |
| Tool spam, dead ends | Decisions and next actions only |
| Costs a full context re-send | Negligible |
| Secrets buried in logs | You control the content |

## Path resolution

```
${HANDOFF_DIR:-.handoff}/current.md
```

Resolve `HANDOFF_DIR` from the environment; fall back to `.handoff` when it is
unset or empty. Below, `$HD` means the resolved directory. It is project-local —
each repo has its own. Suggest adding it to `.gitignore` if the content is
private, or committing it to sync across machines.

The schema is `templates/current.md` in this skill directory. Read it when
saving; it is the single source of truth for the section list.

## Mode: save

Triggers: "save handoff", "handoff to opencode", "handoff to claude", end of a
phase.

1. Resolve `$HD`. Create it if missing.
2. Gather real repo state — do not write these from memory:
   ```bash
   git branch --show-current
   git status --short
   git log --oneline -5
   ```
3. If `$HD/current.md` already exists, **archive before overwriting**:
   ```bash
   mkdir -p "$HD/archive"
   mv "$HD/current.md" "$HD/archive/$(date +%Y-%m-%d-%H%M)-<slug>.md"
   ```
   `<slug>` comes from the old file's title. Never overwrite a handoff in place.
4. Read `templates/current.md` and fill every section. Write `Date:` as
   `YYYY-MM-DD HH:MM` from the real clock, and `Branch:`/`Repo:` from step 2.
5. Keep it under ~3k tokens. If a section has nothing real in it, write "None" —
   do not pad.
6. **Strip secrets.** No tokens, keys, connection strings, or customer data.
7. Populate "Failed Approaches" honestly — its whole purpose is stopping the
   next session from retrying a dead end.
8. Tell the user the path you wrote and the exact prompt to resume with.

## Mode: resume

Triggers: "resume handoff", "continue from handoff", first message of a session
after a handoff.

1. Read `$HD/current.md`.
2. **Verify it still applies** before acting on it:
   - Compare `Branch:` against `git branch --show-current`.
   - Compare `Date:` against today.
   - Confirm the paths under "Key Files" still exist.
3. If the branch differs, the handoff is more than ~7 days old, or key files are
   gone: **say so and ask before proceeding.** A stale handoff sends you
   confidently in the wrong direction — this check is the point of the mode.
4. Execute **Next Actions only**, in order. Do not redo "Done". Do not
   re-litigate "Decisions". Do not retry anything under "Failed Approaches".
5. Treat "Out of Scope" as binding.

## Mode: status

Triggers: "handoff status", "show handoff".

Read `$HD/current.md`, report title, date, branch, and the pending Next Actions.
Run the staleness checks from resume step 2 and report them. **Write nothing.**

## Rules

1. Never paste a full transcript into a handoff.
2. Handoff at milestones, not every few minutes.
3. Phase change is a handoff point: research → implement → review.
4. Never put work-in-progress into `AGENTS.md` or `CLAUDE.md` — that pollutes
   every future session in the repo. Handoffs are transient; those files are not.
5. When a task changes fundamentally, prefer handoff + fresh session over
   compacting a 100k+ thread.

## Workflows

**Claude Code → OpenCode** (research → implement). In Claude Code, after
planning: *"Save handoff for OpenCode."* Then:

```bash
opencode
```

In the TUI: `/new`, then *"Read .handoff/current.md and implement the Next
Actions. Verify git status first. Don't redo Done."*

**OpenCode → Claude Code** (stuck, or need review). In OpenCode:
*"Save handoff for Claude Code."* Then:

```bash
claude
```

In a **new** session — not `--resume`: *"Read .handoff/current.md and continue
from Next Actions."*

**Same tool, task shift:** *"Save handoff"* → `/new` (OpenCode) or a new Claude
Code session → *"Resume from handoff."*

## OpenCode notes

`/export` opens the session in an editor — useful for mining decisions you
forgot, then trimming into the handoff. `opencode export [sessionID] --sanitize`
does the same for scripting. `/compact` is the in-session alternative when you
are not changing tools.

## Claude Code notes

No plugin is needed; ask for a save or resume in conversation.

To be reminded of a pending handoff at session start, add a **command** hook to
`.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "test -f .handoff/current.md && echo 'Handoff present at .handoff/current.md — read it before starting.' || true"
          }
        ]
      }
    ]
  }
}
```

Two constraints worth knowing, both of which rule out fully automating this:

- `"type": "prompt"` hooks are supported only on `Stop`, `SubagentStop`,
  `UserPromptSubmit`, and `PreToolUse` — **not** on `SessionStart` or
  `SessionEnd`. Those events take `"type": "command"` only.
- A command hook runs a shell command; it cannot author a handoff, because
  writing one requires reasoning over session state. **Saving is always an
  explicit ask.** The hook above only surfaces that a handoff exists.

## What this skill does not do

- Auto-save on every tool call — too noisy
- Cloud sync — local file only; use git for multi-machine
- Resume mid-thread in the same session — use `/compact`
- Import OpenCode's JSON export into Claude Code — different schemas
- Redact secrets for you — step 6 of save is your responsibility

## Related skills

- `model-strategy` — which model and tool for each phase
