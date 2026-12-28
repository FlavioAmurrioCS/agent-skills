# Flag Taxonomy

Derived from the 96 flags of `docker run` (13 help tokens plus bare booleans),
generalized with the two kinds `fzf`-style CLIs need that `docker` lacks.

## The eight render kinds

| Kind | Emits | When to pick it |
|---|---|---|
| `flag` | `--x` when truthy, nothing when falsy | bare boolean whose CLI default is false |
| `tristate` | `--x=true` / `--x=false` whenever present | boolean whose CLI default is **not** false |
| `negated` | `--x` when truthy, else `--no-x` | help lists a `--x` / `--no-x` pair |
| `value` | `--x=v` | any scalar |
| `repeat` | `--x=v` once per item | flag may be given more than once |
| `joined` | `--x=a,b,c` | flag takes one delimited list |
| `map` | `--x=k=v` per pair | flag takes `key=value` and repeats |
| `count` | `--x` n times | `-v` / `-vv` / `-vvv` verbosity |

Third tuple element (`extra`) is kind-specific: the off-form for `negated`
(`("-i", "negated", "+i")`), the separator for `joined` (default `,`).

## Token mapping (docker / Go `pflag` style)

| Help token | n in `docker run` | Python type | Kind |
|---|---|---|---|
| *(none)* | 13 | `bool` | `flag` |
| *(none)* + `(default true)` | 1 | `bool` | `tristate` |
| `string` | 26 | `str` | `value` |
| `int`, `uint16` | 11 | `int` | `value` |
| `decimal` | 1 | `float` | `value` |
| `bytes` | 4 | `str \| int` | `value` |
| `duration` | 4 | `str` | `value` |
| `ip`, `network`, `gpu-request` | 4 | `str` | `value` |
| `list` | 30 | `Sequence[str]` | `repeat` |
| `map` | 2 | `Mapping[str, str]` | `map` |
| `ulimit`, `mount` | 2 | `Sequence[str]` | `repeat` |

`bytes` is `str | int` because the CLI accepts both `"512m"` and a raw byte
count. `duration` stays `str` (`"30s"`, `"1h30s"`) — do not map it to
`timedelta` unless you also convert on the way out.

## Four traps

### 1. A boolean defaulting to true is not a `bool` flag

`--sig-proxy` is documented `(default true)`. Emitting nothing when the caller
passes `False` leaves it on. It needs `--sig-proxy=false`, so kind is `tristate`,
and the renderer must emit on **presence**, not truth. This is the one flag a
caller would bother passing, and the naive implementation is the one that drops it.

### 2. Falsy is not absent

Meaningful zero values in `docker run` alone: `--cpu-shares 0`,
`--blkio-weight 0` ("0 to disable"), `--oom-score-adj 0`, `--memory-swappiness 0`.
Empty string is meaningful for `--cgroupns ''`. Test `key in opts`, never
`opts.get(key)`.

### 3. Repeatability is not in the token

`--ulimit ulimit (default [])` and `--mount mount` both repeat, though neither
token is `list`. The reliable signals are the token `list`/`map` **or** a
`(default [])` / `(default map[])` suffix. When the help is ambiguous, check the
command's own docs — guessing `value` for a repeatable flag silently keeps only
the last item.

### 4. Short flags collide under case folding

`-p, --publish` and `-P, --publish-all` differ only in case. Derive every Python
name from the **long** flag. Emit long flags too; short ones save nothing in
generated code and read worse in logs.

## Extracting `Literal`s

Help text encodes enums in at least two shapes:

```
--pull string      Pull image before running ("always", "missing", "never")
--cgroupns string  Cgroup namespace to use (host|private)
```

Both are worth converting to `Literal` — it is the single biggest autocomplete
win available. Patterns: a parenthesized quoted comma list, and a parenthesized
pipe-delimited bare list. When a third shape appears, leave the flag as `str`
rather than guessing; a wrong `Literal` rejects valid input.

## Help-format variants

- **Go / `pflag`** (docker, kubectl, helm) — `  -x, --long type   Description`,
  types named explicitly, defaults in trailing parens. Easiest to parse; the
  table above applies directly.
- **GNU `getopt`** (grep, tar, ls) — `  -x, --long=VALUE  Description`. The
  `=VALUE` / `[=VALUE]` suffix carries arity; `[=VALUE]` means optional-argument,
  which has no clean TypedDict representation — model it as `str | bool` or split
  into two options.
- **Man-page style** (fzf) — flags documented in prose with `--no-` twins listed
  separately. Expect to hand-classify; `negated` is common, and non-standard
  off-forms like `+i` appear.

## Identifier mangling

`py_name()` in `templates/_cliwrap.py`:

| Flag | Name | Why |
|---|---|---|
| `--read-only` | `read_only` | `-` → `_` |
| `--class` | `class_` | reserved keyword |
| `--match` | `match_` | soft keyword (`keyword.issoftkeyword`) |
| `--2fa` | `_2fa` | cannot start with a digit |

Mangling is one-way; the spec table holds the real flag string, so nothing is
lost. Never try to reverse a Python name back into a flag.
