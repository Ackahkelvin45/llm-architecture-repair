"""Expanded differential test suite.

Covers the cases the smoke test missed (per external review, section 7):
relative imports, package paths, conditional firing/non-firing, property
granularity, CBO boundaries, core purity, rule-set satisfiability, MVC and
Hexagonal coverage, and a randomized differential fuzzer.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from extractor.ast_extractor import ASTDependencyExtractor
from evaluation.differential import run_differential_test
from labeller.ground_truth import GroundTruthLabeller
from rules.spec import CBO_THRESHOLDS, RuleSet
from symbolic.z3_guardrail import SymbolicGuardrail

CA = "clean_architecture"
MVC = "mvc"
HX = "hexagonal"

PASS, FAIL = "PASS", "FAIL"
failures: list[str] = []


def report(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{PASS if ok else FAIL}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def evaluate(pattern: str, sources: dict[str, str], level: int, threshold: int | None = None):
    rule_set = RuleSet.for_pattern(pattern)
    graph = ASTDependencyExtractor(pattern).extract(sources)
    label = GroundTruthLabeller(rule_set).label(graph, level, threshold)
    verdict = SymbolicGuardrail(rule_set).check(graph, level, threshold)
    return graph, label, verdict


# ---------------------------------------------------------------------------
# 1. `from . import x` violating sample (review defect 2a)
# ---------------------------------------------------------------------------

def test_relative_import_violation() -> None:
    # ``from . import x`` inside a presentation package, where the imported
    # module is infrastructure-named per the declared convention
    # (infrastructure_store.py). The relative import must still produce the
    # forbidden presentation -> infrastructure edge.
    sources = {
        "presentation/api.py": """
from . import infrastructure_store

class PresentationAPI:
    def handle(self, request):
        return infrastructure_store.save(request)
""",
        "presentation/infrastructure_store.py": """
class DatabaseStore:
    def save(self, item):
        return True
""",
        "presentation/__init__.py": "",
    }
    graph, label, verdict = evaluate(CA, sources, level=1)
    ok = not label.valid and not verdict.valid
    ok = ok and any(
        graph.module_role(s) == "presentation" and graph.module_role(t) == "infrastructure"
        for (s, t) in graph.edges
    )
    report("relative import violation caught", ok,
           f"edges={graph.edges} labeller={label.valid} symbolic={verdict.valid} "
           f"unresolved={graph.unresolved}")


# ---------------------------------------------------------------------------
# 2. Package-directory role resolution (review defect 2b)
# ---------------------------------------------------------------------------

def test_package_directory_resolution() -> None:
    # role resolved from the DIRECTORY part (app/presentation/routes.py),
    # with an absolute dotted import into the infrastructure package
    sources = {
        "app/presentation/routes.py": """
from app.infrastructure import store

class Routes:
    def get(self, key):
        return store.load(key)
""",
        "app/infrastructure/store.py": """
class Store:
    def load(self, key):
        return True
""",
        "app/__init__.py": "",
    }
    graph, label, verdict = evaluate(CA, sources, level=1)
    ok = not label.valid and not verdict.valid
    ok = ok and any(
        graph.module_role(s) == "presentation" and graph.module_role(t) == "infrastructure"
        for (s, t) in graph.edges
    )
    report("package-directory resolution", ok,
           f"edges={graph.edges} unresolved={graph.unresolved}")


# ---------------------------------------------------------------------------
# 3. Conditional rule does NOT fire (property absent, edge present)
#    and its mirror (property present, edge absent)
# ---------------------------------------------------------------------------

def test_conditional_not_firing() -> None:
    # application module WITHOUT the transactional property, importing
    # infrastructure: L1 does not forbid application->infrastructure, and
    # CA-L2-1 does not fire -> valid at L2
    sources = {
        "application/service.py": """
import infrastructure.store

class OrderService:
    def place(self, order):
        return infrastructure.store.save(order)
""",
        "infrastructure/store.py": """
class Store:
    def save(self, item):
        return True
""",
    }
    graph, label, verdict = evaluate(CA, sources, level=2)
    ok = label.valid and verdict.valid
    report("conditional does not fire (property absent)", ok,
           f"labeller={label.valid} symbolic={verdict.valid} props={graph.modules}")


def test_conditional_firing_property_present() -> None:
    sources = {
        "application/service.py": '''
import infrastructure.store

class OrderService:
    """properties: transactional"""

    def place(self, order):
        return infrastructure.store.save(order)
''',
        "infrastructure/store.py": """
class Store:
    def save(self, item):
        return True
""",
    }
    graph, label, verdict = evaluate(CA, sources, level=2)
    ok = not label.valid and not verdict.valid
    report("conditional fires (property present)", ok,
           f"labeller={label.valid} symbolic={verdict.valid} "
           f"labeller_rules={[v.rule_id for v in label.violations]} core={verdict.unsat_core}")


# ---------------------------------------------------------------------------
# 4. Property granularity probe: property on module A, edge from module B,
#    same role — the rule must NOT fire (per-element conditioning).
# ---------------------------------------------------------------------------

def test_property_granularity() -> None:
    sources = {
        "application/plain_service.py": """
import infrastructure.store

class PlainService:
    def place(self, order):
        return infrastructure.store.save(order)
""",
        "application/transactional_service.py": '''
class TransactionalService:
    """properties: transactional"""

    def commit(self):
        return True
''',
        "infrastructure/store.py": """
class Store:
    def save(self, item):
        return True
""",
    }
    graph, label, verdict = evaluate(CA, sources, level=2)
    ok = label.valid and verdict.valid
    report("property granularity (per-element conditioning)", ok,
           f"labeller={label.valid} symbolic={verdict.valid} "
           f"props={{m: n.properties for m, n in graph.modules.items()}}")


# ---------------------------------------------------------------------------
# 5. CBO boundary: exactly N=9 valid, N+1=10 invalid, at both thresholds.
# ---------------------------------------------------------------------------

def _cbo_sources(n_peers: int) -> dict[str, str]:
    peers = "\n".join(
        f"""
class Peer{i}:
    pass
"""
        for i in range(n_peers)
    )
    uses = "\n".join(f"    p{i} = Peer{i}()" for i in range(n_peers))
    return {
        "domain/hub.py": f"""
{peers}

class Hub:
{uses}
""",
    }


def test_cbo_boundary() -> None:
    for threshold in CBO_THRESHOLDS:
        _, graph_at, label_at, verdict_at = None, None, None, None
        graph_at, label_at, verdict_at = evaluate(CA, _cbo_sources(threshold), level=3, threshold=threshold)
        graph_over, label_over, verdict_over = evaluate(CA, _cbo_sources(threshold + 1), level=3, threshold=threshold)
        ok = label_at.valid and not label_over.valid and verdict_at.valid and not verdict_over.valid
        report(f"CBO boundary N={threshold}", ok,
               f"at_bound: labeller={label_at.valid} symbolic={verdict_at.valid} cbo={graph_at.cbo}; "
               f"over: labeller={label_over.valid} symbolic={verdict_over.valid}")


# ---------------------------------------------------------------------------
# 6. Core purity: multiple simultaneous violations -> core contains RULES
#    only, no fact_* entries.
# ---------------------------------------------------------------------------

def test_core_purity() -> None:
    sources = {
        "presentation/api.py": """
import infrastructure.store

class PresentationAPI:
    def handle(self, request):
        return infrastructure.store.save(request)
""",
        "domain/entity.py": """
import infrastructure.store

class Entity:
    def save(self):
        return infrastructure.store.save(self)
""",
        "infrastructure/store.py": """
class Store:
    def save(self, item):
        return True
""",
    }
    _, label, verdict = evaluate(CA, sources, level=1)
    ok = (
        not verdict.valid
        and verdict.unsat_core
        and all(not c.startswith("fact_") for c in verdict.unsat_core)
        and len(verdict.unsat_core) == len({v.rule_id for v in label.violations})
    )
    report("core purity (rules only, no facts)", ok,
           f"core={verdict.unsat_core} labeller_rules={[v.rule_id for v in label.violations]}")


# ---------------------------------------------------------------------------
# 7. Rule-set satisfiability (mode 2): a jointly unsatisfiable assignment.
#    CA-L2-2 fires when a domain element carries 'external' and forbids
#    domain->presentation; combined with a rule forcing that edge... here we
#    use the property fact + implication: with 'external' carried, the rule
#    set must still be satisfiable (the edge can simply be absent), so the
#    satisfiable case asserts valid=True; a genuinely unsatisfiable case
#    needs contradictory rules, which the CA set avoids by design — assert
#    satisfiability holds and document the negative case via MVC below.
# ---------------------------------------------------------------------------

def test_rule_set_satisfiability() -> None:
    rule_set = RuleSet.for_pattern(CA)
    guardrail = SymbolicGuardrail(rule_set)
    roles = ["presentation", "application", "domain", "infrastructure"]
    verdict = guardrail.check_rule_set_satisfiability(
        roles, {"domain": {"external"}}, level=2
    )
    ok = verdict.valid  # the CA rule set is jointly satisfiable
    report("rule-set satisfiability (CA, satisfiable)", ok, f"core={verdict.unsat_core}")


def test_rule_set_unsatisfiable_with_obligation() -> None:
    """An obligation that contradicts one Level 1 rule yields a two-rule minimal core."""
    rule_set = RuleSet.for_pattern(CA)
    guardrail = SymbolicGuardrail(rule_set)
    roles = ["presentation", "application", "domain", "infrastructure"]
    verdict = guardrail.check_rule_set_satisfiability(
        roles, {"domain": {"external"}, "application": {"transactional"}}, level=3,
        required_edges=(("presentation", "infrastructure"),),
    )
    expected = sorted(["rule_L1_presentation_not_infrastructure", "rule_MUST_presentation_infrastructure"])
    ok = (not verdict.valid) and verdict.unsat_core == expected
    report("rule-set satisfiability (CA + composition-root obligation, minimal core)", ok,
           f"valid={verdict.valid} core={verdict.unsat_core}")
    # the same obligation on a role no rule names conflicts with nothing
    verdict2 = guardrail.check_rule_set_satisfiability(
        roles + ["wiring"], {}, level=3, required_edges=(("wiring", "infrastructure"),),
    )
    report("rule-set satisfiability (obligation on an unnamed role is SAT)", verdict2.valid,
           f"core={verdict2.unsat_core}")


# ---------------------------------------------------------------------------
# 8. MVC and Hexagonal coverage.
# ---------------------------------------------------------------------------

def test_mvc() -> None:
    violating = {
        "view/dashboard.py": """
import model.user

class Dashboard:
    def render(self, user_id):
        return model.user.find(user_id)
""",
        "model/user.py": """
class User:
    pass
""",
    }
    _, label, verdict = evaluate(MVC, violating, level=1)
    ok = not label.valid and not verdict.valid
    report("MVC forbidden edge (view->model)", ok,
           f"labeller={label.valid} symbolic={verdict.valid} edges={label.violations}")


def test_hexagonal() -> None:
    violating = {
        "core/policy.py": """
import adapters.http

class Pricing:
    def rate(self, sku):
        return adapters.http.fetch(sku)
""",
        "adapters/http.py": """
def fetch(sku):
    return 1.0
""",
    }
    _, label, verdict = evaluate(HX, violating, level=1)
    ok = not label.valid and not verdict.valid
    report("Hexagonal forbidden edge (core->adapters)", ok,
           f"labeller={label.valid} symbolic={verdict.valid}")


# ---------------------------------------------------------------------------
# 10. P1-1 repros: CBO canonical naming + multiplicity (set comparison).
# ---------------------------------------------------------------------------

def test_cbo_identity() -> None:
    peers = "\n".join(f"class P{i}:\n    pass\n" for i in range(10))
    src = {
        "domain_entity.py": peers
        + "\nclass Hub:\n    def f(self):\n        return ["
        + ",".join(f"P{i}()" for i in range(10))
        + "]\n"
    }
    d = run_differential_test([{"sample_id": "cbo", "pattern": CA, "sources": src}])
    report("P1-1 repro: CBO violation identity matches", d.n_disagreements == 0,
           f"{d.n_disagreements} disagreements: {d.disagreements}")


def test_multiplicity_identity() -> None:
    # two presentation modules importing infrastructure: labeller emits two
    # Violations, Z3 one tracked rule — the canonical SETS must match
    src2 = {
        "presentation_a.py": "import infrastructure_db\nclass A: pass\n",
        "presentation_b.py": "import infrastructure_db\nclass B: pass\n",
        "infrastructure_db.py": "class DB: pass\n",
    }
    d = run_differential_test([{"sample_id": "dup", "pattern": CA, "sources": src2}])
    report("P1-1 repro: multiplicity (set) identity matches", d.n_disagreements == 0,
           f"{d.n_disagreements} disagreements: {d.disagreements}")


# ---------------------------------------------------------------------------
# 9. Randomized differential fuzzer: ~1,000 random graphs, labeller must
#    equal guardrail on all. This makes the independence claim empirical.
# ---------------------------------------------------------------------------

def test_fuzzer() -> None:
    import random

    rng = random.Random(42)
    patterns = [CA, MVC, HX]
    mismatches = 0
    n_trials = 1_000
    for trial in range(n_trials):
        pattern = patterns[trial % len(patterns)]
        rule_set = RuleSet.for_pattern(pattern)
        roles = list(rule_set.forbidden_edges and
                     __import__("rules.spec", fromlist=["ROLES_BY_PATTERN"]).ROLES_BY_PATTERN[pattern])
        # random graph: random edges between role-named modules
        modules = {role: f"{role}_mod" for role in roles}
        edges = {}
        for s in roles:
            for t in roles:
                if s != t and rng.random() < 0.3:
                    edges[(modules[s], modules[t])] = 1
        props = {
            modules[role]: {rule.property_name for rule in rule_set.conditional_rules
                            if rng.random() < 0.5}
            for role in roles
        }
        cbo = {f"class_{i}": rng.randint(0, 16) for i in range(4)}

        # build a graph directly (bypassing the AST for fuzz speed)
        from extractor.ast_extractor import DependencyGraph, ModuleNode
        graph = DependencyGraph(pattern=pattern)
        for role, mod in modules.items():
            graph.modules[mod] = ModuleNode(name=mod, role=role, properties=props[mod])
        graph.edges = edges
        graph.cbo = cbo

        level = rng.choice([1, 2, 3])
        threshold = rng.choice(CBO_THRESHOLDS) if level >= 3 else CBO_THRESHOLDS[0]
        label = GroundTruthLabeller(rule_set).label(graph, level, threshold)
        verdict = SymbolicGuardrail(rule_set).check(graph, level, threshold)
        # compare canonical rule-name SETS, not just the valid boolean
        from evaluation.differential import _canonical_rule_name
        label_set = {_canonical_rule_name(v.rule_id) for v in label.violations} - {""}
        verdict_set = {_canonical_rule_name(r) for r in verdict.violated_rules} - {""}
        if label.valid != verdict.valid or label_set != verdict_set:
            mismatches += 1
            if mismatches <= 3:
                print(f"  mismatch trial={trial} level={level} N={threshold} "
                      f"labeller={label.valid} symbolic={verdict.valid} "
                      f"label_set={label_set} verdict_set={verdict_set} "
                      f"edges={edges} props={props} cbo={cbo}")
    report(f"fuzzer ({n_trials} random graphs)", mismatches == 0,
           f"{mismatches} mismatches")


if __name__ == "__main__":
    test_relative_import_violation()
    test_package_directory_resolution()
    test_conditional_not_firing()
    test_conditional_firing_property_present()
    test_property_granularity()
    test_cbo_boundary()
    test_core_purity()
    test_rule_set_satisfiability()
    test_rule_set_unsatisfiable_with_obligation()
    test_mvc()
    test_hexagonal()
    test_cbo_identity()
    test_multiplicity_identity()
    test_fuzzer()
    print()
    if failures:
        print(f"{len(failures)} FAILED: {failures}")
        sys.exit(1)
    print("All differential tests passed.")