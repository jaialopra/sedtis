# Regulatory and Payroll Extension Module Briefs

**Version:** 1.0.0  
**Date:** 2026-12-07  
**Status:** Authoring guidance; not normative for implementers  
**Companion:** `_meta/regulatory-source-pack.md`

> These modules cover GCC payroll, e-invoicing, VAT, and workforce-document compliance, plus the
> Payroll scripting and plugin capabilities. The same self-containment rules apply: every external
> entity, interface, stub, degraded mode, rate, threshold, and document rule is defined locally.
> Regulatory rules are **effective-dated configuration**, not universal truths. Each specification
> must say what is sourced, what is derived, and what requires legal/tax review.

**Target profile per module:** 30–45 functional requirements, 10–20 owned entities, 6–10 algorithms,
10–18 reports, 15–25 configuration parameters, 4–8 official sources. A module that merely restates
a law without operational requirements is incomplete.

---

## 1. PayrollScripting (PSC)

### Mission
Provide a governed, business-user-facing calculation-script capability for payroll: define, version,
test, approve, publish, execute, and retire payroll calculation rules without changing core payroll
code, while guaranteeing determinism, auditability, and control.

### Primary Actors
Payroll configuration specialist, payroll manager, statutory/compliance reviewer, internal auditor,
payroll operations analyst, security/compliance officer, implementation consultant.

### Capabilities to Cover at Minimum
1. **Script catalog and scope** — name, purpose, country/legal entity, pay group, pay element,
   calculation stage, effective dates, owner, status, tags; one active version per scope and date.
2. **Script anatomy** — declared inputs, constants, local variables, outputs, result type, error
   outputs; no undeclared side effects; no direct data writes.
3. **Expression language (business-level)** — numeric, money, date, boolean, string, enum, rate,
   list/key-value types; arithmetic, comparison, boolean logic, conditional, lookup, aggregation,
   rounding, date-difference, tier/band, cap/floor, eligibility, error-raising.
4. **Deterministic execution** — same inputs and version produce the same outputs; defined evaluation
   order; no external calls, file access, network, random, or clock-dependent behavior; explicit
   time zone/date basis; defined null/zero/negative behavior.
5. **Version lifecycle** — Draft, In Review, Approved, Published, Superseded, Retired; effective
   dating; clone, compare, rollback; immutable published versions; change reason and impact analysis.
6. **Testing and simulation** — test cases with inputs/expected outputs, boundary/negative cases,
   regression suite, coverage of branches, sandbox execution against masked data, comparison of old
   vs new version, approval gate on failing tests.
7. **Approval and segregation** — author, reviewer, approver, publisher roles; no self-approval;
   statutory reviewer for compliance-sensitive scripts; dual control for high-impact changes.
8. **Dependency and impact analysis** — scripts calling scripts/functions, pay-element dependencies,
   affected pay groups/legal entities, downstream reports, effective-date conflicts.
9. **Execution contract** — invocation by payroll run, input snapshot, output lines, error/warning
   model, idempotency, replay, partial failure, maximum execution steps/time (business limit),
   version recorded on results.
10. **Migration and compatibility** — legacy formula import/mapping, language-version compatibility,
    deprecation, conversion of old scripts, parallel run.
11. **Security and data protection** — least privilege, masked test data, no access to restricted
    fields beyond declared inputs, audit of who viewed/edited/executed, export controls.
12. **Reporting** — script inventory, active versions, change history, approvals, test coverage,
    execution errors, unused scripts, effective-date calendar, audit report.
13. **Configuration** — language version, allowed functions, execution limits, approval matrix,
    test-coverage threshold, retention, country-specific function packs.
14. **Interfaces** — PYR payroll engine (execute script, receive result), PYR pay-element metadata
    (input/output definitions), HRS (employee data as inputs), MCR (rates), GNL? no posting.
15. **Standalone** — editor/validator/test runner with PYR stub; no production payroll execution.

### Key Entities
`Script`, `ScriptVersion`, `ScriptParameter`, `ScriptVariable`, `ScriptFunction`, `ScriptTestCase`,
`ScriptTestRun`, `ScriptApproval`, `ScriptExecution`, `ScriptDependency`, `ScriptScope`,
`ScriptChangeRequest`, `LanguageVersion`, `FunctionLibrary`, `ExecutionLimit`, `TestDataSet`.

### Key Algorithms
- Expression parsing/validation and type checking (business semantics, not parser implementation).
- Deterministic evaluation order and short-circuit rules.
- Rounding/currency rules, null/zero/negative handling.
- Tier/band lookup and cap/floor.
- Dependency graph/cycle detection.
- Test coverage and regression comparison.
- Version effective-date resolution.
- Execution idempotency and replay.

### Interfaces
- `EXT-PSC-PYR-01` execute script / return result (Required for production; stub for development).
- `EXT-PSC-PYR-02` read pay-element metadata (Required).
- `EXT-PSC-HRS-01` employee input view (Optional).
- `EXT-PSC-MCR-01` rate lookup (Optional).
- Published events: script approved/published/superseded/retired, execution failed.
- No GNL postings; §7.6 states explicitly that PSC never posts.

### Independence and Degraded Modes
Without PYR, PSC provides authoring, validation, test harness, and dry-run execution; production
payroll execution is blocked. Without HRS, test data is manual/imported. Without MCR, only functional
currency. Scripts never perform external calls; all data enters through declared inputs.

### Pitfalls
- Turning the spec into a programming-language or parser implementation.
- Allowing non-deterministic or side-effecting scripts.
- Weak version/effective-date control.
- No negative/boundary tests.
- Self-approval and missing statutory review.
- Unbounded execution or silent error swallowing.
- Test data containing unmasked employee data.

### Sources
Oracle FastFormula User Guide, SAP HCM wage type/calculation rule documentation, Workday calculated
fields/calculation guidance, Odoo salary rules/localization documentation. No source code.

---

## 2. PayrollPlugin (PPL)

### Mission
Govern the lifecycle of payroll localization and extension packs ("plugins") that add country rules,
statutory reports, payment-file formats, calculation functions, and integrations, without allowing a
plugin to corrupt core payroll or bypass controls.

### Primary Actors
Payroll platform administrator, localization vendor, implementation consultant, payroll manager,
security/compliance reviewer, internal auditor, support engineer.

### Capabilities to Cover at Minimum
1. **Plugin identity and catalog** — plugin ID, name, vendor, version, country/region, payroll
   compatibility range, description, support contact, licence/entitlement, status.
2. **Capability declaration** — which extension points are used (pay element, calculation function,
   statutory report, payment file, validation, event handler, data view), what data is read/written,
   what configuration is added, what reports/files are produced.
3. **Manifest validation** — required metadata, semantic version, dependency declarations, conflict
   declarations, data-access scope, configuration schema, migration/uninstall behavior.
4. **Compatibility and dependency** — payroll version, script language version, other plugins,
   country packs, database? (business-level only), API contract versions; block incompatible installs.
5. **Lifecycle** — Registered, Validated, Approved, Installed, Activated, Suspended, Upgraded,
   Rolled Back, Uninstalled, Retired; effective scope (legal entity, country, pay group, date).
6. **Certification and sandbox** — functional test suite, calculation fixtures, statutory report
   validation, security/data-access review, performance/volume? (business acceptance), vendor
   attestation, approval evidence.
7. **Activation and isolation** — one active version per scope; plugin cannot write core payroll data
   outside declared interfaces; data ownership; namespace isolation; no direct table access; no
   bypass of approval/SoD.
8. **Configuration** — plugin parameters, effective dates, validation, defaults, country/language,
   secret references (no secrets in manifest), export/import.
9. **Upgrade and rollback** — pre-upgrade checks, backup/snapshot, data migration, compatibility,
   rollback window, post-upgrade verification, audit.
10. **Suspension and uninstall** — graceful deactivation, open obligations, data retention/export,
    dependent plugin handling, removal of configuration, audit.
11. **Monitoring and support** — execution health, error rates, version drift, vendor end-of-life,
    security advisories, incident process.
12. **Governance** — approval matrix, SoD (vendor vs internal approver), change advisory, regulatory
    review, licence compliance, audit trail.
13. **Reporting** — plugin inventory, versions by entity, compatibility matrix, active/suspended,
    failed activations, upgrade history, end-of-life, security findings.
14. **Interfaces** — PYR payroll extension points (Required), PSC script runtime (Optional), HRS/GNL/CSB
    data views (Optional), vendor package source (external, manual upload).
15. **Standalone** — registry, manifest validator, sandbox/certification harness with PYR stub.

### Key Entities
`Plugin`, `PluginVersion`, `PluginManifest`, `PluginCapability`, `PluginDependency`,
`PluginCompatibility`, `PluginInstallation`, `PluginActivation`, `PluginConfiguration`,
`PluginCertification`, `PluginTestRun`, `PluginUpgrade`, `PluginRollback`, `PluginSuspension`,
`PluginVendor`, `PluginAudit`.

### Key Algorithms
- Manifest validation and capability conflict detection.
- Compatibility/dependency resolution.
- Activation scope and effective-date resolution.
- Pre-upgrade impact analysis.
- Rollback safety check.
- Plugin health/error threshold.
- Version comparison (semver) and end-of-life.
- Data-access scope validation.

### Interfaces
- `EXT-PPL-PYR-01` register/activate extension points (Required).
- `EXT-PPL-PSC-01` script runtime hooks (Optional).
- `EXT-PPL-VENDOR-01` package submission (external).
- Published events: plugin validated/activated/suspended/upgraded/rolled back.
- No GNL postings.

### Independence and Degraded Modes
Without PYR, PPL provides registry, validation, and certification harness; no production activation.
Without PSC, plugins cannot add script functions but can add reports/files. Without a vendor feed,
packages are uploaded manually. Core payroll remains functional with no plugins.

### Pitfalls
- Specifying code loading/classpaths rather than business lifecycle.
- Allowing plugins to bypass payroll controls or write core data.
- No rollback/uninstall path.
- Version drift and end-of-life blindness.
- Vendor self-approval.
- Over-broad data access.
- Hidden dependencies/conflicts.

### Sources
Odoo payroll localization documentation, SAP/SuccessFactors localization guidance, Oracle country
extension/payroll documentation, general ERP plugin lifecycle guidance. No source code.

---

## 3. UAEPayrollRegulatoryCompliance (UPR)

### Mission
Provide UAE-specific payroll compliance: WPS salary payment monitoring and file content, EOSB
calculation and accrual, GPSSA pension contributions, ILOE premiums, Emiratisation reporting inputs,
and the evidence needed for MOHRE/GPSSA/ILOE compliance.

### Primary Actors
Payroll manager, UAE HRS compliance officer, finance/treasury, WPS officer, pension administrator,
internal auditor, MOHRE/GPSSA/ILOE external authority (via export/manual filing).

### Capabilities to Cover at Minimum
1. **Employee classification** — UAE national, GCC national, expatriate, domestic worker, free-zone,
   offshore, part-time, temporary; pension/ILOE/EOSB applicability; effective-dated.
2. **WPS obligation** — due date (first day of following Gregorian month), 85% minimum, lawful
   deductions, excluded categories, new joiners/leavers, unpaid leave, absconding, complaints;
   employer/establishment identifiers; bank/exchange-house accounts.
3. **WPS file content and validation** — employee identity, bank/IBAN, basic wage, allowances,
   deductions, net pay, currency, pay period, payment date, transfer reference, control totals;
   completeness, duplicates, zero/negative, currency, establishment ID; file generation, approval,
   submission evidence, reconciliation.
4. **WPS compliance lifecycle** — on-time/late/partial/shortfall; alerts day 2/5/11/16/21; escalation,
   remediation, evidence, dispute; dashboard and history.
5. **EOSB** — eligibility (at least one year of continuous service), service length, basic wage
   basis, 21/30 days, two-year cap, pro-rata, resignation/termination/dismissal (no resignation
   reduction under FDL 33/2021, verify), unpaid leave, savings scheme alternative, accrual, final
   settlement, payment, forfeiture/offset only with legal basis; calculation evidence.
6. **Pensions (GPSSA / ADPF)** — UAE/GCC national eligibility, authority selection (GPSSA vs Abu
   Dhabi Pension Fund), **legacy 20% regime** for pre-31 October 2023 registrants (5% employee /
   12.5% employer / 2.5% government in the private sector; public 5%/15%) versus **new 26% regime**
   for entrants on/after 31 October 2023 (11% employee / 15% employer, government 2.5% subsidy below
   the salary threshold), pensionable salary caps (federal private AED 70,000; Abu Dhabi AED 100,000),
   monthly contribution, retro/joiner/leaver proration, filing, payment, reconciliation, certificate.
   Configure by authority, registration date, sector, and cap; do not hard-code one rate.
7. **ILOE** — eligibility/exemptions, AED 5/10 + VAT premium, employee/employer payment policy,
   registration, monthly premium, lapse, claim evidence, termination handling.
8. **Emiratisation** — 50+ employee obligation, 2% annual/1% semi-annual, 10% by 2026, skilled-job
   classification, contribution/fine calculation, Nafis inputs, establishment category, reporting.
9. **Final settlement** — EOSB, leave payout, notice, deductions, loans, ILOE/pension adjustments,
   settlement statement, payment instruction, GNL posting handoff.
10. **Reporting** — WPS compliance, EOSB accrual/liability, GPSSA contribution, ILOE premium,
    Emiratisation, final settlement, audit evidence.
11. **Configuration** — effective-dated UAE rule packs, rates, caps, thresholds, deadlines, excluded
    categories, bank calendars, establishment IDs, savings-scheme election.
12. **Interfaces** — PYR (payroll run/gross-to-net), HRS (nationality/contract/service), CSB (WPS
    payment/file), GNL (payroll liability postings handled by PYR), MOHRE/GPSSA/ILOE (external).
13. **Standalone** — calculation and file generation with PYR stub; manual filing evidence.

### Key Entities
`UaeEmployeeProfile`, `WpsObligation`, `WpsPaymentFile`, `WpsFileLine`, `WpsSubmission`,
`WpsComplianceEvent`, `EosbEntitlement`, `EosbAccrual`, `EosbSettlement`, `GpssaContribution`,
`GpssaFiling`, `IloeEnrollment`, `IloePremium`, `EmiratisationSnapshot`, `EmiratisationContribution`,
`FinalSettlement`, `UaeRulePack`, `BankCalendar`.

### Key Algorithms
- WPS due date and 85% test; shortfall/partial; compliance status.
- WPS file control totals and rejection pre-checks.
- EOSB: service length, 21/30 days, cap, pro-rata, basic wage, settlement.
- GPSSA: contribution wage, 5/12.5/2.5 split, proration, retro.
- ILOE: category, premium, VAT, exempt check.
- Emiratisation: skilled-job count, 1%/2% target, contribution/fine.
- Final settlement aggregation and net.
- Currency/rounding (AED 2 decimals).

### Interfaces
- `EXT-UPR-PYR-01` payroll run/employee data (Required).
- `EXT-UPR-HRS-01` nationality/contract/service data (Required or local view).
- `EXT-UPR-CSB-01` WPS payment/file execution (Optional; manual fallback).
- `EXT-UPR-GNL-01`? no direct posting; PYR posts. §7.6 states no journal.
- External MOHRE/GPSSA/ILOE filing (manual/export).
- Published events: WPS file generated/submitted, EOSB accrued/settled, GPSSA contribution posted.
- No GNL posting; define handoff to PYR.

### Independence and Degraded Modes
Without PYR, UPR calculates from an imported payroll extract; no production payroll. Without CSB, WPS
file is exported for manual bank upload. Without HRS, employee classification is imported/manual.
Without GNL, no impact because UPR does not post. All authority filing has a manual/export mode.

### Pitfalls
- Hard-coding 2026 rates/deadlines without effective dates.
- Treating WPS as a bank file format rather than a compliance obligation.
- Ignoring exclusions/new joiners/leavers/unpaid leave.
- EOSB on total wage instead of basic wage; cap/pro-rata errors.
- GPSSA applied to expatriates.
- ILOE premium/VAT/exemption errors.
- Emiratisation counting non-skilled jobs.
- Double posting with PYR.

### Sources
UAE-1 to UAE-15 in the source pack; UAE labour law, GPSSA, ILOE, MoHRE Emiratisation.

---

## 4. UAEEInvoicingCompliance (UEI)

### Mission
Make UAE B2B/B2G invoicing compliant with the UAE e-invoicing system: PINT AE data, five-corner
exchange through an ASP, FTA reporting, validation, correction, and retention.

### Primary Actors
ACR/ACP specialist, tax/compliance manager, e-invoicing administrator, ASP (external), FTA (external),
internal auditor, master-data steward.

### Capabilities to Cover at Minimum
1. **Scope determination** — in-scope person, business transaction, B2B/B2G/G2B/G2G, B2C exclusion,
   exclusions, tax-group temporary exclusion (24 months from 1 Jan 2027), non-resident, government.
2. **Registration/onboarding** — taxpayer/working-group status, one ASP, Peppol participant ID
   (`0235` + TIN), ASP appointment deadline, test/production onboarding, credentials.
3. **Document types** — tax invoice, credit note, debit note (where PINT AE supports), self-billed,
   exports, reverse charge, advance payment/retention, summary/periodic?; document type codes.
4. **PINT AE data** — seller/buyer identity, TRN, legal registration, address, contact, electronic
   address, invoice number, issue date, type code, currency, VAT point date, UUID, lines, quantities,
   prices, tax category/rate/base/amount, allowances/charges, totals, payment terms.
5. **Validation** — mandatory fields, format, TRN/Peppol ID, arithmetic, tax category, duplicate
   invoice number, date/period, currency, buyer/seller roles, line totals, rounding.
6. **Transmission** — supplier → ASP → buyer ASP → buyer; FTA reporting by ASPs; statuses
   (queued, sent, delivered, accepted, rejected, reported); retries, timeouts, duplicate handling,
   correlation IDs; no QR/barcode.
7. **Corrections** — credit note against original, full/partial, reason, reference, tax adjustment;
   rejected invoice remediation; no silent edit after issue.
8. **Retention/archival** — 5 years after tax period (taxable), 5 years calendar (non-taxable),
   7 years real estate; audit/dispute extensions; integrity, readability, retrieval, location
   evidence; associated data.
9. **Reconciliation** — e-invoice register vs ACR/ACP invoices, VAT return, ASP/FTA status; missing,
   rejected, duplicate, unreported; aging.
10. **Master data** — TRN, legal registration, Peppol ID, addresses, buyer consent/onboarding status;
    effective dating; validation.
11. **Controls** — SoD, approval for credit notes/corrections, access to signing credentials, audit
    trail, retention/legal hold, incident handling.
12. **Reporting** — e-invoice register, rejection/exception, transmission status, VAT reconciliation,
    retention, ASP performance, audit.
13. **Interfaces** — ACR/ACP invoice data (Required), VAT tax determination (Required or local view),
    ASP exchange (Required external), FTA reporting via ASP, master data, GNL? no posting.
14. **Standalone** — PINT AE XML generation/validation, simulated ASP, manual upload/download; no
    live FTA connection.

### Key Entities
`EInvoice`, `EInvoiceLine`, `EInvoiceParty`, `EInvoiceTax`, `EInvoiceStatusEvent`, `EInvoiceRequest`,
`EInvoiceResponse`, `AspProfile`, `PeppolIdentity`, `EInvoiceRegister`, `EInvoiceException`,
`CreditNoteReference`, `RetentionRecord`, `UaeEInvoicingRulePack`, `TaxGroupExclusion`.

### Key Algorithms
- Scope/exclusion determination.
- PINT AE document mapping and mandatory-field validation.
- Tax arithmetic and rounding reconciliation.
- Duplicate detection (seller + invoice number + UUID).
- Transmission retry/backoff and idempotency.
- Status transition and reconciliation.
- Retention period calculation.
- Credit note allocation/reference.
- ASP/FTA response mapping.

### Interfaces
- `EXT-UEI-ACR-01` receive sales invoice/credit note data (Required).
- `EXT-UEI-ACP-01` receive purchase invoice data (Required for receiving side; optional for outbound).
- `EXT-UEI-VAT-01` tax determination (Required or local tax view).
- `EXT-UEI-ASP-01` transmit/receive via ASP (Required external).
- `EXT-UEI-MDM-01` taxpayer/buyer master data (Optional).
- Published events: e-invoice validated/sent/delivered/rejected/reported.
- No GNL posting.

### Independence and Degraded Modes
Without ACR/ACP, UEI validates/generates from imported invoice extracts; no production invoicing.
Without an ASP, UEI generates PINT AE XML and status is manual; production compliance blocked (or
manual ASP portal upload as documented). Without VAT, tax amounts are supplied/validated locally.
Without FTA connectivity, status is reconciled manually from ASP reports.

### Pitfalls
- Treating an XML/PDF as automatically compliant.
- Missing mandatory fields or using the wrong Peppol ID.
- Applying QR/barcode rules from Saudi Arabia.
- Ignoring B2C exclusion and tax-group exclusion.
- No rejected-invoice remediation.
- Weak retention/audit evidence.
- ASP status not reconciled to ACR/ACP/VAT.
- Double reporting or duplicate invoice numbers.

### Sources
UAE-10 to UAE-14; PINT AE mandatory fields; UAE VAT law for tax invoice content.

---

## 5. SaudiZatca (ZAT)

### Mission
Make Saudi e-invoicing compliant with ZATCA Fatoora: structured generation, Phase 1 QR, Phase 2
integration, cryptographic chain, clearance of standard invoices, reporting of simplified invoices,
and evidence retention.

### Primary Actors
ACR/ACP specialist, Saudi tax/compliance manager, e-invoicing administrator, ZATCA (external), internal
auditor, master-data steward, IT security (certificate custody, business view).

### Capabilities to Cover at Minimum
1. **Taxpayer onboarding** — VAT registration, Phase 1/Phase 2 status, wave/deadline, CSID
   (compliance/production), OTP, certificate renewal, environment (sandbox/simulation/production).
2. **Document types** — standard tax invoice (B2B/B2G), simplified tax invoice (B2C), credit note,
   debit note, export, summary?; invoice type codes, Arabic/English, PDF/A-3 with embedded XML.
3. **Document data** — UBL 2.1 KSA profile, seller/buyer VAT, UUID, ICV, PIH, invoice number, issue
   date, supply date, totals, tax categories, lines, QR TLV, cryptographic stamp.
4. **Phase 1 generation** — structured invoice, storage, 5-tag QR (seller, VAT number, timestamp,
   total with VAT, VAT total), simplified invoice print/share.
5. **Phase 2 integration** — standard invoice clearance before sharing; simplified reporting within
   24 hours; API request/response, warnings/errors, retries, queue, offline/continuity, status.
6. **Cryptographic chain** — CSID, XAdES B-B signing, SHA-256 invoice hash, PIH from previous
   invoice, ICV sequence per device/EGS, QR 9 tags, certificate expiry/renewal, key custody.
7. **Validation** — XML schema, business rules, VAT arithmetic, QR/TLV, hash, PIH/ICV, duplicate,
   signing, Arabic fields, buyer/seller identity, dates.
8. **Corrections** — credit/debit notes, reference to original, reason, tax adjustment; no edit after
   issuance; rejected invoice remediation; resubmission.
9. **Records** — statutory retention, immutability, audit trail, retrieval, backup, legal hold.
10. **Reconciliation** — e-invoice register vs ACR/ACP/VAT, clearance/reporting status, PIH continuity,
   rejected/queued, certificate health.
11. **Controls** — SoD, approval for credit notes/manual overrides, CSID access, audit, incident
   handling, continuity procedure.
12. **Reporting** — invoice register, clearance/reporting status, rejection reasons, PIH/ICV health,
    certificate expiry, VAT reconciliation, audit.
13. **Interfaces** — ACR/ACP invoice data (Required), VAT tax determination (Required or local),
    ZATCA Fatoora API (Required external), master data, no GNL posting.
14. **Standalone** — XML/QR/hash generation and validation, simulated ZATCA responses; no live API.

### Key Entities
`ZatcaTaxpayer`, `ZatcaCsid`, `ZatcaCertificate`, `EInvoice`, `EInvoiceLine`, `EInvoiceParty`,
`EInvoiceQr`, `EInvoiceHash`, `InvoiceCounter`, `ClearanceRequest`, `ClearanceResponse`,
`ReportingRequest`, `ReportingResponse`, `ZatcaStatusEvent`, `ZatcaException`, `ZatcaRulePack`,
`ZatcaDevice`.

### Key Algorithms
- UBL 2.1 KSA mapping and validation.
- VAT/tax arithmetic and rounding.
- QR TLV encoding (5/9 tags) and Base64.
- SHA-256 hash and PIH chain.
- ICV sequence and duplicate prevention.
- XAdES signing/certificate validation (business contract; not crypto implementation).
- Clearance/reporting retry and queue.
- Status reconciliation and exception aging.
- Retention calculation.

### Interfaces
- `EXT-ZAT-ACR-01` sales invoice data (Required).
- `EXT-ZAT-ACP-01` purchase invoice data (Required for receiving/compliance view).
- `EXT-ZAT-VAT-01` tax determination (Required or local).
- `EXT-ZAT-FATOORA-01` ZATCA API (Required external).
- `EXT-ZAT-MDM-01` taxpayer/buyer master data (Optional).
- Published events: invoice validated/cleared/reported/rejected.
- No GNL posting.

### Independence and Degraded Modes
Without ACR/ACP, ZAT validates/generates from imported invoice extracts. Without ZATCA connectivity,
ZAT generates XML/QR/hash and queues; production clearance/reporting blocked; manual portal fallback
only if ZATCA permits. Without VAT, tax amounts are supplied/validated locally. Without CSID,
Phase 2 is unavailable but Phase 1 generation can continue.

### Pitfalls
- Confusing Phase 1 and Phase 2 requirements.
- Wrong QR tag count/encoding.
- Broken PIH chain or ICV gaps.
- Sharing a standard invoice before clearance.
- Missing Arabic/PDF-A3 requirements.
- Certificate expiry/CSID environment mistakes.
- No offline/continuity process.
- Hard-coding wave deadlines.

### Sources
KSA-1 to KSA-5; ZATCA implementation resolution, XML standard, technical guideline, roll-out phases.

---

## 6. SaudiRegulatoryCompliance (SRC)

### Mission
Provide Saudi payroll and workforce compliance beyond ZATCA: GOSI contributions, WPS/Mudad wage files,
EOSB, Qiwa contract registration, Nitaqat/Saudization, and related evidence.

### Primary Actors
Payroll manager, Saudi HRS/compliance officer, government-relations officer (PRO), finance/treasury,
GOSI/Mudad/Qiwa external authorities, internal auditor.

### Capabilities to Cover at Minimum
1. **Worker classification** — Saudi, GCC, expatriate; GOSI legacy vs new track; new entrant after
   3 July 2024; occupation; wage base; establishment size/activity.
2. **GOSI** — annuity, occupational hazards (2%), SANED (1.5%); employee/employer split; legacy/new
   track effective dates; contributory wage (basic + housing, cap SAR 45,000); registration,
   monthly contribution, joiner/leaver proration, retro, payment, filing, certificate.
3. **WPS/Mudad** — monthly file, fields, control totals, rejection rules (total formula, no negative/
   zero, ID, 50% deduction cap, 20% increase vs GOSI wage, basic = GOSI wage), duplicate payments,
   new-expat 90-day exclusion, Saudi full-month counting, compliance ratio, penalties, service
   suspension, submission evidence.
4. **EOSB** — half month first 5 years, one month thereafter, last wage, pro-rata, resignation tiers
   (none <2, 1/3 2–5, 2/3 5–10, full ≥10), termination/Article 77 compensation separate, accrual,
   settlement, payment, evidence.
5. **Qiwa** — employment contract registration/authentication, contract changes, work permit link,
   Saudization/Nitaqat data, Ajeer temporary work.
6. **Nitaqat/Saudization** — establishment classification, Saudi/non-Saudi counts, skilled/ wage
   thresholds, quota, compliance percentage, reporting; do not calculate a universal quota.
7. **Muqeem/residency link** — work permit/Iqama validity, exit/re-entry; document module handles
   copies/expiry, SRC handles payroll/workforce compliance.
8. **Final settlement** — EOSB, leave, notice, deductions, loans, GOSI/WPS adjustments, statement.
9. **Reporting** — GOSI contribution, WPS compliance, EOSB liability, Nitaqat snapshot, final
   settlement, audit.
10. **Configuration** — effective-dated Saudi rule packs, GOSI track/rates/cap, WPS thresholds,
    EOSB rules, Nitaqat parameters, establishment IDs, bank calendar.
11. **Interfaces** — PYR (payroll run), HRS (contract/nationality/service), CSB (WPS/GOSI payments),
    GNL? no direct posting, GOSI/Mudad/Qiwa external.
12. **Standalone** — calculations/file generation with imported payroll/HRS data; manual filing.

### Key Entities
`SaudiEmployeeProfile`, `GosiContribution`, `GosiFiling`, `GosiTrack`, `WpsFile`, `WpsFileLine`,
`WpsSubmission`, `WpsComplianceEvent`, `EosbEntitlement`, `EosbSettlement`, `QiwaContract`,
`NitaqatSnapshot`, `SaudizationQuota`, `FinalSettlement`, `SaudiRulePack`.

### Key Algorithms
- GOSI track/rate selection; wage base/cap; proration; retro.
- WPS file total/validation and compliance ratio.
- EOSB formula and resignation factor.
- Qiwa contract status check.
- Nitaqat percentage/quota (parameterized).
- Final settlement.
- Currency/rounding (SAR 2 decimals).

### Interfaces
- `EXT-SRC-PYR-01` payroll run/employee data (Required).
- `EXT-SRC-HRS-01` contract/nationality/service (Required).
- `EXT-SRC-CSB-01` WPS/GOSI payment execution (Optional).
- `EXT-SRC-GOSI-01`, `EXT-SRC-MUDAD-01`, `EXT-SRC-QIWA-01` external (Required for filing, manual
  fallback).
- No GNL posting; PYR posts.
- Published events: WPS file generated/submitted, GOSI contribution posted, EOSB settled.

### Independence and Degraded Modes
Without PYR, SRC calculates from imported payroll extracts. Without HRS, worker/contract data is
imported. Without CSB, files are exported for manual payment. Without GOSI/Mudad/Qiwa connectivity,
evidence is uploaded manually. No GNL postings.

### Pitfalls
- Applying legacy GOSI rates to new entrants or vice versa.
- Ignoring the wage cap/inclusions.
- WPS total formula/deduction cap errors.
- EOSB resignation factor applied to termination.
- Treating Nitaqat quota as universal.
- Hard-coding wave/rate/deadline values.
- Double posting with PYR.

### Sources
KSA-6 to KSA-15; GOSI law/articles, HRSD WPS/EOSB, Qiwa/Mudad, Saudi Labor Law.

---

## 7. GCCVAT (VAT)

### Mission
Provide a GCC-wide, country-parameterized VAT capability: determine tax treatment, calculate VAT,
support tax invoices/credit notes, prepare returns, reconcile VAT to GNL and e-invoicing, and handle
intra-GCC supplies without assuming uniformity.

### Primary Actors
Tax accountant, VAT manager, ACR/ACP specialist, finance controller, internal auditor, tax authority
(via portal/export), e-invoicing modules.

### Capabilities to Cover at Minimum
1. **Taxable person/registration** — resident/non-resident, mandatory/voluntary thresholds per
   country, tax groups, registration status, effective dates, deregistration.
2. **Country packs** — UAE, Saudi Arabia, Bahrain, Oman; Qatar/Kuwait "not implemented" configuration;
   rate, thresholds, return periods, invoice content, e-invoicing link, currency, rounding.
3. **Taxability** — standard, zero, exempt, out-of-scope, reverse charge, import VAT, exports,
   intra-GCC goods/services, real estate, financial services, education/health (country-specific);
   effective-dated rules.
4. **Place of supply** — goods, services, real estate, transport, digital services, intra-GCC,
   B2B/B2C, supplier/customer location, evidence, transitional rules.
5. **Calculation** — tax-exclusive/inclusive, line/document, discounts/allowances, rounding, currency,
   reverse charge, VAT groups, import VAT, credit notes; tax code snapshots.
6. **Input tax** — recoverability, blocked input tax, apportionment, capital assets, adjustments,
   bad debt relief (country-specific).
7. **Tax invoices/credit notes** — mandatory content per country, Arabic/English, currency, TRN/VAT
   number, tax categories, references; handoff to UAE/Saudi e-invoicing.
8. **Returns** — periods, boxes, output/input, carry-forward, refunds, amendments, penalties; return
   preparation, approval, filing evidence, payment.
9. **Intra-GCC** — supplier/customer registration, goods movement/evidence, customs, reverse charge,
   transitional rules, GCC framework amendment 2026.
10. **Reconciliation** — VAT control account vs GNL, e-invoice register vs return, input/output tax
    balances, exception aging.
11. **Configuration** — country packs, rates, thresholds, tax codes, rules, return calendars,
    rounding, effective dates, approval matrix.
12. **Interfaces** — ACR/ACP tax determination (Required for production), GNL tax posting view
    (Optional), UAE/Saudi e-invoicing (Optional), tax authority portal (manual/export).
13. **Standalone** — tax calculation and return preparation from imported transactions; no portal.

### Key Entities
`TaxJurisdiction`, `VatRulePack`, `VatRate`, `TaxCode`, `TaxablePerson`, `VatRegistration`,
`PlaceOfSupplyRule`, `TaxDetermination`, `TaxLine`, `VatReturn`, `VatReturnLine`, `InputTaxAdjustment`,
`VatReconciliation`, `GccSupply`, `TaxGroup`, `TaxAuthorityFiling`.

### Key Algorithms
- Taxability/place-of-supply decision.
- Tax calculation (inclusive/exclusive, discounts, rounding).
- Reverse charge/import VAT.
- Input tax recovery/apportionment.
- Return aggregation and carry-forward.
- VAT control reconciliation.
- Intra-GCC supply treatment.
- Effective-date rate selection.

### Interfaces
- `EXT-VAT-ACR-01`, `EXT-VAT-ACP-01` tax determination (Required).
- `EXT-VAT-GNL-01` tax posting/balance view (Optional).
- `EXT-VAT-UEI-01`, `EXT-VAT-ZAT-01` e-invoicing handoff (Optional).
- Tax authority portal (manual/export).
- No direct GNL posting; ACR/ACP post tax.
- Published events: tax determined, return prepared/filed.

### Independence and Degraded Modes
Without ACR/ACP, VAT calculates from imported transaction extracts. Without GNL, returns are prepared
from supplied balances. Without e-invoicing modules, invoice content is validated locally. Without
portal connectivity, returns are exported for manual filing. Qatar/Kuwait are disabled by config.

### Pitfalls
- Assuming one GCC VAT rate/threshold.
- Ignoring country-specific place-of-supply and exemptions.
- Mixing inclusive/exclusive calculations.
- Wrong reverse-charge/import VAT treatment.
- Input tax recovery without apportionment.
- Return not reconciled to GNL/e-invoices.
- Hard-coding rates.

### Sources
VAT-1 to VAT-5; national tax authority guidance (FTA, ZATCA, NBR, Oman TA); GCC VAT framework.

---

## 8. GCCEmployeeDocuments (GED)

### Mission
Administer statutory employee and dependent documents across the GCC: capture, copies/versions,
expiry, renewal, verification, confidentiality, and compliance reporting, with country-specific MVP
document sets for the UAE, Saudi Arabia, Qatar, Bahrain, Oman, and Kuwait.

### Primary Actors
HRS administrator, government-relations officer (PRO), employee, HRS compliance manager, payroll
liaison, data protection officer, internal auditor, government portal (external).

### Capabilities to Cover at Minimum
1. **Document catalog** — country, legal entity, employee category (national/expatriate/GCC/domestic/
   dependent), document type, mandatory/conditional, issue/expiry, authority, minimum validity,
   attestation/translation, copy requirements, confidentiality class, retention.
2. **Employee and dependent register** — employee ID, dependents, sponsorship, employment status,
   worksite, nationality, job/role, document checklist.
3. **Capture and copies** — metadata, front/back, multiple pages, version history, file integrity
   hash, source (scan/upload/portal), received date, verified by, mask sensitive numbers.
4. **Expiry tracking** — Gregorian and Hijri dates (where used), issue/expiry, minimum validity,
   grace period, status (valid, expiring, expired, missing, rejected), days remaining.
5. **Alerts and escalation** — 90/60/30/14/7/1 days, daily digest, owner/line manager/PRO, escalation,
   renewal tasks, snooze/acknowledge, evidence.
6. **Renewal workflow** — initiate, required documents, government submission, fees, appointment,
   approval, new document capture, old version archive, status, completion, payroll/work-eligibility
   unblock.
7. **Verification** — authenticity check, attestation/translation, issuing-authority validation,
   manual/portal evidence, rejected/rectified, reverification due date.
8. **Compliance rules per country (MVP)**:
   - **UAE:** passport, residence visa, Emirates ID, MOHRE work permit/labour card, employment
     contract, medical insurance, medical fitness, bank/IBAN (WPS), education/attestation
     (role-dependent), police clearance (role-dependent), ILOE (if applicable), dependents' visa/ID/
     insurance.
   - **Saudi:** passport, Iqama, work permit, Qiwa-registered contract, GOSI registration, medical
     insurance, bank/IBAN (Mudad), medical fitness, education/attestation, Muqeem/exit-re-entry,
     dependents' Iqama/insurance.
   - **Qatar:** passport, QID/residence permit, work permit, authenticated contract, medical fitness/
     health card, bank account, education/attestation, dependents' residence.
   - **Bahrain:** passport, CPR, LMRA work permit, employment contract, medical insurance, bank
     account, education/attestation.
   - **Oman:** passport, resident card, labour clearance/work permit, employment contract, medical
     insurance, bank account, attested education certificate, dependents' residence.
   - **Kuwait:** passport, civil ID, work permit, employment contract, medical insurance, bank
     account, education/attestation.
9. **Work eligibility and blocking** — minimum document set valid; block onboarding/payroll/site
   access/ travel request when mandatory document expired; override with authority and evidence;
   grace-period configuration.
10. **Confidentiality and access** — classification (public/internal/confidential/restricted),
    role-based access, masked display, download/print logging, consent, data subject requests,
    retention/erasure/legal hold, cross-border storage policy.
11. **Reporting** — expiry dashboard, missing documents, renewal pipeline, compliance by entity/
    country/employee category, document audit, dependents, cost/fees, government submission status.
12. **Interfaces** — HRS employee/dependent master (Required), PYR work-eligibility/payroll block
    (Optional), CSB bank-letter/IBAN evidence (Optional), government portals (external, manual),
    document storage (business metadata only; no implementation).
13. **Standalone** — document register, alerts, renewal tasks, reports; manual verification; no
    government portal integration.

### Key Entities
`EmployeeDocument`, `DocumentType`, `DocumentVersion`, `DocumentCopy`, `DocumentChecklist`,
`DocumentRequirement`, `DocumentExpiry`, `RenewalTask`, `RenewalSubmission`, `VerificationRecord`,
`Dependent`, `DependentDocument`, `CountryDocumentRule`, `DocumentAccessLog`, `ComplianceSnapshot`,
`DocumentRetentionPolicy`, `GovernmentPortalReference`.

### Key Algorithms
- Required-document checklist by country/category/role.
- Expiry/minimum-validity/grace calculation (Gregorian/Hijri).
- Alert schedule and escalation.
- Renewal task generation and status.
- Compliance score and blocking decision.
- Document version/integrity and retention.
- Dependent eligibility/checklist.
- Government fee/cost aggregation.

### Interfaces
- `EXT-GED-HRS-01` employee/dependent master (Required).
- `EXT-GED-PYR-01` work-eligibility/payroll block (Optional).
- `EXT-GED-CSB-01` bank/IBAN evidence (Optional).
- Government portal (external, manual/export).
- No GNL posting; no payroll calculation.
- Published events: document expiring/expired/renewed/verified, compliance blocked/unblocked.

### Independence and Degraded Modes
Without HRS, employee/dependent data is imported manually. Without PYR, blocking is advisory and
exported. Without CSB, bank evidence is manual. Without government portal integration, submissions
are manual with evidence capture. The module is fully usable as a standalone document register.

### MVP (minimum viable requirements)
The MVP must deliver:
1. A configurable country/document-type catalog for UAE, Saudi, Qatar, Bahrain, Oman, Kuwait.
2. Employee and dependent document records with copies/versions and masked identifiers.
3. Issue/expiry capture (Gregorian and Hijri where used), minimum-validity and grace rules.
4. Automated expiry alerts at configurable intervals and a renewal task workflow.
5. A per-employee/per-country checklist that shows missing, expiring, expired, and verified documents.
6. Work-eligibility blocking with authorized override and audit evidence.
7. Confidentiality classes, role-based access, download/print/access logging.
8. Retention, legal hold, and secure deletion.
9. Reports: expiry dashboard, missing-document register, renewal pipeline, compliance by entity/
   country, audit trail.
10. Manual government-portal submission evidence capture; no direct portal integration required for
    MVP.

### Pitfalls
- One global document list ignoring country/role/dependent differences.
- Expiry alerts without ownership/escalation.
- Storing copies without version/integrity/access control.
- Treating a document copy as verified.
- Hard-coding minimum validity/grace periods.
- Ignoring Hijri dates.
- Blocking payroll without an override/evidence path.
- Retaining sensitive documents indefinitely.

### Sources
UAE-8, UAE-9; KSA-13, KSA-14; QA-1 to QA-3; BH-1; OM-1, OM-2; KW-1; UAE PDPL, Saudi PDPL, Qatar
PDPPL, and other GCC data-protection guidance for confidentiality/retention. Verify current document
requirements with the relevant government portal before deployment.

---

## 9. Cross-Module Authoring Reminders

1. Regulatory rules are **effective-dated configuration**. Every rate, threshold, deadline, document
   requirement, and filing rule carries a jurisdiction, source, effective date, and review date.
2. Do not present legal/tax advice. State assumptions and open questions for legal/tax review.
3. Never claim GCC uniformity for VAT, payroll, residency, or documents. Country packs differ.
4. For every module, define local external views and interface contracts; never require another
   spec or `_meta/`.
5. For non-posting modules, §7.6 must state explicitly that no journal is posted and define the
   handoff to PYR/ACR/ACP/GNL.
6. Include a worked example with numbers for every calculation (EOSB, GOSI, WPS, VAT, ILOE, GPSSA,
   Emiratisation).
7. Include at least one adverse scenario: rate change, retro correction, rejected filing, expired
   document, missing CSID, duplicate invoice, WPS shortfall.
8. Record only official sources actually opened; use access date `2026-12-07`.
9. For PayrollScripting and PayrollPlugin, stay at the business-capability level: no parser, runtime,
   classloader, database, or code-hosting design.
10. Verify arithmetic; reviewers will recompute EOSB, GOSI, WPS totals, VAT, QR/hash examples.
