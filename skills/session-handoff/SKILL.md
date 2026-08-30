---
name: session-handoff
description: Cross-tool session handoff for Claude Code and OpenCode. Save structured context (1-3k tokens) instead of replaying full transcripts. Supports save/resume/status modes.
license: MIT
compatibility: opencode, claude-code
metadata:
  author: FlavioAmurrioCS
  tags: handoff, context, session, claude-code, open-code
---

# Session Handoff

Structured context transfer between **Claude Code** and **OpenCode**. Writes a small Markdown file (`.handoff/current.md`) capturing the minimum state to continue — no full transcript replay.

## Why Handoff, Not Transcript

| Full Transcript | Handoff |
|---|---|
| 50k–200k+ tokens | 1–3k tokens |
| Tool spam, dead ends | Decisions + next actions only |
| Confuses new agent | Clear contract |
| Costs $ on next request | Negligible cost |
| Privacy risk (secrets in logs) | You control content |

## Canonical Path

```
.handoff/current.md
```

- Project-local (not global) — each repo has its own
- Optional: add to `.gitignore` if private; or commit for multi-machine via git
- Override with `HANDOFF_DIR` env var if needed

## Handoff Template

```markdown
# Handoff — <short title>

- From: opencode | claude-code
- Date: YYYY-MM-DD HH:MM
- Branch: <git branch>
- Repo: <repo root or name>

## Goal
What success looks like (1–3 sentences).

## Done
- Item 1
- Item 2

## In Progress
- Item 1
- Uncommitted: yes/no — summarize `git status` / key diffs

## Decisions (and why)
- Decision — rationale

## Failed Approaches (do not retry)
- What failed — why

## Next Actions (ordered, concrete)
1. file:line or exact command
2. ...

## Key Files
- path — why it matters

## Open Questions / Blockers
- ...

## Out of Scope
- ...
```

See `templates/current.md` for a blank copy.

## Modes

| Mode | Trigger | Behavior |
|---|---|---|
| `save` / `to-opencode` / `to-claude` | "save handoff", "handoff to opencode", "handoff to claude", end of research phase | Write/update `.handoff/current.md` from session state + `git status` |
| `resume` | "resume handoff", "continue from handoff", new session after handoff | Read handoff, verify branch/files match, continue **only Next Actions** |
| `status` | "handoff status", "show handoff" | Summarize current handoff without writing |

## Workflows

### Claude Code → OpenCode (Research → Implement)

**In Claude Code:**
```
# After planning/architecture
> "Write a handoff for OpenCode"
# or explicitly:
> /handoff-revive:save   (if plugin installed)
> "Save handoff to .handoff/current.md"
```

**Then:**
```
# Leave Claude Code
# In terminal:
opencode
# In OpenCode TUI:
> /new
> "Read .handoff/current.md and implement Next actions. Don't redo Done. Verify git status first."
```

### OpenCode → Claude Code (Stuck / Hard Reasoning / Review)

**In OpenCode:**
```
# Optional: /compact if session is huge
> "Write .handoff/current.md for Claude Code handoff"
# Or use /export to mine facts, then trim manually
```

**Then:**
```
# Leave OpenCode
claude
# In new Claude session (NOT --resume):
> "Read .handoff/current.md and continue from Next actions. Prefer plan/review; don't re-litigate Done."
```

### Same Tool, Task Shift

Either tool: prefer **handoff + new session** over compacting a 100k+ thread when the task fundamentally changes.

```
> "Save handoff"  # writes .handoff/current.md
> /new   (opencode)  OR  start new claude session
> "Resume from handoff"
```

## Rules

1. **Never paste full transcripts** — export only to mine forgotten decisions, then delete
2. **Handoff at milestones**, not every 5 minutes
3. **Before save:** include `git status` summary + key diffs
4. **On resume:** first step = verify repo matches handoff (branch, files exist)
5. **No secrets** in handoff — strip tokens, keys, private data
6. **Don't stuff WIP into AGENTS.md/CLAUDE.md** — pollutes every future session
7. **Phase change = handoff** — research→implement, implement→review, etc.

## OpenCode Integration

### TUI Commands (manual, no plugin needed)
```
/export          # opens in editor → trim into .handoff/current.md
/new             # fresh session after handoff
/compact         # alternative within same session
```

### CLI Export (for scripting)
```
opencode export [sessionID] --sanitize
# Output JSON → extract what you need → write .handoff/current.md
```

### skill tool
```
# Load this skill, then:
skill({ name: "session-handoff" })
# Follow mode prompts
```

## Claude Code Integration

### Native (no plugin)
```
# In conversation:
"Write .handoff/current.md for handoff"
# Reads template, fills from context + git

# In new session:
"Read .handoff/current.md and continue"
```

### With handoff plugins (optional)
Plugins like `sofumel/claude-handoff-revive`, `se4thvin/context-handoff`, `live9369/session-handoff-skill`, `willseltzer/claude-handoff` automate save/resume with slash commands. This skill uses the **same Markdown schema** so it's compatible.

### hooks (auto on SessionEnd/Start) — advanced
Add to `.claude/settings.json`:
```json
{
  "hooks": {
    "SessionEnd": [{
      "type": "prompt",
      "prompt": "If session had meaningful progress, write .handoff/current.md using the handoff template. Include git status, decisions, next actions."
    }],
    "SessionStart": [{
      "type": "prompt",
      "prompt": "Check for .handoff/current.md. If exists and matches current branch: summarize and ask if user wants to resume from Next Actions."
    }]
  }
}
```

## Cross-Tool Compatibility

| Element | OpenCode | Claude Code |
|---|---|---|
| Handoff file | `.handoff/current.md` | `.handoff/current.md` (same) |
| Schema | This skill's template | This skill's template |
| Triggers | Manual or skill tool | Manual, plugin, or hooks |
| Resume | `/new` + prompt | New session + prompt |

**Same file, same schema = true cross-tool.**

## What This Skill Does NOT Do

- Auto-save on every tool call (too noisy)
- Cloud sync (local file only; use git for multi-machine)
- Resume mid-thread in same session (use `/compact` instead)
- Import OpenCode JSON export into Claude (different schemas)
- Handle secrets — you must strip them

## Related Skills

- `model-strategy` — which model/tool for each phase

## Quick Commands Cheatsheet

```
# Save (either tool)
"Save handoff for opencode"
"Save handoff for claude"
"Write .handoff/current.md"

# Resume (either tool)
"Read .handoff/current.md and continue"
"Resume from handoff"

# Status
"Show handoff status"
```