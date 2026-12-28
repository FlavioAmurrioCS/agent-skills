---
name: cli-wrapper
description: Generate a typed Python wrapper for a flag-heavy CLI from its --help output, using a TypedDict with NotRequired keys, a declarative spec table, and a shared renderer. Use when the user wants to wrap a command in Python, asks for typed bindings or a typed API for a CLI, pastes or points at a --help dump, or is hand-writing long if-chains that turn keyword arguments into command-line flags.
metadata:
  author: FlavioAmurrioCS
  license: MIT
  compatibility: opencode, claude-code
  tags: [python, cli, typing, codegen, wrapper]
---

# Typed CLI Wrapper

Turn `<cmd> --help` into a typed Python wrapper. Three parts: a `TypedDict` of
options, a `_SPEC` table mapping each option to its flag and render kind, and one
shared renderer (`templates/_cliwrap.py`) that every wrapper reuses.

## Why not an if-chain

The obvious implementation — one `if` per flag inside a `_options()` function —
fails three ways on a real CLI:

- **It cannot pass `ruff select = ["ALL"]`.** A ~100-flag command produces a
  function that trips `C901`, `PLR0915`, and `PLR0912`, so it needs `# noqa`.
- **`kwargs.get(key)` silently drops falsy-but-valid values.** `--cpu-shares 0`,
  `--blkio-weight 0`, and `--nth ""` are all meaningful; truthiness discards
  them. Presence (`key in opts`) is the only correct test.
- **The flag name gets written twice** — once as a dict key, once as a string —
  with nothing to catch drift.

The spec table fixes all three: the renderer is written once, it is presence-based
by construction, and each flag string appears exactly once.

## Procedure

### 1. Capture the help text

```bash
<cmd> --help > cmd.help.txt 2>&1
```

Keep the file. It is the input of record, and re-reading it is how you verify
coverage later.

### 2. Classify every flag

Produce one row per flag: `(python_name, flag, kind, python_type)`.

- `python_name` — `py_name()` in `templates/_cliwrap.py` does the mangling:
  `-` → `_`, keyword → trailing `_`, leading digit → `_` prefix.
- `kind` — one of the eight render kinds. See `references/flag-taxonomy.md` for
  the kinds and the token-to-kind mapping.
- Key off **long** flag names only. Short options are not unique under
  case-folding (`-p/--publish` vs `-P/--publish-all`).
- **Drop `--help`** (and `--version` unless the caller needs it).

Read `references/flag-taxonomy.md` before classifying. Four traps live there that
are easy to get wrong and silent when you do.

For Go/`pflag`-style help (docker, kubectl, helm), `templates/generate_pflag.py`
does steps 2-4 automatically:

```bash
python templates/generate_pflag.py cmd.help.txt \
    --base "docker run" --name DockerRun --positional image > docker_run.py
```

It prints to stderr the command-specific tokens whose arity it **cannot** infer.
Check each one against the command's docs and pass `--override NAME=kind:type`
for any that repeat — a repeatable flag misclassified as `value` silently keeps
only the last value. GNU `getopt` and man-page help need hand-classification.

### 3. Emit the module

```python
class DockerRunOptions(TypedDict):
    detach: NotRequired[bool]
    sig_proxy: NotRequired[bool]
    cpu_shares: NotRequired[int]
    env: NotRequired[Sequence[str]]
    pull: NotRequired[Literal["always", "missing", "never"]]

_SPEC: Spec = {
    "detach": ("--detach", "flag"),
    "sig_proxy": ("--sig-proxy", "tristate"),
    "cpu_shares": ("--cpu-shares", "value"),
    "env": ("--env", "repeat"),
    "pull": ("--pull", "value"),
}
```

- **Every key is `NotRequired`.** Use that, not `total=False` — it is explicit at
  each key and reads correctly next to a required key if you ever add one.
- `_SPEC` order **is** argv order. Keep it in help-text order unless the command
  is order-sensitive (`ffmpeg`, `find`, `rsync --filter`), in which case reorder
  the spec deliberately and say why in a comment.
- On Python 3.11+, import `NotRequired` and `Unpack` from `typing`. No
  `typing_extensions`.

### 4. Expose two entry points

```python
def docker_run_argv(image: str, *args: str,
                    **opts: Unpack[DockerRunOptions]) -> list[str]:
    return build_argv(["docker", "run"], _SPEC, opts, [image, *args])


def docker_run(image: str, *args: str,
               **opts: Unpack[DockerRunOptions]) -> CompletedProcess[str]:
    return subprocess.run(docker_run_argv(image, *args, **opts), check=True,
                          capture_output=True, text=True)
```

Splitting argv construction from execution is what makes the wrapper **testable
without the binary installed** — the whole flag matrix is unit-testable against
`*_argv`. Never build a shell string; always pass a list to `subprocess`.

Positional placement belongs to the generated function, not the renderer: most
commands need options before positionals, and `build_argv(..., separator=True)`
inserts a literal `--` when positionals may start with a dash.

### 5. Verify

Run all five. The first two are the ones that catch real regressions:

1. **Falsy values survive** — `argv(cpu_shares=0) == ["--cpu-shares=0"]`.
2. **Order is stable** — `argv(a=1, b=2) == argv(b=2, a=1)`.
3. **Coverage** — every non-`--help` flag in the captured help appears in `_SPEC`;
   compare counts rather than trusting a read-through.
4. **Types** — `mypy --strict` passes, and a wrong value type (`detach="yes"`)
   is rejected.
5. **Lint** — `ruff check` under the project's config, with no new `# noqa`.

## Files

| File | Role |
|---|---|
| `templates/_cliwrap.py` | The shared renderer. Copy into the target project once; every wrapper imports it. Zero dependencies, zero `noqa`, passes `ruff ALL` and `mypy --strict`. |
| `templates/generate_pflag.py` | Generator for Go/`pflag`-style help. Reports the flags it could not classify rather than guessing. |
| `references/flag-taxonomy.md` | The eight render kinds, help-token mapping, and the parsing traps. |
| `references/example-docker-run.md` | Worked end-to-end example on `docker run`, with verified output. |

The only `# noqa` that belongs in generated code is `S603` on the
`subprocess.run` call: bandit flags every subprocess invocation with non-literal
argv, and it is justified because the wrapper passes a list, never a shell
string. Any other suppression means a classification is wrong.

## Related skills

- `model-strategy` — which model to run this on; codegen over a long help file is
  cheap implementation work, not research
