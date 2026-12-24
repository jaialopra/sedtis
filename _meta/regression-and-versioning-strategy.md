# Regression, Versioning, and Temporal-Integrity Strategy

**Version:** 0.1.0  
**Date:** 2026-12-10  
**Status:** Proposal for decision; informative until approved  
**Scope:** How the project prevents regressions between implemented versions, what belongs in a
specification versus a test specification, and how past rules and past entries remain valid and
reproducible  
**Companion documents:** `_meta/specification-standard.md`, `_meta/ri18n-rl10n-design.md`,
`_meta/verification-protocol.md`, `_meta/artifact-nomenclature.md`

---

## 1. Short Answers

### 1.1 Are complete tests part of the specification?

**Acceptance criteria and contract test scenarios: yes.** They belong in the functional specification,
because they define what “correct” means.

**Complete unit, integration, functional, API, and UI test suites: no.** They belong to a separate
**test specification** and the implementation. Putting executable test suites in a business
specification makes it brittle, ties it to a language and framework, and confuses the business
contract with the test harness.

The right split is:

| Artifact | Contains | Does not contain |
|---|---|---|
| **Functional `SPEC.md`** | Acceptance criteria, invariants, worked examples, contract scenarios, error cases, regulatory evidence requirements | Test code, fixtures, mocks, coverage thresholds, CI configuration |
| **Test specification** (`TEST.md` or `design/<module>/TEST.md`) | Test levels, traceability matrix, fixtures, golden data, expected outputs, coverage and mutation targets, regression suite membership | New business rules |
| **Design specification** | Test seams, data structures, deterministic algorithms, interface contracts | Test cases that duplicate the spec |
| **Implementation** | Unit/integration/contract/UI tests, CI jobs | Business rules invented outside the spec |

“Complete” is not a finite property. A suite is complete **relative to a coverage model**: every FR,
BR, CALC, ALG, interface, event, report, and regulatory rule is traced to at least one test, and the
high-risk paths have property-based, differential, and historical-replay coverage.

### 1.2 Can past specifications be overridden?

**No.** Once a specification version is approved and implemented, it is **frozen**. It is never edited
in place. A new version supersedes it; the old version remains archived and reproducible. A correction
is a new version (patch/minor/major) with a changelog and, where behavior changes, a migration and
restatement plan.

**Historical entries remain governed by the rules in force when they were made.** This is the
effective-dated/bitemporal principle already used by RIN/RLN/JUR: a transaction stores the rule pack,
binding set, calculation version, and evidence hash it used. A later rule change must not silently
reinterpret it.

### 1.3 What does “only future entries” mean?

The phrase is ambiguous. There are two different controls:

- **Prospective rule application:** a new rule applies only to entries dated on or after its effective
  date. This is the recommended default.
- **Future-dated transaction restriction:** whether an entry may carry a business date in the future
  (for example, a post-dated invoice or a future roster). This is a separate policy.

Do not conflate them. You can allow future-dated **rules** while disallowing future-dated
**transactions**, and vice versa. The policy needs an explicit decision (see §9).

---

## 2. The Core Model: Three Time Axes

Every regulated business fact needs three time coordinates:

| Axis | Question | Stored as |
|---|---|---|
| **Valid time** | When is the rule or fact legally/business effective? | `valid_from`, `valid_to` |
| **Knowledge time** | When did the organization know it? | `known_as_of`, `recorded_at` |
| **Release time** | When was the pack/software version activated? | `released_at`, `pack_version` |

A historical entry is reproducible only when all three are stored, plus the exact rule/binding/
calculation version and an evidence hash. This is the same coordinate system as
`_meta/ri18n-rl10n-design.md` §3–§5.

### 2.1 What a transaction must snapshot

At posting or approval, store:

- Rule pack ID and version.
- Binding set / variation-point versions.
- Calculation/algorithm version.
- Tax/statutory rate and effective date.
- Layout/document version, where output is statutory.
- Jurisdiction path and context hash.
- Inputs, outputs, rounding, and evidence hash.
- Actor, approval, and timestamp.

A later re-run uses the snapshot, not “today’s rules.” A re-run that uses current rules is a
**restatement**, not a reproduction, and must be labelled as such.

---

## 3. Regression Prevention Architecture

No test suite can prove the absence of regressions. The goal is to make regressions **detectable,
localized, and reversible** before they reach production.

### 3.1 Test layers

| Layer | What it protects | Owner | Gate |
|---|---|---|---|
| **Unit** | Functions, calculations, state transitions | Module team | Every commit |
| **Property-based** | Invariants (balance, conservation, monotonicity, idempotency) | Module team | Every commit / nightly |
| **Contract** | `EXT-*` interfaces, event schemas, consumer expectations | Producer + consumer | Every interface change |
| **Integration** | Module-to-module flows, database, queues | Integration team | Every merge |
| **Functional/E2E** | `PROC-*` end-to-end processes | QA + business | Release candidate |
| **API** | Request/response, errors, idempotency, pagination, auth | API owner | Every API change |
| **UI** | Screen behavior, accessibility, visual regression | UX/QA | If UI is in scope |
| **Migration** | Schema/data preservation, forward/backward, idempotency | Platform/data | Every migration |
| **Regulatory conformance** | Rule pack, as-of date, statutory output, filing evidence | Regulatory + QA | Every pack release |
| **Performance/security** | Budgets, load, penetration, dependency risk | Platform/security | Release candidate |

### 3.2 The regression suite

A release regression suite should include:

1. **Golden historical corpus** — representative transactions across modules, jurisdictions, dates,
   currencies, and edge cases, with expected outputs.
2. **Replay** — run the old and new engine on the same inputs; compare outputs, rounding, postings,
   reports, and evidence.
3. **Differential testing** — compare old vs new on a large sample; every difference is classified as
   intended, bug, or acceptable rounding change.
4. **Snapshot tests** — statutory layouts, reports, e-invoices, payslips, statements; compare
   canonicalized output.
5. **Property tests** — debits = credits; stock conservation; no negative balance where prohibited;
   idempotent replay; monotonic sequences.
6. **Contract tests** — consumer-driven; a producer cannot break a consumer silently.
7. **Migration tests** — apply to a production-like snapshot; verify row counts, totals, hashes,
   referential integrity, and rollback/compensation.
8. **Chaos/failure tests** — duplicate events, out-of-order events, partial failures, retries,
   timeouts, offline devices.

### 3.3 CI/CD gates

- Deterministic checker, lint, and nomenclature lint.
- Unit + property + contract tests.
- Integration + migration tests.
- Regulatory conformance for changed rule packs.
- Coverage floor per module; no decrease.
- Mutation-score floor for critical calculations.
- No flaky test in the release gate; quarantine with an owner and expiry.
- Canary/shadow deployment for high-risk changes.
- Rollback plan and feature flag.

### 3.4 Test data and determinism

- Fixed clocks, IDs, and random seeds in tests.
- No production personal data in test fixtures; use synthetic data.
- Golden files are versioned and reviewed.
- Test data covers boundary values, nulls, duplicates, out-of-order events, and cross-jurisdiction
  cases.

---

## 4. Specification Lifecycle and Immutability

### 4.1 States

```text
Draft → In Review → Approved → Frozen/Implemented → Superseded → Retired
```

- **Draft:** may change freely.
- **In Review:** change-controlled; reviewers see a stable version.
- **Approved:** signed off; no semantic edits without a new version.
- **Frozen/Implemented:** tagged; archived; reproducible.
- **Superseded:** a newer version exists; old version remains readable.
- **Retired:** no longer supported; retained for audit and replay.

### 4.2 Version rules

| Change | Version | Example |
|---|---|---|
| Typo, formatting, clarification with no behavior change | Patch | 2.0.1 |
| Additive requirement, new optional interface, new report | Minor | 2.1.0 |
| Breaking behavior, ID/interface/event change, historical reinterpretation | Major | 3.0.0 |

A published version is **immutable**. Corrections are new versions. An erratum may annotate a frozen
version, but it must not rewrite the original text.

### 4.3 Compatibility contract

Every module publishes:

- What is stable (IDs, interfaces, events, report grain, calculation semantics).
- What may change in a minor version (additive fields, new optional parameters).
- What requires a major version (removal, rename, semantic change, changed rounding).
- Deprecation window and migration path.
- Consumer expectations: ignore unknown fields, tolerate additive events, pin major versions.

### 4.4 Freeze evidence

When a version is frozen, record:

- Spec version and hash.
- Implemented artifact versions.
- Test evidence and coverage.
- Conformance runs.
- Known limitations and open questions.
- Approvals (business, architecture, legal where relevant).

---

## 5. Temporal Integrity: Past Entries Stay Valid

### 5.1 The rule

**A past entry is interpreted under the rules, versions, and context that were valid when it was
made — not under today’s rules.**

This requires:

- Effective-dated rules (`valid_from`, `valid_to`).
- Knowledge-dated records (`known_as_of`).
- Snapshot of the rule/binding/pack version on the transaction.
- As-of resolution that refuses to use a rule not yet known or not yet effective.
- Immutable audit and evidence.

### 5.2 Append-only, not overwrite

- Ledgers and statutory records are append-only.
- Corrections are reversals/adjustments linked to the original, not in-place edits.
- Status changes are events, not destructive updates.
- Deletion is a retention/disposal action with evidence, not a silent `DELETE`.
- Temporal tables keep history rows; current views select the valid version.

### 5.3 Retroactive changes

A retroactive law change is real. Do not mutate history. Instead:

1. Record the new rule with its retroactive effective date and knowledge date.
2. Create a **restatement** linked to the original transaction, with reason and legal basis.
3. Keep the original and the restatement; reports show both or the approved restated view.
4. Require approval and evidence.
5. Never silently replace the original result.

### 5.4 Future-dated entries

Decide separately:

- **Future-dated rules:** allowed with effective dates; activation controlled.
- **Future-dated transactions:** allowed only within a configured window, with approval, or
  disallowed entirely.
- **Backdated transactions:** allowed only within a configured window and with evidence; never
  silently change a closed period.

### 5.5 Migration and backfill

- Schema migrations preserve history; no destructive backfill that changes past meaning.
- Backfills are versioned, reversible, and provenance-recorded.
- A migration that would change historical results is a **major** change and requires restatement.
- Test migrations on a production-like snapshot; compare totals and hashes.

---

## 6. Traceability: The Glue

Maintain a machine-readable matrix:

| From | To | Evidence |
|---|---|---|
| FR | Design artifact(s) | `design/<module>/traceability.csv` |
| FR/BR | Test case(s) | Test ID and result |
| CALC/ALG | Worked example and property test | Expected output |
| EXT | Contract test | Producer/consumer run |
| RPT | Snapshot test | Canonical output |
| CFG | Configuration test | Effective-date case |
| Regulatory rule | Source, pack version, conformance run | Evidence hash |

Rules:

- Every FR has at least one test.
- Every test cites an FR/BR/ALG/EXT/RPT.
- Every regulatory rule has a source and a conformance run.
- The matrix is generated, not hand-maintained.
- A release gate checks for orphan FRs and orphan tests.

---

## 7. Release and Rollback

- **Release train:** versioned specs, migrations, tests, and evidence move together.
- **Expand/contract migrations:** add new structures, dual-write/read, backfill, switch reads, remove
  old structures only after the compatibility window.
- **Feature flags:** separate deployment from activation; flags have owners and expiry.
- **Canary/shadow:** run the new version on a sample or in parallel; compare outputs.
- **Rollback:** tested, with data compatibility; a rollback must not lose entries created by the new
  version.
- **Post-release reconciliation:** totals, subledger-to-GL, stock, payroll, tax, and statutory outputs.

---

## 8. Metrics

- Test coverage by FR/BR/CALC/ALG/EXT, not only lines.
- Mutation score for critical calculations.
- Contract-test pass rate.
- Golden-corpus replay differences per release.
- Migration success and rollback time.
- Escaped defects per release.
- Regulatory conformance failures.
- Flaky-test rate and quarantine age.

---

## 9. Decisions Needed

| ID | Decision | Options | Recommended |
|---|---|---|---|
| **R1** | Are tests in the functional spec? | (a) Full suites; (b) acceptance criteria + contract scenarios only; (c) no tests | **(b)** Spec defines correctness; test spec defines execution |
| **R2** | Test artifact location | (a) `TEST.md` per module; (b) `design/<module>/TEST.md`; (c) central test repo | **(b)** Per-module test spec with a central strategy |
| **R3** | Spec freeze policy | (a) Editable forever; (b) freeze on approval; (c) freeze on implementation | **(c)** Freeze when implemented; approved versions are immutable |
| **R4** | Compatibility promise | (a) Strict backward compatibility; (b) semver + deprecation; (c) no promise | **(b)** Semver with a published deprecation window |
| **R5** | Retroactive law changes | (a) Mutate history; (b) restatement with original retained; (c) reject | **(b)** Restatement, never overwrite |
| **R6** | Future-dated transactions | (a) Allow freely; (b) allow with window/approval; (c) disallow | **(b)** Controlled window + approval; confirm |
| **R7** | Golden corpus | (a) Synthetic only; (b) anonymized production sample; (c) both | **(c)** Both, with privacy controls |
| **R8** | Coverage target | (a) Line coverage; (b) FR/BR traceability + mutation score | **(b)** Traceability + mutation score for critical paths |
| **R9** | UI tests | (a) In scope now; (b) defer until UI stage | **(b)** Defer; functional spec excludes UI |
| **R10** | Event sourcing vs temporal tables | (a) Event sourcing; (b) temporal tables; (c) hybrid | **Decide at architecture stage**, based on audit/replay needs |

---

## 10. My Take on the Approach

1. **Treat the specification as a versioned contract, not a living document.** Freeze on
   implementation; supersede, never overwrite.
2. **Separate correctness from verification.** The spec defines acceptance criteria and contract
   scenarios; a test specification defines the suites, fixtures, coverage, and gates.
3. **Make time first-class.** Store valid time, knowledge time, release time, and the exact rule/
   calculation version on every regulated transaction. Without this, “no regression” is impossible to
   prove for historical entries.
4. **Build a golden historical corpus and replay it.** This is the single most valuable regression
   asset for an ERP with effective-dated regulations.
5. **Use contract tests and consumer-driven contracts.** Most regressions in modular ERPs are
   interface regressions, not unit-test regressions.
6. **Make migrations and restatements first-class.** Test them on production-like data; never let a
   migration silently change history.
7. **Gate releases on traceability, not just coverage.** Every FR/BR/CALC/ALG/EXT/RPT should have a
   test and evidence.
8. **Do not chase “complete” tests.** Chase traceable, risk-based, property-based, differential, and
   replayable tests.
9. **Keep rollback and canary real.** A release without a tested rollback is not a controlled release.
10. **Use independent review for the specs and the test strategy.** The authoring model should not be
    the sole verifier.

---

## 11. Questions for You

1. Did you mean “only future entries are **allowed**” or “future-dated entries are **disallowed**”?
   These are different policies; I recommend prospective rule application plus a controlled
   future-dating window.
2. Do you want a `TEST.md` per module, or a single central test strategy plus per-module traceability?
3. What is the compatibility promise: strict backward compatibility, or semver with a deprecation
   window?
4. How long must historical versions remain replayable — 7 years, 10 years, or statutory minimum per
   jurisdiction?
5. Are retroactive legal changes in scope? If yes, should the system keep both original and restated
   results, or only the restated view for filing?
6. Are future-dated transactions allowed (post-dated invoices, future rosters, scheduled payments)?
   If yes, what window and approval?
7. Is UI testing in scope now, or deferred until the UI stage?
8. What coverage/mutation targets do you want for critical calculations?
9. Do you want event sourcing, temporal tables, or a hybrid for historical reconstruction?
10. Who approves a spec freeze and a breaking change — architecture, business, legal, or a joint board?

---

## 12. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1.0 | 2026-12-10 | ERP Functional Specs project | Initial regression, versioning, temporal-integrity, and test-strategy proposal. |
