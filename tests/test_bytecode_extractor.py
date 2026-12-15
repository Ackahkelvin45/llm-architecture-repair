"""The second extractor must agree with the first on the cases that matter.

Guards the independence argument in section 3.3: if the bytecode extractor
silently drifts, the verification report would keep claiming agreement
while measuring nothing. These cases are the same shapes the differential
tests use, so a regression in either extractor shows up here rather than
only in a full benchmark re-extraction.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extractor.ast_extractor import ASTDependencyExtractor
from extractor.bytecode_extractor import BytecodeDependencyExtractor
from labeller.ground_truth import GroundTruthLabeller
from rules.spec import CBO_THRESHOLDS, RuleSet

PASS, FAIL = "PASS", "FAIL"
failures: list[str] = []


def report(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{PASS if ok else FAIL}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def both(pattern: str, sources: dict[str, str]):
    return (
        ASTDependencyExtractor(pattern).extract(sources),
        BytecodeDependencyExtractor(pattern).extract(sources),
    )


def compare(name: str, pattern: str, sources: dict[str, str], *, check_cbo: bool = False) -> None:
    ast_graph, bc_graph = both(pattern, sources)
    roles_a = {k: v.role for k, v in ast_graph.modules.items()}
    roles_b = {k: v.role for k, v in bc_graph.modules.items()}
    report(f"{name}: roles", roles_a == roles_b, f"{roles_a} vs {roles_b}")
    report(f"{name}: edges", set(ast_graph.edges) == set(bc_graph.edges),
           f"{sorted(ast_graph.edges)} vs {sorted(bc_graph.edges)}")
    props_a = {k: sorted(v.properties) for k, v in ast_graph.modules.items()}
    props_b = {k: sorted(v.properties) for k, v in bc_graph.modules.items()}
    report(f"{name}: properties", props_a == props_b, f"{props_a} vs {props_b}")
    if check_cbo:
        report(f"{name}: coupling", ast_graph.cbo == bc_graph.cbo,
               f"{ast_graph.cbo} vs {bc_graph.cbo}")
    # labels are what the study rests on
    labeller = GroundTruthLabeller(RuleSet.for_pattern(pattern))
    for level in (1, 2, 3):
        for threshold in CBO_THRESHOLDS:
            a = labeller.label(ast_graph, level, threshold)
            b = labeller.label(bc_graph, level, threshold)
            same = a.valid == b.valid and (
                sorted({v.rule_id for v in a.violations})
                == sorted({v.rule_id for v in b.violations})
            )
            report(f"{name}: label L{level} N={threshold}", same,
                   f"{a.valid}/{[v.rule_id for v in a.violations]} vs "
                   f"{b.valid}/{[v.rule_id for v in b.violations]}")


def test_plain_imports() -> None:
    compare("plain imports", "clean_architecture", {
        "presentation_api.py": "import infrastructure_store\n\nclass Api:\n    pass\n",
        "infrastructure_store.py": "class Store:\n    pass\n",
        "application_service.py": "class OrderService:\n    pass\n",
    })


def test_from_import_and_future() -> None:
    compare("from-import after __future__", "clean_architecture", {
        "presentation_api.py": (
            '"""Doc."""\n\nfrom __future__ import annotations\n\n'
            "from infrastructure_store import Store\n\nclass Api:\n    pass\n"
        ),
        "infrastructure_store.py": "class Store:\n    pass\n",
        "application_service.py": "class OrderService:\n    pass\n",
    })


def test_parenthesised_multiline_import() -> None:
    compare("parenthesised import", "clean_architecture", {
        "presentation_api.py": (
            "from infrastructure_store import (\n    Store,\n    Other,\n)\n\n"
            "class Api:\n    pass\n"
        ),
        "infrastructure_store.py": "class Store:\n    pass\n\nclass Other:\n    pass\n",
        "application_service.py": "class OrderService:\n    pass\n",
    })


def test_import_inside_function() -> None:
    compare("import inside a function", "clean_architecture", {
        "presentation_api.py": (
            "class Api:\n    def build(self):\n        import infrastructure_store\n"
            "        return infrastructure_store\n"
        ),
        "infrastructure_store.py": "class Store:\n    pass\n",
        "application_service.py": "class OrderService:\n    pass\n",
    })


def test_property_declaration() -> None:
    compare("property in class docstring", "clean_architecture", {
        "application_service.py": (
            "import infrastructure_store\n\n"
            "class OrderService:\n"
            '    """Service.\n\n    properties: transactional\n    """\n'
        ),
        "infrastructure_store.py": "class Store:\n    pass\n",
        "domain_entity.py": "class Order:\n    pass\n",
    })


def test_relative_import_in_package() -> None:
    compare("relative import", "clean_architecture", {
        "app/presentation_api.py": "from . import infrastructure_store\n\nclass Api:\n    pass\n",
        "app/infrastructure_store.py": "class Store:\n    pass\n",
        "app/application_service.py": "class OrderService:\n    pass\n",
    })


def test_inheritance_excluded_from_coupling() -> None:
    """Both must exclude base classes, though for different reasons."""
    sources = {
        "domain_entity.py": (
            "class Base:\n    pass\n\n"
            "class Order(Base):\n    pass\n"
        ),
        "application_service.py": "class OrderService:\n    pass\n",
    }
    ast_graph, bc_graph = both("clean_architecture", sources)
    report("inheritance excluded (AST)", ast_graph.cbo.get("Order") == 0,
           f"cbo={ast_graph.cbo}")
    report("inheritance excluded (bytecode)", bc_graph.cbo.get("Order") == 0,
           f"cbo={bc_graph.cbo}")


def test_annotation_only_reference_counts() -> None:
    """A dependency named only in a signature annotation must be counted.

    Regression guard for the inherited-``__future__`` defect: this test
    module itself enables ``annotations``, and so does the extractor module.
    If the sample were compiled under either module's flags, the annotation
    below would become a string, the load would vanish, and the coupling
    would read 0. Under the sample's own flags it reads 1, matching the AST.
    """
    sources = {
        "application_service.py": (
            "from domain_entity import OrderRepository\n\n"
            "class OrderService:\n"
            "    def __init__(self, repo: OrderRepository):\n"
            "        self.repo = repo\n"
        ),
        "domain_entity.py": "class OrderRepository:\n    pass\n",
    }
    ast_graph, bc_graph = both("clean_architecture", sources)
    report("annotation-only dependency counted (AST)", ast_graph.cbo.get("OrderService") == 1,
           f"cbo={ast_graph.cbo}")
    report("annotation-only dependency counted (bytecode)", bc_graph.cbo.get("OrderService") == 1,
           f"cbo={bc_graph.cbo}")
    # and a sample that opts into PEP 563 itself legitimately hides it from bytecode
    sources["application_service.py"] = "from __future__ import annotations\n" + sources["application_service.py"]
    _, bc_pep563 = both("clean_architecture", sources)
    report("sample's own __future__ import governs bytecode", bc_pep563.cbo.get("OrderService") == 0,
           f"cbo={bc_pep563.cbo}")


def test_coupling_boundary_agrees_on_decision() -> None:
    """Counts may differ; the breach decision must not."""
    peers = "\n".join(f"class Peer{i}:\n    pass\n" for i in range(12))
    body = "\n".join(f"        _{i} = Peer{i}" for i in range(12))
    sources = {
        "domain_entity.py": peers + f"\nclass Hub:\n    def touch(self):\n{body}\n",
        "application_service.py": "class OrderService:\n    pass\n",
    }
    ast_graph, bc_graph = both("clean_architecture", sources)
    for threshold in CBO_THRESHOLDS:
        a = {c for c, v in ast_graph.cbo.items() if v > threshold}
        b = {c for c, v in bc_graph.cbo.items() if v > threshold}
        report(f"coupling breach decision agrees at N={threshold}", a == b,
               f"{a} vs {b} (ast={ast_graph.cbo}, bc={bc_graph.cbo})")
    report("hub breaches at N=9", any(v > 9 for v in ast_graph.cbo.values()),
           f"cbo={ast_graph.cbo}")


if __name__ == "__main__":
    test_plain_imports()
    test_from_import_and_future()
    test_parenthesised_multiline_import()
    test_import_inside_function()
    test_property_declaration()
    test_relative_import_in_package()
    test_inheritance_excluded_from_coupling()
    test_annotation_only_reference_counts()
    test_coupling_boundary_agrees_on_decision()
    print()
    if failures:
        print(f"{len(failures)} FAILED: {failures}")
        raise SystemExit(1)
    print("Bytecode extractor agreement tests passed.")
