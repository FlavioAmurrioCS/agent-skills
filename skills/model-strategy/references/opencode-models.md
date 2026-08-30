# OpenCode Model Catalog

> **Last verified: 2026-08-30**
>
> Quotas, prices, and retention policies change without notice. Re-check before
> relying on any number here:
>
> ```bash
> opencode models          # current catalog
> ```
>
> Retention claims should be confirmed against the OpenCode Go docs before
> being used to justify sending private code anywhere.

## Unresolved — confirm before trusting

Two values in this file could not be verified and are marked inline:

1. **Go subscription price / included quota.** The previous revision of this
   catalog claimed both `$10/mo` and `$60/mo included quota` in different
   places. The req/mo estimates below scale directly with whichever is correct,
   so they are all suspect until the price is confirmed.
2. **The `Cap` column** (previously labelled "IQ") is an unattributed
   third-party benchmark score. Name the benchmark or drop the column.

## Free tier (`opencode/*`) — overflow only

| Model | Cap | Retention |
|---|---|---|
| `opencode/nemotron-3-ultra-free` | ~38 | **Trains/logs** |
| `opencode/nemotron-3.5-lightning-free` | lower, faster | **Trains/logs** |
| `opencode/mimo-v2.5-free` | ~38 | **Trains/logs** |
| `opencode/big-pickle` | mid | **Trains/logs** |
| `opencode/ling-3.0-flash-fin-free` | mid | **Trains/logs** |
| `opencode/muse-spark-1.2-contributor-free` | higher | **Trains Meta — avoid** |

> Every model in this table trains or logs on your input. Never point one at a
> private repo, secrets, or unreleased IP. Note that `opencode/mimo-v2.5-free`
> is a *different endpoint* from `opencode-go/mimo-v2.5`, which is ZDR.

## Go subscription (`opencode-go/*`)

Price and included quota: **unconfirmed — see above.** Soft caps.

**Daily drivers:**

| Model | Cap | Req/mo* | Role |
|---|---|---|---|
| `opencode-go/glm-5.3-flash` | 57 | ~7,900 | **Default** — best balance |
| `opencode-go/deepseek-v4-flash` | 52 | ~37,800 | High volume alt |
| `opencode-go/kimi-k2.7-code` | 43 | ~6,750 | Code-specialized |
| `opencode-go/minimax-m3` | 45 | ~16,000 | Solid mid-tier |
| `opencode-go/gpt-5.6-luna` | 52 | ~10,250 | Cheap GPT-class, good `small_model` |

**Boss fight only (expensive quota):**

| Model | Cap | Req/mo* | Role |
|---|---|---|---|
| `opencode-go/grok-4.6` | 60–61 | ~845 | Architecture, nasty bugs |
| `opencode-go/kimi-k3` | 60 | ~490 | Hardest problems, 1M context |
| `opencode-go/glm-5.3` | 60 | ~1,080 | Deep reasoning |
| `opencode-go/qwen3.8-max` | 58 | ~810 | Strong coding |
| `opencode-go/deepseek-v4-pro` | 53 | ~5,200 | Strong coding, better quota than above |

*Estimated monthly requests at typical agent token patterns, against the
unconfirmed included quota. Treat as relative ordering, not absolute budget.

### Retention on Go

**Zero-data-retention (0-day):** `glm-5.3`, `glm-5.3-flash`, `glm-5.2`,
`glm-5.1`, `kimi-k3`, `kimi-k2.7-code`, `kimi-k2.6`, `longcat-2.0`,
`mimo-v2.5`, `mimo-v2.5-pro`, `qwen3.8-max`, `qwen3.8-flash`, `qwen3.7-max`,
`qwen3.7-plus`, `qwen3.6-plus`, `deepseek-v4-pro`, `deepseek-v4-flash`,
`deepseek-v4-flash-vision-exp`, `hy4-preview`, `hy3`, `minimax-m3`,
`minimax-m2.7`, `minimax-m2.5` — all `opencode-go/*`.

**Not ZDR on Go:** `opencode-go/grok-4.6` (30d), `opencode-go/gpt-5.6-luna`
(30d), `opencode-go/muse-spark-1.2-contributor` (trains Meta).

## GitHub Copilot (separate subscription)

Copilot ships its own catalog on its own release cadence; these names lag the
vendors' latest and are correct for Copilot even when a newer model exists
elsewhere.

| Model | Role |
|---|---|
| `github-copilot/claude-sonnet-4.6` | Best all-rounder on Copilot |
| `github-copilot/gpt-5.4` | Strong general |
| `github-copilot/gpt-5.3-codex` | Code-focused |
| `github-copilot/gemini-3.1-pro-preview` | Long context / multimodal |
| `github-copilot/gemini-3.5-flash` | Fast, quota-friendly |
| `github-copilot/claude-haiku-4.5` | Fast, quota-friendly |
| `github-copilot/gpt-5.4-mini` | Fast, quota-friendly |
