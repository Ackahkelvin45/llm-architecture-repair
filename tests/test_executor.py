"""Known-answer tests for the plan executor (rope MOVE + INVERT template)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmark.generation import Sample, load_samples
from repair.executor import execute
from repair.loop import check, imports_cleanly, violating_samples
from repair.planner import plan_sample
from rules.spec import CLEAN_ARCHITECTURE

BENCH = ROOT / "artifacts" / "run-20260913-015029" / "benchmark"
STORE = 'class DatabaseStore:\n    """Persistence."""\n\n    def save(self, item):\n        return True\n'
API = 'class Api:\n    """Api."""\n\n    def run(self):\n        return 1\n'


def _run(sources, level=1):
    s = Sample("t", CLEAN_ARCHITECTURE, level, True, "t", sources)
    p, _ = plan_sample(s)
    return p, execute(sources, p, s.pattern, s.level)


def test_move_wiring_function_to_fresh_root():
    p, r = _run({
        "presentation_api.py": API + "\nimport infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n",
        "infrastructure_store.py": STORE,
    })
    assert r.failed == [] and len(r.applied) == 1
    assert "def build" in r.sources["presentation_main.py"]
    assert "infrastructure_store" not in r.sources["presentation_api.py"]
    assert r.valid and r.fidelity and all(r.preservation.values()), r.preservation
    assert imports_cleanly(r.sources)


def test_move_with_main_block_breaks_the_cycle():
    p, r = _run({
        "presentation_api.py": API + "\nimport infrastructure_store\n\ndef build():\n    return infrastructure_store.DatabaseStore()\n\n\nif __name__ == \"__main__\":\n    print(build().save(1), Api().run())\n",
        "infrastructure_store.py": STORE,
    })
    assert r.failed == []
    api = r.sources["presentation_api.py"]
    assert not api.startswith("import presentation_main") and "    import presentation_main" in api
    assert r.valid and r.fidelity and all(r.preservation.values()), r.preservation
    with tempfile.TemporaryDirectory() as tmp:
        for k, v in r.sources.items():
            Path(tmp, k).write_text(v)
        out = subprocess.run([sys.executable, "presentation_api.py"], cwd=tmp, capture_output=True, text=True)
    assert out.returncode == 0 and out.stdout.strip() == "True 1", out.stderr


SERVICE = '''from infrastructure_store import InfrastructureRepo


class OrderService:
    """Places orders.

    properties: transactional
    """

    def __init__(self, prefix: str = "o"):
        self.repo = InfrastructureRepo()
        self.prefix = prefix

    def place(self, item):
        return self.repo.save(item)
'''
REPO = 'class InfrastructureRepo:\n    """Repo."""\n\n    def save(self, item):\n        return ("saved", item)\n'
MAIN = 'from application_service import OrderService\n\n\ndef build():\n    return OrderService("x")\n\n\nif __name__ == "__main__":\n    print(build().place(3))\n'


def test_invert_constructor_injection():
    src = {"application_service.py": SERVICE, "infrastructure_store.py": REPO, "presentation_main.py": MAIN}
    p, r = _run(src, level=2)
    assert p.inverts and r.failed == [], (p, r.failed, r.log)
    svc = r.sources["application_service.py"]
    assert "class InfrastructureRepoPort(Protocol)" in svc and "save: Callable[..., Any]" in svc
    assert "repo: InfrastructureRepoPort" in svc and "infrastructure_store" not in svc
    assert "properties: transactional" in svc  # docstring untouched
    assert "repo=InfrastructureRepo()" in r.sources["presentation_main.py"]
    assert r.valid and r.fidelity and all(r.preservation.values()), (r.preservation, r.log)
    assert imports_cleanly(r.sources)
    with tempfile.TemporaryDirectory() as tmp:
        for k, v in r.sources.items():
            Path(tmp, k).write_text(v)
        out = subprocess.run([sys.executable, "presentation_main.py"], cwd=tmp, capture_output=True, text=True)
    assert out.stdout.strip() == "('saved', 3)", out.stderr


def test_invert_annotation_only():
    ports = ('from core_domain import User\n\n\nclass UserRepoPort:\n    """Port."""\n\n'
             '    def save(self, user: User) -> User:\n        raise NotImplementedError\n')
    src = {"ports_repo.py": ports, "core_domain.py": 'class User:\n    """User."""\n'}
    s = Sample("t", "hexagonal", 1, True, "t", src)
    p, _ = plan_sample(s)
    r = execute(src, p, s.pattern, s.level)
    assert r.failed == [], r.failed
    text = r.sources["ports_repo.py"]
    assert "class UserPort(Protocol)" in text and "user: UserPort) -> UserPort" in text and "from core_domain import" not in text
    assert r.valid and r.fidelity and all(r.preservation.values()) and imports_cleanly(r.sources)



def test_invert_v2_read_only_port_and_retyped_override():
    """v2: the port mirrors D as read-only properties, and a subclass overriding C's
    renamed method takes the port too, so mypy accepts it (v1 fails both)."""
    from mypy import api
    ports = ('from core_domain import User\n\n\nclass UserRepoPort:\n    """Port."""\n\n'
             '    def save(self, user: User) -> None:\n        raise NotImplementedError\n')
    adapter = ('from core_domain import User\nfrom ports_repo import UserRepoPort\n\n\nclass MemRepo(UserRepoPort):\n'
               '    def save(self, user: User) -> None:\n        print(user.name, user.greet())\n')
    core = ('class User:\n    """User."""\n\n    def __init__(self, name: str) -> None:\n        self.name = name\n\n'
            '    def greet(self) -> str:\n        return "hi " + self.name\n')
    src = {"ports_repo.py": ports, "core_domain.py": core, "adapters_repo.py": adapter}
    s = Sample("t", "hexagonal", 1, True, "t", src)
    p, _ = plan_sample(s)
    r = execute(src, p, s.pattern, s.level, v2=True)
    assert r.failed == [] and r.valid and r.fidelity and all(r.preservation.values()) and imports_cleanly(r.sources)
    assert "def greet(self) -> Callable[..., Any]: ..." in r.sources["ports_repo.py"]
    assert "user: UserPort" in r.sources["adapters_repo.py"]
    with tempfile.TemporaryDirectory() as tmp:
        for f, t in r.sources.items():
            Path(tmp, f).write_text(t)
        out, _, code = api.run([tmp, "--check-untyped-defs", "--no-incremental", "--explicit-package-bases"])
    assert code == 0, out

def test_invert_unsupported_shape_is_recorded_not_applied():
    src = {
        "application_service.py": SERVICE.replace("        self.repo = InfrastructureRepo()\n        self.prefix = prefix\n",
                                                  "        self.prefix = prefix\n")
                                       .replace("return self.repo.save(item)", "return InfrastructureRepo().save(item)"),
        "infrastructure_store.py": REPO, "presentation_main.py": MAIN,
    }
    p, r = _run(src, level=2)
    assert p.inverts and len(r.failed) == 1 and "construction outside __init__" in r.failed[0][1]
    assert r.sources == src and not r.fidelity


@pytest.mark.skipif(not os.environ.get("RQ4_FULL"), reason="~1 min; set RQ4_FULL=1")
def test_benchmark_execution():
    rows = []
    for s in violating_samples(load_samples(BENCH)):
        p, _ = plan_sample(s)
        if p.status != "sat":
            continue
        r = execute(s.sources, p, s.pattern, s.level)
        for code in r.sources.values():
            compile(code, "<x>", "exec")  # never unparseable
        status = "applied" if not r.failed else ("partial" if r.applied else "failed")
        rows.append((s.sample_id, status, r.fidelity, r.valid, r.preservation.get("imports_ok"),
                     all(r.preservation.values()) if r.preservation else False, bool(p.inverts),
                     tuple(reason for _, reason in r.failed)))
        if not p.inverts:  # MOVE-only plans must execute with fidelity
            assert r.fidelity, (s.sample_id, r.failed, r.log)
    print("\nstatus:", Counter(x[1] for x in rows))
    print("fidelity:", sum(x[2] for x in rows), "valid:", sum(x[3] for x in rows),
          "imports:", sum(bool(x[4]) for x in rows), "preservation:", sum(x[5] for x in rows), "of", len(rows))
    print("failure reasons:", Counter(r for x in rows for r in x[7]).most_common())


def test_invert_relocates_construction_to_a_fresh_root():
    # the only construction site of Api is its own module's __main__ block, which
    # may not import infrastructure: the site must call a builder in presentation_main
    p, r = _run({
        "presentation_api.py": "from infrastructure_store import DatabaseStore\n\n\nclass Api:\n    \"\"\"Api.\"\"\"\n\n"
                               "    def __init__(self):\n        self.store = DatabaseStore()\n\n    def run(self):\n        return self.store.save(1)\n\n\n"
                               "if __name__ == \"__main__\":\n    print(Api().run())\n",
        "infrastructure_store.py": STORE,
    })
    assert r.failed == [] and r.valid and r.fidelity, (r.failed, r.log)
    assert "def build_api(" in r.sources["presentation_main.py"] and "DatabaseStore()" in r.sources["presentation_main.py"]
    assert "DatabaseStore()" not in r.sources["presentation_api.py"] and "build_api()" in r.sources["presentation_api.py"]
    assert imports_cleanly(r.sources)
