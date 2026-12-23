# PIASEA Predicate DSL Specification (v0.2.1)

> **Epistemic Status:** **[ENGINEERING HYPOTHESIS]**. Designed so rule subsumption (*apavāda* $\subset$ *utsarga*) and conflict overlap detection are **decidable and deterministic** in a small Python Phase-0 engine without SMT bloat or regex guesswork.

---

## 1. Design Principle: Decidability by Construction

In `PIASEA-RL v0.1`, `condition` was an untyped JSON object containing arbitrary keys and PCRE regexes. Over arbitrary regexes and Turing-complete AST queries, set inclusion ($L(C_1) \subseteq L(C_2)$) and emptiness ($L(C_1 \cap C_2) = \emptyset$) can become intractable or undecidable.

PIASEA v0.2.1 restricts `PredicateExpr` to a **finite-domain / structured-atom Boolean algebra** over canonicalized runtime facts:
- Boolean connectives: `all_of` ($\land$), `any_of` ($\lor$), `not` ($\neg$).
- Typed atomic predicates (`atom.kind`): no arbitrary code execution, no backreference regexes, no unbounded loops.

---

## 2. Formal Grammar & Supported Value Types

### 2.1 Abstract Syntax (EBNF)
```ebnf
Expr ::= AllOf(Expr+)
       | AnyOf(Expr+)
       | Not(Expr)
       | Atom

Atom ::= ConstTrue
       | FactEq(field: FieldPath, value: Scalar)
       | FactIn(field: FieldPath, values: NonEmptySet<Scalar>)
       | FactGt(field: FieldPath, min_value: Number)
       | PathGlob(patterns: NonEmptyList<SafeGlob>)
       | ParsedArgv(os?: OS, binary?: Str, subcommand_in?: Set<Str>,
                    has_shell_metachars?: Bool, cwd_within_workspace?: Bool,
                    flags_forbidden_missing?: Set<Str>)
       | AstQuery(ast_node_type: AstNodeKind, symbol_in?: Set<Str>,
                  enclosing_kind?: Str, missing_rethrow_of?: Set<Str>)
       | SamjnaHas(tag: TagId)
       | ItMarkerActive(marker: MarkerId)
```

### 2.2 Supported Value Types
| Type | Definition | Examples |
| :--- | :--- | :--- |
| `Scalar` | `string \| integer \| boolean` | `"run_command"`, `true`, `0` |
| `Number` | `integer \| float` (finite, non-NaN) | `1`, `0` |
| `FieldPath` | Dotted identifier over canonical state schema | `"tool.name"`, `"env.os"`, `"actor.type"`, `"artifact.has_untrusted_postinstall"` |
| `SafeGlob` | Restricted path glob (`*`, `**`, `?`, literals; **no** brace expansion or `..` traversal) | `"**/*.kt"`, `"gradle.properties"`, `"libs.versions.toml"` |
| `OS` | Enum `{"windows", "linux", "macos"}` | `"windows"` |
| `AstNodeKind` | Enum `{"CallExpr", "CatchBlock", "FunctionDecl", "ManifestPermission", "ImportDecl"}` | `"CatchBlock"` |

---

## 3. Canonicalized Input Fact Domains

### 3.1 `PARSED_ARGV` (Shell Command Normalization)
**Critical Security Rule:** Security rules NEVER match raw shell command strings with regexes. Before rule evaluation, the kernel's `CommandCanonicalizer` parses any `run_command` input into a `ParsedArgvFact`:
- `os`: host OS (`windows | linux | macos`).
- `raw_command`: preserved only for audit log, never matched directly by DSL.
- `has_shell_metachars`: `true` if the command string contains unescaped/chained separators or shell-expansion constructs (`;`, `&&`, `||`, `|`, `` ` ``, `$(`, `>`, `<`, `-EncodedCommand` / `-enc`, newline command breaks, or if tokenization fails).
- `binary`: normalized lowercase executable basename (e.g., `"pnpm"`, `"gradlew.bat"`, `"git"`).
- `subcommand`: first positional argument token if present (e.g., `"install"`).
- `flags`: extracted CLI flags (e.g., `["--ignore-scripts"]`).
- `cwd_within_workspace`: `true` iff resolved `cwd` and any `--dir` / `-C` path argument resolve strictly inside `workspace_root` (no symlink/parent escape).

> **Why this fixes Audit 2's `forbid_shell_metachars` flaw:** An `APAVADA` rule does **not** merely add `has_shell_metachars: false` to skip matching; instead, a **`NITYA_SECURITY` rule** explicitly matches `{ atom: { kind: PARSED_ARGV, has_shell_metachars: true } }` $\rightarrow$ `DENY_ACTION`. Because `NITYA_SECURITY` outranks all `CAPABILITY_GATE` and `APAVADA` rules, any chained or unparseable command is **always denied**, never passed through.

### 3.2 `PATH_GLOB` (File Path Predicates)
Normalized POSIX-style relative paths from `workspace_root` (forward slashes, case-normalized on Windows for comparison, `..` rejected).
- Implemented as a finite-automaton / prefix-suffix matcher over normalized relative path segments.
- Two `PATH_GLOB` patterns can be checked for **exact inclusion/disjointness** via NFA/DFA product construction over path-segment alphabets (or conservative `UNKNOWN` fallback if wildcards exceed bounded complexity).

### 3.3 `AST_QUERY` (Bounded Structural Facts)
**Honest Decidability Boundary:** The Phase-0 prototype does **not** implement a full Kotlin/Java compiler or whole-program points-to analyzer. Instead:
- The external parser/analyzer (or pre-extracted AST summary fixture in Phase-0 tests) emits a **finite set of normalized AST fact records** (`AstFact(node_type, symbol, enclosing_dispatcher, in_suspend_fn, rethrown_exceptions, file_path)`).
- `AST_QUERY` predicates match declaratively against those extracted `AstFact` records.

---

## 4. Static Subsumption Rules ($\mathcal{S}(C_1, C_2)$)

For an `APAVADA` rule $R_{\text{sub}}$ declaring `overrides: [R_sup]`, the Rule Compiler must **prove statically** that $R_{\text{sub}}$ is a **strict proper subset** of $R_{\text{sup}}$ within the shared `scope_ref` and `hook_point`:
$$\text{EffectiveCond}(R_{\text{sub}}) \subsetneq \text{EffectiveCond}(R_{\text{sup}})$$

### 4.1 Normalization to Conjunctive Clauses (DNF)
1. Expand `scope_ref` envelope conditions as an implicit `all_of` conjunction with the rule's `condition`.
2. Push `not` inward via De Morgan's laws and double-negation elimination.
3. Convert `PredicateExpr` into Disjunctive Normal Form (DNF): $\bigvee_i \bigwedge_j L_{ij}$, where each literal $L_{ij}$ is an `Atom` or $\neg\text{Atom}$.
4. For `FACT_EQ(f, v)`, normalize to `FACT_IN(f, {v})`.

### 4.2 Atomic Subsumption Lattice ($A \sqsubseteq B$, meaning $A$ implies $B$)
- `CONST_TRUE` is top ($\top$): every atom $\sqsubseteq \text{CONST\_TRUE}$.
- **Finite Equality / Membership (`FACT_IN`):**
  - `FACT_IN(f, S1)` $\sqsubseteq$ `FACT_IN(f, S2)` iff $S_1 \subseteq S_2$.
  - $\neg\text{FACT\_IN}(f, S_1) \sqsubseteq \neg\text{FACT\_IN}(f, S_2)$ iff $S_2 \subseteq S_1$.
  - `FACT_IN(f, S1)` $\sqsubseteq \neg\text{FACT\_IN}(f, S_2)$ iff $S_1 \cap S_2 = \emptyset$.
- **Numeric Thresholds (`FACT_GT`):**
  - `FACT_GT(f, m1)` $\sqsubseteq$ `FACT_GT(f, m2)` iff $m_1 \ge m_2$.
- **Parsed Command Arguments (`PARSED_ARGV`):**
  - Treated as a conjunction of typed sub-atoms (`os`, `binary`, `subcommand_in`, `has_shell_metachars`, `cwd_within_workspace`), where omitted fields equal $\top$. Thus adding constraints (`os == "windows"`, `binary == "pnpm"`, `subcommand_in: [...]`) over a base rule (`tool.name == "run_command"`) yields strict specialization!
- **Path Globs (`PATH_GLOB`):**
  - `PATH_GLOB(P1)` $\sqsubseteq$ `PATH_GLOB(P2)` iff DFA($P_1$) $\subseteq$ DFA($P_2$).
- **Proving Strict Proper Subset ($C_{\text{sub}} \subsetneq C_{\text{sup}}$):**
  1. Every conjunction in $\text{DNF}(C_{\text{sub}})$ entails at least one conjunction in $\text{DNF}(C_{\text{sup}})$ ($\Rightarrow C_{\text{sub}} \subseteq C_{\text{sup}}$).
  2. $\text{DNF}(C_{\text{sup}})$ does **not** entail $\text{DNF}(C_{\text{sub}})$ (strictly narrower: e.g., $C_{\text{sub}}$ restricts at least one extra field or smaller finite set, verified by constructing a witness counterexample satisfying $C_{\text{sup}} \land \neg C_{\text{sub}}$).

---

## 5. Static Overlap Detection ($\mathcal{O}(R_1, R_2)$)

Two active rules $R_1, R_2$ in the same `phase`, same `hook_point`, and same `security_tier` **conflict** iff all three hold:
1. **Target Overlap:** `R1.effect_target.resource_type == R2.effect_target.resource_type` AND `R1.effect_target.target_attribute == R2.effect_target.target_attribute` (or wildcard prefix match), AND at least one has `mutates == true`.
2. **Non-Subsumed:** Neither rule overrides the other via a verified `APAVADA -> UTSARGA` edge (nor shares an ordered override path).
3. **Satisfiable Intersection:** $\text{SAT}(C_1 \land C_2) \neq \text{UNSAT}$.

### 5.1 Decision Procedure for $\text{SAT}(C_1 \land C_2)$
- Pairwise intersect conjunctions from $\text{DNF}(C_1)$ and $\text{DNF}(C_2)$.
- A conjunction is **UNSAT** (provably disjoint) if for any field/domain:
  - `FACT_IN(f, S1)` $\land$ `FACT_IN(f, S2)` has $S_1 \cap S_2 = \emptyset$,
  - `FACT_IN(f, S)` $\land$ $\neg\text{FACT\_IN}(f, T)$ has $S \subseteq T$,
  - `FACT_GT(f, m1)` $\land$ $\neg\text{FACT\_GT}(f, m2)$ has $m_1 \ge m_2$,
  - `PATH_GLOB(P1)` $\land$ `PATH_GLOB(P2)` has $\text{DFA}(P_1) \cap \text{DFA}(P_2) = \emptyset$,
  - `SAMJNA_HAS(t)` $\land$ $\neg\text{SAMJNA\_HAS}(t)$ appears in the same branch.
- **Conservative Fail-Closed Rule:** If intersection cannot be proved `UNSAT` (including `UNKNOWN` cross-attribute relations), the compiler flags a **Static Potential Overlap Error** unless the author explicitly refines the conditions to be provably disjoint or declares an `APAVADA` subsumption relationship.

---

## 6. Explicit Boundary: What CANNOT Be Decided Statically

In accordance with Rice's Theorem and practical static analysis limits, PIASEA explicitly **does NOT claim** static decidability for:

| Aspect | Why Undecidable / Intractable Statically | Phase-0 Handling |
| :--- | :--- | :--- |
| **Arbitrary Source Code Semantics & Call-Graph Reachability** | Exact reachability across reflection, dynamic dispatch, coroutines, and external binaries is undecidable / requires full JVM/Kotlin compiler IR. | `AST_QUERY` consumes **bounded pre-extracted facts** (in Phase 0: fixture AST facts; in future phases: Kotlin PSI/KSP compiler snapshots), explicitly marked as incomplete wrt reflection. |
| **Dynamic `npm`/`pnpm` `postinstall` Script Behavior** | Knowing whether an arbitrary JS `postinstall` script performs malicious I/O without running it is undecidable. | Handled procedurally via `CAPABILITY_GATE`: require `--ignore-scripts` OR human approval when `has_untrusted_postinstall == true`. |
| **Cross-Layer Semantic Equivalence** | Two different `target_attribute` names (e.g., `run_command.BypassSandbox` vs. a shell script that writes a Kotlin file) cannot be proved disjoint purely from syntax if tools have side-effect aliases. | Mitigated by normalizing `effect_target` onto **canonical resource channels** (`TOOL_ARG`, `FILE_DIFF`, `BUILD_GATE`) and running post-tool git-diff `ATIDESHA` checks regardless of which tool mutated files. |
| **Unbounded Fixpoint Termination** | Arbitrary rewrite loops in Phase 1 cannot be proved terminating in general without a well-founded measure. | Enforced operationally via **state-hash seen-set cycle detection** + hard `max_phase1_steps` cap (fail-closed halt on repeat state). |
