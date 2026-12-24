---
module_id: QPR
module_name: Qatar Payroll Regulatory Compliance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [PYR]
  optional: [HRS, CSB, GNL, GED, JUR]
provides_to: [PYR, HRS, CSB, GNL]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Qatar Payroll Regulatory Compliance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-08 | ERP Functional Specs project | Initial specification of the Qatar payroll regulatory compliance module (QPR): worker classification, GRSIA contributions, WPS, EOSB, Qatarisation, minimum wage, contract authentication, final settlement, rule packs, and evidence. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Qatar Payroll Regulatory Compliance module (QPR) turns a committed Qatar payroll and the
establishment's workforce facts into the statutory calculations, files, filings, payments evidence,
and audit records that a Qatar private-sector employer must produce. Its scope is the Qatar-specific
compliance layer around payroll: the General Retirement and Social Insurance Authority (GRSIA), the
Wage Protection System (WPS), end-of-service benefits (EOSB), Qatarisation, the statutory minimum
wage, employment-contract authentication, and final settlement.

QPR is a **calculation, validation, filing-preparation, and evidence** module. It does not calculate
gross-to-net pay, does not execute bank payments, and does not post journal entries. Payroll (module
`PYR`) remains the system of record for pay calculation and for payroll liabilities. QPR consumes a
committed payroll extract, applies effective-dated Qatar rules, returns statutory assessments and
file content, and retains the evidence that the employer relied on.

The module is deliberately **configuration-driven**, because Qatar's rates, ceilings, wage-floor
components, WPS windows, Qatarisation plans, and filing channels change and because the applicable
rule depends on worker category, establishment classification, contract type, and date. No rate,
threshold, or deadline is hard-coded.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| GRSIA contributions are correct and reconciled | Every covered worker has a contribution record for every month, with the pensionable wage, cap, employee and employer shares, and a filing reference. |
| Wages are paid through WPS on time | Every wage month has a WPS obligation, a due date, a seven-day payment window, a paid-on-time result, and evidence. |
| EOSB is accrued and settled correctly | Accrual roll-forward equals entitlement movement; settlement uses the last basic wage, the 21-day annual rate, pro-rata service, and the configured cap. |
| Qatarisation is measured and explainable | Every establishment has a dated snapshot, a plan target, a gap, and a contribution or penalty projection. |
| The statutory minimum wage is validated | Every covered worker's basic wage and allowances meet the configured minimum components, or an approved exception is recorded. |
| Contracts are authenticated | Every covered worker has a contract-authentication status linked to the payroll population. |
| Every authority interaction leaves evidence | Submission references, acceptances, rejections, payments, and reconciliations are immutable and retrievable for the retention period. |
| The module works before its peers exist | A payroll extract stub, a manual classification register, a manual filing mode, and a file-export mode allow calculation and acceptance without PYR, HRS, CSB, or GNL. |

### 1.3 In Scope

1. **Establishment and worker classification.** Effective-dated establishment identifiers (GRSIA,
   WPS, Ministry of Labour), activity, size band, and worker category: Qatari national, GCC national,
   expatriate, domestic worker, and other; contract type; job category; Qatarisation-countable status.
2. **Effective-dated Qatar rule packs.** Versioned GRSIA, WPS, EOSB, Qatarisation, minimum-wage,
   contract-authentication, and filing parameters, with jurisdiction, effective dates, source
   references, legal-review status, approval, activation, supersession, and impact analysis.
3. **GRSIA registration and contributions.** Registration and deregistration of covered workers,
   pensionable-wage determination, the contributory ceiling, employee and employer shares,
   joiner/leaver proration, retroactive adjustment, monthly filing, payment, reconciliation, and
   evidence.
4. **WPS obligations and files.** Wage month, due date, seven-day payment window, eligible
   population, payable wages, deductions, exclusions, on-time and late amounts, file assembly,
   validation, control totals, submission, acceptance, rejection, remediation, and closure.
5. **EOSB.** Eligibility, service length, basic-wage basis, 21-days-per-year accrual, pro-rata
   service, configured cap, monthly accrual, remeasurement, termination settlement, permitted
   offsets, and evidence.
6. **Qatarisation.** Establishment classification, Qatari and total headcount, countable-job rules,
   plan target, gap, contribution or penalty projection, snapshot, filing, and what-if simulation.
7. **Minimum wage.** Basic-wage floor, accommodation and food allowances where not provided,
   compliance validation, exceptions, and evidence.
8. **Contract authentication.** Contract status, authentication reference, expiry, changes, and the
   link to payroll eligibility.
9. **Final settlement.** EOSB, leave payout supplied by payroll, notice pay or shortfall, other
   entitlements, permitted deductions, loans, net settlement, statement, and payment handoff.
10. **Reports, controls, configuration, and evidence.** GRSIA, WPS, EOSB, Qatarisation, minimum wage,
    contract, final settlement, rule-pack audit, exceptions, segregation of duties, approvals, audit
    trail, reconciliation, retention, and manual filing/export modes.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Gross-to-net payroll calculation, pay elements, payslips, payroll run lifecycle | Owned by Payroll (PYR). QPR consumes a committed extract and returns statutory assessments. |
| Personal income tax withholding | Qatar does not impose personal income tax on employment income; no PIT capability is asserted. |
| VAT, corporate income tax, withholding tax, excise, customs | Owned by the tax modules; QPR covers payroll-related statutory obligations only. |
| E-invoicing | Qatar's e-invoicing law is a draft and not in force; no live e-invoicing obligation is modelled here. |
| Employee master data, contracts, leave entitlement, termination decision | Owned by HRS or PYR. QPR consumes a defined view and keeps an effective-dated local classification. |
| Employee and dependent document custody, visa and residence processing | Owned by the employee-documents domain or HRS/government relations. QPR reads validity where it affects payroll eligibility. |
| Bank payment execution, bank connectivity, statement import, bank reconciliation | Owned by Cash and Bank (CSB). QPR prepares WPS content and records submission and settlement evidence. |
| General ledger, chart of accounts, journals, periods, financial statements | Owned by General Ledger (GNL). QPR posts nothing; PYR posts all payroll liabilities. |
| Legal advice, adjudication of entitlements, authority dispute decisions, court orders | External. QPR records rules, evidence, and authority correspondence; legal review is an approval step. |
| Technical file encoding, transmission protocols, portal APIs, database design, UI | Project-wide exclusion. QPR defines business fields, control totals, channels, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Qatar Payroll Compliance Officer** | Owns the Qatar compliance calendar and rule packs; reviews classifications, GRSIA, WPS, EOSB, Qatarisation, and minimum-wage results; prepares filings and evidence packs. |
| **Payroll Manager** | Accountable for payroll accuracy and statutory compliance; approves WPS files, final settlements above threshold, and rule-pack activation jointly with the legal reviewer. |
| **WPS Officer** | Prepares WPS content, resolves line validation, records submission evidence, and follows up bank or authority rejections; cannot approve the same file. |
| **GRSIA Administrator** | Maintains registration, contribution schedules, filings, payments, and reconciliation with GRSIA. |
| **Qatarisation Officer** | Maintains the establishment snapshot, countable headcount, plan target, gap, and contribution projection. |
| **HRS Data Steward** | Supplies and confirms nationality, contract, service, job, establishment, and termination data; corrects classification exceptions. |
| **Legal and Regulatory Reviewer** | Confirms that a rule pack reflects the applicable law and effective dates; records legal-review evidence; may reject activation. |
| **Internal Auditor** | Inspects calculations, approvals, filings, reconciliations, evidence, and rule-pack history; performs independent recalculation samples. |
| **External Authority (GRSIA, Ministry of Labour, WPS)** | Receives registrations, contributions, files, and reports; returns references, acceptances, rejections, assessments, and directions. |
| **External Bank or Payment Provider** | Receives WPS payment instructions, executes transfers, returns acknowledgements, rejections, and settlement confirmations. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **QPR** | The Qatar Payroll Regulatory Compliance module. |
| **GRSIA** | The General Retirement and Social Insurance Authority, the Qatari social-insurance authority. |
| **WPS** | The Wage Protection System through which private-sector wages are paid and monitored. |
| **EOSB** | End-of-service benefit, the statutory gratuity payable on termination after the qualifying service period. |
| **Qatarisation** | The national workforce-localisation policy and the establishment-level plan and target. |
| **Establishment** | The employer unit registered with GRSIA, the Ministry of Labour, and WPS. |
| **Worker category** | Qatari national, GCC national, expatriate, domestic worker, or other, as configured. |
| **Pensionable wage** | The wage base on which GRSIA contributions are calculated, subject to the configured ceiling and inclusions. |
| **Contributory ceiling** | The maximum monthly wage on which GRSIA contributions are calculated. |
| **Wage month** | The month for which wages are due under the WPS rules. |
| **Seven-day window** | The configured payment window after the WPS due date within which payment is treated as on time. |
| **Countable worker** | A worker who counts toward the Qatarisation numerator or denominator under the configured rules. |
| **Minimum wage** | The statutory basic-wage floor and the accommodation and food components where the employer does not provide them. |
| **Contract authentication** | The Ministry of Labour process that authenticates the employment contract and its terms. |
| **Final settlement** | The statement and payment of EOSB, leave, notice, other entitlements, and permitted deductions on termination. |
| **Rule pack** | An effective-dated set of Qatari statutory parameters, sources, and review evidence. |

---

## 2. Domain Model

### 2.1 Owned Entities

QPR owns the Qatar establishment profile, worker classification, GRSIA contribution records, WPS
obligations and files, EOSB entitlements, Qatarisation snapshots, rule packs, final-settlement
statements, and filing evidence. It does not own employee master data, payroll results, bank
accounts, documents, or journals.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities (`QatarRulePack` is tenant-scoped because rates are approved per tenant) are listed in
Appendix D. Every money, rate, percentage, quantity, and duration is an exact decimal equivalent to
Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not used.

#### 2.1.1 QatarEstablishment

```json
{
  "name": "QatarEstablishment",
  "description": "The employer unit registered with GRSIA, the Ministry of Labour, and WPS.",
  "identity": ["tenant_id", "establishment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "establishment_name", "type": "string(160)", "required": true},
    {"name": "grsia_number", "type": "string(40)", "required": false},
    {"name": "mol_establishment_number", "type": "string(40)", "required": false},
    {"name": "wps_employer_id", "type": "string(40)", "required": false},
    {"name": "activity_code", "type": "string(20)", "required": true},
    {"name": "size_band", "type": "enum(MICRO|SMALL|MEDIUM|LARGE)", "required": true},
    {"name": "qatarisation_category", "type": "string(40)", "required": false},
    {"name": "wps_bank_account_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|CLOSED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "grsia_number is unique within tenant when present",
    "wps_bank_account_id is required before a WPS file is submitted",
    "a CLOSED establishment is not used for a new wage month"
  ]
}
```

#### 2.1.2 QatarWorkerProfile

```json
{
  "name": "QatarWorkerProfile",
  "description": "The effective-dated Qatari regulatory classification of a worker for GRSIA, WPS, EOSB, Qatarisation, and minimum-wage purposes.",
  "identity": ["tenant_id", "worker_profile_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "worker_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(QatarEstablishment)", "required": true},
    {"name": "nationality_category", "type": "enum(QATARI|GCC|EXPATRIATE|DOMESTIC|OTHER)", "required": true},
    {"name": "contract_type", "type": "enum(FULL_TIME|PART_TIME|FIXED_TERM|OPEN_ENDED|OTHER)", "required": true},
    {"name": "job_category", "type": "string(40)", "required": true},
    {"name": "qatarisation_countable", "type": "bool", "required": true},
    {"name": "grsia_covered", "type": "bool", "required": true},
    {"name": "wps_covered", "type": "bool", "required": true},
    {"name": "eosb_covered", "type": "bool", "required": true},
    {"name": "contract_authentication_status", "type": "enum(NOT_REQUIRED|PENDING|AUTHENTICATED|REJECTED|EXPIRED)",
     "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "classification_basis", "type": "string(500)", "required": true}
  ],
  "invariants": [
    "one active classification per employee and date",
    "a worker cannot be QATARI and EXPATRIATE at the same time",
    "qatarisation_countable implies an active establishment and a non-excluded job category",
    "grsia_covered and wps_covered are independent and may differ"
  ]
}
```

#### 2.1.3 GrsiaContribution

```json
{
  "name": "GrsiaContribution",
  "description": "The GRSIA contribution record for one worker, establishment, and contribution month.",
  "identity": ["tenant_id", "contribution_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "contribution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(QatarEstablishment)", "required": true},
    {"name": "worker_profile_id", "type": "ref(QatarWorkerProfile)", "required": true},
    {"name": "contribution_month", "type": "date", "required": true},
    {"name": "pensionable_wage", "type": "money", "required": true},
    {"name": "capped_wage", "type": "money", "required": true},
    {"name": "employee_rate", "type": "decimal(9,6)", "required": true},
    {"name": "employer_rate", "type": "decimal(9,6)", "required": true},
    {"name": "employee_amount", "type": "money", "required": true},
    {"name": "employer_amount", "type": "money", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|FILED|PAID|RECONCILED|REVERSED)", "required": true},
    {"name": "rule_pack_id", "type": "ref(QatarRulePack)", "required": true},
    {"name": "filing_reference", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "contribution_month is the first day of the month",
    "capped_wage does not exceed the configured contributory ceiling",
    "employee_amount equals rounded capped_wage times employee_rate",
    "total_amount equals employee_amount plus employer_amount",
    "a FILED or PAID record is immutable; a correction creates a reversal and a new record"
  ]
}
```

#### 2.1.4 WpsObligation

```json
{
  "name": "WpsObligation",
  "description": "The WPS obligation for one establishment and wage month.",
  "identity": ["tenant_id", "wps_obligation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_obligation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(QatarEstablishment)", "required": true},
    {"name": "wage_month", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "window_end", "type": "date", "required": true},
    {"name": "eligible_worker_count", "type": "integer", "required": true},
    {"name": "payable_wages", "type": "money", "required": true},
    {"name": "paid_on_time", "type": "money", "required": true},
    {"name": "paid_late", "type": "money", "required": true},
    {"name": "shortfall", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(OPEN|DUE|PARTIALLY_PAID|PAID|SHORTFALL|CLOSED)", "required": true},
    {"name": "rule_pack_id", "type": "ref(QatarRulePack)", "required": true}
  ],
  "invariants": [
    "due_date is the first day of the month after the wage month",
    "window_end is due_date plus the configured window",
    "shortfall equals payable_wages minus paid_on_time minus paid_late",
    "a CLOSED obligation has no open compliance case"
  ]
}
```

#### 2.1.5 WpsFile

```json
{
  "name": "WpsFile",
  "description": "The WPS payment file assembled for an obligation, with control totals and submission evidence.",
  "identity": ["tenant_id", "wps_file_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_file_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_obligation_id", "type": "ref(WpsObligation)", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "line_count", "type": "integer", "required": true},
    {"name": "control_total", "type": "money", "required": true},
    {"name": "payroll_total", "type": "money", "required": true},
    {"name": "bank_total", "type": "money", "required": false},
    {"name": "status", "type": "enum(DRAFT|VALIDATED|SUBMITTED|ACCEPTED|REJECTED|SUPERSEDED)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "submission_reference", "type": "string(80)", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "control_total equals the sum of line net amounts",
    "control_total equals payroll_total within the configured tolerance",
    "an ACCEPTED file is immutable; a correction creates a new version",
    "a REJECTED file records the rejection reason and the corrective version"
  ]
}
```

#### 2.1.6 EosbEntitlement

```json
{
  "name": "EosbEntitlement",
  "description": "The EOSB accrual and settlement entitlement for one worker.",
  "identity": ["tenant_id", "eosb_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "eosb_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "worker_profile_id", "type": "ref(QatarWorkerProfile)", "required": true},
    {"name": "service_start", "type": "date", "required": true},
    {"name": "service_end", "type": "date", "required": false},
    {"name": "service_days", "type": "integer", "required": true},
    {"name": "last_basic_wage", "type": "money", "required": true},
    {"name": "accrued_days", "type": "decimal(12,6)", "required": true},
    {"name": "accrued_amount", "type": "money", "required": true},
    {"name": "settlement_amount", "type": "money", "required": false},
    {"name": "cap_amount", "type": "money", "required": false},
    {"name": "status", "type": "enum(ACCRUING|DUE|SETTLED|DISPUTED|REVERSED)", "required": true},
    {"name": "rule_pack_id", "type": "ref(QatarRulePack)", "required": true}
  ],
  "invariants": [
    "accrued_amount equals rounded last_basic_wage divided by the configured month days times accrued_days",
    "accrued_days equals 21 times service years, pro-rated for part years",
    "settlement_amount does not exceed the configured cap when a cap applies",
    "a SETTLED entitlement is immutable; a correction creates a reversal and a new record"
  ]
}
```

#### 2.1.7 QatarisationSnapshot

```json
{
  "name": "QatarisationSnapshot",
  "description": "The establishment's Qatarisation headcount, plan target, gap, and projection for a reporting date.",
  "identity": ["tenant_id", "qatarisation_snapshot_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "qatarisation_snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(QatarEstablishment)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "total_countable", "type": "integer", "required": true},
    {"name": "qatari_countable", "type": "integer", "required": true},
    {"name": "qatarisation_percentage", "type": "decimal(9,4)", "required": true},
    {"name": "plan_target", "type": "decimal(9,4)", "required": true},
    {"name": "gap_percentage", "type": "decimal(9,4)", "required": true},
    {"name": "projected_contribution", "type": "money", "required": false},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|REVIEWED|FILED|SUPERSEDED)", "required": true},
    {"name": "rule_pack_id", "type": "ref(QatarRulePack)", "required": true}
  ],
  "invariants": [
    "total_countable is greater than or equal to qatari_countable",
    "qatarisation_percentage equals qatari_countable divided by total_countable times 100, rounded to two decimals",
    "gap_percentage equals plan_target minus qatarisation_percentage",
    "a FILED snapshot is immutable; a correction creates a new snapshot"
  ]
}
```

#### 2.1.8 QatarRulePack

```json
{
  "name": "QatarRulePack",
  "description": "An effective-dated set of Qatari statutory parameters with source, legal review, approval, and activation.",
  "identity": ["tenant_id", "rule_pack_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "domain_code", "type": "enum(GRSIA|WPS|EOSB|QATARISATION|MINIMUM_WAGE|CONTRACT|FILING)", "required": true},
    {"name": "version", "type": "string(20)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "parameters", "type": "object", "required": true},
    {"name": "source_references", "type": "array(string(120))", "required": true},
    {"name": "legal_review_status", "type": "enum(PENDING|APPROVED|REJECTED|EXPIRED)", "required": true},
    {"name": "status", "type": "enum(DRAFT|IN_REVIEW|APPROVED|ACTIVE|SUPERSEDED|RETIRED)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "domain_code and version are unique within the tenant",
    "one ACTIVE pack per domain and date",
    "an ACTIVE pack has an APPROVED legal review",
    "a SUPERSEDED or RETIRED pack remains readable for reconstruction"
  ]
}
```

#### 2.1.9 QatarFinalSettlement

```json
{
  "name": "QatarFinalSettlement",
  "description": "The final-settlement statement for a leaver, including EOSB, leave, notice, other entitlements, deductions, and net settlement.",
  "identity": ["tenant_id", "settlement_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "worker_profile_id", "type": "ref(QatarWorkerProfile)", "required": true},
    {"name": "termination_date", "type": "date", "required": true},
    {"name": "termination_reason", "type": "string(80)", "required": true},
    {"name": "eosb_amount", "type": "money", "required": true},
    {"name": "leave_payout", "type": "money", "required": true},
    {"name": "notice_pay", "type": "money", "required": true},
    {"name": "other_earnings", "type": "money", "required": true},
    {"name": "deductions", "type": "money", "required": true},
    {"name": "net_settlement", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|APPROVED|PAID|CLOSED|DISPUTED)", "required": true},
    {"name": "payment_reference", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "net_settlement equals eosb_amount plus leave_payout plus notice_pay plus other_earnings minus deductions",
    "a PAID settlement has a payment reference",
    "a CLOSED settlement has no open dispute"
  ]
}
```

#### 2.1.10 QatarFilingEvidence

```json
{
  "name": "QatarFilingEvidence",
  "description": "The immutable evidence of a Qatari authority interaction: filing, payment, acceptance, rejection, or correspondence.",
  "identity": ["tenant_id", "evidence_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evidence_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "evidence_type", "type": "enum(GRSIA_FILING|GRSIA_PAYMENT|WPS_SUBMISSION|WPS_ACCEPTANCE|WPS_REJECTION|MOL_CONTRACT|QATARISATION_FILING|OTHER)",
     "required": true},
    {"name": "related_object_type", "type": "string(40)", "required": true},
    {"name": "related_object_id", "type": "uuid", "required": true},
    {"name": "authority_reference", "type": "string(120)", "required": false},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "retention_class", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED|VOID)", "required": true}
  ],
  "invariants": [
    "evidence is append-only",
    "content_hash changes whenever the evidence content changes",
    "a VOID evidence record retains its original content and the void reason"
  ]
}
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by QPR | Freshness | Fallback |
|---|---|---|---|---|
| Payroll extract | PYR | employer, employee, wage month, basic wage, allowances, deductions, net pay, bank account, currency | At each payroll close | Manual extract file with the same fields |
| Employee and contract | HRS | employee ID, nationality, contract type, job, service start/end, establishment, termination | Daily or on change | Manual classification register |
| Bank account | CSB | account ID, IBAN, status, establishment linkage | At WPS file assembly | Manual bank file |
| Legal entity | Organization master data | legal entity, country, functional currency, status | On change | Manual legal-entity list |
| Jurisdiction and rule pack | JUR | jurisdiction code, path, pack, effective dates, source | At resolution | Manual Qatar rule pack |
| Document status | GED | employee ID, document type, expiry, work-eligibility status | Daily | Manual eligibility check |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `QatarEstablishment` → `QatarWorkerProfile` | one to many | A worker profile belongs to one establishment at a time. |
| `QatarWorkerProfile` → `GrsiaContribution` | one to many | One contribution per worker and contribution month. |
| `QatarEstablishment` → `WpsObligation` | one to many | One obligation per establishment and wage month. |
| `WpsObligation` → `WpsFile` | one to many | A file version supersedes the prior version. |
| `QatarWorkerProfile` → `EosbEntitlement` | one to many | One entitlement per worker and service period. |
| `QatarEstablishment` → `QatarisationSnapshot` | one to many | One snapshot per establishment and reporting date. |
| `QatarRulePack` → `GrsiaContribution`, `WpsObligation`, `EosbEntitlement`, `QatarisationSnapshot` | one to many | Every calculation cites the pack version used. |
| `QatarWorkerProfile` → `QatarFinalSettlement` | one to many | One settlement per termination event. |
| `QatarFilingEvidence` → any owned record | many to one | Evidence references the object it supports; it is never edited. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 GRSIA Contribution

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Calculate | Worker covered; pensionable wage available | `CALCULATED` | Contribution record created |
| `CALCULATED` | File | Payroll approved; rule pack active | `FILED` | Filing reference recorded |
| `FILED` | Pay | Payment executed and evidenced | `PAID` | Payment evidence linked |
| `PAID` | Reconcile | Authority statement matches | `RECONCILED` | Reconciliation evidence |
| `FILED` or `PAID` | Reverse | Correction required | `REVERSED` | Reversal record and replacement |

#### 2.4.2 WPS Obligation

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Wage month and establishment known | `OPEN` | Obligation created |
| `OPEN` | Due | Due date reached | `DUE` | Compliance clock starts |
| `DUE` | Partial payment | Some wages paid | `PARTIALLY_PAID` | Shortfall calculated |
| `DUE` or `PARTIALLY_PAID` | Full payment | Payable wages paid within tolerance | `PAID` | Obligation closed |
| `DUE` or `PARTIALLY_PAID` | Window end | Shortfall remains | `SHORTFALL` | Compliance case opened |
| `PAID` or `SHORTFALL` | Close | Evidence complete | `CLOSED` | No open case |

#### 2.4.3 WPS File

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Obligation exists | `DRAFT` | Lines assembled |
| `DRAFT` | Validate | Control totals reconcile | `VALIDATED` | Ready to submit |
| `VALIDATED` | Submit | Approval and bank account present | `SUBMITTED` | Submission evidence |
| `SUBMITTED` | Accept | Authority accepts | `ACCEPTED` | Immutable file |
| `SUBMITTED` | Reject | Authority rejects | `REJECTED` | Reason and correction |
| `ACCEPTED` | Supersede | Correction approved | `SUPERSEDED` | New version |

#### 2.4.4 EOSB Entitlement

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Accrue | Eligible service and basic wage | `ACCRUING` | Monthly accrual |
| `ACCRUING` | Terminate | Termination date and reason | `DUE` | Settlement calculated |
| `DUE` | Settle | Approval and payment | `SETTLED` | Settlement evidence |
| `DUE` or `SETTLED` | Dispute | Employee or authority dispute | `DISPUTED` | Case record |
| `SETTLED` | Reverse | Correction required | `REVERSED` | Reversal and replacement |

#### 2.4.5 Qatarisation Snapshot

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft | Establishment and date known | `DRAFT` | Counts captured |
| `DRAFT` | Calculate | Countable rules applied | `CALCULATED` | Percentage and gap |
| `CALCULATED` | Review | HRS and compliance review | `REVIEWED` | Approved snapshot |
| `REVIEWED` | File | Filing channel available | `FILED` | Filing evidence |
| `FILED` | Supersede | Correction or new period | `SUPERSEDED` | New snapshot |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| QPR-INV-001 | Every covered worker has one active classification per date. |
| QPR-INV-002 | GRSIA contributions use the active rule pack and the configured contributory ceiling. |
| QPR-INV-003 | WPS obligations use the due date and seven-day window of the active rule pack. |
| QPR-INV-004 | EOSB accrues at 21 days per year of service, pro-rated, unless the configured rule says otherwise. |
| QPR-INV-005 | Qatarisation counts only countable workers under the configured rules. |
| QPR-INV-006 | Minimum-wage validation uses the basic wage and the accommodation and food components. |
| QPR-INV-007 | A filed, paid, accepted, or settled record is immutable; corrections create reversals or new versions. |
| QPR-INV-008 | Every calculation cites the rule-pack version used. |
| QPR-INV-009 | Every authority interaction has immutable evidence. |
| QPR-INV-010 | QPR posts no journal entries and calculates no gross-to-net pay. |
| QPR-INV-011 | Money, rates, percentages, and days are exact decimals stored as `NUMERIC`. |
| QPR-INV-012 | Every tenant-scoped record begins its primary key with `tenant_id`. |

---

## 3. Functional Requirements

### 3.1 Classification and Applicability

#### QPR-FR-001 — Classify an establishment

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, HRS Data Steward
- **Statement:** The module shall maintain an effective-dated Qatar establishment profile with the
  legal entity, GRSIA number, Ministry of Labour establishment number, WPS employer identifier,
  activity, size band, Qatarisation category, WPS bank account, and status.
- **Preconditions:** The legal entity exists.
- **Trigger:** Establishment registration, a change of activity or size, or a bank-account change.
- **Outcome:** A `QatarEstablishment` in `DRAFT` or `ACTIVE`.
- **Rules:** QPR-BR-001, QPR-BR-002
- **Acceptance criteria:**
  1. Given a new establishment with an activity and size band, when saved, then it is `DRAFT` and
     the GRSIA, Ministry, and WPS identifiers are optional until registration.
  2. Given an ACTIVE establishment without a WPS bank account, when a WPS file is assembled, then
     the module blocks submission with QPR-E-004.
  3. Given a change of activity code, when effective-dated, then the prior classification remains
     readable for historical snapshots.

#### QPR-FR-002 — Classify a worker

- **Priority:** Must
- **Actors:** HRS Data Steward, Qatar Payroll Compliance Officer
- **Statement:** The module shall classify each worker with an effective-dated nationality category,
  contract type, job category, Qatarisation-countable flag, GRSIA/WPS/EOSB coverage flags, and
  contract-authentication status, and shall record the classification basis.
- **Preconditions:** The employee and establishment exist.
- **Trigger:** Hire, contract change, nationality change, or termination.
- **Outcome:** A `QatarWorkerProfile` with a basis and effective window.
- **Rules:** QPR-BR-003, QPR-BR-004
- **Acceptance criteria:**
  1. Given a Qatari national in a countable job, when classified, then GRSIA is covered, Qatarisation
     is countable, and the basis is recorded.
  2. Given an expatriate with no GRSIA coverage, when classified, then the contribution schedule
     produces no GRSIA line and the WPS and EOSB flags remain independent.
  3. Given two overlapping classifications for the same employee, when saved, then the module rejects
     the second with QPR-E-002.

#### QPR-FR-003 — Determine statutory applicability

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer
- **Statement:** The module shall determine, for a worker and date, which of GRSIA, WPS, EOSB,
  Qatarisation, minimum wage, and contract authentication apply, including exclusions and exemptions,
  and shall record the basis for each determination.
- **Preconditions:** The worker classification and establishment are active.
- **Trigger:** Payroll close, filing preparation, or audit.
- **Outcome:** An applicability result per obligation with the rule references.
- **Rules:** QPR-BR-004, QPR-BR-005
- **Acceptance criteria:**
  1. Given a domestic worker excluded from the Labour Law, when applicability is determined, then the
     exclusion is recorded and the worker is not included in WPS or EOSB unless a configured rule
     covers them.
  2. Given a worker with an expired contract authentication, when applicability is determined, then
     the payroll-eligibility warning is recorded.
  3. Given an applicability change effective on a future date, when resolved on the prior date, then
     the prior result applies.

#### QPR-FR-004 — Maintain an effective-dated Qatar rule pack

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall maintain versioned rule packs for GRSIA, WPS, EOSB, Qatarisation,
  minimum wage, contract authentication, and filing, with parameters, sources, effective dates,
  legal-review status, approval, activation, supersession, and content hash.
- **Preconditions:** The domain and jurisdiction exist.
- **Trigger:** A rate, ceiling, deadline, wage floor, or filing change.
- **Outcome:** A `QatarRulePack` in `ACTIVE` or `SUPERSEDED` status.
- **Rules:** QPR-BR-006, QPR-BR-007
- **Acceptance criteria:**
  1. Given a GRSIA rate change effective 2027-01-01, when a new pack is approved, then the prior pack
     ends 2026-12-31 and the new pack starts 2027-01-01.
  2. Given a pack without an approved legal review, when activated, then the module rejects it with
     QPR-E-006.
  3. Given two active packs for the same domain and date, when the second is activated, then the
     module rejects it with QPR-E-005.

#### QPR-FR-005 — Record a classification exception

- **Priority:** Should
- **Actors:** Qatar Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall record an approved, time-bound exception to a classification or
  applicability rule, with the reason, legal basis, approver, effective window, and affected workers.
- **Preconditions:** The classification or determination exists.
- **Trigger:** A borderline worker category, a new contract type, or an authority direction.
- **Outcome:** An exception record and an exception-aware determination.
- **Rules:** QPR-BR-008
- **Acceptance criteria:**
  1. Given an exception for a GCC national's GRSIA treatment, when approved, then the exception
     applies only to the named population and is shown in the evidence.
  2. Given an exception without an end date, when saved, then the module rejects it with QPR-E-008.
  3. Given an expired exception, when payroll is calculated, then the standard rule applies and the
     expiry is reported.

### 3.2 GRSIA Registration and Contributions

#### QPR-FR-006 — Register a worker with GRSIA

- **Priority:** Must
- **Actors:** GRSIA Administrator
- **Statement:** The module shall prepare and record the GRSIA registration or deregistration of a
  covered worker, including the establishment, worker identity, contribution category, effective date,
  and authority reference.
- **Preconditions:** The worker is classified as GRSIA-covered.
- **Trigger:** Hire, termination, or a coverage change.
- **Outcome:** A registration record with a status and evidence.
- **Rules:** QPR-BR-009
- **Acceptance criteria:**
  1. Given a covered joiner, when registered, then the record is `SUBMITTED` until the authority
     reference is recorded, then `ACTIVE`.
  2. Given a leaver, when deregistered, then the last contribution month is recorded and no further
     contributions are generated.
  3. Given a rejected registration, when recorded, then the module records the reason and reopens the
     registration task.

#### QPR-FR-007 — Calculate GRSIA contributions

- **Priority:** Must
- **Actors:** GRSIA Administrator, Payroll Manager
- **Statement:** The module shall calculate the employee and employer GRSIA contributions for each
  covered worker and contribution month using the pensionable wage, the active rates, the contributory
  ceiling, and the configured rounding.
- **Preconditions:** The worker is covered; the payroll extract is committed; the rule pack is active.
- **Trigger:** Monthly payroll close.
- **Outcome:** A `GrsiaContribution` in `CALCULATED`.
- **Rules:** QPR-BR-010, QPR-BR-011
- **Acceptance criteria:**
  1. Given a pensionable wage of QAR 20,000.00 and rates 7% / 14%, when calculated, then employee is
     QAR 1,400.00, employer is QAR 2,800.00, and total is QAR 4,200.00.
  2. Given a pensionable wage above the ceiling, when calculated, then the contribution uses the
     capped wage.
  3. Given a rounding configuration, when calculated, then the employee and employer amounts are
     rounded independently and the total equals their sum.

#### QPR-FR-008 — Apply the contributory ceiling

- **Priority:** Must
- **Actors:** GRSIA Administrator
- **Statement:** The module shall apply the effective-dated contributory ceiling to the pensionable
  wage and shall record the uncapped wage, the capped wage, and the ceiling version used.
- **Preconditions:** The contribution is being calculated.
- **Trigger:** Contribution calculation or a ceiling change.
- **Outcome:** A capped contribution with the ceiling evidence.
- **Rules:** QPR-BR-011
- **Acceptance criteria:**
  1. Given a ceiling of QAR 100,000 and a pensionable wage of QAR 120,000, when calculated, then the
     capped wage is QAR 100,000 and the excess is recorded.
  2. Given a ceiling change effective mid-year, when a prior month is recalculated, then the prior
     ceiling applies.
  3. Given a wage at the ceiling, when calculated, then no excess is recorded.

#### QPR-FR-009 — Prorate a joiner or leaver

- **Priority:** Must
- **Actors:** GRSIA Administrator
- **Statement:** The module shall prorate the GRSIA contribution for a joiner or leaver based on the
  covered days in the contribution month, using the configured day-count basis.
- **Preconditions:** The joiner or leaver is covered and has a partial month.
- **Trigger:** Contribution calculation.
- **Outcome:** A prorated contribution with the covered days and basis.
- **Rules:** QPR-BR-012
- **Acceptance criteria:**
  1. Given a joiner on the 16th of a 30-day month, when prorated, then 15 covered days are used and
     the basis is recorded.
  2. Given a leaver on the last day, when prorated, then the full month is used.
  3. Given an unpaid leave period excluded by the rule pack, when prorated, then the excluded days are
     not counted.

#### QPR-FR-010 — File and pay GRSIA contributions

- **Priority:** Must
- **Actors:** GRSIA Administrator, Finance and Treasury Controller
- **Statement:** The module shall prepare the GRSIA schedule, record the filing reference, record the
  payment and its evidence, and reconcile the paid amount to the filed amount.
- **Preconditions:** Contributions are `CALCULATED`.
- **Trigger:** Filing due date or payment.
- **Outcome:** Contributions in `FILED`, `PAID`, or `RECONCILED` with evidence.
- **Rules:** QPR-BR-013, QPR-BR-014
- **Acceptance criteria:**
  1. Given a monthly schedule, when filed, then the filing reference and timestamp are recorded.
  2. Given a payment that differs from the filed total, when recorded, then the difference is
     reported and reconciliation remains open.
  3. Given a reconciled month, when the authority statement matches, then the status is
     `RECONCILED`.

#### QPR-FR-011 — Reconcile and correct GRSIA contributions

- **Priority:** Must
- **Actors:** GRSIA Administrator, Internal Auditor
- **Statement:** The module shall reconcile the GRSIA statement to the filed contributions and shall
  correct a difference by reversal and replacement, preserving the original evidence.
- **Preconditions:** A filed or paid contribution exists.
- **Trigger:** Authority statement, audit finding, or retroactive rate change.
- **Outcome:** A reconciliation record and a reversal/replacement pair.
- **Rules:** QPR-BR-014, QPR-BR-015
- **Acceptance criteria:**
  1. Given a statement total that differs by QAR 100.00, when reconciled, then the difference is
     assigned to the affected worker(s) and a correction is proposed.
  2. Given an approved correction, when posted, then the original contribution is `REVERSED` and the
     replacement cites the original.
  3. Given a closed period, when corrected, then the period-control exception is recorded.

### 3.3 WPS

#### QPR-FR-012 — Create a WPS obligation

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall create a WPS obligation for each establishment and wage month with
  the due date, seven-day window, eligible population, payable wages, currency, and rule pack.
- **Preconditions:** The establishment is active; the wage month has committed payroll.
- **Trigger:** Monthly payroll close.
- **Outcome:** A `WpsObligation` in `OPEN` or `DUE`.
- **Rules:** QPR-BR-016, QPR-BR-017
- **Acceptance criteria:**
  1. Given a wage month, when the obligation is created, then the due date is the first day of the
     following month and the window ends seven days later.
  2. Given an excluded worker, when the obligation is created, then the worker is not in the eligible
     population and the exclusion reason is recorded.
  3. Given a missing bank account, when the obligation is created, then the obligation is `OPEN` but
     cannot progress to file submission.

#### QPR-FR-013 — Assemble a WPS file

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall assemble a WPS file version with the required business fields,
  line-level net amounts, deductions, bank details, currency, wage month, and control totals.
- **Preconditions:** The obligation exists; the eligible population is complete.
- **Trigger:** File preparation.
- **Outcome:** A `WpsFile` in `DRAFT`.
- **Rules:** QPR-BR-018
- **Acceptance criteria:**
  1. Given 100 eligible workers, when the file is assembled, then the line count is 100 and the
     control total equals the sum of net amounts.
  2. Given a worker with no bank account, when assembled, then the line is rejected with QPR-E-010.
  3. Given a currency other than QAR, when assembled, then the file is rejected unless the configured
     exception applies.

#### QPR-FR-014 — Validate WPS control totals

- **Priority:** Must
- **Actors:** WPS Officer, Payroll Manager
- **Statement:** The module shall validate the WPS file against the payroll total, the bank total, the
  line count, and the configured tolerance before submission.
- **Preconditions:** The file is `DRAFT`.
- **Trigger:** Validation.
- **Outcome:** A validated file or a validation error list.
- **Rules:** QPR-BR-018, QPR-BR-019
- **Acceptance criteria:**
  1. Given a control total equal to the payroll total, when validated, then the file is `VALIDATED`.
  2. Given a control total that differs by more than the tolerance, when validated, then the file is
     rejected with QPR-E-011.
  3. Given a duplicate employee line, when validated, then the file is rejected with QPR-E-012.

#### QPR-FR-015 — Submit and record WPS acceptance

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall submit the validated file, record the submission reference, and
  record the authority or bank acceptance or rejection with its reason.
- **Preconditions:** The file is `VALIDATED`; the bank account is active.
- **Trigger:** Submission.
- **Outcome:** A `SUBMITTED`, `ACCEPTED`, or `REJECTED` file.
- **Rules:** QPR-BR-019
- **Acceptance criteria:**
  1. Given an accepted file, when the acceptance is recorded, then the file is immutable and the
     acceptance evidence is linked.
  2. Given a rejected file, when recorded, then the reason is stored and a corrective version is
     required.
  3. Given a resubmission, when submitted, then the prior version is `SUPERSEDED`.

#### QPR-FR-016 — Monitor the seven-day window and shortfall

- **Priority:** Must
- **Actors:** WPS Officer, Qatar Payroll Compliance Officer
- **Statement:** The module shall monitor the WPS due date and seven-day window, calculate the
  on-time, late, and shortfall amounts, and open a compliance case when the window closes with a
  shortfall.
- **Preconditions:** The obligation is `DUE`.
- **Trigger:** Daily monitoring or payment reconciliation.
- **Outcome:** An updated obligation and, where needed, a shortfall case.
- **Rules:** QPR-BR-017, QPR-BR-020
- **Acceptance criteria:**
  1. Given full payment on the due date, when monitored, then the obligation is `PAID`.
  2. Given partial payment within the window, when monitored, then the obligation is
     `PARTIALLY_PAID` and the shortfall is calculated.
  3. Given a shortfall at window end, when monitored, then the obligation is `SHORTFALL` and a case
     is opened.

#### QPR-FR-017 — Remediate a WPS shortfall

- **Priority:** Must
- **Actors:** WPS Officer, Qatar Payroll Compliance Officer
- **Statement:** The module shall record the remediation plan, the payment of the shortfall, the
  authority correspondence, the penalty exposure, and the closure evidence for a WPS shortfall.
- **Preconditions:** A shortfall case exists.
- **Trigger:** Shortfall case or authority direction.
- **Outcome:** A closed case with remediation evidence.
- **Rules:** QPR-BR-020, QPR-BR-021
- **Acceptance criteria:**
  1. Given a shortfall paid within the remediation window, when closed, then the payment and
     authority acknowledgement are recorded.
  2. Given a penalty, when recorded, then the amount, basis, and payment evidence are linked.
  3. Given an unresolved shortfall, when the case ages, then it is escalated to the compliance officer
     and reported.

### 3.4 EOSB

#### QPR-FR-018 — Accrue EOSB monthly

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer
- **Statement:** The module shall accrue EOSB monthly for each eligible worker at 21 days of basic wage
  per year of service, pro-rated for part years, using the active rule pack and the last basic wage.
- **Preconditions:** The worker is EOSB-covered and has a service start date.
- **Trigger:** Monthly payroll close.
- **Outcome:** An updated `EosbEntitlement` in `ACCRUING`.
- **Rules:** QPR-BR-022, QPR-BR-023
- **Acceptance criteria:**
  1. Given one year of service and a basic wage of QAR 9,000, when accrued, then the entitlement is
     21 days of basic wage, calculated with the configured day basis.
  2. Given a part-year, when accrued, then the entitlement is pro-rated by service days.
  3. Given a basic-wage change, when accrued, then the change is effective-dated and the prior accrual
     is not rewritten.

#### QPR-FR-019 — Calculate EOSB on termination

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall calculate the EOSB settlement on termination using the last basic
  wage, total service, the 21-day annual rate, pro-rata service, and the configured cap and offsets.
- **Preconditions:** The worker is EOSB-covered; the termination date and reason are recorded.
- **Trigger:** Termination.
- **Outcome:** An `EosbEntitlement` in `DUE` with a settlement amount.
- **Rules:** QPR-BR-023, QPR-BR-024
- **Acceptance criteria:**
  1. Given 5 years of service and a last basic wage of QAR 10,000, when settled, then the EOSB is
     105 days of basic wage, subject to the cap.
  2. Given a termination before the qualifying period, when calculated, then the entitlement is zero
     and the reason is recorded.
  3. Given permitted offsets, when applied, then the net settlement is reduced and the offset
     evidence is recorded.

#### QPR-FR-020 — Apply the EOSB cap and offsets

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall apply the effective-dated EOSB cap, if any, and permitted offsets,
  and shall record the cap basis, the uncapped amount, the capped amount, and the offset evidence.
- **Preconditions:** The settlement is being calculated.
- **Trigger:** EOSB calculation or a cap change.
- **Outcome:** A capped settlement with evidence.
- **Rules:** QPR-BR-024
- **Acceptance criteria:**
  1. Given a cap of 36 months and an uncapped entitlement above it, when calculated, then the
     settlement is capped and the excess is recorded.
  2. Given no configured cap, when calculated, then the full entitlement is used and the absence of a
     cap is recorded.
  3. Given an offset without evidence, when applied, then the module rejects it with QPR-E-014.

#### QPR-FR-021 — Settle and evidence EOSB

- **Priority:** Must
- **Actors:** Payroll Manager, Finance and Treasury Controller
- **Statement:** The module shall prepare the EOSB settlement statement, record approval, record the
  payment and its evidence, and close the entitlement.
- **Preconditions:** The entitlement is `DUE`.
- **Trigger:** Termination settlement.
- **Outcome:** A `SETTLED` entitlement and a settlement statement.
- **Rules:** QPR-BR-025
- **Acceptance criteria:**
  1. Given an approved settlement, when paid, then the payment reference and statement are linked.
  2. Given a disputed settlement, when recorded, then the entitlement is `DISPUTED` and the case is
     tracked.
  3. Given a settled entitlement, when a correction is approved, then a reversal and replacement are
     created.


### 3.5 Qatarisation

#### QPR-FR-022 — Capture a Qatarisation snapshot

- **Priority:** Must
- **Actors:** Qatarisation Officer, HRS Data Steward
- **Statement:** The module shall capture a dated Qatarisation snapshot for each establishment with
  the total countable workforce, the Qatari countable workforce, the plan target, the gap, and the
  basis for counting each worker.
- **Preconditions:** The establishment and worker classifications are active.
- **Trigger:** Quarterly filing, management review, or an establishment change.
- **Outcome:** A `QatarisationSnapshot` in `DRAFT` or `CALCULATED`.
- **Rules:** QPR-BR-026, QPR-BR-027
- **Acceptance criteria:**
  1. Given 200 countable workers and 40 Qataris, when captured, then the percentage is 20.00% and the
     gap uses the configured plan target.
  2. Given an excluded job category, when captured, then the worker is not counted and the exclusion
     reason is recorded.
  3. Given a snapshot for a prior date, when captured after the fact, then the historical
     classification is used, not the current one.

#### QPR-FR-023 — Calculate Qatarisation percentage and gap

- **Priority:** Must
- **Actors:** Qatarisation Officer
- **Statement:** The module shall calculate the Qatarisation percentage, the plan target, and the gap,
  round the percentage to two decimals, and classify the establishment against the configured
  category.
- **Preconditions:** The snapshot is `DRAFT`.
- **Trigger:** Calculation.
- **Outcome:** A `CALCULATED` snapshot with the percentage, target, gap, and category.
- **Rules:** QPR-BR-027, QPR-BR-028
- **Acceptance criteria:**
  1. Given 33 Qataris out of 200 workers, when calculated, then the percentage is 16.50%.
  2. Given a target of 20.00%, when calculated, then the gap is 3.50 percentage points.
  3. Given zero countable workers, when calculated, then the percentage is zero and the snapshot is
     flagged with QPR-E-016.

#### QPR-FR-024 — Project contribution or penalty

- **Priority:** Should
- **Actors:** Qatarisation Officer, Finance and Treasury Controller
- **Statement:** The module shall project the contribution or penalty associated with a Qatarisation
  gap using the effective-dated rules, and shall show the basis and the assumptions.
- **Preconditions:** The snapshot is `CALCULATED`.
- **Trigger:** Management review or filing preparation.
- **Outcome:** A projected amount linked to the snapshot.
- **Rules:** QPR-BR-028
- **Acceptance criteria:**
  1. Given a gap and a configured monthly contribution per missing worker, when projected, then the
     monthly and annual amounts are shown.
  2. Given a category with no contribution rule, when projected, then the amount is zero and the
     absence is recorded.
  3. Given a what-if target, when simulated, then the projection changes and the original snapshot is
     unchanged.

#### QPR-FR-025 — File or simulate a Qatarisation plan

- **Priority:** Must
- **Actors:** Qatarisation Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall record the establishment's Qatarisation plan, target, actions,
  deadlines, filing reference, and status, and shall support a simulation of the plan before filing.
- **Preconditions:** The snapshot is `REVIEWED`.
- **Trigger:** Plan submission or annual planning.
- **Outcome:** A filed plan or a simulation with evidence.
- **Rules:** QPR-BR-029
- **Acceptance criteria:**
  1. Given a reviewed snapshot, when the plan is filed, then the filing reference and evidence are
     recorded.
  2. Given a simulation, when run, then the projected percentage and gap are shown without changing
     the filed plan.
  3. Given a missed plan deadline, when monitored, then the module reports the overdue action.

### 3.6 Minimum Wage and Contracts

#### QPR-FR-026 — Validate the minimum wage

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer
- **Statement:** The module shall validate each covered worker's basic wage and the accommodation and
  food components against the effective-dated minimum-wage rule, including the case where the
  employer provides accommodation or food in kind.
- **Preconditions:** The worker is covered; the payroll extract contains the wage components.
- **Trigger:** Monthly payroll close or a minimum-wage change.
- **Outcome:** A minimum-wage validation result per worker.
- **Rules:** QPR-BR-030, QPR-BR-031
- **Acceptance criteria:**
  1. Given a basic wage of QAR 1,700 with no allowances, when validated, then the result is
     non-compliant with QPR-E-018.
  2. Given a basic wage of QAR 1,800 plus QAR 500 accommodation and QAR 300 food, when validated,
     then the result is compliant.
  3. Given accommodation provided in kind, when validated, then the in-kind component is recorded and
     not paid as cash.

#### QPR-FR-027 — Record a minimum-wage exception

- **Priority:** Should
- **Actors:** Qatar Payroll Compliance Officer, Legal and Regulatory Reviewer
- **Statement:** The module shall record an approved, time-bound minimum-wage exception where the law
  permits a different treatment, with the basis, the affected workers, the approval, and the expiry.
- **Preconditions:** A non-compliance or a permitted category exists.
- **Trigger:** Legal review or authority direction.
- **Outcome:** An exception record and an exception-aware validation.
- **Rules:** QPR-BR-031
- **Acceptance criteria:**
  1. Given a permitted exception, when approved, then the worker's validation is `EXCEPTION` and the
     basis is shown.
  2. Given an exception without an expiry, when saved, then the module rejects it with QPR-E-019.
  3. Given an expired exception, when validated, then the standard rule applies and the expiry is
     reported.

#### QPR-FR-028 — Track contract authentication

- **Priority:** Must
- **Actors:** HRS Data Steward, Qatar Payroll Compliance Officer
- **Statement:** The module shall track each covered worker's employment-contract authentication
  status, reference, date, expiry, and changes, and shall link the status to payroll eligibility.
- **Preconditions:** The worker is classified.
- **Trigger:** Hire, contract change, renewal, or authority response.
- **Outcome:** An authentication status with evidence and an eligibility flag.
- **Rules:** QPR-BR-032
- **Acceptance criteria:**
  1. Given a pending authentication, when payroll closes, then the worker is flagged and the payroll
     eligibility warning is recorded.
  2. Given an authenticated contract, when recorded, then the reference and date are linked.
  3. Given an expired authentication, when monitored, then the module reports the expiry and the
     required action.

### 3.7 Final Settlement and Reporting

#### QPR-FR-029 — Prepare a final settlement

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, Payroll Manager
- **Statement:** The module shall prepare a final-settlement statement with EOSB, leave payout, notice
  pay or shortfall, other earnings, permitted deductions, loans, and net settlement.
- **Preconditions:** The termination is recorded; EOSB and leave inputs are available.
- **Trigger:** Termination.
- **Outcome:** A `QatarFinalSettlement` in `DRAFT`.
- **Rules:** QPR-BR-033
- **Acceptance criteria:**
  1. Given EOSB, leave, and notice components, when prepared, then the net settlement equals the sum
     of earnings minus deductions.
  2. Given a deduction above the configured limit, when prepared, then the module rejects it with
     QPR-E-021.
  3. Given a dispute, when recorded, then the settlement remains `DRAFT` or `DISPUTED` and is not
     paid.

#### QPR-FR-030 — Approve and pay a final settlement

- **Priority:** Must
- **Actors:** Payroll Manager, Finance and Treasury Controller
- **Statement:** The module shall route a final settlement for approval, record the payment and its
  evidence, and close the settlement.
- **Preconditions:** The settlement is `DRAFT`.
- **Trigger:** Approval.
- **Outcome:** An `APPROVED`, `PAID`, or `CLOSED` settlement.
- **Rules:** QPR-BR-034
- **Acceptance criteria:**
  1. Given a settlement above the configured threshold, when approved, then a second approver is
     required.
  2. Given a payment, when recorded, then the payment reference and evidence are linked.
  3. Given a closed settlement, when a correction is approved, then a reversal and replacement are
     created.

#### QPR-FR-031 — Produce Qatar compliance reports

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer, Internal Auditor
- **Statement:** The module shall produce the reports in §8 with the stated grain, parameters, and
  reconciliation purpose, filtered by tenant and effective date.
- **Preconditions:** The underlying records exist.
- **Trigger:** Filing, management review, or audit.
- **Outcome:** A report with a version reference and reconciliation.
- **Rules:** QPR-BR-035
- **Acceptance criteria:**
  1. Given a GRSIA report, when generated, then the total reconciles to the filed contributions.
  2. Given a WPS report, when generated, then the obligations and shortfalls reconcile to the case
     register.
  3. Given a Qatarisation report, when generated, then the snapshot reconciles to the worker
     classifications.

#### QPR-FR-032 — Retain and reconstruct evidence

- **Priority:** Must
- **Actors:** Internal Auditor, Legal and Regulatory Reviewer
- **Statement:** The module shall retain every filing, payment, acceptance, rejection, settlement, and
  rule-pack record for the configured period and shall reconstruct the calculation as of a historical
  date.
- **Preconditions:** The records exist.
- **Trigger:** Audit, dispute, or authority inquiry.
- **Outcome:** A reconstruction with the original rule pack, inputs, and evidence.
- **Rules:** QPR-BR-036
- **Acceptance criteria:**
  1. Given a historical contribution, when reconstructed, then the rule-pack version and inputs are
     returned.
  2. Given a correction after the original date, when reconstructed, then the original result is
     preserved and the correction is separately evidenced.
  3. Given missing evidence, when reconstructed, then the gap is reported, not substituted.

### 3.8 Interfaces and Degraded Modes

#### QPR-FR-033 — Consume a committed payroll extract

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall consume a committed payroll extract containing the establishment,
  worker, wage components, deductions, net pay, currency, and bank details needed for GRSIA, WPS,
  EOSB, minimum wage, and final settlement.
- **Preconditions:** The payroll run is committed.
- **Trigger:** Monthly payroll close.
- **Outcome:** A validated extract with a control total and an acceptance record.
- **Rules:** QPR-BR-037
- **Acceptance criteria:**
  1. Given a committed payroll, when the extract is received, then the control total matches the
     payroll net payable.
  2. Given a missing required field, when validated, then the extract is rejected with QPR-E-024.
  3. Given a later correction to the payroll, when a new extract is received, then the prior extract
     is superseded and the prior evidence remains.

#### QPR-FR-034 — Hand off WPS content and payment evidence

- **Priority:** Must
- **Actors:** WPS Officer
- **Statement:** The module shall hand off the validated WPS content and payment instruction to the
  payment capability and shall record the execution, settlement, and reconciliation evidence returned.
- **Preconditions:** The WPS file is `VALIDATED`.
- **Trigger:** Submission.
- **Outcome:** A payment instruction and settlement evidence.
- **Rules:** QPR-BR-038
- **Acceptance criteria:**
  1. Given a validated file, when handed off, then the instruction total equals the control total.
  2. Given a bank rejection, when recorded, then the file is `REJECTED` and a remediation case is
     opened.
  3. Given settlement, when reconciled, then the paid amount and bank reference are linked.

#### QPR-FR-035 — Operate without PYR, HRS, or CSB

- **Priority:** Must
- **Actors:** Qatar Payroll Compliance Officer
- **Statement:** The module shall operate in a standalone mode using a payroll extract file, a manual
  worker classification register, a manual bank file, and manual filing evidence, with every manual
  step visible and audited.
- **Preconditions:** The optional peers are absent.
- **Trigger:** Standalone deployment or peer outage.
- **Outcome:** Calculations, files, and evidence with a degraded-mode marker.
- **Rules:** QPR-BR-039
- **Acceptance criteria:**
  1. Given no PYR, when a manual payroll extract is imported, then the calculations run and the
     degraded mode is shown.
  2. Given no CSB, when a WPS file is prepared, then a manual bank file is exported and the evidence is
     recorded.
  3. Given no HRS, when a worker is classified, then the manual register is used and the basis is
     recorded.

#### QPR-FR-036 — Publish compliance events

- **Priority:** Should
- **Actors:** Qatar Payroll Compliance Officer
- **Statement:** The module shall publish the business events in §7.4 for consumption by payroll,
  finance, audit, and partner systems, and shall consume the events in §7.5.
- **Preconditions:** The relevant state change occurs.
- **Trigger:** A filing, payment, settlement, or rule-pack activation.
- **Outcome:** An event with the business payload and idempotency key.
- **Rules:** QPR-BR-040
- **Acceptance criteria:**
  1. Given a filed GRSIA contribution, when the event is published, then it carries the month, total,
     and filing reference.
  2. Given a WPS shortfall, when the event is published, then it carries the obligation and
     shortfall.
  3. Given a duplicate event, when consumed, then the consumer can deduplicate by the idempotency key.


---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| QPR-BR-001 | An establishment is uniquely identified within the tenant and has an activity and size band. | Establishment | Save | QPR-E-001 |
| QPR-BR-002 | GRSIA, Ministry, and WPS identifiers are required before the corresponding filing. | Establishment | Filing | QPR-E-004 |
| QPR-BR-003 | A worker has exactly one active classification per date. | Classification | Save | QPR-E-002 |
| QPR-BR-004 | A classification records its basis and the effective window. | Classification | Save | QPR-E-003 |
| QPR-BR-005 | An exclusion or exemption is recorded with its rule reference and evidence. | Applicability | Determination | QPR-E-003 |
| QPR-BR-006 | One rule pack is active per domain and date. | Rule pack | Activation | QPR-E-005 |
| QPR-BR-007 | An active rule pack has an approved legal review and a source reference. | Rule pack | Activation | QPR-E-006 |
| QPR-BR-008 | A classification or applicability exception is approved and time-bound. | Exceptions | Approval | QPR-E-008 |
| QPR-BR-009 | A covered worker is registered with GRSIA before the first contribution is filed. | GRSIA | Filing | QPR-E-009 |
| QPR-BR-010 | GRSIA employee and employer amounts are calculated independently and rounded at the configured point. | GRSIA | Calculation | QPR-E-010 |
| QPR-BR-011 | GRSIA contributions use the effective contributory ceiling. | GRSIA | Calculation | QPR-E-011 |
| QPR-BR-012 | A joiner or leaver is prorated by covered days using the configured day basis. | GRSIA | Calculation | QPR-E-012 |
| QPR-BR-013 | A GRSIA filing records the reference, date, amount, and evidence. | GRSIA | Filing | QPR-E-013 |
| QPR-BR-014 | A GRSIA payment is reconciled to the filed amount; a difference remains open until resolved. | GRSIA | Reconciliation | QPR-E-014 |
| QPR-BR-015 | A filed or paid contribution is corrected by reversal and replacement, never by edit. | GRSIA | Correction | QPR-E-015 |
| QPR-BR-016 | WPS wages are due on the first day of the month after the wage month. | WPS | Obligation | QPR-E-016 |
| QPR-BR-017 | WPS payment is on time within the configured seven-day window. | WPS | Monitoring | QPR-E-017 |
| QPR-BR-018 | A WPS file's control total equals the sum of line net amounts and reconciles to payroll. | WPS | Validation | QPR-E-018 |
| QPR-BR-019 | A submitted WPS file records acceptance or rejection with evidence and is immutable after acceptance. | WPS | Submission | QPR-E-019 |
| QPR-BR-020 | A shortfall at window end opens a compliance case with an owner and a remediation plan. | WPS | Monitoring | QPR-E-020 |
| QPR-BR-021 | A WPS penalty is recorded with its basis and payment evidence. | WPS | Remediation | QPR-E-021 |
| QPR-BR-022 | EOSB accrues at 21 days of basic wage per year of service. | EOSB | Calculation | QPR-E-022 |
| QPR-BR-023 | EOSB service includes continuous service and is pro-rated for part years. | EOSB | Calculation | QPR-E-023 |
| QPR-BR-024 | EOSB settlement uses the last basic wage and applies the configured cap and permitted offsets. | EOSB | Settlement | QPR-E-024 |
| QPR-BR-025 | An EOSB settlement is approved and paid with evidence before it is closed. | EOSB | Settlement | QPR-E-025 |
| QPR-BR-026 | Qatarisation counts only countable workers under the configured rules. | Qatarisation | Snapshot | QPR-E-026 |
| QPR-BR-027 | A Qatarisation snapshot uses the classification effective on the as-of date. | Qatarisation | Snapshot | QPR-E-027 |
| QPR-BR-028 | The Qatarisation percentage is rounded to two decimals and the gap is target minus actual. | Qatarisation | Calculation | QPR-E-028 |
| QPR-BR-029 | The Qatarisation plan has a target, actions, deadlines, and filing evidence. | Qatarisation | Filing | QPR-E-029 |
| QPR-BR-030 | The minimum wage is validated against the basic wage and the accommodation and food components. | Minimum wage | Validation | QPR-E-030 |
| QPR-BR-031 | An in-kind benefit or a permitted exception is recorded with its basis and expiry. | Minimum wage | Validation | QPR-E-031 |
| QPR-BR-032 | A covered worker's contract authentication is tracked and linked to payroll eligibility. | Contracts | Monitoring | QPR-E-032 |
| QPR-BR-033 | The final settlement equals earnings minus permitted deductions and is stated in QAR. | Settlement | Calculation | QPR-E-033 |
| QPR-BR-034 | A final settlement above the configured threshold requires a second approver. | Settlement | Approval | QPR-E-034 |
| QPR-BR-035 | Every report reconciles to its underlying records and shows the as-of date and rule-pack version. | Reporting | Report | QPR-E-035 |
| QPR-BR-036 | Filing, payment, settlement, and rule-pack evidence is retained and reconstructable. | Evidence | Retention | QPR-E-036 |
| QPR-BR-037 | A payroll extract is committed, controlled, and superseded by a later extract, never edited. | Interface | Extract | QPR-E-037 |
| QPR-BR-038 | The WPS handoff total equals the validated file total and settlement is reconciled. | Interface | Handoff | QPR-E-038 |
| QPR-BR-039 | A degraded mode is visible on every result and evidence record. | Degraded mode | All | QPR-E-039 |
| QPR-BR-040 | Compliance events are idempotent and carry the business key. | Events | Publish | QPR-E-040 |

### 4.2 Calculation Rules

#### QPR-CALC-001 — GRSIA contribution

**Formula:**

```text
capped_wage = min(pensionable_wage, contributory_ceiling)
employee_amount = round(capped_wage * employee_rate, currency_scale)
employer_amount = round(capped_wage * employer_rate, currency_scale)
total_amount = employee_amount + employer_amount
```

**Rounding:** Half-up to the currency scale (QAR 2 decimals) at the amount level; the rate retains
six decimals.

**Example:** Pensionable wage QAR 20,000.00; employee 7%; employer 14%; ceiling QAR 100,000.00.
Employee = 1,400.00; employer = 2,800.00; total = 4,200.00.

**Edge cases:** A wage above the ceiling uses the capped wage and records the excess. A zero wage
produces zero contributions and a warning. A rate change mid-month is applied by contribution month,
not by payroll period, unless the rule pack says otherwise.

#### QPR-CALC-002 — Joiner or leaver proration

**Formula:**

```text
covered_days = days in month where the worker is covered
month_days = configured day basis (30 or actual calendar days)
prorated_wage = pensionable_wage * covered_days / month_days
```

**Rounding:** The prorated wage is rounded to the currency scale before the contribution is
calculated.

**Example:** Joiner on day 16 of a 30-day month: covered_days = 15; prorated wage = 20,000 * 15/30 =
10,000.00.

**Edge cases:** A leaver on the last day uses the full month. Unpaid leave excluded by the rule pack
reduces covered days. A rehire in the same month is treated as separate service segments unless the
rule pack says continuity applies.

#### QPR-CALC-003 — WPS shortfall

**Formula:**

```text
shortfall = max(0, payable_wages - paid_on_time - paid_late)
on_time = paid_on_time >= payable_wages * (1 - tolerance)
```

**Rounding:** Currency scale.

**Example:** Payable QAR 500,000.00; paid on time QAR 450,000.00; paid late QAR 0.00; shortfall QAR
50,000.00.

**Edge cases:** A payment after the window is late, not on time. A bank rejection is not a payment.
A partial payment within tolerance may be treated as compliant only if the rule pack allows it;
otherwise the shortfall remains.

#### QPR-CALC-004 — EOSB accrual

**Formula:**

```text
accrued_days = 21 * service_years
basic_daily = last_basic_wage / configured_month_days
accrued_amount = round(basic_daily * accrued_days, currency_scale)
```

**Rounding:** Accrued days to six decimals; amount to currency scale.

**Example:** Last basic wage QAR 10,000.00; 5 years; month days 30. Basic daily = 333.333333; accrued
days = 105; accrued amount = 35,000.00.

**Edge cases:** A part-year uses `service_days / 365` years. A basic-wage change applies from its
effective date; prior accrual is not rewritten. A cap applies at settlement, not at accrual, unless the
rule pack says otherwise.

#### QPR-CALC-005 — EOSB settlement

**Formula:**

```text
uncapped = accrued_amount
capped = min(uncapped, cap_amount) if cap_amount is not null else uncapped
settlement = max(0, capped - permitted_offsets)
```

**Rounding:** Currency scale.

**Example:** Accrued QAR 35,000.00; cap QAR 30,000.00; offsets QAR 2,000.00; settlement QAR
28,000.00.

**Edge cases:** A termination before the qualifying period yields zero. An offset without evidence is
rejected. A dispute holds the settlement.

#### QPR-CALC-006 — Qatarisation percentage and gap

**Formula:**

```text
percentage = round(qatari_countable / total_countable * 100, 2)
gap = round(plan_target - percentage, 2)
```

**Rounding:** Half-up to two decimals.

**Example:** 40 Qataris out of 200 countable = 20.00%; target 22.00%; gap 2.00 percentage points.

**Edge cases:** Zero countable workers yields zero and QPR-E-026. A worker who is countable for part
of the period is counted on the snapshot date, not pro-rated, unless the rule pack says otherwise.

#### QPR-CALC-007 — Minimum wage compliance

**Formula:**

```text
cash_components = basic_wage + accommodation_allowance + food_allowance
required_cash = minimum_basic + (accommodation_provided ? 0 : minimum_accommodation)
                              + (food_provided ? 0 : minimum_food)
compliant = basic_wage >= minimum_basic
            and cash_components >= required_cash
```

**Rounding:** Currency scale.

**Example:** Basic QAR 1,800.00; accommodation QAR 500.00; food QAR 300.00; both provided in cash:
compliant. If accommodation is provided in kind and the employer pays only QAR 1,800.00 basic plus QAR
300.00 food, the cash components are QAR 2,100.00 and the required cash is QAR 2,100.00, so compliant.

**Edge cases:** A salary package that labels allowances as basic does not change the statutory
components. A permitted exception is recorded with its basis and expiry.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| QPR-VR-001 | Establishment name, activity, and size band are present. | QPR-E-001 |
| QPR-VR-002 | Only one active worker classification exists for an employee and date. | QPR-E-002 |
| QPR-VR-003 | Classification basis is non-empty. | QPR-E-003 |
| QPR-VR-004 | WPS bank account is active before submission. | QPR-E-004 |
| QPR-VR-005 | One active rule pack per domain and date. | QPR-E-005 |
| QPR-VR-006 | Rule pack legal review is approved before activation. | QPR-E-006 |
| QPR-VR-007 | Exception has an approver and an end date. | QPR-E-008 |
| QPR-VR-008 | GRSIA contribution month is the first day of the month. | QPR-E-010 |
| QPR-VR-009 | WPS control total equals the sum of line net amounts. | QPR-E-018 |
| QPR-VR-010 | No duplicate employee line in a WPS file. | QPR-E-018 |
| QPR-VR-011 | Final settlement net equals earnings minus deductions. | QPR-E-033 |
| QPR-VR-012 | Evidence hash is 64 hexadecimal characters. | QPR-E-036 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| QPR-E-001 | Duplicate or incomplete establishment. | A duplicate name or missing activity/size. | Complete the establishment and use a unique identity. |
| QPR-E-002 | Overlapping worker classification. | A second active classification for the same employee and date. | End the prior classification the day before. |
| QPR-E-003 | Missing classification or applicability basis. | No basis or rule reference. | Record the basis and the source. |
| QPR-E-004 | Missing WPS bank account or establishment identifier. | A filing or WPS file is attempted without the required identifier. | Register the identifier or bank account. |
| QPR-E-005 | Duplicate active rule pack. | Two packs are active for the same domain and date. | End the prior pack and activate the successor. |
| QPR-E-006 | Rule pack not legally approved. | Activation without an approved legal review. | Obtain the review and re-activate. |
| QPR-E-007 | Rule pack gap or overlap. | A date has no pack or two packs. | Create a successor or correct the windows. |
| QPR-E-008 | Exception without approval or end date. | An exception is saved incomplete. | Add the approver and the end date. |
| QPR-E-009 | GRSIA worker not registered. | A contribution is filed for an unregistered worker. | Register the worker first. |
| QPR-E-010 | Invalid GRSIA contribution. | Missing wage, invalid rate, or invalid month. | Correct the input or rule pack. |
| QPR-E-011 | Contributory ceiling invalid. | The ceiling is missing, negative, or inconsistent. | Correct the rule pack. |
| QPR-E-012 | Proration basis invalid. | Missing service dates or day basis. | Complete the service data or configure the basis. |
| QPR-E-013 | GRSIA filing evidence missing. | A filing is recorded without a reference or date. | Record the reference and evidence. |
| QPR-E-014 | GRSIA reconciliation mismatch. | Paid amount differs from filed amount. | Investigate and correct; keep the case open until resolved. |
| QPR-E-015 | Immutable contribution edit. | An edit is attempted on a filed or paid record. | Reverse and replace. |
| QPR-E-016 | WPS obligation invalid. | Missing wage month, due date, or eligible population. | Complete the obligation. |
| QPR-E-017 | WPS file outside the window. | Submission after the configured window without an override. | Record the late reason and the compliance case. |
| QPR-E-018 | WPS control total or line validation failure. | Total mismatch, duplicate line, or missing bank detail. | Correct the file and revalidate. |
| QPR-E-019 | WPS submission rejected. | Authority or bank rejection. | Record the reason, correct, and resubmit. |
| QPR-E-020 | WPS shortfall unresolved. | Window ends with a shortfall and no case. | Open a case and assign an owner. |
| QPR-E-021 | WPS penalty evidence missing. | A penalty is recorded without basis or payment evidence. | Record the basis and evidence. |
| QPR-E-022 | Invalid EOSB accrual. | Missing service or basic wage, or invalid rate. | Complete the inputs or correct the pack. |
| QPR-E-023 | Invalid EOSB service period. | Service end before start or overlapping periods. | Correct the service dates. |
| QPR-E-024 | Invalid EOSB settlement. | Cap, offset, or wage basis invalid. | Correct the settlement inputs. |
| QPR-E-025 | EOSB settlement not approved or paid. | Closure attempted without approval or payment. | Complete the approval and payment. |
| QPR-E-026 | Qatarisation denominator is zero. | No countable workers. | Correct the snapshot or record the reason. |
| QPR-E-027 | Qatarisation snapshot stale or overlapping. | The snapshot uses a later classification or overlaps another. | Re-capture using the as-of classification. |
| QPR-E-028 | Invalid Qatarisation percentage. | Non-numeric or out-of-range result. | Correct the counts or target. |
| QPR-E-029 | Qatarisation plan incomplete. | Missing target, action, deadline, or filing evidence. | Complete the plan. |
| QPR-E-030 | Minimum wage non-compliance. | Basic wage or cash components below the floor. | Adjust the package or record a permitted exception. |
| QPR-E-031 | Invalid minimum-wage exception. | Missing basis, approval, or expiry. | Complete the exception. |
| QPR-E-032 | Contract authentication missing or expired. | The worker is covered and the status is not authenticated. | Authenticate the contract or record the exception. |
| QPR-E-033 | Invalid final settlement. | Net does not equal earnings minus deductions. | Recalculate and correct. |
| QPR-E-034 | Final settlement approval missing. | Payment or closure without the required approver. | Route to the approver. |
| QPR-E-035 | Report reconciliation failure. | Report total differs from the source records. | Investigate and correct; do not publish the report as final. |
| QPR-E-036 | Evidence missing or corrupt. | A filing, payment, or reconstruction lacks evidence. | Restore the evidence; do not substitute. |
| QPR-E-037 | Payroll extract invalid. | Missing field or control total mismatch. | Correct the extract and resubmit. |
| QPR-E-038 | WPS handoff mismatch. | Instruction total differs from the validated file. | Correct the instruction and reconcile. |
| QPR-E-039 | Degraded mode not disclosed. | A manual step is used without a marker. | Record the degraded mode on the result. |
| QPR-E-040 | Duplicate or invalid event. | The business key is missing or repeated. | Use the idempotency key and the correct payload. |

---

## 5. Algorithms

### 5.1 QPR-ALG-001 — Calculate GRSIA contributions

**Inputs:** Establishment, contribution month, covered workers, payroll extract, active GRSIA pack.

**Outputs:** Contribution records with employee, employer, total, capped wage, and evidence.

**Preconditions:** Workers are registered; the pack is active.

**Postconditions:** Every covered worker has one contribution or an explicit exclusion.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR GRSIA ON contribution_month
     IF pack = null THEN RAISE QPR-E-007
  2. FOR EACH worker IN covered_population(establishment, contribution_month):
       IF worker.grsia_covered = false THEN CONTINUE
       LET wage := pensionable_wage(worker, payroll_extract)
       LET capped := MIN(wage, pack.contributory_ceiling)
       LET employee := ROUND(capped * pack.employee_rate, 2)
       LET employer := ROUND(capped * pack.employer_rate, 2)
       IF worker.joined_in_month OR worker.left_in_month THEN
         LET prorated := ROUND(capped * covered_days(worker, month) / pack.month_days, 2)
         SET employee := ROUND(prorated * pack.employee_rate, 2)
         SET employer := ROUND(prorated * pack.employer_rate, 2)
       CREATE contribution(worker, capped, employee, employer, pack)
  3. RETURN contributions
```

**Errors:** QPR-E-007, QPR-E-009, QPR-E-010, QPR-E-011, QPR-E-012.

**Example:** 20,000 wage, 7%/14%, ceiling 100,000 → 1,400.00 + 2,800.00 = 4,200.00.

### 5.2 QPR-ALG-002 — Assemble and validate a WPS file

**Inputs:** WPS obligation, payroll extract, bank accounts, tolerance.

**Outputs:** Validated file or error list.

**Preconditions:** The obligation is open; the eligible population is frozen.

**Postconditions:** The file total reconciles to payroll and to the bank instruction.

```text
STEPS:
  1. LET lines := eligible workers FOR obligation
  2. FOR EACH worker IN lines:
       IF bank_account(worker) = null THEN ADD error(QPR-E-018, worker)
       LET net := payroll_net(worker, obligation.wage_month)
       ADD line(worker, net, bank_account)
  3. LET control := SUM(line.net)
  4. IF control <> obligation.payable_wages THEN ADD error(QPR-E-018)
  5. IF payroll_total <> control THEN ADD error(QPR-E-018)
  6. IF errors NOT EMPTY THEN RETURN errors
  7. RETURN validated_file(control, lines)
```

**Errors:** QPR-E-018, QPR-E-019.

**Example:** 100 workers, control 500,000.00, payroll net 500,000.00 → validated.

### 5.3 QPR-ALG-003 — Calculate EOSB

**Inputs:** Worker, service start/end, last basic wage, active EOSB pack.

**Outputs:** Accrued days, accrued amount, settlement amount, cap and offsets.

**Preconditions:** The worker is EOSB-covered.

**Postconditions:** The settlement cites the pack and the service evidence.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR EOSB ON termination_date
  2. LET years := service_days / 365
  3. LET accrued_days := pack.annual_days * years
  4. LET daily := last_basic_wage / pack.month_days
  5. LET accrued := ROUND(daily * accrued_days, 2)
  6. LET capped := accrued
     IF pack.cap_amount IS NOT NULL THEN SET capped := MIN(accrued, pack.cap_amount)
  7. LET offsets := SUM(permitted_offsets WITH evidence)
  8. LET settlement := MAX(0, capped - offsets)
  9. RETURN {accrued_days, accrued, capped, offsets, settlement}
```

**Errors:** QPR-E-022, QPR-E-023, QPR-E-024.

**Example:** 10,000 basic, 5 years, 21 days/year, 30-day month → 105 days, 35,000.00; cap 30,000 →
30,000; offsets 2,000 → 28,000.

### 5.4 QPR-ALG-004 — Compute Qatarisation

**Inputs:** Establishment, as-of date, countable rules, plan target.

**Outputs:** Counts, percentage, gap, category, projection.

**Preconditions:** Classifications are effective on the as-of date.

**Postconditions:** The snapshot cites the classification versions.

```text
STEPS:
  1. LET workers := CLASSIFICATIONS effective ON as_of_date FOR establishment
  2. LET total := COUNT(workers WHERE countable = true)
  3. LET qatari := COUNT(workers WHERE countable = true AND nationality = QATARI)
  4. IF total = 0 THEN RAISE QPR-E-026
  5. LET percentage := ROUND(qatari / total * 100, 2)
  6. LET gap := ROUND(plan_target - percentage, 2)
  7. LET category := category_for(establishment.activity, establishment.size_band, percentage)
  8. LET projection := project_contribution(gap, category, active_pack)
  9. RETURN {total, qatari, percentage, gap, category, projection}
```

**Errors:** QPR-E-026, QPR-E-027, QPR-E-028.

**Example:** 40/200 = 20.00%; target 22.00%; gap 2.00 points.

### 5.5 QPR-ALG-005 — Validate minimum wage

**Inputs:** Worker, payroll components, active minimum-wage pack.

**Outputs:** Compliance result with the component breakdown.

**Preconditions:** The worker is covered.

**Postconditions:** Every non-compliance is linked to an exception or a remediation.

```text
STEPS:
  1. LET pack := ACTIVE pack FOR MINIMUM_WAGE ON wage_month
  2. LET basic := payroll_basic(worker)
  3. LET accommodation := payroll_allowance(worker, ACCOMMODATION)
  4. LET food := payroll_allowance(worker, FOOD)
  5. LET required := pack.minimum_basic
       + IF accommodation_provided_in_kind THEN 0 ELSE pack.minimum_accommodation
       + IF food_provided_in_kind THEN 0 ELSE pack.minimum_food
  6. LET actual := basic + accommodation + food
  7. IF basic < pack.minimum_basic OR actual < required THEN
       IF approved_exception(worker) THEN RETURN EXCEPTION
       ELSE RAISE QPR-E-030
  8. RETURN COMPLIANT
```

**Errors:** QPR-E-030, QPR-E-031.

**Example:** 1,800 + 500 + 300 = 2,600 → compliant.

### 5.6 QPR-ALG-006 — Prepare a final settlement

**Inputs:** Worker, termination, EOSB, leave payout, notice, other earnings, deductions.

**Outputs:** Settlement statement and net amount.

**Preconditions:** The termination is recorded; EOSB is calculated.

**Postconditions:** The net equals earnings minus deductions; approval is required.

```text
STEPS:
  1. LET eosb := EOSB settlement FOR worker
  2. LET leave := leave_payout(worker)
  3. LET notice := notice_pay_or_shortfall(worker)
  4. LET other := other_earnings(worker)
  5. LET deductions := permitted_deductions(worker) + loans(worker)
  6. LET net := eosb + leave + notice + other - deductions
  7. IF net < 0 THEN RAISE QPR-E-033
  8. RETURN {eosb, leave, notice, other, deductions, net}
```

**Errors:** QPR-E-033, QPR-E-034.

**Example:** 35,000 + 5,000 + 10,000 + 0 − 2,000 = 48,000.

### 5.7 QPR-ALG-007 — Reconcile GRSIA

**Inputs:** Filed contributions, paid amounts, authority statement.

**Outputs:** Reconciliation result and correction proposals.

**Preconditions:** A filing and a payment exist.

**Postconditions:** The month is reconciled or a difference case is open.

```text
STEPS:
  1. LET filed := SUM(contributions.status IN (FILED, PAID) FOR month)
  2. LET paid := SUM(payments FOR month)
  3. LET statement := authority_statement(month)
  4. IF filed = paid AND paid = statement THEN RETURN RECONCILED
  5. LET difference := statement - filed
  6. FOR EACH worker IN affected_workers(difference):
       ADD correction_proposal(worker, difference)
  7. RETURN {status: OPEN, difference, proposals}
```

**Errors:** QPR-E-014, QPR-E-015.

**Example:** Filed 420,000; paid 420,000; statement 419,900 → difference −100, one worker corrected.


---

## 6. End-to-End Processes

### 6.1 QPR-PROC-001 — Monthly compliance cycle

**Purpose:** Produce the monthly GRSIA, WPS, EOSB, minimum-wage, and Qatarisation results from a
committed payroll.

**Actors:** Payroll Manager, Qatar Payroll Compliance Officer, WPS Officer, GRSIA Administrator.

**Trigger:** Monthly payroll close.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Payroll Manager | Commit the payroll and release the extract. | QPR-FR-033 | Payroll extract |
| 2 | Qatar Payroll Compliance Officer | Confirm worker classifications and applicability. | QPR-FR-002, QPR-FR-003 | Applicability |
| 3 | GRSIA Administrator | Calculate contributions and file. | QPR-FR-007, QPR-FR-010 | GRSIA filing |
| 4 | WPS Officer | Assemble, validate, and submit the WPS file. | QPR-FR-013 to QPR-FR-015 | WPS submission |
| 5 | Qatar Payroll Compliance Officer | Validate minimum wage and accrue EOSB. | QPR-FR-026, QPR-FR-018 | Validation and accrual |
| 6 | Qatarisation Officer | Refresh the snapshot and plan. | QPR-FR-022 | Snapshot |
| 7 | Internal Auditor | Sample results and evidence. | QPR-FR-032 | Audit evidence |

**Outputs:** GRSIA filing, WPS submission, minimum-wage result, EOSB accrual, Qatarisation snapshot.

**Exceptions:** A missing payroll extract blocks the cycle; a WPS shortfall opens a case and does not
stop the GRSIA filing.

### 6.2 QPR-PROC-002 — Joiner or leaver

**Purpose:** Register, classify, prorate, and settle a worker correctly.

**Actors:** HRS Data Steward, GRSIA Administrator, Qatar Payroll Compliance Officer.

**Trigger:** Hire or termination.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | HRS Data Steward | Supply the employee, contract, nationality, and service data. | QPR-FR-002 | Profile draft |
| 2 | Qatar Payroll Compliance Officer | Classify and determine applicability. | QPR-FR-003 | Classification |
| 3 | GRSIA Administrator | Register or deregister with GRSIA. | QPR-FR-006 | Registration |
| 4 | Qatar Payroll Compliance Officer | Prorate the first or last contribution. | QPR-FR-009 | Prorated contribution |
| 5 | Qatar Payroll Compliance Officer | Calculate EOSB and prepare the settlement on exit. | QPR-FR-019, QPR-FR-029 | Settlement |
| 6 | Payroll Manager | Approve and pay the settlement. | QPR-FR-030 | Paid settlement |

**Outputs:** Classification, registration, prorated contribution, settlement.

**Exceptions:** A missing contract authentication flags the worker but does not stop payroll unless
the configured blocking rule applies.

### 6.3 QPR-PROC-003 — WPS shortfall

**Purpose:** Detect, remediate, and evidence a WPS shortfall.

**Actors:** WPS Officer, Qatar Payroll Compliance Officer, Finance and Treasury Controller.

**Trigger:** Window ends with a shortfall.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | WPS Officer | Confirm the shortfall and affected workers. | QPR-FR-016 | Shortfall record |
| 2 | Qatar Payroll Compliance Officer | Prepare the remediation plan and authority communication. | QPR-FR-017 | Plan |
| 3 | Finance and Treasury Controller | Fund and execute the shortfall payment. | QPR-FR-017 | Payment |
| 4 | WPS Officer | Record the payment, penalty, and acknowledgement. | QPR-FR-017 | Evidence |
| 5 | Internal Auditor | Verify closure. | QPR-FR-031 | Audit evidence |

**Outputs:** Remediation plan, payment, penalty evidence, closed case.

**Exceptions:** An unresolved shortfall remains open and is escalated; it is never written off without
approval.

### 6.4 QPR-PROC-004 — EOSB settlement

**Purpose:** Calculate, approve, pay, and evidence EOSB on termination.

**Actors:** Qatar Payroll Compliance Officer, Payroll Manager, Finance and Treasury Controller.

**Trigger:** Termination.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Qatar Payroll Compliance Officer | Confirm service, last basic wage, and eligibility. | QPR-FR-019 | EOSB calculation |
| 2 | Qatar Payroll Compliance Officer | Apply cap and permitted offsets. | QPR-FR-020 | Net EOSB |
| 3 | Payroll Manager | Prepare the final settlement. | QPR-FR-029 | Settlement |
| 4 | Approver | Approve above the threshold. | QPR-FR-030 | Approval |
| 5 | Finance and Treasury Controller | Pay and record evidence. | QPR-FR-030 | Payment |
| 6 | Internal Auditor | Sample the calculation and evidence. | QPR-FR-032 | Audit evidence |

**Outputs:** EOSB statement, final settlement, payment evidence.

**Exceptions:** A dispute holds payment and routes the case to legal review.

### 6.5 QPR-PROC-005 — Qatarisation filing

**Purpose:** Measure, review, plan, and file the establishment's Qatarisation position.

**Actors:** Qatarisation Officer, HRS Data Steward, Legal and Regulatory Reviewer.

**Trigger:** Quarterly or annual filing.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | HRS Data Steward | Confirm countable workforce and job categories. | QPR-FR-022 | Counts |
| 2 | Qatarisation Officer | Calculate percentage, gap, and projection. | QPR-FR-023, QPR-FR-024 | Snapshot |
| 3 | Legal and Regulatory Reviewer | Confirm the plan target and actions. | QPR-FR-025 | Reviewed plan |
| 4 | Qatarisation Officer | File and record evidence. | QPR-FR-025 | Filing |
| 5 | Internal Auditor | Verify the snapshot reconciles to classifications. | QPR-FR-031 | Audit evidence |

**Outputs:** Snapshot, plan, filing evidence.

**Exceptions:** A zero denominator or stale snapshot blocks filing with QPR-E-026/QPR-E-027.

### 6.6 QPR-PROC-006 — Rule-pack change

**Purpose:** Introduce a Qatari rate, ceiling, deadline, or wage-floor change safely.

**Actors:** Qatar Payroll Compliance Officer, Legal and Regulatory Reviewer, Internal Auditor.

**Trigger:** A published Qatari change.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Qatar Payroll Compliance Officer | Register the change and source. | QPR-FR-004 | Change record |
| 2 | Legal and Regulatory Reviewer | Confirm the interpretation and effective date. | QPR-BR-007 | Legal review |
| 3 | Qatar Payroll Compliance Officer | Create the successor pack and impact analysis. | QPR-FR-004 | Draft pack |
| 4 | Payroll Manager | Approve and activate. | QPR-BR-006 | Active pack |
| 5 | Internal Auditor | Verify the first affected period. | QPR-FR-032 | Audit evidence |

**Outputs:** Active rule pack, impact analysis, first-period evidence.

**Exceptions:** A retroactive change requires a restatement plan and preserves the original results.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: Payroll (PYR), represented by the local view in §2.2 and the contract in
§7.2. Optional peers: HRS, CSB, GNL, GED, and JUR. Their contracts are defined locally in §7.2 and §7.3;
their degraded modes are in §7.7. Every external entity used normatively has a local view in §2.2.
Every event, status, error, and convention used normatively is defined in this file.

QPR owns the establishment and worker classification, GRSIA contributions, WPS obligations and files,
EOSB entitlements, Qatarisation snapshots, rule packs, final settlements, and Qatar filing evidence.
It does not own employee master data, payroll results, bank accounts, documents, or journals.

| Data | Owner | QPR access | QPR write behavior |
|---|---|---|---|
| Establishment, classification, GRSIA, WPS, EOSB, Qatarisation, rule pack, settlement, filing evidence | QPR | Read and write | QPR is the sole writer. |
| Employee identity, contract, service, termination | HRS | Read-only view | Never written by QPR. |
| Payroll results and pay elements | PYR | Read-only extract | Never written by QPR. |
| Bank account and payment execution | CSB | Read-only view and instruction | Never written by QPR. |
| Employee documents and work eligibility | GED | Read-only view | Never written by QPR. |
| Jurisdiction and rule-pack context | JUR | Read-only view | Never written by QPR. |
| Journals, balances, periods | GNL | None | QPR posts nothing; §7.6. |

### 7.2 Required Inbound Interfaces

#### EXT-QPR-PYR-01 — Consume a committed payroll extract (v1.0.0)

- **Direction:** Inbound request/response (PYR → QPR).
- **Dependency:** Required.
- **Owner:** Payroll (PYR).
- **Consumer:** QPR.
- **Purpose:** Supply the committed payroll lines needed for GRSIA, WPS, EOSB, minimum wage, and final
  settlement.
- **Trigger:** Payroll close.
- **Request:**

```json
{
  "request_id": "string(64)",
  "legal_entity_id": "uuid",
  "establishment_id": "uuid",
  "wage_month": "2026-11-01",
  "currency": "QAR",
  "employees": [
    {"employee_id": "uuid", "basic_wage": "1800.00", "accommodation": "500.00",
     "food": "300.00", "other_allowances": "0.00", "deductions": "0.00",
     "net_pay": "2600.00", "bank_account_id": "uuid"}
  ],
  "control_total": "2600.00"
}
```

- **Response:** `{"status": "Accepted", "extract_id": "uuid", "control_total": "2600.00"}`
- **Success result:** The extract is accepted and reconciles to the payroll control total.
- **Business errors:** QPR-E-037 invalid extract; QPR-E-024 missing field.
- **Idempotency:** The key is `request_id` and `wage_month`; a replay returns the same extract. A
  correction creates a new extract version and supersedes the prior one.
- **Timing:** After payroll commit, before the compliance cycle.
- **Standalone stub:** A payroll extract file with the same fields and a control total.
- **Data ownership:** PYR owns the payroll result; QPR stores the extract and its evidence.
- **Conformance scenario:** A 100-line extract with control total 260,000.00 is accepted; a missing
  bank account on one line is rejected with QPR-E-037.

### 7.3 Provided Outbound Interfaces

#### EXT-QPR-CSB-01 — Hand off WPS content and payment instruction (v1.0.0)

- **Direction:** Outbound request (QPR → CSB).
- **Dependency:** Optional; a manual bank file is the fallback.
- **Owner:** QPR.
- **Consumer:** CSB.
- **Purpose:** Execute the WPS payment and return settlement, rejection, and reference evidence.
- **Trigger:** Validated WPS file.
- **Request:** `{"wps_file_id": "uuid", "control_total": "500000.00", "currency": "QAR", "lines": []}`
- **Response:** `{"status": "Settled", "bank_reference": "string(80)", "settled_amount": "500000.00"}`
- **Success result:** The payment is settled and reconciled to the file.
- **Business errors:** QPR-E-038 handoff mismatch; QPR-E-019 rejection.
- **Idempotency:** The key is `wps_file_id`; a replay returns the same settlement.
- **Timing:** After validation and before the WPS window closes.
- **Standalone stub:** A manual bank file and a settlement log with the same fields.
- **Data ownership:** CSB owns the payment execution; QPR records the evidence.
- **Conformance scenario:** A 500,000.00 file settles with a bank reference and the paid amount matches.

#### EXT-QPR-GRSIA-01 — File and pay GRSIA contributions (v1.0.0)

- **Direction:** Outbound request/response (QPR ↔ GRSIA).
- **Dependency:** Required external.
- **Owner:** GRSIA.
- **Consumer:** QPR.
- **Purpose:** Submit the contribution schedule, record the reference, and exchange payment and
  reconciliation evidence.
- **Trigger:** Monthly filing.
- **Request:** `{"establishment_id": "uuid", "month": "2026-11-01", "total": "4200.00", "lines": []}`
- **Response:** `{"status": "Accepted", "reference": "string(80)", "accepted_total": "4200.00"}`
- **Success result:** The filing is accepted and the reference stored.
- **Business errors:** QPR-E-009, QPR-E-013, QPR-E-014.
- **Idempotency:** The key is establishment and month; a replay returns the same reference.
- **Timing:** Before the GRSIA due date.
- **Standalone stub:** A manual filing export and a reference log.
- **Data ownership:** GRSIA owns the acceptance; QPR stores the evidence.
- **Conformance scenario:** A 4,200.00 filing is accepted; a 4,100.00 payment leaves a reconciliation
  case open.

#### EXT-QPR-WPS-01 — Submit a WPS file (v1.0.0)

- **Direction:** Outbound request/response (QPR ↔ WPS/Ministry of Labour).
- **Dependency:** Required external.
- **Owner:** WPS/Ministry of Labour.
- **Consumer:** QPR.
- **Purpose:** Submit the validated WPS file and record acceptance or rejection.
- **Trigger:** Validated file.
- **Request:** `{"establishment_id": "uuid", "wage_month": "2026-11-01", "control_total": "500000.00", "lines": []}`
- **Response:** `{"status": "Accepted", "reference": "string(80)", "rejected_lines": []}`
- **Success result:** The file is accepted and immutable.
- **Business errors:** QPR-E-018, QPR-E-019.
- **Idempotency:** The key is establishment, month, and file version; a replay returns the same result.
- **Timing:** Within the seven-day window.
- **Standalone stub:** A manual file export and an acceptance log.
- **Data ownership:** WPS owns the acceptance; QPR stores the evidence.
- **Conformance scenario:** A 500,000.00 file is accepted; a duplicate line is rejected with
  QPR-E-018.

### 7.4 Published Events

| Event | Trigger | Payload | Consumers |
|---|---|---|---|
| `evt.qpr.grsia.filed` | GRSIA schedule accepted. | tenant, establishment, month, total, reference | GNL, audit |
| `evt.qpr.wps.shortfall` | WPS window ends with a shortfall. | tenant, establishment, month, shortfall | Finance, audit |
| `evt.qpr.eosb.settled` | EOSB settlement paid. | tenant, worker, amount, date | PYR, GNL, audit |
| `evt.qpr.qatarisation.filed` | Qatarisation snapshot filed. | tenant, establishment, percentage, target, gap | HRS, management |
| `evt.qpr.rulepack.activated` | A Qatar rule pack is activated. | domain, version, effective date, source | PYR, audit |

### 7.5 Consumed Events

| Event | Source | Reaction |
|---|---|---|
| `evt.pyr.payroll.committed` | PYR | Start the compliance cycle and request the extract. |
| `evt.hrs.employee.changed` | HRS | Reclassify the worker if nationality, contract, or service changed. |
| `evt.csb.payment.settled` | CSB | Reconcile the WPS or GRSIA payment. |
| `evt.ged.document.expired` | GED | Flag the worker's payroll eligibility and contract status. |
| `evt.jur.pack.published` | JUR | Check whether a new Qatar rule pack is available. |

### 7.6 General Ledger Posting Contract

**QPR posts no journal entries.** It owns no ledger account, posting template, or accounting period.
Payroll (PYR) posts payroll expense and liabilities; QPR supplies statutory amounts, file references,
and evidence. A GRSIA or WPS payment is executed by CSB or the bank; QPR records the evidence. A
settlement payment is posted by PYR or the payment-owning module. If a consumer asks QPR for a journal,
the answer is always "not owned."

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| PYR | Manual payroll extract file and control total. | Extract and evidence. | Allowed for a single establishment; visibly flagged. |
| HRS | Manual worker classification register. | Classification and basis. | Allowed; classification is reviewed manually. |
| CSB | Manual bank file and settlement log. | File, reference, and settlement evidence. | Allowed; reconciliation is manual. |
| GNL | No posting; PYR or finance posts externally. | Statutory amounts and evidence. | Allowed; accounting is outside QPR. |
| GED | Manual document-validity check. | Document status and evidence. | Allowed; eligibility is advisory. |
| JUR | Manual Qatar rule pack. | Pack and source. | Allowed; pack is approved manually. |

A degraded mode is visible on every result and evidence record. QPR never presents a manual extract or
a fixture as a committed payroll.

### 7.8 Contract Test Scenarios

1. **Monthly cycle:** 100 workers, 20,000.00 average wage, GRSIA total reconciles, WPS file accepted,
   minimum-wage validation passes.
2. **Ceiling:** A 120,000.00 wage is capped at 100,000.00 and the excess is recorded.
3. **Proration:** A joiner on day 16 of a 30-day month contributes on 15 days.
4. **WPS shortfall:** A 50,000.00 shortfall opens a case and a remediation payment closes it.
5. **EOSB:** 5 years at 10,000.00 basic yields 35,000.00 before cap and offsets.
6. **Qatarisation:** 40/200 = 20.00%, target 22.00%, gap 2.00 points.
7. **Minimum wage:** 1,800 + 500 + 300 is compliant; 1,700 basic is not.
8. **Historical reconstruction:** A 2026 contribution reconstructs with the 2026 pack after a 2027
   pack is active.


---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| QPR-RPT-001 | GRSIA contribution schedule | Establishment × month × worker | Month, establishment, status | Worker, pensionable wage, capped wage, employee, employer, total | Reconciles the filing and payment. |
| QPR-RPT-002 | GRSIA reconciliation | Establishment × month | Month, status | Filed, paid, statement, difference, open cases | Proves the month is reconciled or explains the difference. |
| QPR-RPT-003 | WPS obligation dashboard | Establishment × wage month | Month, status | Due date, window, payable, paid on time, late, shortfall | Shows the WPS position before penalties. |
| QPR-RPT-004 | WPS file register | File version | Month, establishment, status | Version, lines, control total, submission, acceptance | Proves the submitted file and its evidence. |
| QPR-RPT-005 | WPS shortfall case register | Case | Month, owner, status | Shortfall, age, plan, payment, penalty, closure | Drives remediation and escalation. |
| QPR-RPT-006 | EOSB accrual roll-forward | Worker × period | Period, establishment | Opening, accrual, settlement, reversal, closing | Reconciles the EOSB liability movement. |
| QPR-RPT-007 | EOSB settlement register | Settlement | Period, establishment | Worker, service, basic wage, accrued, cap, offsets, paid | Proves settlement correctness. |
| QPR-RPT-008 | Qatarisation snapshot | Establishment × date | Date, activity, size | Total, Qatari, percentage, target, gap, category | Reconciles the filed snapshot to classifications. |
| QPR-RPT-009 | Qatarisation plan tracker | Establishment × plan | Quarter, status | Target, actions, deadlines, owner, progress | Shows plan delivery and overdue actions. |
| QPR-RPT-010 | Minimum wage exceptions | Worker × month | Month, status | Basic, allowances, required, actual, exception, expiry | Shows non-compliance and approved exceptions. |
| QPR-RPT-011 | Contract authentication status | Worker | Establishment, status | Status, reference, expiry, payroll flag | Proves authentication coverage. |
| QPR-RPT-012 | Qatar compliance evidence index | Evidence record | Period, establishment | Type, object, reference, hash, retention | Supports audit and reconstruction. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the as-of date and rule-pack version.
2. A report total reconciles to the underlying records; a mismatch is an error, not a rounding
   difference.
3. A historical report uses the classification and rule pack effective on the report date.
4. A report with personal or bank data applies the configured masking.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Classification | HRS Data Steward | Qatar Payroll Compliance Officer | HRS Data Steward | Internal Auditor |
| GRSIA calculation | GRSIA Administrator | Payroll Manager | GRSIA Administrator | Internal Auditor |
| WPS file | WPS Officer | Payroll Manager | WPS Officer | Internal Auditor |
| EOSB settlement | Qatar Payroll Compliance Officer | Payroll Manager | Finance and Treasury Controller | Internal Auditor |
| Qatarisation filing | Qatarisation Officer | Legal and Regulatory Reviewer | Qatarisation Officer | Internal Auditor |
| Final settlement | Payroll Manager | Finance and Treasury Controller (second approver above threshold) | Finance and Treasury Controller | Internal Auditor |
| Rule pack | Qatar Payroll Compliance Officer | Legal and Regulatory Reviewer | Payroll Manager | Internal Auditor |

No actor may prepare and approve the same filing, settlement, or rule pack, or approve a payment they
executed.

### 9.2 Approval Matrix

| Item | Compliance officer | Payroll manager | Legal reviewer | Finance controller |
|---|---|---|---|---|
| GRSIA filing | Required | Required | Advisory | If payment |
| WPS file | Required | Required | Not required | If funding |
| EOSB settlement | Required | Required | If disputed | Required |
| Final settlement above threshold | Required | Required | If disputed | Required |
| Qatarisation filing | Required | Advisory | Required | Not required |
| Rule pack activation | Required | Required | Required | Not required |

### 9.3 Audit Trail

Every classification, calculation, filing, payment, settlement, Qatarisation snapshot, rule-pack
activation, exception, and reconstruction records the actor, role, timestamp, tenant, object, prior and
new state, reason, source, and evidence hash. The trail is append-only. Filed, paid, accepted, and
settled records are immutable; corrections create reversals or new versions.

### 9.4 Reconciliation and Period Controls

1. **GRSIA:** filed = paid = statement, or an open difference case exists.
2. **WPS:** control total = payroll net = bank instruction; paid = settled.
3. **EOSB:** opening + accrual − settlement ± reversal = closing.
4. **Qatarisation:** snapshot counts = classification counts on the as-of date.
5. **Minimum wage:** every non-compliant worker has an exception or a remediation.
6. **Period control:** a retroactive correction in a closed period is routed to the ledger owner; QPR
   records the exception and posts nothing.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| GRSIA contribution, filing, payment | Configured period, not less than the statutory period | Yes | Includes the rule-pack version and evidence. |
| WPS obligation, file, acceptance, shortfall | Configured period | Yes | Includes bank and authority evidence. |
| EOSB accrual and settlement | Configured period | Yes | Includes service and basic-wage evidence. |
| Qatarisation snapshot and plan | Configured period | Yes | Includes classification basis. |
| Minimum-wage validation and exception | Configured period | Yes | Includes in-kind evidence. |
| Contract authentication | Configured period | Yes | Includes authority reference. |
| Rule pack and legal review | Life of the pack plus the configured period | Yes | Retained for reconstruction. |

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| QPR-CFG-001 | GRSIA employee rate | percentage | 7.00 | Country | Employee contribution share. |
| QPR-CFG-002 | GRSIA employer rate | percentage | 14.00 | Country | Employer contribution share. |
| QPR-CFG-003 | GRSIA contributory ceiling | money | QAR 100,000.00 | Country | Maximum monthly pensionable wage. |
| QPR-CFG-004 | GRSIA month days | integer | 30 | Country | Day basis for proration. |
| QPR-CFG-005 | GRSIA filing due day | integer | 15 | Country | Day of the following month. |
| QPR-CFG-006 | WPS due day | integer | 1 | Country | First day of the month after the wage month. |
| QPR-CFG-007 | WPS payment window | duration (days) | 7 | Country | On-time window after the due date. |
| QPR-CFG-008 | WPS tolerance | percentage | 0.00 | Country | Allowed shortfall before non-compliance. |
| QPR-CFG-009 | EOSB annual days | decimal(9,4) | 21.0000 | Country | Days of basic wage per service year. |
| QPR-CFG-010 | EOSB month days | integer | 30 | Country | Day basis for the daily wage. |
| QPR-CFG-011 | EOSB cap | money | null | Country | Optional maximum settlement. |
| QPR-CFG-012 | Qatarisation plan target model | enum(SECTOR/SIZE/CUSTOM) | SECTOR | Country | How the target is selected. |
| QPR-CFG-013 | Qatarisation contribution per missing worker | money | 0.00 | Country | Monthly projection basis. |
| QPR-CFG-014 | Minimum basic wage | money | QAR 1,800.00 | Country | Basic-wage floor. |
| QPR-CFG-015 | Minimum accommodation | money | QAR 500.00 | Country | Accommodation component when not provided. |
| QPR-CFG-016 | Minimum food | money | QAR 300.00 | Country | Food component when not provided. |
| QPR-CFG-017 | Contract authentication validity | duration (months) | 12 | Country | Expected authentication life. |
| QPR-CFG-018 | Rounding mode | enum(HALF_UP/HALF_EVEN) | HALF_UP | Platform | Statutory rounding. |
| QPR-CFG-019 | Evidence retention period | duration (years) | 10 | Tenant | Minimum evidence retention. |
| QPR-CFG-020 | Final-settlement second-approver threshold | money | QAR 50,000.00 | Tenant | Approval threshold. |

Configuration changes are effective-dated, approved, and cited in every affected calculation.

---

## 11. Edge Cases and Error Handling

1. **A worker changes nationality category mid-month.** GRSIA and Qatarisation use the classification
   effective on the contribution date; the change is evidenced.
2. **A worker is both Qatari and GCC.** The configured category priority applies; the ambiguity is
   recorded as an exception.
3. **A GRSIA ceiling changes mid-year.** The contribution month's pack applies; prior months are not
   rewritten.
4. **A WPS file is accepted but the bank rejects a line.** The file remains accepted; the line becomes
   a shortfall case and is remediated.
5. **A WPS payment is made after the window.** It is recorded as late and does not cure the shortfall
   for the on-time test.
6. **A worker has no bank account.** The WPS line is rejected; the worker is paid through the
   configured alternative channel with evidence.
7. **An EOSB cap is introduced after accrual.** The cap applies at settlement, not retroactively to
   the accrual, unless the pack says otherwise.
8. **A termination is reversed.** The settlement is reversed and the entitlement returns to accrual.
9. **A Qatarisation snapshot uses a later classification.** The module rejects it with QPR-E-027.
10. **A minimum-wage allowance is provided in kind.** The in-kind evidence is recorded; the cash
    comparison excludes it.
11. **A contract authentication expires during the month.** The payroll eligibility flag is updated
    and the worker is reported.
12. **A retroactive rule change crosses a closed period.** The correction is routed to the ledger
    owner; QPR preserves the original result.
13. **A payroll extract is corrected after filing.** A new extract supersedes the prior one; the filed
    record is not edited.
14. **A rule pack has no source.** Activation is blocked with QPR-E-006.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The Qatar Labour Law and social-insurance rules are effective-dated configuration, not legal advice.
2. GRSIA covers Qatari nationals and may cover other categories under configured rules; the module
   does not assert a universal coverage rule.
3. WPS applies to private-sector workers under the Labour Law; domestic workers and other categories
   are configured and verified.
4. The employer can provide accommodation and food in kind; evidence is captured.
5. PYR supplies a committed payroll extract; QPR does not calculate gross-to-net.
6. Legal counsel confirms the interpretation of every rate, ceiling, and deadline before activation.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| QPR-OQ-001 | Does GRSIA cover GCC nationals working in Qatar, and at what rates? | Contribution scope and cost. | Confirm with GRSIA; configure as a worker category, not a hard-coded rule. |
| QPR-OQ-002 | Do Qatari nationals receive EOSB, GRSIA pension, or both? | Settlement and accrual. | Confirm with GRSIA and labour counsel; configure applicability. |
| QPR-OQ-003 | Which workers are excluded from WPS? | File population and penalties. | Confirm with the Ministry of Labour; record exclusions with evidence. |
| QPR-OQ-004 | Are domestic workers covered by WPS or a separate regime? | Classification and filing. | Confirm the applicable law; keep a separate category. |
| QPR-OQ-005 | What are the current Qatarisation targets by activity and size? | Plan gap and contribution. | Confirm the Ministry plan; keep targets effective-dated. |
| QPR-OQ-006 | How is the minimum wage tested when accommodation or food is provided in kind? | Compliance result. | Confirm the evidence standard; do not impute cash. |
| QPR-OQ-007 | What is the GRSIA filing due date and late-payment treatment? | Calendar and penalties. | Confirm with GRSIA; configure the due day. |
| QPR-OQ-008 | What are the WPS penalties and escalation stages? | Remediation and reporting. | Confirm with the Ministry; configure penalty rules. |
| QPR-OQ-009 | Does Qatar require contract authentication for all private-sector workers? | Onboarding and payroll eligibility. | Confirm with the Ministry; configure the scope. |
| QPR-OQ-010 | How should a retroactive GRSIA or EOSB change be restated? | Closed periods and audit. | Require a restatement plan and preserve original results. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Ministry of Labour | State of Qatar | https://www.mol.gov.qa/ | Labour law, WPS, contracts, Qatarisation | 2026-12-08 |
| S2 | General Retirement and Social Insurance Authority | GRSIA | https://www.grsia.gov.qa/ | GRSIA registration and contributions | 2026-12-08 |
| S3 | Hukoomi — residence and work permits | Qatar Government | https://hukoomi.gov.qa/en/ | Establishment and worker registration context | 2026-12-08 |
| S4 | Qatar Labour Law No. 14 of 2004 | Ministry of Labour | https://www.mol.gov.qa/admin/LawsDocuments/%D9%82%D8%A7%D9%86%D9%88%D9%86%20%D8%A7%D9%84%D8%B9%D9%85%D9%84%20%D8%B1%D9%82%D9%85%20%2814%29%20%D9%84%D8%B3%D9%86%D8%A9%2020041.pdf | EOSB, wages, contracts, working terms | 2026-12-08 |
| S5 | Qatar — Individual — Other taxes | PwC Worldwide Tax Summaries | https://taxsummaries.pwc.com/qatar/individual/other-taxes | GRSIA contribution framework | 2026-12-08 |
| S6 | Qatar end-of-service and GRSIA | TopSource Worldwide | https://topsourceworldwide.com/employer-of-record/qatar/ | 21 days per year; GRSIA 7%/14%; QAR 100,000 cap | 2026-12-08 |
| S7 | Qatar WPS amendment | Lexology | https://www.lexology.com/library/detail.aspx?g=2d75cfc3-8a64-43a8-b692-5c83d41138df | First-day due date and seven-day window | 2026-12-08 |
| S8 | Qatarisation under Law No. 12 of 2024 | Teamed | https://www.teamed.global/gulf-employment-law/qatar-qatarization | No fixed percentage; ministry-approved plans | 2026-12-08 |
| S9 | Qatar e-invoicing draft status | DDD Invoices | https://dddinvoices.com/learn/e-invoicing-qatar | Confirms the e-invoicing law is a draft, not in force | 2026-12-08 |

### 13.2 Derivation Notes

1. **Adapted from the UAE and Saudi payroll patterns, not copied.** QPR uses the same
   calculate-evidence-file boundary but applies Qatar's GRSIA, WPS, EOSB, Qatarisation, and
   minimum-wage rules.
2. **No personal income tax.** Qatar does not impose PIT on employment income; QPR does not model it.
3. **No e-invoicing.** The Qatari e-invoicing law is a draft; QPR does not assert a live obligation.
4. **Configuration over hard-coding.** Rates, ceilings, wage floors, windows, and targets are
   effective-dated and legally reviewed.
5. **No vendor source code, repository, database schema, or internal design was used.** The model is
   derived from public authority guidance and first-principles payroll-compliance analysis.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| QPR-FR-001 | Classify an establishment | Must | 3.1 |
| QPR-FR-002 | Classify a worker | Must | 3.1 |
| QPR-FR-003 | Determine statutory applicability | Must | 3.1 |
| QPR-FR-004 | Maintain an effective-dated Qatar rule pack | Must | 3.1 |
| QPR-FR-005 | Record a classification exception | Should | 3.1 |
| QPR-FR-006 | Register a worker with GRSIA | Must | 3.2 |
| QPR-FR-007 | Calculate GRSIA contributions | Must | 3.2 |
| QPR-FR-008 | Apply the contributory ceiling | Must | 3.2 |
| QPR-FR-009 | Prorate a joiner or leaver | Must | 3.2 |
| QPR-FR-010 | File and pay GRSIA contributions | Must | 3.2 |
| QPR-FR-011 | Reconcile and correct GRSIA contributions | Must | 3.2 |
| QPR-FR-012 | Create a WPS obligation | Must | 3.3 |
| QPR-FR-013 | Assemble a WPS file | Must | 3.3 |
| QPR-FR-014 | Validate WPS control totals | Must | 3.3 |
| QPR-FR-015 | Submit and record WPS acceptance | Must | 3.3 |
| QPR-FR-016 | Monitor the seven-day window and shortfall | Must | 3.3 |
| QPR-FR-017 | Remediate a WPS shortfall | Must | 3.3 |
| QPR-FR-018 | Accrue EOSB monthly | Must | 3.4 |
| QPR-FR-019 | Calculate EOSB on termination | Must | 3.4 |
| QPR-FR-020 | Apply the EOSB cap and offsets | Must | 3.4 |
| QPR-FR-021 | Settle and evidence EOSB | Must | 3.4 |
| QPR-FR-022 | Capture a Qatarisation snapshot | Must | 3.5 |
| QPR-FR-023 | Calculate Qatarisation percentage and gap | Must | 3.5 |
| QPR-FR-024 | Project contribution or penalty | Should | 3.5 |
| QPR-FR-025 | File or simulate a Qatarisation plan | Must | 3.5 |
| QPR-FR-026 | Validate the minimum wage | Must | 3.6 |
| QPR-FR-027 | Record a minimum-wage exception | Should | 3.6 |
| QPR-FR-028 | Track contract authentication | Must | 3.6 |
| QPR-FR-029 | Prepare a final settlement | Must | 3.7 |
| QPR-FR-030 | Approve and pay a final settlement | Must | 3.7 |
| QPR-FR-031 | Produce Qatar compliance reports | Must | 3.7 |
| QPR-FR-032 | Retain and reconstruct evidence | Must | 3.7 |
| QPR-FR-033 | Consume a committed payroll extract | Must | 3.8 |
| QPR-FR-034 | Hand off WPS content and payment evidence | Must | 3.8 |
| QPR-FR-035 | Operate without PYR, HRS, or CSB | Must | 3.8 |
| QPR-FR-036 | Publish compliance events | Should | 3.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **GRSIA** | Qatar's General Retirement and Social Insurance Authority. |
| **WPS** | The Wage Protection System for private-sector wage payments. |
| **EOSB** | End-of-service benefit, the statutory gratuity. |
| **Qatarisation** | The national workforce-localisation policy and establishment plan. |
| **Establishment** | The employer unit registered with GRSIA, the Ministry of Labour, and WPS. |
| **Pensionable wage** | The GRSIA contribution base. |
| **Contributory ceiling** | The maximum monthly wage used for GRSIA. |
| **Wage month** | The month for which wages are due under WPS. |
| **Seven-day window** | The on-time payment window after the WPS due date. |
| **Countable worker** | A worker counted in the Qatarisation numerator or denominator. |
| **Minimum wage** | The basic-wage floor and the accommodation and food components. |
| **Contract authentication** | The Ministry of Labour authentication of the employment contract. |
| **Final settlement** | The statement of EOSB, leave, notice, other earnings, deductions, and net pay. |
| **Rule pack** | An effective-dated set of Qatari statutory parameters and evidence. |
| **Degraded mode** | A visible manual mode used when a peer is absent. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create the establishment and worker classification registers with effective dates.
- [ ] Create the Qatar rule-pack registry with GRSIA, WPS, EOSB, Qatarisation, minimum-wage,
      contract, and filing parameters.
- [ ] Implement GRSIA registration, calculation, ceiling, proration, filing, payment, and
      reconciliation.
- [ ] Implement WPS obligations, files, validation, submission, acceptance, shortfall, and
      remediation.
- [ ] Implement EOSB accrual, settlement, cap, offsets, and evidence.
- [ ] Implement Qatarisation snapshots, percentage, gap, projection, and plan filing.
- [ ] Implement minimum-wage validation and exceptions.
- [ ] Implement contract-authentication tracking and payroll eligibility.
- [ ] Implement final settlement and approval.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All QPR tables use `NUMERIC` for money, rates, percentages, and days.
   No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Contributions, EOSB, and Qatarisation values
   use exact decimal arithmetic; binary floating point is not used. JSON payloads carry decimals as
   strings.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
4. **Immutability.** Filed, paid, accepted, and settled records are immutable; corrections create
   reversals or new versions.
5. **Dates.** Business dates are ISO 8601 Gregorian; wage and contribution months are the first day of
   the month.
6. **Currency.** QAR with two minor units; the currency is recorded on every money record.
7. **Hashes.** Evidence and rule-pack content hashes use the configured digest method.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, and the report reconciliation in §9.4.

---

