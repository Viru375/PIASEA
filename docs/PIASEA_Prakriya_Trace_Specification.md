# PIASEA Proof-Carrying `PrakriyaTrace` & `VerificationEvidence` Specification

> **Epistemic Status:** **[ENGINEERING HYPOTHESIS]** inspired structurally by the step-by-step Pāṇinian *prakriyā* derivation log, hardened with cryptographic hash binding and test-runner anti-cheat invariants. Note: Pāṇini's historical grammar did not include SHA-256 hashes or TOCTOU checks.

---

## 1. Purpose

Autonomous AI agents frequently claim `"tests pass"` or `"done"` when:
- 0 tests actually ran (e.g., wrong filter, skipped suite),
- files were modified *after* running tests (TOCTOU — Time-of-Check to Time-of-Use),
- stale cached verification from an earlier commit is reused, or
- an ephemeral analysis tag (`it:*`) was stripped before proving the underlying hazard was fixed.

A **Proof-Carrying `PrakriyaTrace`** makes every rule evaluation, conflict resolution, state transition, and verification command **machine-auditable** and **cryptographically bound** to the exact final artifact state.

---

## 2. Canonical Data Structures (Pydantic / JSON Model)

### 2.1 `PrakriyaTrace` (Top-Level Derivation Log)
```yaml
PrakriyaTrace:
  execution_id: "uuid4"                 # Globally unique run identifier
  schema_version: "0.2.1"
  started_at: "ISO-8601 UTC"
  completed_at: "ISO-8601 UTC"
  iteration_index: 1                    # Bounded outer loop index (1..max_iterations)
  status: "PASSED | BLOCKED_DENY | BLOCKED_CONFLICT | FAILED_VERIFICATION | HALTED_CYCLE"
  input_state_hash: "sha256:..."        # Merkle/canonical hash of workspace + input event at t=0
  output_state_hash: "sha256:..."       # Canonical hash of workspace + output state at completion
  rules_applied:                        # Ordered list of every rule step fired
    - step_index: 1
      phase: "PHASE_1_SAPADASAPTADHYAYI | PHASE_2_TRIPADI_LINEAR"
      hook_point: "PRE_TOOL_DISPATCH | PRE_EDIT | POST_EDIT | PRE_CLAIM_DONE"
      rule_id: "string"
      rule_kind: "ADHIKARA | SAMJNA | VIDHI | NIYAMA | ATIDESHA"
      security_tier: "NITYA_SECURITY | CAPABILITY_GATE | POLICY_STANDARD"
      matched_facts_digest: "sha256:..."
      conflicts_resolved:
        - competing_rule_id: "string"
          resolution: "SECURITY_TIER_DOMINANCE | APAVADA_SUBSUMES_UTSARGA | DISJOINT_COMMUTATIVE | FAIL_CLOSED_HALT"
          winner_rule_id: "string"
      state_hash_before: "sha256:..."
      state_hash_after: "sha256:..."
      action_outcome: "APPLIED | DENIED | ESCALATED | NOOP"
  it_marker_ledger:
    emitted: ["it:taint_blocking_io"]
    resolved: ["it:taint_blocking_io"]
    unresolved_at_phase2_entry: []      # MUST be empty before STRIP_EPHEMERAL_MARKERS succeeds
    stripped_at_phase2: ["it:taint_blocking_io"]
  verification_evidence:                # Nullable ONLY if status != PASSED; mandatory for PASSED
    $ref: "#/VerificationEvidence"
```

### 2.2 `VerificationEvidence` (Mandatory Proof for `PRE_CLAIM_DONE`)
Every field below is **required** before `status == PASSED` can be emitted:

```yaml
VerificationEvidence:
  execution_id: "uuid4"                 # Must equal parent PrakriyaTrace.execution_id
  rules_applied: ["TRIPADI-01-ASSERT-NO-TAINT", "TRIPADI-02-STRIP-IT", "TRIPADI-03-GRADLE-VERIFY"]
  input_state_hash: "sha256:..."        # Workspace tree + git HEAD + dirty diff hash BEFORE verify commands
  output_state_hash: "sha256:..."       # Workspace tree + git HEAD + dirty diff hash AFTER verify commands
  artifact_identity:
    workspace_root: "string"
    git_head_sha: "string"
    git_dirty_diff_sha256: "sha256:..."
    built_artifact_paths:
      - path: "app/build/outputs/apk/debug/app-debug.apk"
        sha256: "sha256:..."
  changed_files:
    - path: "app/src/main/java/com/viru/cleanstream/VpnService.kt"
      sha256: "sha256:..."
      change_type: "MODIFIED | ADDED | DELETED"
  commands_executed:
    - command_argv: [".\\gradlew.bat", "testDebugUnitTest", "assembleDebug"]
      cwd: "d:/hackathon/CleanStrteam"
      duration_ms: 18420
      stdout_sha256: "sha256:..."
      stderr_sha256: "sha256:..."
  exit_codes:
    - command_index: 0
      exit_code: 0
  test_counts:
    discovered: 42
    executed: 42                        # MUST be >= verification_contract.min_tests_executed (>= 1)
    passed: 42                          # MUST equal executed - failed (with failed == 0)
    failed: 0
    skipped: 0                          # Flagged/blocked if skipped > 0 under strict mode or unexpected
  build_result: "SUCCESS | FAILED | SKIPPED"
  environment_info:
    os: "windows"
    os_version: "10.0.26100"
    python_version: "3.12.x"
    tool_versions:
      jdk: "17.x"
      gradle: "8.x"
    sandbox_mode: "SANDBOXED | ELEVATED_CAPABILITY"
  verification_timestamp: "ISO-8601 UTC" # Checked against max_staleness_seconds
```

---

## 3. Anti-Staleness & Anti-TOCTOU Protection Protocol

### 3.1 Canonical Workspace Hashing (`compute_workspace_hash`)
`input_state_hash` and `output_state_hash` are **not** merely `git rev-parse HEAD` (which ignores uncommitted edits!). They are computed deterministically over:
1. Sorted relative paths and SHA-256 digests of all tracked non-ignored files + all untracked non-ignored files in the workspace (excluding volatile build caches like `.gradle/`, `build/`, `__pycache__/`).
2. The exact rule bundle digest (`rules_bundle_sha256`) active during the run.

### 3.2 Five Hard Invariants Blocking Stale & TOCTOU Claims
1. **Pre-Verify / Post-Verify Hash Equality (`TOCTOU Guard`):**
   - At the end of Phase 1 (`PHASE_1_PLAN_EDIT`), the kernel freezes `H_phase1 = compute_workspace_hash()`.
   - Phase 2 (`PHASE_2_TRIPADI_LINEAR`) sets `evidence.input_state_hash = H_phase1`, runs verification commands, and computes `H_phase2 = compute_workspace_hash()`.
   - If `H_phase2 != H_phase1` (meaning a source file was mutated during or after test execution), the `VerificationEvidence` is **automatically invalidated (`FAILED_TOCTOU_MUTATION`)**.
2. **Claim-Time Final Check (`Finalization Guard`):**
   - Immediately before an agent emits a completion claim, the kernel checks `compute_workspace_hash() == trace.output_state_hash == evidence.output_state_hash`. Any out-of-band edit invalidates the proof.
3. **Staleness Expiration (`max_staleness_seconds`):**
   - `now_utc - verification_timestamp <= verification_contract.max_staleness_seconds` (e.g., 600s). Cached test results older than the TTL or attached to a different `execution_id` / `input_state_hash` are rejected.
4. **Zero-Test & Silent-Skip Defense:**
   - The verification parser extracts `discovered`, `executed`, `passed`, `failed`, `skipped` from structured runner output (e.g., JUnit XML / Pytest JSON/stdout summary), **never** trusting exit code `0` alone.
   - Fails unless: `exit_code == 0`, `build_result == "SUCCESS"`, `executed >= min_tests_executed` ($\ge 1$), `failed == 0`, and (`forbid_skipped_failures == true` $\Rightarrow$ unexpected `skipped` fails if `executed == 0`).
5. **Taint-Before-Strip Ordering (`Tripadī` Step Ordering):**
   - `STRIP_EPHEMERAL_MARKERS` has higher `order_index` than `ASSERT_ZERO_UNRESOLVED_TAINT`. If any `it:taint_*` marker remains active in `it_marker_ledger` at Phase 2 entry, verification fails **before** markers are stripped, guaranteeing unresolved taints are never silently erased.
