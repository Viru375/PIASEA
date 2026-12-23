# Concept-to-Software-Engineering Mapping (`PIASEA-RL v0.2.1`)

> **Epistemic Status:** **[ENGINEERING HYPOTHESIS]**. See `../../docs/PIASEA_v0.2_Feasibility_Specification.md` for formal semantics and comparison against OPA, Cedar, Drools, Temporal, LangGraph, and tool hooks.

| Pāṇinian Concept | PIASEA v0.2.1 Mechanism | Rejected / Hardened from v0.1 |
| :--- | :--- | :--- |
| **Sūtra** (typed) | `ADHIKARA`, `SAMJNA`, `VIDHI`, `NIYAMA`, `ATIDESHA` in `PIASEA-RL v0.2.1` | Rejected syllable brevity (*lāghava*) and `PARIBHASHA` in YAML |
| **Adhikāra** | Explicit `ADHIKARA` scope envelopes + unidirectional `scope_ref` | Rejected bidirectional `governs_rules` lists |
| **Anuvṛtti** | Composable `SAMJNA_HAS` predicates inside `PredicateExpr` | **Rejected** positional carryover & multi-parent `anuvrtti_inherits` DAG |
| **Utsarga / Apavāda** | `UTSARGA` vs. `APAVADA` with static strict-subset proof ($\subsetneq$) | **Rejected** inverted `asarupa_exclusive`; replaced with `blocking_mode` |
| **Paribhāṣā** | Hardcoded immutable kernel invariants in `rule_engine/conflict_resolver.py` | **Rejected** mutable user YAML metarules |
| **Precedence** | `NITYA_SECURITY > CAPABILITY_GATE > APAVADA > UTSARGA`; fail-closed ties | Enforced Security Monotonicity (`WORKSPACE` cannot emit `NITYA_SECURITY`) |
| **Prakriyā** | Proof-carrying trace (`PHASE_1` fixpoint $\rightarrow$ linear `PHASE_2_TRIPADI_LINEAR`) | Bounded outer verification retry + SHA-256 TOCTOU guard |
