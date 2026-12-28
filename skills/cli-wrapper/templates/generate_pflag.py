#!/usr/bin/env python3
"""Generate a typed wrapper from Go/`pflag`-style ``--help`` output.

Handles the format used by docker, kubectl, helm and other Cobra/pflag CLIs:

    ``  -e, --env list    Set environment variables``

GNU ``getopt`` and man-page style help need a different parser; see
``references/flag-taxonomy.md``. Treat this as a starting point to adapt, not a
universal parser: always review the emitted spec against the help text.

Usage::

    python generate_pflag.py cmd.help.txt --base "docker run" \
        --name DockerRun --positional image > docker_run.py
"""

from __future__ import annotations

import argparse
import keyword
import os.path
import re
import sys

FLAG_RE = re.compile(
    r"^ {2,}(?:-(?P<short>\w), )?--(?P<long>[a-z0-9][a-z0-9-]*)"
    r"(?: (?P<token>[a-z0-9-]+))?(?: {2,})(?P<desc>\S.*)$",
)

#: Tokens whose Python type and arity are unambiguous from the help text.
STANDARD = {"string", "int", "uint16", "decimal", "bytes", "duration", "list", "map"}

SCALAR = {
    "string": "str",
    "int": "int",
    "uint16": "int",
    "decimal": "float",
    "bytes": "str | int",
    "duration": "str",
}

CONTINUATION_INDENT = 20


def py_name(flag: str) -> str:
    """Convert a long flag to a Python identifier."""
    name = re.sub(r"\W", "_", flag.lstrip("-"))
    if keyword.iskeyword(name) or keyword.issoftkeyword(name):
        return f"{name}_"
    if name and name[0].isdigit():
        return f"_{name}"
    return name


def parse(text: str) -> list[dict[str, str | None]]:
    """Extract one record per flag, folding wrapped description lines in."""
    out: list[dict[str, str | None]] = []
    current: dict[str, str | None] | None = None
    for line in text.splitlines():
        match = FLAG_RE.match(line)
        if match:
            current = dict(match.groupdict())
            out.append(current)
        elif current and line.strip() and line.startswith(" " * CONTINUATION_INDENT):
            current["desc"] = f"{current['desc']} {line.strip()}"
    return out


def find_literals(desc: str) -> list[str] | None:
    """Pull an enum out of a description, for `("a", "b")` or `(a|b)` forms."""
    quoted = re.search(r'\((\s*"[^")]+"(?:\s*,\s*"[^")]+")+\s*)\)', desc)
    if quoted:
        return re.findall(r'"([^"]*)"', quoted.group(1))
    piped = re.search(r"\(([a-z0-9_-]+(?:\|[a-z0-9_-]+)+)\)", desc)
    if piped:
        return piped.group(1).split("|")
    return None


def classify(
    record: dict[str, str | None],
    overrides: dict[str, tuple[str, str]],
) -> tuple[str, str, str, str]:
    """Return ``(python_name, flag, kind, python_type)`` for one flag."""
    long_name = record["long"] or ""
    name, flag = py_name(long_name), f"--{long_name}"
    argtype, desc = record["token"], record["desc"] or ""

    if name in overrides:
        kind, pytype = overrides[name]
        return name, flag, kind, pytype
    if argtype is None:
        kind = "tristate" if "(default true)" in desc else "flag"
        return name, flag, kind, "bool"
    if argtype == "map" or "(default map[])" in desc:
        return name, flag, "map", "Mapping[str, str]"
    if argtype == "list" or "(default [])" in desc:
        return name, flag, "repeat", "Sequence[str]"
    literals = find_literals(desc)
    if literals:
        inner = ", ".join(f'"{value}"' for value in literals)
        return name, flag, "value", f"Literal[{inner}]"
    return name, flag, "value", SCALAR.get(argtype, "str")


def main() -> int:
    """Parse args, emit the module on stdout, report flags needing review."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("help_file")
    ap.add_argument("--base", required=True, help='e.g. "docker run"')
    ap.add_argument("--name", required=True, help="e.g. DockerRun")
    ap.add_argument("--func", default=None, help="defaults to snake_case of --name")
    ap.add_argument("--positional", default="target", help="first positional's name")
    ap.add_argument("--skip", action="append", default=["help"], help="flags to drop")
    ap.add_argument(
        "--override",
        action="append",
        default=[],
        metavar="NAME=KIND:TYPE",
        help="force a classification, e.g. mount=repeat:Sequence[str]",
    )
    args = ap.parse_args()

    overrides: dict[str, tuple[str, str]] = {}
    for item in args.override:
        name, _, rest = item.partition("=")
        kind, _, pytype = rest.partition(":")
        overrides[name] = (kind, pytype)

    source = os.path.basename(args.help_file)
    with open(args.help_file, encoding="utf-8") as fh:
        text = fh.read()

    records = parse(text)
    rows = sorted(
        (classify(r, overrides) for r in records if r["long"] not in args.skip),
        key=lambda row: row[0],
    )

    func = args.func or re.sub(r"(?<!^)(?=[A-Z])", "_", args.name).lower()
    base = ", ".join(f'"{part}"' for part in args.base.split())
    fields = "\n".join(f"    {n}: NotRequired[{t}]" for n, _, _, t in rows)
    spec = "\n".join(f'    "{n}": ("{f}", "{k}"),' for n, f, k, _ in rows)

    print(f'''"""Typed wrapper for `{args.base}`. Generated from {source}."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING
from typing import Literal
from typing import NotRequired
from typing import TypedDict
from typing import Unpack

from ._cliwrap import Spec
from ._cliwrap import build_argv

if TYPE_CHECKING:
    from collections.abc import Mapping
    from collections.abc import Sequence
    from subprocess import CompletedProcess


class {args.name}Options(TypedDict):
    """Options for `{args.base}`; every key is optional."""

{fields}


_SPEC: Spec = {{
{spec}
}}


def {func}_argv(
    {args.positional}: str,
    *args: str,
    **opts: Unpack[{args.name}Options],
) -> list[str]:
    """Build the argv for `{args.base}` without executing it."""
    return build_argv([{base}], _SPEC, opts, [{args.positional}, *args])


def {func}(
    {args.positional}: str,
    *args: str,
    **opts: Unpack[{args.name}Options],
) -> CompletedProcess[str]:
    """Run `{args.base}` and return the completed process."""
    return subprocess.run(  # noqa: S603
        {func}_argv({args.positional}, *args, **opts),
        check=True,
        capture_output=True,
        text=True,
    )
''')

    opaque = sorted(
        {r["token"] for r in records if r["token"] and r["token"] not in STANDARD},
    )
    print(f"# generated {len(rows)} flags", file=sys.stderr)
    if opaque:
        print(
            f"# REVIEW these command-specific tokens for repeatability: {opaque}",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
