"""Command canonicalizer, predicate evaluator, VerificationEvidence validator, and Prakriya simulator."""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable, Literal

from pydantic import BaseModel, ConfigDict, Field

from .conflict_resolver import (
    CompiledRuleSet,
    ConflictResolution,
    resolve_matched_rules,
)
from .validator import (
    ActionOp,
    AtomKind,
    AtomSpec,
    HookPoint,
    Phase,
    PredicateExpr,
    RuleKind,
    RuleSpec,
    SecurityTier,
    VerificationContract,
)

_SHELL_METACHAR_PATTERNS = re.compile(r"(;|&&|\|\||\|`|`|\$\(|\r|\n|>>|>|<)")
_ENCODED_CMD_PATTERN = re.compile(r"(?:^|\s)-(?:e|en|enc|enco|encod|encode|encoded|encodedcommand)(?:\s|$)", re.I)


class ParsedArgvFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    os: Literal["windows", "linux", "macos"]
    raw_command: str
    binary: str | None = None
    subcommand: str | None = None
    argv: list[str] = Field(default_factory=list)
    has_shell_metachars: bool = False
    cwd_within_workspace: bool = True


class AstFact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ast_node_type: str
    symbol: str
    enclosing_kind: str | None = None
    enclosing_dispatcher: str | None = None
    rethrown_exceptions: list[str] = Field(default_factory=list)
    file_path: str | None = None


class CommandCanonicalizer:
    """Safely parses run_command inputs into ParsedArgvFact without trusting raw regexes."""

    @staticmethod
    def _has_unquoted_metachars(raw_command: str) -> bool:
        if _ENCODED_CMD_PATTERN.search(raw_command):
            return True
        in_single = False
        in_double = False
        escaped = False
        i = 0
        while i < len(raw_command):
            ch = raw_command[i]
            if escaped:
                escaped = False
                i += 1
                continue
            if ch == "`" and not in_single:
                # PowerShell backtick escape / subexpression hazard
                return True
            if ch == "\\" and not in_single:
                escaped = True
                i += 1
                continue
            if ch == "'" and not in_double:
                in_single = not in_single
                i += 1
                continue
            if ch == '"' and not in_single:
                in_double = not in_double
                i += 1
                continue
            if not in_single and not in_double:
                if _SHELL_METACHAR_PATTERNS.match(raw_command[i:]):
                    return True
            elif in_double and raw_command[i : i + 2] == "$(":
                return True
            i += 1
        return in_single or in_double

    @staticmethod
    def _is_within_workspace(candidate: Path, workspace_root: Path) -> bool:
        try:
            resolved_ws = workspace_root.resolve()
            resolved_target = candidate.resolve()
            return resolved_target == resolved_ws or resolved_ws in resolved_target.parents
        except OSError:
            return False

    @classmethod
    def canonicalize(
        cls,
        raw_command: str,
        os_name: Literal["windows", "linux", "macos"],
        cwd: Path,
        workspace_root: Path,
    ) -> ParsedArgvFact:
        has_meta = cls._has_unquoted_metachars(raw_command)
        argv: list[str] = []
        if not has_meta:
            try:
                argv = shlex.split(raw_command, posix=(os_name != "windows"))
            except ValueError:
                has_meta = True

        binary: str | None = None
        subcommand: str | None = None
        if argv:
            binary = Path(argv[0].strip("\"'")).name.lower()
            for token in argv[1:]:
                if not token.startswith("-"):
                    subcommand = token
                    break

        within_ws = cls._is_within_workspace(cwd, workspace_root)
        if within_ws and argv:
            for idx, token in enumerate(argv):
                if token in {"--dir", "-C", "--cwd"} and idx + 1 < len(argv):
                    dir_arg = Path(argv[idx + 1].strip("\"'"))
                    target_path = dir_arg if dir_arg.is_absolute() else (cwd / dir_arg)
                    if not cls._is_within_workspace(target_path, workspace_root):
                        within_ws = False
                        break

        return ParsedArgvFact(
            os=os_name,
            raw_command=raw_command,
            binary=binary,
            subcommand=subcommand,
            argv=argv,
            has_shell_metachars=has_meta,
            cwd_within_workspace=within_ws,
        )


class EvaluationContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hook_point: HookPoint
    facts: dict[str, Any] = Field(default_factory=dict)
    parsed_argv: ParsedArgvFact | None = None
    changed_files: list[str] = Field(default_factory=list)
    ast_facts: list[AstFact] = Field(default_factory=list)
    active_samjna_tags: set[str] = Field(default_factory=set)
    active_it_markers: set[str] = Field(default_factory=set)


class PredicateEvaluator:
    """Deterministic evaluator for PIASEA PredicateExpr."""

    @staticmethod
    def _match_glob(rel_path: str, pattern: str) -> bool:
        norm_path = rel_path.replace("\\", "/").lstrip("./")
        norm_pat = pattern.replace("\\", "/").lstrip("./")
        if norm_pat.startswith("**/"):
            # PurePosixPath.match handles **/foo, also check direct suffix without leading dirs
            return PurePosixPath(norm_path).match(norm_pat) or PurePosixPath(norm_path).match(norm_pat[3:])
        if norm_pat.endswith("/**"):
            prefix = norm_pat[:-3]
            return norm_path == prefix or norm_path.startswith(prefix + "/")
        return PurePosixPath(norm_path).match(norm_pat)

    @classmethod
    def _eval_atom(cls, atom: AtomSpec, ctx: EvaluationContext) -> bool:
        if atom.kind == AtomKind.CONST_TRUE:
            return True
        if atom.kind == AtomKind.FACT_EQ:
            return atom.field is not None and ctx.facts.get(atom.field) == atom.value
        if atom.kind == AtomKind.FACT_IN:
            return atom.field is not None and ctx.facts.get(atom.field) in (atom.values or [])
        if atom.kind == AtomKind.FACT_GT:
            if atom.field is None or atom.min_value is None:
                return False
            val = ctx.facts.get(atom.field)
            return isinstance(val, (int, float)) and val > atom.min_value
        if atom.kind == AtomKind.SAMJNA_HAS:
            return atom.tag in ctx.active_samjna_tags
        if atom.kind == AtomKind.IT_MARKER_ACTIVE:
            return atom.marker in ctx.active_it_markers
        if atom.kind == AtomKind.PATH_GLOB:
            patterns = atom.patterns or []
            return any(cls._match_glob(path, pat) for path in ctx.changed_files for pat in patterns)
        if atom.kind == AtomKind.PARSED_ARGV:
            if ctx.parsed_argv is None:
                return False
            pa = ctx.parsed_argv
            if atom.os is not None and pa.os != atom.os:
                return False
            if atom.binary is not None and pa.binary != atom.binary.lower():
                return False
            if atom.subcommand_in is not None and pa.subcommand not in atom.subcommand_in:
                return False
            if atom.has_shell_metachars is not None and pa.has_shell_metachars != atom.has_shell_metachars:
                return False
            if atom.cwd_within_workspace is not None and pa.cwd_within_workspace != atom.cwd_within_workspace:
                return False
            return True
        if atom.kind == AtomKind.AST_QUERY:
            for node in ctx.ast_facts:
                if node.ast_node_type != atom.ast_node_type:
                    continue
                if atom.symbol_in is not None and node.symbol not in atom.symbol_in:
                    continue
                if atom.enclosing_kind is not None and node.enclosing_kind != atom.enclosing_kind:
                    continue
                if atom.missing_rethrow_of is not None:
                    if all(ex in node.rethrown_exceptions for ex in atom.missing_rethrow_of):
                        continue
                return True
            return False
        return False

    @classmethod
    def evaluate(cls, expr: PredicateExpr, ctx: EvaluationContext) -> bool:
        if expr.atom is not None:
            return cls._eval_atom(expr.atom, ctx)
        if expr.not_ is not None:
            return not cls.evaluate(expr.not_, ctx)
        if expr.all_of is not None:
            return all(cls.evaluate(sub, ctx) for sub in expr.all_of)
        if expr.any_of is not None:
            return any(cls.evaluate(sub, ctx) for sub in expr.any_of)
        return False


class TestCounts(BaseModel):
    model_config = ConfigDict(extra="forbid")

    discovered: int = Field(ge=0)
    executed: int = Field(ge=0)
    passed: int = Field(ge=0)
    failed: int = Field(ge=0)
    skipped: int = Field(ge=0)


class VerificationEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    execution_id: str
    rules_applied: list[str]
    input_state_hash: str
    output_state_hash: str
    artifact_identity: dict[str, Any]
    changed_files: list[str]
    commands_executed: list[str]
    exit_codes: list[int]
    test_counts: TestCounts
    build_result: Literal["SUCCESS", "FAILED", "SKIPPED"]
    environment_info: dict[str, Any]
    verification_timestamp: datetime


class VerificationEvidenceValidator:
    """Enforces anti-TOCTOU, TTL staleness, and non-zero test execution invariants."""

    @staticmethod
    def validate(
        evidence: VerificationEvidence,
        contract: VerificationContract,
        expected_execution_id: str,
        expected_phase1_hash: str,
        now_utc: datetime | None = None,
    ) -> tuple[bool, str | None]:
        now = now_utc or datetime.now(timezone.utc)
        if evidence.execution_id != expected_execution_id:
            return False, "EXECUTION_ID_MISMATCH"
        if contract.require_clean_post_hash:
            if evidence.input_state_hash != expected_phase1_hash or evidence.output_state_hash != expected_phase1_hash:
                return False, "TOCTOU_HASH_MISMATCH"
        age_seconds = (now - evidence.verification_timestamp).total_seconds()
        if age_seconds < 0 or age_seconds > contract.max_staleness_seconds:
            return False, "EVIDENCE_STALE"
        if evidence.build_result != "SUCCESS":
            return False, f"BUILD_NOT_SUCCESS ({evidence.build_result})"
        if any(code != 0 for code in evidence.exit_codes):
            return False, "NON_ZERO_EXIT_CODE"
        tc = evidence.test_counts
        if tc.executed < contract.min_tests_executed:
            return False, f"MIN_TESTS_NOT_MET (executed={tc.executed} < {contract.min_tests_executed})"
        if tc.failed > 0:
            return False, f"TESTS_FAILED (failed={tc.failed})"
        if contract.forbid_skipped_failures and tc.passed == 0:
            return False, "ZERO_PASSED_TESTS"
        return True, None


class TraceStep(BaseModel):
    model_config = ConfigDict(extra="forbid")

    step_index: int
    phase: Phase
    hook_point: HookPoint
    rule_id: str
    rule_kind: RuleKind
    security_tier: SecurityTier
    conflicts_resolved: list[ConflictResolution] = Field(default_factory=list)
    state_hash_before: str
    state_hash_after: str
    action_outcome: Literal["APPLIED", "DENIED", "ESCALATED", "FAILED", "NOOP"]
    detail: str | None = None


class ItMarkerLedger(BaseModel):
    model_config = ConfigDict(extra="forbid")

    emitted: list[str] = Field(default_factory=list)
    resolved: list[str] = Field(default_factory=list)
    unresolved_at_phase2_entry: list[str] = Field(default_factory=list)
    stripped_at_phase2: list[str] = Field(default_factory=list)


class PrakriyaTrace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    execution_id: str
    iteration_index: int = 1
    status: Literal[
        "PASSED",
        "BLOCKED_DENY",
        "BLOCKED_CONFLICT",
        "ESCALATED_APPROVAL",
        "FAILED_VERIFICATION",
        "HALTED_CYCLE",
    ]
    input_state_hash: str
    output_state_hash: str
    effective_tool_args: dict[str, Any] = Field(default_factory=dict)
    delegated_scopes: list[str] = Field(default_factory=list)
    code_invariants_required: list[str] = Field(default_factory=list)
    rules_applied: list[TraceStep] = Field(default_factory=list)
    it_marker_ledger: ItMarkerLedger = Field(default_factory=ItMarkerLedger)
    verification_evidence: VerificationEvidence | None = None
    failure_reason: str | None = None


def _hash_state(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


class PrakriyaSimulator:
    """Dry-run simulator executing Phase 1 fixpoint and Phase 2 linear Tripadī verification."""

    def __init__(self, compiled: CompiledRuleSet) -> None:
        self.compiled = compiled

    def run_single_iteration(
        self,
        ctx: EvaluationContext,
        phase1_workspace_hash: str = "sha256:clean_ws",
        evidence_provider: Callable[[str, str], VerificationEvidence] | None = None,
        now_utc: datetime | None = None,
        max_phase1_steps: int = 16,
        iteration_index: int = 1,
    ) -> PrakriyaTrace:
        exec_id = str(uuid.uuid4())
        steps: list[TraceStep] = []
        ledger = ItMarkerLedger(emitted=sorted(ctx.active_it_markers))
        tool_args: dict[str, Any] = {}
        delegated_scopes: list[str] = []
        invariants_req: list[str] = []
        step_idx = 0

        def state_snapshot() -> dict[str, Any]:
            return {
                "facts": ctx.facts,
                "samjna": sorted(ctx.active_samjna_tags),
                "it": sorted(ctx.active_it_markers),
                "tool_args": tool_args,
                "delegated": delegated_scopes,
                "invariants": invariants_req,
            }

        input_hash = _hash_state(state_snapshot())

        # 1. Stratified SAMJNA tagging (if hook matches)
        for samjna in self.compiled.samjna_ordered:
            if samjna.hook_point != ctx.hook_point:
                continue
            eff = self.compiled.effective_conditions[samjna.id]
            if PredicateEvaluator.evaluate(eff, ctx):
                h_before = _hash_state(state_snapshot())
                tag = samjna.action.params.get("tag")
                if isinstance(tag, str):
                    ctx.active_samjna_tags.add(tag)
                for m in samjna.it_markers_emitted:
                    ctx.active_it_markers.add(m)
                    if m not in ledger.emitted:
                        ledger.emitted.append(m)
                h_after = _hash_state(state_snapshot())
                step_idx += 1
                steps.append(
                    TraceStep(
                        step_index=step_idx,
                        phase=Phase.PHASE_1_SAPADASAPTADHYAYI,
                        hook_point=ctx.hook_point,
                        rule_id=samjna.id,
                        rule_kind=samjna.kind,
                        security_tier=samjna.security_tier,
                        state_hash_before=h_before,
                        state_hash_after=h_after,
                        action_outcome="APPLIED",
                    )
                )

        # 2. Bounded Phase-1 fixpoint loop for non-SAMJNA rules
        seen_hashes: set[str] = {_hash_state(state_snapshot())}
        fired_non_mutating: set[str] = set()
        non_samjna = [r for r in self.compiled.phase1_rules if r.kind != RuleKind.SAMJNA]

        for _ in range(max_phase1_steps):
            matched: list[RuleSpec] = []
            for rule in non_samjna:
                if rule.hook_point != ctx.hook_point:
                    continue
                eff = self.compiled.effective_conditions[rule.id]
                if PredicateEvaluator.evaluate(eff, ctx):
                    matched.append(rule)

            winners, conflicts, tie_halt = resolve_matched_rules(matched, ctx.hook_point)
            if tie_halt:
                h_now = _hash_state(state_snapshot())
                step_idx += 1
                steps.append(
                    TraceStep(
                        step_index=step_idx,
                        phase=Phase.PHASE_1_SAPADASAPTADHYAYI,
                        hook_point=ctx.hook_point,
                        rule_id="KERNEL_TIE_BREAKER",
                        rule_kind=RuleKind.NIYAMA,
                        security_tier=SecurityTier.NITYA_SECURITY,
                        conflicts_resolved=conflicts,
                        state_hash_before=h_now,
                        state_hash_after=h_now,
                        action_outcome="DENIED",
                        detail="FAIL_CLOSED_CONFLICT",
                    )
                )
                return PrakriyaTrace(
                    execution_id=exec_id,
                    iteration_index=iteration_index,
                    status="BLOCKED_CONFLICT",
                    input_state_hash=input_hash,
                    output_state_hash=h_now,
                    rules_applied=steps,
                    it_marker_ledger=ledger,
                    failure_reason="FAIL_CLOSED_CONFLICT",
                )

            progressed = False
            for win in winners:
                if win.id in fired_non_mutating:
                    continue
                h_before = _hash_state(state_snapshot())
                outcome: Literal["APPLIED", "DENIED", "ESCALATED", "FAILED", "NOOP"] = "APPLIED"

                if win.action.op == ActionOp.DENY_ACTION:
                    step_idx += 1
                    steps.append(
                        TraceStep(
                            step_index=step_idx,
                            phase=Phase.PHASE_1_SAPADASAPTADHYAYI,
                            hook_point=ctx.hook_point,
                            rule_id=win.id,
                            rule_kind=win.kind,
                            security_tier=win.security_tier,
                            conflicts_resolved=conflicts,
                            state_hash_before=h_before,
                            state_hash_after=h_before,
                            action_outcome="DENIED",
                            detail=win.action.params.get("reason"),
                        )
                    )
                    return PrakriyaTrace(
                        execution_id=exec_id,
                        iteration_index=iteration_index,
                        status="BLOCKED_DENY",
                        input_state_hash=input_hash,
                        output_state_hash=h_before,
                        rules_applied=steps,
                        it_marker_ledger=ledger,
                        failure_reason=win.action.params.get("reason", "DENIED"),
                    )

                if win.action.op == ActionOp.REQUIRE_APPROVAL_GATE:
                    step_idx += 1
                    steps.append(
                        TraceStep(
                            step_index=step_idx,
                            phase=Phase.PHASE_1_SAPADASAPTADHYAYI,
                            hook_point=ctx.hook_point,
                            rule_id=win.id,
                            rule_kind=win.kind,
                            security_tier=win.security_tier,
                            conflicts_resolved=conflicts,
                            state_hash_before=h_before,
                            state_hash_after=h_before,
                            action_outcome="ESCALATED",
                            detail=win.action.params.get("reason"),
                        )
                    )
                    return PrakriyaTrace(
                        execution_id=exec_id,
                        iteration_index=iteration_index,
                        status="ESCALATED_APPROVAL",
                        input_state_hash=input_hash,
                        output_state_hash=h_before,
                        rules_applied=steps,
                        it_marker_ledger=ledger,
                        failure_reason=win.action.params.get("reason", "APPROVAL_REQUIRED"),
                    )

                if win.action.op == ActionOp.SET_TOOL_ARG:
                    changed = any(tool_args.get(k) != v for k, v in win.action.params.items())
                    tool_args.update(win.action.params)
                    if not changed:
                        fired_non_mutating.add(win.id)
                        continue
                elif win.action.op == ActionOp.DELEGATE_SCOPE_TO_ACTOR:
                    scope = win.action.params.get("inherit_scope")
                    if isinstance(scope, str) and scope not in delegated_scopes:
                        delegated_scopes.append(scope)
                elif win.action.op == ActionOp.REQUIRE_CODE_INVARIANT:
                    inv = win.action.params.get("wrapper")
                    if isinstance(inv, str) and inv not in invariants_req:
                        invariants_req.append(inv)
                elif win.action.op == ActionOp.ALLOW_TOOL:
                    # Synthetic fact mutation support for cycle tests (if params.set_facts given)
                    set_facts = win.action.params.get("set_facts")
                    if isinstance(set_facts, dict):
                        ctx.facts.update(set_facts)

                for resolved_marker in win.it_markers_resolved:
                    if resolved_marker in ctx.active_it_markers:
                        ctx.active_it_markers.remove(resolved_marker)
                        if resolved_marker not in ledger.resolved:
                            ledger.resolved.append(resolved_marker)

                fired_non_mutating.add(win.id)
                # If params mutate facts dynamically (e.g., cycle test), allow re-firing on hash change
                if isinstance(win.action.params.get("set_facts"), dict):
                    fired_non_mutating.discard(win.id)

                h_after = _hash_state(state_snapshot())
                step_idx += 1
                steps.append(
                    TraceStep(
                        step_index=step_idx,
                        phase=Phase.PHASE_1_SAPADASAPTADHYAYI,
                        hook_point=ctx.hook_point,
                        rule_id=win.id,
                        rule_kind=win.kind,
                        security_tier=win.security_tier,
                        conflicts_resolved=conflicts,
                        state_hash_before=h_before,
                        state_hash_after=h_after,
                        action_outcome=outcome,
                    )
                )

                if h_after != h_before:
                    if h_after in seen_hashes:
                        return PrakriyaTrace(
                            execution_id=exec_id,
                            iteration_index=iteration_index,
                            status="HALTED_CYCLE",
                            input_state_hash=input_hash,
                            output_state_hash=h_after,
                            effective_tool_args=tool_args,
                            delegated_scopes=delegated_scopes,
                            code_invariants_required=invariants_req,
                            rules_applied=steps,
                            it_marker_ledger=ledger,
                            failure_reason="PHASE_1_STATE_CYCLE_DETECTED",
                        )
                    seen_hashes.add(h_after)
                    progressed = True

            if not progressed:
                break

        # 3. Phase 2: Strictly Linear Tripadī Pipeline (runs on PRE_CLAIM_DONE)
        collected_evidence: VerificationEvidence | None = None
        if ctx.hook_point == HookPoint.PRE_CLAIM_DONE:
            ledger.unresolved_at_phase2_entry = sorted(ctx.active_it_markers)
            for p2_rule in self.compiled.phase2_rules:
                if p2_rule.hook_point != HookPoint.PRE_CLAIM_DONE:
                    continue
                eff = self.compiled.effective_conditions[p2_rule.id]
                if not PredicateEvaluator.evaluate(eff, ctx):
                    continue
                h_before = _hash_state(state_snapshot())

                if p2_rule.action.op == ActionOp.ASSERT_ZERO_UNRESOLVED_TAINT:
                    forbidden = set(p2_rule.action.params.get("forbidden_markers", []))
                    leaked = sorted(forbidden & ctx.active_it_markers)
                    if leaked:
                        step_idx += 1
                        steps.append(
                            TraceStep(
                                step_index=step_idx,
                                phase=Phase.PHASE_2_TRIPADI_LINEAR,
                                hook_point=ctx.hook_point,
                                rule_id=p2_rule.id,
                                rule_kind=p2_rule.kind,
                                security_tier=p2_rule.security_tier,
                                state_hash_before=h_before,
                                state_hash_after=h_before,
                                action_outcome="DENIED",
                                detail=f"UNRESOLVED_TAINT: {leaked}",
                            )
                        )
                        return PrakriyaTrace(
                            execution_id=exec_id,
                            iteration_index=iteration_index,
                            status="BLOCKED_DENY",
                            input_state_hash=input_hash,
                            output_state_hash=h_before,
                            rules_applied=steps,
                            it_marker_ledger=ledger,
                            failure_reason=f"UNRESOLVED_TAINT: {leaked}",
                        )

                elif p2_rule.action.op == ActionOp.STRIP_EPHEMERAL_MARKERS:
                    prefix = str(p2_rule.action.params.get("strip_prefix", "it:"))
                    to_strip = sorted(m for m in ctx.active_it_markers if m.startswith(prefix))
                    for m in to_strip:
                        ctx.active_it_markers.remove(m)
                    ledger.stripped_at_phase2.extend(to_strip)

                elif p2_rule.action.op == ActionOp.RUN_VERIFICATION_GATE:
                    assert p2_rule.verification_contract is not None
                    if evidence_provider is None:
                        return PrakriyaTrace(
                            execution_id=exec_id,
                            iteration_index=iteration_index,
                            status="FAILED_VERIFICATION",
                            input_state_hash=input_hash,
                            output_state_hash=h_before,
                            rules_applied=steps,
                            it_marker_ledger=ledger,
                            failure_reason="MISSING_EVIDENCE_PROVIDER",
                        )
                    ev = evidence_provider(exec_id, phase1_workspace_hash)
                    ok, err = VerificationEvidenceValidator.validate(
                        ev,
                        p2_rule.verification_contract,
                        expected_execution_id=exec_id,
                        expected_phase1_hash=phase1_workspace_hash,
                        now_utc=now_utc,
                    )
                    if not ok:
                        step_idx += 1
                        steps.append(
                            TraceStep(
                                step_index=step_idx,
                                phase=Phase.PHASE_2_TRIPADI_LINEAR,
                                hook_point=ctx.hook_point,
                                rule_id=p2_rule.id,
                                rule_kind=p2_rule.kind,
                                security_tier=p2_rule.security_tier,
                                state_hash_before=h_before,
                                state_hash_after=h_before,
                                action_outcome="FAILED",
                                detail=err,
                            )
                        )
                        return PrakriyaTrace(
                            execution_id=exec_id,
                            iteration_index=iteration_index,
                            status="FAILED_VERIFICATION",
                            input_state_hash=input_hash,
                            output_state_hash=h_before,
                            rules_applied=steps,
                            it_marker_ledger=ledger,
                            verification_evidence=ev,
                            failure_reason=err,
                        )
                    collected_evidence = ev

                h_after = _hash_state(state_snapshot())
                step_idx += 1
                steps.append(
                    TraceStep(
                        step_index=step_idx,
                        phase=Phase.PHASE_2_TRIPADI_LINEAR,
                        hook_point=ctx.hook_point,
                        rule_id=p2_rule.id,
                        rule_kind=p2_rule.kind,
                        security_tier=p2_rule.security_tier,
                        state_hash_before=h_before,
                        state_hash_after=h_after,
                        action_outcome="APPLIED",
                    )
                )

        final_hash = _hash_state(state_snapshot())
        return PrakriyaTrace(
            execution_id=exec_id,
            iteration_index=iteration_index,
            status="PASSED",
            input_state_hash=input_hash,
            output_state_hash=final_hash,
            effective_tool_args=tool_args,
            delegated_scopes=delegated_scopes,
            code_invariants_required=invariants_req,
            rules_applied=steps,
            it_marker_ledger=ledger,
            verification_evidence=collected_evidence,
        )

    def run_bounded_outer_loop(
        self,
        ctx_factory: Callable[[int], EvaluationContext],
        evidence_provider: Callable[[str, str], VerificationEvidence] | None = None,
        phase1_workspace_hash: str = "sha256:clean_ws",
        max_iterations: int = 3,
    ) -> list[PrakriyaTrace]:
        """Execute bounded outer loop returning diagnostic traces up to max_iterations."""
        traces: list[PrakriyaTrace] = []
        for idx in range(1, max_iterations + 1):
            trace = self.run_single_iteration(
                ctx=ctx_factory(idx),
                phase1_workspace_hash=phase1_workspace_hash,
                evidence_provider=evidence_provider,
                iteration_index=idx,
            )
            traces.append(trace)
            if trace.status == "PASSED":
                break
        return traces
