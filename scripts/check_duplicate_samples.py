"""Post hoc exact-duplicate check over the frozen benchmark samples (whitespace-normalised). Changes nothing."""
import hashlib, json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "artifacts" / (sys.argv[1] if len(sys.argv) > 1 else "run-20260913-015029") / "benchmark"
norm = lambda s: re.sub(r"\s+", " ", s).strip()
ids = [s["sample_id"] for s in json.load(open(BENCH / "manifest.json"))]
by_program, by_file = defaultdict(list), defaultdict(list)
for sid in ids:
    files = sorted((BENCH / sid).glob("*.py"))
    prog = "\n".join(f"{f.name}\n{norm(f.read_text())}" for f in files)
    by_program[hashlib.sha256(prog.encode()).hexdigest()].append(sid)
    for f in files: by_file[hashlib.sha256(norm(f.read_text()).encode()).hexdigest()].append(f"{sid}/{f.name}")
dup_prog = [v for v in by_program.values() if len(v) > 1]
dup_file = [v for v in by_file.values() if len(v) > 1]
print(f"samples: {len(ids)}; distinct programs (whitespace-normalised, filenames included): {len(by_program)}; duplicate programs: {len(dup_prog)}")
print(f"module files: {sum(len(v) for v in by_file.values())}; module files whose normalised text occurs in more than one place: {sum(len(v) for v in dup_file)} in {len(dup_file)} groups")
for g in dup_prog: print("DUPLICATE PROGRAM:", g)
