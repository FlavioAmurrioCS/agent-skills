---
name: model-strategy
description: Model selection strategy for Python/Bash/Go coding across Claude Code and OpenCode. Covers capability/cost/quota, privacy, and phase-aware escalation.
license: MIT
compatibility: opencode, claude-code
metadata:
  author: FlavioAmurrioCS
  tags: models, strategy, open-code, claude-code, coding
---

# Model Strategy

Cross-tool model selection for Python, Bash, and Go development. Works in both **OpenCode** and **Claude Code**.

## Core Principles

1. **Claude Code first for research/architecture** — best for unfamiliar codebases, design decisions, planning
2. **OpenCode Go for volume implementation** — cheap, capable models for daily coding
3. **Escalate only when stuck** — don't start with expensive models
4. **Privacy matters** — never put secrets/private IP in free/training endpoints
5. **Switch cost is the next message** — model switch is free; the next request re-pays full context at new model's rates

## Quick Reference

| Phase | Tool | Model | Why |
|---|---|---|---|
| Research / new project | **Claude Code CLI** | Sonnet 4.6 / Opus 4.6 | Best reasoning, long context |
| Medium design in OpenCode | OpenCode | `github-copilot/claude-sonnet-4.6` | Claude quality without leaving OC |
| Implement (default) | OpenCode | `opencode-go/glm-5.3-flash` | Strong (IQ ~57), ~8k req/mo on Go |
| Implement (alt) | OpenCode | `opencode-go/deepseek-v4-flash` | Fast, 37k req/mo, great for Python/Go |
| Code-heavy Go/Python | OpenCode | `opencode-go/kimi-k2.7-code` or `deepseek-v4-pro` | Code-specialized |
| Boss fight (stuck) | OpenCode | `opencode-go/grok-4.6` or `kimi-k3` | Top capability (~60 IQ), quota-expensive |
| Stuck → back to research | **Claude Code CLI** | Sonnet/Opus | Best for "I don't understand this" |
| Titles/summaries | OpenCode | `opencode-go/gpt-5.6-luna` (small_model) | Cheap, high volume, don't burn Sonnet |

## Phase Playbook

### 1. New Project / Research / Architecture
```
→ Use Claude Code CLI (not OpenCode)
→ Explore, plan, write DESIGN.md / notes
→ End with: "Write .handoff/current.md for OpenCode handoff"
→ See session-handoff skill for format
```

### 2. Implement (steady state)
```
→ opencode (fresh session via /new)
→ Read .handoff/current.md
→ Default model: opencode-go/glm-5.3-flash
→ If wrong 2x: escalate to deepseek-v4-pro or kimi-k2.7-code
```

### 3. Hit Quota / Stuck
```
Go 5h/week cap hit:
  → github-copilot/claude-sonnet-4.6 (Copilot quota separate)
  → or github-copilot/gpt-5.4 / gemini-3.5-flash
  → or opencode free models (nemotron-3-ultra-free) for non-sensitive

Hard problem still unsolved:
  → opencode-go/grok-4.6 (few shots)
  → or back to Claude Code with updated handoff
```

## Model Details (OpenCode)

### Free Tier (`opencode/*`) — overflow only
| Model | Capability | Privacy |
|---|---|---|
| `nemotron-3-ultra-free` | ~38 IQ | **Trains/logs** — no secrets |
| `nemotron-3.5-lightning-free` | Lower, faster | Trains/logs |
| `mimo-v2.5-free` | ~38 IQ | Trains/logs |
| `big-pickle` / `ling-3.0-flash-fin-free` | Mid | Trains/logs |
| `muse-spark-1.2-contributor-free` | Higher | **Trains Meta** — avoid |

> **Rule:** Never use free/contributor models for private repos, secrets, unreleased IP.

### Go Subscription (`opencode-go/*`) — $10/mo, soft caps
**Daily drivers (recommended):**
| Model | IQ | Req/mo* | Role |
|---|---|---|---|
| `glm-5.3-flash` | 57 | ~7,900 | **Default** — best balance |
| `deepseek-v4-flash` | 52 | ~37,800 | High volume alt |
| `kimi-k2.7-code` | 43 | ~6,750 | Code-specialized |
| `minimax-m3` | 45 | ~16,000 | Solid mid-tier |
| `gpt-5.6-luna` | 52 | ~10,250 | Cheap GPT-class, good small_model |

**Boss fight only (expensive quota):**
| Model | IQ | Req/mo* | Role |
|---|---|---|---|
| `grok-4.6` | 60–61 | ~845 | Architecture, nasty bugs |
| `kimi-k3` | 60 | ~490 | Hardest problems, 1M context |
| `glm-5.3` | 60 | ~1,080 | Deep reasoning |
| `qwen3.8-max` | 58 | ~810 | Strong coding |
| `deepseek-v4-pro` | 53 | ~5,200 | Strong coding, better quota than above |

*Estimated monthly requests on Go $60/mo included quota at typical agent token patterns.

### GitHub Copilot (separate subscription)
| Model | Role |
|---|---|
| `claude-sonnet-4.6` | Best all-rounder on Copilot |
| `gpt-5.4` | Strong general |
| `gpt-5.3-codex` | Code-focused |
| `gemini-3.1-pro-preview` | Long context / multimodal |
| `gemini-3.5-flash` / `claude-haiku-4.5` / `gpt-5.4-mini` | Fast, quota-friendly |

## Switching Cost

| Action | Cost |
|---|---|
| `/models` pick new model | $0 |
| Next message on new model | **Full context re-sent at new model's input price** |
| Cache | Usually resets per model/provider |

**Practical:** Switch freely for small next prompts; avoid hopping deep in a fat thread unless the upgrade justifies re-paying context. Prefer `/compact` or `/new` + handoff before switching.

## Privacy Rules

| Scenario | Models to Use | Avoid |
|---|---|---|
| Public OSS | Any Go + Copilot + free OK | — |
| Private repo, no secrets | Go ZDR models (most Go models) | Free/contributor training models |
| Secrets, .env, private IP | Go ZDR or **Claude Code CLI** | Free, contributor, any model that logs |
| Team/corporate | Go ZDR + check policy | Free endpoints |

**Go ZDR (Zero Data Retention) models:** `glm-5.3`, `glm-5.3-flash`, `glm-5.2`, `glm-5.1`, `kimi-k3`, `kimi-k2.7-code`, `kimi-k2.6`, `longcat-2.0`, `mimo-v2.5`, `mimo-v2.5-pro`, `qwen3.8-max`, `qwen3.8-flash`, `qwen3.7-max`, `qwen3.7-plus`, `qwen3.6-plus`, `deepseek-v4-pro`, `deepseek-v4-flash`, `deepseek-v4-flash-vision-exp`, `hy4-preview`, `hy3`, `minimax-m3`, `minimax-m2.7`, `minimax-m2.5` — all 0-day retention per Go docs.

**Non-ZDR on Go:** `grok-4.6` (30d), `gpt-5.6-luna` (30d), `muse-spark-1.2-contributor` (trains Meta).

## OpenCode Config Defaults

Add to `~/.config/opencode/opencode.jsonc`:
```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "model": "opencode-go/glm-5.3-flash",
  "small_model": "opencode-go/gpt-5.6-luna"
}
```
Optional: blacklist risky free models from picker.

## What This Skill Does NOT Cover

- OpenCode config wiring (live in `opencode.jsonc`)
- Session transfer mechanics (see `session-handoff` skill)
- Zen pay-as-you-go setup
- Claude Pro/Max OAuth hacks (Anthropic blocks these; ToS/ban risk)

## Related Skills

- `session-handoff` — context transfer between tools