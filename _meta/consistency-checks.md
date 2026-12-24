# Specification Consistency Checks

**Version:** 1.1.0  
**Status:** Normative review procedure  
**Last updated:** 2026-12-07

This document defines how module specifications are checked for structural completeness, internal
integrity, self-containment, and cross-module consistency. It complements the authoring rules in
`specification-standard.md` and the canonical names in `shared-dictionary.md`.

The checker is an aid, not an oracle. Business correctness, arithmetic, and self-containment require
human reading.

---

## 1. Automated Structural Check

Run:

```bash
python3 _meta/tools/check_specs.py
```

The script checks each `SPEC.md` for:

| Check | What it verifies |
|---|---|
| Presence | The file exists in the expected module directory. |
| Front matter | `module_id`, `spec_version`, and `status` are present; `module_id` matches the directory. |
| Headings | Every mandatory heading from Standard §14 exists, in order. |
| Identifier definitions | Every `FR/BR/CALC/ALG/PROC/RPT/CFG/E/OQ` identifier mentioned is defined in the same file. |
| Requirement index | Every FR heading appears in Appendix A, and Appendix A lists no unknown FRs. |
| Duplicates | FR headings are unique. |
| Placeholders | No `TODO`, `TBD`, `FIXME`, `APPEND`, `placeholder`, or similar. |
| Interfaces | At least one interface block; each block declares direction, an idempotency position, a standalone stub, and conformance scenarios. |
| Events | Published and consumed event sections are non-empty. |
| Posting contract | §7.6 is non-empty. |
| Sources | §13.1 contains at least three URLs (warning below three) and an access date. |
| Volume | FR, algorithm, and report counts are within warning thresholds. |
| Self-containment signals | Flags normative-sounding references to other specs, `_meta/`, or the shared dictionary. |

The script exits non-zero if any **error** is found. Warnings require reviewer judgment.

**Limitations:** the script cannot detect wrong business rules, unbalanced postings hidden in prose,
duplicated IDs in prose, incorrect arithmetic, invented sources, or a contract that is locally
defined but semantically incompatible with a peer. Those are covered below.

---

## 2. Manual Structural Review

For each specification, read the whole file and confirm:

1. **Scope** — §1 in-scope/out-of-scope are explicit and business-domain only. No UI, technology,
   database, API protocol, or infrastructure requirements slipped in.
2. **Actors** — every actor is a business role with responsibilities, not a system component.
3. **Capabilities** — §3 covers the module brief without gaps between capabilities (for example,
   invoice → approval → payment → settlement → reversal).
4. **Requirement quality** — each FR has one business decision, a testable statement, priority,
   actors, rules, and at least one positive and one failure acceptance criterion.
5. **Calculations** — every formula has inputs, rounding point/mode, sign convention, edge cases, and
   a worked example.
6. **Algorithms** — every algorithm has inputs, outputs, preconditions, postconditions, steps, errors,
   and a worked example.
7. **Data** — every owned entity has fields, types, required flags, invariants, and lifecycle; every
   external entity has a local view, owner, freshness, and fallback.
8. **States** — every state has a business meaning; every transition has an event, guard, target, and
   side effects; terminal, cancel, and reverse paths are defined.
9. **Reports** — every report has a business question, grain, parameters, columns, totals, and
   reconciliation purpose. No layout.
10. **Controls** — SoD pairs, approval matrix, audit evidence, reconciliation, period controls, and
    retention are specified in business terms.
11. **Configuration** — every parameter has a scope, default, allowed values, business effect, and
    effective timing.
12. **Errors** — every business error has a condition, business message, and recovery path; error IDs
    are used consistently.

---

## 3. Self-Containment Review (Mandatory)

Apply the Standard §3.2 test. A reviewer who has read only this module's `SPEC.md` must be able to
answer the following without opening another file.

| # | Question | Evidence to find |
|---|---|---|
| SC-Q1 | What data does the module own, and what does it merely reference or snapshot? | §2.1, §2.2, §7.1 |
| SC-Q2 | For every external call: owner, request, response, failures, retries, and behavior when the peer is missing? | §7.2, §7.3, §7.7, §7.8 |
| SC-Q3 | What exact journals and events leave the module, with values, accounts, timing, and reversal? | §7.4, §7.6 |
| SC-Q4 | What does the module do in standalone/degraded mode? | §7.7 |
| SC-Q5 | How is each requirement accepted using stubs? | §7.8, Appendix C |

Additional checks:

- No normative statement says "see module X", "as defined in the shared dictionary", or "refer to
  `_meta/`".
- Every peer term is defined in the local glossary or an external entity view.
- Every Required peer has a stub description and at least three conformance scenarios.
- Every Optional peer has a degraded mode stating what is lost, what still works, how the actor is
  informed, what is retained, and whether the mode is production-allowed.
- Every shared convention used (money, dates, rate direction, statuses, account purposes) is restated
  locally and marked as a shared definition.
- Appendix C lists the complete build kit: owned data, stubs, test data, acceptance order, and
  out-of-scope items.

**Verdict:** if any answer requires another specification, the specification is not self-contained.
This is a blocker, regardless of how good the rest of the document is.

---

## 4. Arithmetic and Posting Review

For every worked example:

1. Recompute the result independently.
2. Check the currency scale (for example JPY 0, KWD 3).
3. Check the rounding point (line, document, payment, tax, payroll period).
4. Check the sign convention (debit positive/credit positive, gains positive/negative).
5. Check that debits equal credits in every journal example.
6. Check that settlement/allocation totals conserve the original amount.
7. Check that subledger control totals equal the posted journal totals.
8. Check that reversal examples exactly mirror the original.

For every posting template:

- Every line has an account purpose and an amount basis.
- The template states dimensions and the posting date.
- The template states whether the entry is generated at document posting, settlement, run, or close.
- The template states the reversal behavior.
- The template states the FX treatment and rounding residual.
- No template posts to an account owned by another module's purpose without a local mapping.

Common arithmetic defects to look for:

- Tax calculated on a tax-inclusive amount when the rule is tax-exclusive.
- Discount calculated on gross instead of net.
- Proration using calendar days when the policy says working days.
- FX difference calculated from the wrong rate (initial vs last revaluation vs settlement).
- Allocation residual assigned twice or lost.
- Payroll net pay that does not equal gross minus deductions.
- Depreciation that exceeds depreciable amount or goes below salvage.
- Reconciliation equation with the wrong sign for outstanding cheques.

---

## 5. Cross-Module Consistency Review

Use `_meta/shared-dictionary.md` and `_meta/module-map.md` as references. For each pair of modules
that integrate, compare both specifications.

### 5.1 Names and Values

- [ ] Entity and field names match for the same business fact (`gross_amount`, `posting_date`,
      `due_date`, `supplier_id`, `customer_id`, `legal_entity_id`).
- [ ] Status names and meanings match the canonical vocabulary, or the difference is explicit.
- [ ] Account purposes match the canonical catalog; no synonyms.
- [ ] Currency, date, rate, and rounding conventions match.
- [ ] Document number scopes and uniqueness rules do not conflict.

### 5.2 Interfaces

- [ ] Both sides define the same interface ID and version, or the consumer's local ID maps explicitly
      to the provider's.
- [ ] Request and response fields agree in name, type, required flag, and meaning.
- [ ] Error codes and failure behavior agree; the consumer knows what to do with each provider error.
- [ ] Idempotency keys agree and are unique at the stated scope.
- [ ] Timing and ordering agree (for example, post journal before marking the document posted).
- [ ] The provider's acceptance rules match the consumer's posting templates.
- [ ] Partial success and replay behavior agree.

### 5.3 Events

- [ ] Event names match the canonical catalog exactly.
- [ ] Payload fields exist in the producer's entity and are understood by the consumer.
- [ ] Ordering key and idempotency key agree.
- [ ] Consumer behavior for duplicate, out-of-order, and unknown events is defined.
- [ ] Event versioning and compatibility rules are stated.

### 5.4 Postings and Reconciliation

- [ ] The consumer's posting template balances and uses purposes the provider accepts.
- [ ] Control-account totals reconcile to subledger movements.
- [ ] Realized vs unrealized FX responsibility is not duplicated.
- [ ] Period close order and dependencies are consistent.
- [ ] Reversal responsibility is clear (originating module reverses its own entry).
- [ ] No module posts another module's event.

### 5.5 Independence

- [ ] Each module marks the peer Required or Optional consistently with the peer's own claims.
- [ ] A Required peer's stub exists on both sides.
- [ ] An Optional peer's degraded mode does not silently rely on the peer.
- [ ] Neither specification requires the other's document to be understood.

---

## 6. Source and Intellectual-Property Review

- [ ] Every URL in §13.1 was actually opened; the title and publisher are accurate.
- [ ] Access dates are present.
- [ ] No source code, repository, decompiled artifact, database schema reference, or private API is
      cited.
- [ ] Vendor text is paraphrased, not copied; any quotation is ≤25 words, marked, and attributed.
- [ ] Jurisdiction-specific values have jurisdiction and effective date.
- [ ] Derived statements are distinguished from sourced statements.
- [ ] No invented statistics, rates, thresholds, or citations.
- [ ] The specification does not present one vendor's internal design as a universal requirement.

---

## 7. Severity and Resolution

| Severity | Definition | Examples | Action |
|---|---|---|---|
| **Blocker** | Prevents independent development or acceptance; wrong accounting; unsafe control | Normative dependency on another spec; missing interface contract; unbalanced journal; absent approval/SoD; fabricated source | Must fix before approval |
| **Major** | Material gap or ambiguity in a core capability | Missing partial settlement; missing FX on payment; missing degraded mode; inconsistent event payload | Fix before approval or record an approved exception |
| **Minor** | Clarification, wording, non-normative inconsistency | Ambiguous term; missing example; report column unclear | Fix in next revision or note |

Resolution:

1. The author fixes blockers and majors and updates the revision history.
2. The consistency reviewer re-runs the automated check and re-reads the changed sections.
3. Cross-module disagreements are resolved in `shared-dictionary.md`, then restated in both modules
   in their next versions.
4. Approval is recorded only when no blockers remain and all majors are fixed or explicitly accepted.

---

## 8. Review Record

Use this template per module:

```text
Module: <ID> <Name>
Spec version: <x.y.z>
Reviewer: <role/name>
Date: <YYYY-MM-DD>

Automated check: PASS / FAIL (attach output)
Self-containment: PASS / FAIL
Arithmetic/postings: PASS / FAIL
Cross-module consistency: PASS / FAIL / N/A
Sources: PASS / FAIL

Blockers: <list or none>
Majors: <list or none>
Minors: <list or none>
Accepted exceptions: <list with authority>
Decision: Approved / Approved with conditions / Rejected
```

---

## 9. Periodic Project Checks

At each project milestone:

1. Run the automated checker across all modules.
2. Verify every module has a review record.
3. Compare the shared dictionary with all module restatements; resolve drift.
4. Verify the module map's Required/Optional classifications match each specification.
5. Re-verify a sample of sources and arithmetic examples.
6. Confirm no module has acquired a normative dependency on another specification.
7. Update the project README status table and revision history.
8. Record cross-module decisions and remaining integration items in `_meta/consistency-report.md`.

---

## 10. Regulatory Module Checks

Apply these additional checks to UPR, UEI, ZAT, SRC, VAT, GED, and any future regulatory module.

### 10.1 Legal and Regulatory Hygiene

- [ ] Every rate, threshold, deadline, document requirement, and filing rule has a **jurisdiction**,
      **effective-from date**, **source**, and **review date**.
- [ ] No rule is presented as universal across the GCC; country differences are explicit.
- [ ] Official sources are preferred; secondary sources are labelled and corroborated.
- [ ] No legal or tax advice is given; ambiguities are open questions for legal/tax review.
- [ ] No source code, repository, database schema, or vendor internal design is used.
- [ ] The specification states that it is business requirements, not a substitute for professional
      advice.

### 10.2 Country Coverage

- [ ] UAE: WPS, EOSB, GPSSA, ILOE, Emiratisation, e-invoicing, document rules as applicable.
- [ ] Saudi: ZATCA, GOSI, WPS/Mudad, EOSB, Qiwa/Nitaqat, document rules as applicable.
- [ ] Qatar, Bahrain, Oman, Kuwait: only the scope actually covered; no invented uniformity.
- [ ] VAT: country matrix includes UAE, Saudi, Bahrain, Oman, and explicitly Qatar/Kuwait
      "not implemented" where true at the baseline date.
- [ ] Each country row cites its source and says "verify current rule" where the rule is volatile.

### 10.3 Calculations and Evidence

- [ ] Worked examples cover the statutory formula, cap/floor, proration, and rounding.
- [ ] Refusal/rejection paths are defined (WPS shortfall, GOSI mismatch, ZATCA rejection, ASP
      rejection, VAT return error, expired document).
- [ ] Evidence is retained: submitted files, authority responses, certificates, approvals, document
      copies, and reconciliation.
- [ ] Effective-date changes do not rewrite historical calculations or submissions.
- [ ] No double posting: the regulatory module calculates/files/validates; PYR/ACR/ACP/GNL post.

### 10.4 Data Protection

- [ ] Employee documents, payroll data, taxpayer credentials, and CSIDs are classified and access
      controlled in business terms.
- [ ] Copies and identifiers are masked where full value is not required.
- [ ] Retention, legal hold, secure deletion, and data-subject request handling are specified.
- [ ] Cross-border storage/transfer restrictions are configuration and legal-review items.

---

## 11. Platform Conformance Checks

Apply to every module after the platform profile was fixed.

### 11.1 Exact decimals

- [ ] Every monetary, rate, quantity, percentage, tax, and hours value is an exact decimal.
- [ ] Java uses `BigDecimal`; no `float`, `double`, `Float`, or `Double` in the business numeric path.
- [ ] PostgreSQL uses `NUMERIC(p,s)`; no `money`, `real`, `double precision`, `float4`, or `float8`.
- [ ] JSON/interface money is a decimal string, never a JSON number.
- [ ] Rounding points, scale, and residual handling are stated.
- [ ] `BigDecimal` construction, comparison, and rounding follow the profile (`String` constructor,
      `compareTo`, `setScale(..., HALF_UP)`).

### 11.2 PostgreSQL

- [ ] PostgreSQL 16+ is the only supported database.
- [ ] `UUID`, `DATE`, and `TIMESTAMPTZ` are used for identifiers, dates, and event timestamps.
- [ ] JSONB is limited to optional extensible payloads; core keys/amounts are relational.
- [ ] No physical DDL or index design leaked into the functional sections; Appendix D is the only
      platform-specific section.

### 11.3 Tenancy

- [ ] Every tenant-scoped table has `tenant_id UUID NOT NULL`.
- [ ] Primary keys are `(tenant_id, id)`.
- [ ] Every natural unique key begins with `tenant_id`.
- [ ] Every composite foreign key includes `tenant_id`.
- [ ] Every tenant-scoped index leads with `tenant_id`.
- [ ] Events/interfaces carry `tenant_id`.
- [ ] Global reference tables are explicitly listed and justified.
- [ ] Two tenants can hold the same natural key without collision.
- [ ] Cross-tenant access tests fail closed.

### 11.4 Document checks

- [ ] Front matter declares `implementation_profile: postgresql-16` and `tenancy: tenant_id`.
- [ ] Appendix D exists and restates the exact-decimal, PostgreSQL, and tenancy rules.
- [ ] Appendix D lists representative natural keys with `tenant_id` first.
- [ ] Appendix D lists global exceptions.

---

## 12. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial consistency-check procedure. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added platform conformance checks for PostgreSQL, BigDecimal-equivalent decimals, and tenant_id-leading keys. |
