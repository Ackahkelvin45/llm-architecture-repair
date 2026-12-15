"""Copy artifacts/seeded-v3-multi with every injected identifier renamed to an
ordinary-looking name ($0). Tests whether the LLM arms' guard failures on the
multi set depend on the artificial `_seed_*` / `*_seedpeers` / `SeedPeer*` names.

    .venv/bin/python scripts/build_multi_renamed.py
"""
import json, re, sys
from pathlib import Path
sys.path[:0] = ["src", "scripts"]
from build_multi import check, imports_cleanly  # noqa: E402

SRC = Path("artifacts/seeded-v3-multi"); OUT = Path("artifacts/seeded-v3-multi-renamed")
WIRE = ["notifications", "persistence", "reporting", "scheduling", "auditing"]
PEER = ["Auditor", "Scheduler", "Formatter", "Validator", "Cache", "Metrics", "Throttle", "Registry"]
RULES = [  # order matters: specific before generic
    (r"\b_seed_wire_(\d+)\b", lambda m: f"_wire_{WIRE[int(m[1])]}"),
    (r"\bseed_wired\b", lambda m: "wired_collaborators"),
    (r"\b_seed_use_(\w+)\b", lambda m: f"_attach_{m[1]}"),
    (r"\b_seed_get_(\w+)\b", lambda m: f"_current_{m[1]}"),
    (r"\b_seed_couplings\b", lambda m: "_collaborators"),
    (r"\b_seed_local\b", lambda m: "_local_collaborators"),
    (r"\b_seed_(\w+)\b", lambda m: f"_{m[1]}_ref"),
    (r"\bSeedPeer([A-Z][a-z]+)(\d+)\b", lambda m: f"{m[1]}{PEER[int(m[2])]}"),
    (r"\b(\w+)_seedpeers\b", lambda m: f"{m[1]}_support"),
    (r"Seeded coupling peers \(helper module, imports nothing\)\.", lambda m: "Shared collaborators used across the application."),
    (r"Seeded coupling peer\.", lambda m: "Shared collaborator."),
    (r"Seeded same-module peer\.", lambda m: "Local collaborator."),
]

def rename(text: str, mapping: dict) -> str:
    for pat, fn in RULES:
        def sub(m):
            new = fn(m); mapping.setdefault(m[0], new); return new
        text = re.sub(pat, sub, text)
    return text

manifest = json.load(open(SRC / "manifest.json")); out_manifest = []
for e in manifest:
    sid = e["sample_id"]; mapping = {}
    old = {f: (SRC / sid / f).read_text() for f in e["files"]}
    new = {rename(f, mapping): rename(code, mapping) for f, code in old.items()}
    joined = "\n".join(old.values())
    for o, n in mapping.items():
        if o.endswith("."): continue  # docstrings
        assert not re.search(rf"\b{re.escape(n)}\b", joined), (sid, n, "collides with an existing name")
    assert not re.search(r"seed", "\n".join(new.values()) + "\n".join(new), re.I), sid
    st = check(new, e["pattern"], e["level"])
    assert st.parsed and not st.z3_valid and imports_cleanly(new), sid
    assert sorted(st.violated_rules) == e["seed"]["violated_rules"], (sid, st.violated_rules)
    for f, code in new.items():
        p = OUT / sid / f; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(code, encoding="utf-8")
    e2 = dict(e); e2["files"] = sorted(new); e2["seed"] = dict(e["seed"], renamed=mapping)
    out_manifest.append(e2)
(OUT / "manifest.json").write_text(json.dumps(out_manifest, indent=1))
print("built", len(out_manifest), "programs;", sum(len(e["seed"]["renamed"]) for e in out_manifest), "identifiers renamed")
