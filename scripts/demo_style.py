"""Terminal styling for the live demo scripts: ANSI colours, panels, plain-English
names for rules and guards. Stdlib only. Set NO_COLOR=1 to switch colours off."""
from __future__ import annotations

import os
import re
import textwrap

ON = not os.environ.get("NO_COLOR")
W = 76


def _c(code: str):
    return lambda s: f"\033[{code}m{s}\033[0m" if ON else str(s)


bold, dim, italic = _c("1"), _c("2"), _c("3")
red, green, yellow, blue, magenta, cyan = _c("1;31"), _c("1;32"), _c("1;33"), _c("1;34"), _c("1;35"), _c("1;36")
grey = _c("90")
on_red, on_green, on_blue = _c("1;97;41"), _c("1;97;42"), _c("1;97;44")
ANSI = re.compile(r"\033\[[0-9;]*m")


def vis_len(s: str) -> int:
    return len(ANSI.sub("", s))


def pad(s: str, n: int) -> str:
    return s + " " * max(0, n - vis_len(s))


def banner(title: str, subtitle: str = "") -> None:
    print()
    print(cyan("╔" + "═" * (W - 2) + "╗"))
    print(cyan("║") + pad("  " + bold(title), W - 2) + cyan("║"))
    if subtitle:
        print(cyan("║") + pad("  " + grey(subtitle), W - 2) + cyan("║"))
    print(cyan("╚" + "═" * (W - 2) + "╝"))


def section(n: str, title: str, colour=blue) -> None:
    label = f" {n}  {title} "
    print()
    print(colour("━━" + label + "━" * max(2, W - 2 - len(label))))


def kv(key: str, value: str, width: int = 22) -> None:
    print(f"  {grey(pad(key, width))} {value}")


def wrap(text: str, indent: int = 4, colour=lambda s: s) -> None:
    for line in textwrap.wrap(text, W - indent):
        print(" " * indent + colour(line))


def verdict(valid: bool | None) -> str:
    return green("VALID") if valid is True else red("VIOLATION") if valid is False else yellow("no verdict")


def tick(ok: bool) -> str:
    return green("✓") if ok else red("✗")


def big(ok: bool, yes: str, no: str) -> str:
    return on_green(f"  {yes}  ") if ok else on_red(f"  {no}  ")


GUARDS = {
    "classes_kept": "no class was deleted",
    "methods_kept": "no public method was deleted",
    "properties_kept": "no declared property was removed",
    "no_new_stubs": "no empty stub bodies were added",
    "no_root_laundering": "no code was hidden in the composition root",
    "roles_kept": "every definition stayed in its layer",
    "imports_ok": "every file still imports cleanly",
}


def rule_text(name: str) -> str:
    """rule_L1_a_not_b / rule_<ID>_<module> / rule_L3_CBO9_<Class> -> plain English."""
    m = re.fullmatch(r"rule_L1_(\w+?)_not_(\w+)", name)
    if m:
        return f"{m[1]} must not import {m[2]}  {grey('(Level 1)')}"
    m = re.fullmatch(r"rule_L3_CBO(\d+)_(\w+)", name)
    if m:
        return f"{m[2]} depends on more than {m[1]} classes  {grey('(Level 3)')}"
    m = re.fullmatch(r"rule_([A-Za-z]+-L2-\d+)_(\w+)", name)
    if m:
        return f"{m[2]} breaks conditional rule {m[1]}  {grey('(Level 2)')}"
    return name
