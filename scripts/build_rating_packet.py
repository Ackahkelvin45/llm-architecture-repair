"""Blinded packet for the human rating: planner vs solver_edge repairs, side by side.

    .venv/bin/python scripts/build_rating_packet.py   # $0 -> rating/packet/ (send) + rating/KEY.json (keep)

Pool: every program that BOTH the planner and solver_edge repaired under the common valid-repair
definition (natural set + B3). 40 are drawn with a fixed seed. For each, the planner output is
recomputed with the frozen v1 executor (the reported result; decided 2027-01-01) and the solver_edge output is its first valid repeat. Which side is A
is a fixed-seed coin flip per item. The code is shown exactly as each method produced it.
"""
import csv, difflib, json, random, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from repair.executor import execute  # noqa: E402
from repair.loop import THRESHOLD, check, rules_for, solver_report  # noqa: E402
from repair.planner import plan_sample  # noqa: E402
from run_repair import B3_RESULTS, RESULTS, _records, start_set  # noqa: E402
from score_rq4 import common_valid  # noqa: E402

SEED, N = 2027, 40
OUT, KEY = ROOT / "rating" / "packet", ROOT / "rating" / "KEY.json"
SETS = [("natural", ROOT / "results" / "rq4-summary.json", RESULTS, "repair-natural.jsonl"),
        ("b3", ROOT / "b3" / "results" / "rq4-summary-b3.json", B3_RESULTS, "repair-b3.jsonl")]


def diff(before: dict, after: dict) -> str:
    out = []
    for f in sorted(set(before) | set(after)):
        a, b = before.get(f, "").splitlines(), after.get(f, "").splitlines()
        if a != b:
            out += difflib.unified_diff(a, b, f"a/{f}" if f in before else "/dev/null", f"b/{f}" if f in after else "/dev/null", lineterm="", n=3)
    return "\n".join(out)


def rules_text(pattern: str) -> str:
    r = rules_for(pattern)
    lines = [f"- `{s}` must not import `{t}`" for s, t in r.forbidden_edges]
    lines += [f"- {c.description}" for c in r.conditional_rules]
    lines.append(f"- no class may be coupled to more than {THRESHOLD} other classes (Level 3 only)")
    return "\n".join(lines)


pool = []
for name, summary, raw, log in SETS:
    samples = {s.sample_id: s for s in start_set(name)}
    eps = {}
    for e in _records(log, raw):
        if e.get("kind") == "repair_episode" and e["arm"] == "solver_edge":
            eps.setdefault(e["sample_id"], []).append(e)
    for row in json.loads(summary.read_text())["sets"][name]["rows"]:
        if row["methods"]["planner"]["valid"] and row["methods"]["solver_edge"]["valid"]:
            pool.append((name, samples[row["sample_id"]], sorted(eps[row["sample_id"]], key=lambda e: e["repeat"])))

rnd = random.Random(SEED)
chosen = rnd.sample(pool, N)
shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True)
shutil.copy(ROOT / "rating" / "RUBRIC.md", OUT / "RUBRIC.md")
key = []
for i, (name, s, reps) in enumerate(chosen, 1):
    plan, _ = plan_sample(s)
    planner = execute(s.sources, plan, s.pattern, s.level).sources
    assert common_valid(s, planner), s.sample_id
    llm, rep = None, None
    for e in reps:
        parsed = [x for x in e["rounds"] if x["parsed"]]
        if parsed and common_valid(s, parsed[-1]["sources"]):
            llm, rep = parsed[-1]["sources"], e["repeat"]
            break
    assert llm is not None, s.sample_id
    a_is_planner = rnd.random() < 0.5
    A, B = (planner, llm) if a_is_planner else (llm, planner)
    item = f"item-{i:02d}"
    d = OUT / item
    for f, text in s.sources.items():
        (d / "original" / f).parent.mkdir(parents=True, exist_ok=True)
        (d / "original" / f).write_text(text, encoding="utf-8")
    (d / "A.diff").write_text(diff(s.sources, A) + "\n", encoding="utf-8")
    (d / "B.diff").write_text(diff(s.sources, B) + "\n", encoding="utf-8")
    (d / "README.md").write_text(
        f"# {item}\n\nPattern: **{s.pattern.replace('_', ' ')}**, Level {s.level}. Modules are named `<layer>_<name>.py`.\n\n"
        f"## Rules for this pattern\n\n{rules_text(s.pattern)}\n\n"
        f"## What the original program violates\n\n```\n{solver_report(check(s.sources, s.pattern, s.level), s.pattern, True)}\n```\n\n"
        f"## Files\n\n- `original/`: the program before repair\n- `A.diff`, `B.diff`: the two candidate repairs, as unified diffs against `original/`\n\n"
        "Both repairs pass the automated architecture checks. Rate each one using `../RUBRIC.md`.\n", encoding="utf-8")
    key.append({"item": item, "set": name, "sample_id": s.sample_id, "A": "planner" if a_is_planner else "solver_edge",
                "B": "solver_edge" if a_is_planner else "planner", "solver_edge_repeat": rep})

with open(OUT / "rating-sheet.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["item", "score_A (1-5)", "score_B (1-5)", "preference (A/B/tie)", "comment"])
    w.writerows([[k["item"], "", "", "", ""] for k in key])
KEY.write_text(json.dumps({"seed": SEED, "pool": len(pool), "items": key}, indent=1) + "\n")
print(f"pool {len(pool)} -> {N} items; A=planner in {sum(k['A'] == 'planner' for k in key)}; "
      f"natural {sum(k['set'] == 'natural' for k in key)}, b3 {sum(k['set'] == 'b3' for k in key)}")
