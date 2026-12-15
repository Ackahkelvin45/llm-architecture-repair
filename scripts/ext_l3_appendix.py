import sys, json, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
from benchmark.generation import load_samples
from repair.loop import check, inventory, preservation
from repair.planner import plan_sample
from repair.executor import execute
from repair.oracle import differential_run
OLD = Path(__file__).resolve().parents[1] / "artifacts"
samples = load_samples(OLD / "extended-l3" / "benchmark") + load_samples(OLD / "extended-l3-v2" / "benchmark")
print("programs", len(samples))
viol = []
for s in samples:
    st = check(s.sources, s.pattern, s.level)
    nmod = len(s.sources)
    if not st.z3_valid:
        viol.append((s, st))
    print(f"{s.sample_id:<45} mods={nmod:<3} z3_valid={st.z3_valid} lab={st.labeller_valid} rules={st.violated_rules}")
print("\nviolating under RQ4 rules:", len(viol))
res = collections.Counter()
for s, st in viol:
    p, ok = plan_sample(s)
    line = f"{s.sample_id:<45} plan={p.status} cost={p.cost} moves={len(p.moves)} inv={len(p.inverts)} core={p.unsat_core}"
    if p.status == "sat":
        r = execute(s.sources, p, s.pattern, s.level)
        st2 = check(r.sources, s.pattern, s.level)
        kept = preservation(inventory(s.sources, s.pattern), inventory(r.sources, s.pattern))
        valid = st2.parsed and st2.z3_valid and st2.labeller_valid and all(kept.values())
        o = differential_run(s.sources, r.sources)["same"] if valid else None
        line += f" applied={r.applied} fidelity={r.fidelity} valid={valid} oracle={o} failed={[f[1] for f in r.failed][:2]}"
        res["valid" if valid else "invalid"] += 1
    else:
        res[p.status] += 1
    print(line)
print(res)
