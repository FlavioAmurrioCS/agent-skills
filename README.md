# agent-skills

Personal AI agent skills for **OpenCode** and **Claude Code**. One source of
truth, shared across both tools via symlinks.

## Skills

| Skill | Description |
|---|---|
| `model-strategy` | Which model and tool for each phase — privacy gate, cheap default, evidence-based escalation. Catalog data in `references/`. |
| `session-handoff` | Cross-tool context transfer via `.handoff/current.md` — `save` / `resume` / `status`, with archiving of prior handoffs. |
| `cli-wrapper` | Generate a typed Python wrapper for a flag-heavy CLI from its `--help` output — `TypedDict` + `NotRequired`, a spec table, and one shared renderer. |
| `site-change` | Change a website and prove it with pictures — runs the project's own checks, looks at phone, tablet and desktop, and opens a plain-language pull request. |

## Install (per machine)

Clone anywhere; the symlink loop below is path-agnostic.

```bash
git clone git@github.com:FlavioAmurrioCS/agent-skills.git
cd agent-skills
export SKILLS_REPO="$PWD"
```

Link every skill into both tools. This loops over `skills/*`, so **adding a new
skill needs no change here** — just re-run it:

```bash
for target in ~/.agents/skills ~/.claude/skills; do
  mkdir -p "$target"
  for skill in "$SKILLS_REPO"/skills/*/; do
    ln -sfn "${skill%/}" "$target/$(basename "$skill")"
  done
done
```

Verify:

```bash
ls -l ~/.claude/skills ~/.agents/skills | grep agent-skills
```

`~/.agents/skills` is read by OpenCode, `~/.claude/skills` by Claude Code.
Because both are symlinks into the clone, editing a skill here takes effect in
both tools immediately — no reinstall.

## Update

```bash
cd "$SKILLS_REPO" && git pull
```

Symlinks point at the clone, so nothing else is needed unless you added a skill
(re-run the install loop above).

## OpenCode config

Machine-local, not in this repo. Add to `~/.config/opencode/opencode.jsonc`:

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "model": "opencode-go/glm-5.3-flash",
  "small_model": "opencode-go/gpt-5.6-luna"
}
```

Optionally blacklist the free training-risk models from the picker — see
`skills/model-strategy/references/opencode-models.md` for which those are.

## Handoff files

- Path: `${HANDOFF_DIR:-.handoff}/current.md`, per-repo
- Schema: `skills/session-handoff/templates/current.md`
- Prior handoffs are archived to `.handoff/archive/` on each save, never
  overwritten in place
- Add `.handoff/` to a repo's `.gitignore` if the contents are private, or
  commit it to carry context across machines

## Usage

Both skills trigger from natural phrasing in either tool.

**Model strategy** — "which model should I use?", "should I switch models?",
or on hitting a quota limit. It *recommends*; neither tool lets an agent change
its own model.

**Session handoff**

```
"Save handoff for opencode"        # or: for claude
"Resume from handoff"              # in a fresh session
"Handoff status"                   # read-only summary
```

**CLI wrapper** — "wrap `docker run` in Python", "generate typed bindings for
this command", or pointing at a captured `--help` dump. Emits a `TypedDict` plus a
spec table; the renderer in `templates/_cliwrap.py` gets copied into the target
project once and reused by every wrapper.

## Repo structure

```
agent-skills/
├── LICENSE
├── README.md
└── skills/
    ├── cli-wrapper/
    │   ├── SKILL.md
    │   ├── references/
    │   │   ├── example-docker-run.md
    │   │   └── flag-taxonomy.md
    │   └── templates/
    │       ├── _cliwrap.py
    │       └── generate_pflag.py
    ├── model-strategy/
    │   ├── SKILL.md
    │   └── references/
    │       └── opencode-models.md
    ├── session-handoff/
    │   ├── SKILL.md
    │   └── templates/
    │       └── current.md
    └── site-change/
        ├── SKILL.md
        └── scripts/
            └── record.mjs
```

## Conventions

- Open `SKILL.md` format: YAML frontmatter + Markdown. `name:` must match the
  directory name.
- `description:` carries the trigger phrasing — it is what the agent matches on,
  so it states *when to use* the skill, not just what it contains.
- SKILL.md holds the **procedure**; bulk reference data goes in `references/`
  so it is loaded only when needed.
- Volatile data (model names, quotas, prices) carries a "last verified" date and
  a command to re-check it.
- Keep secrets and private quota numbers out of this repo — those live in
  machine-local config.

## License

MIT — see [`LICENSE`](LICENSE). Each skill also declares `license: MIT` in its
frontmatter.
