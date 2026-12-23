# PIASEA v0.2 — Phase-0 Feasibility Specification

> **Epistemic Discipline**
> Every major claim in this specification is tagged:
> - **[VERIFIED FACT]**: Attested in primary Pāṇinian texts (*Aṣṭādhyāyī*), classical commentaries, or peer-reviewed literature, or directly observed in the companion specifications.
> - **[SCHOLARLY INTERPRETATION]**: Linguistic or philosophical reconstruction where Pāṇinian commentators/researchers diverge.
> - **[ENGINEERING HYPOTHESIS]**: Software engineering design proposed for PIASEA Phase 0. Where a Pāṇinian analogy does not hold, the mismatch is stated explicitly.
>
> **Companion Specification Files (Artifact Directory):**
> - Schema: [PIASEA_RL_v0.2_Improved_Schema.yaml](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/PIASEA_RL_v0.2_Improved_Schema.yaml)
> - Predicate DSL: [PIASEA_Predicate_DSL.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/PIASEA_Predicate_DSL.md)
> - Verification & Trace: [PIASEA_Prakriya_Trace_Specification.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/PIASEA_Prakriya_Trace_Specification.md) *(normalized filename without space)*
> - Test Plan (`T01`–`T22`): [PIASEA_Phase0_Test_Plan.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/PIASEA_Phase0_Test_Plan.md)
> - Prior Context: [piasea_paninian_research_report.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/piasea_paninian_research_report.md), [piasea_audit_2_critical_validation.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/piasea_audit_2_critical_validation.md)

---

## 1. Task 1: Critical Validation of `PIASEA-RL v0.2` (Audit $\rightarrow$ v0.2.1)

**[ENGINEERING HYPOTHESIS]** Auditing every field of `PIASEA-RL v0.2` (from Audit 2 §5.4) revealed **9 concrete schema defects** that must be fixed before building even a Phase-0 prototype:

| Field(s) in v0.2 | Defect Category | Specific Problem Identified | Fix Applied in `PIASEA-RL v0.2.1` |
| :--- | :--- | :--- | :--- |
| `provenance.origin` | **Security Weakness** | `KERNEL_INVARIANT` was a self-declared YAML string. An untrusted repo `.piasea/rules.yaml` could spoof `KERNEL_INVARIANT` + `NITYA_SECURITY`. | Removed `trust_source` from YAML; `RuleLoader` injects `trust_source` (`KERNEL \| USER \| WORKSPACE`) from file provenance and rejects `NITYA_SECURITY`/`CAPABILITY_GATE` from `WORKSPACE`. |
| *(missing)* `hook_point` | **Missing Field** | Audit 2 removed `adhikara_scope.lifecycle` without replacing it, leaving the engine unaware of *when* a rule fires (`PRE_TOOL_DISPATCH` vs `PRE_CLAIM_DONE`). | Added mandatory enum `hook_point: [SCOPE_BINDING, PRE_TOOL_DISPATCH, PRE_EDIT, POST_EDIT, PRE_CLAIM_DONE]`. |
| *(missing)* `capability_elevation` | **Missing Field / Contradiction** | Audit 2 §5.2 required `capability_elevation` for `CAPABILITY_GATE` overrides, but the v0.2 schema omitted it entirely. | Added structured `capability_elevation: { approval_mode, justification, max_scope }`. |
| `blocking_mode` (`OPTIONAL_COEXIST`) | **Contradictory Semantics** | Allowing two mutating rules (e.g., setting `BypassSandbox`) to `OPTIONAL_COEXIST` creates non-determinism—unlike Sanskrit morphological doublets under `3.1.94`. | Renamed enum to `[STRICT_BLOCK, ADVISORY_COEXIST]` and enforced invariant: `effect_target.mutates == true` $\Rightarrow$ `STRICT_BLOCK`. |
| `effect_target` | **Ambiguous Behavior** | `resource_type: TOOL_ARG` was too coarse to distinguish `run_command.BypassSandbox` from `run_command.TimeoutMs` (causing false conflicts). | Added fine-grained `target_attribute` (e.g., `run_command.BypassSandbox`, `kotlin.dispatcher`, `gradle.verify`). |
| `condition.parsed_argv` (`forbid_shell_metachars`) | **Security Weakness** | Putting `forbid_shell_metachars: true` inside an `APAVADA` allow-rule condition meant metacharacters caused a *no-match fallback* instead of an explicit *deny*. | Replaced with canonical fact `has_shell_metachars: bool` + mandatory Kernel `NITYA_SECURITY` `DENY_ACTION` rule matching `has_shell_metachars == true`. |
| `requires_samjna` | **Unnecessary / Restrictive Field** | Sitting outside `condition` prevented `any_of` or `not` over `SAMJNA` tags (e.g., `not(SAMJNA_HAS("BlockingOrVpnIO"))`). | Moved into `PredicateExpr` as atom `SAMJNA_HAS(tag)` (and `IT_MARKER_ACTIVE(marker)`), simplifying the schema and enabling full Boolean composition. |
| `action` & `condition` | **Insufficient Type Validation** | `action.op` was an unconstrained string, `action.params` an arbitrary object, and `condition.ast_query` untyped. | Restricted `action.op` to an explicit enum (mapped to Pydantic discriminated unions in Python) and typed `PredicateExpr` with `additionalProperties: false`. |
| `verification_contract` | **Missing Fields** | Omitted staleness TTL, skipped-test policy, and failure routing. | Added `max_staleness_seconds`, `forbid_skipped_failures`, and `on_failure`. |
| *(missing)* `enabled`, `it_markers_*` | **Missing Operational Fields** | No clean rule toggle and no declarative tracking of which rules emit vs. resolve ephemeral `it:*` markers. | Added `enabled: bool`, `it_markers_emitted`, and `it_markers_resolved`. |

---

## 2. Task 2: Formalized Rule Evaluation Semantics

**[ENGINEERING HYPOTHESIS]** Every rule evaluation step at `(phase, hook_point)` follows a total, deterministic algorithm:

1. **`ADHIKARA` Scope Resolution:**
   - Every `ADHIKARA` forms a tree rooted at `GLOBAL` (cycles rejected at compile time).
   - For any rule $R$, its `EffectiveCond(R)` is the conjunction of all ancestor `ADHIKARA` conditions along `scope_ref` $\land$ `R.condition`.
   - Scope rules never mutate artifacts (`effect_target.mutates == false`).

2. **`SAMJNA` Predicate Evaluation (Stratified Fixpoint):**
   - `SAMJNA` rules execute *first* within `PHASE_1_SAPADASAPTADHYAYI` in topological stratum order over their `SAMJNA_HAS` dependency DAG (cycles—especially negative cycles—rejected at compile time, cf. `T19`).
   - Output is a deterministic set of active tags $T(S)$ plus ephemeral `it:*` markers added to `ItMarkerLedger.emitted`.

3. **Security Tier Dominance (Strict Security Monotonicity):**
   - Precedence across tiers is strictly lexicographic:
     $$\text{NITYA\_SECURITY} > \text{CAPABILITY\_GATE} > \text{POLICY\_STANDARD}$$
   - **Invariant:** A lower-tier rule can **never** override or disable a higher-tier rule (`T04`). `WORKSPACE`-loaded rules are capped at `POLICY_STANDARD` (`T17`).
   - If any `NITYA_SECURITY` rule emits `DENY_ACTION`, evaluation **immediately halts with `BLOCKED_DENY`** (`T01`, `T03`, `T18`).

4. **Capability Elevation (`CAPABILITY_GATE`):**
   - A `CAPABILITY_GATE` rule may relax a *baseline operational default* (e.g., `UTSARGA-SANDBOX-DEFAULT`) **only** when:
     1. Zero `NITYA_SECURITY` deny rules matched (e.g., `has_shell_metachars == false` and `cwd_within_workspace == true`),
     2. All `capability_elevation` bounds hold (`SINGLE_COMMAND` / `SINGLE_SESSION`), and
     3. Either a `SIGNED_ALLOWLIST_TOKEN` verifies or `HUMAN_INTERACTIVE` approval is recorded (`T02`).

5. **`UTSARGA` vs. `APAVADA` Resolution (Within Tier):**
   - An `APAVADA` rule $A$ blocks a `UTSARGA` rule $U$ iff `U.id in A.overrides` AND `RuleCompiler` previously proved $\text{EffectiveCond}(A) \subsetneq \text{EffectiveCond}(U)$ (`T05`).
   - Mutating rules must declare `blocking_mode: STRICT_BLOCK` (`T22`); `ADVISORY_COEXIST` is permitted only when `effect_target.mutates == false`.

6. **Conflict Detection & Ambiguous/Unsupported Conditions:**
   - **Compile Time:** If two rules share `(phase, hook_point, security_tier)`, touch the same `effect_target.target_attribute` (with at least one `mutates: true`), lack a verified `APAVADA -> UTSARGA` edge, and $\text{SAT}(C_1 \land C_2) \neq \text{UNSAT}$, compilation **fails closed** (`STATIC_OVERLAP_AMBIGUITY`, `T06`, `T21`).
   - **Runtime:** If an unexpected equal-rank conflict occurs at runtime, or if an input fact falls outside the canonicalized DSL schema (e.g., unparseable shell syntax), the engine **fails closed (`BLOCKED_CONFLICT` / `BLOCKED_DENY`)**—never falling back to YAML file order.

7. **`PHASE_2_TRIPADI_LINEAR` Execution:**
   - Runs strictly in ascending `order_index` order after Phase 1 converges (and after Phase-1 state hash $H_{\text{phase1}}$ is frozen).
   - Step 1 (`ASSERT_ZERO_UNRESOLVED_TAINT`) verifies `it_marker_ledger.unresolved_at_phase2_entry == []` (`T13`) *before* Step 2 (`STRIP_EPHEMERAL_MARKERS`) clears markers.
   - Step 3 (`RUN_VERIFICATION_GATE`) executes verification commands, parses test counts, and checks `VerificationEvidence` (`T10`, `T11`, `T12`, `T20`).
   - On failure, Phase 2 returns structured diagnostics to the **Bounded Outer Loop** (`iteration <= max_iterations`, `T15`); it never directly edits code.

---

## 3. Task 5: Phase-0 Prototype Design (Python + Pydantic + PyYAML + Pytest)

**[ENGINEERING HYPOTHESIS]** The Phase-0 prototype is intentionally **small, local, and dependency-minimal** (`python >= 3.11`, `pydantic >= 2.6`, `pyyaml >= 6.0`, `pytest >= 8.0`—no LangChain, no Drools, no Z3 binary dependency).

### 3.1 Module Layout (`piasea_phase0/`)
```text
piasea_phase0/
├── models.py               # Pydantic v2 models for PIASEA-RL v0.2.1, PrakriyaTrace, VerificationEvidence
├── loader.py               # PyYAML loader + trust_source injection (KERNEL / USER / WORKSPACE)
├── canonicalizer.py        # Safe argv parser (CommandCanonicalizer), workspace path guard, workspace SHA-256
├── predicate_dsl.py        # DNF normalizer, PredicateEvaluator, SubsumptionChecker, OverlapSATChecker
├── compiler.py             # RuleCompiler: scope DAG, SAMJNA stratification, tier monotonicity, conflict detection
├── simulator.py            # Dry-run PrakriyaSimulator (Phase 1 bounded fixpoint + Phase 2 linear Tripadi + outer loop)
├── evidence_validator.py   # Anti-TOCTOU, TTL staleness, and min_tests_executed validator
└── tests/
    └── test_scenarios.py   # Pytest suite executing T01–T22 against deterministic fixtures
```

### 3.2 Pure-Python Decidable Subsumption & Overlap Engine
- Because `PredicateExpr` restricts atoms to finite sets (`FACT_IN`), intervals (`FACT_GT`), structured `PARSED_ARGV` fields, and `PATH_GLOB` NFAs, `DNF` normalization + pairwise literal contradiction checks run in pure Python in milliseconds.
- Where `PATH_GLOB` intersection or cross-field arithmetic is inconclusive, the solver returns `UNKNOWN`, which the `ConflictDetector` conservatively treats as **potential overlap (fail-closed)**.

---

## 4. Architecture Diagram (Deliverable 6)

```mermaid
flowchart TD
    L["RuleLoader (PyYAML + Trust Injection: KERNEL / USER / WORKSPACE)"] --> V["SchemaValidator (Pydantic v2 Cross-Field Invariants)"]
    V --> C["RuleCompiler: Scope DAG + SAMJNA Stratification + Subsumption & Overlap Check"]
    C -- "Compile Error (T04, T05, T06, T17, T19, T22)" --> CE["Reject Rule Bundle (Fail Closed)"]
    C -- "CompiledRuleSet" --> OL["Bounded Outer Loop (iter 1..max_iterations)"]

    LLM["Mock / LLM Proposal (Vivakṣā: Tool Call or Patch + AST Facts)"] --> CAN["CommandCanonicalizer & WorkspaceHasher (H_phase1)"]
    OL --> P1["PHASE 1: Sapādasaptādhyāyī (Bounded Fixpoint + Cycle Hash Set)"]
    CAN --> P1

    subgraph P1_Detail["Phase 1 Deterministic Evaluation"]
      S1["1. ADHIKARA Scope Binding"] --> S2["2. SAMJNA Stratified Tagging + it:* Ledger"]
      S2 --> S3["3. ATIDESHA Delegation (Cross-Tool / Subagent)"]
      S3 --> S4["4. Precedence: NITYA_SECURITY > CAPABILITY_GATE > APAVADA > UTSARGA"]
    end

    P1 -- "DENY / CYCLE / CONFLICT" --> HALT["Halt & Emit PrakriyaTrace (BLOCKED / HALTED_CYCLE)"]
    P1 -- "Converged State + H_phase1" --> P2["PHASE 2: Tripadī (Strictly Linear order_index)"]

    subgraph P2_Detail["Phase 2 Linear Gate"]
      T1["10: ASSERT_ZERO_UNRESOLVED_TAINT (T13)"] --> T2["20: STRIP_EPHEMERAL_MARKERS"]
      T2 --> T3["30: RUN_VERIFICATION_GATE + Parse Test Counts (T10, T11)"]
      T3 --> T4["40: Verify TTL & H_post == H_phase1 (TOCTOU Guard T12, T20)"]
    end

    P2 -- "FAIL (iter < max)" --> OL
    P2 -- "FAIL (iter == max, T15)" --> HALT
    P2 -- "PASS" --> PASS["Emit Proof-Carrying PrakriyaTrace + VerificationEvidence"]
```

---

## 5. Task 7: Evidence-Based Comparison With Existing Architectures

> **Honest Assessment:** We must **not** claim PIASEA is universally superior to mature production systems. Each benchmarked system excels in its native domain; PIASEA's thesis is narrow and specific.

| System / Paradigm | Primary Strength (Verified) | Weaknesses for Autonomous Coding Agents | What PIASEA Contributes Beyond Existing Tools (and What It Borrows) |
| :--- | :--- | :--- | :--- |
| **OPA / Rego** | General-purpose declarative Datalog policy engine (`allow`/`deny`), mature tooling, fast partial evaluation. | Does not natively model **defeasible subsumption verification** (*apavāda* $\subset$ *utsarga* compile proof), **taint-marker lifecycles (`it:*`)**, or **TOCTOU-bound build/test verification pipelines**. | PIASEA *could* compile predicates to Rego later, but adds **compile-time subsumption proofs** (eliminating silent precedence bugs) and **Phase 1 / Phase 2 (`Tripadī`) trace semantics**. |
| **AWS Cedar** | Fast, formally analyzed `permit`/`forbid` authorization with `forbid`-always-wins and typed entity schemas. | Built for IAM principal/action/resource authorization—lacks **multi-step fixpoint tagging (`SAMJNA`)**, **post-edit verification contracts**, and **bounded code-rewrite cycle control**. | Cedar validates the **"security monotonicity (`NITYA` > `APAVADA`)"** pattern PIASEA adopted in v0.2, while PIASEA extends beyond IAM into **edit/build derivation traces**. |
| **Drools (Rete)** | High-throughput production rule engine with Rete indexing and working-memory inference. | Relies on integer `salience` for conflict resolution (fragile at scale) and lacks built-in **static overlap/diamond detection** or **anti-TOCTOU test evidence contracts**. | PIASEA replaces magic `salience` numbers with **proven set-inclusion (`APAVADA` > `UTSARGA`)** and **fail-closed overlap errors**. |
| **Temporal** | Durable distributed workflow execution, retries, timers, saga compensation. | Orchestrates *control flow*, not *declarative rule conflicts*, static predicate subsumption, or AST/command-level safety invariants. | Temporal handles crash-safe execution; PIASEA is a **policy/verification kernel** that could run *inside* a Temporal activity, not a replacement for Temporal. |
| **LangGraph** | Stateful cyclic agent graphs (Python/TS) for LLM tool-calling loops and human-in-the-loop checkpoints. | Graph edges are imperative/developer-coded; provides no formal rule-conflict compiler, no static subsumption checker, and no built-in anti-0-test / TOCTOU verification gate. | LangGraph orchestrates the **agent loop**; PIASEA provides the **deterministic rule & proof-carrying gate** around LangGraph nodes. |
| **Conventional AI Coding-Agent Tool Hooks** | Simple pre/post-tool shell/regex scripts (fast to add, zero schema overhead). | Hooks run independently in ad-hoc order, conflict silently, rely on brittle shell regexes (vulnerable to chaining/encoding bypasses), and lack cryptographic TOCTOU proof binding. | PIASEA replaces ad-hoc regex hook scripts with **typed canonical parsing (`PARSED_ARGV`)**, **conflict-checked rules**, and **proof-carrying `PrakriyaTrace`**. |

**Summary Verdict on Novelty:** PIASEA does **not** invent new distributed workflow durability (Temporal) or better IAM authorization (Cedar). Its genuine architectural contribution is **unifying**:
1. Compile-time **subsumption & overlap verification** (`APAVADA` $\subsetneq$ `UTSARGA`, fail-closed ties),
2. **Typed canonicalization** (`PARSED_ARGV` + bounded `AST_QUERY`) eliminating regex-hook bypasses,
3. **Ephemeral `it:` taint ledger** enforcing hazard mitigation before cleanup, and
4. **Two-phase stratified derivation (`Prakriyā`)** with **TOCTOU-bound `VerificationEvidence`**.

---

## 6. Unresolved Research Questions (Deliverable 7)

1. **Path-Glob DFA Completeness vs. Complexity:** In `PATH_GLOB` containment ($\text{DFA}(P_1) \subseteq \text{DFA}(P_2)$), how do Windows case-insensitivity and `**` recursive globs affect edge-case accuracy, and how often will the conservative `UNKNOWN` fallback reject benign rules?
2. **Canonical Shell Parsing Across Shells:** PowerShell 5.1, `cmd.exe`, and `bash` have different quoting/escaping rules (e.g., PowerShell backtick `` ` `` vs. caret `^`). Can a single `CommandCanonicalizer` safely reject *all* ambiguous/multi-interpreter edge cases without excessive false positives on valid developer commands (e.g., `rg` regexes containing `|`)?
3. **Real-World Rule Authoring Ergonomics:** Does requiring explicit `APAVADA -> UTSARGA` `overrides` declarations and disallowing overlapping `POLICY_STANDARD` rules scale cleanly to 50–100 rules, or does it create excessive "diamond resolution" boilerplate for engineers?
4. **External AST Fact Extraction Cost:** In Phase 0, AST predicates use pre-extracted `AstFact` JSON fixtures. In future integration with Kotlin/Android (`CleanStream`), what is the latency and soundness gap of lightweight Tree-sitter vs. full Kotlin compiler PSI/KSP analysis?
5. **Pāṇinian Epistemic Boundary:** **[SCHOLARLY INTERPRETATION]** Where Pāṇini's grammar relies on *jñāpaka* (subtle textual clues) and *lāghava* compression, PIASEA deliberately *diverges* toward verbose, explicit schemas. Future papers on PIASEA must clearly frame Pāṇini as **structural inspiration**, not formal equivalence.

---

## 7. Go / No-Go Recommendation for Phase-0 Implementation (Deliverable 8)

> [!TIP]
> **Decision: CONDITIONAL GO — Narrow Phase-0 Prototype Only (NO Production / CleanStream Integration)**

### Go Criteria (What IS Authorized Next, Upon Your Review)
1. **Scope Strictly Bounded to Offline Prototype:** Build **only** the standalone Python package (`models.py`, `loader.py`, `canonicalizer.py`, `predicate_dsl.py`, `compiler.py`, `simulator.py`, `evidence_validator.py`) + `pytest` suite covering **`T01`–`T22`**.
2. **Zero Touch to CleanStream:** Prototype lives in a dedicated, isolated experiment directory/repo (or test harness) only after you confirm the location, with **zero** edits to CleanStream Android/Kotlin code or production agent hooks.
3. **Dependencies Locked:** Python stdlib + `pydantic` + `pyyaml` + `pytest` only.

### Hard No-Go Gates (When to Abort or Redesign Instead of Advancing to Phase 1)
Do **not** advance past Phase 0 into live agent integration if any of the following occur during Phase-0 testing:
1. Any of **`T01`–`T22`** fails or requires ad-hoc special-casing outside the formal schema/DSL.
2. Static `ConflictDetector` produces $>20\%$ false-positive `UNKNOWN` overlap errors on a realistic 25-rule Android/CLI test bundle.
3. `CommandCanonicalizer` cannot cleanly separate safe quoted tool arguments (e.g., `rg -n "foo|bar"`) from dangerous shell chaining (`;`, `&&`, `|`, `$(...)`) without security regressions.

---

### References
- Verified Pāṇinian & CS bibliography maintained in [piasea_paninian_research_report.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/piasea_paninian_research_report.md) (§Deliverable 6) and [piasea_audit_2_critical_validation.md](file:///C:/Users/virup/.gemini/antigravity/brain/7ff54f2b-0813-454b-9b29-47a410f4118e/piasea_audit_2_critical_validation.md) (§Audit References).
- Existing industry references cited for architectural comparison: Open Policy Agent (OPA/Rego), AWS Cedar, Drools (Rete), Temporal, LangGraph.
