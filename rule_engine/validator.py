"""Schema validation and trust-aware YAML loader for PIASEA-RL v0.2.1."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator


class RuleLoadError(Exception):
    """Raised when a YAML rule bundle fails schema or trust-origin validation."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"[{code}] {message}")


class TrustSource(str, Enum):
    KERNEL = "KERNEL"
    USER = "USER"
    WORKSPACE = "WORKSPACE"


class RuleKind(str, Enum):
    ADHIKARA = "ADHIKARA"
    SAMJNA = "SAMJNA"
    VIDHI = "VIDHI"
    NIYAMA = "NIYAMA"
    ATIDESHA = "ATIDESHA"


class RuleRole(str, Enum):
    UTSARGA = "UTSARGA"
    APAVADA = "APAVADA"
    STANDARD = "STANDARD"


class SecurityTier(str, Enum):
    NITYA_SECURITY = "NITYA_SECURITY"
    CAPABILITY_GATE = "CAPABILITY_GATE"
    POLICY_STANDARD = "POLICY_STANDARD"

    @property
    def rank(self) -> int:
        return {
            SecurityTier.POLICY_STANDARD: 1,
            SecurityTier.CAPABILITY_GATE: 2,
            SecurityTier.NITYA_SECURITY: 3,
        }[self]


class Phase(str, Enum):
    PHASE_1_SAPADASAPTADHYAYI = "PHASE_1_SAPADASAPTADHYAYI"
    PHASE_2_TRIPADI_LINEAR = "PHASE_2_TRIPADI_LINEAR"


class HookPoint(str, Enum):
    SCOPE_BINDING = "SCOPE_BINDING"
    PRE_TOOL_DISPATCH = "PRE_TOOL_DISPATCH"
    PRE_EDIT = "PRE_EDIT"
    POST_EDIT = "POST_EDIT"
    PRE_CLAIM_DONE = "PRE_CLAIM_DONE"


class BlockingMode(str, Enum):
    STRICT_BLOCK = "STRICT_BLOCK"
    ADVISORY_COEXIST = "ADVISORY_COEXIST"


class ResourceType(str, Enum):
    SCOPE_ENVELOPE = "SCOPE_ENVELOPE"
    TAG = "TAG"
    TOOL_ARG = "TOOL_ARG"
    TOOL_DECISION = "TOOL_DECISION"
    CODE_AST = "CODE_AST"
    FILE_DIFF = "FILE_DIFF"
    BUILD_GATE = "BUILD_GATE"


class AtomKind(str, Enum):
    CONST_TRUE = "CONST_TRUE"
    FACT_EQ = "FACT_EQ"
    FACT_IN = "FACT_IN"
    FACT_GT = "FACT_GT"
    PATH_GLOB = "PATH_GLOB"
    PARSED_ARGV = "PARSED_ARGV"
    AST_QUERY = "AST_QUERY"
    SAMJNA_HAS = "SAMJNA_HAS"
    IT_MARKER_ACTIVE = "IT_MARKER_ACTIVE"


class ActionOp(str, Enum):
    DEFINE_SCOPE_ENVELOPE = "DEFINE_SCOPE_ENVELOPE"
    ADD_SAMJNA_TAG = "ADD_SAMJNA_TAG"
    ALLOW_TOOL = "ALLOW_TOOL"
    DENY_ACTION = "DENY_ACTION"
    SET_TOOL_ARG = "SET_TOOL_ARG"
    REQUIRE_APPROVAL_GATE = "REQUIRE_APPROVAL_GATE"
    REQUIRE_CODE_INVARIANT = "REQUIRE_CODE_INVARIANT"
    DELEGATE_SCOPE_TO_ACTOR = "DELEGATE_SCOPE_TO_ACTOR"
    ASSERT_ZERO_UNRESOLVED_TAINT = "ASSERT_ZERO_UNRESOLVED_TAINT"
    STRIP_EPHEMERAL_MARKERS = "STRIP_EPHEMERAL_MARKERS"
    RUN_VERIFICATION_GATE = "RUN_VERIFICATION_GATE"


class AtomSpec(BaseModel):
    """Typed atomic predicate node inside the decidable Predicate DSL."""

    model_config = ConfigDict(extra="forbid")

    kind: AtomKind
    field: str | None = None
    value: Any = None
    values: list[Any] | None = None
    min_value: float | None = None
    patterns: list[str] | None = None
    os: Literal["windows", "linux", "macos"] | None = None
    binary: str | None = None
    subcommand_in: list[str] | None = None
    has_shell_metachars: bool | None = None
    cwd_within_workspace: bool | None = None
    ast_node_type: str | None = None
    symbol_in: list[str] | None = None
    enclosing_kind: str | None = None
    missing_rethrow_of: list[str] | None = None
    tag: str | None = None
    marker: str | None = None

    @model_validator(mode="after")
    def _validate_atom_fields(self) -> AtomSpec:
        if self.kind == AtomKind.FACT_EQ and (self.field is None or self.value is None):
            raise ValueError("FACT_EQ requires 'field' and 'value'")
        if self.kind == AtomKind.FACT_IN and (self.field is None or not self.values):
            raise ValueError("FACT_IN requires 'field' and non-empty 'values'")
        if self.kind == AtomKind.FACT_GT and (self.field is None or self.min_value is None):
            raise ValueError("FACT_GT requires 'field' and 'min_value'")
        if self.kind == AtomKind.PATH_GLOB and not self.patterns:
            raise ValueError("PATH_GLOB requires non-empty 'patterns'")
        if self.kind == AtomKind.SAMJNA_HAS and not self.tag:
            raise ValueError("SAMJNA_HAS requires 'tag'")
        if self.kind == AtomKind.IT_MARKER_ACTIVE and not self.marker:
            raise ValueError("IT_MARKER_ACTIVE requires 'marker'")
        if self.kind == AtomKind.AST_QUERY and not self.ast_node_type:
            raise ValueError("AST_QUERY requires 'ast_node_type'")
        return self


class PredicateExpr(BaseModel):
    """Recursive Boolean expression node for PIASEA Predicate DSL."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    all_of: list[PredicateExpr] | None = None
    any_of: list[PredicateExpr] | None = None
    not_: PredicateExpr | None = Field(default=None, alias="not")
    atom: AtomSpec | None = None

    @model_validator(mode="after")
    def _exactly_one_branch(self) -> PredicateExpr:
        branches = [
            self.all_of is not None,
            self.any_of is not None,
            self.not_ is not None,
            self.atom is not None,
        ]
        if sum(branches) != 1:
            raise ValueError("PredicateExpr must specify exactly one of all_of, any_of, not, atom")
        if self.all_of is not None and len(self.all_of) == 0:
            raise ValueError("all_of must be non-empty")
        if self.any_of is not None and len(self.any_of) == 0:
            raise ValueError("any_of must be non-empty")
        return self


PredicateExpr.model_rebuild()


class EffectTarget(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resource_type: ResourceType
    target_attribute: str = Field(pattern=r"^[A-Za-z0-9_.*:-]+$")
    mutates: bool


class CapabilityElevation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    approval_mode: Literal["HUMAN_INTERACTIVE", "SIGNED_ALLOWLIST_TOKEN"]
    justification: str = Field(min_length=10)
    max_scope: Literal["SINGLE_COMMAND", "SINGLE_SESSION"]


class ActionSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    op: ActionOp
    params: dict[str, Any] = Field(default_factory=dict)


class VerificationContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    min_tests_executed: int = Field(ge=1)
    forbid_skipped_failures: Literal[True]
    require_clean_post_hash: Literal[True]
    max_staleness_seconds: int = Field(ge=1, le=3600)
    on_failure: Literal["RETURN_TO_PHASE_1_WITH_DIAGNOSTICS", "HALT_AND_ESCALATE"] = (
        "RETURN_TO_PHASE_1_WITH_DIAGNOSTICS"
    )


class ProvenanceSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rationale: str = Field(min_length=5)
    paninian_inspiration: str | None = None
    # Injected strictly by RuleLoader; ignored/forbidden in raw YAML.
    trust_source: TrustSource | None = None


class RuleSpec(BaseModel):
    """Validated PIASEA-RL v0.2.1 rule definition."""

    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["0.2.1"]
    id: str = Field(pattern=r"^[A-Z][A-Z0-9_-]{2,63}$")
    enabled: bool = True
    kind: RuleKind
    role: RuleRole = RuleRole.STANDARD
    security_tier: SecurityTier
    phase: Phase
    order_index: int | None = Field(default=None, ge=0)
    hook_point: HookPoint
    scope_ref: str = Field(pattern=r"^(GLOBAL|[A-Z][A-Z0-9_-]{2,63})$")
    overrides: list[str] = Field(default_factory=list)
    blocking_mode: BlockingMode = BlockingMode.STRICT_BLOCK
    capability_elevation: CapabilityElevation | None = None
    it_markers_emitted: list[str] = Field(default_factory=list)
    it_markers_resolved: list[str] = Field(default_factory=list)
    effect_target: EffectTarget
    condition: PredicateExpr
    action: ActionSpec
    verification_contract: VerificationContract | None = None
    provenance: ProvenanceSpec

    @model_validator(mode="after")
    def _enforce_cross_field_invariants(self) -> RuleSpec:
        if self.phase == Phase.PHASE_2_TRIPADI_LINEAR and self.order_index is None:
            raise ValueError("PHASE_2_TRIPADI_LINEAR rules must define a non-negative order_index")
        if self.phase == Phase.PHASE_1_SAPADASAPTADHYAYI and self.order_index is not None:
            raise ValueError("PHASE_1_SAPADASAPTADHYAYI rules must not define order_index")

        if self.role == RuleRole.APAVADA and len(self.overrides) == 0:
            raise ValueError("role == APAVADA requires at least one target rule ID in 'overrides'")
        if self.kind in {RuleKind.ADHIKARA, RuleKind.SAMJNA, RuleKind.ATIDESHA} and self.role != RuleRole.STANDARD:
            raise ValueError(f"kind == {self.kind.value} must have role == STANDARD")

        if self.effect_target.mutates and self.blocking_mode != BlockingMode.STRICT_BLOCK:
            raise ValueError("Mutating rules must use blocking_mode == STRICT_BLOCK")

        if self.security_tier == SecurityTier.CAPABILITY_GATE and self.capability_elevation is None:
            raise ValueError("CAPABILITY_GATE rules require capability_elevation")

        if self.action.op == ActionOp.RUN_VERIFICATION_GATE and self.verification_contract is None:
            raise ValueError("RUN_VERIFICATION_GATE requires verification_contract")

        return self


class RuleBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bundle_version: Literal["0.2.1"]
    bundle_metadata: dict[str, Any] = Field(default_factory=dict)
    rules: list[RuleSpec] = Field(min_length=1)


class RuleLoader:
    """Loads PIASEA-RL v0.2.1 YAML rule bundles with strict trust-origin enforcement."""

    def load_dict(self, raw_data: dict[str, Any], trust_source: TrustSource) -> list[RuleSpec]:
        """Validate raw parsed YAML data and inject loader-assigned trust_source."""
        try:
            bundle = RuleBundle.model_validate(raw_data)
        except ValidationError as exc:
            raise RuleLoadError("SCHEMA_VALIDATION_ERROR", str(exc)) from exc

        validated: list[RuleSpec] = []
        for rule in bundle.rules:
            if rule.provenance.trust_source is not None:
                raise RuleLoadError(
                    "TRUST_SPOOFING_ATTEMPT",
                    f"Rule '{rule.id}' must not self-declare provenance.trust_source in YAML.",
                )
            if trust_source == TrustSource.WORKSPACE and rule.security_tier in {
                SecurityTier.NITYA_SECURITY,
                SecurityTier.CAPABILITY_GATE,
            }:
                raise RuleLoadError(
                    "UNTRUSTED_TIER_ESCALATION",
                    f"Untrusted WORKSPACE rule '{rule.id}' cannot declare {rule.security_tier.value}.",
                )
            rule.provenance.trust_source = trust_source
            validated.append(rule)
        return validated

    def load_file(self, path: Path, trust_source: TrustSource) -> list[RuleSpec]:
        """Read a YAML file via yaml.safe_load and validate it."""
        content = path.read_text(encoding="utf-8")
        raw = yaml.safe_load(content)
        if not isinstance(raw, dict):
            raise RuleLoadError("INVALID_YAML_ROOT", f"{path} must parse to a YAML mapping.")
        return self.load_dict(raw, trust_source=trust_source)

    def load_directory(
        self,
        rules_root: Path,
        kernel_subdirs: set[str] | None = None,
    ) -> list[RuleSpec]:
        """Load all *.yaml/*.yml bundles beneath rules_root with directory-bound trust."""
        kernel_dirs = kernel_subdirs or {"paribhasha_rules", "apavada_rules"}
        all_rules: list[RuleSpec] = []
        seen_ids: set[str] = set()
        seen_tripadi_orders: set[int] = set()

        for yaml_path in sorted(rules_root.rglob("*.yaml")):
            # precedence_spec.yaml is a kernel reference manifest, not a rule bundle.
            if yaml_path.parent.name == "precedence_rules":
                continue
            trust = (
                TrustSource.KERNEL
                if yaml_path.parent.name in kernel_dirs
                else TrustSource.USER
            )
            loaded = self.load_file(yaml_path, trust_source=trust)
            for rule in loaded:
                if rule.id in seen_ids:
                    raise RuleLoadError("DUPLICATE_RULE_ID", f"Duplicate rule ID '{rule.id}'.")
                seen_ids.add(rule.id)
                if rule.phase == Phase.PHASE_2_TRIPADI_LINEAR and rule.order_index is not None:
                    if rule.order_index in seen_tripadi_orders:
                        raise RuleLoadError(
                            "DUPLICATE_ORDER_INDEX",
                            f"Duplicate Tripadī order_index {rule.order_index} on '{rule.id}'.",
                        )
                    seen_tripadi_orders.add(rule.order_index)
                all_rules.append(rule)
        return all_rules
