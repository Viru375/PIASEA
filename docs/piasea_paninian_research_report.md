# PIASEA — Deep Research: Pāṇinian Grammar & Autonomous Software Engineering

> [!NOTE]
> **Epistemic Hygiene & Scope Statement**
> - Pāṇini composed the *Aṣṭādhyāyī* (c. 4th–5th century BCE) to describe and generate valid Sanskrit utterances—**not** to design software engineering architectures or autonomous AI agents.
> - Throughout this report, claims are explicitly tagged into three categories:
>   - **[VERIFIED FACT]**: Attested directly in the *Aṣṭādhyāyī*, classical Sanskrit commentaries (*Mahābhāṣya*, *Kāśikā*, *Paribhāṣenduśekhara*), or peer-reviewed linguistic/CS literature.
>   - **[SCHOLARLY INTERPRETATION]**: Established exegetical or modern linguistic/computational reconstructions where commentators or researchers debate mechanics (e.g., the scope of *Aṣṭādhyāyī* `1.4.2`).
>   - **[ENGINEERING HYPOTHESIS]**: Proposed architectural adaptations for **PIASEA** (*Pāṇinian-Inspired Autonomous Software Engineering Architecture*). Where a Pāṇinian mechanism does **not** cleanly map to software engineering, that mismatch is stated explicitly rather than forced.
> - No production code has been written and no project files have been modified.

---

## Deliverable 1: Research Report on Pāṇinian Grammar

### 1.1 Historical & Formal Context

**[VERIFIED FACT]** Pāṇini’s *Aṣṭādhyāyī* ("Eight Chapters") comprises roughly 4,000 aphoristic rules (*sūtras*) organized into eight chapters (*adhyāya*), each subdivided into four quarter-chapters (*pāda*). It operates alongside auxiliary texts: the *Śivasūtras* (phoneme inventory ordered for compact class formation), the *Dhātupāṭha* (list of verbal roots), and the *Gaṇapāṭha* (word lists).

**[VERIFIED FACT]** In modern computer science, Peter Zilahy Ingerman (1967) proposed in *Communications of the ACM* renaming Backus Normal Form to **"Pāṇini–Backus Form"**, recognizing that Pāṇini had independently formulated generative metalinguistic notation with formal expressive power comparable to context-free grammar notation (though Pāṇini’s grammar as a whole goes beyond pure context-free rewriting via context-sensitive conditions, morphological features, and rule-interaction constraints). Frits Staal (1965) similarly compared Pāṇini’s generative, axiomatic-like rule system and use/mention distinctions to Euclid’s *Elements* and modern formal logic.

**[VERIFIED FACT]** Pāṇini’s overarching design principle is *lāghava* (economy/brevity). A famous maxim in Patañjali’s *Mahābhāṣya* states that grammarians celebrate saving even half a short vowel (*ardhamātrālāghava*) as much as the birth of a son. To achieve extreme compression without losing generative coverage, Pāṇini engineered an interlocking architecture of typed rules, lexical/accentual scoping, ellipsis inheritance, exception hierarchies, metarules, and ordered derivational phases.

---

### 1.2 Detailed Analysis of the Eight Core Concepts

#### 1. *Sūtra* (सूत्र — Compressed Declarative Rule)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** Traditional Sanskrit scholarship (citing the *Vāyu Purāṇa*) defines a *sūtra* via six criteria (*sūtra-lakṣaṇa*): *alpākṣaram* (minimal syllables), *asandigdham* (unambiguous), *sāravat* (substantive/essential), *viśvatomukham* (universally applicable within its domain), *astobham* (free of meaningless filler), and *anavadyam* (faultless).
  - **[VERIFIED FACT]** Classical grammarians classify *Aṣṭādhyāyī* rules into six functional types (*ṣaḍvidhaṃ sūtralakṣaṇam*):
    1. *Saṃjñā-sūtra* (definition/symbol binding): e.g., `1.1.1` *vṛddhir ād aic* (defines the technical term *vṛddhi* as *ā, ai, au*).
    2. *Paribhāṣā-sūtra* (interpretive metarule): e.g., `1.1.49` *ṣaṣṭhī sthāneyogā* (genitive case marks the target to be replaced).
    3. *Vidhi-sūtra* (operational rule): e.g., `6.1.77` *iko yaṇ aci* (substitutes *yaṇ* semivowels for *ik* vowels before a vowel).
    4. *Niyama-sūtra* (restrictive rule): narrows an otherwise over-broad *vidhi* to an exclusive condition.
    5. *Atideśa-sūtra* (extension/analogy rule): e.g., `1.1.56` *sthānivad ādeśo ’nalvidhau* (a substitute inherits the properties of the replaced original, except for operations conditioned on single phonemes).
    6. *Adhikāra-sūtra* (governing heading): e.g., `3.1.1` *pratyayaḥ* ("affix").
  - **[VERIFIED FACT]** Pāṇini also uses *it*-markers (*anubandhas*)—auxiliary metalinguistic tags attached to roots, affixes, or classes under `1.3.2` (*upadeśe ’janunāsika it*), `1.3.3` (*hal antyam*), and `1.3.8` (*laśakvataddhite*), which trigger structural properties (such as *guṇa* blocking or accent placement) and are then deleted before output via `1.3.9` (*tasya lopaḥ*).

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** High. An autonomous coding agent needs crisp, machine-verifiable policy and transformation rules rather than vague prose prompts.
  - **Problem Solved:** Replaces monolithic, contradictory natural-language system prompts with typed, single-responsibility, auditable rule records. Separating `saṃjñā` (type/predicate definitions), `vidhi` (rewrite/action rules), `niyama` (invariants/restrictions), `atideśa` (trait/property delegation), `paribhāṣā` (engine semantics), and `adhikāra` (scope headers) prevents rule conflation.
  - **Computer Representation:** Immutable, typed AST/JSON/YAML rule objects stored in a versioned rule registry, where Pāṇinian *it*-markers correspond to **non-emitted metadata tags/annotations** (used during rule matching and stripped before emitting final code/diffs).
  - **Limitations:** Extreme human-unreadable compression (*lāghava*) is counterproductive in software engineering. Codebases and agent policies prioritize maintainability and debuggability over byte count; therefore PIASEA should preserve *semantic atomicity* and *typed rule taxonomy*, **not** cryptographic syllable brevity.
  - **AI Coding Agent Example:** A `saṃjñā` rule defines `@NetworkCall` for any Android function invoking `OkHttpClient`, `HttpURLConnection`, or `Socket`; a `vidhi` rule requires `@NetworkCall` sites to run off `Dispatchers.Main`; and an internal metadata tag (`it`-marker) tracks taint status during static analysis without appearing in generated Kotlin code.

---

#### 2. *Adhikāra* (अधिकार — Governing Scope / Jurisdiction)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** An *adhikāra* is a governing heading rule that performs no direct grammatical transformation by itself, but projects a shared condition, domain, or operation across a contiguous range of subsequent *sūtras*.
  - **[VERIFIED FACT]** `1.3.11` *svaritenādhikāraḥ* specifies that an *adhikāra* is marked by the *svarita* (circumflex) pitch accent. Major examples include:
    - `3.1.1` *pratyayaḥ* ("affix"), governing Books 3–5 (combined with `3.1.2` *paraś ca*, meaning affixes follow the base).
    - `3.1.91` *dhātoḥ* ("after a verbal root"), governing up to the end of Chapter 3 (`3.4.117`).
    - `1.4.1` *ā kaḍārād ekā saṃjñā* ("up to *kaḍārāḥ karmadhāraye* [`2.2.38`], only one technical designation applies"), a scope-bounded exclusion rule.
    - `8.2.1` *pūrvatrāsiddham*, establishing the *Tripadī* domain (`8.2.1`–`8.4.68`).
  - **[SCHOLARLY INTERPRETATION & TRANSMISSION CAVEAT]** Because the original *svarita* pitch accents (and nasalization markers) were lost in manuscript and oral transmission, classical commentators (*Mahābhāṣya*, *Kāśikā*) rely on *pratijñāsvaritāḥ pāṇinīyāḥ* ("for Pāṇinīyas, *svarita* is known by traditional convention"). Thus, exact *adhikāra* termination boundaries are sometimes reconstructed by exegetical consensus rather than explicit surface tokens in extant texts.

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** High. Software rules are naturally scoped by language, module, layer, lifecycle phase, or security boundary.
  - **Problem Solved:** Eliminates repetitive precondition boilerplate across dozens of rules (e.g., repeating `language == kotlin && module == app && not_test` in 40 Android rules) and guarantees strict lexical/structural scope isolation.
  - **Computer Representation:** Explicit hierarchical scope blocks (`ScopeBlock` / `AdhikaraContext`) with **mandatory explicit start and end delimiters or AST/path selectors**—fixing Pāṇini’s lost-*svarita* fragility by making scope boundaries machine-checked rather than implicit.
  - **Limitations:** Deeply nested or overly broad *adhikāra* scopes can hide active preconditions from engineers inspecting a leaf rule in isolation (action-at-a-distance). IDE/CLI tooling must materialize the "effective flattened rule" (resolved *adhikāra* + *anuvṛtti*) for human inspection.
  - **AI Coding Agent Example:** An `adhikāra` block `scope: { workspace: "CleanStream", component: "VpnService", phase: "pre-commit" }` automatically injects VPN lifecycle and `Dispatchers.IO` constraints into all 15 child rules inside that block, while leaving unit-test rules unaffected.

---

#### 3. *Anuvṛtti* (अनुवृत्ति — Contextual Ellipsis & Inheritance)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** Literally "following along," *anuvṛtti* is the carryover of individual words/clauses from an earlier *sūtra* into one or more subsequent *sūtras* so each abbreviated rule expands into a complete proposition (*vākya*).
  - **[VERIFIED FACT]** Verified example in *ac-sandhi* (Book 6, Pāda 1):
    - `6.1.77` *iko yaṇ aci* introduces **`aci`** ("when a vowel follows"), which carries forward by *anuvṛtti* into `6.1.78` through `6.1.108` (*samprasāraṇāc ca*).
    - `6.1.78` *eco ’yavāyāvaḥ* omits `aci`, inheriting it from `6.1.77` to mean: *e, o, ai, au* become *ay, av, āy, āv* **before a vowel (*aci*)**.
    - `6.1.87` *ād guṇaḥ* inherits *ekaḥ pūrvaparayoḥ* ("single substitute for both preceding and following", from `6.1.84`) and *aci* (`6.1.77`), meaning: *a/ā* + vowel $\rightarrow$ single *guṇa*.
    - `6.1.88` *vṛddhir eci* inherits **`āt`** (*a/ā*) from `6.1.87` (and *ekaḥ pūrvaparayoḥ* from `6.1.84`), yielding: *a/ā* + *ec* (*e, o, ai, au*) $\rightarrow$ single *vṛddhi*.
  - **[VERIFIED FACT / CAVEAT]** Unlike *adhikāra* (which governs a whole section as a header), *anuvṛtti* operates term-by-term across adjacent rules and can selectively drop terms or even skip rules (*maṇḍūkapluti*, "frog-leap") in traditional commentary. Commentators sometimes disagree on exactly which rule terminates an *anuvṛtti* chain.

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** Moderate / Partial. Useful *only* if made explicit; dangerous if implemented as implicit positional carryover.
  - **Problem Solved:** Supports DRY (*Don't Repeat Yourself*) inheritance of preconditions, selectors, and guards across related rule families (e.g., refining a base rule's preconditions for sub-cases).
  - **Computer Representation:** **Do NOT use positional file-order inheritance** (which breaks whenever rules are reordered, inserted, or deleted). Represent *anuvṛtti* as explicit, named parent-child inheritance (`extends: rule_id` or `inherits_fields: [condition, target]`) resolved at rule-compilation time into a self-contained canonical rule, **never** relying on textual adjacency or "frog-leaps."
  - **Limitations:** Implicit positional *anuvṛtti* is brittle under Git diffs and collaborative editing: inserting one rule in the middle of a file could silently alter the meaning of every rule below it. Therefore, PIASEA must reject positional *anuvṛtti* and replace it with explicit DAG inheritance.
  - **AI Coding Agent Example:** Rule `R-BASE-SHELL` defines preconditions `{ tool: "run_command", platform: "windows", shell: "powershell_5_1" }`. Child rule `R-CHAIN-SYNTAX` explicitly inherits those preconditions (`inherits_from: "R-BASE-SHELL"`) and adds `{ pattern: "&&|\\|\\|" }` $\rightarrow$ forbid and rewrite using `;` + `$LASTEXITCODE`.

---

#### 4. *Utsarga* (उत्सर्ग — General / Default Rule)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** An *utsarga* (*sāmānya-śāstra*) is a broad, default rule covering a large linguistic class.
  - **[VERIFIED FACT]** Classic example: `3.2.1` *karmaṇy aṇ* prescribes the primary (*kṛt*) suffix *aṇ* (leaving *-a* with *vṛddhi*) after any verbal root when its direct object (*karman*) appears as an accompanying word (*upapada*), yielding e.g. *kumbhaṃ karoti iti kumbhakāraḥ* ("pot-maker", from *kumbha* + $\sqrt{\text{kṛ}}$ + *aṇ*).

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** Very High. Default policies, baseline lints, standard tool-selection rules, and fallback architectural templates are all *utsarga* rules.
  - **Problem Solved:** Provides complete baseline coverage ("safe defaults everywhere") without forcing rule authors to enumerate every special case inside the base rule.
  - **Computer Representation:** A rule with `role: UTSARGA` and a broad `precondition` AST/predicate (high generality / low specificity score) whose evaluation is deferred or masked wherever a narrower *apavāda* matches.
  - **Limitations:** Without a formal specificity/blocking mechanism, adding new *utsarga* rules causes conflicts or accidental overrides of specialized safety constraints.
  - **AI Coding Agent Example:** A general rule states: "For all `run_command` executions, set `BypassSandbox: false` (run inside standard sandbox)." This serves as the universal *utsarga* across all workspaces and tools.

---

#### 5. *Apavāda* (अपवाद — Specialized Exception Rule)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** An *apavāda* (*viśeṣa-śāstra*) is a narrower, specialized rule whose domain is wholly or properly contained within (or carves out a specific subset of) an *utsarga*’s domain.
  - **[VERIFIED FACT]** Classic example paired with `3.2.1`: `3.2.3` *āto ’nupasarge kaḥ* prescribes the suffix *ka* (leaving *-a* without *vṛddhi*) when the verbal root ends in *-ā*, has **no** preverb (*anupasarge*), and takes an object *upapada*—yielding *jaladaḥ* ("water-giver / cloud", from *jala* + $\sqrt{\text{dā}}$ + *ka*) rather than `*jaladāḥ` (which `3.2.1` *aṇ* would produce).
  - **[VERIFIED FACT]** Under `3.1.94` (*vā ’sarūpo ’striyām*), when an *apavāda* affix has a different technical form (*asarūpa*, e.g., *ka* vs *aṇ*—even though both reduce phonetically to *-a* after *it*-deletion!), it **permanently blocks** (*nitya-bādhaka*) the *utsarga* rather than offering optionality.
  - **[VERIFIED FACT]** Nāgeśa Bhaṭṭa’s *Paribhāṣenduśekhara* (Paribhāṣā 63, Kielhorn ed.): *prakalpya cāpavādaviṣayaṃ tata utsargo ’bhiniviśate* ("Having first carved out the domain of the *apavāda*, the *utsarga* operates everywhere else").
  - **[VERIFIED FACT]** In modern linguistics, Paul Kiparsky (1973) formalized Pāṇini’s *utsarga–apavāda* blocking as the **Elsewhere Condition**: if two rules $A$ and $B$ apply to overlapping inputs and $A$’s structural description properly includes (is more specific than) $B$’s, $A$ applies first and blocks $B$.

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** Very High. Directly models defeasible reasoning, CSS/policy specificity, and exception-driven agent guardrails.
  - **Problem Solved:** Allows domain-specific exceptions (e.g., Windows `pnpm install`, legacy module exemptions, hotfix paths) to be added modularly **without editing the general rule**, avoiding `if/else` spaghetti inside core policies.
  - **Computer Representation:** Defeasible rule pair `(apavada, utsarga)` verified statically via **domain subsumption** (every input matching `apavada.condition` must satisfy `utsarga.condition`, or explicitly declare `overrides: [utsarga_id]` with verified intersection carving per Paribhāṣā 63).
  - **Limitations:** What if two *apavāda* rules overlap partially without one being strictly more specific than the other (a diamond/partial-overlap conflict)? Pure subsumption cannot decide partial overlaps automatically; those require explicit tie-breaking metarules (*paribhāṣā*) or static compile-time rejection as an ambiguity error!
  - **AI Coding Agent Example:** Paired with the *utsarga* (`BypassSandbox: false`), an *apavāda* rule targets `{ tool: "run_command", os: "windows", binary: "pnpm", subcommand_in: ["install", "add", "remove", "update", "dlx", "create"] }` and overrides `BypassSandbox: true`. Because its domain is a proper subset of `run_command`, it cleanly blocks the sandbox-default *utsarga* only for those `pnpm` package-mutating commands.

---

#### 6. *Paribhāṣā* (परिभाषा — Interpretive Metarule)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** A *paribhāṣā* is a metarule that performs no direct grammatical transformation on strings; instead, it defines the **operational semantics of other rules**—how cases, positions, substitutions, and rule conflicts are interpreted.
  - **[VERIFIED FACT]** Explicit *paribhāṣā-sūtras* inside the *Aṣṭādhyāyī* include:
    - `1.1.49` *ṣaṣṭhī sthāneyogā* — a genitive term designates the *sthānin* (element to be replaced).
    - `1.1.50` *sthāne ’ntaratamaḥ* — when multiple substitutes are possible, choose the closest in phonetic/structural features.
    - `1.1.66` *tasminn iti nirdiṣṭe pūrvasya* — a locative condition applies to the **immediately preceding** element.
    - `1.1.67` *tasmād ity uttarasya* — an ablative condition applies to the **immediately following** element.
    - `1.4.2` *vipratiṣedhe paraṃ kāryam* — conflict-resolution metarule (analyzed below).
  - **[VERIFIED FACT]** Post-Pāṇinian tradition (compiled in Nāgeśa Bhaṭṭa’s 18th-century *Paribhāṣenduśekhara*, translated by Kielhorn 1874) distinguishes *paribhāṣās* explicitly stated by Pāṇini from inferred metarules (*jñāpakasiddha*) and commonsense interpretive maxims (*nyāyasiddha*, such as Paribhāṣā 38 and Paribhāṣā 63).

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** High. A deterministic rule engine needs explicit semantics governing how rules bind variables, select targets, resolve ties, and enforce safety invariants.
  - **Problem Solved:** Prevents ad-hoc, hidden behavior inside the rule interpreter by making engine policies (e.g., "nearest-match heuristic", "fail-closed on unresolved conflict", "preserve existing docstrings unless target is modified") explicit, inspectable, and testable.
  - **Computer Representation:** Engine-level kernel policies / typeclass evaluators (`ConflictResolver`, `TargetSelector`, `SimilarityMetric`, `SafetyGate`), registered with highest evaluation authority and immutable during a single *prakriyā* derivation run.
  - **Limitations:** Unlike Pāṇinian *nyāyas* derived informally from natural-language maxims, software metarules cannot rely on "common sense" (*lokanyāya*). Every *paribhāṣā* in PIASEA must be formally executable code or a decidable predicate—never an ungrounded prose heuristic.
  - **AI Coding Agent Example:** A `paribhāṣā` mirroring `1.1.50` (*sthāne ’ntaratamaḥ*) governs automated refactoring: when multiple valid symbol replacements or API migrations exist, select the candidate that minimizes AST diff distance and preserves the original signature/type nullability.

---

#### 7. Rule Precedence & Conflict Resolution

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** The *Aṣṭādhyāyī* employs multiple interacting conflict-resolution mechanisms:
    1. **Mutual Exclusion & Tie-Breaking (`1.4.1`–`1.4.2`):** `1.4.1` *ā kaḍārād ekā saṃjñā* enforces single-label assignment up to `2.2.38`, followed immediately by `1.4.2` *vipratiṣedhe paraṃ kāryam* ("in case of conflict, the *para* operation applies").
    2. **Stratified Pipeline Ordering (`8.2.1`):** *pūrvatrāsiddham* splits the grammar into the *Sapādasaptādhyāyī* (`1.1.1`–`8.1.74`) and the *Tripadī* (`8.2.1`–`8.4.68`). Any *Tripadī* rule is *asiddha* ("as if not yet executed / invisible") to all *Sapādasaptādhyāyī* rules and to all **earlier** *Tripadī* rules. Thus, the *Tripadī* forms a strict unidirectional, non-cyclic post-processing pass, eliminating infinite rewrite loops.
    3. **Traditional Four-Tier Strength Hierarchy (*Paribhāṣenduśekhara* 38):** *pūrva-para-nityāntaraṅgāpavādānām uttarottaraṃ balīyaḥ* — each later category is stronger than the former:
       $$\text{Pūrva (earlier)} < \text{Para (later)} < \text{Nitya (invariant/obligatory)} < \text{Antaraṅga (inner-domain)} < \text{Apavāda (exception)}$$
  - **[SCHOLARLY DEBATE — Traditional/Kiparsky vs. Rajpopat]**
    - **Traditional & Joshi–Kiparsky Framework:** Commentators (Kātyāyana, Patañjali) extended `1.4.2` beyond the *ekasaṃjñā* section and interpreted *para* as "later in the text's serial order," supplemented by *nitya*, *antaraṅga*, *apavāda*, and Kiparsky’s *siddha*-principle (preferring rule applications that maximize feeding/bleeding consistency without arbitrary extrinsic order inside the *Sapādasaptādhyāyī*).
    - **Rishi Rajpopat (2021/2022, Cambridge PhD, DOI `10.17863/CAM.80099`):** Proposed that *para* in `1.4.2` does **not** mean "later in the *Aṣṭādhyāyī* text," but rather **"right-hand operand"** in Different-Operand Interaction (DOI), while Same-Operand Interaction (SOI) is governed by *apavāda* specificity—claiming this removes the need for many post-Pāṇinian metarules.
    - **Critical Peer Evaluation (e.g., Peter M. Scharf, 2022, *Sanskrit Library*):** Scharf and other specialists argue that Rajpopat’s reinterpretation hastily dismisses Patañjali’s *Mahābhāṣya* and the Joshi–Kiparsky framework, introduces ill-defined generalized blocking in edge cases, and still covertly relies on traditional assumptions or produces incorrect derivations on wider test suites.

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** Critical—this is the single highest-value contribution of Pāṇinian architecture to autonomous agent governance.
  - **Problem Solved:** Autonomous AI agents routinely suffer from **prompt/rule collision**: two valid guidelines fire simultaneously (e.g., "edit quickly with minimal diff" vs "extract shared helper to avoid duplication"; or "run command in sandbox" vs "install pnpm packages outside sandbox"), causing non-deterministic LLM guessing.
  - **Computer Representation:** Adopt a **stratified, deterministic conflict-resolution lattice** (avoiding file-order guesswork!):
    1. **Phase Stratification (*Sapādasaptādhyāyī* vs *Tripadī*):** Separate *interactive/generative planning & editing* (Phase 1, where rules may feed each other to fixpoint) from *strictly linear post-processing/verification/formatting* (Phase 2, unidirectional pipeline where later formatters/linters cannot re-trigger Phase 1 structural rewrites).
    2. **Precedence Lattice (inspired by Paribhāṣā 38 + Kiparsky's Elsewhere Condition):**
       $$\text{Default (Utsarga)} < \text{Local/Inner Scope (Antaraṅga)} < \text{Invariant Safety/Constitutional (Nitya)} < \text{Specific Exception (Apavāda)}$$
    3. **Explicit Fail-Closed Ambiguity:** Unlike Pāṇinian exegetes debating *vipratiṣedha*, PIASEA should **reject** unresolvable equal-strength ties at rule-compile time (or halt and ask the user via `ask_question` at runtime) rather than silently picking whichever rule sits lower in a YAML file!
    4. *(Note on Rajpopat’s DOI "right-hand" rule)*: **Do not force-map** "right-hand operand wins" onto general software ASTs, because ASTs and task graphs are multi-dimensional, not linear left-to-right phoneme strings. Instead, use **disjoint-target independence** (commutativity check when two rules touch disjoint AST nodes/files) + **explicit dependency ordering** when targets overlap!
  - **Limitations:** Non-monotonic rule systems with *nitya*/*siddha* lookahead ("would Rule B still apply after Rule A runs?") require bounded simulation or static conflict graphs; unrestricted mutual feeding risks exponential state-space blowup.
  - **AI Coding Agent Example:** During an Android edit, `R-UTSARGA-SANDBOX` and `R-APAVADA-PNPM` fire on the same `run_command` call (SOI: Same Operand). Subsumption picks `R-APAVADA-PNPM`. Meanwhile, formatting (`ktlint`) and diff-hygiene checks reside in the *Tripadī* Phase 2 pipeline so they run deterministically *after* code edits converge and cannot trigger new feature rewrites.

---

#### 8. *Prakriyā* (प्रक्रिया — Step-by-Step Generative Derivation)

- **Grammatical Meaning & Sources:**
  - **[VERIFIED FACT]** *Prakriyā* is the step-by-step derivational trace transforming an underlying semantic/morphological specification (root + semantic roles/*kārakas* + tense/case) into a fully inflected surface form by firing applicable *sūtras* iteratively.
  - **[VERIFIED FACT]** Verified benchmark derivation of *bhavati* ("he/she/it is/becomes"):
    1. Input: verbal root $\sqrt{\text{bhū}}$ (*bhvādi* class).
    2. `3.2.123` *vartamāne laṭ* $\rightarrow$ $\text{bhū} + \text{laṭ}$ (present tense marker).
    3. `3.4.78` *tiptasjhi...* + `1.3.78` $\rightarrow$ $\text{bhū} + \text{tip}$ (3rd sg. *parasmaipada*).
    4. `1.3.3` *halantyam* + `1.3.9` *tasya lopaḥ* $\rightarrow$ $\text{bhū} + \text{ti}$ (strip *it*-marker *p*).
    5. `3.1.68` *kartari śap* $\rightarrow$ $\text{bhū} + \text{śap} + \text{ti}$; `1.3.8` / `1.3.3` / `1.3.9` $\rightarrow$ $\text{bhū} + a + \text{ti}$.
    6. `7.3.84` *sārvadhātukārdhadhātukayoḥ* + `1.1.3` *iko guṇavṛddhī* $\rightarrow$ $\text{bho} + a + \text{ti}$ (*guṇa* of $\bar{u} \rightarrow o$).
    7. `6.1.78` *eco ’yavāyāvaḥ* (inheriting *aci* via *anuvṛtti* from `6.1.77`) $\rightarrow$ $\text{bhav} + a + \text{ti} =$ **bhavati**.
  - **[VERIFIED FACT]** Modern computational implementations—such as Gérard Huet’s *Sanskrit Heritage* platform (`sanskrit.inria.fr`), Amba Kulkarni’s *Samsaadhanii*, and Malcolm Hyman’s (2009) finite-state modeling of Pāṇinian sandhi—demonstrate how *prakriyā* functions as a traceable, deterministic state-transition machine.

- **Software Engineering Analysis (PIASEA):**
  - **Applicability:** Very High. Directly models an **auditable execution trace / state machine** for an autonomous coding agent.
  - **Problem Solved:** Today’s LLM agents produce opaque "black-box" edits and tool calls. A *prakriyā* engine turns every agent plan, file edit, tool invocation, and verification pass into a **deterministic, replayable derivation log** where each state transition cites the exact rule ID (`sūtra`), matched preconditions, resolved conflicts, and before/after state.
  - **Computer Representation:** An event-sourced derivation state machine (`PrakriyaTrace`): `State_0 (Intent/AST/Task) --[Rule_id + ConflictLog]--> State_1 --> ... --> State_n (Verified Artifact)`, split into Phase 1 (*Sapādasaptādhyāyī* convergent transformation) and Phase 2 (*Tripadī* linear verification/sanitization).
  - **Limitations:** Unlike Sanskrit morphology (which starts from closed lexicons like *Dhātupāṭha* and finite *pratyāhāras*), open-ended software synthesis requires creative semantic planning that **cannot** be reduced purely to deterministic string rewrites. Therefore, in PIASEA, the **LLM acts as the creative proposer** (analogous to supplying the semantic *vivakṣā* / speaker’s intent), while the **Pāṇinian rule engine acts as the deterministic *prakriyā* governor, constraint resolver, and execution verifier**.
  - **AI Coding Agent Example:** When implementing a new Android `VpnService` packet filter, the agent proposes an architectural delta; the PIASEA *prakriyā* engine validates and transforms it step-by-step—binding `@NetworkOrVpnOp` (*saṃjñā*), checking coroutine dispatcher rules (*utsarga*), applying manifest/permission invariants (*nitya*), stripping temporary analysis markers (*it*-lopa), and running linear post-edit verification (*Tripadī*: `assembleDebug` + `testDebugUnitTest`).

---

### 1.3 Inter-Concept Dependency Graph

```
[Adhikāra: Explicit Scope Headers] ──injects context──▶ [Sūtra: Typed Rules]
                                                              │
[Anuvṛtti: Explicit DAG Inheritance] ──inherits fields───────▶│
                                                              ▼
[Utsarga (Default)] ◀──subsumed & blocked by── [Apavāda (Exception)]
         │                                              │
         └──────────────────────┬───────────────────────┘
                                ▼
              [Conflict Resolution & Paribhāṣā]
       (Precedence Lattice + Phase 1/Phase 2 Stratification)
                                │
                                ▼
              [Prakriyā: Auditable Derivation Engine]
        (Deterministic State Transitions + Provenance Log)
```

---

## Deliverable 2: Concept-to-Software-Engineering Mapping Table

| Pāṇinian Concept | Verified Grammatical Role | Proposed PIASEA Role | Problem Solved in Autonomous SE | Representation / Data Structure | Key Limitation / Non-Mapping Warning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Sūtra** (6 types + *it*) | Compressed, typed rule (*saṃjñā, paribhāṣā, vidhi, niyama, atideśa, adhikāra*) with deletable *it* tags | Atomic, typed policy/rewrite unit with non-emitted metadata tags | Eliminates sprawling, contradictory prose prompts | Typed YAML/JSON AST rule record + ephemeral taint/tag map | **Do not mimic syllable brevity (*lāghava*)**; readability beats compression in SE |
| **2. Adhikāra** | Governing heading projecting scope across a rule span (`1.3.11`, `3.1.1`) | Hierarchical scope envelope (repo, language, layer, phase) | Stops repetitive precondition boilerplate across rules | Explicit `ScopeBlock` / `ContextEnvelope` with hard start/end bounds | Never use implicit accents (*svarita*); always materialize flattened view for devs |
| **3. Anuvṛtti** | Word/clause carryover across consecutive rules (`6.1.77` $\rightarrow$ `6.1.88`) | Explicit rule-to-rule field inheritance | Keeps rule families DRY without duplicating guards | Explicit `extends: parent_id` DAG resolved at compile time | **Reject positional carryover & frog-leaps**; file reordering would silently corrupt rules |
| **4. Utsarga** | Broad default rule (*sāmānya-śāstra*, `3.2.1`) | Baseline policy / default tool or code rule | Ensures safe default behavior across unseen inputs | Rule with `role: UTSARGA` and broad match predicate | Can over-apply if exceptions are not formally linked/indexed |
| **5. Apavāda** | Specific exception blocking *utsarga* (`3.2.3`, Paribhāṣā 63, Elsewhere Condition) | Modular, domain-subsuming override rule | Enables clean exception handling without editing base rules | Rule with `role: APAVADA` + verified domain subsumption over target `utsarga` | Partial overlaps (non-subset intersections) cannot auto-resolve; require compile error or tie-breaker |
| **6. Paribhāṣā** | Interpretive metarule (`1.1.49`, `1.1.50`, `1.1.66`, `1.1.67`) | Kernel semantics of the rule interpreter | Eliminates hidden/ad-hoc engine heuristics | Typed evaluator plugins (`ConflictResolver`, `TargetMatcher`, `SafetyGate`) | Cannot rely on informal *nyāya* ("common sense"); must be decidable code |
| **7. Rule Precedence & Conflict Resolution** | `1.4.2`, Paribhāṣā 38 hierarchy, `8.2.1` *Tripadī* stratification | Deterministic precedence lattice + 2-phase pipeline | Resolves competing agent rules deterministically | Lattice (`Utsarga < Local < Nitya < Apavāda`) + Phase 1/2 barrier + fail-closed tie detector | **Do not force-map** Rajpopat's "right-hand operand" to ASTs; use commutativity / fail-closed checks |
| **8. Prakriyā** | Stepwise derivation trace (*bhū + laṭ* $\rightarrow$ *bhavati*) | Auditable, replayable agent execution & verification trace | Replaces opaque LLM black-box edits with verifiable provenance | Event-sourced `DerivationTrace` (State, Fired Rule ID, Conflict Log) | LLM still needed for creative *vivakṣā* (semantic intent); *prakriyā* governs, not replaces, synthesis |

---

## Deliverable 3: Proposed Formal Rule Schema (PIASEA-RL v0.1)

The schema below is an **engineering hypothesis** designed to capture the structural strengths of Pāṇini’s *Aṣṭādhyāyī* while fixing its transmission ambiguities (explicit scopes, DAG inheritance instead of positional *anuvṛtti*, and fail-closed conflict checking).

```yaml
# PIASEA Rule Language (PIASEA-RL v0.1) — Formal Schema (Conceptual JSON-Schema / YAML Specification)
$schema: "https://piasea.local/schemas/rule-v0.1.json"
type: object
required: [id, kind, phase, adhikara_scope, condition, action, provenance]
properties:
  id:
    type: string
    pattern: "^[A-Z0-9_-]+$" # e.g., "SAMJNA-NET-CALL", "APAVADA-PNPM-SANDBOX"
  kind:
    type: string
    enum:
      - SAMJNA      # Definition / predicate binding (returns boolean or tag)
      - PARIBHASHA  # Engine metarule / evaluator directive
      - VIDHI       # Operational transformation or tool directive
      - NIYAMA      # Exclusive restriction / invariant gate (blocks disallowed states)
      - ATIDESHA    # Property/constraint delegation ("treat X as Y")
      - ADHIKARA    # Scope header block (governs child rules)
  role:
    type: string
    enum: [UTSARGA, APAVADA, NITYA, ANTARANGA, STANDARD]
    default: STANDARD
  phase:
    type: string
    enum:
      - PHASE_1_SAPADASAPTADHYAYI  # Convergent planning, design, & code-transform rules (may feed each other up to bounded fixpoint)
      - PHASE_2_TRIPADI            # Strictly linear, unidirectional verification/lint/format pipeline (invisible to Phase 1)
  order_index:
    type: integer
    description: "Required for PHASE_2_TRIPADI linear execution; ignored for tie-breaking in PHASE_1 unless explicitly declared."
  adhikara_scope:
    type: object
    required: [domain]
    properties:
      domain: { type: string }          # e.g., "workspace:CleanStream", "tool:run_command"
      languages: { type: array, items: { type: string } }
      exclude_paths: { type: array, items: { type: string } }
      lifecycle: { type: string }       # e.g., "pre_edit", "tool_dispatch", "post_edit", "pre_commit"
  anuvrtti_inherits:
    type: array
    items:
      type: object
      required: [from_rule, fields]
      properties:
        from_rule: { type: string }     # Explicit DAG parent ID (NO positional carryover)
        fields: { type: array, items: { type: string } }
  it_markers:
    type: array
    items: { type: string }             # Ephemeral analysis tags stripped before final output emission
  condition:
    type: object
    description: "Decidable predicate AST over repo state, tool call, or code AST."
  overrides:
    type: array
    items: { type: string }             # For APAVADA: explicit UTSARGA IDs whose domain this rule carves out (checked statically)
  asarupa_exclusive:
    type: boolean
    default: true                       # Inspired by 3.1.94: true => strict blocking (bādhaka); false => optional alternative
  action:
    type: object
    required: [op]
    properties:
      op: { type: string }              # DEFINE_PREDICATE, REQUIRE, FORBID, REWRITE_TOOL_ARG, DELEGATE_TRAIT, etc.
      params: { type: object }
  provenance:
    type: object
    required: [origin, rationale]
    properties:
      origin: { type: string, enum: [USER_RULE, SYSTEM_INVARIANT, PROJECT_SPEC] }
      rationale: { type: string }
```

---

## Deliverable 4: 12 Proposed Example Rules (Engineering Adaptations)

> [!IMPORTANT]
> Every rule below is a **PROPOSED ENGINEERING ADAPTATION** for PIASEA—**not** a genuine Pāṇinian *sūtra*. Sanskrit names in parentheses indicate the *structural inspiration* only.

### 1. `ADHIKARA-CLEANSTREAM-CORE` *(Type: `ADHIKARA` — Governing Scope)*
```yaml
id: ADHIKARA-CLEANSTREAM-CORE
kind: ADHIKARA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope:
  domain: "workspace:CleanStream"
  languages: ["kotlin", "xml", "kts"]
  lifecycle: "pre_edit"
condition: { repo_package_prefix: "com.viru.cleanstream" }
action:
  op: EXPORT_SCOPE
  params: { governs_rules: ["SAMJNA-BLOCKING-IO", "VIDHI-OFFLOAD-IO", "NIYAMA-NO-SILENT-CATCH"] }
provenance: { origin: USER_RULE, rationale: "Establishes Android/Kotlin scope without repeating workspace predicates." }
```

### 2. `SAMJNA-BLOCKING-IO` *(Type: `SAMJNA` — Definition Rule)*
```yaml
id: SAMJNA-BLOCKING-IO
kind: SAMJNA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "workspace:CleanStream", languages: ["kotlin"], lifecycle: "pre_edit" }
anuvrtti_inherits: [{ from_rule: ADHIKARA-CLEANSTREAM-CORE, fields: [condition] }]
it_markers: ["it:taint_blocking_io"]
condition:
  any_call_in: ["VpnService.protect", "DatagramSocket", "Socket", "DnsResolver", "File.readText", "PackageManager.getInstalledPackages"]
action:
  op: DEFINE_PREDICATE
  params: { tag: "BlockingOrVpnIO" }
provenance: { origin: USER_RULE, rationale: "Defines a reusable technical predicate analogous to vṛddhi (1.1.1)." }
```

### 3. `VIDHI-OFFLOAD-IO` *(Type: `VIDHI` — Operational Rule)*
```yaml
id: VIDHI-OFFLOAD-IO
kind: VIDHI
role: UTSARGA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "workspace:CleanStream", languages: ["kotlin"], lifecycle: "pre_edit" }
condition:
  has_predicate: "BlockingOrVpnIO"
  caller_dispatcher_not_in: ["Dispatchers.IO", "CoroutineScope(Dispatchers.IO)"]
action:
  op: REQUIRE_WRAPPER
  params: { wrapper: "withContext(Dispatchers.IO)", fail_on_main_thread: true }
provenance: { origin: USER_RULE, rationale: "Operational rule mandating IO offloading for tagged calls." }
```

### 4. `NIYAMA-NO-SILENT-CATCH` *(Type: `NIYAMA` — Restriction / Safety Invariant)*
```yaml
id: NIYAMA-NO-SILENT-CATCH
kind: NIYAMA
role: NITYA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "workspace:CleanStream", languages: ["kotlin"], lifecycle: "pre_edit" }
condition: { ast_node: "CatchBlock" }
action:
  op: FORBID_EMPTY_OR_SWALLOW
  params: { require_action: ["log_with_context", "rethrow", "return_typed_result_failure"] }
provenance: { origin: USER_RULE, rationale: "Invariant restriction blocking silent exception swallowing." }
```

### 5. `ATIDESHA-SUBAGENT-GENERATED-CODE` *(Type: `ATIDESHA` — Extension / Analogy Rule)*
```yaml
id: ATIDESHA-SUBAGENT-GENERATED-CODE
kind: ATIDESHA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "workspace:CleanStream", lifecycle: "pre_edit" }
condition: { actor_type: "subagent", output_kind: "code_patch" }
action:
  op: DELEGATE_CONSTRAINTS
  params: { treat_as_origin: "coordinator_direct_edit", apply_all_rules_in: "ADHIKARA-CLEANSTREAM-CORE" }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Inspired by 1.1.56 (sthānivad): subagent patches inherit all parent invariants." }
```

### 6. `UTSARGA-SANDBOX-FIRST` *(Type: `VIDHI` / `UTSARGA` — General Default)*
```yaml
id: UTSARGA-SANDBOX-FIRST
kind: VIDHI
role: UTSARGA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "tool:run_command", lifecycle: "tool_dispatch" }
condition: { tool: "run_command" }
action:
  op: SET_TOOL_ARG
  params: { BypassSandbox: false }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Broad default: execute all shell commands inside standard sandbox." }
```

### 7. `APAVADA-PNPM-INSTALL-WINDOWS` *(Type: `VIDHI` / `APAVADA` — Specific Exception)*
```yaml
id: APAVADA-PNPM-INSTALL-WINDOWS
kind: VIDHI
role: APAVADA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "tool:run_command", lifecycle: "tool_dispatch" }
anuvrtti_inherits: [{ from_rule: UTSARGA-SANDBOX-FIRST, fields: [condition.tool] }]
overrides: ["UTSARGA-SANDBOX-FIRST"]
asarupa_exclusive: true
condition:
  os: "windows"
  binary: "pnpm"
  subcommand_in: ["install", "add", "remove", "update", "dlx", "create"]
action:
  op: SET_TOOL_ARG
  params: { BypassSandbox: true }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Proper subset exception carving out Windows pnpm package-mutation commands." }
```

### 8. `APAVADA-POWERSHELL-NO-POSIX-CHAIN` *(Type: `NIYAMA` / `APAVADA` — Shell Syntax Rule)*
```yaml
id: APAVADA-POWERSHELL-NO-POSIX-CHAIN
kind: NIYAMA
role: APAVADA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "tool:run_command", lifecycle: "tool_dispatch" }
condition: { os: "windows", shell: "powershell_5_1", command_matches_regex: "(&&|\\|\\|)" }
action:
  op: REJECT_AND_REWRITE_HINT
  params: { message: "Use ';' and check $LASTEXITCODE or $? in PowerShell 5.1." }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Prevents bash chaining syntax from failing in Windows PowerShell 5.1." }
```

### 9. `PARIBHASHA-MINIMAL-DIFF-MATCH` *(Type: `PARIBHASHA` — Nearest Substitute Metarule)*
```yaml
id: PARIBHASHA-MINIMAL-DIFF-MATCH
kind: PARIBHASHA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "global:refactor_selection", lifecycle: "pre_edit" }
condition: { candidate_patches_count_gt: 1 }
action:
  op: SELECT_NEAREST_CANDIDATE
  params:
    metrics_priority: ["preserves_unrelated_comments", "smallest_ast_delta", "preserves_public_api"]
provenance: { origin: USER_RULE, rationale: "Inspired by 1.1.50 (sthāne 'ntaratamaḥ): pick minimal, comment-preserving patch." }
```

### 10. `PARIBHASHA-FAIL-CLOSED-TIE` *(Type: `PARIBHASHA` — Ambiguity Resolution Metarule)*
```yaml
id: PARIBHASHA-FAIL-CLOSED-TIE
kind: PARIBHASHA
phase: PHASE_1_SAPADASAPTADHYAYI
adhikara_scope: { domain: "global:conflict_resolver", lifecycle: "any" }
condition: { competing_rules_same_precedence_rank: true, targets_overlap: true }
action:
  op: HALT_AND_ESCALATE
  params: { escalate_to: "user_clarification", forbid_silent_file_order_tiebreak: true }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Replaces fragile file-order tie-breaking with deterministic fail-closed escalation." }
```

### 11. `TRIPADI-01-STRIP-IT-MARKERS` *(Type: `VIDHI` — Phase 2 Linear Step 1)*
```yaml
id: TRIPADI-01-STRIP-IT-MARKERS
kind: VIDHI
phase: PHASE_2_TRIPADI
order_index: 10
adhikara_scope: { domain: "global:post_edit", lifecycle: "post_edit" }
condition: { artifact_has_ephemeral_tags: true }
action:
  op: STRIP_ANALYSIS_METADATA
  params: { target_markers: ["it:taint_blocking_io"] }
provenance: { origin: SYSTEM_INVARIANT, rationale: "Mirrors 1.3.9 (tasya lopaḥ) inside Tripadī: clean internal markers before build." }
```

### 12. `TRIPADI-02-GRADLE-VERIFY` *(Type: `NIYAMA` — Phase 2 Linear Step 2)*
```yaml
id: TRIPADI-02-GRADLE-VERIFY
kind: NIYAMA
phase: PHASE_2_TRIPADI
order_index: 20
adhikara_scope: { domain: "workspace:CleanStream", lifecycle: "pre_claim_done" }
condition: { modified_files_match: "**/*.{kt,java,xml,kts}" }
action:
  op: RUN_VERIFICATION_GATE
  params:
    commands: ["./gradlew testDebugUnitTest", "./gradlew assembleDebug"]
    invisible_to_phase_1: true
provenance: { origin: USER_RULE, rationale: "Unidirectional Tripadī verification gate; cannot trigger new Phase 1 feature rewrites unless failed." }
```

---

## Deliverable 5: Conflicts, Ambiguities, and Limitations

### 5.1 Philological & Formal Ambiguities in Pāṇinian Grammar (Not Yet Settled)
1. **Unresolved *Vipratiṣedha* (`1.4.2`) Debate:** The traditional/Joshi–Kiparsky consensus versus Rishi Rajpopat’s 2021/2022 reinterpretation (and Peter Scharf’s 2022 rebuttal) shows that even after 2,500 years, scholars disagree on whether `1.4.2` applies globally or locally and what *para* denotes. PIASEA should **not** gamble on an unsettled philological hypothesis; it should make precedence explicit in the schema.
2. **Implicit Boundaries (*Pratijñāsvaritāḥ* & *Maṇḍūkapluti*):** Because *svarita* accents marking *adhikāra* were lost in transmission and *anuvṛtti* occasionally leaps over rules, reconstructed scopes sometimes vary between commentaries (*Kāśikā* vs *Siddhānta-Kaumudī*). Software rule systems cannot tolerate implicit boundary guessing.

### 5.2 Architectural Limitations in Autonomous Software Engineering
1. **Open-Ended Semantic Synthesis vs. Closed Morphology:** Sanskrit *prakriyā* derives surface strings from finite lexicons (*Dhātupāṭha*) and closed inflectional paradigms. Autonomous software engineering must synthesize novel algorithms, UI layouts, and architectures from ambiguous human intent. A Pāṇinian engine **cannot write novel business logic alone**; it must sit as a **deterministic governance, constraint-validation, and execution-trace layer** around a stochastic LLM planner.
2. **Partial Overlap ("Diamond") Conflicts:** *Apavāda > Utsarga* only works cleanly when one rule’s domain is a **strict subset** of the other’s. In real codebases, two specialized rules frequently intersect partially (e.g., *Kotlin coroutine rules* $\cap$ *Android parcelable rules*). Without static subsumption checking at rule-compile time, overlapping rules create silent non-determinism.
3. **Readability vs. *Lāghava*:** Pāṇinian compression makes individual *sūtras* nearly opaque without a commentary (*vṛtti*). In collaborative engineering teams, every rule must be self-explanatory when rendered (via an automatic "expanded view" resolving all *adhikāra* and *anuvṛtti* fields).
4. **Fixpoint & Termination Risks in Phase 1:** Allowing mutual feeding among Phase 1 (*Sapādasaptādhyāyī*) rewrite rules risks cyclic non-termination (`Rule A` triggers `Rule B`, which re-enables `Rule A`). PIASEA must enforce cycle detection, monotonic progress metrics, or a strict step budget, reserving `PHASE_2_TRIPADI` for guaranteed terminating linear checks.
5. **Performance & Context Cost:** Evaluating hundreds of AST/file-level rules on every small agent step can add latency. Rules should be indexed by `adhikara_scope` and `lifecycle` hook so only relevant rules are evaluated per transition.

---

## Deliverable 6: References and Verified Source Links

### Primary Sanskrit Texts & Translations
1. **Pāṇini**, *Aṣṭādhyāyī* (sūtras `1.1.1`, `1.1.3`, `1.1.49`, `1.1.50`, `1.1.56`, `1.1.66`, `1.1.67`, `1.3.2`, `1.3.3`, `1.3.8`, `1.3.9`, `1.3.11`, `1.3.78`, `1.4.1`, `1.4.2`, `2.2.38`, `3.1.1`, `3.1.2`, `3.1.68`, `3.1.91`, `3.1.94`, `3.2.1`, `3.2.3`, `3.2.123`, `3.4.78`, `6.1.77`, `6.1.78`, `6.1.84`, `6.1.87`, `6.1.88`, `6.1.108`, `7.3.84`, `8.2.1`). Digitized reference portal: *Ashtadhyayi.com* — [https://ashtadhyayi.com/](https://ashtadhyayi.com/)
2. **Nāgeśa Bhaṭṭa (Nāgojībhaṭṭa)**, *Paribhāṣenduśekhara* (esp. Paribhāṣās 38 & 63), edited and translated by **Franz Kielhorn** (Bombay Sanskrit Series, 1874). Digitized via Internet Archive: [https://archive.org/](https://archive.org/) (search: *Paribhashendusekhara Kielhorn 1874*).

### Modern Linguistics, Rule Ordering & Conflict-Resolution Literature
3. **Kiparsky, Paul (1973).** *"Elsewhere" in phonology*. In *A Festschrift for Morris Halle*, ed. Stephen R. Anderson & Paul Kiparsky.
4. **Kiparsky, Paul (1982).** *Some Theoretical Problems in Pāṇini's Grammar*. Poona: Bhandarkar Oriental Research Institute.
5. **Kiparsky, Paul (2009).** *On the Architecture of Pāṇini's Grammar*. In *Sanskrit Computational Linguistics*, LNCS Vol. 5402, Springer.
   - Author PDF (Stanford): [https://web.stanford.edu/~kiparsky/Papers/hyderabad.pdf](https://web.stanford.edu/~kiparsky/Papers/hyderabad.pdf)
   - Springer DOI: [https://doi.org/10.1007/978-3-642-00155-0_2](https://doi.org/10.1007/978-3-642-00155-0_2)
6. **Rajpopat, Rishi (2021/2022).** *In Pāṇini We Trust: Discovering the Algorithm for Rule Conflict Resolution in the Aṣṭādhyāyī*. PhD dissertation, University of Cambridge.
   - Cambridge Apollo Repository DOI: [https://doi.org/10.17863/CAM.80099](https://doi.org/10.17863/CAM.80099)
7. **Scharf, Peter M. (2022).** Critical Review of Rishi Rajpopat’s *In Pāṇini We Trust*. *The Sanskrit Library* (Dec 23, 2022).
   - Direct PDF: [https://sanskritlibrary.org/download/pms/scharf-ReviewOfRajpopat-InPaniniWeTrust.pdf](https://sanskritlibrary.org/download/pms/scharf-ReviewOfRajpopat-InPaniniWeTrust.pdf)

### Computer Science, Formal Grammars & Computational Sanskrit
8. **Staal, J. F. (1965).** *Euclid and Pāṇini*. *Philosophy East and West*, 15(2), 99–116.
9. **Ingerman, Peter Zilahy (1967).** *"Pāṇini–Backus Form" Suggested*. *Communications of the ACM*, 10(3), 137.
   - ACM DOI: [https://doi.org/10.1145/363162.363165](https://doi.org/10.1145/363162.363165)
10. **Huet, Gérard, Kulkarni, Amba, & Scharf, Peter (Eds.) (2009).** *Sanskrit Computational Linguistics* (1st & 2nd International Symposia), Springer LNAI Vol. 5402.
    - Springer DOI: [https://doi.org/10.1007/978-3-642-00155-0](https://doi.org/10.1007/978-3-642-00155-0)
    - Includes **Malcolm D. Hyman (2009)**, *"From Pāṇinian Sandhi to Finite State Calculus"*, pp. 253–265, DOI: [https://doi.org/10.1007/978-3-642-00155-0_10](https://doi.org/10.1007/978-3-642-00155-0_10)
11. **Kulkarni, Amba & Huet, Gérard (Eds.) (2009).** *Sanskrit Computational Linguistics* (3rd International Symposium), Springer LNCS Vol. 5406.
    - Springer DOI: [https://doi.org/10.1007/978-3-540-93885-9](https://doi.org/10.1007/978-3-540-93885-9)
12. **Gérard Huet — The Sanskrit Heritage Site:** [https://sanskrit.inria.fr/](https://sanskrit.inria.fr/)
13. **Amba Kulkarni — Samsaadhanii Platform (University of Hyderabad):** [https://samsaadhanii.uohyd.ac.in/](https://samsaadhanii.uohyd.ac.in/)

---

## Next Steps (Awaiting Review)
Once you review this research report, we can decide:
1. Whether to adopt the **two-phase (`PHASE_1_SAPADASAPTADHYAYI` / `PHASE_2_TRIPADI`)** engine split and **fail-closed tie-breaking** as PIASEA’s core architecture.
2. What target runtime / domain PIASEA will govern first (e.g., an autonomous coding-agent policy engine, a standalone rule compiler/validator, or CleanStream agent guardrails).
3. Formalizing the static conflict checker (subsumption verification for *apavāda* $\rightarrow$ *utsarga*) before writing any code.
