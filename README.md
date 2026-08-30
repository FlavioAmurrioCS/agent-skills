# agent-skills

Personal AI agent skills for **OpenCode** and **Claude Code**. Shared across tools via symlinks.

## Skills

| Skill | Description |
|---|---|
| `model-strategy` | Model selection by phase (research→implement), cost/quota/privacy, OpenCode + Claude Code |
| `session-handoff` | Cross-tool context transfer via `.handoff/current.md` — save/resume/status |

## Install (per machine)

```bash
# 1. Clone
git clone git@github.com:FlavioAmurrioCS/agent-skills.git ~/src/agent-skills

# 2. Symlink for OpenCode (~/.agents/skills)
mkdir -p ~/.agents/skills
ln -sfn ~/src/agent-skills/skills/model-strategy ~/.agents/skills/model-strategy
ln -sfn ~/src/agent-skills/skills/session-handoff ~/.agents/skills/session-handoff

# 3. Symlink for Claude Code (~/.claude/skills)
mkdir -p ~/.claude/skills
ln -sfn ~/src/agent-skills/skills/model-strategy ~/.claude/skills/model-strategy
ln -sfn ~/src/agent-skills/skills/session-handoff ~/.claude/skills/session-handoff
```

## Update

```bash
cd ~/src/agent-skills
git pull
# Symlinks point at clone — no further action needed
```

## OpenCode Config

Add to `~/.config/opencode/opencode.jsonc` (machine-local, not in this repo):

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "model": "opencode-go/glm-5.3-flash",
  "small_model": "opencode-go/gpt-5.6-luna"
}
```

Optional: blacklist free training-risk models from picker.

## Handoff File

- Location: `.handoff/current.md` (per-repo)
- Template: `skills/session-handoff/templates/current.md`
- Optional: add `.handoff/` to repo `.gitignore` if private

## Usage

### Model Strategy
- Ask "which model?" or "model strategy" in either tool
- Loads phase-aware ladder + privacy rules

### Session Handoff
```
# Save (end of phase / switching tools)
"Save handoff for opencode"
"Save handoff for claude"

# Resume (new session in other tool)
"Read .handoff/current.md and continue"

# Status
"Show handoff status"
```

## Repo Structure

```
agent-skills/
├── README.md
└── skills/
    ├── model-strategy/
    │   └── SKILL.md
    └── session-handoff/
        ├── SKILL.md
        └── templates/
            └── current.md
```

## Notes

- Skills use the open `SKILL.md` format (YAML frontmatter + Markdown)
- Works in OpenCode (via `~/.agents/skills` or `~/.config/opencode/skills`) and Claude Code (via `~/.claude/skills`)
- Symlinks allow single-source editing in `~/src/agent-skills`
- Keep secrets/private quota numbers out of this repo — config lives in machine-local files