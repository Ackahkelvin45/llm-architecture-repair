"""LLM fallback for INVERT operations the deterministic template cannot do.

One DeepSeek call per failed INVERT, given the current sources and the exact
operation the planner chose. Accepted only if the result passes the checker,
matches the planner's predicted role-level graph (fidelity) and keeps every
preservation guard; otherwise the failure is recorded and the sources stay as
the executor left them. The LLM therefore never chooses the repair, it only
types one step of a plan whose correctness is checked afterwards.
"""

from __future__ import annotations

from benchmark.generation import GenerationRunner
from neural.prompts import REPAIR_SYSTEM, _constraint_text, render_sources
from repair.defgraph import class_props, def_graph, modname
from repair.executor import _role_edges, execute
from repair.loop import REPAIR_MAX_TOKENS, _call_record, _is_root, check, inventory, preservation, rules_for
from repair.planner import plan_sample, predicted_graph

PROMPT = """The following program must satisfy these architectural constraints:
{constraints}

Program:
{program}

A repair planner has decided on exactly ONE refactoring, which you must carry out and nothing else:
- In module {s_mod}, declare a Protocol named {port} (from typing import Protocol) listing the methods of {d_name} that {c_name} uses.
- Change {c_name} so it no longer imports or constructs {d_name}: {c_name}.__init__ receives the dependency as a parameter typed {port} and stores it.
- In the composition root {root} (create it if absent), construct {d_name} and pass it to {c_name}; update every place that constructs {c_name} accordingly.
Preserve behaviour: keep every existing class, public method and 'properties:' declaration, keep the role-prefixed filenames, do not stub or delete anything. Output the COMPLETE program, one file per fenced block, with the filename as a comment on the first line of each block."""


def fallback_prompt(sample, sources, op: str, root: str) -> str:
    # op = "INVERT s_mod:C->t_mod:D"
    src, tgt = op.split(" ", 1)[1].split("->")
    s_mod, c_name = src.split(":")
    _, d_name = tgt.split(":")
    return PROMPT.format(
        constraints=_constraint_text(sample.pattern, sample.level, 9, composition_root=True),
        program=render_sources(sources), s_mod=s_mod, port=f"{d_name}Port", d_name=d_name,
        c_name=c_name, root=root,
    )


def run_fallback(sample, client) -> dict | None:
    """Plan + execute; for each failed INVERT, one LLM call. Returns the
    record or None when the plan needed no fallback."""
    p, _ = plan_sample(sample)
    if p.status != "sat":
        return None
    r = execute(sample.sources, p, sample.pattern, sample.level)
    failed = [op for op, _ in r.failed if op.startswith("INVERT")]
    if not failed:
        return None
    rules = rules_for(sample.pattern)
    roots = {modname(q) for q in r.sources if _is_root(rules, modname(q))}
    defs, refs = def_graph(sample.sources)
    g0 = check(sample.sources, sample.pattern, sample.level).graph
    pred = predicted_graph(p, sample.pattern, refs, class_props(sample.sources), g0.cbo)
    before = inventory(sample.sources, sample.pattern)
    cur, calls, accepted = r.sources, [], []
    for op in failed:
        s_mod = op.split(" ", 1)[1].split("->")[0].split(":")[0]
        role = s_mod.split("_")[0]
        root = next((m for m in roots if m.startswith(role + "_")), f"{role}_main")
        resp = client.complete(REPAIR_SYSTEM, fallback_prompt(sample, cur, op, root), REPAIR_MAX_TOKENS, None)
        cand = GenerationRunner._parse_files(resp.raw_response)
        st = check(cand, sample.pattern, sample.level) if cand else None
        ok = bool(st and st.parsed and st.z3_valid and st.labeller_valid)
        kept = preservation(before, inventory(cand, sample.pattern)) if ok else {}
        roots_now = roots | ({root} if ok else set())
        fid = ok and _role_edges(pred, roots_now) == _role_edges(st.graph, roots_now)
        ok = ok and fid and all(kept.values())
        calls.append({"op": op, "call": _call_record(resp), "parsed": bool(cand), "checker_valid": bool(st and st.z3_valid),
                      "fidelity": bool(fid), "preservation": kept, "accepted": ok})
        if ok:
            cur, accepted = cand, accepted + [op]
    final = check(cur, sample.pattern, sample.level)
    return {"kind": "fallback_episode", "sample_id": sample.sample_id, "pattern": sample.pattern, "level": sample.level,
            "failed_ops": failed, "accepted": accepted, "calls": calls,
            "valid_repair": final.z3_valid and final.labeller_valid and len(accepted) == len(failed)
            and all(preservation(before, inventory(cur, sample.pattern)).values()),
            "sources": cur}
