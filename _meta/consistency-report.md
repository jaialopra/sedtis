# Consistency and Integration Report

**Version:** 2.0.0  
**Date:** 2026-12-09  
**Status:** Structural verification complete; business-domain review pending  
**Scope:** Core nine module specifications and the project meta-documents. The GCC regulatory and
framework modules are covered by `_meta/gcc-regulatory-consistency-report.md`. The 26 planned
verticals under `verticals/` are planning placeholders, not modules, and are not counted.

---

## 1. Purpose

This report records the cross-module checks performed on the baseline, the decisions taken where
independently written specifications met, the fixes applied, and the remaining integration items. It
does not replace any module's `SPEC.md`; each module remains independently implementable.

---

## 2. Automated Verification

Command:

```bash
python3 _meta/tools/check_specs.py
```

Result: **all nine core modules PASS**; the 11 GCC expansion modules, the RI18n/RL10n framework
modules, and QPR/GDT/GEC/TNA also pass (see the companion report).

| Module | FRs | Interfaces | Reports | Config | Sources | Result |
|---|---:|---:|---:|---:|---:|---|
| GNL | 55 | 10 | 17 | 20 | 5 | PASS |
| ACP | 54 | 12 | 19 | 20 | 5 | PASS |
| ACR | 55 | 10 | 20 | 20 | 3 | PASS |
| CSB | 55 | 12 | 20 | 20 | 6 | PASS |
| FAS | 55 | 6 | 17 | 20 | 5 | PASS |
| HRS | 60 | 5 | 18 | 26 | 5 | PASS |
| MCR | 55 | 5 | 16 | 20 | 4 | PASS |
| PYR | 53 | 8 | 17 | 24 | 5 | PASS |
| PDC | 51 | 10 | 17 | 28 | 4 | PASS |
| **Total** | **493** | **78** | **161** | **198** | **42 unique URLs** | **PASS** |

The checker verifies: mandatory headings and order, front matter, identifier uniqueness and local
definition, Appendix A parity, no placeholders, interface-block labels, non-empty event and posting
sections, source counts, and self-containment signals.

All specifications also passed their authors' own checks: JSON blocks parse, table column counts are
consistent, referenced IDs resolve, and worked examples were recomputed.

---

## 3. Self-Containment Assessment

Every module specification:

- Defines its owned entities, external entity views, statuses, errors, account purposes, and
  glossary locally.
- Defines every peer interaction as a local contract with direction, Required/Optional
  classification, request/response, business errors, idempotency, timing, stub, data ownership, and
  conformance scenarios.
- Defines degraded/standalone modes for every optional peer, with retained data and production
  permission.
- Contains no normative dependency on another `SPEC.md` or on `_meta/`.
- Has an Appendix C standalone build checklist.

**Verdict:** the baseline satisfies the project's independence test. A module team can build and
accept its module against the local stubs before any peer exists.

---

## 4. Cross-Module Decisions and Fixes

### 4.1 GNL Error Catalogue Alignment

GNL's published catalogue is authoritative:

| Code | Meaning |
|---|---|
| GNL-E-001 | Journal unbalanced or incomplete |
| GNL-E-002 | Invalid ledger, account, or entry-type configuration |
| GNL-E-003 | Account blocked |
| GNL-E-004 | Duplicate source event with different content |
| GNL-E-005 | Account purpose not mapped |
| GNL-E-006 | Control movement mismatch |
| GNL-E-008 | Required dimension missing or invalid |
| GNL-E-009 | Period or ledger does not accept the posting |
| GNL-E-012 | Rate missing or invalid |
| GNL-E-024 | Control balance differs from certified subledger total |

ACP, ACR, FAS, PYR, and PDC interface text and conformance scenarios were aligned to these codes. ACP,
FAS, and PDC include local GNL error mapping tables; ACR and PYR describe the codes at point of use.

### 4.2 Bank-Leg Ownership and PDC Clearing

A single rule now applies across ACP, ACR, CSB, and PDC:

- The transaction-owning module posts the bank leg of its settlement.
- ACP posts `Dr AP_TRADE / Cr BANK_MAIN` for a normal supplier payment.
- ACR posts `Dr BANK_MAIN / Cr AR_TRADE` (or the unapplied-cash route) for a normal customer receipt.
- **PDC owns the bank leg of cheque clearing.** PDC posts `Dr BANK_MAIN / Cr PDC_RECEIVED_CLEARING`
  for a received cheque and `Dr PDC_ISSUED_CLEARING / Cr BANK_MAIN` for an issued cheque.
- When PDC is present, ACP posts `Dr AP_TRADE / Cr PDC_ISSUED_CLEARING` at issuance and ACR posts only
  its receivable and PDC-clearing sides; neither posts `BANK_MAIN` for the cheque.
- CSB posts only its own charges, interest, transfers, cash counts, reconciliation adjustments, and
  return legs through `BANK_TRANSIT`; it never re-posts a peer's bank leg.

This rule is recorded in `_meta/shared-dictionary.md` §4.2 and `_meta/module-map.md` §6.

### 4.3 ACR Recognition Bases Aligned with PDC

ACR now uses PDC's terminology and supports three bases:

| ACR basis | ACR posting | PDC posting |
|---|---|---|
| `AT_RECEIPT` | `Dr PDC_CHEQUE_IN_HAND / Cr AR_TRADE` at registration; no clearance entry | Deposit, clearing, and bank legs |
| `AT_DEPOSIT` | `Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE` at deposit | Clearing and bank legs |
| `AT_CLEARANCE` (default) | `Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE` at clearance | Clearing and bank legs on the same date |

Bounce handling:

- Before clearance under `AT_RECEIPT`: `Dr AR_TRADE / Cr PDC_CHEQUE_IN_HAND`.
- After clearance: `Dr AR_TRADE / Cr PDC_DISHONOURED`.
- PDC reverses its own bank/clearing entries and posts the dishonour and charges.

ACR's old `ON_RECEIPT`/`CLEARANCE` names and its "PDC absent only" restriction were replaced. ACR's
`AR_CHEQUES_IN_COLLECTION` remains only for the PDC-absent degraded mode.

### 4.4 GNL PDC Purposes and Source Types

GNL now accepts the purposes PDC requires:

`PDC_CHEQUE_IN_HAND`, `PDC_ENDORSEMENT_CLEARING`, `PDC_FEE_INCOME`, `PDC_LOCAL_RECEIVABLE`,
`PDC_LOCAL_PAYABLE`, in addition to `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`,
`PDC_DISHONOURED`, and `PDC_DISCOUNTING_LIABILITY`.

GNL's PDC source registration now includes: registration, deposit, clearing, bounce, endorsement,
replacement, cancellation, return, discount, fee, and FX document types. PDC-OQ-001 and PDC-OQ-002
are marked resolved.

### 4.5 MCR Journal Contract Alignment

MCR now emits GNL entry types `ADJUSTMENT` (revaluation or translation) and `REVERSAL`, with
`source_document_type` `REVALUATION_RUN` or `TRANSLATION_RUN`. GNL's per-source table was aligned to
those values and entry types. This removes a mismatch between MCR's worked journals and GNL's
acceptance rules.

### 4.6 External Error Expectations

FAS and HRS previously used provider-looking codes that the providers did not publish (for example
`GNL-E-201`, `ACP-E-001` in a different meaning). These are now namespaced as local expectations:

- FAS: `EXT-FAS-ACP-nnn`, `EXT-FAS-MCR-nnn`, `EXT-FAS-HRS-nnn`.
- HRS: `EXT-HRS-PYR-nnn`, `EXT-HRS-GNL-nnn`, `EXT-HRS-CSB-nnn`, `EXT-HRS-FAS-nnn`.

Each specification states that the provider publishes its own code and the adapter maps it to the
local expectation. This preserves self-containment without claiming a false provider catalogue.

### 4.7 Open Questions Reclassified

- CSB-OQ-001 (bank-leg ownership) now states the working rule.
- ACR-OQ-003 (ACR vs CSB bank leg) now states the working rule.
- PDC-OQ-003 (ACR joint `AT_RECEIPT`) is marked resolved with the ACR/PDC posting split.
- PDC-OQ-001 and PDC-OQ-002 are marked resolved by the GNL purpose/source-type extension.

---

## 5. Interface Aliases

Consumer and provider specifications intentionally use local interface identifiers. This table maps
the primary interactions. It is informative for integration testing and does not create a normative
dependency.

| Interaction | Consumer-side ID | Provider-side ID |
|---|---|---|
| ACP journal to GNL | `EXT-ACP-GNL-01` | `EXT-GNL-ACP-01` |
| ACR journal to GNL | `EXT-ACR-GNL-01` | `EXT-GNL-ACR-01` |
| CSB journal to GNL | `EXT-CSB-GNL-01` | `EXT-GNL-CSB-01` |
| FAS journal to GNL | `EXT-FAS-GNL-01` | `EXT-GNL-FAS-01` |
| PYR journal to GNL | `EXT-PYR-GNL-01` | `EXT-GNL-PYR-01` |
| PDC journal to GNL | `EXT-PDC-GNL-01` | `EXT-GNL-PDC-01` |
| MCR journal to GNL | `EXT-MCR-GNL-01` | `EXT-GNL-MCR-01` |
| ACP rate lookup | `EXT-ACP-MCR-01` | `EXT-MCR-RATE-01` |
| ACR rate lookup | `EXT-ACR-MCR-01` | `EXT-MCR-RATE-01` |
| CSB rate lookup | `EXT-CSB-MCR-01` | `EXT-MCR-RATE-01` |
| FAS rate lookup | `EXT-FAS-MCR-01` | `EXT-MCR-RATE-01` |
| PYR rate lookup | `EXT-PYR-MCR-01` | `EXT-MCR-RATE-01` |
| PDC rate lookup | `EXT-PDC-MCR-01` | `EXT-MCR-RATE-01` |
| ACP payment instruction | `EXT-ACP-CSB-01` | `EXT-ACP-CSB-01` |
| ACP payment outcome | `EXT-ACP-CSB-02` | `EXT-CSB-ACP-01` |
| ACR deposit confirmation | `EXT-ACR-CSB-01` | `EXT-ACR-CSB-01` |
| PYR payment instruction | `EXT-PYR-CSB-01` | `EXT-PYR-CSB-01` |
| PDC deposit instruction | `EXT-PDC-CSB-01` | `EXT-PDC-CSB-01` |
| ACP cheque issuance | `EXT-ACP-PDC-01` | `EXT-ACP-PDC-01` |
| ACP cheque lifecycle | `EXT-ACP-PDC-02` | `EXT-PDC-ACP-01` |
| ACR cheque registration | `EXT-ACR-PDC-01` | `EXT-ACR-PDC-01` |
| ACP/ACR netting | `EXT-ACP-ACR-01` | `EXT-ACR-ACP-01` |
| ACP capitalization push | `EXT-ACP-FAS-01` | `EXT-ACP-FAS-01` |
| FAS capitalization pull | `EXT-FAS-ACP-01` | (ACP candidate feed) |
| HRS payroll feed | `EXT-HRS-PYR-01` | `EXT-PYR-HRS-01` |
| HRS custodian feed | `EXT-HRS-FAS-01` | `EXT-FAS-HRS-01` |
| HRS labor dimensions | `EXT-HRS-GNL-01` | **no GNL provider contract yet** |
| HRS bank details | `EXT-HRS-CSB-01` | **no CSB provider contract yet** |
| MCR exposure feed | `EXT-MCR-EXP-01` | `EXT-ACP-MCR-02` / `EXT-ACR-MCR-02` |
| MCR balance feed | `EXT-MCR-BAL-01` | GNL balance inquiry |

The MCR service IDs are provider-owned (`EXT-MCR-RATE-01`, `EXT-MCR-EXP-01`, `EXT-MCR-BAL-01`,
`EXT-MCR-SRC-01`, `EXT-MCR-GNL-01`, `EXT-MCR-SUB-01`); consumer specifications use their own local IDs.
Integration adapters map them.

---

## 6. Remaining Integration Items

These do not prevent independent module development; they require a project-level integration
decision or a joint acceptance test.

| # | Item | Severity | Recommendation |
|---|---|---|---|
| I-1 | Interface ID aliases (consumer vs provider) | Minor | Build a thin adapter/conformance harness using §5; do not force one global ID scheme. |
| I-2 | HRS `EXT-HRS-GNL-01` labor-dimension export has no GNL provider contract | Major (optional integration) | Add a GNL provided interface for dimension/labor-allocation data, or confirm the export file is the supported production path. HRS already defines a file-based degraded mode. |
| I-3 | HRS `EXT-HRS-CSB-01` bank-detail verification has no CSB provider contract | Minor (optional integration) | Add a CSB bank-directory/verification interface or keep HRS's manual verification mode. |
| I-4 | ACP uses symbolic external errors for MCR/PDC/CSB (for example `RATE_NOT_FOUND`) | Minor | Map them to the provider catalogues in the adapter; ACP's local meanings are explicit. |
| I-5 | MCR service IDs differ from consumer IDs | Minor | Covered by §5; document in the integration test plan. |
| I-6 | ACR/PDC joint `AT_RECEIPT` mode was aligned by specification edits but not executed | Major | Run joint contract tests: registration, deposit, clearance, bounce before/after clearance, and clearing-account netting. |
| I-7 | ACP/PDC joint issuance/clearing chain was aligned but not executed | Major | Run joint tests: issuance, clearing, bounce, clearing-account netting, ACP reopening. |
| I-8 | PDC discounting with recourse accounting policy (PDC-OQ-004) | Major | Obtain the accounting policy decision per legal entity; PDC currently restricts discounting to `AT_RECEIPT`. |
| I-9 | PDC jurisdiction/security-cheque law (PDC-OQ-005) | Major (compliance) | Legal review per jurisdiction; keep as dated configuration. |
| I-10 | GNL PDC `BANK_INTEREST_EXPENSE` cross-owner purpose for discount charges | Minor | Confirm PDC may use the CSB-owned purpose or add a PDC discount-charge purpose. |
| I-11 | Source URL availability can change | Minor | Re-verify at each release; sources were spot-checked on 2026-12-06 (five returned HTTP 200). |

---

## 7. Review Sampling and Evidence

- Checker pass on all nine core modules with no structural errors; the 11 GCC expansion modules, the
  RI18n/RL10n framework modules, and QPR/GDT/GEC/TNA also pass.
- Front matter: all modules `spec_version 1.0.0`, `status Draft`, `last_updated 2026-12-06`,
  `shared_dictionary_version 1.0.0`.
- 42 unique source URLs; none are source-code, repository, database-schema, or decompiled-artifact
  references.
- Spot-checked five URLs (Microsoft Learn, IFRS, ERPNext, ECB, IRS): all returned HTTP 200.
- Subagent arithmetic summaries report verified trial balances, allocation residuals, matching
  tolerances, FX differences, payroll gross-to-net, depreciation/disposal, reconciliation equations,
  and PDC discounting examples.
- No `TODO`, `TBD`, `FIXME`, append sentinel, or empty mandatory section remains.

---

## 8. Sign-Off Status

| Module | Structural | Self-Containment | Cross-Module | Business Review |
|---|---|---|---|---|
| GNL | Pass | Pass | Pass | Pending |
| ACP | Pass | Pass | Pass (PDC/GNL aligned) | Pending |
| ACR | Pass | Pass | Pass (PDC/GNL/CSB/MCR aligned) | Pending |
| CSB | Pass | Pass | Pass | Pending |
| FAS | Pass | Pass | Pass | Pending |
| HRS | Pass | Pass | Pass (optional GNL/CSB gaps noted) | Pending |
| MCR | Pass | Pass | Pass (GNL journal aligned) | Pending |
| PYR | Pass | Pass | Pass | Pending |
| PDC | Pass | Pass | Pass (GNL/ACR/ACP aligned) | Pending |

**Baseline conclusion:** the corpus is structurally consistent and independently implementable. The
remaining work is business-domain approval and joint integration testing, not specification
completion.

---

## 8A. Platform Conformance

All core nine specifications now carry `implementation_profile: postgresql-16`,
`tenancy: tenant_id`, the §2.1 tenancy/exact-decimal rule, and **Appendix D — Platform
Conformance**. The platform profile is defined in `_meta/implementation-profile.md`:

- PostgreSQL 16+; `NUMERIC(p,s)` for exact decimals; no `money`, `real`, `double precision`,
  `float4`, or `float8`.
- Java `BigDecimal` for all business numerics; decimal strings in JSON; no binary floating point.
- `tenant_id UUID NOT NULL` on every tenant-scoped record; primary keys `(tenant_id, id)`; every
  natural unique key and composite foreign key begins with `tenant_id`.
- Global reference tables are explicitly listed per module; tenant-specific rates, rules, overrides,
  and activations remain tenant-scoped.

FAS and HRS were already at 1.1.0 after optional integration boundaries; they are now 1.2.0. The other
core modules are 1.1.0. No business behavior changed.

---

## 9. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial consistency and integration report. |
| 1.1.0 | 2026-12-06 | ERP Functional Specs project | Recorded final alignment edits: ACR `recognition_point` field rename, PDC `CHEQUE_FEE` source type, GNL PDC purpose/source-type extension, and the ACR/PDC joint `AT_RECEIPT` posting split. |
| 1.2.0 | 2026-12-07 | ERP Functional Specs project | Added the 11-module GCC regulatory/configuration-stack companion report; core nine baseline unchanged. |
| 1.2.1 | 2026-12-07 | ERP Functional Specs project | Added the optional FAS→DEP depreciation boundary (`EXT-FAS-DEP-01`, FAS 1.1.0) and HRS→GED employee/dependent master view (`EXT-HRS-GED-01`, HRS 1.1.0); core behavior unchanged. |
| 1.3.0 | 2026-12-07 | ERP Functional Specs project | Added platform conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys; all core specs now Appendix D; FAS/HRS 1.2.0, others 1.1.0. |
| 1.4.0 | 2026-12-08 | ERP Functional Specs project | Recorded the RI18n/RL10n framework modules in the companion report; core nine baseline unchanged. |
