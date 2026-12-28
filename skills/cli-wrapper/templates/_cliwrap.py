"""Shared runtime for generated CLI wrappers.

Copy this module into the target project once; every generated wrapper imports
`build_argv` from it and supplies its own spec table.

The renderer iterates the *spec*, not the caller's options, so an identical set
of options always produces byte-identical argv regardless of keyword order.
Presence is tested with `in`, never truthiness, so falsy-but-valid values such
as `0` and `""` survive.
"""

from __future__ import annotations

import keyword
import re
from typing import TYPE_CHECKING
from typing import Literal
from typing import TypeAlias
from typing import cast

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Iterable
    from collections.abc import Mapping
    from collections.abc import Sequence

Kind = Literal[
    "flag",
    "tristate",
    "negated",
    "value",
    "repeat",
    "joined",
    "map",
    "count",
]

#: A spec entry is ``(flag, kind)``, or ``(flag, kind, extra)`` where ``extra``
#: is the off-form for ``negated`` or the separator for ``joined``.
#: These aliases stay quoted so the module needs no runtime typing imports.
SpecEntry: TypeAlias = "tuple[str, Kind] | tuple[str, Kind, str]"
Spec: TypeAlias = "Mapping[str, SpecEntry]"
_Handler: TypeAlias = "Callable[[str, object, str | None], list[str]]"


def _flag(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit the flag only when truthy; a bare bool has no off-form."""
    return [flag] if value else []


def _tristate(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit an explicit value, for flags whose CLI default is not false."""
    return [f"{flag}={'true' if value else 'false'}"]


def _negated(flag: str, value: object, extra: str | None) -> list[str]:
    """Emit the flag or its negated twin (``--no-x``, or ``extra``)."""
    if value:
        return [flag]
    return [extra] if extra else [f"--no-{flag.lstrip('-')}"]


def _value(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit ``--flag=value``; `=` keeps values starting with `-` unambiguous."""
    return [f"{flag}={value}"]


def _repeat(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit the flag once per item, preserving the caller's order."""
    return [f"{flag}={item}" for item in cast("Iterable[object]", value)]


def _joined(flag: str, value: object, extra: str | None) -> list[str]:
    """Emit one flag whose value is the items joined by ``extra`` (default ",")."""
    items = cast("Iterable[object]", value)
    return [f"{flag}={(extra or ',').join(str(item) for item in items)}"]


def _map(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit ``--flag=key=value`` once per mapping pair."""
    pairs = cast("Mapping[str, object]", value).items()
    return [f"{flag}={key}={val}" for key, val in pairs]


def _count(flag: str, value: object, _extra: str | None) -> list[str]:
    """Emit the flag n times, for ``-v``/``-vv``/``-vvv`` style options."""
    return [flag] * cast("int", value)


_RENDERERS: Mapping[Kind, _Handler] = {
    "flag": _flag,
    "tristate": _tristate,
    "negated": _negated,
    "value": _value,
    "repeat": _repeat,
    "joined": _joined,
    "map": _map,
    "count": _count,
}


def render(spec: Spec, opts: Mapping[str, object]) -> list[str]:
    """Render `opts` into CLI arguments, in `spec` declaration order.

    Raises:
        TypeError: if `opts` holds a key absent from `spec`. Static checking via
            ``Unpack[...]`` catches this at most call sites; this guard covers
            dicts built at runtime.

    """
    unknown = opts.keys() - spec.keys()
    if unknown:
        msg = f"unknown option(s): {sorted(unknown)}"
        raise TypeError(msg)

    out: list[str] = []
    for key, entry in spec.items():
        if key not in opts:  # presence, never truthiness
            continue
        flag, kind, *rest = entry
        out.extend(_RENDERERS[kind](flag, opts[key], rest[0] if rest else None))
    return out


def build_argv(
    base: Sequence[str],
    spec: Spec,
    opts: Mapping[str, object],
    positionals: Sequence[str] = (),
    *,
    separator: bool = False,
) -> list[str]:
    """Assemble a full argv: `base`, rendered options, then `positionals`.

    Options precede positionals, which is what most commands require (`docker
    run` rejects flags placed after IMAGE). Set `separator` to insert a literal
    ``--`` before the positionals when they may begin with a dash.
    """
    argv = [*base, *render(spec, opts)]
    if separator and positionals:
        argv.append("--")
    argv.extend(positionals)
    return argv


def py_name(flag: str) -> str:
    """Convert a long flag to its Python identifier.

    Mangling is reversible only through the spec table, which keeps the real
    flag string; this function is for *generating* names, not parsing them.

        >>> py_name("--read-only")
        'read_only'
        >>> py_name("--class")
        'class_'
    """
    name = re.sub(r"\W", "_", flag.lstrip("-"))
    if keyword.iskeyword(name) or keyword.issoftkeyword(name):
        return f"{name}_"
    if name and name[0].isdigit():
        return f"_{name}"
    return name
