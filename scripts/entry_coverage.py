"""Viva Q5: what share of each program's function definitions does the entry point execute?

    .venv/bin/python scripts/entry_coverage.py   # $0 -> results/entry-coverage.md
    .venv/bin/python scripts/entry_coverage.py --b3   # B3 replication -> b3/results/entry-coverage-b3.md
"""
import ast, json, statistics, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from repair.oracle import TIMEOUT, entry_module  # noqa: E402
from run_repair import start_set  # noqa: E402

TRACE = """
import sys, json, os, runpy
seen = set(); here = os.getcwd()
def tr(frame, event, arg):
    c = frame.f_code
    if event == 'call' and c.co_filename.startswith(here): seen.add((os.path.relpath(c.co_filename, here), c.co_firstlineno))
sys.path.insert(0, '.'); sys.argv = ['prog']; sys.settrace(tr)
try:
    {run}
except BaseException: pass
sys.settrace(None); sys.stdout = sys.__stderr__
open('_cov.json', 'w').write(json.dumps(sorted(seen)))
"""

def coverage(sources):
    entry = entry_module(sources)
    if entry is None:
        return None
    mod, kind = entry
    run = f"runpy.run_module({mod!r}, run_name='__main__')" if kind == "main_block" else f"import {mod}; {mod}.main()"
    defs = {(p, n.lineno) for p, c in sources.items() for n in ast.walk(ast.parse(c)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    with tempfile.TemporaryDirectory() as tmp:
        for p, c in sources.items():
            Path(tmp, p).parent.mkdir(parents=True, exist_ok=True); Path(tmp, p).write_text(c, encoding="utf-8")
        try:
            subprocess.run([sys.executable, "-I", "-c", TRACE.format(run=run)], cwd=tmp, capture_output=True, stdin=subprocess.DEVNULL, timeout=TIMEOUT * 3)
            seen = {tuple(x) for x in json.loads(Path(tmp, "_cov.json").read_text())}
        except Exception:
            return 0.0
    return len(defs & seen) / len(defs) if defs else None

lines = ["# Share of function and method definitions executed by the entry point (original programs)\n", "| set | programs | with entry point | median share | IQR | programs below 0.5 |", "|---|---|---|---|---|---|"]
B3 = "--b3" in sys.argv
for name in (("b3",) if B3 else ("natural", "seeded-v3-multi", "chain-live")):
    cov = [coverage(s.sources) for s in start_set(name)]
    c = sorted(x for x in cov if x is not None)
    q = statistics.quantiles(c, n=4)
    lines.append(f"| {name} | {len(cov)} | {len(c)} | {statistics.median(c):.2f} | {q[0]:.2f} to {q[2]:.2f} | {sum(x < 0.5 for x in c)} |")
Path(__file__).resolve().parents[1].joinpath(*(("b3", "results", "entry-coverage-b3.md") if B3 else ("results", "entry-coverage.md"))).write_text("\n".join(lines) + "\n")
print("\n".join(lines))
