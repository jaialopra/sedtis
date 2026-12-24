# GCC Regulatory Coverage — Gap Analysis

**Version:** 2.3.0  
**Date:** 2026-12-11  
**Status:** Planning analysis for authoring and review; not legal or tax advice  
**Scope:** The 36-module core corpus, with the current build scope of the UAE, Qatar, and Saudi Arabia;
assessed against the regulatory obligations of the six GCC member
states: the United Arab Emirates (AE), the Kingdom of Saudi Arabia (SA), Qatar (QA), the Kingdom of
Bahrain (BH), the Sultanate of Oman (OM), and the State of Kuwait (KW)  
**Companion:** `_meta/gcc-regulatory-consistency-report.md`, `_meta/regulatory-source-pack.md`,
`_meta/module-map.md`, `_meta/gcc-vertical-outlines.md`

> **Commercial verticals are separate.** The 26 planned vertical domains (property/facilities, local
> logistics, warehousing/3PL, construction, manpower, free zones, and so on) are outlined in
> `_meta/gcc-vertical-outlines.md`; they are not regulatory coverage gaps and are not counted in the
> 36-module core.
>
> **How to read this document.** *Covered* means a module owns the capability and a country pack
> exists. *Partial* means the framework exists but the country content, a rate, or a filing rule is
> unconfirmed. *Absent* means no module owns the capability. A gap is not automatically a defect:
> some domains may be deliberately outside ERP scope. Every gap therefore carries a decision and a
> priority, not only a recommendation to build.

---

## 1. Executive Summary

The corpus is **strong on the UAE and Saudi Arabia, thin on the other four GCC states, and silent on
direct tax, excise, and customs for all six.**

1. **Country coverage is asymmetric.** Of the 11 regulatory and configuration modules, four are
   dedicated country modules — UPR (UAE payroll), UEI (UAE e-invoicing), ZAT (Saudi e-invoicing), and
   SRC (Saudi payroll) — and all four are UAE or Saudi. Qatar, Bahrain, Oman, and Kuwait have **no
   payroll-compliance, e-invoicing, or direct-tax module**. They appear only as VAT packs (BH, OM),
   explicit `NOT_IMPLEMENTED` records (QA, KW), or rows in the GCC-wide GED and JUR registers.
2. **The biggest time-critical omission is Oman.** Oman's Fawtara e-invoicing mandate begins
   **1 April 2027 / 1 October 2027**, and Oman's Personal Income Tax Law takes effect at the
   **beginning of 2028**. Both need specification work before the 2026 baseline can be called
   GCC-complete.
3. **Direct tax has no owner anywhere in the corpus.** UAE corporate tax (9% since 2023), Saudi
   income tax (20%) and Zakat (2.5%), Qatar (10%), Oman (15%), Kuwait (15% for foreign entities), and
   Bahrain (0%, with a 15% DMTT) are all outside the current specifications. ACP supports a generic
   withholding-tax calculation and FAS supports tax books, but no module computes a corporate tax or
   Zakat return, a withholding-tax return, a transfer-pricing file, or a DMTT liability.
4. **Excise and customs have no owner.** Five states levy excise (AE, SA, BH, OM, QA); all six apply
   the GCC common customs tariff. GCCVAT explicitly excludes customs duty, excise, and corporate
   tax, which is correct for that module but leaves the capability unowned.
5. **The four missing country payroll regimes are not small variations of UPR/SRC.** Each has a
   different social-insurance authority and split, a different WPS platform and deadline, a different
   EOSB formula, and a different nationalisation programme. They need country packs, not a
   translation of the UAE or Saudi pack.
6. **Some omissions are correctly omitted.** Qatar and Kuwait have no VAT; Kuwait has no excise; Qatar,
   Bahrain, and Kuwait have no live e-invoicing mandate. The corpus should not invent them. They
   should be modelled as readiness/watch items, with effective-dated activation.
7. **Several partials are already tracked** in the existing consistency reports (Bahrain/Oman VAT
   filing rules, GED country-document verification, JUR pack content, UPR free-zone rules). This
   analysis separates those known partials from capabilities that have no owner at all.
8. **The framework/factory gap is now specified.** RI18n (regulatory internationalization) owns the
   variation model, effective-dated bindings, localization profiles, statutory layouts, pack
   manifests, and conformance. RL10n (regulatory localization) owns the country-pack catalog, change
   intake, impact, legal and translation review, certification, release, deployment, monitoring, and
   retirement. They do not add country coverage; they make the remaining country and tax packs
   cheaper, faster, and safer to produce.

**Bottom line:** the current build scope is the **UAE, Qatar, and Saudi Arabia**. For those three
states, QPR closes the Qatar payroll gap and GDT/GEC close the direct-tax, excise, and customs gaps,
so the remaining content gaps are narrower: Qatar e-invoicing is a draft, UAE free-zone employment and
Saudi SEZ packs are not yet authored, and the governance domains (UBO/ESR/AML/PDPL) are undecided.
Oman, Bahrain, and Kuwait are **deferred**: their payroll, e-invoicing, and tax packs remain in the
register and should be added as country packs, not hard-coded branches. The RI18n/RL10n framework is
in place; what remains is the deferred-country backlog, the narrow pack gaps, and legal review.

---

## 2. Method and Coverage Definitions

The analysis:

1. Read the 20 `SPEC.md` files for owned capabilities and explicit out-of-scope statements.
2. Read the two consistency reports, the regulatory briefs, and the source pack for known partials.
3. Built a domain-by-country matrix from the owned capabilities, not from directory names.
4. Checked current public sources for regimes that post-date the 2026-12-07 baseline (Oman Fawtara
   and PIT, Qatar e-invoicing and WPS, Bahrain EOSB reform, Kuwait KWPS and PIT/VAT status, UAE and
   Saudi direct-tax rates, excise, customs, and nationalisation programmes).
5. Classified each cell and each gap; assigned a priority and a candidate owner.

**Coverage levels**

| Level | Meaning |
|---|---|
| **Covered** | A module owns the capability and a country pack (or country-specific module) exists. |
| **Partial** | The capability framework exists, but country content, a rate, a filing rule, or an interface is unconfirmed. |
| **Placeholder** | The country is explicitly `NOT_IMPLEMENTED` or carried as a registry row only. |
| **Absent** | No module owns the capability for that country. |

**Priority**

| Priority | Meaning |
|---|---|
| **P0** | Live obligation or a statutory deadline inside the next planning cycle; a GCC sale is not credible without it. |
| **P1** | Live obligation in at least one target country; needed for a complete country pack. |
| **P2** | Emerging obligation or a completeness gap; needed within 12–24 months. |
| **P3** | Watch item, decision item, or a domain that may be deliberately out of scope. |

---

## 3. Coverage Map

### 3.1 Domain by country

Legend: **C** covered · **P** partial · **O** placeholder · **—** absent · **n/a** no such regime.

| Regulatory domain | AE | SA | QA | BH | OM | KW |
|---|---|---|---|---|---|---|
| Payroll social insurance | **C** UPR | **C** SRC | **C** QPR | **—** | **—** | **—** |
| End-of-service benefits | **C** UPR | **C** SRC | **C** QPR | **—** | **—** | **—** |
| Wage protection system (WPS) | **C** UPR | **C** SRC | **C** QPR | **—** | **—** | **—** |
| Nationalisation / workforce quotas | **C** UPR | **C** SRC | **C** QPR | **—** | **—** | **—** |
| Personal income tax withholding | n/a | n/a | n/a | n/a | **—** | n/a |
| Statutory labour parameters (leave, hours, minimum wage, notice) | **P** HRS | **P** HRS | **P** HRS | **P** HRS | **P** HRS | **P** HRS |
| Time and attendance / biometric capture | **C** TNA | **C** TNA | **C** TNA | **—** | **—** | **—** |
| Master data management | **C** MDM | **C** MDM | **C** MDM | **—** | **—** | **—** |
| Sales / order management | **C** SAL | **C** SAL | **C** SAL | **—** | **—** | **—** |
| Procurement / purchasing | **C** PUR | **C** PUR | **C** PUR | **—** | **—** | **—** |
| Inventory / warehouse | **C** INV | **C** INV | **C** INV | **—** | **—** | **—** |
| Expense management | **C** EXP | **C** EXP | **C** EXP | **—** | **—** | **—** |
| CRM / pipeline | **C** CRM | **C** CRM | **C** CRM | **—** | **—** | **—** |
| Projects / timesheets | **C** PRJ | **C** PRJ | **C** PRJ | **—** | **—** | **—** |
| Helpdesk / support | **C** HLP | **C** HLP | **C** HLP | **—** | **—** | **—** |
| Subscription / recurring billing | **C** SUB | **C** SUB | **C** SUB | **—** | **—** | **—** |
| Document management | **C** DOC | **C** DOC | **C** DOC | **—** | **—** | **—** |
| E-invoicing / continuous transaction control | **C** UEI | **C** ZAT | **—** | **—** | **—** | **—** |
| VAT | **C** GCCVAT | **C** GCCVAT | **O** | **P** GCCVAT | **P** GCCVAT | **O** |
| Excise tax | **C** GEC | **C** GEC | **C** GEC | **—** | **—** | n/a |
| Customs duty and declarations | **C** GEC | **C** GEC | **C** GEC | **—** | **—** | **—** |
| Corporate income tax | **C** GDT | **C** GDT | **C** GDT | **—** | **—** | **—** |
| Zakat | n/a | **C** GDT | n/a | n/a | n/a | n/a |
| Withholding tax | n/a | **C** GDT | **C** GDT | n/a | **—** | n/a |
| Transfer pricing / DMTT / Pillar Two | **C** GDT | **C** GDT | **C** GDT | **—** | **—** | **—** |
| Tax depreciation packs | **P** FAS/DEP | **P** FAS/DEP | **P** FAS/DEP | **P** FAS/DEP | **P** FAS/DEP | **P** FAS/DEP |
| Employee and dependent documents | **C** GED | **C** GED | **C** GED | **C** GED | **C** GED | **C** GED |
| Jurisdiction hierarchy and rule packs | **C** JUR | **C** JUR | **C** JUR | **C** JUR | **C** JUR | **C** JUR |
| UBO / economic substance / AML / PDPL | **—** | **—** | **—** | **—** | **—** | **—** |

### 3.2 What the map says

- **For the current build scope (AE, QA, SA), the core domains are covered**: payroll (UPR, SRC,
  QPR), e-invoicing (UEI, ZAT; Qatar is a draft), VAT (GCCVAT), excise/customs (GEC), direct tax
  (GDT), documents (GED), and jurisdiction (JUR). The remaining AE/QA/SA gaps are Qatar e-invoicing
  readiness, UAE free-zone employment packs, Saudi SEZ packs, some statutory-labour packs, and the
  governance domains (UBO/ESR/AML/PDPL).
- **Oman, Bahrain, and Kuwait are deferred**: their payroll, e-invoicing, and tax packs are absent
  and should be added as country packs, not hard-coded branches.
- **The GCC-wide modules do real work**: GED covers documents for all six, JUR covers jurisdiction
  and rule-pack resolution for all six, and GCCVAT covers the four VAT states. The corpus is not
  UAE/Saudi-only at the registry and document layers; it is UAE/Saudi-only at the **calculation and
  filing** layers.
- **The VAT map is more nuanced than "four covered, two absent"**: Bahrain and Oman have rates and
  thresholds but unconfirmed return frequency, due dates, and group rules (see §6.4 and §6.5);
  Qatar and Kuwait are correctly `NOT_IMPLEMENTED` but need a readiness path.

**Scope note (2026-12-08).** The map now records the **UAE/Qatar/Saudi build scope**. QPR covers
Qatar payroll; GDT covers CIT, Zakat, WHT, TP, and DMTT for the three states; GEC covers excise and
customs for the three states; TNA covers time and attendance with biometric capture; MDM, SAL, PUR,
INV, and EXP cover the operational core; CRM, PRJ, HLP, SUB, and DOC cover the commercial and
service layer for the three states. The BH/OM/KW columns remain roadmap cells, not current commitments.

**Two "C" cells are registry-level, not content-complete.** GED's six-country packs are MVP-level and
some document sets still need authority verification (R-11); JUR's six-country hierarchy is specified
but its pack content is deployment data (R-13). The map records ownership, not the completeness of
every pack.

---

## 4. What Is Already Covered (Do Not Rebuild)

| Capability | Owner | Scope already specified |
|---|---|---|
| UAE payroll compliance | **UPR** | WPS Resolution 340/2026, EOSB 21/30-day bands, GPSSA legacy 20% and new-entrant 26% tracks, ADPF, GCC extension, ILOE AED 5/10, Emiratisation 2%/10%, final settlement |
| Saudi payroll compliance | **SRC** | GOSI legacy/new tracks, SAR 45,000 cap, WPS/Mudad rules, EOSB and resignation tiers, Qiwa, Nitaqat/Saudization |
| UAE e-invoicing | **UEI** | PINT AE, five-corner ASP model, FTA reporting, 2027 phases, retention, v2.1 guidelines |
| Saudi e-invoicing | **ZAT** | ZATCA Phase 1 generation and Phase 2 integration, UBL 2.1 KSA, QR TLV, XAdES, UUID/ICV/PIH, clearance/reporting, CSID |
| VAT | **GCCVAT** | AE 5%, SA 15%, BH 10%, OM 5%; thresholds; intra-GCC supplies; 2026 framework amendment; Qatar/Kuwait `NOT_IMPLEMENTED`; tax groups, reverse charge, import VAT, returns |
| Employee and dependent documents | **GED** | Six-country document catalogues, expiry, renewal, verification, work-eligibility blocking, confidentiality, retention |
| Jurisdiction and rule packs | **JUR** | Six countries, UAE emirates/free zones, aliases, assignments, effective-dated pack registry and resolution |
| Payroll scripting / plugin governance | **PSC/PPL** | Script authoring, testing, approval, execution; extension-pack lifecycle |
| Customisation scripting | **CSL** | Business-rule language and jurisdiction-scoped script registry |
| Depreciation methods | **DEP/FAS** | Configurable methods, schedules, tax books, book-versus-tax differences |

**Consequences for the gap register:** the new work is mostly **country packs and three new tax
domains**, not a redesign of the registry, document, or posting architecture. JUR already declares
`CORPORATE_TAX`, `WITHHOLDING`, `CUSTOM`, `SOCIAL_SECURITY`, `LABOR`, and `DATA_PROTECTION` rule
domains; GCCVAT already models country packs; UPR/SRC already establish the
calculate-evidence-file pattern. The corpus has the joints; it lacks the limbs.

---

## 5. Gap Register

> **Status at 2026-12-08.** For the current UAE/Qatar/Saudi build scope, **G-02** (Qatar payroll) is
> closed by QPR; **G-09** (CIT), **G-10** (Zakat), **G-11** (WHT), and **G-14/G-15** (excise/customs)
> are closed for these three states by GDT/GEC. Time and attendance is specified by TNA; the
> operational core (MDM, SAL, PUR, INV, EXP) and the commercial/service layer (CRM, PRJ, HLP, SUB,
> DOC) are now specified for the three states. The remaining content is the enrichment register in
> `_meta/erpnext-odoo-parity.md`, Wave 3/4 modules, and the deferred-country packs. **G-01, G-03, G-04, G-05, G-07, G-08** and the
> remaining country-specific gaps are deferred. The register is retained as the roadmap for Oman,
> Bahrain, Kuwait, and the narrower pack gaps.

### 5.1 Country Payroll Regimes (the largest functional gap)

#### G-01 — Oman payroll statutory regime

| Field | Detail |
|---|---|
| **Countries** | Oman |
| **Current state** | Absent. Oman appears in JUR, GED, GCCVAT, and as a phrase in PayrollPlugin; no payroll-compliance module owns SPF, WPS, EOSB, or Omanisation. |
| **What is missing** | Social Protection Fund (SPF) contributions and branch split; expatriate cover and its phase-in; wage protection through the CBO/MoL WPS; end-of-service gratuity under the Social Protection Law; Omanisation measurement; sick-leave insurance from 19 July 2026; establishment registration and filing evidence. |
| **Why it matters** | Any Oman private-sector payroll needs SPF, WPS, and EOSB at go-live. Omanisation is enforced through work-permit issuance, so it affects hiring, not only reporting. |
| **Priority** | **P0** — Oman is a stated GCC market and the 2027/2028 deadlines are close. |
| **Candidate owner** | `GCCPayrollStatutory` (OM pack) or `OmanRegulatoryCompliance` |

#### G-02 — Qatar payroll statutory regime

| Field | Detail |
|---|---|
| **Countries** | Qatar |
| **Current state** | Absent. GED and JUR carry Qatar rows; no payroll compliance. |
| **What is missing** | GRSIA contributions (employee/employer split, contributory wage and cap), WPS rules and the 2026 payment-window amendment, EOSB/gratuity (21 days' basic wage per year, last basic wage), Qatarisation under Law No. 12 of 2024, contract authentication, and filing evidence. |
| **Why it matters** | Qatar is a live GCC payroll market; GRSIA and WPS are mandatory for private-sector employers. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCPayrollStatutory` (QA pack) or `QatarRegulatoryCompliance` |

#### G-03 — Bahrain payroll statutory regime

| Field | Detail |
|---|---|
| **Countries** | Bahrain |
| **Current state** | Absent. GED and JUR carry Bahrain rows; no payroll compliance. |
| **What is missing** | SIO contributions for Bahraini and expatriate employees; the 2024 expatriate EOSB scheme funded through SIO; WPS through LMRA-approved banks and payment providers; Bahrainisation ratio and LMRA work-permit linkage; filing and payment evidence. |
| **Why it matters** | Bahrain mandates WPS for all private-sector employers and has a distinct EOSB funding model for expatriates. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCPayrollStatutory` (BH pack) or `BahrainRegulatoryCompliance` |

#### G-04 — Kuwait payroll statutory regime

| Field | Detail |
|---|---|
| **Countries** | Kuwait |
| **Current state** | Absent. GED and JUR carry Kuwait rows; no payroll compliance. |
| **What is missing** | PIFSS contributions and ceilings (Kuwaiti and GCC nationals; expatriates excluded); the new Kuwait Wage Payment System (KWPS) and PAM oversight; EOSB under Labour Law No. 6 of 2010 (different monthly and daily scales, 1.5-year cap); Kuwaitisation sector quotas; filing evidence. |
| **Why it matters** | Kuwait is a live GCC payroll market, and KWPS is a 2026 change that payroll and banking flows must absorb. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCPayrollStatutory` (KW pack) or `KuwaitRegulatoryCompliance` |

#### G-05 — Oman personal income tax withholding (2028)

| Field | Detail |
|---|---|
| **Countries** | Oman |
| **Current state** | Absent. PYR has no PIT capability; UPR is UAE-only; SRC is Saudi-only. |
| **What is missing** | Royal Decree No. 56/2025: PIT on a natural person's total income above **OMR 42,000** per year at **5%**, effective at the beginning of **2028**, with deductions and exemptions (education, healthcare, inheritance, zakat, donations, primary housing). Payroll needs an annualised cumulative withholding design, year-end reconciliation, and a PIT return/evidence pack. The executive regulations are still to be issued. |
| **Why it matters** | This is the first personal income tax in the GCC. It changes payroll gross-to-net for Omani and resident employees above the threshold. |
| **Priority** | **P0 design / P1 build** — live 2028, but the data model and payroll interface should be designed now. |
| **Candidate owner** | `GCCPayrollStatutory` (OM PIT pack) with PYR execution; UPR does not own it |

#### G-06 — Nationalisation beyond the UAE and Saudi Arabia

| Field | Detail |
|---|---|
| **Countries** | Oman, Qatar, Bahrain, Kuwait |
| **Current state** | Partial. UPR owns Emiratisation; SRC owns Nitaqat/Saudization. No equivalent for the other four. |
| **What is missing** | Omanisation (including the "at least one Omani" rule for established firms and sector rates); Qatarisation under Law No. 12 of 2024 (no fixed universal percentage; ministry-approved plans); Kuwaitisation sector quotas; Bahrainisation and the LMRA parallel system. Measurement, target, gap, contribution/fine, and evidence. |
| **Why it matters** | Quotas affect work-permit issuance and establishment classification; they are not only HRS reporting. |
| **Priority** | **P1** — can be delivered inside the country payroll packs |
| **Candidate owner** | `GCCPayrollStatutory` country packs; UPR/SRC keep their existing ownership |

### 5.2 E-Invoicing and Continuous Transaction Control

#### G-07 — Oman Fawtara

| Field | Detail |
|---|---|
| **Countries** | Oman |
| **Current state** | Absent. GCCVAT lists "e-invoicing readiness" as an open question (VAT-OQ-004); no module owns Fawtara. |
| **What is missing** | Tax Authority Decision No. 189/2026 amending the VAT Executive Regulations: structured e-invoice and credit/debit note issuance, transmission, and archiving; the five-corner Peppol model; accredited service providers; UBL XML; real-time reporting to the OTA; B2B and covered B2C scope; invoice data fields; retention; **Phase One 1 April 2027** and **Phase Two 1 October 2027** (threshold to be configured and verified). |
| **Why it matters** | This is a hard 2027 deadline in a stated GCC market, and it is the closest structural analogue to the UAE's PINT AE model. It is the single most time-critical spec gap in the corpus. |
| **Priority** | **P0** |
| **Candidate owner** | `GCCEInvoicing` (OM pack) or `OmanEInvoicing` |

#### G-08 — Qatar, Bahrain, and Kuwait e-invoicing readiness

| Field | Detail |
|---|---|
| **Countries** | Qatar, Bahrain, Kuwait |
| **Current state** | Absent, correctly. Qatar's Cabinet approved a draft e-invoicing law on 6 May 2026 but it is not in force and no scope, format, or date is published. Bahrain has no B2G/B2B/B2C mandate; the NBR is preparing a framework. Kuwait has no mandate and no confirmed date. |
| **What is missing** | A readiness capability, not a live mandate: jurisdiction status, future pack registration, document/field mapping, service-provider selection, and an activation gate. The risk is building a bespoke Qatari/Bahraini/Kuwaiti format before the law is published. |
| **Why it matters** | A GCC e-invoicing module that hard-codes only AE/SA/OM will need rework when these mandates land. A country-pack design with an `IMPLEMENTED / PILOT / DRAFT / NONE` status absorbs them. |
| **Priority** | **P3 watch** — do not build formats; build the status model and a pack slot |
| **Candidate owner** | `GCCEInvoicing` (future packs); JUR status |

### 5.3 Direct Tax

#### G-09 — Corporate income tax computation and returns

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Absent. GCCVAT explicitly excludes corporate income tax. GNL has an income-tax expense account and FAS supplies deferred-tax inputs, but no module computes taxable income, adjustments, losses, incentives, or a CIT return. |
| **What is missing** | Country packs for: UAE 9% (with free-zone qualifying-income and DMTT interactions); Saudi 20% (with Zakat for Saudi/GCC ownership); Qatar 10%; Bahrain 0% (with 15% DMTT); Oman 15%; Kuwait 15% (foreign entities, with 15% DMTT). Taxable-income computation from GNL/FAS, book-tax differences, loss carry-forward, advance payments, return preparation, assessment, and evidence. |
| **Why it matters** | This is the largest **domain** gap, not just a country gap: even the UAE and Saudi modules stop at VAT/e-invoicing and payroll. A GCC ERP that cannot support a CIT return is incomplete for the finance function. |
| **Priority** | **P1** — UAE and Saudi first (live regimes), then OM/QA/KW/BH |
| **Candidate owner** | `GCCDirectTax` (or `GCCTaxCompliance`) |

#### G-10 — Zakat

| Field | Detail |
|---|---|
| **Countries** | Saudi Arabia |
| **Current state** | Absent. The module named `SaudiZatca` covers e-invoicing only, despite ZATCA's name covering Zakat, Tax, and Customs. |
| **What is missing** | Zakat base computation (equity-and-liability or adjusted-net-income method), 2.5% rate, mixed Saudi/GCC and foreign ownership, zakat return, payment, and evidence; coordination with CIT for mixed-ownership entities. |
| **Why it matters** | Zakat is a core Saudi filing for Saudi-owned and mixed entities; it is not a variant of CIT and cannot be bolted onto a VAT return. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCDirectTax` (SA pack) |

#### G-11 — Withholding tax

| Field | Detail |
|---|---|
| **Countries** | Saudi Arabia, Qatar, Oman; Kuwait retention; UAE and Bahrain no WHT |
| **Current state** | Partial. ACP and ACR have a generic withholding-tax calculation, certificate, liability, remittance, and register. No country rate packs, treaty relief, thresholds, or WHT return. |
| **What is missing** | Saudi rates (5% dividends/interest/rent/technical services; 15% royalties; 20% related-party services), Qatar 5% on specified payments, Oman 10%, Kuwait's 5% contract retention until tax clearance (not a WHT), treaty-rate application, gross-up, certificates, and periodic returns. |
| **Why it matters** | ACP can calculate a number today, but without country packs and a return the organisation cannot evidence compliance. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCDirectTax` (WHT packs); ACP/ACR execute and post |

#### G-12 — Transfer pricing, DMTT, and Pillar Two

| Field | Detail |
|---|---|
| **Countries** | All six, with different scopes |
| **Current state** | Absent. GCCVAT excludes transfer pricing and permanent-establishment analysis. |
| **What is missing** | Related-party transaction register, TP documentation readiness, master/local file evidence, CbCR, and DMTT computation for in-scope MNE groups (UAE, Bahrain, and Kuwait are confirmed; verify Qatar, Oman, and Saudi). |
| **Why it matters** | DMTT is live for large MNEs in several GCC states; TP documentation is a standard audit request. This is a specialist domain and may be a separate tax engine rather than ERP. |
| **Priority** | **P2** — decide build vs integrate |
| **Candidate owner** | `GCCDirectTax` (TP/DMTT pack) or an external tax engine |

#### G-13 — Current and deferred tax provision

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Partial. FAS calculates tax depreciation and book-versus-tax differences and supplies deferred-tax inputs; GNL has an income-tax expense account; no module computes the current tax provision, deferred tax movement, or tax note. |
| **What is missing** | Period-end current-tax computation, effective-tax-rate reconciliation, deferred-tax roll-forward, uncertain-tax-position register, and disclosure evidence. |
| **Why it matters** | IFRS financial statements need current and deferred tax; FAS alone does not close the gap. |
| **Priority** | **P2** |
| **Candidate owner** | `GCCDirectTax` with GNL/FAS |

### 5.4 Indirect Tax Beyond VAT

#### G-14 — Excise tax

| Field | Detail |
|---|---|
| **Countries** | UAE, Saudi Arabia, Bahrain, Oman, Qatar (Kuwait has no excise) |
| **Current state** | Absent. GCCVAT excludes excise. |
| **What is missing** | Excise goods catalogue, rates and calculation basis (retail selling price, quantity, or tier), registration, import/production triggers, digital stamps, returns, payment, and evidence. Rates and bases differ: UAE 100% tobacco/energy, 50% carbonated, 20% sweetened; Saudi 100% tobacco/energy/e-cigarettes with per-litre sweetened tiers; Bahrain 100% tobacco/energy, 50% carbonated; Oman 100% tobacco/energy/e-cigarettes/alcohol/pork, 50% soft and sweetened drinks; Qatar 100% tobacco/energy/special-purpose goods, 50% carbonated. |
| **Why it matters** | Any manufacturer, importer, or distributor of excise goods needs it; it also interacts with import VAT and customs value. |
| **Priority** | **P1** |
| **Candidate owner** | `GCCExciseAndCustoms` |

#### G-15 — Customs duty and declarations

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Absent. GCCVAT uses a customs value and duty supplied as import evidence, but does not calculate either; FAS can capitalise customs duty as an asset cost. |
| **What is missing** | GCC common customs tariff (generally 5%, with exceptions), customs value, tariff classification, origin, duty calculation, import declaration evidence, duty drawback, and the import-VAT handoff. Each state has its own customs authority and declaration platform. |
| **Why it matters** | Import VAT and landed cost depend on it; a GCC ERP with procurement but no customs capability forces a spreadsheet. |
| **Priority** | **P1** — scope decision first (ERP vs trade/logistics system) |
| **Candidate owner** | `GCCExciseAndCustoms` or a trade-compliance module |

#### G-16 — VAT country-pack completion

| Field | Detail |
|---|---|
| **Countries** | Bahrain, Oman (partial); Qatar, Kuwait (readiness) |
| **Current state** | Partial. GCCVAT has Bahrain and Oman rates and thresholds, but records "None configured" for e-invoicing, "Confirm with NBR/OTA" for return frequency and due date, and open questions VAT-OQ-003/VAT-OQ-004. Qatar and Kuwait are `NOT_IMPLEMENTED` with `VAT-E-002`. |
| **What is missing** | Confirmed Bahrain and Oman return periods, due dates, group rules, voluntary thresholds, and e-invoicing handoff (Oman Fawtara). For Qatar and Kuwait, a readiness path (monitor, register a pack, activate by effective date) rather than calculation. |
| **Why it matters** | A cross-border GCC VAT determination can be correct while the filing calendar is wrong; the pack is not production-complete until the filing rules are confirmed. |
| **Priority** | **P1** for BH/OM confirmation; **P3** for QA/KW |
| **Candidate owner** | GCCVAT |

### 5.5 Workforce, Labour, and Cross-Border

#### G-17 — Statutory labour parameter packs

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Partial. HRS has a generic effective-dated statutory-leave and overtime model (for example, a 90-day UAE maternity rule), but no six-country content packs for annual leave, sick leave, maternity/paternity, working hours, overtime, probation, notice, or minimum wage. |
| **What is missing** | Country packs for the labour-law minima and defaults, with effective dates and legal-review status. Examples: Qatar's minimum wage (QAR 1,800 basic plus accommodation and food allowances where not provided, 2021 reform); Oman's minimum wage for nationals; Bahrain and Kuwait sector rules; Saudi and UAE rules already partly encoded in SRC/UPR. |
| **Why it matters** | HRS config can express the rules, but an empty pack means every deployment re-derives the law; that is where compliance errors enter. |
| **Priority** | **P2** |
| **Candidate owner** | HRS (labour packs) or `GCCPayrollStatutory` (shared with payroll) |

#### G-18 — GCC cross-border social insurance and free-zone regimes

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Partial. UPR models the GCC Insurance Protection Extension Program for GCC nationals working in the UAE, and supports a `FREE_ZONE_SPECIFIC` flag, but explicitly does not assert DIFC/ADGM or other zone rules (UPR-OQ-009). SRC has no equivalent cross-border extension. |
| **What is missing** | Inbound and outbound GCC-national social-insurance treatment for each state; free-zone and financial-zone employment regimes (DIFC Employment Law and DEWS, ADGM, Saudi SEZs, Qatar QFC, Bahrain, Oman, Kuwait zones); zone-specific WPS/EOSB/visa rules. |
| **Why it matters** | A GCC group with entities in multiple zones cannot assume the mainland pack applies; getting this wrong is a direct compliance and cost error. |
| **Priority** | **P2** — start with DIFC/ADGM (largest UAE exposure) and Saudi SEZs |
| **Candidate owner** | UPR/SRC extensions; JUR zone packs |

### 5.6 Governance and Decision Items

#### G-19 — UBO, economic substance, AML, and data protection

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Absent. JUR declares a `DATA_PROTECTION` rule domain; GED has confidentiality classes and retention; no module owns UBO registers, economic-substance reporting, AML/CFT, sanctions screening, or PDPL compliance. |
| **What is missing** | A scope decision. UBO/ESR are entity-registry obligations; AML/sanctions are typically a separate compliance system; PDPL touches employee and customer data in HRS/GED/ACR. |
| **Why it matters** | If the ERP is the system of record for legal entities and employee data, auditors will ask for UBO and PDPL evidence. But building a full AML platform inside an ERP is usually wrong. |
| **Priority** | **P3** — decide in/out; do not build by default |
| **Candidate owner** | Decision; possibly GED/HRS for PDPL, a separate compliance module for UBO/AML |

#### G-20 — Statutory financial reporting, audit, and retention

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Partial. GNL produces IFRS-style statements; UEI/ZAT/VAT have retention rules; no module owns statutory filing formats, audit schedules, or a unified country retention calendar. |
| **What is missing** | Statutory financial statement formats by jurisdiction, auditor schedules, filing deadlines, and a consolidated retention/legal-hold calendar across tax, payroll, e-invoicing, and company law. |
| **Why it matters** | Retention periods differ (for example, UAE e-invoicing 5/7 years; VAT and company-law periods vary). A single global retention rule is either non-compliant or over-retentive. |
| **Priority** | **P3** — confirm whether statutory filing is in scope |
| **Candidate owner** | GNL (statements) + `GCCDirectTax`/GED (retention) |

#### G-21 — Tax depreciation country packs

| Field | Detail |
|---|---|
| **Countries** | All six |
| **Current state** | Partial. FAS and DEP provide tax books, statutory parameters, bonus allowances, and book-versus-tax differences; the country content (rates, lives, pooling, caps) is not populated. |
| **What is missing** | Effective-dated tax depreciation packs per country, coordinated with the CIT pack. |
| **Why it matters** | Tax depreciation feeds the CIT computation; leaving it empty pushes the work into spreadsheets and breaks the FAS-to-CIT evidence chain. |
| **Priority** | **P2** |
| **Candidate owner** | DEP/FAS with `GCCDirectTax` |

---

## 6. Country Notes

### 6.1 United Arab Emirates

**Covered:** WPS (Resolution 340/2026), EOSB, GPSSA/ADPF, ILOE, Emiratisation, final settlement (UPR);
PINT AE e-invoicing and FTA reporting (UEI); VAT 5% (GCCVAT); employee documents (GED); jurisdiction
and free-zone hierarchy (JUR).

**Missing:**

1. **Corporate tax (9%) and DMTT (15%).** Live since 2023 and 2025 respectively; no module computes
   taxable income, qualifying free-zone income, or a CIT return.
2. **Excise tax.** Live; UAE rates and digital stamps are not modelled.
3. **Customs.** The UAE is a GCC customs-union member; no declaration/duty capability.
4. **Transfer pricing and UBO/ESR.** UAE TP rules for MNE groups, UBO register, and economic-substance
   regulations have no owner.
5. **Free-zone employment regimes.** UPR explicitly defers DIFC/ADGM and other zone-specific
   employment rules to configuration and legal review (UPR-OQ-009); no zone packs exist.

**Note:** the UAE VAT pack is complete for rate and threshold; the gap is the tax domains beyond
VAT, not VAT itself.

**Update (2026-12-08):** GDT now covers UAE CIT, DMTT, WHT, TP, and the tax provision; GEC covers
UAE excise and customs. Remaining: DIFC/ADGM employment packs, UBO/ESR/PDPL, and statutory reporting.

**Verdict:** UAE payroll, e-invoicing, and the direct/indirect tax footprint are now specified. The
remaining gaps are zone employment, governance, and reporting.

### 6.2 Saudi Arabia

**Covered:** GOSI, WPS/Mudad, EOSB, Qiwa, Nitaqat/Saudization (SRC); ZATCA Phase 1/2, UBL, QR, hash,
CSID (ZAT); VAT 15% (GCCVAT); documents (GED); jurisdiction (JUR).

**Missing:**

1. **Corporate income tax (20%) and Zakat (2.5%).** The `SaudiZatca` module is e-invoicing only,
   despite ZATCA's broader remit. There is no CIT return, Zakat base, or mixed-ownership computation.
2. **Withholding tax.** ACP has a generic WHT calculation, but no Saudi rate pack, treaty relief,
   certificate, or WHT return.
3. **Excise tax.** Live; the December 2025 amendments (effective 1 January 2026) changed
   classification, rates, and sweetened-beverage tiers; not modelled.
4. **Customs.** ZATCA is the customs authority; no declaration/duty capability.
5. **Transfer pricing, DMTT/Pillar Two, and regional-headquarters tax incentives.** No owner.
6. **Special economic zones.** Saudi SEZ incentives and employment rules are not modelled.

**Note:** the Saudi VAT pack is complete for rate and threshold, and ZAT covers the e-invoicing
handoff.

**Update (2026-12-08):** GDT now covers Saudi CIT, Zakat, WHT, TP, and DMTT; GEC covers Saudi excise
and customs. Remaining: SEZ packs, UBO/ESR/PDPL, and statutory reporting.

**Verdict:** Saudi payroll, e-invoicing, direct tax, and customs are now specified. The remaining gaps
are SEZs, governance, and reporting.

### 6.3 Qatar

**Covered:** VAT is correctly `NOT_IMPLEMENTED`; employee documents (GED); jurisdiction (JUR).

**Missing:**

1. **Payroll compliance.** GRSIA contributions (employee/employer split, contributory wage and cap),
   WPS (2026 amendment: wages due on the first day of the month with a seven-day transfer window),
   EOSB (21 days' basic wage per year), Qatarisation under Law No. 12 of 2024, contract
   authentication, and filing evidence.
2. **E-invoicing.** The Cabinet approved a draft law on 6 May 2026; it is not in force and no scope,
   format, or date is published. Build readiness, not a format.
3. **Direct tax.** CIT 10%, WHT 5% on specified payments, and TP/DMTT readiness (verify scope).
4. **Excise.** Live since 2019: 100% tobacco, energy drinks, and special-purpose goods; 50%
   carbonated drinks.
5. **Customs.** GCC common tariff; no capability.

**Not a gap:** Qatar has no VAT. A readiness slot and a status record are enough; do not build a
rate.

**Update (2026-12-08):** QPR now covers Qatar payroll; GDT covers Qatar CIT, WHT, TP, and DMTT; GEC
covers Qatar excise and customs. Remaining: e-invoicing readiness (draft law) and UBO/ESR/PDPL.

**Verdict:** Qatar payroll and tax are now specified. E-invoicing and VAT remain watch items; no VAT
is in force.

### 6.4 Bahrain

**Covered:** VAT 10% (GCCVAT, partial); employee documents (GED); jurisdiction (JUR).

**Missing:**

1. **Payroll compliance.** SIO contributions (Bahraini and expatriate), the 2024 expatriate EOSB
   scheme funded through SIO, WPS through LMRA-approved channels, Bahrainisation and LMRA work-permit
   linkage, and filing evidence.
2. **E-invoicing.** No B2G/B2B/B2C mandate; the NBR is preparing a framework. Build readiness only.
3. **Direct tax.** No general CIT; DMTT 15% for in-scope MNEs; TP/DMTT and UBO/ESR obligations
   (verify scope).
4. **Excise.** Live: 100% tobacco and energy drinks; 50% carbonated drinks.
5. **Customs.** GCC common tariff; no capability.
6. **VAT pack completion.** Voluntary threshold, return frequency, due date, and group rules are
   unconfirmed (VAT-OQ-003); the pack is not production-complete.

**Deferred (2026-12-08):** Bahrain is outside the current build scope. A payroll pack, VAT pack
completion, and direct-tax/excise/customs packs remain roadmap items.

### 6.5 Oman

**Covered:** VAT 5% (GCCVAT, partial); employee documents (GED); jurisdiction (JUR).

**Missing:**

1. **E-invoicing (Fawtara).** Tax Authority Decision No. 189/2026; five-corner Peppol model;
   accredited service providers; UBL XML; real-time OTA reporting; Phase One **1 April 2027** and
   Phase Two **1 October 2027**. This is the most time-critical gap in the corpus.
2. **Payroll compliance.** SPF contributions and branch split (including the 19 July 2026 sick-leave
   insurance), expatriate cover and phase-in, WPS through the CBO/MoL, EOSB under the Social
   Protection Law, Omanisation, and filing evidence.
3. **Personal income tax (2028).** 5% on total income above OMR 42,000; deductions and exemptions;
   executive regulations pending. Payroll needs cumulative withholding and a PIT return.
4. **Direct tax.** CIT 15%, WHT 10%, and TP/DMTT (verify scope).
5. **Excise.** Live: 100% tobacco, energy drinks, e-cigarettes, alcohol, and pork; 50% soft and
   sweetened drinks.
6. **Customs.** GCC common tariff; no capability.
7. **VAT pack completion.** Return frequency, due date, group rules, and e-invoicing handoff are
   unconfirmed (VAT-OQ-004).

**Deferred (2026-12-08):** Oman is outside the current build scope. Fawtara (2027), payroll and PIT
(2028), and the tax packs remain roadmap items.

### 6.6 Kuwait

**Covered:** VAT is correctly `NOT_IMPLEMENTED`; employee documents (GED); jurisdiction (JUR).

**Missing:**

1. **Payroll compliance.** PIFSS for Kuwaiti and GCC nationals (expatriates excluded), contribution
   ceilings, the new KWPS and PAM oversight, EOSB under Labour Law No. 6 of 2010 (different monthly
   and daily scales; 1.5-year cap), Kuwaitisation sector quotas, and filing evidence.
2. **Direct tax.** 15% CIT on foreign entities, 15% DMTT for in-scope MNEs; no statutory WHT, but a
   5% contract retention until a tax-clearance certificate is presented — an ACP process nuance that
   must not be modelled as WHT.
3. **E-invoicing.** Proposed only; no date, model, or format. Build readiness only.
4. **Customs.** GCC common tariff; no capability.

**Watch items:** neither VAT nor excise is in force, so neither should be built. The draft Business
Profits Tax Law circulated in 2024 was not enacted as at late 2026; monitor it, but do not model it as
law.

**Deferred (2026-12-08):** Kuwait is outside the current build scope. Payroll, KWPS, tax, and the 5%
retention rule remain roadmap items.

---

## 7. Recommended Target Architecture

### 7.1 Design principles

1. **Keep the calculate/evidence vs post separation.** New tax modules calculate, validate, file, and
   evidence; GNL/ACP/ACR/FAS/PYR post. This preserves the existing ownership boundary and avoids double
   posting.
2. **Use country packs, not country forks, where the process is shared.** Payroll statutory
   calculations, e-invoicing exchange, and direct-tax returns are structurally similar across the
   GCC; the differences are rates, bases, deadlines, authorities, and forms.
3. **Keep the existing country-specific modules.** UPR, SRC, UEI, and ZAT are detailed and pass
   structural checks; do not refactor them into a new framework as part of this gap closure. New
   countries can use a generic module with packs.
4. **Register everything in JUR.** JUR already declares `SOCIAL_SECURITY`, `LABOR`, `WITHHOLDING`,
   `CORPORATE_TAX`, `CUSTOM`, and `DATA_PROTECTION` domains. New packs should use those domains and
   the existing effective-dating/approval model.
5. **Make absence explicit.** A country/domain with no regime (Qatar/Kuwait VAT, Kuwait excise,
   Bahrain/Kuwait e-invoicing) should be a status record, not an empty implementation.

### 7.2 Candidate modules

| Candidate | ID | Owns | Posts? | Priority |
|---|---|---|---|---|
| **Qatar Payroll Compliance** | QPR | GRSIA, WPS, EOSB, Qatarisation, minimum wage, contract authentication, final settlement | No; PYR posts | **Specified** — `QatarPayrollRegulatoryCompliance` |
| **GCC Direct Tax** | GDT | CIT, Zakat, WHT, TP, DMTT, current/deferred tax provision; AE/QA/SA packs | No; GNL posts | **Specified** — `GCCDirectTax` |
| **GCC Excise and Customs** | GEC | Excise goods/rates/returns; customs declarations, tariff, valuation, duty, import-VAT handoff, drawback, landed cost; AE/QA/SA packs | No; ACP/ACR/GNL/FAS post | **Specified** — `GCCExciseAndCustoms` |
| **GCC Payroll Statutory** | GPS | Payroll statutory calculation and filing for OM, BH, KW (SPF/PIFSS/SIO, WPS/KWPS, EOSB, nationalisation, PIT where applicable) | No; PYR posts | P2 — deferred |
| **GCC E-Invoicing** | GCI | Generic CTC/Peppol exchange for OM/BH/KW and future regimes; status model for `IMPLEMENTED/PILOT/DRAFT/NONE` | No; ACR/ACP post | P3 — watch/deferred |
| **GCC VAT (extend)** | VAT | Complete BH/OM packs; QA/KW readiness; OM e-invoicing handoff | No; ACR/ACP post | P2 — deferred |
| **FAS/DEP (extend)** | DEP | Tax depreciation packs, coordinated with GDT | No; FAS posts | P2 |
| **HRS (extend)** | HRS | Statutory labour parameter packs | No; PYR posts | P2 |

**Why separate country modules rather than one payroll module?** Qatar now has QPR, so the remaining
payroll work is a single module for Oman, Bahrain, and Kuwait. UPR, SRC, and QPR are separate because
their authorities, WPS platforms, EOSB formulas, and nationalisation regimes differ materially. A
single remaining module with three country packs avoids three copies of the same machinery while
keeping each pack effective-dated and separately approvable.

**Why a generic e-invoicing module rather than an Oman-only module?** Oman's Fawtara is a Peppol
five-corner model, structurally close to the UAE's PINT AE. Qatar, Bahrain, and Kuwait are likely to
follow a CTC/Peppol or a national-platform model. A generic module with country packs and an explicit
status model avoids a third and fourth bespoke e-invoicing specification. UEI and ZAT remain the
detailed UAE and Saudi implementations.

### 7.2A Framework and factory (now specified)

The gap register describes **content** gaps: country payroll regimes, e-invoicing, direct tax, excise,
and customs. A separate **framework** gap is now addressed by two modules:

| Module | ID | Owns | Relation to the gap register |
|---|---|---|---|
| Regulatory Internationalization | RI18n | Variation points, effective-dated bindings, localization profiles, statutory layouts, authority profiles, local extensions, pack manifests, conformance, historical reconstruction | Every new country pack (GPS, GCI, GDT, GEC) must declare its variation points and pass RI18n conformance; no module invents its own country-switch mechanism. |
| Regulatory Localization | RL10n | Country-pack catalog, coverage matrix, regulatory horizon, change intake and triage, impact, legal and translation review, certification, release, deployment, monitoring, retirement, localization kit, KPIs | Every new country pack is produced through the RL10n lifecycle; no pack reaches a tenant without a certification, a release, a notification, and a rollback plan. |

**Consequences for the roadmap:**

1. **Do not build a fourth variation mechanism.** GPS, GCI, GDT, and GEC should use RI18n variation
   points and bindings. If a pack needs a new binding type, that is a RI18n change, not a module
   fork.
2. **Do not build a bespoke release process.** Each new pack uses the RL10n catalog, coverage,
   certification, release, and activation path. This is the difference between a product line and a
   series of projects.
3. **The gap analysis remains the content backlog.** RI18n/RL10n do not cover Oman Fawtara, Oman PIT,
   the four payroll regimes, direct tax, excise, or customs. They reduce the cost and risk of
   delivering them.
4. **The coverage matrix is the sales-honest view.** RL10n's coverage matrix should be the source of
   any "GCC coverage" claim; a pack that is specified but not certified is not coverage.

### 7.3 Interfaces to define

| Interface | Direction | Content |
|---|---|---|
| `EXT-GPS-PYR-01` | GPS ↔ PYR | Payroll extract, statutory assessments, filing references |
| `EXT-GPS-HRS-01` | GPS ← HRS | Nationality, contract, service, establishment, job data |
| `EXT-GPS-CSB-01` | GPS → CSB | WPS/KWPS payment instruction and settlement evidence |
| `EXT-GPS-JUR-01` | GPS ← JUR | Country/zone rule packs |
| `EXT-GCI-ACR-01`, `EXT-GCI-ACP-01` | GCI ↔ ACR/ACP | Invoice and credit-note data, e-invoice status |
| `EXT-GCI-ASP-01` | GCI ↔ provider | Fawtara/Peppol exchange and OTA reporting |
| `EXT-GDT-GNL-01` | GDT → GNL | Tax expense, liability, payment, assessment journals |
| `EXT-GDT-ACP-01`, `EXT-GDT-ACR-01` | GDT ↔ ACP/ACR | WHT determination, certificates, remittance |
| `EXT-GDT-FAS-01` | GDT ← FAS | Tax depreciation and book-versus-tax differences |
| `EXT-GEC-ACR-01`, `EXT-GEC-ACP-01` | GEC ↔ ACR/ACP | Excise/customs duty on transactions |
| `EXT-GEC-GNL-01` | GEC → GNL | Duty expense/liability journals |
| `EXT-GEC-FAS-01` | GEC → FAS | Capitalisable customs duty and non-recoverable tax |

The existing adapter convention applies: consumer-side and provider-side IDs may differ; the
integration adapter maps them.

---

## 8. Recommended Sequence

### Wave 1 — 2027 readiness (start now)

1. **Oman Fawtara** (`GCI` OM pack): Decision 189/2026, five-corner model, UBL, ASP, 1 April/1 October
   2027. This is the only hard 2027 deadline in the gap register.
2. **Oman payroll** (`GPS` OM pack): SPF, WPS, EOSB, Omanisation, sick-leave insurance; design the
   PIT 2028 withholding interface in the same pack.
3. **UAE and Saudi direct tax** (`GDT` AE/SA packs): CIT 9%/20%, Zakat 2.5%, WHT, tax provision.
   These are live obligations, not future ones.
4. **Bahrain and Oman VAT pack completion** (`VAT`): return frequency, due dates, group rules,
   voluntary thresholds, and the Fawtara handoff.

### Wave 2 — 2028 completeness

5. **Qatar, Bahrain, and Kuwait payroll** (`GPS` packs): GRSIA, SIO, PIFSS, WPS/KWPS, EOSB,
   nationalisation.
6. **Excise and customs** (`GEC`): AE/SA first, then BH/OM/QA; customs for all six.
7. **Qatar, Oman, and Kuwait direct tax** (`GDT` packs): CIT, WHT, TP/DMTT.
8. **Tax depreciation and labour packs** (`DEP`/`HRS`): country content to support GDT and payroll.

### Wave 3 — watch and decide

9. **Qatar/Bahrain/Kuwait e-invoicing**: activate when the law and dates are published.
10. **Free-zone and cross-border social insurance**: DIFC/ADGM, Saudi SEZs, QFC, GCC extension for
    all six.
11. **UBO/ESR/AML/PDPL and statutory reporting**: decide in/out; do not build by default.

---

## 9. Effort and Risk

### 9.1 Rough order of magnitude

Using the corpus's own pattern (each regulatory module is roughly 40–50 functional requirements,
5 interface blocks, 15–18 reports, 25–28 configuration parameters, and about 5,000 lines):

| Work item | Approximate size | Notes |
|---|---|---|
| `GPS` with four country packs | 60–80 FRs, ~7,000–9,000 lines | One module, four packs; larger than UPR or SRC individually |
| `GCI` with Oman pack and readiness model | 40–50 FRs, ~5,000 lines | Reuses UEI's Peppol concepts without copying its text |
| `GDT` with six country packs | 50–70 FRs, ~6,000–8,000 lines | CIT/Zakat/WHT/TP/DMTT; largest domain complexity |
| `GEC` with excise and customs | 40–50 FRs, ~5,000 lines | Two related but distinct sub-domains |
| GCCVAT/FAS/DEP/HRS extensions | 15–25 FRs each | Pack completion, not new architecture |
| **Total** | **~200–250 FRs, ~25,000–30,000 lines** | Roughly a 25% corpus expansion |

These are sizing estimates for planning, not commitments. A country spike (official sources, rates,
forms, authority interfaces, legal review) should precede each pack.

### 9.2 Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Regulatory change before authoring completes | Rework of rates, dates, forms | Effective-dated packs; source and review date on every rule; no hard-coded rates |
| Oman Fawtara technical model is not fully published | Wrong exchange design | Specify business fields, statuses, and evidence; treat the ASP/Peppol protocol as an external contract |
| Qatar/Bahrain/Kuwait e-invoicing dates are unknown | Premature build | Status model and pack slot only; activate on publication |
| Direct tax is a specialist domain | Over-scoped ERP module | Decide build vs integrate with a tax engine; start with CIT/Zakat/WHT computation and return evidence, not tax planning |
| Customs is a trade/logistics domain | Wrong module boundary | Decide ERP vs trade-compliance ownership before authoring |
| Four-country payroll is politically and legally sensitive | Non-compliant defaults | Country-by-country legal review; conservative defaults; block filing until a pack is approved |
| Existing partials are mistaken for coverage | False completeness | Track G-16 and the existing R-/OQ items in the same register |

---

## 10. What Is Not a Gap

To prevent scope creep, the following are **correctly absent or correctly limited**:

1. **Qatar and Kuwait VAT.** Neither has enacted VAT as of 2026-12-08. GCCVAT's `NOT_IMPLEMENTED`
   status and `VAT-E-002` rejection are correct. Build a readiness slot, not a rate.
2. **Kuwait excise.** Kuwait has no excise regime in force. Do not add a pack.
3. **Bahrain and Kuwait e-invoicing (and Qatar's draft).** No live mandate. Do not invent a format or
   date; a status record and a pack slot are enough until the law is published.
4. **A single GCC VAT rate.** The corpus correctly rejects uniformity. The country packs are the
   right model.
5. **GCC-wide payroll uniformity.** Social insurance, WPS, EOSB, and nationalisation differ by
   country; a single "GCC payroll" calculation would be wrong. The country-pack model is right.
6. **A GCC-wide corporate tax.** Rates, bases, incentives, and returns differ; country packs are
   required.
7. **Full AML/sanctions/UBO platform.** These may be separate compliance systems; decide before
   building.
8. **Technical protocol design.** e-invoicing XML schemas, API protocols, and portal mechanics remain
   out of scope, as the corpus already states. Specify business fields and evidence, not encodings.

---

## 11. Known Partials Already Tracked

These are not new discoveries; they are existing open items that should be closed alongside the new
work.

| Existing item | Source | What it covers | Link to this analysis |
|---|---|---|---|
| R-10 | GCC consistency report | VAT thresholds, return periods, Qatar/Kuwait future implementation | G-16 |
| R-11 | GCC consistency report | GED Qatar/Bahrain/Oman/Kuwait document sets | Country packs; verify before relying |
| R-13 | GCC consistency report | JUR rule-pack content for UAE zones and GCC countries | All new packs |
| R-15 | GCC consistency report | Sources behind 403/WAF | Source verification for new packs |
| VAT-OQ-003 | GCCVAT | Bahrain voluntary threshold and return frequency | G-16 |
| VAT-OQ-004 | GCCVAT | Oman return frequency, due date, group rules, e-invoicing timetable | G-07, G-16 |
| UPR-OQ-009 | UPR | Free-zone/offshore WPS, GPSSA, ILOE, Emiratisation, EOSB applicability | G-18 |
| UPR-AS-003 | UPR | Default UAE federal law; free zones need their own packs | G-18 |
| DEP-9 / FAS tax books | DEP/FAS | Tax depreciation by jurisdiction | G-21 |
| HRS statutory leave config | HRS | Generic effective-dated leave rules | G-17 |

---

## 12. Sources

Sources were consulted on **2026-12-08**. Primary sources are official authority pages; secondary
sources are professional summaries used only where the official page was unavailable or silent, and
are marked. Rates, thresholds, and dates are **configuration defaults for specification purposes**,
not legal advice.

| ID | Source | Publisher | URL | Used for | Type |
|---|---|---|---|---|---|
| GS-01 | Issuance of Personal Income Tax (PIT) Law (Royal Decree No. 56/2025) | Oman Tax Authority | https://tms.taxoman.gov.om/portal/w/issuance-of-personal-income-tax-pit-law | Oman PIT 5% above OMR 42,000, effective 2028 | Primary |
| GS-02 | E-invoicing (Fawtara) portal | Oman Tax Authority | https://tms.taxoman.gov.om/portal/e-invoicing | Five-corner model, phases, service providers, OTA reporting | Primary |
| GS-03 | Oman Fawtara guide (Decision No. 189/2026) | Cassandra Research | https://www.cassandraresearch.com/countries/oman/guides/oman-vat-fawtara-e-invoicing-compliance-mandate | Decision 189/2026, 1 April 2027 / 1 October 2027, UBL/Peppol, archiving | Secondary |
| GS-04 | Oman — Individual — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/oman/individual/other-taxes | SPF 8% employee / 14.5% employer; branch detail | Secondary |
| GS-05 | Employers to bear 1% contribution for sick-leave insurance: SPF | Muscat Daily | https://www.muscatdaily.com/2026/07/20/employers-to-bear-1-contribution-for-sick-leave-insurance-spf/ | Oman sick-leave insurance from 19 July 2026; 14.5% employer total | Secondary |
| GS-06 | CBO enables electronic linkage to Wages Protection System | Government of Oman | https://gov.om/w/cbo-enables-electronic-linkage-to-wages-protection-system | Oman WPS through CBO/MoL | Primary |
| GS-07 | Oman end-of-service guide | Cassandra Research | https://www.cassandraresearch.com/countries/oman | RD 53/2023 Article 61: one month's basic wage per year | Secondary |
| GS-08 | Omanisation enforcement | Oman News Agency | https://omannews.gov.om/topics/en/80/show/122093/ona | At least one Omani for established firms; sector rates | Primary |
| GS-09 | Qatar — Individual — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/individual/other-taxes | GRSIA contribution framework | Secondary |
| GS-10 | Qatar WPS amendment | Lexology | https://www.lexology.com/library/detail.aspx?g=2d75cfc3-8a64-43a8-b692-5c83d41138df | First-day due date and seven-day window, 2026 | Secondary |
| GS-11 | Qatar end-of-service and GRSIA | TopSource Worldwide | https://topsourceworldwide.com/employer-of-record/qatar/ | 21 days' basic wage per year; GRSIA 7%/14%, QAR 100,000 cap | Secondary |
| GS-12 | Qatar's Cabinet approves e-invoicing law | VitalLaw | https://www.vitallaw.com/news/qatar-s-cabinet-approves-e-invoicing-law/gdn01173403 | Draft law approved 6 May 2026; not in force | Secondary |
| GS-13 | Qatarisation under Law No. 12 of 2024 | Teamed | https://www.teamed.global/gulf-employment-law/qatar-qatarization | No fixed percentage; ministry-approved plans | Secondary |
| GS-14 | Bahrain — Individual — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/bahrain/individual/other-taxes | SIO 18% employer / 8% employee; expatriates 3%/1% | Secondary |
| GS-15 | Bahrain end-of-service reform | HAQQ | https://www.haqq.ai/blog/nihayat-khidma-fasl-taasufi-bahrain | Expatriate EOSB via SIO, 4.2% first three years / 8.4% after, from 1 March 2024 | Secondary |
| GS-16 | WPS FAQ | LMRA Bahrain | https://lmra.gov.bh/en/faq/category/12 | WPS mandatory for all private-sector employers | Primary |
| GS-17 | Bahrain e-invoicing | Avalara | https://www.avalara.com/us/en/vatlive/country-guides/africa-and-middle-east/bahrain/e-invoicing-in-bahrain.html | No B2G/B2B/B2C mandate; framework in preparation | Secondary |
| GS-18 | Bahrain excise guide v1.2 | RegFollower | https://regfollower.com/bahrain-nbr-issues-updated-excise-guide-covering-tax-rates-refunds-digital-stamps/ | 100% tobacco/energy; 50% carbonated; RSP basis | Secondary |
| GS-19 | PIFSS contributions in Kuwait | MYND | https://www.myndsolution.com/best-practices/managing-pifss-contributions-payroll-processing-kuwait/ | PIFSS rates, slabs, ceilings; Kuwaiti/GCC coverage | Secondary |
| GS-20 | Kuwait payroll guide 2026 | T1U | https://www.t1u.com/hr/payroll/guide/complete-guide-payroll-kuwait | PIFSS 11.5%/~8% + FR; dual ceilings; EOSB Articles 51–53 | Secondary |
| GS-21 | Kuwait end-of-service (ILO review) | ILO | https://www.ilo.org/pt-pt/media/361046/download | Monthly: half month first five years, one month after; cap 1.5 years | Secondary |
| GS-22 | The New Kuwait Wage Payment System (KWPS) | Mondaq | https://alpha.mondaq.com/employee-rights-labour-relations/1862736/the-new-kuwait-wage-payment-system-kwps-what-private-sector-employers-and-banks-need-to-know | KWPS, PAM oversight, contract alignment | Secondary |
| GS-23 | Kuwait — Corporate — Withholding taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/Kuwait/Corporate/Withholding-taxes | No WHT; 5% contract retention until tax clearance | Secondary |
| GS-24 | Kuwait localization quotas | EnterpriseAM | https://enterpriseam.com/menaplus/2026/10/30/kuwaits-localization-push-can-squeeze-a-private-business-margins-by-up-to-10/ | Sector quotas (banking 70%, insurance 22%, telecom 65%, petrochemicals 30%, real estate 20%) | Secondary |
| GS-25 | E-invoicing in Kuwait | DDD Invoices | https://dddinvoices.com/learn/e-invoicing-kuwait | No mandate, no VAT, no excise; proposed status | Secondary |
| GS-26 | Saudi Arabia — Corporate — Withholding taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/saudi-arabia/corporate/withholding-taxes | 5% dividends/interest, 15% royalties, 20% related-party services | Secondary |
| GS-27 | Saudi Zakat guidelines for regional headquarters | EY | https://taxnews.ey.com/news/2026-1598-saudi-arabia-updates-tax-and-zakat-guidelines-for-regional-headquarters | Zakat 2.5% of zakat base; 120-day filing | Secondary |
| GS-28 | Saudi excise amendments (December 2025) | Legal500 | https://www.legal500.com/intelligence/saudi-arabia/tax/saudi-arabia-tax-alert-amendments-to-the-excise-tax-implementing-regulations-december-2025 | 100% tobacco/energy/e-cigarettes; sweetened-beverage per-litre tiers; effective 1 January 2026 | Secondary |
| GS-29 | UAE excise tax | UAE Government | https://u.ae/en/information-and-services/finance-and-investment/taxation/excise-tax | Excise goods, rates, registration and return obligations | Primary |
| GS-30 | UAE Pillar Two/DMTT | Chambers | https://gpg-pdf.chambers.com/Investing-in-2026/662 | 15% DMTT for MNE groups above EUR 750m | Secondary |
| GS-31 | Qatar — Corporate — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/corporate/other-taxes | CIT 10%; excise 100%/50% | Secondary |
| GS-32 | Oman excise tax FAQs | Oman Tax Authority | https://tms.taxoman.gov.om/portal/excise-tax-faqs | 100% tobacco/energy/e-cigarettes/alcohol/pork; 50% soft and sweetened drinks | Primary |
| GS-33 | GCC VAT framework update (June 2026) | Baker McKenzie | https://www.bakermckenzie.com/en/insight/publications/2026/06/middle-east-gcc-vat-framework-update | 2026 amendment; intra-GCC supplies; minimum 5% rate | Secondary |
| GS-34 | GCC customs union report | JETRO | https://www.jetro.go.jp/ext_images/_Reports/01/8bd47d90009d383e/20250052.pdf | GCC customs union, common external tariff generally 5% | Secondary |
| GS-35 | Bahrain DMTT computation guide | RegFollower | https://regfollower.com/bahrain-nbr-issues-dmtt-computation-guide-for-15-domestic-minimum-top-up-tax/ | 15% DMTT under Decree-Law No. 11 of 2024 | Secondary |
| GS-36 | Kuwait MNE tax law | Chambers | https://gpg-pdf.chambers.com/Doing-Business-In-2026/563/ | 15% tax on Kuwaiti profits of in-scope MNE groups | Secondary |
| GS-37 | UAE — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/united-arab-emirates/corporate/taxes-on-corporate-income | UAE 9% corporate tax; free-zone qualifying income; DMTT interaction | Secondary |
| GS-38 | Saudi Arabia — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/saudi-arabia/corporate/taxes-on-corporate-income | Saudi 20% income tax on the foreign share; Zakat on the Saudi/GCC share | Secondary |
| GS-39 | Qatar — Corporate — Withholding taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/corporate/withholding-taxes | Qatar 5% WHT on specified payments | Secondary |
| GS-40 | Oman — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/oman/corporate/taxes-on-corporate-income | Oman 15% CIT and the WHT framework | Secondary |
| GS-41 | Kuwait — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/kuwait/corporate/taxes-on-corporate-income | Kuwait 15% CIT on foreign entities | Secondary |
| GS-42 | Bahrain — Corporate — Taxes on corporate income | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/bahrain/corporate/taxes-on-corporate-income | No general Bahraini CIT; DMTT for in-scope MNEs | Secondary |
| GS-43 | Bahrainisation and the parallel system | LMRA Bahrain | https://lmra.gov.bh/en/faq/question/56 | Bahrainisation ratio and work-permit linkage | Primary |

---

## 13. Open Questions

1. **What is the actual deployment footprint?** If the product will only be sold in the UAE and Saudi
   Arabia, the four-country payroll gap is a roadmap item, not a release blocker. If it is a GCC
   product, it is the largest gap.
2. **Is direct tax in scope for this ERP, or will it integrate with a tax engine?** The answer changes
   whether `GDT` is a full module or an interface and evidence layer.
3. **Is customs in scope, or does it belong to a trade/logistics system?** The GCC common tariff is
   simple; the declaration platforms and valuation rules are not.
4. **Do we need UBO, economic substance, AML, sanctions, and PDPL capabilities?** If yes, are they ERP
   modules or separate compliance systems?
5. **Which free zones and financial zones are in deployment scope?** DIFC and ADGM alone justify a
   zone pack; Saudi SEZs and QFC may follow.
6. **What is the Oman Fawtara Phase One threshold?** Decision 189/2026 splits by annual taxable
   supplies, but the threshold must be confirmed with the OTA before a pack is activated.
7. **What is the current DMTT scope in Qatar, Oman, and Saudi Arabia?** UAE, Bahrain, and Kuwait are
   confirmed; the others need verification before a global DMTT pack is asserted.
8. **Will Qatar and Kuwait enact VAT or e-invoicing in the planning horizon?** If yes, the readiness
   slot becomes a pack; if no, do not build.
9. **Who owns statutory financial reporting and audit filing?** GNL produces statements, but statutory
   formats and filing calendars are unowned.
10. **How will the corpus track country-pack content status?** A register of packs by
    country/domain/status (`DRAFT`, `IN_REVIEW`, `ACTIVE`, `NOT_IMPLEMENTED`) would prevent the
    current ambiguity between "specified" and "populated".

---

## 14. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 2.1.0 | 2026-12-09 | ERP Functional Specs project | Added the operational core (MDM, SAL, PUR, INV, EXP) and updated the coverage map. |
| 2.2.0 | 2026-12-09 | ERP Functional Specs project | Added Wave 2 (CRM, PRJ, HLP, SUB, DOC) and updated the coverage map. |
| 2.3.0 | 2026-12-11 | ERP Functional Specs project | Updated the scope to 36 core modules and cross-referenced the planned vertical outlines. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial GCC regulatory coverage gap analysis: country/domain matrix, 21 gaps, country notes, target architecture, sequencing, sizing, and sources. |
| 1.1.0 | 2026-12-08 | ERP Functional Specs project | Added the RI18n/RL10n framework and factory, clarified that the remaining gap is country/tax content, and linked the new modules to the roadmap. |
| 1.2.0 | 2026-12-08 | ERP Functional Specs project | Scoped the build to UAE/Qatar/Saudi; marked QPR, GDT, and GEC as closing the Qatar payroll and three-state tax gaps; deferred Oman/Bahrain/Kuwait. |
