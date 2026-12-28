# Worked Example: `docker run`

End-to-end on a 96-flag command. Every output below is real, produced by
`templates/generate_pflag.py` and verified against the `docker` binary.

## 1. Capture

```bash
docker run --help > docker.run.txt 2>&1
```

## 2. Generate

```bash
python templates/generate_pflag.py docker.run.txt \
    --base "docker run" --name DockerRun --positional image \
    --override 'mount=repeat:Sequence[str]' > docker_run.py
```

```
# generated 97 flags
# REVIEW these command-specific tokens for repeatability: ['gpu-request', 'ip', 'mount', 'network', 'ulimit']
```

97 = 98 flags in the help text minus `--help`. The review line is the generator
admitting what it cannot infer — see step 4.

## 3. The emitted module

```python
class DockerRunOptions(TypedDict):
    """Options for `docker run`; every key is optional."""

    add_host: NotRequired[Sequence[str]]
    annotation: NotRequired[Mapping[str, str]]
    blkio_weight: NotRequired[int]
    cgroupns: NotRequired[Literal["host", "private"]]
    cpu_shares: NotRequired[int]
    cpus: NotRequired[float]
    detach: NotRequired[bool]
    env: NotRequired[Sequence[str]]
    memory: NotRequired[str | int]
    mount: NotRequired[Sequence[str]]
    publish: NotRequired[Sequence[str]]
    publish_all: NotRequired[bool]
    pull: NotRequired[Literal["always", "missing", "never"]]
    sig_proxy: NotRequired[bool]
    sysctl: NotRequired[Mapping[str, str]]
    # ... 82 more


_SPEC: Spec = {
    "cgroupns": ("--cgroupns", "value"),
    "cpu_shares": ("--cpu-shares", "value"),
    "detach": ("--detach", "flag"),
    "env": ("--env", "repeat"),
    "mount": ("--mount", "repeat"),
    "publish": ("--publish", "repeat"),
    "publish_all": ("--publish-all", "flag"),
    "sig_proxy": ("--sig-proxy", "tristate"),
    "sysctl": ("--sysctl", "map"),
    # ...
}
```

## 4. What the generator got right, and the one it could not

| Flag | Result | How |
|---|---|---|
| `--sig-proxy` | `tristate` | `(default true)` in the description |
| `--ulimit` | `repeat` | `(default [])`, though its token is `ulimit` |
| `--sysctl`, `--annotation` | `map` | token `map` / `(default map[])` |
| `--pull` | `Literal["always","missing","never"]` | quoted comma list |
| `--cgroupns` | `Literal["host","private"]` | pipe-delimited list |
| `-p/--publish` vs `-P/--publish-all` | distinct keys | derived from long names |
| `--mount` | **needed `--override`** | token is `mount`, no `(default [])` — nothing in the help says it repeats |

`--mount` is the honest limitation. Docker's help gives no arity signal, so the
generator classified it `value`, which would silently keep only the last mount.
That is why it prints the review list: **every token on that list needs a human
to check repeatability against the command's real docs.** Of the five listed,
only `mount` was wrong — `ip`, `network`, and `gpu-request` are genuinely
single-use, and `ulimit` was already caught by `(default [])`.

## 5. Verified behavior

```python
>>> docker_run_argv("nginx:alpine", rm=True, detach=True,
...                 publish=["8080:80"], env=["TZ=UTC", "LOG=debug"],
...                 name="web", memory="512m")
['docker', 'run', '--detach', '--env=TZ=UTC', '--env=LOG=debug',
 '--memory=512m', '--name=web', '--publish=8080:80', '--rm', 'nginx:alpine']

>>> docker_run_argv("alpine", cpu_shares=0, blkio_weight=0, oom_score_adj=0)
['docker', 'run', '--blkio-weight=0', '--cpu-shares=0', '--oom-score-adj=0', 'alpine']

>>> docker_run_argv("alpine", sig_proxy=False)
['docker', 'run', '--sig-proxy=false', 'alpine']

>>> docker_run_argv("alpine", mount=["type=bind,src=/a,dst=/a", "type=tmpfs,dst=/tmp"])
['docker', 'run', '--mount=type=bind,src=/a,dst=/a', '--mount=type=tmpfs,dst=/tmp', 'alpine']

>>> docker_run_argv("alpine", "sh", "-c", "echo hi", rm=True)
['docker', 'run', '--rm', 'alpine', 'sh', '-c', 'echo hi']

>>> docker_run_argv("alpine", rm=True, detach=True) == \
...     docker_run_argv("alpine", detach=True, rm=True)
True
```

Lines 2 and 3 are the regression tests that matter: a `.get()`-based renderer
drops all four of those values. `docker` itself accepts `--sig-proxy=false` and
`--cpu-shares=0`, confirmed by running them.

## 6. Type errors caught at the call site

```
docker_run_argv("nginx", detach="yes")
  error: Argument "detach" has incompatible type "str"; expected "bool"
docker_run_argv("nginx", pull="sometimes")
  error: Argument "pull" has incompatible type "Literal['sometimes']";
         expected "Literal['always', 'missing', 'never']"
docker_run_argv("nginx", detahc=True)
  error: Unexpected keyword argument "detahc"; did you mean "detach"?
docker_run_argv("nginx", cpus="lots")
  error: Argument "cpus" has incompatible type "str"; expected "float"
```

`mypy --strict` output, verbatim. `Unpack` is what makes the typo'd keyword a
static error instead of a runtime surprise; `render()`'s unknown-key guard covers
the dynamic-dict case that static checking cannot see.

## 7. Lint and type status

`ruff check` under `select = ["ALL"]` passes on the runtime, the generator, and
the generated wrapper. `mypy --strict` passes on all three. The only `# noqa` in
any of it is `S603` on the `subprocess.run` call — bandit flags every subprocess
invocation with non-literal argv, and it is justified here because the wrapper
passes a list and never builds a shell string.
