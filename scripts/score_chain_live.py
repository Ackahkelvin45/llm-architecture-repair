"""Score the live chain mutants under the common valid-repair definition.
Writes results/chain-live-summary.json."""

import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_repair import _records, start_set  # noqa: E402
from score_rq4 import common_valid, footprint, oracle  # noqa: E402
from repair.executor import execute  # noqa: E402
from repair.greedy import greedy_repair  # noqa: E402
from repair.loop import ARMS, check, inventory, preservation  # noqa: E402
from repair.planner import plan_sample  # noqa: E402


def main():
    samples = {s.sample_id: s for s in start_set("chain-live")}
    out = {"n": len(samples)}
    pl = []
    for s in samples.values():
        p = plan_sample(s)[0]
        r = execute(s.sources, p, s.pattern, s.level)
        g = greedy_repair(s.sources, s.pattern, s.level)
        pl.append({"valid": common_valid(s, r.sources), "lines": footprint(s.sources, r.sources)["lines"], "oracle": oracle(s, r.sources),
                   "greedy": common_valid(s, g["sources"])})
    out["planner"] = {"valid": sum(x["valid"] for x in pl), "greedy_first_valid": sum(x["greedy"] for x in pl),
                      "lines_median": statistics.median(x["lines"] for x in pl), "oracle": Counter(x["oracle"] for x in pl)}
    by = {}
    for e in _records("repair-chain-live.jsonl"):
        if e.get("kind") == "repair_episode":
            by.setdefault(e["arm"], {}).setdefault(e["sample_id"], []).append(e)
    for arm in ARMS:
        rows, fails = [], Counter()
        for sid, eps in by[arm].items():
            s = samples[sid]
            vs = []
            for e in eps:
                done = [x for x in e["rounds"] if x["parsed"]]
                final = done[-1]["sources"] if done else s.sources
                st = check(final, s.pattern, s.level)
                kept = preservation(inventory(s.sources, s.pattern), inventory(final, s.pattern)) if st.parsed else {}
                v = common_valid(s, final)
                vs.append(v)
                fails[tuple(k for k, ok in kept.items() if not ok) or ("checker" if not v else "valid")] += 1
                rows.append({"lines": footprint(s.sources, final)["lines"], "oracle": oracle(s, final) if v else "n/a"})
            by[arm][sid] = vs
        reps = list(by[arm].values())
        out[arm] = {"majority": sum(sum(v) * 2 > len(v) for v in reps), "any": sum(any(v) for v in reps), "all": sum(all(v) for v in reps),
                    "rate": sum(map(sum, reps)) / sum(map(len, reps)), "lines_median": statistics.median(x["lines"] for x in rows),
                    "oracle": Counter(x["oracle"] for x in rows), "outcomes": {"+".join(k): v for k, v in fails.most_common()}}
    (ROOT / "results" / "chain-live-summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
