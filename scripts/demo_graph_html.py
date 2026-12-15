"""Interactive dependency-graph viewer for the demo programs ($0).

    .venv/bin/python scripts/demo_graph_html.py                 # -> results/demo/dependency-graphs.html

One self-contained HTML page in the graphify style (vis-network force layout,
inlined so it works offline): pick a program, hover a module to see its file,
role, classes and coupling, hover an arrow to see the import statements and the
rule it breaks, plus the exact Z3 facts and rules behind it. "Step through"
walks the method one stage at a time (arrow keys or a clicker): files, imports,
layers, rules, the Z3 verdict, then each planner operation applied for real with
its code diff, then the preservation guards. Violating programs also get a
before/after toggle. Same extractor, labeller, planner and executor as the thesis.
"""
from __future__ import annotations

import argparse
import base64
import dataclasses
import difflib
import json
import re
import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_repair import start_set  # noqa: E402
from benchmark.generation import load_samples  # noqa: E402
from repair.executor import execute  # noqa: E402
from repair.loop import THRESHOLD, check, inventory, preservation, rules_for  # noqa: E402
from repair.planner import Costs, plan_sample  # noqa: E402
from rules.spec import COMPOSITION_ROOT_MARKERS, CONDITIONAL_RULES, FORBIDDEN_EDGES, ROLES_BY_PATTERN, PATTERN_NAMES  # noqa: E402
from symbolic.z3_guardrail import SymbolicGuardrail  # noqa: E402
from z3 import is_bool, is_const, is_not  # noqa: E402
from z3.z3util import get_vars  # noqa: E402

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
DEFAULT = [("natural", "claude-mvc-L2-omitted-000"), ("natural", "claude-clean_architecture-L3-stated-001"),
           ("natural", "deepseek-clean_architecture-L2-omitted-000"), ("natural", "claude-mvc-L2-stated-005"),
           ("natural", "claude-hexagonal-L1-omitted-001"),
           ("seeded-v3-multi-renamed", "multi-000-claude-clean_architecture-L2-stated-000")]
CBO_CAP = 9


def is_root(module: str) -> bool:
    return bool(set(module.split("_")[1:]) & COMPOSITION_ROOT_MARKERS)


def fact_text(f) -> str:
    if is_not(f) and is_const(f.arg(0)):
        return f"{f.arg(0)} = False"
    if is_const(f) and is_bool(f):
        return f"{f} = True"
    return " ".join(str(f).split())


def z3_encoding(graph, pattern: str, level: int, violated: set[str]):
    """The exact facts and tracked rules SymbolicGuardrail.check asserts for this graph."""
    facts, rules = SymbolicGuardrail(rules_for(pattern))._encode(graph, level, THRESHOLD)
    F = [(fact_text(f), {str(v) for v in get_vars(f)}) for f in facts]
    R = [(name, " ".join(str(r).split()), {str(v) for v in get_vars(r)}, name not in violated) for r, name in rules]
    return F, R


def z3_slice(F, R, wanted) -> dict:
    """Facts and rules that mention any variable accepted by `wanted`."""
    return {"facts": list(dict.fromkeys(t for t, vs in F if any(map(wanted, vs)))),
            "rules": [{"name": n, "formula": f, "holds": h} for n, f, vs, h in R if any(map(wanted, vs))]}


def graph_json(sources: dict[str, str], pattern: str, level: int) -> dict:
    st = check(sources, pattern, level)  # same extractor (count_interfaces=False), rules and Z3 encoding as the thesis
    g = st.graph
    F, R = z3_encoding(g, pattern, level, set(st.violated_rules))
    mod_src = {Path(p).stem: (p, code) for p, code in sources.items()}
    nodes = []
    for name, node in g.modules.items():
        path, code = mod_src.get(name, (name + ".py", ""))
        tree = ast.parse(code) if code else None
        classes = []
        if tree:
            for n in tree.body:
                if isinstance(n, ast.ClassDef):
                    methods = [m.name for m in n.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and not m.name.startswith("_")]
                    classes.append({"name": n.name, "cbo": g.cbo.get(n.name, 0), "methods": methods})
        funcs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))] if tree else []
        cbo_vars = {f"cbo_{c['name']}" for c in classes}
        # ponytail: prefix match on module names; a module named like another plus a suffix could over-select, none in the demo set
        own = lambda v, m=name: v in cbo_vars or v.startswith(f"prop_{m}_") or v.startswith(f"edge_from_{m}_to_")
        nodes.append({"id": name, "file": path, "role": node.role, "root": is_root(name), "properties": sorted(node.properties),
                      "classes": classes, "functions": funcs, "lines": len(code.splitlines()),
                      "cbo_breach": [c["name"] for c in classes if c["cbo"] > CBO_CAP], "z3": z3_slice(F, R, own)})
    forb = set(FORBIDDEN_EDGES[pattern])
    edges = []
    for (s, t), count in g.edges.items():
        rs, rt = g.module_role(s), g.module_role(t)
        _, code = mod_src.get(s, ("", ""))
        stmts = [l.strip() for l in code.splitlines() if re.match(rf"^\s*(from\s+\.?{t}\b|import\s+{t}\b)", l)]
        kind, rule = "ok", ""
        if level >= 1 and (rs, rt) in forb:
            if is_root(s):
                kind, rule = "root", f"{rs} must not import {rt}: exempt, {s} is a composition root (RQ4 reading); a violation under the strict reading"
            else:
                kind, rule = "L1", f"Level 1: {rs} must not import {rt}"
        if level >= 2:
            for r in CONDITIONAL_RULES[pattern]:
                if rs == r.source_role and rt == r.target_role and r.property_name in g.module_properties(s):
                    kind, rule = "L2", f"Level 2 ({r.rule_id}): {r.description}"
        props = {f"prop_{s}_{p}" for p in g.module_properties(s)}
        wanted = lambda v, a=f"edge_{rs}_{rt}", b=f"edge_from_{s}_to_{rt}", c=props: v in (a, b) or v in c
        edges.append({"source": s, "target": t, "count": count, "statements": stmts, "kind": kind, "rule": rule, "z3": z3_slice(F, R, wanted)})
    return {"nodes": nodes, "edges": edges, "violated": sorted(st.violated_rules), "z3_valid": st.z3_valid,
            "z3": {"facts": list(dict.fromkeys(t for t, _ in F)), "rules": [{"name": n, "formula": f, "holds": h} for n, f, _, h in R]}}


def diff(a: dict[str, str], b: dict[str, str], cap: int = 80) -> list[dict]:
    out = []
    for p in sorted(set(a) | set(b)):
        if a.get(p) == b.get(p):
            continue
        lines = list(difflib.unified_diff(a.get(p, "").splitlines(), b.get(p, "").splitlines(), lineterm="", n=2))[2:]
        out.append({"file": p, "new": p not in a, "lines": lines[:cap], "more": max(0, len(lines) - cap)})
    return out


def rules_text(pattern: str, level: int) -> list[str]:
    rules = rules_for(pattern)
    out = [f"Level 1: {s} must not import {t}" for s, t in rules.forbidden_edges]
    if level >= 2:
        out += [f"Level 2: {r.description}" for r in rules.conditional_rules]
    if level >= 3:
        out.append(f"Level 3: no class may depend on more than {THRESHOLD} other classes (CBO ≤ {THRESHOLD})")
    out.append("Exception: a composition root (a module named *_main, *_bootstrap, …) may import every layer to wire them together")
    return out


def repair_steps(s, plan, full_sources) -> list[dict]:
    """Apply the plan one operation at a time (cumulative prefixes, same executor), so each step is a real program state."""
    costs, ops = Costs(), [("MOVE", m) for m in plan.moves] + [("INVERT", i) for i in plan.inverts]
    prev, steps, total, seen = s.sources, [], 0, set()
    for k in range(1, len(ops) + 1):
        p = dataclasses.replace(plan, moves=[o for t, o in ops[:k] if t == "MOVE"], inverts=[o for t, o in ops[:k] if t == "INVERT"])
        ex = execute(s.sources, p, s.pattern, s.level)
        kind, op = ops[k - 1]
        if kind == "MOVE":
            (_, name), a, b = op
            fresh = b in plan.new_modules and b not in seen
            seen.add(b)
            delta = costs.move + (costs.fresh_module if fresh else 0)
            label = f"MOVE {name}: {a} → {b}" + (" (new module)" if fresh else "")
            what = (f"Move {name} out of {a} into {b}"
                    + (", a new composition-root module, which is allowed to import every layer." if fresh else "."))
        else:
            (cm, cn), (dm, dn) = op
            delta = costs.invert
            label = f"INVERT {cm}.{cn} → {dm}.{dn}"
            what = (f"{cn} stops importing {dn} from {dm}. It now depends on a small Protocol interface it owns, "
                    f"and the real {dn} is passed in where the object is built (dependency inversion).")
        total += delta
        steps.append({"kind": kind, "label": label, "what": what, "delta": delta, "total": total, "failed": [list(f) for f in ex.failed],
                      "graph": graph_json(ex.sources, s.pattern, s.level), "diff": diff(prev, ex.sources)})
        prev = ex.sources
    assert total == plan.cost and prev == full_sources, (s.sample_id, total, plan.cost)
    return steps


def build(set_name: str, sid: str) -> dict:
    pool = start_set(set_name) if set_name != "natural" else load_samples(BENCH)
    s = next(x for x in pool if x.sample_id == sid)
    entry = {"id": sid, "set": set_name, "pattern": s.pattern, "pattern_name": PATTERN_NAMES[s.pattern], "level": s.level,
             "stated": s.constraints_stated, "roles": list(ROLES_BY_PATTERN[s.pattern]), "rules": rules_text(s.pattern, s.level),
             "before": graph_json(s.sources, s.pattern, s.level)}
    if not entry["before"]["z3_valid"]:
        plan, _ = plan_sample(s)
        if plan.status == "sat":
            ex = execute(s.sources, plan, s.pattern, s.level)
            kept = preservation(inventory(s.sources, s.pattern), inventory(ex.sources, s.pattern))
            entry["after"] = graph_json(ex.sources, s.pattern, s.level)
            entry["steps"] = repair_steps(s, plan, ex.sources)
            entry["plan"] = {"status": plan.status, "cost": plan.cost, "ms": round(plan.solve_seconds * 1000, 1),
                             "ops": [st["label"] for st in entry["steps"]], "guards": kept,
                             "valid": entry["after"]["z3_valid"] and all(kept.values())}
        else:
            entry["plan"] = {"status": plan.status, "cost": None, "ms": round(plan.solve_seconds * 1000, 1), "ops": [], "core": plan.unsat_core}
    return entry


VIS = ROOT / "assets" / "vis-network.min.js"  # vis-network 9.1.6, same build graphify uses; inlined so the page works offline
FONTS = ROOT / "assets" / "fonts"  # Space Grotesk + JetBrains Mono (OFL, variable woff2), inlined for offline use

HEAD = """<title>Dependency Graphs</title>
<style>
__FONTS__
:root { --sans: 'Space Grotesk', system-ui, sans-serif; --mono: 'JetBrains Mono', ui-monospace, Menlo, monospace; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0f0f1a; color: #e0e0e0; font-family: var(--sans); display: flex; height: 100vh; overflow: hidden; }
.side { width: 290px; background: #1a1a2e; display: flex; flex-direction: column; overflow: hidden; }
#left { border-right: 1px solid #2a2a4e; overflow-y: auto; }
#right { border-left: 1px solid #2a2a4e; width: 330px; }
#graph-wrap { flex: 1; position: relative; } #graph { position: absolute; inset: 0; }
h3 { font-size: 11px; font-weight: 600; color: #8a8ab0; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.14em; }
.brand { font-size: 19px; font-weight: 700; letter-spacing: -0.01em; color: #fff; line-height: 1.15; }
.brand span { display: block; font-size: 12px; font-weight: 400; color: #8a8ab0; letter-spacing: 0; margin-top: 4px; }
.sec { padding: 12px 14px; border-bottom: 1px solid #2a2a4e; }
#programs { flex-shrink: 0; }
.prog { display: block; width: 100%; text-align: left; background: none; border: 0; border-left: 3px solid transparent; color: #ccc; padding: 8px 10px; cursor: pointer; border-radius: 4px; font: inherit; margin-bottom: 4px; }
.prog:hover { background: #2a2a4e; }
.prog.on { background: #24244a; border-left-color: #4E79A7; color: #fff; }
.prog code { font-family: var(--mono); font-size: 11.5px; word-break: break-all; }
.tag { display: block; font-size: 11px; color: #777; margin-top: 3px; }
.tag.bad { color: #E15759; } .tag.good { color: #59A14F; }
.toggle { display: flex; } .toggle button { flex: 1; font: inherit; font-size: 12px; padding: 7px; background: #0f0f1a; color: #aaa; border: 1px solid #3a3a5e; cursor: pointer; }
.toggle button:first-child { border-radius: 6px 0 0 6px; } .toggle button:last-child { border-radius: 0 6px 6px 0; border-left: 0; }
.toggle button.on { background: #4E79A7; color: #fff; border-color: #4E79A7; }
#search { width: 100%; background: #0f0f1a; border: 1px solid #3a3a5e; color: #e0e0e0; padding: 7px 10px; border-radius: 6px; font-size: 13px; outline: none; }
#search:focus { border-color: #4E79A7; }
#info { flex: 1; overflow-y: auto; font-size: 13px; color: #ccc; line-height: 1.55; }
#info .title { font-family: var(--mono); color: #fff; font-size: 13.5px; margin-bottom: 8px; word-break: break-all; }
#info .f { margin-bottom: 6px; } #info .f b { color: #888; font-weight: 500; display: inline-block; min-width: 86px; }
#info code { font-family: var(--mono); font-size: 11.5px; background: #0f0f1a; padding: 1px 5px; border-radius: 3px; color: #ddd; }
#info .empty { color: #555; font-style: italic; }
.nb { display: block; padding: 2px 6px; margin: 2px 0; border-left: 3px solid #555; border-radius: 3px; cursor: pointer; font-size: 12px; font-family: var(--mono); }
.nb:hover { background: #2a2a4e; }
.verdict { margin-top: 10px; padding: 8px 10px; border-radius: 6px; font-weight: 500; font-size: 12.5px; }
.verdict.bad { background: rgba(225,87,89,.15); color: #ff8a8c; } .verdict.good { background: rgba(89,161,79,.18); color: #8fd483; } .verdict.root { background: rgba(156,117,95,.2); color: #d2ad97; }
.ops { margin: 6px 0 0 16px; } .ops li { font-family: var(--mono); font-size: 11.5px; margin: 3px 0; word-break: break-all; }
.li { display: flex; align-items: center; gap: 8px; padding: 3px 0; font-size: 12px; cursor: pointer; border-radius: 4px; user-select: none; }
.li:hover { background: #2a2a4e; } .li.off { opacity: .35; }
.dot { width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; }
.ln { width: 22px; height: 0; border-top: 3px solid; flex-shrink: 0; }
#stats { padding: 8px 14px; border-top: 1px solid #2a2a4e; font-size: 11px; color: #666; }
#verdict-badge { position: absolute; top: 14px; left: 16px; z-index: 5; font-size: 14px; font-weight: 600; letter-spacing: 0.01em; padding: 6px 12px; border-radius: 6px; pointer-events: none; }
div.vis-tooltip { background: #1a1a2e !important; color: #e0e0e0 !important; border: 1px solid #3a3a5e !important; border-radius: 6px !important; font-family: var(--sans) !important; font-size: 12px !important; padding: 8px 10px !important; max-width: 380px; white-space: normal !important; box-shadow: 0 4px 16px rgba(0,0,0,.5) !important; }
div.vis-tooltip code { font-family: var(--mono); font-size: 11px; color: #ccc; }
/* step-through */
#walk-btn { position: absolute; top: 12px; right: 14px; z-index: 6; font: inherit; font-size: 14px; font-weight: 600; padding: 8px 16px; border-radius: 8px; border: 0; background: #4E79A7; color: #fff; cursor: pointer; box-shadow: 0 4px 14px rgba(78,121,167,.35); }
#walk-btn:hover { background: #5b8bbd; }
#stepper { position: absolute; left: 50%; bottom: 18px; transform: translateX(-50%); z-index: 6; width: min(760px, calc(100% - 32px)); background: rgba(26,26,46,.96); border: 1px solid #3a3a5e; border-radius: 12px; padding: 14px 16px; display: flex; gap: 14px; align-items: center; box-shadow: 0 10px 30px rgba(0,0,0,.5); }
#stepper[hidden] { display: none; }
#stepper button { font: inherit; font-size: 18px; width: 42px; height: 42px; flex-shrink: 0; border-radius: 50%; border: 1px solid #3a3a5e; background: #0f0f1a; color: #e0e0e0; cursor: pointer; }
#stepper button:hover:not(:disabled) { border-color: #4E79A7; background: #24244a; }
#stepper button:disabled { opacity: .3; cursor: default; }
#stepper #s-next { background: #4E79A7; border-color: #4E79A7; color: #fff; }
#stepper #s-exit { width: 32px; height: 32px; font-size: 13px; align-self: flex-start; }
#caption { flex: 1; min-width: 0; }
#caption .stage { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: .14em; color: #8a8ab0; }
#caption .stage b { color: #fff; letter-spacing: .02em; text-transform: none; font-size: 16px; margin-left: 6px; }
#caption .text { font-size: 14.5px; color: #d6d6e6; line-height: 1.45; margin-top: 5px; }
#caption .cost { font-family: var(--mono); font-size: 12.5px; color: #8fd483; margin-top: 6px; }
.pips { display: flex; gap: 4px; margin-top: 9px; } .pips i { height: 3px; flex: 1; border-radius: 2px; background: #2a2a4e; } .pips i.on { background: #4E79A7; }
body.walking #right { width: 440px; }
/* Z3 panel */
.z3 { margin-top: 12px; border-top: 1px solid #2a2a4e; padding-top: 10px; }
.z3 h4 { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: .14em; color: #B07AA1; margin-bottom: 6px; }
.z3 .lab { font-size: 11px; color: #777; margin: 8px 0 3px; }
.z3 code.fact { display: block; margin: 2px 0; width: fit-content; }
.rule { display: flex; gap: 8px; align-items: flex-start; padding: 5px 8px; margin: 4px 0; border-radius: 6px; background: #0f0f1a; }
.rule > span { font-weight: 700; } .rule.bad { background: rgba(225,87,89,.12); } .rule.bad > span { color: #ff8a8c; } .rule.ok > span { color: #8fd483; }
.rule code { background: none !important; padding: 0 !important; word-break: break-all; } .rule small { display: block; color: #777; font-size: 10.5px; margin-top: 2px; font-family: var(--mono); }
.z3res { font-family: var(--mono); font-size: 12px; padding: 7px 9px; border-radius: 6px; margin: 8px 0; }
.z3res.bad { background: rgba(225,87,89,.15); color: #ff8a8c; } .z3res.good { background: rgba(89,161,79,.18); color: #8fd483; }
details { margin-top: 6px; } summary { cursor: pointer; font-size: 12px; color: #8a8ab0; }
.note { font-size: 12px; color: #999; margin-top: 6px; }
/* code diff */
.dfile { font-family: var(--mono); font-size: 12px; color: #fff; margin: 10px 0 4px; } .dfile em { color: #8fd483; font-style: normal; font-size: 11px; margin-left: 6px; }
pre.diff { font-family: var(--mono); font-size: 11px; line-height: 1.5; background: #0b0b14; border: 1px solid #2a2a4e; border-radius: 6px; padding: 8px 0; overflow-x: auto; }
pre.diff span { display: block; padding: 0 10px; white-space: pre; } pre.diff .add { background: rgba(89,161,79,.16); color: #a9e09e; } pre.diff .del { background: rgba(225,87,89,.14); color: #ff9c9e; } pre.diff .hunk { color: #6f6f9a; }
.ops li { cursor: pointer; border-radius: 3px; padding: 1px 3px; } .ops li:hover { background: #2a2a4e; color: #fff; }
.files div { font-family: var(--mono); font-size: 12px; display: flex; justify-content: space-between; padding: 2px 0; } .files span { color: #777; }
.rl { font-size: 12.5px; padding: 5px 8px; margin: 4px 0; border-left: 3px solid #E15759; background: #0f0f1a; border-radius: 3px; }
.rl.ex { border-left-color: #9C755F; color: #aaa; }
</style>
"""

BODY = r"""
<div class="side" id="left">
  <div class="sec"><div class="brand">Architecture dependency graphs<span>Detection with Z3 · repair with the MaxSAT planner</span></div></div>
  <div class="sec" id="programs"><h3>Programs</h3></div>
  <div class="sec" id="toggle-wrap" hidden><h3>View</h3><div class="toggle"><button id="btn-before" class="on">Before</button><button id="btn-after">After planner</button><button id="btn-llm" hidden>After LLM</button></div></div>
  <div class="sec" id="plan-wrap" hidden></div>
</div>
<div id="graph-wrap">
  <div id="graph"></div><div id="verdict-badge"></div>
  <button id="walk-btn" title="Walk through the method one step at a time (→ / ← / Esc)">▶ Step through</button>
  <div id="stepper" hidden>
    <button id="s-prev" aria-label="Previous step">←</button>
    <div id="caption"></div>
    <button id="s-next" aria-label="Next step">→</button>
    <button id="s-exit" aria-label="Exit step-through">✕</button>
  </div>
</div>
<div class="side" id="right">
  <div class="sec"><input id="search" type="text" placeholder="Search modules, classes..." autocomplete="off"></div>
  <div class="sec" id="info"></div>
  <div class="sec"><h3>Roles</h3><div id="roles"></div></div>
  <div class="sec"><h3>Imports</h3><div id="kinds"></div></div>
  <div id="stats"></div>
</div>
<script>
const DATA = __DATA__;
const PALETTE = ['#4E79A7', '#F28E2B', '#76B7B2', '#B07AA1', '#FF9DA7', '#BAB0AC'];
const KINDS = { plain: ['#8a8ab0', 'import', false], ok: ['#6b6b8f', 'allowed', false], L1: ['#E15759', 'Level 1 violation (forbidden)', [10, 6]], L2: ['#E15759', 'Level 2 violation (conditional)', [2, 5]],
  root: ['#9C755F', 'composition root, exempt', [8, 5]], new: ['#59A14F', 'added by repair', false], gone: ['#4a4a6a', 'removed by the repair', [2, 6]] };
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
const tip = html => { const d = document.createElement('div'); d.innerHTML = html; return d; };
const key = e => e.source + '>' + e.target;
let cur = 0, view = 'before', pinned = null, hiddenRoles = new Set(), hiddenKinds = new Set();
let shown = null, KIND_OF = {}, POS = {}, drawnProg = -1, anim = 0, walk = null, stageHtml = '', settling = false;
const nodesDS = new vis.DataSet(), edgesDS = new vis.DataSet();
const network = new vis.Network(document.getElementById('graph'), { nodes: nodesDS, edges: edgesDS }, {
  physics: { solver: 'forceAtlas2Based', forceAtlas2Based: { gravitationalConstant: -90, centralGravity: 0.01, springLength: 170, springConstant: 0.06, damping: 0.4, avoidOverlap: 0.9 }, stabilization: { iterations: 300, fit: true } },
  interaction: { hover: true, tooltipDelay: 80, hideEdgesOnDrag: true, keyboard: false },
  nodes: { shape: 'dot', borderWidth: 2, font: { color: '#e0e0e0', size: 15, face: 'JetBrains Mono, monospace', strokeWidth: 3, strokeColor: '#0f0f1a' } },
  edges: { smooth: { type: 'continuous', roundness: 0.25 }, selectionWidth: 2, hoverWidth: 1.5, arrows: { to: { enabled: true, scaleFactor: 0.7 } } },
});
const savePos = () => { if (drawnProg >= 0) Object.assign(POS[drawnProg] ||= {}, network.getPositions()); };
network.on('stabilizationIterationsDone', () => {
  settling = false;
  network.setOptions({ physics: { enabled: false } });
  nodesDS.update(nodesDS.getIds().map(id => ({ id, fixed: false })));
  savePos();
});
network.on('dragEnd', savePos);

const prog = () => DATA[cur];
const graph = () => prog()[view] || prog().before;
const roleColor = r => { const i = prog().roles.indexOf(r); return i < 0 ? '#BAB0AC' : PALETTE[i]; };

// ---------- drawing: one function for both the explorer and the step-through ----------
function nodeTip(n) {
  return tip(`<b style="font-family:var(--mono)">${esc(n.file)}</b><br>role: ${esc(n.role || 'none')}${n.root ? ' · composition root' : ''} · ${n.lines} lines` +
    (n.classes.length ? '<br>classes: ' + n.classes.map(c => `<code>${esc(c.name)}</code> (CBO ${c.cbo})`).join(', ') : '') +
    (n.cbo_breach.length ? '<br><span style="color:#ff8a8c">CBO over cap: ' + n.cbo_breach.map(esc).join(', ') + '</span>' : ''));
}
function edgeTip(e, k) {
  const msg = k === 'plain' ? 'import' : k === 'ok' ? 'allowed' : k === 'new' ? 'added by the repair' : k === 'gone' ? 'removed by this step' : esc(e.rule);
  return tip(`<b style="font-family:var(--mono)">${esc(e.source)} → ${esc(e.target)}</b><br>` +
    (e.statements.length ? e.statements.map(s => `<code>${esc(s)}</code>`).join('<br>') : '<i>attribute reference</i>') + `<br><span style="color:${KINDS[k][0]}">${msg}</span>`);
}
// o: {edges, stagger, roles, kinds, newVs (graph to diff against: new edges go green), gone (graph whose dropped edges show faded)}
function draw(g, o) {
  if (drawnProg === cur) savePos();
  shown = g; KIND_OF = {}; const token = ++anim;
  const pos = POS[cur] || {}, all = g.nodes.every(n => pos[n.id]);
  nodesDS.clear(); edgesDS.clear();
  nodesDS.add(g.nodes.map(n => {
    const c = o.roles ? roleColor(n.role) : '#5a5a78', bad = o.kinds && n.cbo_breach.length, p = pos[n.id];
    return { id: n.id, label: n.id, title: nodeTip(n), shape: n.root && o.roles ? 'diamond' : 'dot', size: 14 + Math.min(22, Math.sqrt(n.lines) * 1.6),
      color: { background: c, border: bad ? '#E15759' : c, highlight: { background: '#ffffff', border: c }, hover: { background: c, border: '#ffffff' } },
      borderWidth: bad ? 4 : 2, hidden: hiddenRoles.has(n.role), _n: n, ...(p ? { x: p.x, y: p.y, fixed: !all } : {}) };
  }));
  const list = [];
  if (o.edges) {
    const prev = o.newVs ? new Set(o.newVs.edges.map(key)) : null;
    g.edges.forEach(e => list.push([e, !o.kinds ? 'plain' : prev && !prev.has(key(e)) ? 'new' : e.kind]));
    if (o.gone) { const now = new Set(g.edges.map(key)), ids = new Set(g.nodes.map(n => n.id));
      o.gone.edges.filter(e => !now.has(key(e)) && ids.has(e.source) && ids.has(e.target)).forEach(e => list.push([e, 'gone'])); }
  }
  edgesDS.add(list.map(([e, k], i) => {
    KIND_OF[key(e)] = k; const [col, , dash] = KINDS[k];
    return { id: i, from: e.source, to: e.target, title: edgeTip(e, k), dashes: dash, width: k === 'ok' || k === 'plain' || k === 'gone' ? 1.6 : 3.2,
      color: { color: col, highlight: col, hover: col, opacity: k === 'gone' ? 0.6 : k === 'ok' ? 0.75 : 1 }, hidden: o.stagger || hiddenKinds.has(k), _e: e, _k: k };
  }));
  if (o.stagger) list.forEach((_, i) => setTimeout(() => { if (token === anim) edgesDS.update({ id: i, hidden: false }); }, 300 + i * 260));
  drawnProg = cur;
  if (all) network.setOptions({ physics: { enabled: false } }); else { settling = true; network.setOptions({ physics: { enabled: true } }); network.stabilize(300); }
  renderLegend();
}
function setBadge(g, label) {
  const b = document.getElementById('verdict-badge');
  if (!g) { b.hidden = true; return; } b.hidden = false;
  b.className = 'verdict ' + (g.z3_valid ? 'good' : 'bad');
  b.textContent = label || (g.z3_valid ? `Z3: VALID at Level ${prog().level}` : `Z3: VIOLATION · ${g.violated.length} rule${g.violated.length > 1 ? 's' : ''} broken`);
}

// ---------- explorer mode ----------
function render() {
  stopWalk(false);
  const p = prog(), g = graph();
  const repaired = view !== 'before' ? p.before : null;
  draw(g, { edges: true, roles: true, kinds: true, newVs: repaired, gone: repaired });
  if (view === 'llm') setBadge(g, p.llm_info.valid ? 'LLM: VALID REPAIR ✓' : g.z3_valid ? 'LLM: Z3 clean, but NOT a valid repair ✗' : 'LLM: still violates ✗');
  else if (view === 'after' && p.plan) setBadge(g, p.plan.valid ? 'PLANNER: VALID REPAIR ✓' : 'PLANNER: not valid ✗');
  else setBadge(g);
  document.getElementById('toggle-wrap').hidden = !p.after && !p.llm;
  document.getElementById('btn-llm').hidden = !p.llm;
  for (const v of ['before', 'after', 'llm']) document.getElementById('btn-' + v).classList.toggle('on', view === v);
  document.querySelectorAll('.prog').forEach((b, i) => b.classList.toggle('on', i === cur));
  document.getElementById('stats').textContent = `${g.nodes.length} modules · ${g.edges.length} imports · ${p.pattern_name} · Level ${p.level}`;
  renderPlan(); pinned = null; showSummary();
}
function renderPlan() {
  const p = prog(), w = document.getElementById('plan-wrap');
  if (!p.plan) { w.hidden = true; return; }
  const pl = p.plan; w.hidden = false;
  w.innerHTML = `<h3>Planner (Z3 Optimize)</h3><div style="font-size:12.5px;color:#ccc">${esc(pl.status)}${pl.cost != null ? ' · cost ' + pl.cost : ''} · ${pl.ms} ms</div>` +
    `<ul class="ops">${(pl.ops || []).map((o, k) => `<li data-op="${k}" title="Show this step and its code change">${esc(o)}</li>`).join('')}</ul>` +
    (pl.guards ? `<div style="margin-top:8px;font-size:11.5px;line-height:1.8">${Object.entries(pl.guards).map(([k, v]) => `<code style="font-family:var(--mono);color:${v ? '#8fd483' : '#ff8a8c'}">${esc(k)} ${v ? '✓' : '✗'}</code>`).join('<br>')}</div>` +
      `<div class="verdict ${pl.valid ? 'good' : 'bad'}">Valid repair: ${pl.valid ? 'YES' : 'NO'}</div>` : '') +
    (pl.core ? `<div style="font-size:12px;margin-top:6px">Infeasible within MOVE/INVERT. Core: ${pl.core.map(esc).join(', ')}</div>` : '') + llmBlock(p);
}
function llmBlock(p) {
  const L = p.llm_info; if (!L) return '';
  return `<h3 style="margin-top:16px;color:#EDC948">LLM repair (${esc(L.who)})</h3><div style="font-size:12.5px;color:#ccc">${L.rounds} round${L.rounds > 1 ? 's' : ''} · ${L.lines} lines changed · $${L.cost.toFixed(3)}</div>` +
    `<div style="margin-top:8px;font-size:11.5px;line-height:1.8">${Object.entries(L.guards).map(([k, v]) => `<code style="font-family:var(--mono);color:${v ? '#8fd483' : '#ff8a8c'}">${esc(k)} ${v ? '✓' : '✗'}</code>`).join('<br>')}</div>` +
    (L.lost.length ? `<div style="font-size:12px;color:#ff8a8c;margin-top:6px">Deleted public methods: ${L.lost.map(esc).join(', ')}</div>` : '') +
    (L.lost_defs.length ? `<div style="font-size:12px;color:#ff8a8c;margin-top:4px">Deleted or moved out of their layer: ${L.lost_defs.map(esc).join(', ')}</div>` : '') +
    `<div class="verdict ${L.valid ? 'good' : 'bad'}">Valid repair: ${L.valid ? 'YES' : 'NO'}</div>`;
}
function renderLegend() {
  const p = prog(), g = shown;
  const roles = [...p.roles, ...new Set(g.nodes.map(n => n.role).filter(r => !p.roles.includes(r)))];
  document.getElementById('roles').innerHTML = roles.map(r => { const c = g.nodes.filter(n => n.role === r).length; return c ? `<div class="li ${hiddenRoles.has(r) ? 'off' : ''}" data-role="${esc(r)}"><span class="dot" style="background:${roleColor(r)}"></span><span style="flex:1">${esc(r || 'none')}</span><span style="color:#666;font-size:11px">${c}</span></div>` : ''; }).join('') +
    '<div class="li" style="cursor:default"><span class="dot" style="background:none;border:2px solid #aaa;transform:rotate(45deg);border-radius:0;width:10px;height:10px"></span><span>diamond = composition root</span></div>' +
    '<div class="li" style="cursor:default"><span class="dot" style="background:none;border:3px solid #E15759"></span><span>red ring = CBO over cap</span></div>';
  const counts = {}; edgesDS.forEach(e => counts[e._k] = (counts[e._k] || 0) + 1);
  document.getElementById('kinds').innerHTML = Object.entries(KINDS).filter(([k]) => counts[k]).map(([k, [c, label, dash]]) =>
    `<div class="li ${hiddenKinds.has(k) ? 'off' : ''}" data-kind="${k}"><span class="ln" style="border-color:${c};border-top-style:${dash ? (dash[0] < 5 ? 'dotted' : 'dashed') : 'solid'}"></span><span style="flex:1">${label}</span><span style="color:#666;font-size:11px">${counts[k]}</span></div>`).join('');
}

// ---------- Z3 views ----------
const ruleHtml = r => `<div class="rule ${r.holds ? 'ok' : 'bad'}"><span>${r.holds ? '✓' : '✗'}</span><div><code>${esc(r.formula)}</code><small>${esc(r.name)}${r.holds ? '' : ' · violated'}</small></div></div>`;
const factsHtml = fs => fs.map(f => `<code class="fact">${esc(f)}</code>`).join('');
function z3Program(g, open) {
  const z = g.z3, bad = z.rules.filter(r => !r.holds), ok = z.rules.filter(r => r.holds);
  return `<div class="z3"><h4>What Z3 sees</h4>` +
    `<div class="note" style="margin:0">The graph becomes <b>${z.facts.length}</b> facts; the architecture becomes <b>${z.rules.length}</b> rules. Z3 asks whether all of them can be true at once.</div>` +
    `<div class="z3res ${g.z3_valid ? 'good' : 'bad'}">solver.check(facts ∧ rules) → ${g.z3_valid ? 'sat<br>every rule holds' : 'unsat<br>' + bad.length + ' rule' + (bad.length > 1 ? 's contradict' : ' contradicts') + ' the facts'}</div>` +
    bad.map(ruleHtml).join('') +
    `<details ${open && !bad.length ? 'open' : ''}><summary>${ok.length} rules hold</summary>${ok.map(ruleHtml).join('')}</details>` +
    `<details ${open ? 'open' : ''}><summary>All ${z.facts.length} facts</summary>${factsHtml(z.facts)}</details></div>`;
}
function z3Slice(z, empty) {
  if (!z.facts.length && !z.rules.length) return `<div class="z3"><h4>What Z3 sees</h4><div class="note" style="margin:0">${empty}</div></div>`;
  return `<div class="z3"><h4>What Z3 sees</h4>${z.facts.length ? '<div class="lab">facts from the code</div>' + factsHtml(z.facts) : ''}` +
    (z.rules.length ? '<div class="lab">rules over those facts</div>' + z.rules.map(ruleHtml).join('') : '') + '</div>';
}
function diffHtml(d) {
  return d.map(f => `<div class="dfile">${esc(f.file)}${f.new ? '<em>new file</em>' : ''}</div><pre class="diff">${f.lines.map(l =>
    `<span class="${l[0] === '+' ? 'add' : l[0] === '-' ? 'del' : l.startsWith('@@') ? 'hunk' : ''}">${esc(l) || ' '}</span>`).join('')}${f.more ? `<span class="hunk">… ${f.more} more lines</span>` : ''}</pre>`).join('');
}

// ---------- info panel ----------
function showSummary() {
  if (walk) { document.getElementById('info').innerHTML = stageHtml; return; }
  const p = prog(), g = graph();
  document.getElementById('info').innerHTML = `<h3>Program</h3><div class="title">${esc(p.id)}</div>` +
    `<div class="f"><b>Pattern</b>${esc(p.pattern_name)}</div><div class="f"><b>Level</b>${p.level} · rules ${p.stated ? 'stated' : 'omitted'}</div>` +
    `<div class="f"><b>View</b>${view === 'after' ? 'after the planner’s repair' : view === 'llm' ? 'after the LLM’s repair' : 'as generated'}</div>` +
    '<div class="f" style="color:#666;font-style:italic">Hover or click a module or an import</div>' + z3Program(g, false);
}
function showNode(id) {
  const n = nodesDS.get(id); if (!n) return; const m = n._n, g = shown;
  const outs = g.edges.filter(e => e.source === id), ins = g.edges.filter(e => e.target === id);
  const link = (nid, e) => `<span class="nb" style="border-left-color:${KINDS[KIND_OF[key(e)] || 'ok'][0]}" data-nid="${esc(nid)}">${esc(nid)}</span>`;
  document.getElementById('info').innerHTML = `<h3>Module</h3><div class="title">${esc(m.file)}</div>` +
    `<div class="f"><b>Role</b><span style="color:${roleColor(m.role)}">●</span> ${esc(m.role || 'none')}${m.root ? ' · composition root' : ''}</div>` +
    `<div class="f"><b>Lines</b>${m.lines}</div>` +
    `<div class="f"><b>Properties</b>${m.properties.length ? m.properties.map(x => `<code>${esc(x)}</code>`).join(' ') : 'none declared'}</div>` +
    `<div class="f"><b>Classes</b>${m.classes.length ? '' : 'none'}</div>` +
    m.classes.map(c => `<div style="margin:0 0 6px 10px"><code>${esc(c.name)}</code> <span style="color:${c.cbo > 9 ? '#ff8a8c' : '#888'}">CBO ${c.cbo}${c.cbo > 9 ? ' over cap' : ''}</span>${c.methods.length ? '<br><span style="color:#888;font-size:12px">' + c.methods.map(esc).join(', ') + '</span>' : ''}</div>`).join('') +
    (m.functions.length ? `<div class="f"><b>Functions</b>${m.functions.map(f => `<code>${esc(f)}</code>`).join(' ')}</div>` : '') +
    `<div class="f" style="margin-top:8px"><b>Imports (${outs.length})</b></div>${outs.map(e => link(e.target, e)).join('')}` +
    `<div class="f" style="margin-top:8px"><b>Imported by (${ins.length})</b></div>${ins.map(e => link(e.source, e)).join('')}` +
    z3Slice(m.z3, 'No rule mentions this module directly: it has no conditional properties and no class near the coupling cap at this level.');
}
function showEdge(id) {
  const ed = edgesDS.get(id); if (!ed) return; const e = ed._e, k = ed._k;
  const r = x => (shown.nodes.find(n => n.id === x) || {}).role;
  const verdict = k === 'plain' ? '' : `<div class="verdict ${k === 'ok' || k === 'new' ? 'good' : k === 'root' || k === 'gone' ? 'root' : 'bad'}">${k === 'ok' ? 'Allowed by every rule at this level' : k === 'new' ? 'Added by the repair; allowed' : k === 'gone' ? 'Removed by this repair step' : esc(e.rule)}</div>`;
  const rootNote = k === 'root' ? '<div class="note">Imports that leave a composition root are not turned into facts, so this arrow cannot make a rule fail.</div>' : '';
  document.getElementById('info').innerHTML = `<h3>Import</h3><div class="title">${esc(e.source)} → ${esc(e.target)}</div>` +
    `<div class="f"><b>Roles</b>${esc(r(e.source))} → ${esc(r(e.target))}</div>` +
    `<div class="f"><b>Statements</b></div>${e.statements.length ? e.statements.map(s => `<div style="margin:0 0 4px 10px"><code>${esc(s)}</code></div>`).join('') : '<div style="margin-left:10px;color:#888">resolved from an attribute reference</div>'}` +
    verdict + (k === 'gone' ? '' : z3Slice(e.z3, `No rule constrains ${esc(r(e.source))} → ${esc(r(e.target))}, so Z3 gets no fact about this arrow: it is simply allowed.`)) + rootNote;
}
function focusNode(id) { network.focus(id, { scale: 1.3, animation: true }); network.selectNodes([id]); pinned = { node: id }; showNode(id); }

// ---------- step-through ----------
function applyCap(B) {  // name the actual offending arrows and only the colours on screen
  const l1 = B.edges.filter(e => e.kind === 'L1'), l2 = B.edges.filter(e => e.kind === 'L2'), cbo = B.nodes.flatMap(m => m.cbo_breach);
  if (!l1.length && !l2.length && !cbo.length) return 'The architecture rules are applied. No arrow breaks a rule.';
  const arrows = es => es.map(e => `${e.source} → ${e.target}`).join(', ');
  const parts = [];
  if (l1.length) parts.push(`Red dashed = a forbidden import (Level 1): ${arrows(l1)}.`);
  if (l2.length) parts.push(`Red dotted = a conditional rule broken (Level 2), because the importing file carries a property that forbids it: ${arrows(l2)}.`);
  if (cbo.length) parts.push(`Red ring = a class coupled to too many others (Level 3): ${cbo.join(', ')}.`);
  return 'The architecture rules are applied. ' + parts.join(' ') + ' Hover an arrow to see the exact rule.';
}
function stages(p) {
  const B = p.before, n = B.nodes.length, files = `<h3>Files</h3><div class="files">${B.nodes.map(m => `<div>${esc(m.file)}<span>${m.lines} lines</span></div>`).join('')}</div>`;
  const rulesBox = `<h3>Rules for ${esc(p.pattern_name)}, Level ${p.level}</h3>` + p.rules.map(r => `<div class="rl ${r.startsWith('Exception') ? 'ex' : ''}">${esc(r)}</div>`).join('');
  const S = [
    { t: 'The generated program', cap: `An LLM generated these ${n} Python files from a prompt. Each dot is one file; bigger dots are longer files.`,
      run: () => { draw(B, { roles: false, kinds: false }); setBadge(null); }, info: () => files },
    { t: 'Extract the imports', cap: 'The extractor parses each file with Python’s ast module and records every import between files as an arrow. This is the dependency graph.',
      run: () => draw(B, { edges: true, stagger: true, roles: false, kinds: false }), info: () => files },
    { t: 'Assign the layers', cap: `Each file’s layer comes from its name prefix (${p.roles.join(', ')}). Colour shows the layer.`,
      run: () => draw(B, { edges: true, roles: true, kinds: false }), info: () => rulesBox },
    { t: 'Apply the rules', cap: applyCap(B),
      run: () => draw(B, { edges: true, roles: true, kinds: true }), info: () => rulesBox },
    { t: 'Ask Z3', cap: B.z3_valid ? `Z3 receives the graph as ${B.z3.facts.length} facts and the rules as ${B.z3.rules.length} constraints. They are all satisfiable together: the program is VALID.`
        : `Z3 receives the graph as ${B.z3.facts.length} facts and the rules as ${B.z3.rules.length} constraints. Together they are unsatisfiable, a proof of violation, and Z3 names exactly which rules fail.`,
      run: () => { draw(B, { edges: true, roles: true, kinds: true }); setBadge(B); }, info: () => z3Program(B, true) },
  ];
  if (p.plan && p.plan.status === 'sat') {
    const pl = p.plan, first = S.length + 1;
    S.push({ t: 'Plan the cheapest repair', cap: `Z3 Optimize searches every combination of MOVE (cost 2, +1 for a new module) and INVERT (cost 5) for the cheapest set that makes every rule hold. It found ${pl.ops.length} operation${pl.ops.length > 1 ? 's' : ''}, total cost ${pl.cost}, in ${pl.ms} ms.`,
      run: () => { draw(B, { edges: true, roles: true, kinds: true }); setBadge(B); },
      info: () => `<h3>The plan</h3><ul class="ops">${pl.ops.map((o, k) => `<li data-step="${first + k}">${esc(o)}</li>`).join('')}</ul><div class="note">Each operation is applied by a deterministic tool (rope, or a fixed template), not by an LLM. Click one to jump to it.</div>` });
    p.steps.forEach((st, k) => {
      const prev = k ? p.steps[k - 1].graph : B, left = st.graph.violated.length;
      S.push({ t: `Repair ${k + 1} of ${p.steps.length} · ${st.kind}`, cap: st.what, cost: `cost +${st.delta} → ${st.total} of ${pl.cost}   ·   rules still broken: ${left}`,
        run: () => { draw(st.graph, { edges: true, roles: true, kinds: true, newVs: prev, gone: prev }); setBadge(st.graph); },
        info: () => `<h3>Code change</h3><div class="title">${esc(st.label)}</div>${st.failed.length ? `<div class="verdict bad">Executor refused: ${esc(st.failed.map(f => f.join(': ')).join('; '))}</div>` : ''}${diffHtml(st.diff)}` });
    });
    S.push({ t: 'Check the result', cap: `Z3 re-checks the repaired program${pl.valid ? ' and it is VALID' : ''}. Seven guards confirm nothing was deleted or hollowed out: same classes, same public methods, no stub bodies, every file still imports.`,
      run: () => { draw(p.after, { edges: true, roles: true, kinds: true, newVs: B }); setBadge(p.after, pl.valid ? 'VALID REPAIR ✓' : 'Repair not valid'); },
      info: () => `<h3>Preservation guards</h3>${Object.entries(pl.guards).map(([k, v]) => `<div class="rule ${v ? 'ok' : 'bad'}"><span>${v ? '✓' : '✗'}</span><div><code>${esc(k)}</code></div></div>`).join('')}<div class="verdict ${pl.valid ? 'good' : 'bad'}">Valid repair: ${pl.valid ? 'YES' : 'NO'} · total cost ${pl.cost}</div>` + z3Program(p.after, false) });
  } else if (p.plan) {
    S.push({ t: 'No legal repair exists', cap: 'Z3 proves that no combination of MOVE and INVERT can satisfy the rules here, and returns the minimal set of constraints that conflict.',
      run: () => setBadge(B), info: () => `<h3>Unsat core</h3>${p.plan.core.map(c => `<code class="fact">${esc(c)}</code>`).join('')}` });
  }
  return S;
}
function goStep(i) {
  if (settling) return network.once('stabilizationIterationsDone', () => setTimeout(() => goStep(i), 0));  // fast clicks wait for the layout
  const S = walk.S; walk.i = Math.max(0, Math.min(S.length - 1, i)); const s = S[walk.i];
  pinned = null; s.run(); stageHtml = s.info(); showSummary();
  document.getElementById('caption').innerHTML = `<div class="stage">Step ${walk.i + 1} of ${S.length}<b>${esc(s.t)}</b></div><div class="text">${esc(s.cap)}</div>` +
    (s.cost ? `<div class="cost">${esc(s.cost)}</div>` : '') + `<div class="pips">${S.map((_, j) => `<i class="${j <= walk.i ? 'on' : ''}"></i>`).join('')}</div>`;
  document.getElementById('s-prev').disabled = walk.i === 0;
  document.getElementById('s-next').disabled = walk.i === S.length - 1;
}
function startWalk(at = 0) {
  if (drawnProg !== cur || view !== 'before') { view = 'before'; render(); }
  if (settling) return network.once('stabilizationIterationsDone', () => setTimeout(() => startWalk(at), 0));  // never cache a half-settled layout
  savePos(); walk = { S: stages(prog()), i: 0 };
  document.body.classList.add('walking');
  document.getElementById('stepper').hidden = false; document.getElementById('walk-btn').hidden = true;
  document.getElementById('toggle-wrap').hidden = true;
  goStep(at);
  setTimeout(() => { network.redraw(); network.fit({ animation: { duration: 400 } }); }, 60);
}
function stopWalk(redraw = true) {
  if (!walk) return; walk = null; anim++;
  document.body.classList.remove('walking');
  document.getElementById('stepper').hidden = true; document.getElementById('walk-btn').hidden = false;
  if (redraw) render();
}

// ---------- events ----------
network.on('hoverNode', p => showNode(p.node));
network.on('hoverEdge', p => showEdge(p.edge));
const back = () => pinned ? (pinned.node ? showNode(pinned.node) : showEdge(pinned.edge)) : showSummary();
network.on('blurNode', back); network.on('blurEdge', back);
network.on('click', p => {
  if (p.nodes.length) { pinned = { node: p.nodes[0] }; showNode(p.nodes[0]); }
  else if (p.edges.length) { pinned = { edge: p.edges[0] }; showEdge(p.edges[0]); }
  else { pinned = null; showSummary(); }
});
document.addEventListener('click', ev => {
  const nb = ev.target.closest('.nb'); if (nb) return focusNode(nb.dataset.nid);
  const op = ev.target.closest('[data-op]'); if (op) return startWalk(6 + +op.dataset.op);  // 5 explain stages + the plan stage come first
  const st = ev.target.closest('[data-step]'); if (st) return goStep(+st.dataset.step);
  const r = ev.target.closest('[data-role]'); if (r) { const k = r.dataset.role; hiddenRoles.has(k) ? hiddenRoles.delete(k) : hiddenRoles.add(k); nodesDS.update(nodesDS.get().map(n => ({ id: n.id, hidden: hiddenRoles.has(n._n.role) }))); return renderLegend(); }
  const kd = ev.target.closest('[data-kind]'); if (kd) { const k = kd.dataset.kind; hiddenKinds.has(k) ? hiddenKinds.delete(k) : hiddenKinds.add(k); edgesDS.update(edgesDS.get().map(e => ({ id: e.id, hidden: hiddenKinds.has(e._k) }))); return renderLegend(); }
});
document.addEventListener('keydown', ev => {
  if (ev.target.id === 'search') return;
  if (!walk) { if (ev.key === 'Enter' && ev.target === document.body) startWalk(); return; }
  if (['ArrowRight', 'PageDown', ' '].includes(ev.key)) { ev.preventDefault(); goStep(walk.i + 1); }
  else if (['ArrowLeft', 'PageUp'].includes(ev.key)) { ev.preventDefault(); goStep(walk.i - 1); }
  else if (ev.key === 'Escape') stopWalk();
});
document.getElementById('search').addEventListener('keydown', ev => {
  if (ev.key !== 'Enter') return; const q = ev.target.value.trim().toLowerCase(); if (!q) return;
  const hit = nodesDS.get().find(n => n.id.toLowerCase().includes(q) || n._n.classes.some(c => c.name.toLowerCase().includes(q)) || n._n.functions.some(f => f.toLowerCase().includes(q)));
  if (hit) focusNode(hit.id);
});
document.getElementById('walk-btn').onclick = () => startWalk();
document.getElementById('s-prev').onclick = () => goStep(walk.i - 1);
document.getElementById('s-next').onclick = () => goStep(walk.i + 1);
document.getElementById('s-exit').onclick = () => stopWalk();
const progs = document.getElementById('programs');
DATA.forEach((p, i) => {
  const b = document.createElement('button'); b.className = 'prog';
  const ok = p.before.z3_valid, n = p.before.violated.length;
  b.innerHTML = `<code>${esc(p.id)}</code><span class="tag ${ok ? 'good' : 'bad'}">${esc(p.pattern_name)} · L${p.level} · ${ok ? 'valid' : n + ' rule' + (n > 1 ? 's' : '') + ' broken'}</span>`;
  b.onclick = () => { cur = i; view = 'before'; render(); };
  progs.appendChild(b);
});
document.getElementById('btn-before').onclick = () => { view = 'before'; render(); };
document.getElementById('btn-after').onclick = () => { view = 'after'; render(); };
document.getElementById('btn-llm').onclick = () => { view = 'llm'; render(); };
render();
document.fonts.ready.then(() => network.redraw());
</script>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "demo" / "dependency-graphs.html"))
    args = ap.parse_args()
    data = [build(s, i) for s, i in DEFAULT]
    write_page(data, args.out)
    for d in data:
        print(f"{d['id']:<52} modules={len(d['before']['nodes'])} edges={len(d['before']['edges'])} violated={len(d['before']['violated'])}"
              + (f" plan={d['plan']['status']} valid={d['plan'].get('valid')}" if "plan" in d else ""))
    print("wrote", args.out)


def write_page(data: list[dict], out) -> None:
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    vis = VIS.read_text(encoding="utf-8").replace("</script", "<\\/script")
    fonts = "\n".join(f"@font-face {{ font-family: '{fam}'; font-weight: 300 700; font-display: block; src: url(data:font/woff2;base64,{base64.b64encode((FONTS / f).read_bytes()).decode()}) format('woff2'); }}"
                      for fam, f in [("Space Grotesk", "SpaceGrotesk.woff2"), ("JetBrains Mono", "JetBrainsMono.woff2")])
    page = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            + HEAD.replace("__FONTS__", fonts) + f"<script>{vis}</script></head><body>" + BODY.replace("__DATA__", json.dumps(data).replace("</", "<\\/")) + "</body></html>\n")
    Path(out).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
