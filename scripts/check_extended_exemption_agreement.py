import json, re, sys
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT / "src"))
from benchmark.generation import load_samples
from extractor.ast_extractor import ASTDependencyExtractor
from rules.spec import CBO_THRESHOLDS, RuleSet
from labeller.ground_truth import GroundTruthLabeller
WIRING = re.compile(r"wiring|composition|main|bootstrap|container|factory|root|cli$", re.I)
samples = load_samples(ROOT/"artifacts/extended-l3/benchmark") + load_samples(ROOT/"artifacts/extended-l3-v2/benchmark")
res = json.load(open("results/raw/extended-l3-20260918-181219-luna-results.json")) + json.load(open("results/raw/extended-l3v2-20260926-080519-luna-results.json"))
V = {(r["sample_id"], r["cbo_threshold"]): r for r in res}
print("samples", len(samples), "thresholds", CBO_THRESHOLDS)
for t in CBO_THRESHOLDS:
    rows = []
    for s in samples:
        g = ASTDependencyExtractor(s.pattern).extract(s.sources); rs = RuleSet.for_pattern(s.pattern)
        L = GroundTruthLabeller(rs).label(g, 3, t)
        rules = {v.rule_id for v in L.violations if "GLOBAL" not in v.rule_id}
        edges = [(a, b) for a, b in g.edges if any(g.module_role(a) == sr and g.module_role(b) == tr for sr, tr in rs.forbidden_edges)]
        rem = [e for e in edges if not WIRING.search(e[0].split(".")[-1])]
        other = [r for r in rules if "-L1-" not in r]
        ex_valid = L.valid or (not rem and not other)
        r = V[(s.sample_id, t)]; assert r["ground_truth_valid"] == L.valid, s.sample_id
        rows.append((L.valid, ex_valid, r["neural_N-Raw_valid"], s.sample_id))
    viol = [x for x in rows if not x[0]]
    print(f"N={t}: labelled violations {len(viol)}; exempt-valid among them {sum(x[1] for x in viol)}")
    print("  (a) agree under exemption over 21 labelled violations:", sum(x[1] == x[2] for x in viol), "/", len(viol))
    print("  (b) agree under exemption over all 40:", sum(x[1] == x[2] for x in rows), "/", len(rows),
          "| registered labels:", sum(x[0] == x[2] for x in rows))
    print("  disagreements (b):", [(x[3], "label_ex_valid", x[1], "judge_valid", x[2]) for x in rows if x[1] != x[2]])
