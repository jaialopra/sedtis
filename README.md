# ERP Functional Specifications

Original, implementation-independent functional specifications for the business-domain modules of an
ERP system. Each module is specified so that it can be **developed, tested, and accepted
independently**.

**Status:** Baseline complete — 36 core modules structurally verified; 26 planned verticals outlined but not specified; UAE/Qatar/Saudi scope specified; PostgreSQL/BigDecimal/tenant profile applied; business/legal review pending · **Last updated:** 2026-12-11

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
| GNL | `GeneralLedger` | General Ledger | Chart of accounts, journals, periods, allocations, close, statements | Draft — structurally verified |
| ACP | `AccountsPayable` | Accounts Payable | Supplier invoices, matching, approvals, payments, withholding | Draft — structurally verified |
| ACR | `AccountsReceivable` | Accounts Receivable | Customer invoices, receipts, credit, collections, write-off | Draft — structurally verified |
| CSB | `CashAndBank` | Cash and Bank | Bank/cash accounts, execution, statements, reconciliation, liquidity | Draft — structurally verified |
| FAS | `FixedAssets` | Fixed Assets | Asset register, depreciation, revaluation, impairment, disposal | Draft — structurally verified |
| HRS | `HumanResources` | Human Resources | Organization, employee lifecycle, compensation, leave, time, talent | Draft — structurally verified |
| MCR | `MultiCurrency` | MultiCurrency | Currencies, rates, conversion, revaluation, translation, exposure | Draft — structurally verified |
| PYR | `Payroll` | Payroll | Gross-to-net, statutory deductions, payments, payslips, postings | Draft — structurally verified |
| PDC | `PostDatedCheques` | Post-Dated Cheques | Cheque register, custody, maturity, clearing, dishonour, discounting | Draft — structurally verified |
| PSC | `PayrollScripting` | Payroll Scripting | Governed payroll calculation-script authoring, testing, approval, execution | Draft — structurally verified |
| PPL | `PayrollPlugin` | Payroll Plugin | Payroll localization/extension-pack lifecycle and certification | Draft — structurally verified |
| UPR | `UAEPayrollRegulatoryCompliance` | UAE Payroll Regulatory Compliance | WPS, EOSB, GPSSA, ILOE, Emiratisation rule packs and filings | Draft — structurally verified |
| UEI | `UAEEInvoicingCompliance` | UAE E-Invoicing Compliance | PINT AE, five-corner ASP exchange, FTA reporting, retention | Draft — structurally verified |
| ZAT | `SaudiZatca` | Saudi ZATCA | Fatoora generation, clearance, reporting, QR, hash chain | Draft — structurally verified |
| SRC | `SaudiRegulatoryCompliance` | Saudi Regulatory Compliance | GOSI, WPS/Mudad, EOSB, Qiwa, Nitaqat | Draft — structurally verified |
| VAT | `GCCVAT` | GCC VAT | Country-parameterized VAT determination, returns, reconciliation | Draft — structurally verified |
| GED | `GCCEmployeeDocuments` | GCC Employee Documents | Employee/dependent documents, copies, expiry, renewals | Draft — structurally verified |
| JUR | `RegulatoryJurisdiction` | Regulatory Jurisdiction | Jurisdiction hierarchy, assignments, rule-pack registry/resolution | Draft — structurally verified |
| CSL | `CustomizationScripting` | Customization Scripting | Business-rule language, script registry, jurisdiction-scoped versions | Draft — structurally verified |
| DEP | `FlexibleDepreciation` | Flexible Depreciation | Configurable depreciation methods, schedules, formula methods | Draft — structurally verified |
| RIN | `RI18n` | Regulatory Internationalization | Variation points, effective-dated bindings, localization profiles, statutory layouts, pack manifests, conformance | Draft — structurally verified |
| RLN | `RL10n` | Regulatory Localization | Country-pack catalog, change intake, impact, certification, release, deployment, monitoring, retirement | Draft — structurally verified |
| QPR | `QatarPayrollRegulatoryCompliance` | Qatar Payroll Regulatory Compliance | GRSIA, WPS, EOSB, Qatarisation, minimum wage, contract authentication, final settlement | Draft — structurally verified |
| GDT | `GCCDirectTax` | GCC Direct Tax | CIT, Zakat, WHT, TP, DMTT, tax provision, returns, assessments, payments (UAE/Qatar/Saudi) | Draft — structurally verified |
| GEC | `GCCExciseAndCustoms` | GCC Excise and Customs | Excise, customs declarations, tariff, origin, valuation, duty, import VAT, drawback, landed cost (UAE/Qatar/Saudi) | Draft — structurally verified |
| TNA | `TimeAndAttendance` | Time and Attendance | Biometric devices/enrollment, punch capture, shifts/rosters, attendance, overtime, timesheets, payroll input | Draft — structurally verified |
| MDM | `MasterData` | Master Data Management | Customer/supplier/item/contact/address master, dedup/merge, data quality, approval | Draft — structurally verified |
| SAL | `SalesOrderManagement` | Sales and Order Management | Quotations, sales orders, pricing, delivery, returns, sales agreements | Draft — structurally verified |
| PUR | `Procurement` | Procurement | Requisitions, RFQ, purchase orders, receipts, returns, supplier scorecards | Draft — structurally verified |
| INV | `InventoryWarehouse` | Inventory and Warehouse | Stock moves, warehouses, lots/serials, counts, valuation, replenishment | Draft — structurally verified |
| EXP | `ExpenseManagement` | Expense Management | Expense claims, receipts, policy limits, advances, reimbursement, card import | Draft — structurally verified |
| CRM | `CRM` | Customer Relationship Management | Leads, opportunities, pipeline, activities, campaigns, customer 360 | Draft — structurally verified |
| PRJ | `Projects` | Projects and Timesheets | Projects, tasks, timesheets, budgets, billing, job costing, resources | Draft — structurally verified |
| HLP | `Helpdesk` | Helpdesk and Support | Tickets, SLAs, queues, escalation, knowledge, entitlement | Draft — structurally verified |
| SUB | `SubscriptionBilling` | Subscription and Recurring Billing | Plans, recurring invoices, usage, proration, renewals, revenue handoff | Draft — structurally verified |
| DOC | `DocumentManagement` | Document Management | General documents, versions, retention, legal hold, e-signature evidence | Draft — structurally verified |

Each directory contains exactly one normative document: `SPEC.md`.

### Core focus and planned verticals

The **36 modules above are the core** and the current build focus: make them functionally complete,
elegant, usable, and comprehensive before writing full vertical specifications.

**26 planned vertical domains** have planning directories under `verticals/`, each with a `README.md`
scope placeholder. They have **no `SPEC.md`**, are **not registered** in the checker, and are **not
counted** in the corpus totals.

| Tier | Planning IDs | Count | Focus |
|---|---|---:|---|
| 1 | PFM, LLD, WMS | 3 | Property/facilities, local logistics, warehousing/3PL |
| 2 | CON, MPS, FZE, OAM, EQR, DEA, ISF, GOV | 8 | Construction, manpower/visas, free zones, owners associations, equipment rental/dealership, Islamic finance, government contracting |
| 3 | RTL, HCR, EDU, EVT, FSV, CLD | 6 | Retail/F&B, healthcare, education, events/hospitality, facility services, cold chain |
| 4 | PKG, UTL, ESG, REB, HOL, COW, STA, DCS, TIC | 9 | Parking, utility sub-metering, ESG, brokerage, holiday homes, co-working, staff accommodation, document clearing, testing/inspection |

See `verticals/README.md` for the directory index and `_meta/gcc-vertical-outlines.md` for the broad
sub-module scope. A vertical becomes a module only when it has a complete `SPEC.md` and is registered
in `_meta/tools/check_specs.py`.

Module identifiers use uniform three-letter codes (for example `GNL`, `ACP`, `ACR`, `PYR`); the module directories keep their descriptive names. RI18n and RL10n keep their I18n/L10n product names; their module codes are `RIN` and `RLN`. The rename is recorded as a 2.0.0 change in every specification.

### Regulatory and configuration stack

- **JUR** owns the jurisdiction hierarchy (countries, emirates, municipalities, free zones), aliases
  such as `AE-AJ`/`UAE_AJM`, assignments, and the effective-dated rule-pack registry/resolution.
- **CSL** owns the general customization language and script registry with a jurisdiction dimension;
  it is not a parser/runtime design.
- **DEP** owns configurable depreciation method definitions and calculation; FAS owns the asset
  register, run, and postings.
- **UPR/SRC** own UAE/Saudi payroll regulatory calculations, files, and evidence; PYR posts.
- **UEI/ZAT** own UAE/Saudi e-invoicing validation and exchange; ACR/ACP post.
- **VAT** owns country-parameterized VAT determination and returns; ACR/ACP post the tax.
- **GED** owns statutory employee/dependent documents, copies, expiry, and renewals; HRS owns the
  employee master.
- **RI18n** owns the regulatory extensibility model: variation points, effective-dated bindings,
  localization profiles, statutory layouts and field sets, authority profiles, local extensions, pack
  manifests, and conformance. It does not resolve jurisdictions, calculate, or file.
- **RL10n** owns the localization lifecycle: country-pack catalog, coverage matrix, regulatory change
  intake and triage, impact assessment, legal and translation review, certification, release,
  deployment, monitoring, and retirement. It turns a one-off country project into a managed product
  line.
- **QPR** owns Qatar payroll regulatory calculation and filing: GRSIA, WPS, EOSB, Qatarisation, the
  statutory minimum wage, contract authentication, and final settlement. PYR posts.
- **GDT** owns direct tax for the UAE, Qatar, and Saudi Arabia: CIT, Zakat, WHT, TP, DMTT, and the
  current/deferred tax provision. It computes, prepares returns, and evidences; GNL posts.
- **GEC** owns excise and customs for the UAE, Qatar, and Saudi Arabia: excise goods and rates,
  digital stamps, excise returns, customs declarations, tariff, origin, valuation, duty, import-VAT
  handoff, drawback, and landed cost. ACP/ACR/GNL/FAS post.
- **TNA** owns time and attendance: biometric devices and enrollment, punch capture and offline sync,
  shifts and rosters, attendance/overtime calculation, exceptions, timesheets, and payroll time input.
  It stores biometric templates and match results, not raw images; PYR posts.
- **MDM** owns the golden customer, supplier, contact, address, and item/service records, duplicate
  detection and merge, data quality, and master-data approval. Transaction modules consume it.
- **SAL** owns quotations, sales orders, pricing/discounts, delivery, and sales returns; INV owns stock,
  ACR owns invoices and credit, and ACR/GNL post.
- **PUR** owns requisitions, RFQ, purchase orders, receipts, and supplier scorecards; INV owns stock,
  ACP owns supplier invoices and payment, and ACP/GNL post.
- **INV** owns warehouses, stock moves, lots/serials, counts, and valuation; ACP/ACR/GNL consume the
  cost and posting handoff.
- **EXP** owns employee expense claims, receipts, policy limits, advances, and reimbursement; ACP/GNL post.
- **CRM** owns leads, opportunities, pipeline, activities, campaigns, customer 360, and conversion to
  SAL; it posts nothing.
- **PRJ** owns projects, tasks, timesheets, budgets, billing determination, job costing, and resource
  planning; ACR/GNL post.
- **HLP** owns tickets, queues, SLAs, escalation, knowledge, and entitlement; it posts nothing.
- **SUB** owns plans, subscriptions, recurring invoices, usage, proration, renewals, and revenue
  handoff; ACR/GNL post.
- **DOC** owns general documents, versions, metadata, retention, legal hold, and e-signature evidence;
  GED remains the employee-document module; DOC posts nothing.

GCC VAT is **not uniform**: UAE 5%, Saudi 15%, Bahrain 10%, and Oman 5% are separate country packs;
Qatar and Kuwait are `NOT_IMPLEMENTED` in the 2026 baseline.

### Platform profile

The implementation platform is fixed:

- **PostgreSQL 16 or later** everywhere.
- **Exact decimals equivalent to Java `BigDecimal`** for all money, rates, quantities, percentages,
  tax, and hours; PostgreSQL `NUMERIC`; no binary floating point.
- **`tenant_id` (UUID)** on every tenant-scoped record, leading every primary key, natural unique key,
  composite foreign key, and tenant-scoped index.

These constraints are defined in `_meta/implementation-profile.md` and restated locally in
**Appendix D — Platform Conformance** of every module specification. Functional behavior remains
business-domain; Appendix D is the only platform-specific section.


### Corpus at a glance

| Measure | Count |
|---|---:|
| Core modules | 36 |
| Functional requirements | 1,625 |
| External interface contracts | 260 |
| Reports and inquiries | 553 |
| Configuration parameters | 886 |
| Unique public source URLs | 220 |
| Specification lines | ~159,000 |
| Specification words | ~1,401,600 |
| Planned verticals (not counted) | 26 |

All 36 core modules pass `_meta/tools/check_specs.py`. See `_meta/consistency-report.md` for the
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
├── PayrollScripting/SPEC.md
├── PayrollPlugin/SPEC.md
├── UAEPayrollRegulatoryCompliance/SPEC.md
├── UAEEInvoicingCompliance/SPEC.md
├── SaudiZatca/SPEC.md
├── SaudiRegulatoryCompliance/SPEC.md
├── GCCVAT/SPEC.md
├── GCCEmployeeDocuments/SPEC.md
├── RegulatoryJurisdiction/SPEC.md
├── CustomizationScripting/SPEC.md
├── FlexibleDepreciation/SPEC.md
├── RI18n/SPEC.md
├── RL10n/SPEC.md
├── QatarPayrollRegulatoryCompliance/SPEC.md
├── GCCDirectTax/SPEC.md
├── GCCExciseAndCustoms/SPEC.md
├── TimeAndAttendance/SPEC.md
├── MasterData/SPEC.md
├── SalesOrderManagement/SPEC.md
├── Procurement/SPEC.md
├── InventoryWarehouse/SPEC.md
├── ExpenseManagement/SPEC.md
├── CRM/SPEC.md
├── Projects/SPEC.md
├── Helpdesk/SPEC.md
├── SubscriptionBilling/SPEC.md
├── DocumentManagement/SPEC.md
├── REVIEW_INSTRUCTIONS.md
├── _reviews/                       # reviewer findings; the only writable area for reviewers
├── verticals/                      # planned vertical placeholders (26); no SPEC.md yet
│   ├── README.md
│   └── <Vertical>/README.md
└── _meta/
    ├── specification-standard.md      # mandatory template, notation, quality bar
    ├── authoring-brief.md             # common instructions for authors
    ├── module-briefs.md               # per-module coverage checklists
    ├── shared-dictionary.md           # canonical names, events, account purposes
    ├── module-map.md                  # ownership and integration boundaries
    ├── glossary.md                    # canonical business terms
    ├── consistency-checks.md          # review procedure
    ├── consistency-report.md          # core cross-module verification and decisions
    ├── gcc-regulatory-consistency-report.md  # GCC/config-stack verification
    ├── gcc-regulatory-gap-analysis.md  # GCC country/domain coverage gaps and roadmap
    ├── ri18n-rl10n-design.md          # jurisdiction- and time-sensitive mechanism design
    ├── erpnext-odoo-parity.md         # Odoo/ERPNext module parity, gaps, and roadmap
    ├── terminology-and-procedure.md   # project vocabulary, waves, and authoring procedures
    ├── regulatory-jurisdiction-correlation.md # RI18n/RL10n correlation, conflicts, and decisions
    ├── artifact-nomenclature.md       # proposed artifact names for programs, tables, APIs, screens
    ├── verification-protocol.md       # independent review roles, gates, and model guidance
    ├── regression-and-versioning-strategy.md # regression gates, spec freeze, temporal integrity
    ├── architecture-principles.md    # enrichment register, orthogonality, interface uniformity
    ├── future-period-entries.md      # future-dated entries, parked/scheduled registers, release policy
    ├── gcc-vertical-outlines.md      # broad scope for property, local logistics, warehousing, and adjacent GCC verticals
    ├── regulatory-briefs.md           # GCC payroll/e-invoicing/VAT/document briefs
    ├── extension-briefs.md            # jurisdiction, scripting, depreciation briefs
    ├── regulatory-source-pack.md      # official GCC regulatory sources and facts
    ├── implementation-profile.md      # PostgreSQL, BigDecimal, tenant_id profile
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
   GNL posting contract, degraded modes, contract test scenarios.
8. Reports and inquiries.
9. Controls, audit, compliance, SoD, approvals, reconciliation, retention.
10. Configuration parameters.
11. Edge cases and error handling.
12. Assumptions and open questions.
13. Sources and derivation notes.
14. Appendices: requirement index, local glossary, standalone build checklist, platform conformance.

Requirements use MoSCoW priority. Money is an exact decimal string with an ISO 4217 currency; dates
are ISO 8601; exchange rates are stated as 1 unit of `from` = rate units of `to`; posted journals are
immutable and corrected by reversal.

---

## 6. Method and Sources

Specifications are derived from:

- Public vendor user guides, help centers, administrator guides, and training material.
- Public standards: ISO 4217, ISO 3166, ISO 20022, IFRS/IAS, national GAAP, tax authority guidance.
- Accounting, payroll, HRS, treasury, and ERP textbooks and professional guidance.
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
| `_meta/consistency-report.md` | Core cross-module verification, decisions, and integration items |
| `_meta/gcc-regulatory-consistency-report.md` | GCC regulatory and configuration-stack verification, corrections, and open items |
| `_meta/gcc-regulatory-gap-analysis.md` | GCC country/domain coverage gaps, priorities, target architecture, and sequencing |
| `_meta/ri18n-rl10n-design.md` | Jurisdiction- and time-range-sensitive design of the RI18n/RL10n mechanism |
| `_meta/erpnext-odoo-parity.md` | Odoo/ERPNext module parity, missing modules, existing-module gaps, and roadmap |
| `_meta/terminology-and-procedure.md` | Project vocabulary, wave definitions, enrichment register, and authoring procedures |
| `_meta/regulatory-jurisdiction-correlation.md` | Correlation of the attached RI18n/RL10n architecture with the corpus; conflicts, questions, and recommendations |
| `_meta/artifact-nomenclature.md` | Proposed nomenclature for logical and physical software artifacts; open decisions |
| `_meta/verification-protocol.md` | Independent verification roles, deterministic checks, AI review contract, and model guidance |
| `_meta/regression-and-versioning-strategy.md` | Regression prevention, spec freeze/versioning, temporal integrity, and test strategy |
| `_meta/architecture-principles.md` | Enrichment-register definition, orthogonality rules/audit, and common interface contract |
| `_meta/future-period-entries.md` | How major ERPs handle future-dated entries; proposed period/release policy |
| `_meta/gcc-vertical-outlines.md` | Broad GCC vertical scope: property/facilities, local logistics, warehousing/3PL, and adjacent verticals |
| `REVIEW_INSTRUCTIONS.md` | Read-only instructions for an independent reviewing AI: write boundary, checklist, findings format, gates |
| `_reviews/README.md` | Review workspace structure and request/findings/coverage templates |
| `verticals/README.md` | Index of the 26 planned vertical directories; none are specified yet |
| `_meta/implementation-profile.md` | PostgreSQL, BigDecimal-equivalent decimals, and tenant_id key rules |
| `_meta/tools/check_specs.py` | Automated structural checker |

---

## 11. Current Status and Next Steps

The baseline now covers **36 modules**: the core finance/HRS modules, the GCC regulatory and
e-invoicing modules, the jurisdiction/scripting/depreciation configuration stack, the regulatory
internationalization/localization framework, the UAE/Qatar/Saudi direct-tax, excise/customs, and
Qatar payroll modules, Time and Attendance with biometric capture, and the operational core
(Master Data, Sales, Procurement, Inventory/Warehouse, Expenses) and the commercial/service layer
(CRM, Projects, Helpdesk, Subscription Billing, Document Management). Structural and self-containment
checks pass.

**Current focus: the core, not new verticals.** The next work is functional depth, usability,
elegance, and comprehensiveness across the 36 core modules. The 26 vertical directories under
`verticals/` are planning placeholders only; they have no `SPEC.md` and are not part of the current
build scope.

Core cross-module boundaries aligned in the baseline:

- GNL error catalogue alignment across ACP, ACR, FAS, PYR, and PDC.
- Bank-leg ownership: the transaction module posts the bank leg; PDC owns the bank leg of cheque
  clearing; CSB posts only ancillary bank effects.
- ACR/PDC recognition bases (`AT_RECEIPT`, `AT_DEPOSIT`, `AT_CLEARANCE`) and clearing accounts.
- GNL PDC purposes and source document types.
- MCR journal entry types and source document types against GNL.
- Regulatory modules calculate, validate, file, and evidence; PYR/ACR/ACP post the accounting.

New GCC/config-stack decisions:

- **VAT is not uniform across the GCC.** The VAT module models UAE 5%, Saudi 15%, Bahrain 10%, Oman 5%
  as country packs, and Qatar/Kuwait as `NOT_IMPLEMENTED` in the 2026 baseline.
- **UAE payroll** uses WPS Resolution 340/2026, EOSB 21/30-day bands, the GPSSA legacy 20% and
  new-entrant 26% tracks (including ADPF/GCC extension), ILOE AED 5/10, and the 2026 Emiratisation
  rules. Thresholds, rates, and dates are effective-dated configuration.
- **Saudi** separates ZATCA e-invoicing from GOSI/WPS/Mudad/EOSB/Qiwa/Nitaqat compliance.
- **Jurisdiction registry** supports hierarchy and aliases such as `AE-AJ`/`UAE_AJM`, rule-pack
  resolution, assignments, and local overrides.
- **Customization scripting** is a governed business-rule language/registry, not a parser or runtime.
- **Flexible depreciation** defines/calculates methods; FAS owns the asset register, run, and postings.
- **RI18n/RL10n separate the framework from the factory.** RI18n owns the regulatory variation model,
  effective-dated bindings, localization profiles, statutory layouts, pack manifests, and
  conformance. RL10n owns the country-pack catalog, change intake, impact, legal and translation
  review, certification, release, deployment, monitoring, and retirement. JUR remains the sole owner
  of geography and pack resolution; domain modules remain the owners of calculation, filing, and
  posting.

Next steps:

1. Business-domain and legal/tax review per module; regulatory rules are effective-dated
   configuration, not legal advice.
2. Re-verify volatile rules at the next release: UAE e-invoicing phase/ASP dates, UAE WPS 340/2026,
   GPSSA Law 57/2023, GOSI track step dates, ZATCA waves, and VAT thresholds/rates.
3. Populate the jurisdiction registry with the UAE emirates/free zones and GCC country packs, and
   connect the rule-pack providers.
4. Populate the RI18n variation register and the RL10n country-pack catalog/coverage matrix for the
   UAE/Qatar/Saudi scope; the Oman, Bahrain, and Kuwait packs are deferred. The mechanism design is
   in `_meta/ri18n-rl10n-design.md`.
5. Apply the existing-module enrichment register in `_meta/erpnext-odoo-parity.md` §5: analytic
   dimensions, recurring invoices/bills, payment requests, recruitment/onboarding, and the general
   extension platform.
6. Deliver Wave 3: Manufacturing/MRP, Quality, Maintenance/CMMS, and PLM; then Wave 4 (POS,
   e-commerce/website, rental/fleet/field service) and the platform wave (reporting/analytics,
   workflow/approvals, general extension platform).
7. Add the optional FAS↔DEP method-calculation boundary and execute joint tests for ACP/PDC, ACR/PDC,
   PDC/CSB/GNL, PYR/GNL, MCR/GNL, payroll/UPR/SRC, ACR/ACP/UEI/ZAT, and FAS/DEP/CSL/JUR.
8. Resolve the remaining integration items in `_meta/consistency-report.md` §6, notably HRS's
   labor-dimension and bank-verification provider contracts, PDC discounting policy, and the
   FAS/DEP ownership boundary.

No module is marked approved. All are `Draft` and are now at **2.0.0**. The operational-core and
Wave 2 modules are new 2.0.0 specifications; the earlier modules were renamed to three-letter codes
in the 2.0.0 migration. Previous baseline versions are recorded in each specification's revision
history.

---

## 12. License and Use

The specifications are original project work. They may reference public vendor documentation for
context, but they do not reproduce vendor source code or proprietary implementation details. Any
third-party quotation remains subject to its original terms and is attributed in the relevant
specification. Jurisdiction-specific regulatory content is provided as parameterized business
configuration, not legal or tax advice.
