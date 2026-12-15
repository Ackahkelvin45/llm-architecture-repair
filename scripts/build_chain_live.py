"""Build artifacts/seeded-chain-live from the 15 seeded-v2 chain mutants ($0).

The original chain mutants inject wiring functions that nothing calls, so an
LLM can clear them by deleting dead code, which the guards score as a failure.
Here the property-carrying class gains one method that calls those functions,
so they are live and deletion really does remove behaviour.
"""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from repair.defgraph import modname  # noqa: E402
from repair.loop import check, imports_cleanly  # noqa: E402

SRC, OUT = ROOT / "artifacts" / "seeded-v2", ROOT / "artifacts" / "seeded-chain-live"


def make_live(code: str, functions: list[str]) -> str:
    tree = ast.parse(code)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    cls = next((c for c in classes if "properties:" in (ast.get_docstring(c) or "").lower()), classes[0])
    call = ", ".join(f"{f}()" for f in functions)
    lines = code.splitlines()
    lines[cls.end_lineno:cls.end_lineno] = ["", "    def seed_wired(self):", f"        return ({call},)"]
    return "\n".join(lines) + "\n"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    manifest = []
    for e in json.loads((SRC / "manifest.json").read_text()):
        if e["seed"]["shape"] != "chain":
            continue
        sources = {p: (SRC / e["sample_id"] / p).read_text(encoding="utf-8") for p in e["files"]}
        path = next(p for p in sources if modname(p) == e["seed"]["params"]["module"])
        sources[path] = make_live(sources[path], e["seed"]["params"]["functions"])
        assert imports_cleanly(sources), e["sample_id"]
        assert not check(sources, e["pattern"], e["level"]).z3_valid, e["sample_id"]
        sid = e["sample_id"].replace("seed-interacting", "live-chain")
        for p, code in sources.items():
            f = OUT / sid / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(code, encoding="utf-8")
        manifest.append({**e, "sample_id": sid, "seed": {**e["seed"], "shape": "chain-live"}})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print("built", len(manifest))


if __name__ == "__main__":
    main()
