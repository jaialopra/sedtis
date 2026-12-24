# GCC Regulatory and Configuration Stack — Consistency Report

**Version:** 2.3.0  
**Date:** 2026-12-11  
**Scope:** The 11 modules added in the GCC regulatory/configuration expansion, plus the RI18n/RL10n
framework addendum in §9  
**Companion:** `_meta/consistency-report.md` (core nine-module baseline)

---

## 1. Modules and Structural Verification

Command: `python3 _meta/tools/check_specs.py`. All 36 modules pass; the addendum table below is the
original expansion scope, and RI18n/RL10n are counted in §8.

| Module | ID | FRs | Interface blocks | Reports | Config | Sources |
|---|---|---:|---:|---:|---:|---:|
| PayrollScripting | PSC | 41 | 4 | 14 | 22 | 6 |
| PayrollPlugin | PPL | 41 | 5 | 15 | 22 | 6 |
| UAEPayrollRegulatoryCompliance | UPR | 43 | 4 | 16 | 28 | 10 |
| UAEEInvoicingCompliance | UEI | 40 | 9 | 18 | 25 | 8 |
| SaudiZatca | ZAT | 43 | 7 | 16 | 27 | 6 |
| SaudiRegulatoryCompliance | SRC | 44 | 5 | 18 | 28 | 7 |
| GCCVAT | VAT | 45 | 7 | 15 | 28 | 5 |
| GCCEmployeeDocuments | GED | 42 | 4 | 17 | 28 | 8 |
| RegulatoryJurisdiction | JUR | 43 | 5 | 18 | 28 | 8 |
| CustomizationScripting | CSL | 42 | 8 | 15 | 24 | 5 |
| FlexibleDepreciation | DEP | 44 | 5 | 16 | 25 | 7 |
| **Total** | | **468** | **63** | **178** | **285** | |

The structural checker validates headings, front matter, ID definitions, Appendix A parity,
placeholders, interface labels, events, posting sections, source counts, and self-containment
signals. All 11 pass.

---

## 2. Regulatory Corrections Applied During Authoring

### 2.1 UAE Pensions Are Dual-Track, Not a Single 20%

The initial source pack cited the legacy 20% GPSSA split. Official verification changed this:

- **UAE nationals registered before 31 October 2023:** legacy **20%** of pensionable salary —
  **5% employee / 12.5% employer / 2.5% government** in the private sector; public sector
  **5% / 15%**.
- **New entrants on or after 31 October 2023:** Federal Decree-Law No. 57 of 2023 — **26% total**,
  **11% employee / 15% employer**, with the government paying **2.5%** on behalf of private-sector
  employers where pensionable salary is below **AED 20,000**.
- **Pensionable salary caps:** federal private sector **AED 70,000/month**; Abu Dhabi Pension Fund
  **AED 100,000/month**.
- **Abu Dhabi** uses the separate ADPF scheme; **GCC nationals** use the GCC Insurance Protection
  Extension Program.

UPR models `LEGACY_20`, `NEW_26`, and `GCC_CONFIGURED` tracks, GPSSA/ADPF authorities, effective
dates, caps, proration, and filing evidence. The source pack was corrected during authoring, and the
specification was revised to the dual-track model.

### 2.2 UAE WPS Resolution 340/2026

UPR uses the current WPS rule:

- Salaries for the previous month are due on the **first day of each Gregorian month**.
- At least **85% of total wages due** must be paid on time (subject to lawful deductions).
- Escalation measures on days **2, 5, 11, 16, and 21** (alerts, work-permit suspension, fines,
  dispute registration, executive instrument/attachment).
- Stated employee/employer exclusions.
- WPS file content and control totals are business fields, not a technical file-format design.

### 2.3 UAE EOSB

- Entitlement after **one year of continuous service**.
- **21 days' basic wage** per year for the first five years; **30 days** thereafter.
- Last basic wage, pro-rata service, **two-year total-wage cap** (cap basis recorded as a
  legal-verification open question).
- Resignation does not reduce the gratuity rate under Federal Decree-Law No. 33 of 2021 (verify
  Article 51 interpretation); the old resignation-reduction schedule is not applied.
- Voluntary Savings Scheme modelled as an alternative.

### 2.4 UAE Emirati Minimum Salary

The UAE has **no general minimum wage**, but from **1 January 2026** a minimum of **AED 6,000/month**
applies to Emirati nationals in the private sector (new/renewed/amended work permits; existing staff
to be adjusted by 30 June 2026). UPR records this as a national-specific wage floor, not a general
minimum wage. The UAE WPS source still states that the Labour Law has no general minimum wage; both
statements are retained with their scopes.

### 2.5 UAE E-Invoicing Version 2.1

UEI used the current **UAE Electronic Invoicing Guidelines v2.1 (25 November 2026)** retrieved from
the official MoF location, superseding the v2.0 reference in the initial source pack. The model
remains PINT AE, five-corner, XML, no QR/barcode, B2B/B2G in scope, B2C out, one ASP, and the
1 January 2027 / 1 July 2027 / 1 October 2027 phases (ASP deadline 30 October 2026 for the ≥ AED 50m
group, tax-group 24-month exclusion from 1 January 2027).

### 2.6 Saudi ZATCA

ZAT separates:

- **Phase 1 Generation** (since 4 December 2021): structured invoice, 5-tag TLV QR, storage.
- **Phase 2 Integration** (since 1 January 2023, wave-based): CSID onboarding, UBL 2.1 KSA profile,
  XML/PDF-A3, XAdES B-B stamp, UUID/ICV/PIH chain, 9-tag QR, standard-invoice clearance before
  sharing, simplified-invoice reporting within 24 hours.
- Wave 24 / 30 June 2026 appears only as historical context; taxpayer wave/deadline is configuration.

### 2.7 Saudi GOSI/WPS/EOSB

SRC models:

- GOSI legacy **9.75% employee / 11.75% employer** and new-track steps (2025-07-01
  **9.75/11.75**, 2026-07-01 **10.75/12.75**, 2027-07-01 **11.25/13.25**, 2028-07-01
  **11.75/13.75**), with the SAR 45,000 monthly contributory-wage cap, 2% occupational hazards,
  and 1.5% SANED.
- WPS/Mudad file rules: total formula, no negative/zero, national ID/Iqama, 50% deduction cap,
  20% increase vs GOSI wage, basic = GOSI wage, 90-day new-expat exclusion, Saudi full-month
  counting, compliance ratio, SAR 10,000/month penalty.
- EOSB half-month first five years, one month thereafter, last wage, pro-rata; resignation tiers
  none/one-third/two-thirds/full.
- Qiwa contract registration and Nitaqat/Saudization parameters.

### 2.8 GCC VAT Is Not Uniform

VAT explicitly rejects the "one GCC rate" assumption. The 2026 baseline:

| Jurisdiction | Status | Standard rate | Mandatory / voluntary threshold |
|---|---|---|---|
| UAE | Implemented | 5% | AED 375,000 / 187,500 |
| Saudi Arabia | Implemented | 15% (from 2020-07-01) | SAR 375,000 / 187,500 |
| Bahrain | Implemented | 10% (from 2022-01-01) | BHD 37,500 mandatory; voluntary to confirm |
| Oman | Implemented | 5% | OMR 38,500 / 19,250 |
| Qatar | Not implemented at baseline | — | — |
| Kuwait | Not implemented at baseline | — | — |

Thresholds, return periods, filing dates, and e-invoicing links are effective-dated country packs.
Qatar/Kuwait calculate no VAT and reject determination with `VAT-E-002`.

---

## 3. Cross-Module Boundaries

| Module | Owns | Does not own | Posts? |
|---|---|---|---|
| PSC | Payroll calculation scripts, versions, tests, approvals, executions | Payroll gross-to-net, pay elements, postings | No |
| PPL | Plugin/localization registry, compatibility, certification, activation | Payroll calculation, code loading, postings | No |
| UPR | UAE WPS/EOSB/GPSSA/ILOE/Emiratisation calculations, files, evidence | Payroll gross-to-net, ledger postings, HRS master | No; PYR posts |
| SRC | Saudi GOSI/WPS/EOSB/Qiwa/Nitaqat calculations, files, evidence | Payroll gross-to-net, ledger postings, HRS master | No; PYR posts |
| UEI | UAE PINT AE validation, ASP exchange, FTA reporting, retention | ACR/ACP invoice accounting, VAT determination, ledger postings | No; ACR/ACP post |
| ZAT | ZATCA UBL/QR/hash, clearance/reporting, CSID evidence | ACR/ACP invoice accounting, VAT determination, ledger postings | No; ACR/ACP post |
| VAT | Jurisdiction rule packs, tax determination, returns, reconciliation | ACR/ACP receivable/payable, ledger postings, e-invoice transmission | No; ACR/ACP post tax |
| GED | Employee/dependent statutory document register, copies, expiry, renewals | HRS employee master, payroll calculation, ledger postings | No |
| JUR | Jurisdiction hierarchy/aliases, assignments, rule-pack registry, resolution | Tax/payroll/depreciation calculations | No |
| CSL | General business-rule language, script registry, execution | Jurisdiction ownership, payroll governance, postings | No |
| DEP | Depreciation method definitions/versions, schedules/calculation | Asset register, depreciation run, postings | No; FAS posts |

### 3.1 Resolution Chain

`legal entity/location assignment → JUR jurisdiction (most specific, e.g. AE-AJ → AE → GCC) →
rule pack/domain/date → version/override → consumer (UPR, SRC, VAT, UEI, ZAT, GED, DEP, PSC)`.

`FAS asset/run → DEP method/jurisdiction → CSL formula (if any) → schedule/period amount → FAS post`.

`ACR/ACP invoice → VAT determination → UEI/ZAT e-invoice → ASP/ZATCA/FTA status → ACR/ACP post`.

### 3.2 No Double Posting

- UPR/SRC provide payroll liabilities and files; PYR posts payroll expense/liabilities/payments.
- UEI/ZAT validate and transmit; ACR/ACP post receivable/payable and tax.
- VAT determines tax and prepares returns; ACR/ACP post tax.
- DEP calculates depreciation; FAS posts the run.
- PSC/PPL/GED/JUR/CSL post nothing.

---

## 4. Interface Aliases

| Interaction | Consumer-side ID | Provider-side ID |
|---|---|---|
| PSC script execution | `EXT-PSC-PYR-01` | PYR local contract |
| PPL extension points | `EXT-PPL-PYR-01` | PYR local contract |
| UPR payroll extract | `EXT-UPR-PYR-01` | PYR local contract |
| SRC payroll extract | `EXT-SRC-PYR-01` | PYR local contract |
| UEI sales/purchase e-invoice | `EXT-UEI-ACR-01`, `EXT-UEI-ACP-01` | ACR/ACP local contracts |
| UEI ASP exchange | `EXT-UEI-ASP-01` | ASP external contract |
| ZAT sales/purchase e-invoice | `EXT-ZAT-ACR-01`, `EXT-ZAT-ACP-01` | ACR/ACP local contracts |
| ZAT Fatoora | `EXT-ZAT-FATOORA-01` | ZATCA external contract |
| VAT determination | `EXT-VAT-ACR-01`, `EXT-VAT-ACP-01` | ACR/ACP local contracts |
| GED employee master | `EXT-GED-HRS-01` | HRS local contract |
| JUR resolution | `EXT-JUR-CONSUMER-01` | Consumer-local contract |
| CSL script execution | `EXT-CSL-<MOD>-01` | Consumer-local contract |
| DEP calculation | `EXT-DEP-FAS-01` | FAS local contract |

Local IDs deliberately differ; integration adapters map them. No module requires another module's
specification to be understood.

---

## 5. Remaining Regulatory and Integration Items

| # | Item | Severity | Recommendation |
|---|---|---|---|
| R-1 | Legal/tax review of every effective-dated rule | Major | Obtain sign-off from UAE/KSA/Qatar/Bahrain/Oman/Kuwait counsel; the specs are business requirements, not legal advice. |
| R-2 | UAE GPSSA new-track subsidy mechanics and GCC extension | Major | Confirm 2.5% government share mechanics, salary cap, and GCC rates with GPSSA/ADPF. |
| R-3 | UAE EOSB cap basis (basic vs total wage) and resignation interpretation | Major | Confirm Article 51 wording and current practice. |
| R-4 | UAE WPS 85% denominator and exclusion evidence | Major | Confirm with MoHRE; UPR treats exclusions as evidence-based. |
| R-5 | UAE e-invoicing phase dates/ASP rules | Major | Re-verify MoF v2.1 and 2026 amendments before go-live; dates are configuration. |
| R-6 | Saudi GOSI new-track schedule and cap | Major | Confirm with GOSI; SRC exposes the rate schedule as effective-dated config. |
| R-7 | Saudi WPS deduction cap/20% test/compliance ratio | Major | Confirm with HRSD/Mudad; SRC keeps distinct rejection reasons. |
| R-8 | Saudi Nitaqat/Saudization quotas | Major | Configure by establishment size/activity; no universal quota asserted. |
| R-9 | ZATCA QR tag 9 semantics, XAdES stamp on standard invoices, retention period | Major | Confirm with ZATCA technical guidance; ZAT records these as OQs. |
| R-10 | VAT thresholds, return periods, and Qatar/Kuwait future implementation | Major | Re-verify with each tax authority; country packs are effective-dated. |
| R-11 | GED Qatar/Bahrain/Oman/Kuwait document sets | Major | Official portals were unavailable; verify against Hukoomi, LMRA, Oman MOL/ROP, Kuwait PAM. |
| R-12 | FAS ↔ DEP interface | Resolved | FAS 1.1.0 adds optional `EXT-FAS-DEP-01`; DEP defines `EXT-DEP-FAS-01`; the adapter maps the two local identifiers. FAS falls back to built-in methods when DEP is absent. |
| R-13 | JUR rule-pack content | Major | Populate UAE emirates/free zones and GCC country packs; the registry is specified but content is deployment data. |
| R-14 | PSC ↔ CSL boundary | Minor | Keep payroll governance in PSC and general customization in CSL; optional `EXT-CSL-PSC-01` is defined. |
| R-15 | Sources behind 403/WAF | Minor | UAE Hukoomi, Bahrain LMRA, Kuwait PAM, Oman MOL, Qiwa, Mudad were unavailable to automated fetches; specs disclose and mark derived content. |
| R-16 | HRS ↔ GED employee/dependent master | Resolved | HRS 1.1.0 adds optional `EXT-HRS-GED-01`; GED defines `EXT-GED-HRS-01`; manual master mode remains the approved fallback. |

---

## 6. Verification Evidence

- All 36 modules pass `_meta/tools/check_specs.py`.
- Total corpus: **1,625 FRs**, **260 interface blocks**, **553 reports**, **886 configuration
  parameters**, **220 unique source URLs**, ~159,000 lines / ~1,401,600 words.
- The 26 planned vertical directories under `verticals/` are **not counted**: they have no `SPEC.md`
  and are not registered in the checker.
- Regulatory specs use official sources where available: UAE u.ae/MoF/MoHRE/GPSSA/ILOE, Saudi
  ZATCA/GOSI/HRSD, Bahrain NBR, Oman Tax Authority, Qatar Hukoomi, ISO/IAS.
- Worked examples recomputed by authors: WPS 85% and shortfall, EOSB 21/30 and resignation tiers,
  GPSSA 20/26, ILOE 5/10, GOSI legacy/new and 45k cap, WPS 50% deduction cap, VAT 5/10/15 and
  inclusive/exclusive, ZATCA QR/hash/PIH/ICV, depreciation SL/DB/SYD/UOP/proration, document expiry
  and alert dates.
- No source code, repository, database schema, or vendor internal design was used.

---

## 6A. Platform Conformance

All 36 specifications now carry:

- Front matter `implementation_profile: postgresql-16` and `tenancy: tenant_id`.
- A local rule in §2.1 that every tenant-scoped entity has an immutable `tenant_id` as the leading
  key component and every numeric business value is BigDecimal-equivalent.
- **Appendix D — Platform Conformance**, restating PostgreSQL `NUMERIC` mapping, `BigDecimal` rules,
  tenant-leading natural keys, global exceptions, and conformance checks.

The 11 expansion modules and the RI18n/RL10n framework modules use the same profile. Representative
keys include
`(tenant_id, legal_entity_id, seller_trn, invoice_number)` for e-invoices,
`(tenant_id, legal_entity_id, wage_month)` for WPS obligations,
`(tenant_id, jurisdiction_code, domain, pack_code, version)` for rule packs,
`(tenant_id, employee_id, document_type_code, document_number, version)` for employee documents,
`(tenant_id, method_id, version_number)` for depreciation methods,
`(tenant_id, domain, object_code, script_code)` for scripts,
`(tenant_id, variation_point_id, jurisdiction_code, scope_type, scope_ref, effective_from)` for
regulatory bindings,
`(tenant_id, pack_id, version)` for localized pack releases, and
`(tenant_id, ledger_id, book_type, period_id)` for depreciation schedules.

No module uses binary floating point for business values; no module stores money as a JSON number;
no tenant-scoped table is specified without `tenant_id`.

---

## 7. Sign-Off

| Module | Structural | Self-Containment | Regulatory Consistency | Legal/Tax Review |
|---|---|---|---|---|
| PSC | Pass | Pass | Pass (PSC/CSL boundary) | N/A |
| PPL | Pass | Pass | Pass | N/A |
| UPR | Pass | Pass | Pass (dual GPSSA, WPS 340/2026) | Pending |
| UEI | Pass | Pass | Pass (v2.1, five-corner) | Pending |
| ZAT | Pass | Pass | Pass (Phase 1/2 distinct) | Pending |
| SRC | Pass | Pass | Pass (GOSI/WPS/EOSB) | Pending |
| VAT | Pass | Pass | Pass (non-uniform country packs) | Pending |
| GED | Pass | Pass | Pass (MVP/country matrix) | Pending |
| JUR | Pass | Pass | Pass | N/A |
| CSL | Pass | Pass | Pass | N/A |
| DEP | Pass | Pass | Pass | Pending (tax methods) |

**Conclusion:** the GCC regulatory and configuration stack is structurally complete and independently
implementable. The remaining work is legal/tax confirmation, country-pack content, and joint
integration testing, not specification completion.

---

## 8. Regulatory Internationalization and Localization Addendum

The 11-module expansion answered a coverage question: which country content exists. It did not answer
the extensibility question: how does the core stay flexible when a country changes, and how does the
organization produce and maintain the next pack without forking the core? On 2026-12-08 the corpus
added two framework modules (RI18n/RL10n) and three content modules for the current UAE/Qatar/Saudi
scope (QPR, GDT, GEC).

| Module | ID | FRs | Interfaces | Reports | Config | Structural |
|---|---|---:|---:|---:|---:|---|
| Regulatory Internationalization | RIN | 42 | 6 | 13 | 22 | Pass |
| Regulatory Localization | RLN | 39 | 6 | 13 | 22 | Pass |
| Qatar Payroll Regulatory Compliance | QPR | 36 | 4 | 12 | 20 | Pass |
| GCC Direct Tax | GDT | 38 | 6 | 14 | 22 | Pass |
| GCC Excise and Customs | GEC | 33 | 4 | 12 | 20 | Pass |
| Time and Attendance | TNA | 37 | 4 | 12 | 20 | Pass |
| Master Data Management | MDM | 37 | 8 | 14 | 28 | Pass |
| Sales and Order Management | SAL | 44 | 10 | 12 | 24 | Pass |
| Procurement | PUR | 47 | 8 | 16 | 27 | Pass |
| Inventory and Warehouse | INV | 42 | 6 | 15 | 24 | Pass |
| Expense Management | EXP | 48 | 9 | 14 | 32 | Pass |
| Customer Relationship Management | CRM | 43 | 7 | 13 | 28 | Pass |
| Projects and Timesheets | PRJ | 42 | 9 | 16 | 29 | Pass |
| Helpdesk and Support | HLP | 44 | 6 | 12 | 30 | Pass |
| Subscription and Recurring Billing | SUB | 45 | 8 | 12 | 33 | Pass |
| Document Management | DOC | 47 | 6 | 14 | 22 | Pass |

**The operational core is now specified.** MDM owns the golden party/item master, SAL owns
quote-to-delivery, PUR owns requisition-to-order, INV owns stock and valuation, and EXP owns expense
claims and reimbursement. Together with the finance, tax, payroll, and time modules, the corpus now
covers the universal SME operating backbone.

**Wave 2 adds the commercial and service layer.** CRM owns relationship pipeline and conversion to
SAL; PRJ owns projects, timesheets, billing determination, and job costing; HLP owns tickets, SLAs,
and entitlement; SUB owns subscriptions, recurring billing, and revenue handoff; DOC owns general
documents, retention, and signature evidence. GED remains the employee-document module.

**QPR, GDT, and GEC close the three-country content gaps.** QPR covers Qatar payroll (GRSIA, WPS,
EOSB, Qatarisation, minimum wage, contracts, final settlement). GDT covers CIT, Zakat, WHT, TP, DMTT,
and the tax provision for the UAE, Qatar, and Saudi Arabia. GEC covers excise and customs for the same
three states.

**RI18n owns the extensibility model.** It defines regulatory variation points and their
effective-dated bindings, localization profiles (language, calendar, currency, identifier, address),
statutory layouts and mandatory field sets, authority and filing profiles, local extensions, pack
manifests, conformance profiles and runs, change impact, and historical reconstruction. It does not
resolve jurisdictions, calculate, file, or post.

**RL10n owns the localization factory.** It defines the country-pack catalog and coverage matrix, the
regulatory horizon, change intake and triage, impact assessment, localization work items, legal and
translation review, certification, release, deployment, monitoring, retirement, emergency and
retroactive change, the localization kit, and KPIs. It does not define the variation model or the
jurisdiction registry.

**Boundary with the existing stack.**

| Question | Owner |
|---|---|
| Where is this entity regulated, and which pack applies? | JUR (jurisdiction registry) |
| Where does behavior vary, and which binding applies on a date? | RI18n |
| How is a pack produced, reviewed, certified, released, and maintained? | RL10n |
| What is the calculated amount, filing, invoice, or document result? | The domain module (UPR, SRC, VAT, UEI, ZAT, GED, PYR, ACP, ACR, GNL, FAS, HRS) |
| Who posts the accounting consequence? | The transaction-owning module; RI18n and RL10n post nothing |

**What the addendum changes.** All 36 modules pass the structural checker. The corpus totals are now
1,625 functional requirements, 260 interface blocks, 553 reports, 886 configuration parameters, 220
unique source URLs, and about 159,000 lines. RI18n/RL10n do **not** add country coverage: the gaps in
`_meta/gcc-regulatory-gap-analysis.md` (Oman Fawtara, Oman PIT, the four missing payroll regimes,
direct tax, excise, customs) remain the content backlog. They change the cost and risk of closing
that backlog, and they make the "GCC-specific ERP" claim defensible as a repeatable product line
rather than a set of one-off localizations.

---

## 9. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial GCC regulatory and configuration-stack consistency report. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added platform conformance (PostgreSQL 16+, BigDecimal-equivalent decimals, tenant_id-leading keys) and refreshed corpus totals. |
| 1.2.0 | 2026-12-08 | ERP Functional Specs project | Added the RI18n/RL10n framework addendum, the 22-module verification, and refreshed corpus totals. Country coverage gaps remain in the companion gap analysis. |
| 1.3.0 | 2026-12-08 | ERP Functional Specs project | Added QPR, GDT, and GEC for the UAE/Qatar/Saudi scope; the corpus is now 25 modules and all pass. |
| 1.4.0 | 2026-12-08 | ERP Functional Specs project | Added Time and Attendance (TNA) with biometric capture; the corpus is now 26 modules and all pass. |
| 2.1.0 | 2026-12-09 | ERP Functional Specs project | Added the operational core (MDM, SAL, PUR, INV, EXP); the corpus is now 31 modules and all pass. |
| 2.2.0 | 2026-12-09 | ERP Functional Specs project | Added Wave 2 (CRM, PRJ, HLP, SUB, DOC); the corpus is now 36 modules and all pass. |
| 2.3.0 | 2026-12-11 | ERP Functional Specs project | Added the 26 planned vertical directories; recorded that they are not counted in the core corpus. |
