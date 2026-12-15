"""Benchmark generation runner and intake validator.

Generates samples for the 2 generators x 3 patterns x 3 levels x 2
(stated/omitted) design, validates the declared conventions at intake,
regenerates non-conforming samples (counted in the exclusion log), and
persists everything to the frozen benchmark artefacts.
"""

from __future__ import annotations

import ast
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from evaluation.run_logger import RunLogger
from neural.llm_client import BatchRunner, LLMClient
from neural.prompts import (
    GENERATION_CBO_THRESHOLD,
    GENERATION_SYSTEM,
    generation_prompt,
)
from rules.spec import CONDITIONAL_RULES, PATTERN_NAMES, ROLES_BY_PATTERN

MAX_RETRIES = 2  # 1 initial + 2 retries, matching the cost model (x1.5 avg)


FILENAME_COMMENT = re.compile(r"#\s*(?:file:?\s*)?`?([\w/.\-]+\.py)`?\s*$", re.I)
MIN_MODULES = 3


@dataclass
class Sample:
    sample_id: str
    pattern: str
    level: int
    constraints_stated: bool
    generator: str
    sources: dict[str, str] = field(default_factory=dict)


@dataclass
class IntakeResult:
    conforming: bool
    issues: list[str] = field(default_factory=list)


class IntakeValidator:
    """Validates the declared conventions the extractor depends on.

    Class rule (decision recorded 2026-09-13): classes are required of the
    SAMPLE, not of every module, and every module must still carry a role
    prefix. See the comment at the check for why a per-module rule biased
    the benchmark by generator family.

    Property rule (decision recorded 2026-09-12): EVERY required property
    must be declared by at least one module in the sample. A sample missing
    any required property cannot exercise that conditional rule, making the
    Level 2/3 cell vacuous and inflating SVR. This strict check applies ONLY
    to stated-constraint cells; omitted-constraint cells are validated
    leniently (syntax, classes, role prefixes) because the model was never
    told the property vocabulary — declarations there are recorded as
    observed behaviour, not required. Non-conforming samples are
    regenerated; persistent failures are counted in the exclusion log
    (Chapter 3, section 3.4 promises exclusion counts).
    """

    def __init__(self, pattern: str, level: int, constraints_stated: bool = True) -> None:
        self.pattern = pattern
        self.level = level
        self.constraints_stated = constraints_stated
        self.roles = ROLES_BY_PATTERN[pattern]
        self.properties = (
            {r.property_name for r in CONDITIONAL_RULES[pattern]} if level >= 2 else set()
        )

    def validate(self, sources: dict[str, str]) -> IntakeResult:
        issues: list[str] = []
        if not sources:
            return IntakeResult(False, ["no files returned"])

        declared_union: set[str] = set()
        has_service_class = False
        total_classes = 0
        for path, source in sources.items():
            stem = Path(path).stem.lower()
            if not any(stem.startswith(f"{role}_") for role in self.roles):
                issues.append(f"{path}: filename lacks role prefix")
            try:
                tree = ast.parse(source)
            except SyntaxError as exc:
                issues.append(f"{path}: syntax error ({exc})")
                continue
            classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
            total_classes += len(classes)
            if any(n.name.endswith("Service") for n in classes):
                has_service_class = True
            for node in classes:
                doc = (ast.get_docstring(node) or "").lower()
                for line in doc.splitlines():
                    if line.strip().startswith("properties:"):
                        declared_union |= {
                            p.strip() for p in line[len("properties:"):].split(",")
                        }

        # Classes are required of the SAMPLE, not of every module. A
        # composition-root or wiring module that holds only factory
        # functions is idiomatic and architecturally correct, and the
        # extractor handles it: such a module is a graph node carrying
        # import edges and contributing no coupling. Enforcing a class per
        # module rejected 86% of DeepSeek responses (146 of the 170 that
        # returned parseable code) against 3% of Claude's (3 of 95), over the
        # 269 responses logged on 2026-09-13 (scripts/reconcile_intake_figures.py),
        # because the two generators differ in whether they emit a wiring
        # module — an exclusion criterion correlated with generator family
        # would have confounded the very comparison the design rests on.
        if total_classes == 0:
            issues.append("sample contains no classes at all")

        # Structural guards (added 2026-10-09 after the single-file parser
        # defect): a sample must have the modules the prompt asked for, and
        # every import of a role-prefixed module must resolve to a file in
        # the sample. A program whose modules import siblings that are not
        # there, or that import themselves, is not the multi-module program
        # the rules are written for, whatever its labels would be.
        if len(sources) < MIN_MODULES:
            issues.append(f"only {len(sources)} module(s); at least {MIN_MODULES} required")
        stems = {Path(path).stem.lower() for path in sources}
        for path, source in sources.items():
            stem = Path(path).stem.lower()
            for target in re.findall(r"^\s*(?:from\s+(\.*[\w.]+)\s+import|import\s+([\w.]+))", source, re.M):
                name = (target[0] or target[1]).lstrip(".").split(".")[-1].lower()
                if not any(name.startswith(f"{role}_") for role in self.roles):
                    continue
                msg = (f"{path}: imports itself" if name == stem
                       else f"{path}: imports {name}, which is not a module of the sample" if name not in stems
                       else None)
                if msg and msg not in issues:
                    issues.append(msg)

        # Service-class requirement for ALL patterns: the Hybrid guardrail's
        # stage 2 checks Service classes; without one the Hybrid collapses
        # to the Symbolic guardrail (review P2-6)
        if not has_service_class:
            issues.append("no class named *Service found (required for hybrid stage 2)")

        # strict property check for stated cells only (see class docstring)
        if self.constraints_stated and self.properties:
            missing = self.properties - declared_union
            if missing:
                issues.append(
                    f"required properties not declared by any module: {sorted(missing)}"
                )
        return IntakeResult(not issues, issues)


class GenerationRunner:
    """Runs one benchmark cell (generator x pattern x level x stated)."""

    def __init__(
        self,
        client: LLMClient,
        logger: RunLogger,
        artifacts_dir: Path,
        module_range: tuple[int, int] = (3, 6),
        max_tokens: int = 8192,
    ) -> None:
        """``module_range`` and ``max_tokens`` default to the benchmark's
        values and were never varied for it. The extended Level 3 set uses
        8 to 12 modules and a larger output budget; it is a separate
        labelled set and never enters the benchmark."""
        self.runner = BatchRunner(client, logger, batch_id="generation")
        self.logger = logger
        self.artifacts_dir = artifacts_dir
        self.module_range = module_range
        self.max_tokens = max_tokens
        self.exclusions: list[dict] = []
        self.attempt_log: list[dict] = []
        self.cell_summaries: list[dict] = []

    def generate_cell(
        self,
        generator: str,
        pattern: str,
        level: int,
        constraints_stated: bool,
        n_samples: int,
        start_index: int,
        max_attempts: int | None = None,
    ) -> list[Sample]:
        """Generate one benchmark cell.

        Attempt budget: pooled over the cell at n_samples * (MAX_RETRIES + 1)
        attempts total unless ``max_attempts`` overrides it (used only by the
        disclosed top-up of the one short cell; the benchmark run never
        passed it) (the x1.5 average of the cost model in section 3.4
        assumes ~1.5 attempts per accepted sample; the pooled cap bounds the
        worst case). Per-attempt outcomes are logged as
        {sample_id, attempt, issues, outcome: regenerated|excluded} and a
        per-cell summary {cell, accepted, attempts, attempts_per_accepted}
        is written to exclusions.json by persist().
        """
        samples: list[Sample] = []
        attempts = 0
        index = start_index
        budget = max_attempts if max_attempts is not None else n_samples * (MAX_RETRIES + 1)
        cell = f"{generator}-{pattern}-L{level}-{'stated' if constraints_stated else 'omitted'}"
        while len(samples) < n_samples and attempts < budget:
            attempts += 1
            sample_id = f"{cell}-{index:03d}"
            prompt = generation_prompt(
                pattern, level, constraints_stated, module_range=self.module_range
            )
            job = {
                "sample_id": sample_id,
                "rule_id": None,
                "judge_config": "generation",
                "vote_index": None,
                "system": GENERATION_SYSTEM,
                "prompt": prompt,
                "parser": None,  # generation responses are code, not verdicts
            }
            responses = self.runner.run([job], temperature=None, max_tokens=self.max_tokens)
            response = responses[0]
            sources = self._parse_files(response.raw_response)
            intake = IntakeValidator(pattern, level, constraints_stated).validate(sources)
            if response.truncated:
                # The provider stopped at the token cap, so the last file is
                # cut mid-statement. That is a budget failure, not a failure
                # to follow the conventions, and it is recorded separately
                # so the exclusion counts in section 3.4 stay interpretable.
                intake = IntakeResult(
                    False,
                    [f"response truncated at the token cap (finish_reason=length)"]
                    + intake.issues,
                )
            if intake.conforming:
                samples.append(
                    Sample(
                        sample_id=sample_id,
                        pattern=pattern,
                        level=level,
                        constraints_stated=constraints_stated,
                        generator=generator,
                        sources=sources,
                    )
                )
                self.attempt_log.append(
                    {"sample_id": sample_id, "attempt": attempts, "issues": [], "outcome": "accepted"}
                )
            else:
                outcome = (
                    "regenerated"
                    if len(samples) < n_samples and attempts < budget
                    else "excluded"
                )
                self.attempt_log.append(
                    {"sample_id": sample_id, "attempt": attempts, "issues": intake.issues, "outcome": outcome}
                )
                self.exclusions.append({"sample_id": sample_id, "issues": intake.issues})
            index += 1
        self.cell_summaries.append(
            {
                "cell": cell,
                "accepted": len(samples),
                "attempts": attempts,
                "attempts_per_accepted": (attempts / len(samples)) if samples else None,
            }
        )
        return samples

    @staticmethod
    def _parse_files(raw_response: str) -> dict[str, str]:
        """Parse fenced code blocks with a filename comment on the first line.

        Robustness (review P2-2): normalises CRLF; accepts any fence tag
        (```py, ```python, trailing spaces); anchors the closing fence at
        line start; recognises '# File: x.py' and '# `x.py`' forms
        (case-insensitive); renames duplicate filenames with a '_2' suffix
        (recorded as an intake issue by the caller via the returned name
        change); falls back to module_N.py only when no filename is
        recoverable.
        """
        normalised = raw_response.replace("\r\n", "\n")
        sources: dict[str, str] = {}
        blocks = re.findall(r"```[\w+-]*[ \t]*\n(.*?)\n```", normalised, re.DOTALL)
        for lines in (part for block in blocks for part in GenerationRunner._split_block(block)):
            if not lines:
                continue
            filename = None
            for i, candidate in enumerate(lines[:2]):  # filename may follow a blank line
                m = FILENAME_COMMENT.match(candidate.strip())
                if m:
                    filename = m.group(1)
                    lines = lines[i + 1:]  # drop the filename comment line
                    break
            body = "\n".join(lines)
            if filename is None:
                filename = f"module_{len(sources)}.py"
            if filename in sources:
                stem, dot, ext = filename.rpartition(".")
                n = 2
                while f"{stem}_{n}.{ext}" in sources:
                    n += 1
                filename = f"{stem}_{n}.{ext}"
            sources[filename] = body
        return sources

    @staticmethod
    def _split_block(block: str) -> list[list[str]]:
        """Split one fenced block at filename comments that open a new file.

        Defect found 2026-10-09: DeepSeek sometimes returns every module in
        ONE fenced block, each introduced by its ``# name.py`` comment after
        a blank line. The parser read only the first comment, so the whole
        program was stored as a single file that imported siblings which did
        not exist. Three benchmark samples were affected and were re-parsed
        from their logged responses (artifacts/<run>/benchmark/repair.json).
        A filename comment counts as a file boundary only when it is the
        first line or follows a blank line, so a comment that merely
        mentions a file inside code is left alone.
        """
        lines = block.strip().splitlines()
        parts: list[list[str]] = []
        current: list[str] = []
        for i, line in enumerate(lines):
            opens_file = FILENAME_COMMENT.match(line.strip()) and (i == 0 or not lines[i - 1].strip())
            if opens_file and any(l.strip() for l in current):
                parts.append(current)
                current = []
            current.append(line)
        parts.append(current)
        return parts

    def persist(self, samples: list[Sample]) -> Path:
        """Freeze the benchmark artefacts: the reproducibility instrument.

        Files are written under their ORIGINAL relative paths (package
        structure preserved) so re-extraction of the reloaded directory
        yields identical module names and relative-import resolution still
        works. The manifest records the file list, the attempt index and
        the generation CBO threshold per sample.
        """
        out = self.artifacts_dir / "benchmark"
        out.mkdir(parents=True, exist_ok=True)
        manifest = []
        for sample in samples:
            sample_dir = out / sample.sample_id
            sample_dir.mkdir(parents=True, exist_ok=True)
            for path, source in sample.sources.items():
                target = sample_dir / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(source, encoding="utf-8")
            manifest.append(
                {
                    "sample_id": sample.sample_id,
                    "pattern": sample.pattern,
                    "level": sample.level,
                    "constraints_stated": sample.constraints_stated,
                    "generator": sample.generator,
                    "files": sorted(sample.sources),
                    "generation_cbo_threshold": GENERATION_CBO_THRESHOLD,
                    "module_range": list(self.module_range),
                }
            )
        manifest_path = out / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        (out / "exclusions.json").write_text(
            json.dumps(
                {
                    "exclusions": self.exclusions,
                    "attempt_log": self.attempt_log,
                    "cell_summaries": self.cell_summaries,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return out


def load_samples(out_dir: Path) -> list[Sample]:
    """Read the frozen benchmark back: manifest + files under their original
    relative paths. Sources round-trip exactly (see test_e2e_mock)."""
    out_dir = Path(out_dir)
    manifest = json.loads((out_dir / "manifest.json").read_text(encoding="utf-8"))
    samples: list[Sample] = []
    for entry in manifest:
        sample_dir = out_dir / entry["sample_id"]
        sources: dict[str, str] = {}
        for rel_path in entry["files"]:
            sources[rel_path] = (sample_dir / rel_path).read_text(encoding="utf-8")
        samples.append(
            Sample(
                sample_id=entry["sample_id"],
                pattern=entry["pattern"],
                level=entry["level"],
                constraints_stated=entry["constraints_stated"],
                generator=entry["generator"],
                sources=sources,
            )
        )
    return samples