"""Rule compiler, static subsumption/overlap checker, and runtime conflict resolver."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict

from .validator import (
    AtomKind,
    AtomSpec,
    HookPoint,
    Phase,
    PredicateExpr,
    RuleKind,
    RuleRole,
    RuleSpec,
    SecurityTier,
)


class RuleCompileError(Exception):
    """Raised when rule compilation fails static safety, subsumption, or overlap checks."""

    def __init__(self, code: str, message: str, rules: list[str] | None = None) -> None:
        self.code = code
        self.rules = rules or []
        super().__init__(f"[{code}] {message}")


class ConflictResolutionKind(str, Enum):
    SECURITY_TIER_DOMINANCE = "SECURITY_TIER_DOMINANCE"
    APAVADA_SUBSUMES_UTSARGA = "APAVADA_SUBSUMES_UTSARGA"
    DISJOINT_COMMUTATIVE = "DISJOINT_COMMUTATIVE"
    FAIL_CLOSED_HALT = "FAIL_CLOSED_HALT"


class ConflictResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    competing_rule_id: str
    resolution: ConflictResolutionKind
    winner_rule_id: str | None


@dataclass(frozen=True)
class LiteralAtom:
    """Normalized atomic literal used for DNF subsumption and SAT intersection."""

    domain: str
    op: str  # "IN" | "GT" | "GLOB" | "BOOL"
    values: frozenset[Any] = frozenset()
    threshold: float | None = None
    patterns: tuple[str, ...] = ()
    positive: bool = True

    def negated(self) -> LiteralAtom:
        return LiteralAtom(
            domain=self.domain,
            op=self.op,
            values=self.values,
            threshold=self.threshold,
            patterns=self.patterns,
            positive=not self.positive,
        )


Conjunction = tuple[LiteralAtom, ...]
DNF = list[Conjunction]


class PredicateNormalizer:
    """Expands ADHIKARA scope envelopes and normalizes PredicateExpr to DNF."""

    @staticmethod
    def expand_effective_condition(rule: RuleSpec, rules_by_id: dict[str, RuleSpec]) -> PredicateExpr:
        """Conjoin ancestor ADHIKARA scope conditions with rule.condition."""
        chain: list[PredicateExpr] = []
        visited: set[str] = {rule.id}
        curr_ref = rule.scope_ref
        while curr_ref != "GLOBAL":
            if curr_ref in visited:
                raise RuleCompileError("SCOPE_CYCLE", f"Circular scope_ref detected at '{curr_ref}'.")
            if curr_ref not in rules_by_id:
                raise RuleCompileError("UNKNOWN_SCOPE_REF", f"Rule '{rule.id}' references missing scope '{curr_ref}'.")
            scope_rule = rules_by_id[curr_ref]
            if scope_rule.kind != RuleKind.ADHIKARA:
                raise RuleCompileError(
                    "INVALID_SCOPE_TARGET",
                    f"scope_ref '{curr_ref}' on '{rule.id}' must point to an ADHIKARA rule.",
                )
            visited.add(curr_ref)
            chain.append(scope_rule.condition)
            curr_ref = scope_rule.scope_ref

        if not chain:
            return rule.condition
        return PredicateExpr(all_of=[*reversed(chain), rule.condition])

    @classmethod
    def to_dnf(cls, expr: PredicateExpr, positive: bool = True) -> DNF:
        """Convert PredicateExpr into Disjunctive Normal Form over LiteralAtoms."""
        if expr.not_ is not None:
            return cls.to_dnf(expr.not_, positive=not positive)

        if expr.all_of is not None:
            sub_dnfs = [cls.to_dnf(child, positive=positive) for child in expr.all_of]
            return cls._conjoin_all(sub_dnfs) if positive else cls._disjoin_all(sub_dnfs)

        if expr.any_of is not None:
            sub_dnfs = [cls.to_dnf(child, positive=positive) for child in expr.any_of]
            return cls._disjoin_all(sub_dnfs) if positive else cls._conjoin_all(sub_dnfs)

        assert expr.atom is not None
        lits = cls._atom_to_literals(expr.atom)
        if not lits:
            return [()] if positive else []
        if positive:
            return [tuple(lits)]
        return [(lit.negated(),) for lit in lits]

    @staticmethod
    def _atom_to_literals(atom: AtomSpec) -> list[LiteralAtom]:
        if atom.kind == AtomKind.CONST_TRUE:
            return []
        if atom.kind == AtomKind.FACT_EQ:
            return [LiteralAtom(domain=f"fact:{atom.field}", op="IN", values=frozenset([atom.value]))]
        if atom.kind == AtomKind.FACT_IN:
            return [LiteralAtom(domain=f"fact:{atom.field}", op="IN", values=frozenset(atom.values or []))]
        if atom.kind == AtomKind.FACT_GT:
            return [LiteralAtom(domain=f"fact:{atom.field}", op="GT", threshold=atom.min_value)]
        if atom.kind == AtomKind.SAMJNA_HAS:
            return [LiteralAtom(domain=f"samjna:{atom.tag}", op="BOOL")]
        if atom.kind == AtomKind.IT_MARKER_ACTIVE:
            return [LiteralAtom(domain=f"it:{atom.marker}", op="BOOL")]
        if atom.kind == AtomKind.PATH_GLOB:
            return [LiteralAtom(domain="path_glob", op="GLOB", patterns=tuple(sorted(atom.patterns or [])))]
        if atom.kind == AtomKind.PARSED_ARGV:
            lits: list[LiteralAtom] = []
            if atom.os is not None:
                lits.append(LiteralAtom(domain="argv:os", op="IN", values=frozenset([atom.os])))
            if atom.binary is not None:
                lits.append(LiteralAtom(domain="argv:binary", op="IN", values=frozenset([atom.binary.lower()])))
            if atom.subcommand_in is not None:
                lits.append(LiteralAtom(domain="argv:subcommand", op="IN", values=frozenset(atom.subcommand_in)))
            if atom.has_shell_metachars is not None:
                lits.append(
                    LiteralAtom(domain="argv:has_shell_metachars", op="IN", values=frozenset([atom.has_shell_metachars]))
                )
            if atom.cwd_within_workspace is not None:
                lits.append(
                    LiteralAtom(
                        domain="argv:cwd_within_workspace",
                        op="IN",
                        values=frozenset([atom.cwd_within_workspace]),
                    )
                )
            return lits
        if atom.kind == AtomKind.AST_QUERY:
            lits = [LiteralAtom(domain="ast:node_type", op="IN", values=frozenset([atom.ast_node_type]))]
            if atom.symbol_in is not None:
                lits.append(LiteralAtom(domain="ast:symbol", op="IN", values=frozenset(atom.symbol_in)))
            if atom.enclosing_kind is not None:
                lits.append(LiteralAtom(domain="ast:enclosing_kind", op="IN", values=frozenset([atom.enclosing_kind])))
            if atom.missing_rethrow_of is not None:
                lits.append(
                    LiteralAtom(domain="ast:missing_rethrow", op="IN", values=frozenset(atom.missing_rethrow_of))
                )
            return lits
        return []

    @staticmethod
    def _conjoin_all(dnfs: list[DNF]) -> DNF:
        acc: DNF = [()]
        for dnf in dnfs:
            if not dnf:
                return []
            acc = [c1 + c2 for c1 in acc for c2 in dnf]
        return acc

    @staticmethod
    def _disjoin_all(dnfs: list[DNF]) -> DNF:
        out: DNF = []
        for dnf in dnfs:
            out.extend(dnf)
        return out


class SubsumptionChecker:
    """Proves strict proper-subset subsumption (C_sub ⊂ C_sup) over DNF expressions."""

    @staticmethod
    def _literal_entails(lit_a: LiteralAtom, lit_b: LiteralAtom) -> bool:
        if lit_a.domain != lit_b.domain or lit_a.op != lit_b.op:
            return False
        if lit_a.op == "BOOL":
            return lit_a.positive == lit_b.positive
        if lit_a.op == "IN":
            if lit_a.positive and lit_b.positive:
                return lit_a.values.issubset(lit_b.values)
            if (not lit_a.positive) and (not lit_b.positive):
                return lit_b.values.issubset(lit_a.values)
            if lit_a.positive and (not lit_b.positive):
                return lit_a.values.isdisjoint(lit_b.values)
            return False
        if lit_a.op == "GT":
            assert lit_a.threshold is not None and lit_b.threshold is not None
            if lit_a.positive and lit_b.positive:
                return lit_a.threshold >= lit_b.threshold
            if (not lit_a.positive) and (not lit_b.positive):
                return lit_a.threshold <= lit_b.threshold
            return False
        if lit_a.op == "GLOB":
            if lit_a.positive and lit_b.positive:
                return set(lit_a.patterns).issubset(set(lit_b.patterns))
            return False
        return False

    @classmethod
    def _conjunction_entails(cls, conj_a: Conjunction, conj_b: Conjunction) -> bool:
        if not conj_b:
            return True
        return all(any(cls._literal_entails(la, lb) for la in conj_a) for lb in conj_b)

    @classmethod
    def is_subset(cls, dnf_sub: DNF, dnf_sup: DNF) -> bool:
        if not dnf_sub:
            return True
        return all(any(cls._conjunction_entails(ca, cb) for cb in dnf_sup) for ca in dnf_sub)

    @classmethod
    def is_strict_subset(cls, dnf_sub: DNF, dnf_sup: DNF) -> tuple[bool, str]:
        """Return (True, reason) iff dnf_sub ⊂ dnf_sup strictly."""
        if not cls.is_subset(dnf_sub, dnf_sup):
            return False, "sub-condition is not entailed by super-condition (not a subset)."
        if cls.is_subset(dnf_sup, dnf_sub):
            return False, "sub-condition and super-condition are equivalent (not a strict proper subset)."
        return True, "proven strict proper subset"


class ConflictDetector:
    """Detects UNSAT vs SAT rule intersections and static overlap ambiguities."""

    @staticmethod
    def _are_literals_contradictory(la: LiteralAtom, lb: LiteralAtom) -> bool:
        if la.domain != lb.domain or la.op != lb.op:
            return False
        if la.op == "BOOL":
            return la.positive != lb.positive
        if la.op == "IN":
            if la.positive and lb.positive:
                return la.values.isdisjoint(lb.values)
            if la.positive and not lb.positive:
                return la.values.issubset(lb.values)
            if not la.positive and lb.positive:
                return lb.values.issubset(la.values)
            return False
        if la.op == "GT":
            assert la.threshold is not None and lb.threshold is not None
            if la.positive and not lb.positive:
                return la.threshold >= lb.threshold
            if not la.positive and lb.positive:
                return lb.threshold >= la.threshold
            return False
        return False

    @classmethod
    def is_conjunction_unsat(cls, conj: Conjunction) -> bool:
        for i, la in enumerate(conj):
            for lb in conj[i + 1 :]:
                if cls._are_literals_contradictory(la, lb):
                    return True
        return False

    @classmethod
    def dnf_overlap_satisfiable(cls, dnf_a: DNF, dnf_b: DNF) -> bool:
        """Return True unless every pairwise conjunction intersection is provably UNSAT."""
        for ca in dnf_a:
            for cb in dnf_b:
                if not cls.is_conjunction_unsat(ca + cb):
                    return True
        return False


@dataclass
class CompiledRuleSet:
    """Compiled and statically verified PIASEA-RL v0.2.1 rule bundle."""

    rules_by_id: dict[str, RuleSpec]
    samjna_ordered: list[RuleSpec]
    phase1_rules: list[RuleSpec]
    phase2_rules: list[RuleSpec]
    effective_conditions: dict[str, PredicateExpr] = field(default_factory=dict)
    effective_dnfs: dict[str, DNF] = field(default_factory=dict)


class RuleCompiler:
    """Compiles rules, checks trust/tier monotonicity, SAMJNA DAG, subsumption, and overlaps."""

    def compile(self, rules: list[RuleSpec]) -> CompiledRuleSet:
        rules_by_id = {r.id: r for r in rules if r.enabled}
        effective_conds: dict[str, PredicateExpr] = {}
        effective_dnfs: dict[str, DNF] = {}

        for rule in rules_by_id.values():
            eff = PredicateNormalizer.expand_effective_condition(rule, rules_by_id)
            effective_conds[rule.id] = eff
            effective_dnfs[rule.id] = PredicateNormalizer.to_dnf(eff)

        samjna_ordered = self._stratify_samjna(list(rules_by_id.values()))
        self._verify_overrides(rules_by_id, effective_dnfs)
        self._verify_no_ambiguous_overlaps(list(rules_by_id.values()), effective_dnfs)

        phase1 = [
            r
            for r in rules_by_id.values()
            if r.phase == Phase.PHASE_1_SAPADASAPTADHYAYI and r.kind != RuleKind.ADHIKARA
        ]
        phase2 = sorted(
            [r for r in rules_by_id.values() if r.phase == Phase.PHASE_2_TRIPADI_LINEAR],
            key=lambda r: r.order_index or 0,
        )
        return CompiledRuleSet(
            rules_by_id=rules_by_id,
            samjna_ordered=samjna_ordered,
            phase1_rules=phase1,
            phase2_rules=phase2,
            effective_conditions=effective_conds,
            effective_dnfs=effective_dnfs,
        )

    @staticmethod
    def _extract_samjna_deps(expr: PredicateExpr) -> set[str]:
        deps: set[str] = set()
        if expr.atom and expr.atom.kind == AtomKind.SAMJNA_HAS and expr.atom.tag:
            deps.add(expr.atom.tag)
        if expr.not_:
            deps |= RuleCompiler._extract_samjna_deps(expr.not_)
        for branch in (expr.all_of or []) + (expr.any_of or []):
            deps |= RuleCompiler._extract_samjna_deps(branch)
        return deps

    @classmethod
    def _stratify_samjna(cls, rules: list[RuleSpec]) -> list[RuleSpec]:
        samjnas = [r for r in rules if r.kind == RuleKind.SAMJNA]
        tag_to_rule: dict[str, RuleSpec] = {}
        for r in samjnas:
            tag = r.action.params.get("tag")
            if isinstance(tag, str):
                tag_to_rule[tag] = r

        visiting: set[str] = set()
        visited: set[str] = set()
        ordered: list[RuleSpec] = []

        def dfs(rule: RuleSpec) -> None:
            if rule.id in visited:
                return
            if rule.id in visiting:
                raise RuleCompileError(
                    "SAMJNA_STRATIFICATION_CYCLE",
                    f"Cyclic SAMJNA dependency detected involving '{rule.id}'.",
                    rules=[rule.id],
                )
            visiting.add(rule.id)
            for dep_tag in cls._extract_samjna_deps(rule.condition):
                if dep_tag in tag_to_rule:
                    dfs(tag_to_rule[dep_tag])
            visiting.remove(rule.id)
            visited.add(rule.id)
            ordered.append(rule)

        for r in samjnas:
            dfs(r)
        return ordered

    @staticmethod
    def _verify_overrides(rules_by_id: dict[str, RuleSpec], effective_dnfs: dict[str, DNF]) -> None:
        for rule in rules_by_id.values():
            if rule.role != RuleRole.APAVADA:
                continue
            for target_id in rule.overrides:
                if target_id not in rules_by_id:
                    raise RuleCompileError(
                        "INVALID_OVERRIDE_TARGET",
                        f"APAVADA '{rule.id}' overrides unknown rule '{target_id}'.",
                        rules=[rule.id, target_id],
                    )
                target = rules_by_id[target_id]
                if target.role != RuleRole.UTSARGA:
                    raise RuleCompileError(
                        "INVALID_OVERRIDE_TARGET",
                        f"APAVADA '{rule.id}' can only override UTSARGA rules, not '{target.role.value}'.",
                        rules=[rule.id, target_id],
                    )
                if target.security_tier.rank > rule.security_tier.rank:
                    raise RuleCompileError(
                        "SECURITY_MONOTONICITY_VIOLATION",
                        f"Rule '{rule.id}' ({rule.security_tier.value}) cannot override higher-tier '{target_id}' ({target.security_tier.value}).",
                        rules=[rule.id, target_id],
                    )
                ok, reason = SubsumptionChecker.is_strict_subset(
                    effective_dnfs[rule.id],
                    effective_dnfs[target_id],
                )
                if not ok:
                    raise RuleCompileError(
                        "SUBSUMPTION_FAILED",
                        f"APAVADA '{rule.id}' failed strict-subset check against '{target_id}': {reason}",
                        rules=[rule.id, target_id],
                    )

    @staticmethod
    def _verify_no_ambiguous_overlaps(rules: list[RuleSpec], effective_dnfs: dict[str, DNF]) -> None:
        active = [r for r in rules if r.phase == Phase.PHASE_1_SAPADASAPTADHYAYI and r.kind != RuleKind.ADHIKARA]
        for i, r1 in enumerate(active):
            for r2 in active[i + 1 :]:
                if r1.hook_point != r2.hook_point or r1.security_tier != r2.security_tier:
                    continue
                if r1.effect_target.target_attribute != r2.effect_target.target_attribute:
                    continue
                if not (r1.effect_target.mutates or r2.effect_target.mutates):
                    continue
                if r2.id in r1.overrides or r1.id in r2.overrides:
                    continue
                if ConflictDetector.dnf_overlap_satisfiable(effective_dnfs[r1.id], effective_dnfs[r2.id]):
                    raise RuleCompileError(
                        "STATIC_OVERLAP_AMBIGUITY",
                        f"Ambiguous overlap on '{r1.effect_target.target_attribute}' between '{r1.id}' and '{r2.id}'.",
                        rules=[r1.id, r2.id],
                    )


def resolve_matched_rules(
    matched_rules: list[RuleSpec],
    hook_point: HookPoint,
) -> tuple[list[RuleSpec], list[ConflictResolution], bool]:
    """
    Deterministically resolve matched rules for a single hook_point.
    Returns (winners, conflict_logs, fail_closed_halt).
    """
    candidates = [r for r in matched_rules if r.hook_point == hook_point]
    if not candidates:
        return [], [], False

    conflicts: list[ConflictResolution] = []

    # 1. NITYA_SECURITY DENY preemption across all attributes
    nitya_denies = [
        r for r in candidates if r.security_tier == SecurityTier.NITYA_SECURITY and r.action.op.value == "DENY_ACTION"
    ]
    if nitya_denies:
        top = nitya_denies[0]
        for other in candidates:
            if other.id != top.id:
                conflicts.append(
                    ConflictResolution(
                        competing_rule_id=other.id,
                        resolution=ConflictResolutionKind.SECURITY_TIER_DOMINANCE,
                        winner_rule_id=top.id,
                    )
                )
        return [top], conflicts, False

    # 2. Group by fine-grained target_attribute (disjoint attributes are commutative)
    by_attr: dict[str, list[RuleSpec]] = {}
    for r in candidates:
        by_attr.setdefault(r.effect_target.target_attribute, []).append(r)

    winners: list[RuleSpec] = []
    attrs = sorted(by_attr.keys())
    if len(attrs) > 1:
        for attr in attrs[1:]:
            conflicts.append(
                ConflictResolution(
                    competing_rule_id=by_attr[attr][0].id,
                    resolution=ConflictResolutionKind.DISJOINT_COMMUTATIVE,
                    winner_rule_id=by_attr[attrs[0]][0].id,
                )
            )

    for attr in attrs:
        group = by_attr[attr]
        max_rank = max(r.security_tier.rank for r in group)
        top_tier = [r for r in group if r.security_tier.rank == max_rank]
        for dropped in group:
            if dropped not in top_tier:
                conflicts.append(
                    ConflictResolution(
                        competing_rule_id=dropped.id,
                        resolution=ConflictResolutionKind.SECURITY_TIER_DOMINANCE,
                        winner_rule_id=top_tier[0].id,
                    )
                )

        # Intra-tier APAVADA > UTSARGA blocking (also across lower-tier UTSARGAs if overridden)
        blocked_ids: set[str] = set()
        for r in group:
            if r.role == RuleRole.APAVADA:
                for target_id in r.overrides:
                    blocked_ids.add(target_id)
                    if any(g.id == target_id for g in group):
                        conflicts.append(
                            ConflictResolution(
                                competing_rule_id=target_id,
                                resolution=ConflictResolutionKind.APAVADA_SUBSUMES_UTSARGA,
                                winner_rule_id=r.id,
                            )
                        )

        remaining = [r for r in top_tier if r.id not in blocked_ids]
        # Also handle CAPABILITY_GATE APAVADA overriding lower-tier UTSARGA on same attr
        if not remaining:
            remaining = top_tier

        mutators = [r for r in remaining if r.effect_target.mutates]
        if len(mutators) > 1:
            conflicts.append(
                ConflictResolution(
                    competing_rule_id=mutators[1].id,
                    resolution=ConflictResolutionKind.FAIL_CLOSED_HALT,
                    winner_rule_id=None,
                )
            )
            return [], conflicts, True
        winners.extend(remaining)

    return winners, conflicts, False
