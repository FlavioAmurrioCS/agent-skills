---
name: model-strategy
description: Model selection strategy for Python/Bash/Go coding across Claude Code and OpenCode, covering capability, cost, quota, privacy, and phase-aware escalation. Use when the user asks which model to run, mentions switching models, hits a quota or rate limit, is deciding whether to work in Claude Code or OpenCode, or is about to send private code to a third-party model.
metadata:
  author: FlavioAmurrioCS
  license: MIT
  compatibility: opencode, claude-code
  tags: [models, strategy, opencode, claude-code, coding]
---

# Model Strategy

Cross-tool model selection for Python, Bash, and Go development.

## What this skill can and cannot do

**You cannot switch your own model.** In both Claude Code and OpenCode the
active model is the user's choice, changed by *them* via `/model` (Claude Code)
or `/models` (OpenCode). Never claim to have switched, and never attempt it.

When this skill applies, you either:

- **Recommend** a model or tool to the user, in one line, with the reason — then
  continue the current task on the current model unless they act on it; or
- **Choose `model:`** for a subagent you are spawning (this you *can* control); or
- **Advise which tool** to run the next phase in.

If the recommendation is marginal, don't interrupt the task to make it.

## Decision procedure

1. **Privacy gate — apply first, it overrides everything below.**
   Does the work touch secrets, `.env`, credentials, private IP, or a
   closed-source repo? If yes, restrict to ZDR models or Claude Code, and drop
   every free/contributor endpoint from consideration. See Privacy rules.

2. **Identify the phase.**

   | Phase | Run it in | Model |
   |---|---|---|
   | Research, architecture, unfamiliar codebase | **Claude Code** | Opus 5 / Sonnet 5 |
   | Design work without leaving OpenCode | OpenCode | `github-copilot/claude-sonnet-4.6` |
   | Implementation (default) | OpenCode | `opencode-go/glm-5.3-flash` |
   | High-volume implementation | OpenCode | `opencode-go/deepseek-v4-flash` |
   | Code-heavy Go/Python | OpenCode | `opencode-go/kimi-k2.7-code` or `deepseek-v4-pro` |
   | Titles, summaries, commit messages | OpenCode | `opencode-go/gpt-5.6-luna` as `small_model` |

3. **Start cheap.** Open a phase on its default, not on a boss-fight model.

4. **Escalate on evidence, not on vibes.** The trigger is **two consecutive
   failed attempts at the same problem** — not "this feels hard."

   - First escalation: `opencode-go/deepseek-v4-pro` or `kimi-k2.7-code`.
   - Second: `opencode-go/grok-4.6` or `kimi-k3`, for a few shots only.
   - Still stuck, or the problem is *"I don't understand this"* rather than
     *"I can't write this"*: that is a research problem, not a capability
     problem. Write a handoff and move to Claude Code.

5. **Out of quota?** Go weekly cap hit → `github-copilot/*` (separate quota).
   Copilot also exhausted → free `opencode/*` models, **non-sensitive work
   only**, subject to step 1.

## Privacy rules

| Scenario | Use | Never |
|---|---|---|
| Public OSS | Any Go, Copilot, or free model | — |
| Private repo, no secrets | `opencode-go/*` ZDR models | Free/contributor training models |
| Secrets, `.env`, private IP | `opencode-go/*` ZDR, or Claude Code | Free, contributor, any logging model |
| Team / corporate | ZDR + check company policy | Free endpoints |

Always write the full provider prefix when naming a model. `opencode/mimo-v2.5-free`
trains on input; `opencode-go/mimo-v2.5` is zero-retention. The bare name
`mimo-v2.5` is ambiguous and unsafe to act on.

Full ZDR and training-risk lists: `references/opencode-models.md`.

## Switching cost

| Action | Cost |
|---|---|
| Picking a new model in the model picker | $0 |
| The next message on that model | **Full context re-sent at the new model's input price** |
| Prompt cache | Usually resets per model/provider |

So: switching is cheap early in a thread and expensive deep in a fat one.
Before a switch mid-thread, prefer `/compact`, or write a handoff and start a
fresh session — see the `session-handoff` skill.

## Model catalog

Names, capability scores, quota estimates, and retention policy live in
`references/opencode-models.md`. Read it when the user needs a specific model
name or a quota number — it carries a "last verified" date, and two values in
it are flagged as unconfirmed.

## Out of scope

- OpenCode config wiring — lives in `~/.config/opencode/opencode.jsonc`
- Session transfer mechanics — see the `session-handoff` skill
- Zen pay-as-you-go setup
- Claude Pro/Max OAuth workarounds — against Anthropic ToS, ban risk

## Related skills

- `session-handoff` — context transfer between tools
