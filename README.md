# ERP Functional Specifications

Original, implementation-independent functional specifications for the business-domain modules of an
ERP system. Each module is specified so that it can be **developed, tested, and accepted
independently**.

**Status:** Baseline complete — structurally verified; business review pending · **Last updated:** 2026-12-06

---

## 1. What This Repository Is

This repository captures **business requirements**, not software design. It answers questions such as:

- What business capabilities does the module provide, for which actors?
- What business rules, approvals, controls, and calculations govern it?
- What logical data must be retained, with which invariants and lifecycles?
- What algorithms and decision procedures must produce which results?
- What interfaces and events does it require or provide, and what happens when a peer is absent?
- What reports, reconciliations, and audit evidence does the business need?

It deliberately does **not** contain UI design, screen flows, technology choices, programming
languages, database schemas, API protocols, infrastructure, or vendor source code.

---

## 2. Modules

| ID | Directory | Module | Scope summary | Status |
|---|---|---|---|---|
| GL | `GeneralLedger` | General Ledger | Chart of accounts, journals, periods, allocations, close, statements | Draft — structurally verified |
| AP | `AccountsPayable` | Accounts Payable | Supplier invoices, matching, approvals, payments, withholding | Draft — structurally verified |
| AR | `AccountsReceivable` | Accounts Receivable | Customer invoices, receipts, credit, collections, write-off | Draft — structurally verified |
| CB | `CashAndBank` | Cash and Bank | Bank/cash accounts, execution, statements, reconciliation, liquidity | Draft — structurally verified |
| FA | `FixedAssets` | Fixed Assets | Asset register, depreciation, revaluation, impairment, disposal | Draft — structurally verified |
| HR | `HumanResources` | Human Resources | Organization, employee lifecycle, compensation, leave, time, talent | Draft — structurally verified |
| MC | `MultiCurrency` | MultiCurrency | Currencies, rates, conversion, revaluation, translation, exposure | Draft — structurally verified |
| PR | `Payroll` | Payroll | Gross-to-net, statutory deductions, payments, payslips, postings | Draft — structurally verified |
| PDC | `PostDatedCheques` | Post-Dated Cheques | Cheque register, custody, maturity, clearing, dishonour, discounting | Draft — structurally verified |

Each directory contains exactly one normative document: `SPEC.md`.

### Corpus at a glance

| Measure | Count |
|---|---:|
| Modules | 9 |
| Functional requirements | 493 |
| External interface contracts | 78 |
| Reports and inquiries | 161 |
| Configuration parameters | 198 |
| Unique public source URLs | 42 |
| Specification lines | ~51,400 |
| Specification words | ~450,000 |

All nine modules pass `_meta/tools/check_specs.py`. See `_meta/consistency-report.md` for the
cross-module verification, decisions, and remaining integration items.

---

## 3. Independence Principle

A module team must be able to build from its `SPEC.md` **without reading another module's
specification or the files in `_meta/`**. This is enforced as a normative rule (Standard §3,
SC-1…SC-8):

- Every external entity is defined locally as an **external entity view** with owner, fields,
  freshness, and fallback.
- Every cross-module interaction is a **local interface contract** with request/response data,
  business errors, idempotency, timing, a standalone stub, and conformance scenarios.
- Every external dependency is marked **Required** or **Optional**. Required peers still have stubs;
  Optional peers have defined **degraded modes**.
- Shared conventions (money, dates, exchange rates, statuses, account purposes) are restated locally
  and marked as shared definitions.
- Other specifications may be cited only as **informative** references, never as the definition of a
  normative requirement.
- Appendix C of each specification is a **standalone build checklist** listing everything needed to
  implement and accept the module in isolation.

Duplication across modules is intentional. Consistency is maintained by the shared dictionary and the
consistency review, not by making modules depend on one another.

---

## 4. Repository Layout

```
.
├── GeneralLedger/SPEC.md
├── AccountsPayable/SPEC.md
├── AccountsReceivable/SPEC.md
├── CashAndBank/SPEC.md
├── FixedAssets/SPEC.md
├── HumanResources/SPEC.md
├── MultiCurrency/SPEC.md
├── Payroll/SPEC.md
├── PostDatedCheques/SPEC.md
└── _meta/
    ├── specification-standard.md      # mandatory template, notation, quality bar
    ├── authoring-brief.md             # common instructions for authors
    ├── module-briefs.md               # per-module coverage checklists
    ├── shared-dictionary.md           # canonical names, events, account purposes
    ├── module-map.md                  # ownership and integration boundaries
    ├── glossary.md                    # canonical business terms
    ├── consistency-checks.md          # review procedure
    ├── consistency-report.md          # baseline cross-module verification and decisions
    └── tools/check_specs.py           # automated structural checks
```

`_meta/` is for authors and reviewers. It is not required by an implementation team.

---

## 5. Specification Format

Every `SPEC.md` follows the same structure:

1. Purpose, scope, actors, definitions.
2. Domain model: owned entities, external entity views, relationships, state machines, invariants.
3. Functional requirements grouped by business capability, with IDs, priorities, actors, rules, and
   acceptance criteria.
4. Business rules, calculation rules, validation rules, and an error catalog.
5. Algorithms in neutral pseudocode with worked examples.
6. End-to-end business processes.
7. External interfaces and self-containment: ownership boundary, inbound/outbound contracts, events,
   GL posting contract, degraded modes, contract test scenarios.
8. Reports and inquiries.
9. Controls, audit, compliance, SoD, approvals, reconciliation, retention.
10. Configuration parameters.
11. Edge cases and error handling.
12. Assumptions and open questions.
13. Sources and derivation notes.
14. Appendices: requirement index, local glossary, standalone build checklist.

Requirements use MoSCoW priority. Money is an exact decimal string with an ISO 4217 currency; dates
are ISO 8601; exchange rates are stated as 1 unit of `from` = rate units of `to`; posted journals are
immutable and corrected by reversal.

---

## 6. Method and Sources

Specifications are derived from:

- Public vendor user guides, help centers, administrator guides, and training material.
- Public standards: ISO 4217, ISO 3166, ISO 20022, IFRS/IAS, national GAAP, tax authority guidance.
- Accounting, payroll, HR, treasury, and ERP textbooks and professional guidance.
- Public forums, Q&A, and practitioner literature.
- First-principles domain analysis by the project team.

They are **not** derived from source code, repositories, decompiled artifacts, database schemas,
private APIs, leaked material, or vendor internal design documents. Text is paraphrased; short
quotations are attributed. Jurisdiction-specific rules are parameterized and dated. See Standard §13
and `consistency-checks.md` §6.

Each specification's §13 records the sources actually consulted and distinguishes sourced from
derived statements.

---

## 7. How to Review

1. Read the module specification end to end.
2. Run `python3 _meta/tools/check_specs.py`.
3. Apply the self-containment test: can you answer the five questions in Standard §3.2 using only the
   module's `SPEC.md`?
4. Recompute every worked example and verify every posting balances.
5. Check the module's interfaces against its peers for names, payloads, errors, idempotency, and
   timing.
6. Verify sources and the absence of copied text or source-code derivation.
7. Record the review using the template in `consistency-checks.md` §8.
8. Fix blockers and majors; approve only when the module is independently buildable and acceptable.

---

## 8. Conventions for Contributors

- Business domain only. If a statement describes a screen, a database, a protocol, or a technology,
  it does not belong here.
- One requirement per ID; one business decision per requirement; use "shall".
- Define terms, entities, statuses, events, and interfaces locally.
- State the rounding point, currency scale, and sign convention for every calculation.
- Show a worked example with real numbers for every algorithm and every posting template.
- Distinguish Required from Optional dependencies and define the degraded behavior.
- Never invent a citation. Never consult source code.
- Keep the specification self-contained even if that means repeating a shared definition.

---

## 9. Quality Gates

A module is approved only when:

- The automated structural check passes.
- The self-containment review passes with no normative cross-spec dependency.
- All worked examples and journals are arithmetically correct and balanced.
- Every Required interface has a stub and conformance scenarios; every Optional interface has a
  degraded mode.
- Cross-module interfaces and events agree with peers.
- Sources are real and properly handled.
- A reviewer has recorded the decision in the review record.

---

## 10. Project Documents

| Document | Purpose |
|---|---|
| `_meta/specification-standard.md` | Normative rules for writing a module specification |
| `_meta/authoring-brief.md` | Common author instructions and process |
| `_meta/module-briefs.md` | Minimum coverage guidance per module |
| `_meta/shared-dictionary.md` | Canonical names, conventions, events, account purposes |
| `_meta/module-map.md` | Ownership boundaries and integration edges |
| `_meta/glossary.md` | Canonical business terms |
| `_meta/consistency-checks.md` | Review and verification procedure |
| `_meta/consistency-report.md` | Baseline cross-module verification, decisions, and integration items |
| `_meta/tools/check_specs.py` | Automated structural checker |

---

## 11. Current Status and Next Steps

The baseline covers all nine modules. Structural and self-containment checks pass, and the main
cross-module accounting boundaries have been aligned:

- GL error catalogue alignment across AP, AR, FA, PR, and PDC.
- Bank-leg ownership: the transaction module posts the bank leg; PDC owns the bank leg of cheque
  clearing; CB posts only ancillary bank effects.
- AR/PDC recognition bases (`AT_RECEIPT`, `AT_DEPOSIT`, `AT_CLEARANCE`) and clearing accounts.
- GL PDC purposes and source document types.
- MC journal entry types and source document types against GL.

Next steps:

1. Business-domain review and approval per module by the relevant finance/HR/payroll owner.
2. Joint integration tests for the AP/PDC, AR/PDC, PDC/CB/GL, PR/GL, and MC/GL chains.
3. Resolve the remaining integration items in `_meta/consistency-report.md` §6, notably HR's
   labor-dimension and bank-verification provider contracts, and PDC discounting policy.
4. Re-verify sources and jurisdiction rules at the next release.

No module is marked approved; all are `Draft` at version 1.0.0.

---

## 12. License and Use

The specifications are original project work. They may reference public vendor documentation for
context, but they do not reproduce vendor source code or proprietary implementation details. Any
third-party quotation remains subject to its original terms and is attributed in the relevant
specification. Jurisdiction-specific regulatory content is provided as parameterized business
configuration, not legal or tax advice.
