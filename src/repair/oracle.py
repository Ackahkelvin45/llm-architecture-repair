"""Behaviour oracle: differential execution of the program's entry point.

Runs the entry (a module with an ``if __name__ == "__main__"`` block, else
one defining ``main()``) before and after repair in isolated interpreters
with a fixed hash seed and empty stdin, and compares normalised output.
The original is run twice first: if it disagrees with itself the program
is flaky and the comparison is reported as such rather than as a failure.

ponytail: stdout/stderr/exit-code equality only; no file-system diff. Add
when a benchmark program writes files.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from repair.defgraph import modname

TIMEOUT = 10
_NORM = [(re.compile(r"0x[0-9a-fA-F]+"), "0x?"),
         (re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[+-]\d{2}:?\d{2}|Z)?"), "<ts>"),
         (re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"), "<uuid>"),
         (re.compile(r"\b[0-9a-f]{32}\b"), "<hex32>"),  # uuid4().hex / secrets.token_hex(16) session ids
         (re.compile(r'(File "[^"]+", )line \d+'), r"\1line ?"),  # a repair moves code; tracebacks shift
         (re.compile(r"^\s+[~^]+\s*$", re.M), "")]  # caret lines under shifted source


def entry_module(sources: dict[str, str]) -> tuple[str, str] | None:
    """(module, kind) with kind 'main_block' or 'main_fn'; None if no entry."""
    fn = None
    for p, code in sources.items():
        tree = ast.parse(code)
        for n in tree.body:
            if isinstance(n, ast.If) and "__main__" in ast.unparse(n.test):
                return modname(p), "main_block"
            if isinstance(n, ast.FunctionDef) and n.name == "main" and not n.args.args and fn is None:
                fn = modname(p)
    return (fn, "main_fn") if fn else None


def run_entry(sources: dict[str, str], entry: tuple[str, str]) -> tuple[int, str, str]:
    mod, kind = entry
    if kind == "main_block":
        code = f"import sys, runpy; sys.path.insert(0, '.'); sys.argv = ['prog']; runpy.run_module({mod!r}, run_name='__main__')"
    else:
        code = f"import sys; sys.path.insert(0, '.'); sys.argv = ['prog']; import {mod}; {mod}.main()"
    with tempfile.TemporaryDirectory() as tmp:
        for p, c in sources.items():
            Path(tmp, p).parent.mkdir(parents=True, exist_ok=True)
            Path(tmp, p).write_text(c, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp, capture_output=True, text=True,
                               stdin=subprocess.DEVNULL, timeout=TIMEOUT, env={**os.environ, "PYTHONHASHSEED": "0"})
        except subprocess.TimeoutExpired:
            return -1, "", "TIMEOUT"
        out, err = r.stdout.replace(tmp, "<tmp>"), r.stderr.replace(tmp, "<tmp>")
    for rx, rep in _NORM:
        out, err = rx.sub(rep, out), rx.sub(rep, err)
    return r.returncode, out, err


def differential_run(before: dict[str, str], after: dict[str, str]) -> dict:
    entry = entry_module(before)
    if entry is None:
        return {"same": None, "entry": None, "reason": "no entry point"}
    b1, b2 = run_entry(before, entry), run_entry(before, entry)
    if b1 != b2:
        return {"same": None, "entry": entry, "reason": "flaky original", "before": b1}
    # a repair may move the entry point (e.g. the demo into a fresh
    # composition root); follow it rather than running an emptied module
    path = next((q for q in after if modname(q) == entry[0]), None)
    entry_after = entry if path and entry_module({path: after[path]}) else entry_module(after)
    if entry_after is None:
        return {"same": False, "entry": entry, "reason": "entry point removed", "before": b1}
    a = run_entry(after, entry_after)
    return {"same": a == b1, "entry": entry, "entry_after": entry_after, "before": b1, "after": a}
