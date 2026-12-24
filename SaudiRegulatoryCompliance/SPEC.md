---
module_id: SRC
module_name: Saudi Regulatory Compliance
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [PYR]
  optional: [HRS, CSB, GNL]
provides_to: [PYR, CSB]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Saudi Regulatory Compliance — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial specification: Saudi rule packs, worker classification and GOSI tracks, GOSI contributions/filing/payment, WPS/Mudad files and compliance, EOSB and final settlement, Qiwa contracts, Nitaqat parameters, evidence and controls. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Saudi Regulatory Compliance module (module
ID `SRC`). The module turns committed Saudi payroll results and workforce facts into statutory
obligations and evidence for the Kingdom of Saudi Arabia: GOSI contributions and filings, WPS/Mudad
wage files, end-of-service benefit (EOSB) entitlements and settlements, Qiwa contract status, and
Nitaqat/Saudization measurements. It is the single owner of Saudi regulatory **calculation,
validation, filing content, and evidence**; it is not an accounting module and it does not calculate
core payroll.

The module exists because Saudi payroll compliance is not a single calculation. Three connected
regimes must agree with each other and with the employee record: the GOSI-registered wage, the wage
actually paid and reported through the Wage Protection Program, and the contractual terms registered
on Qiwa. A change in one regime creates a reconciliation obligation in the others. SRC records the
regulatory state of each employee and establishment, resolves the effective rule set for a period,
calculates the obligations, prepares and validates the authority-facing content, records submission
and payment evidence, and reports variances before they become penalties.

SRC is deliberately **calculation-and-evidence only**. Payroll liabilities, payroll expense, and
payments are posted by the Payroll module (`PYR`). SRC supplies PYR with calculated contribution
amounts, settlement advice, and the statutory file references that PYR needs; SRC never writes a
journal and never writes payroll data owned by PYR.

### 1.2 Business Outcomes

1. **Correct GOSI liability.** Every Saudi-covered employee is classified onto the correct GOSI track
   for the contribution month, the contributory wage is complete and capped, and employee and employer
   amounts reconcile to the filing.
2. **No avoidable WPS rejection.** Wage files are validated against the statutory line rules and
   control totals before submission, so format and data rejections are resolved internally rather than
   by the authority.
3. **Visible WPS compliance.** The establishment's compliance ratio, its excluded populations, its
   penalty exposure, and its suspension risk are known each pay cycle, not discovered after a service
   block.
4. **Defensible EOSB.** EOSB is accrued monthly and settled from the last wage, service length, and
   termination cause, with the resignation reduction and its statutory exceptions applied explicitly
   and evidenced.
5. **Contract and quota alignment.** Qiwa contract status and Nitaqat/Saudization measurements are
   current, parameterized by activity and establishment size, and reconciled to the payroll population.
6. **Audit-ready evidence.** Every rate, threshold, calculation, submission, rejection, payment, and
   override retains the rule pack version, the source, the actor, and the timestamp that produced it.

### 1.3 In Scope

1. Effective-dated Saudi rule packs covering GOSI rates and caps, WPS thresholds and deadlines, EOSB
   parameters, Qiwa deadlines, Nitaqat parameters, and retention rules.
2. Establishment registration data: GOSI establishment number, Mudad establishment identifier, Qiwa
   establishment identifier, unified establishment number, activity code, size band, and WPS bank
   account.
3. Worker classification: Saudi, GCC, and expatriate; GOSI legacy or new track; new-entrant cohort;
   occupation code; contributory wage components; WPS eligibility and exclusion reasons.
4. GOSI registration and deregistration of joiners and leavers, including evidence of acceptance.
5. GOSI contribution calculation by branch (annuities, occupational hazards, SANED), employee and
   employer split, contributory wage base, SAR 45,000 monthly cap, joiner/leaver proration, and
   retroactive adjustment.
6. GOSI monthly filing preparation, electronic submission or manual filing evidence, payment
   recording, reconciliation, and amendment.
7. WPS/Mudad monthly wage file assembly, line validation, control totals, approval, lock, submission,
   rejection handling, resubmission, and supersession.
8. WPS compliance assessment: eligible population, exclusions, compliance ratio, penalty exposure,
   service-suspension risk, and violation register.
9. EOSB monthly accrual, entitlement calculation, resignation reduction and statutory exceptions,
   settlement approval, and payment evidence.
10. Final settlement assembly for leavers: EOSB, leave payout supplied by payroll, notice pay or
    shortfall, other earnings, loan and advance deductions, and GOSI/WPS adjustments, handed to PYR for
    payment and posting.
11. Qiwa employment contract registration, authentication status, contract changes, expiry, and the
    work-permit/Iqama validity link needed for payroll eligibility.
12. Nitaqat/Saudization snapshot capture, weighted percentage calculation, band classification from
    configured targets, and what-if simulation.
13. Regulatory reporting, deadline monitoring, evidence packs, segregation of duties, audit trail,
    reconciliation, retention, and manual-filing degraded modes.

### 1.4 Out of Scope

1. **ZATCA e-invoicing.** Phase 1 and Phase 2 invoice generation, clearance, reporting, QR codes,
   hashing, and CSID evidence belong to the Saudi ZATCA module (`ZAT`).
2. **Core payroll calculation.** Gross-to-net, pay elements, payslips, leave payout, loan amortization,
   garnishment, payroll journals, payroll payment execution, and payroll year-to-date balances belong
   to PYR. SRC consumes committed results.
3. **Employee document custody.** Passport, Iqama, work-permit copies, expiry registers, renewal
   workflows, and document confidentiality belong to the GCC Employee Documents module (`GED`). SRC
   reads validity dates and status where they affect payroll eligibility, but it does not store copies.
4. **Residency and visa processing.** Muqeem applications, exit/re-entry visas, residence renewal, and
   government fee payment are outside this module.
5. **Legal determination of termination cause.** SRC records the cause category supplied by HRS or
   legal counsel and applies the configured consequence; it does not adjudicate Article 77
   unfair-dismissal compensation, labour disputes, or court awards.
6. **Accounting policy.** Account determination, journal posting, period close, and payroll liability
   balances belong to PYR and, where applicable, the General Ledger module (`GNL`). SRC posts nothing.
7. **Human Resources master data.** Employee identity, contract, job, org unit, and compensation
   ownership remain with HRS; SRC keeps a regulatory profile and snapshots what a filing depends on.
8. **Nitaqat quota policy.** SRC does not assert a universal Saudi quota. It applies activity- and
   size-specific parameters supplied and approved as configuration, and reports the result.
9. **User interface, navigation, visual design, and technical integration mechanisms.**

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Payroll Manager | Owns the payroll-to-compliance handoff; approves contribution calculations, WPS files, and settlement advice before submission or payment. |
| Saudi Compliance Officer | Maintains Saudi rule packs and establishment data; interprets regulatory changes; approves classification overrides and compliance positions. |
| Government Relations Officer (PRO) | Submits filings and files to GOSI, Mudad, and Qiwa; uploads authority responses and receipts; manages government-office correspondence. |
| Payroll Specialist | Prepares contribution calculations and WPS files from committed payroll; resolves validation exceptions; prepares amendment and retro calculations. |
| Finance and Treasury Officer | Funds and records GOSI payments and WPS salary transfers; reconciles payment evidence to filings; monitors penalty exposure. |
| HRS Administrator | Supplies contract, nationality, service, and termination data; registers and authenticates Qiwa contracts; confirms leave and return dates. |
| Legal Counsel | Confirms the termination cause category, EOSB exceptions, and disputed interpretations; approves legal-review questions and rule-pack changes that carry legal risk. |
| Internal Auditor | Verifies segregation of duties, evidence completeness, reconciliation, and retention; samples calculations against rule packs. |
| GOSI (external authority) | Registers contributors, receives contributions and filings, issues acceptance and rejection responses, and maintains contribution records. |
| Mudad / Wage Protection Program (external authority) | Receives monthly wage files, validates them against GOSI and Qiwa data, computes compliance, and issues violations and suspension notices. |
| Qiwa (external authority) | Registers and authenticates employment contracts and provides contract status and establishment classification data. |

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| **GOSI** | General Organization for Social Insurance, the Saudi social insurance authority. |
| **Contribution month** | The calendar month (`YYYY-MM`) to which a GOSI contribution or WPS file relates. |
| **Contributory wage** | The monthly GOSI wage base: basic wage plus cash housing allowance, limited by the configured cap. |
| **Annuities branch** | The GOSI pension branch covering Saudi nationals; rates depend on the employee's GOSI track. |
| **Occupational hazards branch** | The GOSI branch covering work injuries; employer-funded, including for non-Saudis. |
| **SANED** | The GOSI unemployment insurance branch (Saudi nationals), with an employee and an employer share. |
| **Legacy track** | The GOSI rate table for Saudi nationals first registered before 2024-07-03. |
| **New track** | The GOSI rate table for Saudi nationals first registered on or after 2024-07-03 with no prior contribution period under the civil pension or social insurance laws. |
| **Cohort** | The group defined by an employee's first GOSI registration date and prior contribution history, which selects the track. |
| **Establishment** | The employer unit registered with GOSI, Mudad, and Qiwa, identified by its establishment numbers and activity. |
| **WPS** | The Saudi Wage Protection Program, operated through the Mudad platform and licensed banks, which monitors wage payment timing and amount. |
| **Wage file (SIF)** | The monthly salary information file submitted to Mudad in the configured unified text layout. |
| **Control total** | A file-level sum (line count, basic, housing, other allowances, deductions, net) that must equal the sum of its lines. |
| **Compliance ratio** | The proportion of the WPS-eligible population whose wages were transferred through WPS in the period. |
| **Excluded population** | Employees not counted in the compliance ratio for a stated reason, such as a new expatriate's first 90 days or a Saudi employee without a full month of service. |
| **EOSB** | End-of-service benefit (also called end-of-service award or indemnity) payable under Articles 84–88 of the Saudi Labor Law. |
| **Last wage** | The wage actually received at termination, used as the EOSB basis, subject to configured inclusions and the Article 86 agreement on commissions. |
| **Service months** | Completed and partial months of continuous service from the service start date to the termination date. |
| **Resignation factor** | The statutory fraction of the EOSB payable when the employee resigns: none under 2 years, one-third from 2 to 5 years, two-thirds above 5 and below 10 years, full at 10 years or more. |
| **Final settlement** | The leaver statement combining EOSB, leave payout, notice, other earnings, and deductions to a net amount payable through payroll. |
| **Qiwa** | The Saudi labour platform for employment-contract registration and authentication. |
| **Ajeer** | The Qiwa service for temporary work permits; SRC records the permit reference when temporary workers are paid. |
| **Nitaqat** | The Saudi establishment-classification programme that bands employers by Saudization percentage against activity and size targets. |
| **Saudization percentage** | The weighted Saudi workforce count divided by the weighted total workforce count, expressed as a percentage. |
| **Rule pack** | A versioned, effective-dated set of Saudi regulatory parameters approved for use in a period. |
| **Effective dating** | The practice of selecting the rule value whose effective-from/effective-to range contains the business date; later changes do not rewrite past calculations. |
| **Proration** | The reduction of a monthly contribution or entitlement for a partial month of coverage, using a configured day-count basis. |
| **Retroactive adjustment** | A contribution difference for a past month caused by corrected wage or classification data, filed in a later period. |
| **Manual filing mode** | The approved operating mode in which authority content is generated by SRC, submitted outside the system by the PRO, and the response is recorded as evidence. |

---
## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


Each entity below is owned by SRC. The JSON notation is a specification notation; implementations may
store the data differently provided the fields, invariants, and history are preserved. Amounts are
exact decimal strings in `SAR` unless a field says otherwise. *(Shared definition, locally restated:
money is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`, amounts are never binary
floating point, and currency scale follows ISO 4217 minor units.)*

#### 2.1.1 SaudiRulePack

```json
{
  "name": "SaudiRulePack",
  "kind": "aggregate_root",
  "description": "An approved, effective-dated set of Saudi regulatory parameters used to calculate and validate one or more contribution periods.",
  "identity": ["rule_pack_id"],
  "fields": [
    {"name": "rule_pack_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pack_code", "type": "string(40)", "required": true, "immutable": true, "description": "Business code such as SA-GOSI-WPS-2026."},
    {"name": "version", "type": "int", "required": true, "immutable": true, "description": "Increases monotonically per pack code."},
    {"name": "jurisdiction", "type": "string(2)", "required": true, "immutable": true, "description": "Always SA in this specification."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Active|Superseded|Retired)", "required": true},
    {"name": "parameters", "type": "array(object{code string(40), value string(40), unit enum(PERCENT|AMOUNT|DAYS|DATE|INTEGER|BOOLEAN|ENUM|TEXT), effective_from date, effective_to date, source_reference string(200)})", "required": true, "min_items": 1},
    {"name": "source_references", "type": "array(string(200))", "required": true, "description": "Public authority references supporting the pack, with access or publication date."},
    {"name": "legal_review_status", "type": "enum(NotRequired|Pending|Cleared|Rejected)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "activated_at", "type": "datetime", "required": false},
    {"name": "supersedes_rule_pack_id", "type": "ref(SaudiRulePack)", "required": false}
  ],
  "invariants": [
    "jurisdiction = 'SA'",
    "every parameters[*].code is a parameter defined in §10",
    "for one pack_code, at most one pack is Active for any calendar date",
    "approved_by <> prepared_by",
    "parameters are immutable after status becomes Active",
    "effective_to, when present, is after effective_from"
  ],
  "lifecycle": "SRC-SM-001"
}
```

#### 2.1.2 GosiTrack

```json
{
  "name": "GosiTrack",
  "kind": "aggregate_root",
  "description": "A GOSI coverage track for a nationality category and cohort, with its effective-dated branch rate steps and wage cap.",
  "identity": ["track_id"],
  "fields": [
    {"name": "track_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "track_code", "type": "enum(LEGACY|NEW)", "required": true},
    {"name": "applicability", "type": "enum(SAUDI_NATIONAL|NON_SAUDI|GCC_NATIONAL)", "required": true},
    {"name": "cohort_rule", "type": "object{first_registration_before date, first_registration_on_or_after date, prior_contribution_required bool}", "required": true},
    {"name": "rate_steps", "type": "array(object{effective_from date, effective_to date, annuity_employee_percent rate, annuity_employer_percent rate, hazards_employer_percent rate, saned_employee_percent rate, saned_employer_percent rate, wage_cap money, cap_basis enum(BASIC_PLUS_HOUSING|BASIC_ONLY|TOTAL_EARNINGS)})", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Draft|Approved|Active|Superseded)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "source_reference", "type": "string(200)", "required": true}
  ],
  "invariants": [
    "rate_steps are ordered by effective_from and do not overlap",
    "each step effective_to, when present, is after its effective_from",
    "annuity_employee_percent + saned_employee_percent = employee total rate for a Saudi track",
    "annuity_employer_percent + hazards_employer_percent + saned_employer_percent = employer total rate for a Saudi track",
    "for NON_SAUDI, annuity and SANED rates are 0 and hazards_employer_percent is the configured non-Saudi rate",
    "wage_cap.currency = 'SAR'"
  ],
  "lifecycle": "SRC-SM-001"
}
```

#### 2.1.3 SaudiEstablishment

```json
{
  "name": "SaudiEstablishment",
  "kind": "aggregate_root",
  "description": "The employer unit registered with the Saudi authorities, carrying the identifiers and classification used by GOSI, Mudad, and Qiwa.",
  "identity": ["establishment_id"],
  "fields": [
    {"name": "establishment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "establishment_name", "type": "string(200)", "required": true},
    {"name": "unified_establishment_number", "type": "string(20)", "required": true, "description": "The unified number used by the Ministry and banks; a missing or mismatched value rejects a WPS file entirely."},
    {"name": "gosi_establishment_number", "type": "string(20)", "required": true},
    {"name": "mudad_establishment_id", "type": "string(20)", "required": false},
    {"name": "qiwa_establishment_id", "type": "string(20)", "required": false},
    {"name": "activity_code", "type": "string(10)", "required": true, "description": "Economic activity used for Nitaqat and WPS parameters."},
    {"name": "size_band_code", "type": "string(20)", "required": true, "description": "Employee-count band used for Nitaqat and WPS parameters."},
    {"name": "wps_bank_account_ref", "type": "string(40)", "required": true},
    {"name": "wps_channel", "type": "enum(MUDAD|BANK|MANUAL_PORTAL)", "required": true},
    {"name": "compliance_status", "type": "enum(Compliant|AtRisk|NonCompliant|Suspended|Unknown)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Closed)", "required": true},
    {"name": "registration_evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false}
  ],
  "invariants": [
    "unified_establishment_number is unique across active establishments",
    "gosi_establishment_number is unique per legal_entity_id",
    "activity_code and size_band_code resolve to a SaudizationTarget for the assessed period",
    "compliance_status = Suspended only while an open SERVICE_SUSPENSION event exists"
  ],
  "lifecycle": "SRC-SM-010"
}
```

#### 2.1.4 SaudiEmployeeProfile

```json
{
  "name": "SaudiEmployeeProfile",
  "kind": "aggregate_root",
  "description": "The regulatory identity of an employee in Saudi Arabia: nationality category, GOSI track and registration, occupation, establishment, and WPS eligibility.",
  "identity": ["profile_id"],
  "fields": [
    {"name": "profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "nationality_category", "type": "enum(SAUDI|GCC|EXPATRIATE)", "required": true},
    {"name": "nationality_code", "type": "string(2)", "required": true, "description": "ISO 3166-1 alpha-2 code."},
    {"name": "identity_type", "type": "enum(NATIONAL_ID|IQAMA|PASSPORT|GCC_ID)", "required": true},
    {"name": "identity_number_masked", "type": "string(20)", "required": true, "description": "Masked display value; the full value is restricted data."},
    {"name": "identity_number_hash", "type": "string(64)", "required": true, "description": "Stable digest used for duplicate detection without exposing the identifier."},
    {"name": "gosi_registration_number", "type": "string(20)", "required": false},
    {"name": "gosi_first_registration_date", "type": "date", "required": false},
    {"name": "prior_contribution_period", "type": "bool", "required": false, "description": "Whether the employee has a prior contribution period under the civil pension or social insurance laws."},
    {"name": "gosi_track_code", "type": "enum(LEGACY|NEW|NOT_APPLICABLE)", "required": true},
    {"name": "gosi_registration_status", "type": "enum(NotRegistered|Submitted|EvidencePending|Accepted|Rejected|Deregistered)", "required": true},
    {"name": "gosi_basic_wage", "type": "money", "required": false, "description": "Basic wage as registered with GOSI, used for WPS comparison."},
    {"name": "gosi_contributory_wage", "type": "money", "required": false, "description": "Contributory wage as registered with GOSI, used for WPS comparison."},
    {"name": "gosi_wage_effective_from", "type": "date", "required": false},
    {"name": "entry_date", "type": "date", "required": false, "description": "Date the expatriate entered the Kingdom, used for the 90-day WPS exclusion."},
    {"name": "outside_kingdom_from", "type": "date", "required": false},
    {"name": "outside_kingdom_to", "type": "date", "required": false},
    {"name": "court_case_reference", "type": "string(60)", "required": false},
    {"name": "occupation_code", "type": "string(10)", "required": true},
    {"name": "hire_date", "type": "date", "required": true},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "termination_reason_category", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|CONTRACT_EXPIRY|FORCE_MAJEURE|DEATH|MARRIAGE_CHILDBIRTH|OTHER)", "required": false},
    {"name": "contract_type", "type": "enum(FIXED_TERM|INDEFINITE)", "required": true},
    {"name": "qiwa_contract_id", "type": "ref(QiwaContract)", "required": false},
    {"name": "iqama_expiry_date", "type": "date", "required": false},
    {"name": "work_permit_expiry_date", "type": "date", "required": false},
    {"name": "payroll_bank_verified", "type": "bool", "required": true},
    {"name": "wps_eligible", "type": "bool", "required": true},
    {"name": "wps_exclusion_reason", "type": "enum(NONE|NEW_EXPAT_90_DAYS|OUTSIDE_KINGDOM|COURT_CASE|NOT_GOSI_REGISTERED|SAUDI_NOT_FULL_MONTH|OTHER)", "required": true},
    {"name": "status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true}
  ],
  "invariants": [
    "nationality_category = SAUDI implies gosi_track_code IN (LEGACY, NEW)",
    "nationality_category <> SAUDI implies gosi_track_code = NOT_APPLICABLE",
    "gosi_track_code = NEW implies gosi_first_registration_date >= 2024-07-03",
    "gosi_track_code = NEW implies prior_contribution_period = false",
    "gosi_basic_wage, when present, <= gosi_contributory_wage",
    "nationality_category = EXPATRIATE implies entry_date, iqama_expiry_date, and work_permit_expiry_date are present",
    "outside_kingdom_to, when present, >= outside_kingdom_from",
    "service_start_date >= hire_date",
    "termination_date, when present, >= service_start_date",
    "wps_eligible = false implies wps_exclusion_reason <> NONE",
    "one active profile per employee_id"
  ],
  "lifecycle": "SRC-SM-017"
}
```

#### 2.1.5 WorkerClassification

```json
{
  "name": "WorkerClassification",
  "kind": "entity",
  "description": "An effective-dated decision that places an employee in a nationality category, GOSI track, occupation, and establishment, with its reasons and approval.",
  "identity": ["classification_id"],
  "fields": [
    {"name": "classification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "nationality_category", "type": "enum(SAUDI|GCC|EXPATRIATE)", "required": true},
    {"name": "gosi_track_code", "type": "enum(LEGACY|NEW|NOT_APPLICABLE)", "required": true},
    {"name": "track_basis", "type": "enum(FIRST_REGISTRATION_DATE|PRIOR_CONTRIBUTION|EXPATRIATE|GCC_RECIPROCAL|MANUAL_OVERRIDE)", "required": true},
    {"name": "occupation_code", "type": "string(10)", "required": true},
    {"name": "reasons", "type": "array(string(200))", "required": true, "min_items": 1},
    {"name": "legal_review_reference", "type": "string(40)", "required": false, "description": "Legal Counsel review reference, required for a manual override."},
    {"name": "status", "type": "enum(Proposed|Approved|Superseded|Rejected)", "required": true},
    {"name": "classified_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "supersedes_id", "type": "ref(WorkerClassification)", "required": false}
  ],
  "invariants": [
    "at most one Approved classification per employee_id for any calendar date",
    "approved_by <> classified_by",
    "track_basis = MANUAL_OVERRIDE requires an approved override reason and a legal_review_reference",
    "effective_to, when present, is after effective_from"
  ],
  "lifecycle": "SRC-SM-018"
}
```

#### 2.1.6 GosiRegistration

```json
{
  "name": "GosiRegistration",
  "kind": "entity",
  "description": "A request to register, deregister, or transfer an employee with GOSI, with the authority response and evidence.",
  "identity": ["registration_id"],
  "fields": [
    {"name": "registration_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "action", "type": "enum(REGISTER|DEREGISTER|TRANSFER)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Accepted|Rejected|EvidencePending|Cancelled)", "required": true},
    {"name": "gosi_reference", "type": "string(40)", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "responded_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true}
  ],
  "invariants": [
    "effective_date >= employee hire_date",
    "action = DEREGISTER implies effective_date = employee termination_date",
    "status = Rejected implies rejection_reason is present",
    "status = Accepted implies gosi_reference is present",
    "at most one open REGISTER or DEREGISTER request per employee"
  ],
  "lifecycle": "SRC-SM-011"
}
```

#### 2.1.7 GosiContribution

```json
{
  "name": "GosiContribution",
  "kind": "aggregate_root",
  "description": "The calculated GOSI contribution for one employee for one contribution month, by branch, with wage base, cap, proration, and rule-pack evidence.",
  "identity": ["contribution_id"],
  "fields": [
    {"name": "contribution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "contribution_month", "type": "string(7)", "required": true, "description": "YYYY-MM."},
    {"name": "contribution_type", "type": "enum(REGULAR|JOINER|LEAVER|RETRO|AMENDMENT)", "required": true},
    {"name": "wage_base", "type": "object{basic_wage money, housing_allowance money, other_included_amounts money, currency string(3)}", "required": true},
    {"name": "contributory_wage", "type": "money", "required": true},
    {"name": "cap_applied", "type": "bool", "required": true},
    {"name": "capped_wage", "type": "money", "required": true},
    {"name": "track_code", "type": "enum(LEGACY|NEW|NOT_APPLICABLE)", "required": true},
    {"name": "rate_step_effective_from", "type": "date", "required": true},
    {"name": "branches", "type": "array(object{branch enum(ANNUITY|OCCUPATIONAL_HAZARDS|SANED), employee_rate rate, employer_rate rate, employee_amount money, employer_amount money})", "required": true, "min_items": 1},
    {"name": "employee_total", "type": "money", "required": true},
    {"name": "employer_total", "type": "money", "required": true},
    {"name": "total_contribution", "type": "money", "required": true},
    {"name": "proration", "type": "object{days_contributory int, days_in_month int, basis enum(CALENDAR_DAYS|THIRTY_DAY_MONTH|NONE), factor rate}", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Reviewed|Filed|Paid|Reversed)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "filing_id", "type": "ref(GosiFiling)", "required": false},
    {"name": "reverses_contribution_id", "type": "ref(GosiContribution)", "required": false},
    {"name": "calculated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "contributory_wage.currency = 'SAR' and total_contribution.currency = 'SAR'",
    "contributory_wage.amount = MIN(wage_base.basic_wage + wage_base.housing_allowance + wage_base.other_included_amounts, capped_wage)",
    "employee_total.amount = SUM(branches[*].employee_amount)",
    "employer_total.amount = SUM(branches[*].employer_amount)",
    "total_contribution.amount = employee_total.amount + employer_total.amount",
    "every branch employee_amount and employer_amount >= 0",
    "at most one non-Reversed REGULAR contribution per employee_id and contribution_month",
    "status IN (Filed, Paid) implies filing_id is present"
  ],
  "lifecycle": "SRC-SM-002"
}
```

#### 2.1.8 GosiFiling

```json
{
  "name": "GosiFiling",
  "kind": "aggregate_root",
  "description": "The monthly GOSI filing for one establishment: the population of contributions, the declared totals, the submission response, and the payment evidence.",
  "identity": ["filing_id"],
  "fields": [
    {"name": "filing_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "contribution_month", "type": "string(7)", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "filing_reference", "type": "string(40)", "required": true, "description": "Business reference sent to GOSI; unique per establishment and month."},
    {"name": "contribution_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "employee_count", "type": "int", "required": true},
    {"name": "totals", "type": "object{employee_total money, employer_total money, total_contribution money, currency string(3)}", "required": true},
    {"name": "status", "type": "enum(Draft|Prepared|Submitted|Accepted|Rejected|Paid|Closed|Amended)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "authority_reference", "type": "string(40)", "required": false},
    {"name": "accepted_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false},
    {"name": "payment_reference", "type": "string(40)", "required": false},
    {"name": "payment_date", "type": "date", "required": false},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false},
    {"name": "amendment_of_filing_id", "type": "ref(GosiFiling)", "required": false},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "totals.employee_total.amount = SUM(contributions[*].employee_total)",
    "totals.employer_total.amount = SUM(contributions[*].employer_total)",
    "totals.total_contribution.amount = totals.employee_total + totals.employer_total",
    "employee_count = COUNT(contribution_ids)",
    "at most one filing per establishment_id and contribution_month with status other than Rejected or Amended",
    "approved_by <> prepared_by when approved_by is present",
    "status = Rejected implies rejection_reason is present",
    "status = Paid implies payment_reference and payment_date are present"
  ],
  "lifecycle": "SRC-SM-003"
}
```

#### 2.1.9 WpsFile

```json
{
  "name": "WpsFile",
  "kind": "aggregate_root",
  "description": "The monthly WPS/Mudad wage file for one establishment: its population, control totals, validation state, approval, and supersession chain.",
  "identity": ["wps_file_id"],
  "fields": [
    {"name": "wps_file_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "payroll_period", "type": "string(7)", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "file_reference", "type": "string(40)", "required": true, "description": "Unique business reference for the file; idempotency key for submission."},
    {"name": "format_version", "type": "string(20)", "required": true, "description": "Configured authority/bank layout version, not a hard-coded layout."},
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "totals", "type": "object{basic_wage money, housing_allowance money, other_allowances money, total_deductions money, net_pay money, currency string(3)}", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Approved|Locked|Submitted|Accepted|Rejected|Superseded)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "generated_at", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "supersedes_file_id", "type": "ref(WpsFile)", "required": false},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false}
  ],
  "invariants": [
    "totals.net_pay.amount = totals.basic_wage + totals.housing_allowance + totals.other_allowances - totals.total_deductions",
    "line_count = COUNT(lines)",
    "totals equal the sums of the corresponding line amounts",
    "status IN (Locked, Submitted, Accepted) implies the line set is immutable",
    "at most one non-Superseded file per establishment_id and payroll_period"
  ],
  "lifecycle": "SRC-SM-004"
}
```

#### 2.1.10 WpsFileLine

```json
{
  "name": "WpsFileLine",
  "kind": "entity",
  "description": "One employee's wage record inside a WPS file, carrying the paid amounts, the GOSI comparison values, the transfer data, and the validation result.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_file_id", "type": "ref(WpsFile)", "required": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "employee_name", "type": "string(160)", "required": true},
    {"name": "identity_type", "type": "enum(NATIONAL_ID|IQAMA|PASSPORT|GCC_ID)", "required": true},
    {"name": "identity_number_masked", "type": "string(20)", "required": true},
    {"name": "bank_code", "type": "string(10)", "required": true},
    {"name": "iban_masked", "type": "string(34)", "required": true},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "housing_allowance", "type": "money", "required": true},
    {"name": "other_allowances", "type": "money", "required": true},
    {"name": "total_deductions", "type": "money", "required": true},
    {"name": "net_pay", "type": "money", "required": true},
    {"name": "gosi_basic_wage", "type": "money", "required": true},
    {"name": "gosi_contributory_wage", "type": "money", "required": true},
    {"name": "transfer_description", "type": "string(60)", "required": true},
    {"name": "transfer_reference", "type": "string(40)", "required": true},
    {"name": "transfer_date", "type": "date", "required": true},
    {"name": "compliance_counted", "type": "bool", "required": true, "description": "Whether the line counts in the establishment's WPS compliance ratio for the period."},
    {"name": "compliance_exclusion_reason", "type": "enum(NONE|NEW_EXPAT_90_DAYS|OUTSIDE_KINGDOM|COURT_CASE|NOT_GOSI_REGISTERED|SAUDI_NOT_FULL_MONTH|OTHER)", "required": true},
    {"name": "validation_status", "type": "enum(Valid|Warning|Rejected)", "required": true},
    {"name": "rejection_codes", "type": "array(string(20))", "required": true},
    {"name": "validation_messages", "type": "array(string(300))", "required": true}
  ],
  "invariants": [
    "net_pay.amount = basic_wage + housing_allowance + other_allowances - total_deductions",
    "total_deductions.amount >= 0 and every wage amount >= 0",
    "net_pay.amount > 0",
    "identity_type IN (NATIONAL_ID, IQAMA, GCC_ID)",
    "basic_wage.amount = gosi_basic_wage.amount within the configured basic-wage tolerance",
    "validation_status = Rejected implies rejection_codes is not empty",
    "compliance_counted = false implies compliance_exclusion_reason <> NONE",
    "compliance_counted = true implies compliance_exclusion_reason = NONE",
    "line_number is unique within wps_file_id"
  ],
  "lifecycle": "SRC-SM-004"
}
```

#### 2.1.11 WpsSubmission

```json
{
  "name": "WpsSubmission",
  "kind": "entity",
  "description": "One attempt to submit a WPS file to Mudad, a bank, or the manual portal, with the authority response and evidence.",
  "identity": ["submission_id"],
  "fields": [
    {"name": "submission_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "wps_file_id", "type": "ref(WpsFile)", "required": true},
    {"name": "channel", "type": "enum(MUDAD|BANK|MANUAL_PORTAL)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": true},
    {"name": "submitted_by", "type": "uuid", "required": true},
    {"name": "authority_reference", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Submitted|Accepted|PartiallyAccepted|Rejected)", "required": true},
    {"name": "accepted_count", "type": "int", "required": true},
    {"name": "rejected_count", "type": "int", "required": true},
    {"name": "rejection_reasons", "type": "array(object{line_number int, code string(20), message string(300)})", "required": true},
    {"name": "response_received_at", "type": "datetime", "required": false},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false}
  ],
  "invariants": [
    "accepted_count + rejected_count <= file line_count",
    "status = Rejected implies rejected_count > 0 and rejection_reasons is not empty",
    "status = Accepted implies rejected_count = 0",
    "submission attempts for one wps_file_id are ordered by submitted_at"
  ],
  "lifecycle": "SRC-SM-005"
}
```

#### 2.1.12 WpsComplianceSnapshot

```json
{
  "name": "WpsComplianceSnapshot",
  "kind": "entity",
  "description": "The calculated WPS compliance position of an establishment for one payroll period, including the eligible population, exclusions, ratios, and threshold result.",
  "identity": ["snapshot_id"],
  "fields": [
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "payroll_period", "type": "string(7)", "required": true},
    {"name": "gosi_registered_employee_count", "type": "int", "required": true},
    {"name": "excluded_counts", "type": "object{new_expat int, outside_kingdom int, court_case int, not_gosi_registered int, saudi_not_full_month int, other int}", "required": true},
    {"name": "eligible_employee_count", "type": "int", "required": true},
    {"name": "paid_employee_count", "type": "int", "required": true},
    {"name": "employee_compliance_ratio", "type": "rate", "required": true},
    {"name": "wage_due_total", "type": "money", "required": true},
    {"name": "wage_paid_total", "type": "money", "required": true},
    {"name": "wage_compliance_ratio", "type": "rate", "required": true},
    {"name": "governing_metric", "type": "enum(EMPLOYEE_COUNT|WAGE_AMOUNT)", "required": true},
    {"name": "threshold", "type": "rate", "required": true},
    {"name": "compliant", "type": "bool", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false}
  ],
  "invariants": [
    "eligible_employee_count = gosi_registered_employee_count - SUM(excluded_counts)",
    "eligible_employee_count >= 0 and paid_employee_count <= eligible_employee_count",
    "employee_compliance_ratio = paid_employee_count / eligible_employee_count when eligible_employee_count > 0, else 0",
    "wage_compliance_ratio = wage_paid_total / wage_due_total when wage_due_total > 0, else 0",
    "compliant = (governing metric ratio >= threshold)",
    "0 <= employee_compliance_ratio <= 1 and 0 <= wage_compliance_ratio <= 1"
  ],
  "lifecycle": "SRC-SM-012"
}
```

#### 2.1.13 WpsComplianceEvent

```json
{
  "name": "WpsComplianceEvent",
  "kind": "entity",
  "description": "A recorded WPS violation, penalty, or service-suspension risk with its severity, amount, authority reference, and resolution.",
  "identity": ["event_id"],
  "fields": [
    {"name": "event_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "event_type", "type": "enum(LATE_FILE|LATE_PAYMENT|UNDERPAYMENT|ZERO_OR_NEGATIVE|DEDUCTION_CAP_BREACH|WAGE_INCREASE_BREACH|BASIC_WAGE_MISMATCH|DUPLICATE_PAYMENT|MISSING_IDENTITY|NON_COMPLIANCE_RATIO|SERVICE_SUSPENSION|PENALTY_ASSESSED)", "required": true},
    {"name": "payroll_period", "type": "string(7)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": false},
    {"name": "detected_at", "type": "datetime", "required": true},
    {"name": "severity", "type": "enum(Low|Medium|High|Critical)", "required": true},
    {"name": "amount", "type": "money", "required": false, "description": "Penalty or underpayment amount when the event has a monetary value."},
    {"name": "months_in_arrears", "type": "int", "required": false},
    {"name": "authority_reference", "type": "string(60)", "required": false},
    {"name": "status", "type": "enum(Open|UnderReview|Resolved|Escalated|Waived)", "required": true},
    {"name": "resolution_notes", "type": "string(500)", "required": false},
    {"name": "resolved_by", "type": "uuid", "required": false},
    {"name": "resolved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "amount, when present, >= 0",
    "status IN (Resolved, Waived) implies resolution_notes is present and resolved_by is present",
    "event_type = SERVICE_SUSPENSION implies months_in_arrears >= configured suspension threshold",
    "event_type = PENALTY_ASSESSED implies amount is present"
  ],
  "lifecycle": "SRC-SM-009"
}
```

#### 2.1.14 EosbEntitlement

```json
{
  "name": "EosbEntitlement",
  "kind": "aggregate_root",
  "description": "The calculated end-of-service benefit for one employee at a termination or assessment date, with service, last wage, tier split, resignation factor, and rule-pack evidence.",
  "identity": ["entitlement_id"],
  "fields": [
    {"name": "entitlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "service_end_date", "type": "date", "required": true},
    {"name": "termination_reason_category", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|CONTRACT_EXPIRY|FORCE_MAJEURE|DEATH|MARRIAGE_CHILDBIRTH|OTHER)", "required": true},
    {"name": "last_wage", "type": "object{basic_wage money, housing_allowance money, other_included_amounts money, excluded_commission_amount money, currency string(3)}", "required": true},
    {"name": "service_complete_months", "type": "int", "required": true},
    {"name": "partial_month_fraction", "type": "decimal(12,6)", "required": true},
    {"name": "service_months", "type": "decimal(12,6)", "required": true},
    {"name": "first_tier_months", "type": "decimal(12,6)", "required": true, "description": "Months in the first five years: MIN(service_months, 60)."},
    {"name": "second_tier_months", "type": "decimal(12,6)", "required": true, "description": "Months after five years: MAX(service_months - 60, 0)."},
    {"name": "entitlement_months", "type": "decimal(12,6)", "required": true},
    {"name": "gross_eosb", "type": "money", "required": true},
    {"name": "resignation_factor", "type": "rate", "required": true},
    {"name": "factor_reason", "type": "enum(NONE|UNDER_TWO_YEARS|TWO_TO_FIVE|FIVE_TO_TEN|TEN_OR_MORE|EXCEPTION_FULL|TERMINATION)", "required": true},
    {"name": "net_eosb", "type": "money", "required": true},
    {"name": "computed_as_of", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Reviewed|Approved|Settled|Superseded)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "calculation_basis", "type": "object{wage_inclusions string(300), day_count_basis string(40), article_reference string(60)}", "required": true}
  ],
  "invariants": [
    "service_end_date >= service_start_date",
    "service_months = service_complete_months + partial_month_fraction",
    "first_tier_months = MIN(service_months, 60)",
    "second_tier_months = MAX(service_months - 60, 0)",
    "first_tier_months + second_tier_months = service_months",
    "entitlement_months >= 0",
    "gross_eosb.amount = last_wage_total * (first_tier_months * 0.5 + second_tier_months * 1.0) / 12, rounded once to SAR minor units",
    "net_eosb.amount = gross_eosb.amount * resignation_factor, rounded once to SAR minor units",
    "resignation_factor is one of the configured tier factors and factor_reason explains the choice"
  ],
  "lifecycle": "SRC-SM-006"
}
```

#### 2.1.15 EosbAccrual

```json
{
  "name": "EosbAccrual",
  "kind": "entity",
  "description": "The monthly EOSB accrual for one employee, used for liability reporting and roll-forward evidence; the accrual is a management estimate, while the entitlement at settlement uses the last wage.",
  "identity": ["accrual_id"],
  "fields": [
    {"name": "accrual_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "payroll_period", "type": "string(7)", "required": true},
    {"name": "wage_basis", "type": "money", "required": true, "description": "Current monthly wage used for the accrual estimate."},
    {"name": "service_years_at_period_end", "type": "decimal(12,6)", "required": true},
    {"name": "monthly_accrual", "type": "money", "required": true},
    {"name": "opening_accrued", "type": "money", "required": true},
    {"name": "closing_accrued", "type": "money", "required": true},
    {"name": "status", "type": "enum(Calculated|Reviewed|Closed)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "monthly_accrual.amount = ROUND_HALF_UP(wage_basis.amount * accrual_rate / 12, 2), where accrual_rate is 0.5 in the first five years and 1.0 thereafter",
    "closing_accrued.amount = opening_accrued.amount + monthly_accrual.amount",
    "at most one accrual per employee_id and payroll_period"
  ],
  "lifecycle": "SRC-SM-013"
}
```

#### 2.1.16 EosbSettlement

```json
{
  "name": "EosbSettlement",
  "kind": "entity",
  "description": "The approved payment of an EOSB entitlement through payroll, with its payment method, reference, and evidence.",
  "identity": ["settlement_id"],
  "fields": [
    {"name": "settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "entitlement_id", "type": "ref(EosbEntitlement)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "settlement_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "adjustment_amount", "type": "money", "required": false, "description": "Approved adjustment with reason, for example a court order or correction."},
    {"name": "adjustment_reason", "type": "string(300)", "required": false},
    {"name": "payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|PAYROLL_OFF_CYCLE)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Paid|Reversed)", "required": true},
    {"name": "payment_reference", "type": "string(40)", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false},
    {"name": "final_settlement_id", "type": "ref(FinalSettlement)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount = entitlement.net_eosb.amount + COALESCE(adjustment_amount.amount, 0)",
    "adjustment_amount, when present, requires adjustment_reason",
    "status = Paid implies payment_reference and paid_at are present",
    "at most one non-Reversed settlement per entitlement_id"
  ],
  "lifecycle": "SRC-SM-007"
}
```

#### 2.1.17 FinalSettlement

```json
{
  "name": "FinalSettlement",
  "kind": "aggregate_root",
  "description": "The leaver statement that combines EOSB, payroll-supplied entitlements, notice, other earnings, and deductions into a net amount handed to payroll for payment and posting.",
  "identity": ["final_settlement_id"],
  "fields": [
    {"name": "final_settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "termination_date", "type": "date", "required": true},
    {"name": "last_working_day", "type": "date", "required": true},
    {"name": "reason_category", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|CONTRACT_EXPIRY|FORCE_MAJEURE|DEATH|MARRIAGE_CHILDBIRTH|OTHER)", "required": true},
    {"name": "components", "type": "array(object{component_type enum(EOSB|LEAVE_PAYOUT|NOTICE_PAY|NOTICE_SHORTFALL|OTHER_EARNING|LOAN_DEDUCTION|ADVANCE_DEDUCTION|GOSI_ADJUSTMENT|WPS_ADJUSTMENT|OTHER_DEDUCTION), amount money, source enum(SRC|PYR|HRS|MANUAL), evidence_ref string(40), note string(200)})", "required": true, "min_items": 1},
    {"name": "eosb_component", "type": "money", "required": true},
    {"name": "total_earnings", "type": "money", "required": true},
    {"name": "total_deductions", "type": "money", "required": true},
    {"name": "net_settlement", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Reviewed|Approved|HandedOff|Settled|Cancelled)", "required": true},
    {"name": "handoff_reference", "type": "string(40)", "required": false},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "currency = 'SAR'",
    "eosb_component.amount = the approved EosbEntitlement.net_eosb for the leaver",
    "total_earnings.amount = SUM(components where component_type IN (EOSB, LEAVE_PAYOUT, NOTICE_PAY, OTHER_EARNING))",
    "total_deductions.amount = SUM(components where component_type IN (NOTICE_SHORTFALL, LOAN_DEDUCTION, ADVANCE_DEDUCTION, GOSI_ADJUSTMENT, WPS_ADJUSTMENT, OTHER_DEDUCTION))",
    "net_settlement.amount = total_earnings.amount - total_deductions.amount",
    "status = Approved implies approved_by <> prepared_by",
    "status IN (HandedOff, Settled) implies handoff_reference is present"
  ],
  "lifecycle": "SRC-SM-008"
}
```

#### 2.1.18 QiwaContract

```json
{
  "name": "QiwaContract",
  "kind": "aggregate_root",
  "description": "The employment contract as registered and authenticated on Qiwa, with its terms, status, work-permit link, and change history.",
  "identity": ["qiwa_contract_id"],
  "fields": [
    {"name": "qiwa_contract_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "contract_type", "type": "enum(FIXED_TERM|INDEFINITE)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": false},
    {"name": "job_title", "type": "string(100)", "required": true},
    {"name": "occupation_code", "type": "string(10)", "required": true},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "housing_allowance", "type": "money", "required": true},
    {"name": "other_allowances", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Registered|Authenticated|Rejected|Expired|Terminated)", "required": true},
    {"name": "qiwa_reference", "type": "string(40)", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "authenticated_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false},
    {"name": "work_permit_reference", "type": "string(40)", "required": false},
    {"name": "last_status_check_at", "type": "datetime", "required": false},
    {"name": "change_history", "type": "array(object{effective_date date, change_type string(40), summary string(200), qiwa_reference string(40)})", "required": true}
  ],
  "invariants": [
    "contract_type = FIXED_TERM implies end_date is present and after start_date",
    "status IN (Authenticated, Registered) implies qiwa_reference is present",
    "status = Authenticated implies authenticated_at is present",
    "status = Rejected implies rejection_reason is present",
    "basic_wage, housing_allowance, and other_allowances are non-negative",
    "one active contract per employee_id and establishment_id for any date"
  ],
  "lifecycle": "SRC-SM-014"
}
```

#### 2.1.19 NitaqatSnapshot

```json
{
  "name": "NitaqatSnapshot",
  "kind": "entity",
  "description": "An immutable point-in-time Nitaqat measurement for an establishment: weighted Saudi and total counts, Saudization percentage, target, and band.",
  "identity": ["snapshot_id"],
  "fields": [
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "establishment_id", "type": "ref(SaudiEstablishment)", "required": true},
    {"name": "period", "type": "string(7)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "activity_code", "type": "string(10)", "required": true},
    {"name": "size_band_code", "type": "string(20)", "required": true},
    {"name": "counts", "type": "object{saudi_full_weight int, saudi_half_weight int, saudi_zero_weight int, non_saudi int}", "required": true},
    {"name": "weighted_saudi_count", "type": "decimal(12,4)", "required": true},
    {"name": "weighted_total_count", "type": "decimal(12,4)", "required": true},
    {"name": "saudization_percentage", "type": "rate", "required": true},
    {"name": "target_percentage", "type": "rate", "required": true},
    {"name": "band", "type": "enum(PLATINUM|HIGH_GREEN|MID_GREEN|LOW_GREEN|RED|UNCLASSIFIED)", "required": true},
    {"name": "compliant", "type": "bool", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "evidence_ref", "type": "ref(RegulatoryEvidence)", "required": false},
    {"name": "calculated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "weighted_saudi_count = saudi_full_weight * 1.0 + saudi_half_weight * 0.5 + saudi_zero_weight * 0.0",
    "weighted_total_count = weighted_saudi_count + non_saudi * 1.0",
    "saudization_percentage = weighted_saudi_count / weighted_total_count * 100 when weighted_total_count > 0, else 0",
    "target_percentage and band come from the SaudizationTarget for the activity and size band",
    "compliant = (saudization_percentage >= target_percentage)",
    "snapshot is immutable after calculated_at"
  ],
  "lifecycle": "SRC-SM-015"
}
```

#### 2.1.20 SaudizationTarget

```json
{
  "name": "SaudizationTarget",
  "kind": "aggregate_root",
  "description": "The effective-dated Nitaqat target and band thresholds for an activity and establishment size band, with the wage weights used to count Saudi employees.",
  "identity": ["target_id"],
  "fields": [
    {"name": "target_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "activity_code", "type": "string(10)", "required": true},
    {"name": "size_band_code", "type": "string(20)", "required": true},
    {"name": "employee_count_min", "type": "int", "required": true},
    {"name": "employee_count_max", "type": "int", "required": true},
    {"name": "period_from", "type": "date", "required": true},
    {"name": "period_to", "type": "date", "required": false},
    {"name": "target_percentage", "type": "rate", "required": true},
    {"name": "band_thresholds", "type": "array(object{band enum(PLATINUM|HIGH_GREEN|MID_GREEN|LOW_GREEN|RED), min_percentage rate})", "required": true, "min_items": 5},
    {"name": "weight_rules", "type": "array(object{salary_from money, salary_to money, weight rate})", "required": true, "min_items": 1},
    {"name": "averaging_months", "type": "int", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Active|Superseded)", "required": true},
    {"name": "rule_pack_id", "type": "ref(SaudiRulePack)", "required": true},
    {"name": "source_reference", "type": "string(200)", "required": true}
  ],
  "invariants": [
    "employee_count_min <= employee_count_max",
    "band_thresholds are ordered PLATINUM > HIGH_GREEN > MID_GREEN > LOW_GREEN > RED and RED.min_percentage = 0",
    "weight_rules salary ranges do not overlap and weights are between 0 and 1",
    "at most one Active target per activity_code, size_band_code, and date",
    "target_percentage is expressed as a percentage number, for example 28.00 for 28 percent"
  ],
  "lifecycle": "SRC-SM-001"
}
```

#### 2.1.21 RegulatoryEvidence

```json
{
  "name": "RegulatoryEvidence",
  "kind": "entity",
  "description": "Immutable proof of a regulatory submission, response, payment, certificate, or manual filing, retained for audit and authority inquiry.",
  "identity": ["evidence_id"],
  "fields": [
    {"name": "evidence_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(GOSI_FILING|GOSI_PAYMENT|WPS_FILE|WPS_SUBMISSION|EOSB_SETTLEMENT|QIWA_CONTRACT|NITAQAT_SNAPSHOT|RULE_PACK|OTHER)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "evidence_type", "type": "enum(SUBMISSION_RECEIPT|ACCEPTANCE|REJECTION|PAYMENT_RECEIPT|CERTIFICATE|MANUAL_UPLOAD|AUTHORITY_LETTER|SCREEN_CAPTURE)", "required": true},
    {"name": "channel", "type": "enum(API|MUDAD|GOSI_PORTAL|QIWA|BANK|MANUAL)", "required": true},
    {"name": "reference", "type": "string(80)", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "file_ref", "type": "string(200)", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "uploaded_by", "type": "uuid", "required": true},
    {"name": "verification_status", "type": "enum(Unverified|Verified|Disputed)", "required": true},
    {"name": "retention_until", "type": "date", "required": true},
    {"name": "notes", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "file_ref and content_hash are immutable after verification_status = Verified",
    "retention_until >= received_at + configured evidence retention period",
    "object_type and object_id identify an existing object in this module"
  ],
  "lifecycle": "SRC-SM-016"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned elsewhere. SRC stores a snapshot at the point
stated; later changes at the source do not rewrite a submitted filing, a locked WPS file, or an
approved settlement. *(Shared definition, locally restated: a snapshot is business evidence, not a
cache.)*

#### 2.2.1 PayrollRunView

```json
{
  "name": "PayrollRunView",
  "owner": "Payroll module (external to this module)",
  "purpose": "Identify the committed Saudi payroll run whose results SRC must make compliant, and confirm its control totals.",
  "fields": [
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Committed|Paid|Reversed|Closed)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "totals", "type": "object{gross_amount money, deduction_amount money, net_amount money, employee_count int}", "required": true},
    {"name": "committed_at", "type": "datetime", "required": false}
  ],
  "freshness": "Read after the payroll run reaches Committed and again before WPS file approval; a later reversal is a new version.",
  "fallback": "If Payroll is unavailable, SRC accepts a manual payroll extract with the same fields, records the source as MANUAL_EXTRACT, and requires compliance-officer approval before filing."
}
```

#### 2.2.2 PayrollEmployeeView

```json
{
  "name": "PayrollEmployeeView",
  "owner": "Payroll module (external to this module)",
  "purpose": "Supply the per-employee wage components, deductions, net pay, and payment reference needed for GOSI, WPS, and settlement calculations.",
  "fields": [
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "employee_name", "type": "string(160)", "required": true},
    {"name": "identity_type", "type": "enum(NATIONAL_ID|IQAMA|PASSPORT|GCC_ID)", "required": true},
    {"name": "identity_number_masked", "type": "string(20)", "required": true},
    {"name": "basic_wage", "type": "money", "required": true},
    {"name": "housing_allowance", "type": "money", "required": true},
    {"name": "other_allowances", "type": "array(object{code string(20), amount money})", "required": true},
    {"name": "deductions", "type": "array(object{code string(20), amount money, category enum(GOSI|LOAN|ADVANCE|DISCIPLINARY|ABSENCE|OTHER)})", "required": true},
    {"name": "net_pay", "type": "money", "required": true},
    {"name": "bank_account_ref", "type": "string(40)", "required": true},
    {"name": "iban_masked", "type": "string(34)", "required": true},
    {"name": "payment_reference", "type": "string(40)", "required": false},
    {"name": "payment_status", "type": "enum(Pending|SentToBank|Settled|Failed|Returned)", "required": true},
    {"name": "cost_center_id", "type": "uuid", "required": false}
  ],
  "freshness": "Read at WPS file assembly and at GOSI calculation; the file keeps the values it used.",
  "fallback": "If unavailable, the manual payroll extract supplies the same fields per employee and is approved by the Payroll Manager."
}
```

#### 2.2.3 EmploymentContractView

```json
{
  "name": "EmploymentContractView",
  "owner": "Human Resources module (optional, external to this module)",
  "purpose": "Supply nationality, identity, contract, service, Qiwa link, and absence facts that determine classification and WPS eligibility.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "nationality_category", "type": "enum(SAUDI|GCC|EXPATRIATE)", "required": true},
    {"name": "nationality_code", "type": "string(2)", "required": true},
    {"name": "identity_type", "type": "enum(NATIONAL_ID|IQAMA|PASSPORT|GCC_ID)", "required": true},
    {"name": "identity_number_masked", "type": "string(20)", "required": true},
    {"name": "contract_type", "type": "enum(FIXED_TERM|INDEFINITE)", "required": true},
    {"name": "contract_start_date", "type": "date", "required": true},
    {"name": "contract_end_date", "type": "date", "required": false},
    {"name": "job_title", "type": "string(100)", "required": true},
    {"name": "occupation_code", "type": "string(10)", "required": true},
    {"name": "service_start_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "termination_reason_category", "type": "enum(RESIGNATION|EMPLOYER_TERMINATION|CONTRACT_EXPIRY|FORCE_MAJEURE|DEATH|MARRIAGE_CHILDBIRTH|OTHER)", "required": false},
    {"name": "qiwa_reference", "type": "string(40)", "required": false},
    {"name": "work_permit_expiry_date", "type": "date", "required": false},
    {"name": "iqama_expiry_date", "type": "date", "required": false},
    {"name": "outside_kingdom_from", "type": "date", "required": false},
    {"name": "outside_kingdom_to", "type": "date", "required": false},
    {"name": "court_case_reference", "type": "string(60)", "required": false}
  ],
  "freshness": "Received on hire, contract change, leave, and termination; snapshotted onto the classification and the WPS file.",
  "fallback": "Without HRS, SRC maintains the same fields on SaudiEmployeeProfile with HRS-administrator approval; Qiwa contract data is entered from the portal response."
}
```

#### 2.2.4 BankAccountView

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank module (optional, external to this module)",
  "purpose": "Identify the employer bank account used for GOSI payments and confirm the payee account data used by the wage file.",
  "fields": [
    {"name": "bank_account_ref", "type": "string(40)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "account_name", "type": "string(120)", "required": true},
    {"name": "masked_number", "type": "string(34)", "required": true},
    {"name": "iban", "type": "string(34)", "required": false},
    {"name": "status", "type": "enum(Active|Blocked|Closed)", "required": true},
    {"name": "verification_status", "type": "enum(Unverified|Verified|Failed)", "required": true}
  ],
  "freshness": "Read at payment instruction and before WPS file approval; payment evidence keeps the account reference.",
  "fallback": "Without CSB, SRC records the account reference on SaudiEstablishment and accepts a manual payment receipt as evidence."
}
```

#### 2.2.5 LedgerRegulatoryView

```json
{
  "name": "LedgerRegulatoryView",
  "owner": "General Ledger module (optional, external to this module)",
  "purpose": "Label regulatory amounts with the ledger's account purposes and dimensions for report reconciliation, without SRC posting anything.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "account_purposes", "type": "array(object{purpose string(40), label string(100)})", "required": true},
    {"name": "dimensions", "type": "array(object{dimension_code string(20), value_code string(20), label string(100)})", "required": true},
    {"name": "current_period_status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true}
  ],
  "freshness": "Read when a statutory evidence pack or reconciliation report is produced; never at calculation time.",
  "fallback": "Without GNL, reports show amounts without account-purpose or dimension labels; calculations, filings, and compliance results are unaffected."
}
```

#### 2.2.6 GosiAuthorityView

```json
{
  "name": "GosiAuthorityView",
  "owner": "GOSI (external authority)",
  "purpose": "Represent the authority's registration, contribution, acceptance, and rejection facts for an establishment or employee.",
  "fields": [
    {"name": "gosi_establishment_number", "type": "string(20)", "required": true},
    {"name": "employee_registration_status", "type": "enum(Registered|NotRegistered|Suspended|Deregistered)", "required": true},
    {"name": "registered_wage", "type": "object{basic_wage money, housing_allowance money, effective_from date}", "required": false},
    {"name": "statement_lines", "type": "array(object{contribution_month string(7), employee_amount money, employer_amount money, total_amount money})", "required": false},
    {"name": "response_code", "type": "string(20)", "required": false},
    {"name": "response_message", "type": "string(300)", "required": false},
    {"name": "certificate_reference", "type": "string(40)", "required": false}
  ],
  "freshness": "Read at registration, before filing, and after submission; the response is stored as RegulatoryEvidence.",
  "fallback": "Without electronic connectivity, the PRO uploads the GOSI receipt or statement and SRC records the authority reference and status manually."
}
```

#### 2.2.7 MudadAuthorityView

```json
{
  "name": "MudadAuthorityView",
  "owner": "Mudad / Wage Protection Program (external authority)",
  "purpose": "Represent the authority's file acceptance, line rejection, compliance, penalty, and suspension facts.",
  "fields": [
    {"name": "unified_establishment_number", "type": "string(20)", "required": true},
    {"name": "file_reference", "type": "string(40)", "required": true},
    {"name": "file_status", "type": "enum(Received|Accepted|PartiallyAccepted|Rejected)", "required": true},
    {"name": "accepted_count", "type": "int", "required": true},
    {"name": "rejected_count", "type": "int", "required": true},
    {"name": "rejections", "type": "array(object{line_reference string(40), code string(20), message string(300)})", "required": true},
    {"name": "compliance_ratio", "type": "rate", "required": false},
    {"name": "penalty_notices", "type": "array(object{notice_reference string(40), amount money, period string(7)})", "required": false},
    {"name": "suspension_status", "type": "enum(None|Partial|Full)", "required": false}
  ],
  "freshness": "Read after each submission and at compliance reporting; the response is stored as RegulatoryEvidence.",
  "fallback": "Without Mudad connectivity, the PRO uploads the file through the bank or portal and records the acceptance report, rejection list, and compliance status manually."
}
```

#### 2.2.8 QiwaAuthorityView

```json
{
  "name": "QiwaAuthorityView",
  "owner": "Qiwa (external authority)",
  "purpose": "Represent the authority's contract registration, authentication, rejection, and establishment-status facts.",
  "fields": [
    {"name": "qiwa_reference", "type": "string(40)", "required": true},
    {"name": "employee_identity_masked", "type": "string(20)", "required": true},
    {"name": "contract_status", "type": "enum(Submitted|Registered|Authenticated|Rejected|Expired|Terminated)", "required": true},
    {"name": "authenticated_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(300)", "required": false},
    {"name": "establishment_status", "type": "enum(Active|Inactive|Suspended)", "required": true},
    {"name": "work_permit_status", "type": "enum(Valid|Expired|NotRequired|Pending)", "required": true}
  ],
  "freshness": "Read at contract registration, at each WPS file assembly, and on a configured periodic check.",
  "fallback": "Without Qiwa connectivity, the HRS Administrator enters the contract reference and status from the portal, and the PRO uploads the confirmation as evidence."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Ownership and retention rule |
|---|---|---|
| `SaudiRulePack` → `GosiTrack`, `SaudizationTarget` | One pack to many configuration records | The pack is the version; tracks and targets are immutable once Active. |
| `SaudiEstablishment` → `SaudiEmployeeProfile` | One establishment to many profiles | A profile has one current establishment; transfers create a new profile history entry, never a silent overwrite. |
| `SaudiEmployeeProfile` → `WorkerClassification` | One profile to many effective-dated classifications | At most one Approved classification applies on any date; prior classifications remain visible. |
| `SaudiEmployeeProfile` → `GosiRegistration` | One profile to many registration requests | A rejected request is retained; a new request supersedes rather than edits it. |
| `SaudiEmployeeProfile` → `GosiContribution` | One profile to many monthly contributions | One non-reversed REGULAR contribution per month; retro and amendment contributions link to the original. |
| `GosiFiling` → `GosiContribution` | One filing to many contributions | A contribution may belong to only one non-amended filing for its month. |
| `WpsFile` → `WpsFileLine` | One file to many lines | Lines are immutable once the file is Locked; a correction creates a new file that supersedes the old one. |
| `WpsFile` → `WpsSubmission` | One file to many submission attempts | Every attempt is retained; the latest accepted attempt governs evidence. |
| `WpsFile` → `WpsComplianceSnapshot` | One or more files to one period snapshot | The snapshot uses the accepted file and the GOSI-registered population at the period. |
| `WpsComplianceEvent` → `SaudiEstablishment` | Many events to one establishment | Events remain open until reviewed; resolution never deletes the event. |
| `SaudiEmployeeProfile` → `EosbEntitlement` | One profile to many entitlements | Each termination or assessment creates an entitlement; only one can be Settled. |
| `EosbEntitlement` → `EosbSettlement` | One entitlement to at most one active settlement | Reversal retains the original settlement and the reversal reason. |
| `EosbEntitlement` → `FinalSettlement` | One entitlement to one final settlement | The final settlement references the EOSB component and adds payroll-supplied components. |
| `SaudiEmployeeProfile` → `EosbAccrual` | One profile to one accrual per period | Accruals form a roll-forward chain; a period is never recalculated after close without a new version. |
| `SaudiEmployeeProfile` → `QiwaContract` | One profile to many contract versions | Contract changes append to `change_history`; an authenticated contract is not overwritten. |
| `SaudiEstablishment` → `NitaqatSnapshot` | One establishment to many period snapshots | A snapshot is immutable and is the evidence for the band reported in that period. |
| `SaudizationTarget` → `NitaqatSnapshot` | One target to many snapshots | The snapshot records the target and threshold values used, even after the target is superseded. |
| `RegulatoryEvidence` → any owned object | Many evidence records to one object | Evidence is immutable after verification and is retained independently of the object's operational status. |

### 2.4 State Machines and Lifecycles

Statuses are business states. A status change is caused by a named business event, never by opening a
screen. Terminal states are stated explicitly. No transition rewrites a submitted filing, a locked
WPS file, verified evidence, or a settled entitlement.

#### 2.4.1 SRC-SM-001 — Rule configuration lifecycle

Covers `SaudiRulePack`, `GosiTrack`, and `SaudizationTarget`. A configuration record moves from a
draft proposal to an approved, effective version, and is superseded rather than edited.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for review | All required parameters present; source references recorded; no overlap with another Active version for the same code and date | InReview | Review task raised; change summary recorded |
| InReview | Return for correction | Reviewer finds a missing, unsupported, or inconsistent parameter | Draft | Review comments retained |
| InReview | Approve | Legal review status is Cleared or NotRequired; approver is not the preparer | Approved | Approval evidence stored; activation date recorded |
| Approved | Activate | Effective-from date reached; no conflicting Active version | Active | Prior Active version for the same code becomes Superseded; event `evt.src.rule_pack.activated` published |
| Active | Supersede | A replacement version is activated | Superseded | Existing calculations and filings keep their original pack reference |
| Active or Superseded | Retire | No calculation, filing, or report requires the version for a future period | Retired | Version remains readable as evidence |

#### 2.4.2 SRC-SM-002 — GOSI contribution lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Employee has an Approved classification; wage base complete; a single Active rule pack covers the contribution month | Calculated | Branch amounts and totals stored; calculation event published |
| Calculated | Review | Reviewer is not the preparer | Reviewed | Review evidence stored |
| Reviewed | Include in filing | Filing for the establishment and month is Prepared | Filed | `filing_id` attached; contribution becomes read-only except for reversal |
| Filed | Record payment | Filing is Paid | Paid | Payment reference copied; no recalculation |
| Calculated or Reviewed or Filed | Reverse for correction | An approved amendment or classification correction exists | Reversed | `reverses_contribution_id` set; corrected contribution created separately |

#### 2.4.3 SRC-SM-003 — GOSI filing lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Prepare | Every contribution for the establishment and month is Reviewed; totals reconcile | Prepared | Filing reference assigned; totals frozen |
| Prepared | Submit | Approver is not the preparer; due date not passed or late-filing reason recorded | Submitted | Submission timestamp and authority reference stored |
| Submitted | Accept | Authority returns an acceptance reference | Accepted | Acceptance evidence stored; event published |
| Submitted | Reject | Authority returns a rejection reason | Rejected | Rejection stored; contributions return to Reviewed for correction |
| Rejected | Correct | Rejection reason resolved | Draft | Correction note required |
| Accepted | Pay | Payment executed and payment reference available | Paid | Payment evidence linked |
| Paid | Close | Reconciliation to bank and authority statement is complete | Closed | Period evidence pack sealed |
| Accepted or Paid | Amend | An approved correction changes the declared amount | Amended | New filing created and linked through `amendment_of_filing_id`; original retained |

#### 2.4.4 SRC-SM-004 — WPS file lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Validate | File has at least one line; every included line has passed the line rules or is explicitly excluded | Validated | Validation report stored; control totals recomputed |
| Validated | Approve | Approver is not the preparer; all critical rejections cleared | Approved | Approval evidence stored |
| Approved | Lock | Payroll run is Committed; file totals equal payroll totals within tolerance | Locked | Lines become immutable; file hash stored |
| Locked | Submit | Submission window open; evidence channel configured | Submitted | Submission attempt created |
| Submitted | Accept | Authority accepts the whole file | Accepted | Acceptance evidence stored; compliance snapshot recalculated |
| Submitted | Reject | Authority rejects the file or any line | Rejected | Rejection reasons stored; rejection events raised |
| Rejected or Accepted | Supersede | A corrected or supplementary file is approved and locked | Superseded | New file references `supersedes_file_id`; old file remains readable |

#### 2.4.5 SRC-SM-005 — WPS submission attempt

A submission attempt is an immutable record of one exchange with the authority. It has no reverse
transition.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Submitted | Authority accepts | Accepted count equals line count | Accepted | File status updated to Accepted |
| Submitted | Authority partially accepts | Accepted count is greater than zero and rejected count is greater than zero | PartiallyAccepted | Rejected lines raise events; a corrective file is prepared |
| Submitted | Authority rejects | Rejected count is greater than zero and accepted count is zero | Rejected | File status updated to Rejected; rejection event raised |

#### 2.4.6 SRC-SM-006 — EOSB entitlement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Service dates, termination category, and last-wage components are complete; rule pack resolved | Calculated | Gross EOSB, factor, and net EOSB stored |
| Calculated | Review | Reviewer is not the preparer | Reviewed | Review evidence stored |
| Reviewed | Approve | Legal Counsel confirmation present when the cause is disputed or an exception is applied | Approved | Entitlement becomes available for settlement |
| Approved | Settle | EOSB settlement is Paid | Settled | Settlement reference linked; event published |
| Calculated or Reviewed or Approved | Supersede | Service or wage correction approved | Superseded | New entitlement created; old one retained |

#### 2.4.7 SRC-SM-007 — EOSB settlement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Entitlement is Approved; amount equals entitlement plus approved adjustments | Approved | Approval evidence stored |
| Approved | Pay | Payment executed through payroll or treasury | Paid | Payment reference and evidence stored |
| Approved or Paid | Reverse | Payment failed or was recalled; reason recorded | Reversed | Original retained; entitlement returns to Approved if unpaid |

#### 2.4.8 SRC-SM-008 — Final settlement lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | EOSB entitlement is Approved; payroll-supplied components are complete; no duplicate final settlement exists | Calculated | Totals and net settlement stored |
| Calculated | Review | Reviewer is not the preparer | Reviewed | Review evidence stored |
| Reviewed | Approve | Approver authorized by §9.2 | Approved | Statement available for handoff |
| Approved | Hand off to payroll | Payroll accepts the settlement result | HandedOff | Handoff reference stored; event published |
| HandedOff | Settle | Payroll confirms payment | Settled | Payment reference linked |
| Approved | Cancel | Leaver is rehired or termination is withdrawn before handoff | Cancelled | Cancellation reason stored |

#### 2.4.9 SRC-SM-009 — WPS compliance event lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Start review | Assigned reviewer exists | UnderReview | Review owner recorded |
| UnderReview | Resolve | Evidence shows the violation is corrected or was not a violation | Resolved | Resolution notes, resolver, and timestamp stored |
| UnderReview | Escalate | Penalty, suspension, or repeated violation requires management or legal action | Escalated | Escalation recorded; deadline monitored |
| Escalated | Resolve | Corrective action completed or authority case closed | Resolved | Resolution evidence linked |
| Open or UnderReview | Waive | Compliance Officer and Legal Counsel approve a documented justification | Waived | Waiver reason and approvals stored |

#### 2.4.10 SRC-SM-010 — Establishment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Deactivate | No open WPS file or GOSI filing for a future period | Inactive | Establishment excluded from new calculations |
| Inactive | Reactivate | Registration identifiers revalidated | Active | Establishment available for new periods |
| Active or Inactive | Close | All filings closed and all employees transferred or terminated | Closed | Establishment becomes read-only |

#### 2.4.11 SRC-SM-011 — GOSI registration lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Identity and establishment data complete | Submitted | Submission timestamp stored |
| Submitted | Accept | Authority returns a registration reference | EvidencePending | GOSI reference stored; evidence task raised |
| EvidencePending | Attach evidence | Acceptance evidence is uploaded and verified | Accepted | Employee profile registration fields updated |
| Submitted | Reject | Authority returns a rejection reason | Rejected | Rejection stored; correction task raised |
| Rejected | Correct | Rejection reason resolved | Draft | Prior rejection retained |
| Draft | Cancel | Registration no longer required before submission | Cancelled | Cancellation reason stored |

#### 2.4.12 SRC-SM-012 — WPS compliance snapshot

A compliance snapshot is calculated once for an establishment and payroll period. It has no editable
state. Recalculation after a late payment or a corrected file creates a **new** snapshot with its own
identifier and calculation timestamp; the prior snapshot remains as evidence of what was known at the
time. The snapshot status is therefore `Calculated` from creation and never changes.

#### 2.4.13 SRC-SM-013 — EOSB accrual lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Calculated | Review | Accrual reconciles to the prior closing balance | Reviewed | Review evidence stored |
| Reviewed | Close | Payroll period is closed | Closed | Closing balance becomes the next period's opening balance |

A closed accrual is never edited. A correction is recorded as an adjustment in the next open period,
with the reason and the original period referenced.

#### 2.4.14 SRC-SM-014 — Qiwa contract lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit to Qiwa | Contract terms, identity, and establishment are complete | Submitted | Submission timestamp stored |
| Submitted | Register | Authority returns a contract reference | Registered | Qiwa reference stored |
| Registered | Authenticate | Both parties have authenticated | Authenticated | Authentication timestamp stored; employee becomes contract-compliant |
| Submitted | Reject | Authority returns a rejection reason | Rejected | Rejection reason stored |
| Rejected | Correct | Rejection reason resolved | Draft | Prior rejection retained |
| Authenticated | Expire | Fixed-term end date passed without renewal | Expired | WPS and payroll eligibility flag raised |
| Registered or Authenticated | Terminate | Employment ends | Terminated | Termination date stored; change history retained |

A material contract change after authentication is recorded as a new entry in `change_history` and,
where the authority requires re-authentication, a new contract version is submitted; the prior version
is retained as evidence.

#### 2.4.15 SRC-SM-015 — Nitaqat snapshot

A Nitaqat snapshot is a point-in-time measurement and has no lifecycle. It is created once per
establishment, period, and calculation run, is immutable thereafter, and is superseded only by a new
snapshot that explicitly references the earlier one in its evidence notes.

#### 2.4.16 SRC-SM-016 — Regulatory evidence lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Unverified | Verify | Uploader is not the verifier; file hash matches the stored artifact | Verified | Verifier and verification timestamp stored; content becomes immutable |
| Verified | Dispute | Authority or auditor contests the evidence | Disputed | Dispute reason and supporting letter linked |
| Disputed | Re-verify | Corrected artifact and authority confirmation received | Verified | New hash stored; prior version retained |

#### 2.4.17 SRC-SM-017 — Saudi employee profile lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Start leave | Approved leave or absence record | OnLeave | WPS eligibility recalculated if the employee is outside the Kingdom |
| OnLeave | Return | Return date reached and confirmed | Active | WPS eligibility restored from the return date |
| Active or OnLeave | Suspend | Work permit, Iqama, or contract status blocks lawful employment | Suspended | Payroll eligibility flag raised; compliance event opened |
| Suspended | Reinstate | Blocking condition resolved and evidenced | Active | Suspension lifted; event resolved |
| Active or OnLeave or Suspended | Terminate | Termination date reached | Terminated | Final settlement task raised; profile becomes read-only |

#### 2.4.18 SRC-SM-018 — Worker classification lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Proposed | Approve | Evidence supports nationality category, track, occupation, and establishment; approver is not the classifier | Approved | Prior Approved classification for the same date becomes Superseded |
| Proposed | Reject | Evidence is insufficient or contradicts the proposal | Rejected | Rejection reason stored |
| Approved | Supersede | A later classification is approved with an earlier or equal effective date | Superseded | Effective range closed; history retained |

### 2.5 Key Invariants

Invariants hold after every committed business transaction. "Entry" means when the object is created
or changed; "submission" means before authority content leaves the module; "continuous" means on every
read or report.

| ID | Invariant | Checked |
|---|---|---|
| SRC-INV-001 | Every calculated GOSI amount is produced under exactly one Active rule pack whose effective range contains the contribution month. | Entry and recalculation |
| SRC-INV-002 | At most one Approved worker classification applies to an employee on any calendar date. | Entry and classification approval |
| SRC-INV-003 | `contributory_wage = MIN(basic_wage + housing_allowance + other_included_amounts, capped_wage)` and never exceeds the configured cap. | Calculation |
| SRC-INV-004 | For every contribution, `total_contribution = employee_total + employer_total`, and each total equals the sum of its branch amounts. | Calculation and filing |
| SRC-INV-005 | A GOSI filing's totals equal the sum of its attached contributions, and at most one non-amended filing exists per establishment and contribution month. | Filing preparation and submission |
| SRC-INV-006 | For every WPS line, `net_pay = basic_wage + housing_allowance + other_allowances - total_deductions`, and the file totals equal the sums of the lines. | Validation, lock, and submission |
| SRC-INV-007 | No included WPS line has a zero or negative net pay, and no WPS amount detail is negative. | Validation |
| SRC-INV-008 | Every included WPS line carries a national ID, Iqama, or GCC ID and a verified bank account reference. | Validation |
| SRC-INV-009 | A WPS file contains at most one included line per employee for the payroll period; a second payment in the same month is excluded as a duplicate. | Validation |
| SRC-INV-010 | `eligible_employee_count = gosi_registered_employee_count - SUM(excluded_counts)` and the compliance result uses the configured governing metric and threshold. | Snapshot calculation |
| SRC-INV-011 | `service_months = first_tier_months + second_tier_months`, `first_tier_months = MIN(service_months, 60)`, and `second_tier_months = MAX(service_months - 60, 0)`. | EOSB calculation |
| SRC-INV-012 | The resignation factor is taken from the resignation tier or a documented statutory exception; a termination never receives a resignation reduction. | EOSB calculation and approval |
| SRC-INV-013 | `closing_accrued = opening_accrued + monthly_accrual` for every employee and period, and the next period's opening equals the prior closing. | Accrual and close |
| SRC-INV-014 | `net_settlement = total_earnings - total_deductions`, and the EOSB component equals the approved entitlement. | Final settlement approval |
| SRC-INV-015 | The WPS population reconciles to the GOSI-registered population: every registered employee is either included or carries one explicit exclusion reason. | WPS assembly and compliance |
| SRC-INV-016 | `saudization_percentage = weighted_saudi_count / weighted_total_count * 100`, and the band follows the configured threshold table. | Snapshot calculation |
| SRC-INV-017 | Verified regulatory evidence is immutable, and every submission, rejection, payment, and settlement has evidence or an explicit evidence-pending task. | Continuous |
| SRC-INV-018 | SRC produces no journal and no account posting; every calculated amount leaves the module as a calculation result for PYR or as authority-facing content. | Continuous |
| SRC-INV-019 | Statutory amounts are in SAR only; no addition or comparison of different currencies occurs in this module. | Calculation and report |
| SRC-INV-020 | An employee without an Authenticated Qiwa contract is flagged before WPS inclusion; the configured severity decides whether the line is blocked or warned. | WPS assembly |

---

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Rules,
calculations, algorithms, interfaces, and configuration are referenced by their local identifiers.
Priorities use MoSCoW.

### 3.1 Rule Packs and Effective Dating

#### SRC-FR-001 — Maintain effective-dated Saudi rule packs

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Payroll Manager
- **Statement:** The module shall maintain versioned Saudi rule packs whose parameters carry explicit
  effective-from and effective-to dates, and shall reject a pack that overlaps another Active pack
  with the same pack code for any date.
- **Preconditions:** The parameter codes exist in the module's configuration catalogue; the source
  reference for each changed value is recorded.
- **Trigger:** Publication of a Saudi regulatory change or the scheduled annual rule review.
- **Inputs:** Pack code, version, effective range, parameter values, source references, legal-review
  status.
- **Outcome:** A `SaudiRulePack` exists in status `Draft` with a complete parameter snapshot.
- **Rules:** SRC-BR-001, SRC-BR-002, SRC-BR-003
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given no active pack for pack code `SA-GOSI-WPS-2026`, when a pack effective 2026-07-01 with GOSI
     annuity rates, the SAR 45,000 cap, and WPS thresholds is created, then the pack exists in `Draft`
     and no calculation uses it.
  2. Given an Active pack effective 2026-01-01 to 2026-12-31, when a second pack for the same code is
     created effective 2026-06-01, then the module rejects it with SRC-E-002 and preserves the Active
     pack.
  3. Given a pack containing parameter code `GOSI_UNKNOWN_RATE`, when the pack is submitted for review,
     then the module rejects it with SRC-E-003 and identifies the unknown code.

#### SRC-FR-002 — Approve and activate a rule pack

- **Priority:** Must
- **Actors:** Payroll Manager, Saudi Compliance Officer, Legal Counsel
- **Statement:** The module shall require a second authorized approver, a cleared or not-required legal
  review, and a future or current activation date before a rule pack becomes Active, and shall
  supersede the prior Active version for the same pack code from that date.
- **Preconditions:** The pack is `InReview`; all source references are present; the approver is not the
  preparer.
- **Trigger:** Approval decision.
- **Outcome:** The pack becomes `Approved`, then `Active` from its effective-from date; the prior Active
  pack becomes `Superseded` with an effective-to date one day before the new pack.
- **Rules:** SRC-BR-004, SRC-BR-005
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a reviewed pack effective 2026-07-01, when the Payroll Manager who prepared it attempts to
     approve it, then the module rejects the approval with SRC-E-004.
  2. Given a different authorized approver and a cleared legal review, when the pack is approved and
     activated on 2026-06-20, then the pack is `Active` from 2026-07-01 and the prior pack is
     `Superseded` through 2026-06-30.
  3. Given a pack whose legal review is `Pending`, when activation is attempted, then the module rejects
     it with SRC-E-005 and the prior pack remains Active.

#### SRC-FR-003 — Detect the retroactive impact of a rule change

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Payroll Specialist, Finance and Treasury Officer
- **Statement:** The module shall identify every contribution, filing, WPS file, and entitlement whose
  period falls in a newly activated rule pack's effective range but was calculated under an earlier
  pack, and shall report the financial impact without rewriting the prior calculation.
- **Preconditions:** A pack has been activated with an effective-from date earlier than the current
  date.
- **Trigger:** Rule-pack activation or a later correction to an effective date.
- **Outcome:** An impact list per establishment and period with the old and new amounts, the difference,
  and a recommended action (no action, retro adjustment, or amendment).
- **Rules:** SRC-BR-006, SRC-BR-007
- **Interfaces:** EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given May and June 2026 GOSI contributions already filed under the 2025 pack, when a 2026 pack
     effective 2026-05-01 is activated on 2026-07-10, then the impact report lists May and June with a
     zero automatic adjustment and a recommended retro review.
  2. Given the impact report, when no correction is approved, then the filed contributions remain
     unchanged and no new filing is created.
  3. Given an approved correction for two months with a monthly contribution difference of SAR 430.00,
     then SRC-ALG-003 produces a retro adjustment of SAR 860.00 and links it to the original months.

### 3.2 Establishments and Worker Classification

#### SRC-FR-004 — Register a Saudi establishment

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Government Relations Officer
- **Statement:** The module shall record an establishment with its legal entity, unified establishment
  number, GOSI establishment number, Mudad and Qiwa identifiers when available, activity code, size
  band, WPS bank account, and WPS channel before any employee or filing is assigned to it.
- **Preconditions:** The legal entity exists and is active; the establishment numbers are available from
  the authority registrations.
- **Outcome:** A `SaudiEstablishment` exists in status `Active` with unique authority identifiers.
- **Rules:** SRC-BR-008, SRC-BR-009
- **Interfaces:** EXT-SRC-GOSI-01, EXT-SRC-MUDAD-01, EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given a legal entity with no establishment, when an establishment is registered with a unique
     unified number `7001234567`, activity code `C25`, and size band `50-99`, then it exists as `Active`
     and can receive employee profiles.
  2. Given another establishment already using unified number `7001234567`, when a second establishment
     is created with the same number, then the module rejects it with SRC-E-010.
  3. Given an establishment with no GOSI establishment number, when activation is attempted, then the
     module keeps it in `Inactive` and reports the missing identifier with SRC-E-011.

#### SRC-FR-005 — Classify a worker for GOSI and WPS

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, HRS Administrator, Legal Counsel
- **Statement:** The module shall classify each employee as Saudi, GCC, or expatriate, assign the
  applicable GOSI track and occupation code, link the employee to an establishment, and require
  approval before the classification is used in a calculation.
- **Preconditions:** Identity, nationality, hire date, service start date, contract type, and
  establishment are known.
- **Trigger:** Hire, contract change, nationality correction, or establishment transfer.
- **Outcome:** A `WorkerClassification` in status `Approved`, effective from the stated date, and an
  updated `SaudiEmployeeProfile`.
- **Rules:** SRC-BR-010, SRC-BR-011, SRC-BR-012
- **Interfaces:** EXT-SRC-HRS-01
- **Acceptance criteria:**
  1. Given a Saudi national first registered with GOSI on 2024-06-30, when classified, then the track is
     `LEGACY` and the classification records the first-registration basis.
  2. Given a Saudi national first registered on 2024-07-04 with no prior contribution period, when
     classified, then the track is `NEW` and the effective date is the later of the hire date and
     2024-07-03.
  3. Given an expatriate, when classified, then the track is `NOT_APPLICABLE`, the annuity and SANED
     branches are not applied, and the employer occupational-hazards branch applies.
  4. Given a proposed manual override from `NEW` to `LEGACY`, when approval is attempted without a Legal
     Counsel review reference, then the module rejects it with SRC-E-012.

#### SRC-FR-006 — Assign the GOSI track and cohort

- **Priority:** Must
- **Actors:** Saudi Compliance Officer
- **Statement:** The module shall apply the new track only when the employee is a Saudi national whose
  first GOSI registration is on or after 2024-07-03 and who has no prior contribution period under the
  civil pension or social insurance laws, and shall otherwise apply the legacy track.
- **Preconditions:** First registration date and prior-contribution evidence are recorded.
- **Trigger:** Classification approval or a correction to the first-registration date.
- **Outcome:** A track assignment with an explicit basis and evidence reference.
- **Rules:** SRC-BR-013, SRC-BR-014
- **Interfaces:** EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given a Saudi employee first registered 2024-09-01 with a corroborated prior contribution period
     in 2020, when the track is assigned, then the track is `LEGACY` and the prior period is cited.
  2. Given a Saudi employee first registered 2025-02-01 with no prior contribution period, when the
     track is assigned, then the track is `NEW` and the rate step effective on the contribution month is
     selected.
  3. Given first-registration date and prior-contribution evidence that contradict each other, when
     assignment is attempted, then the module raises SRC-E-013 and blocks calculation for that employee.

#### SRC-FR-007 — Maintain the Saudi payroll compliance profile

- **Priority:** Must
- **Actors:** HRS Administrator, Saudi Compliance Officer
- **Statement:** The module shall maintain each employee's national or Iqama identifier, occupation,
  contract type, Qiwa contract link, Iqama and work-permit expiry dates, verified bank account, and WPS
  exclusion reason, and shall block WPS inclusion when a mandatory field is missing.
- **Preconditions:** The employee has an approved classification.
- **Trigger:** Hire, document renewal, bank change, leave outside the Kingdom, court case, or
  termination.
- **Outcome:** A complete `SaudiEmployeeProfile` whose WPS eligibility is explicit.
- **Rules:** SRC-BR-015, SRC-BR-016
- **Interfaces:** EXT-SRC-HRS-01, EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given an employee with no national ID or Iqama value, when a WPS file is assembled, then the line is
     rejected with SRC-E-030 and the file cannot be locked.
  2. Given an employee whose Iqama expired on 2026-05-31, when the June 2026 payroll is processed, then
     the profile is `Suspended`, a compliance event is opened, and the employee is reported in the
     eligibility exception report.
  3. Given an employee on approved leave outside the Kingdom from 2026-06-01 to 2026-06-30, when the
     June WPS file is assembled, then the employee is marked not counted with reason `OUTSIDE_KINGDOM`;
     if a wage is paid, the line remains in the file and the exclusion is justified in the snapshot.

### 3.3 GOSI Registration and Status

#### SRC-FR-008 — Register a joiner with GOSI

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Government Relations Officer
- **Statement:** The module shall create a GOSI registration request for every newly covered employee
  with an effective date equal to the employee's coverage start date, submit it or record its manual
  submission, and prevent a GOSI contribution from being filed for an employee whose registration is
  not accepted or evidence-pending.
- **Preconditions:** The employee has an Approved classification and an Active establishment.
- **Trigger:** Hire date reached or first payroll inclusion.
- **Outcome:** A `GosiRegistration` with action `REGISTER`, the coverage effective date, and a status of
  `Submitted`, `EvidencePending`, or `Accepted`.
- **Rules:** SRC-BR-017, SRC-BR-018
- **Interfaces:** EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an employee hired 2026-06-16, when registration is prepared, then the request effective date
     is 2026-06-16 and the June contribution is of type `JOINER`.
  2. Given an open registration request for the same employee and establishment, when a second request
     is created, then the module rejects it with SRC-E-020.
  3. Given a GOSI rejection for an invalid identity number, when the response is recorded, then the
     request is `Rejected`, the reason is stored, and no contribution for that employee can be filed
     until correction.

#### SRC-FR-009 — Deregister a leaver from GOSI

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Payroll Specialist
- **Statement:** The module shall create a deregistration request effective on the termination date,
  determine the final contribution month, and classify the final contribution as `LEAVER` when the
  employee did not work the full month.
- **Preconditions:** The termination date and reason category are recorded on the employee profile.
- **Trigger:** Termination processed in HRS or payroll.
- **Outcome:** A `GosiRegistration` with action `DEREGISTER`, the termination effective date, and a final
  contribution with the correct proration.
- **Rules:** SRC-BR-019, SRC-BR-020
- **Interfaces:** EXT-SRC-GOSI-01, EXT-SRC-HRS-01
- **Acceptance criteria:**
  1. Given an employee terminated 2026-06-30, when deregistration is prepared, then the request is
     effective 2026-06-30 and the June contribution is a full-month `LEAVER` contribution.
  2. Given an employee terminated 2026-06-15, when the June contribution is calculated, then only the
     days worked are contributed and the contribution type is `LEAVER`.
  3. Given a termination date earlier than the employee's service start date, when deregistration is
     attempted, then the module rejects it with SRC-E-025.

#### SRC-FR-010 — Track GOSI registration status and evidence

- **Priority:** Must
- **Actors:** Government Relations Officer, Saudi Compliance Officer, Internal Auditor
- **Statement:** The module shall track each registration and deregistration from request to verified
  authority evidence, and shall report any employee whose local registration state differs from the
  authority state or whose acceptance evidence is missing.
- **Preconditions:** At least one registration request exists.
- **Trigger:** Authority response, evidence upload, or periodic status inquiry.
- **Outcome:** Registration status, authority reference, evidence reference, and an exception record for
  every mismatch.
- **Rules:** SRC-BR-021
- **Interfaces:** EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an acceptance reference without uploaded evidence, when the response is recorded, then the
     request is `EvidencePending` and appears in the registration exception report.
  2. Given authority evidence that an employee is registered while the local state is `Rejected`, when
     the mismatch is confirmed, then the module opens a compliance event and requires correction.
  3. Given verified acceptance evidence, when the request is updated, then the employee profile's GOSI
     registration number and status are updated and the evidence becomes immutable.

### 3.4 GOSI Contributions

#### SRC-FR-011 — Calculate monthly GOSI contributions

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate, for each covered employee and contribution month, the GOSI
  contribution by branch using the track and rate step effective in that month, the employee and
  employer shares, and the applicable wage cap.
- **Preconditions:** The employee has an Approved classification, an accepted or evidence-pending
  registration, and a rule pack covering the month.
- **Trigger:** Committed payroll run for the month, or a manual contribution request.
- **Outcome:** `GosiContribution` records in status `Calculated`, with branch amounts and totals.
- **Rules:** SRC-BR-022 to SRC-BR-026, SRC-CALC-001, SRC-CALC-002
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given a Saudi employee on the legacy track with basic SAR 9,000.00 and housing SAR 3,000.00, when
     the contribution is calculated, then the employee amount is SAR 1,170.00, the employer amount is
     SAR 1,410.00, and the total is SAR 2,580.00.
  2. Given the same wage for a Saudi employee on the new track at the 2026-07-01 rate step, when the
     contribution is calculated, then the employee amount is SAR 1,290.00, the employer amount is
     SAR 1,530.00, and the total is SAR 2,820.00.
  3. Given an expatriate with the same contributory wage, when the contribution is calculated, then the
     annuity and SANED amounts are zero, the employer occupational-hazards amount is SAR 240.00, and
     the employee amount is SAR 0.00.
  4. Given no Active rule pack for the contribution month, when calculation is attempted, then the
     module rejects it with SRC-E-006 and creates no contribution.

#### SRC-FR-012 — Apply the contributory wage base and cap

- **Priority:** Must
- **Actors:** Payroll Specialist, Saudi Compliance Officer
- **Statement:** The module shall derive the contributory wage from the configured inclusions, normally
  basic wage plus cash housing allowance, and shall cap it at the effective monthly maximum before
  applying any rate.
- **Preconditions:** The payroll extract contains basic wage and housing allowance as separate amounts.
- **Trigger:** Contribution calculation or recalculation.
- **Outcome:** A stored wage base, a capped wage, and a cap-applied indicator on the contribution.
- **Rules:** SRC-BR-027 to SRC-BR-029, SRC-CALC-001
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given basic SAR 30,000.00 and housing SAR 20,000.00, when the legacy contribution is calculated,
     then the contributory wage is capped at SAR 45,000.00, the employee amount is SAR 4,387.50, the
     employer amount is SAR 5,287.50, and the total is SAR 9,675.00.
  2. Given the same wage and the new track at the 2026-07-01 step, when calculated, then the employee
     amount is SAR 4,837.50, the employer amount is SAR 5,737.50, and the total is SAR 10,575.00.
  3. Given housing provided in kind rather than as a cash allowance, when the wage base is derived under
     the configured inclusion rule, then the housing amount included is SAR 0.00 and the contributory
     wage is the basic wage only.

#### SRC-FR-013 — Prorate contributions for joiners and leavers

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall prorate the contributory wage for an employee who joins or leaves
  during a contribution month using the configured day-count basis, and shall record the days
  contributed, the days in the month, the basis, and the factor on the contribution.
- **Preconditions:** The coverage start or end date falls inside the contribution month.
- **Trigger:** Joiner or leaver contribution calculation.
- **Outcome:** A prorated contribution with a proration record.
- **Rules:** SRC-BR-030, SRC-BR-031, SRC-CALC-003
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given an employee who joins on 2026-07-17 with a monthly contributory wage of SAR 12,000.00 and a
     calendar-day basis, when the July contribution is calculated, then 15 of 31 days are contributed,
     the prorated wage is SAR 5,806.45, and the legacy amounts are SAR 566.13 employee and SAR 682.26
     employer.
  2. Given the same joiner and a 30-day-month basis, when calculated, then the prorated wage is
     SAR 6,000.00 and the legacy amounts are SAR 585.00 employee and SAR 705.00 employer.
  3. Given an employee who joins on the first day of the month, when calculated, then the proration
     factor is 1.000000 and the full monthly wage is contributed.

#### SRC-FR-014 — Calculate retroactive GOSI adjustments

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate a retroactive contribution difference for each affected past
  month using that month's cap and rate step, and shall record the difference as a separate `RETRO`
  contribution in an open contribution month with a link to each original month.
- **Preconditions:** An approved wage correction, classification correction, or rule-impact decision
  identifies the affected months.
- **Trigger:** Retro correction approval.
- **Outcome:** One or more `RETRO` contributions with positive or negative differences, and a total.
- **Rules:** SRC-BR-032 to SRC-BR-034, SRC-CALC-004
- **Interfaces:** EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given a legacy employee whose contributory wage rises from SAR 10,000.00 to SAR 12,000.00 effective
     2026-05-01 and whose May and June contributions were filed at the old wage, when the retro
     adjustment is calculated for two months, then the monthly difference is SAR 195.00 employee and
     SAR 235.00 employer, and the total retro adjustment is SAR 860.00.
  2. Given the same correction where the corrected wage exceeds the monthly cap, when the retro is
     calculated, then the cap is applied separately in each affected month before the difference.
  3. Given a retro adjustment for a month whose filing is already `Closed`, when the correction is
     approved, then the module creates an amendment link and does not edit the closed filing.

#### SRC-FR-015 — Review and approve a contribution calculation

- **Priority:** Must
- **Actors:** Payroll Manager, Saudi Compliance Officer
- **Statement:** The module shall require a reviewer other than the preparer to confirm the population,
  wage bases, track assignments, prorations, and totals before contributions can be attached to a
  filing.
- **Preconditions:** All contributions for the establishment and month are `Calculated`.
- **Trigger:** Review decision.
- **Outcome:** Contributions in status `Reviewed`, with review evidence and an exception list.
- **Rules:** SRC-BR-035, SRC-BR-036
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a calculation prepared by one Payroll Specialist, when the same actor attempts to review it,
     then the module rejects the review with SRC-E-021.
  2. Given an employee with no Approved classification in the population, when review is attempted,
     then the module blocks the review with SRC-E-013 and identifies the employee.
  3. Given contributions whose sum differs from the payroll extract by SAR 0.01, when review is
     attempted, then the module raises SRC-E-022 and requires the difference to be explained.

### 3.5 GOSI Filing and Payment

#### SRC-FR-016 — Prepare the monthly GOSI filing

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall assemble a monthly GOSI filing for an establishment from its reviewed
  contributions, calculate the declared employee, employer, and total amounts, assign a unique filing
  reference, and derive the due date from the effective rule pack and banking calendar.
- **Preconditions:** Every contribution for the establishment and month is `Reviewed`; the establishment
  is Active.
- **Trigger:** Month-end compliance cycle.
- **Outcome:** A `GosiFiling` in status `Prepared` with frozen totals and a due date.
- **Rules:** SRC-BR-037, SRC-BR-038, SRC-CALC-005
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given reviewed contributions totalling SAR 6,450.00 employee and SAR 7,725.00 employer, when the
     filing is prepared, then the declared total is SAR 14,175.00 and the filing reference is unique for
     the establishment and month.
  2. Given one contribution still in `Calculated`, when preparation is attempted, then the module
     rejects it with SRC-E-023 and lists the unfinished employee.
  3. Given a due date that falls on a configured non-banking day, when the filing is prepared, then the
     due date moves to the next banking day under the configured calendar rule.

#### SRC-FR-017 — Submit the GOSI filing or record a manual filing

- **Priority:** Must
- **Actors:** Government Relations Officer, Payroll Manager
- **Statement:** The module shall submit a prepared filing through the GOSI interface when configured,
  or record a manual filing with its authority reference and evidence, and shall treat a repeated
  submission of the same filing reference as the same business event.
- **Preconditions:** The filing is `Prepared`; the approver is not the preparer; the submission window is
  open or a late-filing reason is recorded.
- **Trigger:** Submission decision.
- **Outcome:** A `GosiFiling` in status `Submitted` or `Accepted`, with authority reference and evidence.
- **Rules:** SRC-BR-039, SRC-BR-040
- **Interfaces:** EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an accepted electronic response with authority reference `GOSI-2026-06-0042`, when the
     response is recorded, then the filing is `Accepted` and the reference and evidence are stored.
  2. Given the same filing reference replayed after acceptance, when submission is attempted again, then
     the module returns the original acceptance and does not create a second filing.
  3. Given no electronic connectivity, when the PRO records a manual filing with the portal receipt,
     then the filing is `Accepted` with channel `MANUAL` and the receipt becomes verified evidence.

#### SRC-FR-018 — Record GOSI payment and reconcile

- **Priority:** Must
- **Actors:** Finance and Treasury Officer, Payroll Manager
- **Statement:** The module shall record the GOSI payment reference, date, and amount, reconcile the
  payment to the accepted filing, and close the filing only when the paid amount equals the declared
  total within the configured zero tolerance.
- **Preconditions:** The filing is `Accepted`.
- **Trigger:** Payment execution or bank confirmation.
- **Outcome:** A `GosiFiling` in status `Paid` or a reconciliation exception.
- **Rules:** SRC-BR-041, SRC-BR-042
- **Interfaces:** EXT-SRC-CSB-01, EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an accepted filing of SAR 9,675.00 and a payment of SAR 9,675.00 with reference `SADAD-7712`,
     when the payment is recorded, then the filing is `Paid` and the reconciliation difference is zero.
  2. Given a payment of SAR 9,600.00 against the same filing, when recorded, then the module raises
     SRC-E-024 and keeps the filing `Accepted` with an open shortfall of SAR 75.00.
  3. Given a payment reference already used for another filing, when recorded, then the module raises
     SRC-E-026 and does not mark either filing paid twice.

#### SRC-FR-019 — Amend a filed GOSI contribution

- **Priority:** Should
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall create a linked amendment filing for an approved correction to an
  accepted contribution, preserve the original filing unchanged, and declare either the corrected
  amount or the difference as configured for the amendment type.
- **Preconditions:** The original filing is `Accepted` or `Paid` and a correction reason is approved.
- **Trigger:** Retro correction, classification correction, or authority adjustment.
- **Outcome:** A new `GosiFiling` linked to the original, and `Amended` status on the original after the
  amendment is accepted.
- **Rules:** SRC-BR-043, SRC-BR-044
- **Interfaces:** EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an accepted contribution of SAR 2,580.00 corrected to SAR 2,820.00, when the amendment is
     prepared in difference mode, then it declares SAR 240.00 and references the original filing.
  2. Given the amendment is accepted, when the response is recorded, then the original filing remains
     readable as `Amended` and the amendment becomes the current accepted position.
  3. Given an amendment that would reduce a paid contribution, when the authority does not permit a
     negative declaration, then the module records the credit as a forward adjustment and flags the
     limitation with SRC-E-027.

### 3.6 WPS File Preparation

#### SRC-FR-020 — Assemble the monthly WPS file from committed payroll

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall assemble one WPS file per establishment and payroll period from a
  committed payroll run, creating one line per employee who is included in the wage file and recording
  the file reference, pay date, format version, and payroll run link.
- **Preconditions:** The payroll run is `Committed`; the establishment has a unified establishment
  number and a WPS channel.
- **Trigger:** Payroll commitment or the monthly compliance cycle.
- **Outcome:** A `WpsFile` in status `Draft` with its lines and source references.
- **Rules:** SRC-BR-045, SRC-BR-046
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given a committed June 2026 payroll run for an establishment with three included employees, when
     the WPS file is assembled, then the file has three lines and totals of SAR 13,000.00 basic,
     SAR 4,500.00 housing, SAR 750.00 other allowances, SAR 2,750.00 deductions, and SAR 15,500.00 net.
  2. Given a payroll run in status `Approved` but not `Committed`, when assembly is attempted, then the
     module rejects it with SRC-E-040.
  3. Given an employee in the payroll extract who is not registered with GOSI, when the file is
     assembled, then the line is marked not counted with reason `NOT_GOSI_REGISTERED`, the exclusion is
     reported, and the employee's registration is followed up.

#### SRC-FR-021 — Validate WPS lines against the statutory rules

- **Priority:** Must
- **Actors:** Payroll Specialist, Saudi Compliance Officer
- **Statement:** The module shall validate each WPS line for the total formula, non-negative and non-zero
  net pay, identity presence, deduction cap, wage-increase tolerance, basic-wage equality with the GOSI
  registration, duplicate payment, new-expatriate exclusion, Saudi full-month counting, bank data, and
  Qiwa contract status before the file can be approved.
- **Preconditions:** Lines have been assembled from a committed run and the employee profiles carry GOSI
  comparison values.
- **Trigger:** Validation run.
- **Outcome:** Each line is `Valid`, `Warning`, or `Rejected`, with codes and business messages; the file
  is `Validated` only when no included line is `Rejected`.
- **Rules:** SRC-BR-047 to SRC-BR-058, SRC-CALC-006, SRC-CALC-007
- **Interfaces:** EXT-SRC-PYR-01, EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given a line with basic SAR 6,000.00, housing SAR 2,000.00, other allowances SAR 500.00, and
     deductions SAR 1,000.00, when validated against a GOSI basic wage of SAR 6,000.00 and a GOSI
     contributory wage of SAR 8,000.00, then the net is SAR 7,500.00, the deduction cap is SAR 3,000.00,
     the wage increase is 6.25%, and the line is `Valid`.
  2. Given deductions of SAR 2,500.00 against a basic wage of SAR 4,000.00, when validated, then the line
     is `Rejected` with SRC-E-031 because the cap is SAR 2,000.00.
  3. Given a line whose basic, housing, and other allowances equal its deductions, when validated, then
     the line is `Rejected` with SRC-E-032 because net pay is zero.
  4. Given total earnings of SAR 10,000.00 against a GOSI contributory wage of SAR 8,000.00, when
     validated, then the line is `Rejected` with SRC-E-033 because the increase is 25.00%.
  5. Given a basic wage of SAR 5,200.00 against a GOSI-registered basic wage of SAR 5,000.00, when
     validated, then the line is `Rejected` with SRC-E-034.

#### SRC-FR-022 — Compute WPS control totals and file integrity values

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall compute the file's record count and the totals of basic wage, housing
  allowance, other allowances, deductions, and net pay, shall prove that each total equals the sum of its
  lines and that net equals the payroll net for the included population, and shall store a content hash
  of the locked file.
- **Preconditions:** All lines are assembled.
- **Trigger:** Validation or lock.
- **Outcome:** Control totals, equality results, and a content hash stored on the file.
- **Rules:** SRC-BR-059, SRC-BR-060, SRC-CALC-005
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given the three lines of SRC-FR-020, when control totals are computed, then record count is 3, net
     pay is SAR 15,500.00, and the line sum equals the file total exactly.
  2. Given a file net total of SAR 15,500.00 and a payroll net for the same population of SAR 15,499.99,
     when control totals are checked, then the module raises SRC-E-035 and does not lock the file.
  3. Given a locked file, when the content hash is recomputed, then it equals the stored hash and any
     difference is reported as tampering evidence.

#### SRC-FR-023 — Approve and lock a WPS file

- **Priority:** Must
- **Actors:** Payroll Manager, Saudi Compliance Officer
- **Statement:** The module shall require an approver other than the preparer, a validation result with no
  rejected included lines, and a committed payroll run before locking a WPS file, after which its lines,
  totals, and hash cannot be changed.
- **Preconditions:** The file is `Validated`.
- **Trigger:** Approval decision.
- **Outcome:** A `WpsFile` in status `Locked`, ready for submission; the generation event is published.
- **Rules:** SRC-BR-061, SRC-BR-062
- **Interfaces:** EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given a validated file prepared by a Payroll Specialist, when the same actor attempts approval, then
     the module rejects it with SRC-E-041.
  2. Given a second authorized approver and no rejected lines, when the file is approved, then it becomes
     `Locked`, the hash is stored, and `evt.src.wps_file.generated` is published.
  3. Given a locked file, when a line amount edit is attempted, then the module rejects it with SRC-E-042
     and requires a superseding file.

#### SRC-FR-024 — Regenerate or supersede a WPS file

- **Priority:** Should
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall create a new WPS file version when a locked or submitted file must be
  corrected, shall link it to the file it supersedes, and shall retain the prior file and all submission
  attempts as evidence.
- **Preconditions:** A correction reason is recorded and the prior file is `Locked`, `Rejected`, or
  `Accepted`.
- **Trigger:** Payroll correction, validation correction, or authority rejection.
- **Outcome:** A new `WpsFile` in `Draft` with `supersedes_file_id`, and the prior file in `Superseded`
  after the new file is locked.
- **Rules:** SRC-BR-063, SRC-BR-064
- **Interfaces:** EXT-SRC-MUDAD-01
- **Acceptance criteria:**
  1. Given a rejected file with two lines failing the deduction cap, when a corrected file is assembled,
     then the new file references the rejected file and the rejected file remains readable.
  2. Given the corrected file is locked, when the supersession is recorded, then the prior file becomes
     `Superseded` and only the new file may be submitted for the period.
  3. Given an attempt to submit a superseded file, when submission is requested, then the module rejects
     it with SRC-E-043.

### 3.7 WPS Submission and Compliance

#### SRC-FR-025 — Submit a WPS file or record a manual submission

- **Priority:** Must
- **Actors:** Government Relations Officer, Payroll Manager
- **Statement:** The module shall submit a locked WPS file through the configured Mudad or bank channel,
  or record a manual portal submission with its reference and receipt, and shall treat the file reference
  as the idempotency key for the submission.
- **Preconditions:** The file is `Locked`; the user is authorized to submit; the file is current and not
  superseded.
- **Trigger:** Submission decision within the configured filing window.
- **Outcome:** A `WpsSubmission` record and a file status of `Submitted`, then `Accepted`, `Partially
  Accepted`, or `Rejected`.
- **Rules:** SRC-BR-065, SRC-BR-066
- **Interfaces:** EXT-SRC-MUDAD-01
- **Acceptance criteria:**
  1. Given a locked file with a valid reference, when Mudad accepts all lines, then the submission is
     `Accepted`, the file is `Accepted`, and the acceptance evidence is stored.
  2. Given the same file reference is submitted again after acceptance, when the replay is received, then
     the module returns the original submission result and creates no second submission.
  3. Given no Mudad connectivity, when the PRO records a manual portal receipt with the file reference,
     then the submission is `Accepted` with channel `MANUAL_PORTAL` and the receipt becomes evidence.

#### SRC-FR-026 — Handle a WPS rejection and resubmission

- **Priority:** Must
- **Actors:** Payroll Specialist, Government Relations Officer, Saudi Compliance Officer
- **Statement:** The module shall record every WPS rejection at file and line level, map each rejection
  code to the affected employee and business cause, require correction or a documented justification,
  and track the resubmission until the file is accepted or the period is closed.
- **Preconditions:** A submission returned `Rejected` or `PartiallyAccepted`.
- **Trigger:** Authority rejection response.
- **Outcome:** Rejection records, compliance events where appropriate, a corrected superseding file, and
  a closed rejection case.
- **Rules:** SRC-BR-067, SRC-BR-068
- **Interfaces:** EXT-SRC-MUDAD-01, EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given a rejection of two lines for deduction-cap breaches, when the response is recorded, then each
     line has a rejection code and the file cannot be resubmitted unchanged.
  2. Given corrected lines and a new file that is accepted, when the resubmission is recorded, then the
     rejection case is closed, the original rejection is retained, and the accepted file becomes the
     period's evidence.
  3. Given a rejection caused by a missing unified establishment number, when the establishment record is
     corrected, then the whole file is regenerated because the file-level error affects every line.

#### SRC-FR-027 — Assess the monthly WPS compliance ratio

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Payroll Manager
- **Statement:** The module shall calculate the establishment's WPS compliance ratio for each payroll
  period from the GOSI-registered population, the explicit exclusions, and the employees whose wages were
  transferred through WPS, compare it with the configured threshold, and record the result as a
  compliance snapshot.
- **Preconditions:** The period's WPS file is accepted or partially accepted; the GOSI-registered
  population is known.
- **Trigger:** Acceptance response or month-end compliance review.
- **Outcome:** A `WpsComplianceSnapshot` with eligible, paid, excluded, and ratio values and a compliant
  indicator.
- **Rules:** SRC-BR-069 to SRC-BR-072, SRC-CALC-008
- **Interfaces:** EXT-SRC-MUDAD-01, EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given 95 eligible employees and 76 paid through WPS with a threshold of 80.00%, when the ratio is
     calculated, then the employee ratio is 80.00% and the establishment is compliant.
  2. Given 96 eligible employees and 72 paid, when the ratio is calculated, then the ratio is 75.00%,
     the establishment is non-compliant, and a `NON_COMPLIANCE_RATIO` event is opened.
  3. Given a wage-due total of SAR 1,000,000.00 and a wage-paid total of SAR 790,000.00, when the
     snapshot is produced, then the wage ratio is 79.00% and is reported alongside the governing
     employee ratio without changing the compliance result.

#### SRC-FR-028 — Record WPS violations, penalties, and suspension exposure

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Finance and Treasury Officer, Internal Auditor
- **Statement:** The module shall record WPS violations with their type, period, severity, and monetary
  amount, shall calculate penalty exposure from the configured per-month penalty, and shall flag partial
  and full service-suspension thresholds from the configured consecutive-month rules.
- **Preconditions:** A validation failure, rejection, late payment, or authority notice exists.
- **Trigger:** Detection during validation, submission response, payment reconciliation, or authority
  notice.
- **Outcome:** `WpsComplianceEvent` records with open, escalated, or resolved status, and a penalty
  exposure amount.
- **Rules:** SRC-BR-073 to SRC-BR-076
- **Interfaces:** EXT-SRC-MUDAD-01
- **Acceptance criteria:**
  1. Given wages unpaid for one month, when the late-payment event is recorded, then the penalty exposure
     is SAR 10,000.00 and the event severity is `High`.
  2. Given two consecutive months of late files, when the second event is recorded, then a partial
     service-suspension risk is raised; at three consecutive months, a full suspension risk is raised.
  3. Given an authority notice that the establishment has settled the violation, when the resolution is
     recorded with evidence, then the event is `Resolved` and the exposure is reduced to zero with the
     original amount retained for audit.

#### SRC-FR-029 — Identify employees excluded from WPS compliance counting

- **Priority:** Must
- **Actors:** Payroll Specialist, Saudi Compliance Officer
- **Statement:** The module shall determine and record the WPS compliance exclusion for each employee
  using the configured rules for new expatriates in their first 90 days, employees outside the Kingdom,
  employees with documented court cases, employees not registered with GOSI, and Saudi employees who did
  not complete a full month of service.
- **Preconditions:** Employee entry date, leave dates, court reference, GOSI registration, and service
  dates are available.
- **Trigger:** WPS file assembly and compliance snapshot calculation.
- **Outcome:** A compliance-counted flag and exclusion reason per WPS line, and an exclusion population
  in the compliance snapshot.
- **Rules:** SRC-BR-077 to SRC-BR-081
- **Interfaces:** EXT-SRC-HRS-01, EXT-SRC-GOSI-01
- **Acceptance criteria:**
  1. Given an expatriate who entered the Kingdom on 2026-06-10, when the June, July, and August 2026
     compliance snapshots are calculated, then the employee is not counted in compliance for the first 90
     days through 2026-09-07 and counts from 2026-09-08; any wage paid remains on the file line.
  2. Given a Saudi employee hired 2026-06-16, when the June snapshot is calculated, then the employee is
     not counted because a full month was not completed and is counted from July 2026.
  3. Given an employee outside the Kingdom for the whole of June 2026, when the June file is assembled,
     then the line remains in the file if a wage was paid, is marked not counted with reason
     `OUTSIDE_KINGDOM`, and the exclusion is justified in the snapshot.

### 3.8 End-of-Service Benefits

#### SRC-FR-030 — Calculate an EOSB entitlement

- **Priority:** Must
- **Actors:** Payroll Specialist, Saudi Compliance Officer
- **Statement:** The module shall calculate an employee's EOSB from the service start and end dates, the
  last wage, the first-five-year and subsequent-year tiers, the pro-rata service fraction, and the
  applicable termination factor, and shall store the calculation basis and rule pack.
- **Preconditions:** Service dates, last-wage components, and termination reason category are recorded.
- **Trigger:** Termination, resignation, or an EOSB assessment request.
- **Outcome:** An `EosbEntitlement` in status `Calculated` with gross EOSB, factor, and net EOSB.
- **Rules:** SRC-BR-082 to SRC-BR-086, SRC-CALC-009, SRC-CALC-010
- **Interfaces:** EXT-SRC-HRS-01, EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given a resignation after 3 years and 4 months with a last wage of SAR 15,000.00, when the
     entitlement is calculated, then service is 40 months, the entitlement is 1.666667 months, the gross
     EOSB is SAR 25,000.00, the factor is one-third, and the net EOSB is SAR 8,333.33.
  2. Given a resignation after 6 years with the same wage, when calculated, then the gross EOSB is
     SAR 52,500.00, the factor is two-thirds, and the net EOSB is SAR 35,000.00.
  3. Given a resignation after 11 years with the same wage, when calculated, then the gross EOSB is
     SAR 127,500.00 and the net EOSB is the full SAR 127,500.00.
  4. Given an employer termination after 3 years and 4 months with the same wage, when calculated, then
     the net EOSB is the full SAR 25,000.00 and no resignation factor is applied.

#### SRC-FR-031 — Accrue EOSB monthly

- **Priority:** Must
- **Actors:** Payroll Specialist, Finance and Treasury Officer
- **Statement:** The module shall accrue EOSB monthly as a management estimate using the employee's
  current wage and the configured half-month or one-month accrual rate for the service tier, and shall
  carry the closing accrued balance forward as the next period's opening balance.
- **Preconditions:** The employee is active and the payroll period is open or being closed.
- **Trigger:** Payroll period calculation or close.
- **Outcome:** An `EosbAccrual` record per employee and period, and a roll-forward available for the
  liability report.
- **Rules:** SRC-BR-087, SRC-BR-088, SRC-CALC-011
- **Interfaces:** EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given a monthly wage of SAR 15,000.00 and 2 years of service, when the monthly accrual is calculated,
     then the accrual is SAR 625.00 and the closing accrued balance increases by that amount.
  2. Given the same employee after 5 completed years, when the accrual is calculated, then the accrual is
     SAR 1,250.00 per month because the one-month tier applies.
  3. Given a period already closed, when a recalculation is attempted, then the module keeps the closed
     accrual and records the difference as an adjustment in the next open period.

#### SRC-FR-032 — Apply the resignation reduction and its exceptions

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Legal Counsel, Payroll Manager
- **Statement:** The module shall apply no EOSB on resignation under 2 years, one-third from 2 years to 5
  years, two-thirds above 5 years and below 10 years, and the full award at 10 years or more, and shall
  apply the full award instead when the employee is terminated, leaves due to force majeure, or qualifies
  for the configured marriage or childbirth exception.
- **Preconditions:** The termination reason category is confirmed and, for an exception, supporting
  evidence is linked.
- **Trigger:** EOSB calculation or review.
- **Outcome:** A resignation factor and a factor reason on the entitlement, with the exception evidence
  where applicable.
- **Rules:** SRC-BR-089 to SRC-BR-093, SRC-CALC-010
- **Interfaces:** EXT-SRC-HRS-01
- **Acceptance criteria:**
  1. Given a resignation after 1 year and 11 months with a last wage of SAR 15,000.00, when the
     entitlement is calculated, then the gross EOSB is SAR 14,375.00, the resignation factor is 0.000000,
     and the net EOSB is SAR 0.00.
  2. Given a resignation at exactly 5 years and 0 months, when calculated, then the one-third tier applies
     because the service does not exceed 5 years.
  3. Given a resignation at exactly 10 years and 0 months, when calculated, then the full award applies.
  4. Given an employer termination at 3 years and 4 months, when calculated, then the full SAR 25,000.00
     applies even though the service length is in the one-third tier for resignation.
  5. Given a female employee who resigns within 3 months of childbirth with approved evidence, when the
     exception is applied, then the full award applies and the exception reference is stored.

#### SRC-FR-033 — Approve and evidence an EOSB settlement

- **Priority:** Must
- **Actors:** Payroll Manager, Finance and Treasury Officer
- **Statement:** The module shall require an approved entitlement, a settlement amount equal to the net
  EOSB plus any approved adjustment, and payment evidence before an EOSB settlement is recorded as paid.
- **Preconditions:** The entitlement is `Approved`; the employee is terminated or the assessment is
  authorized.
- **Trigger:** Settlement decision.
- **Outcome:** An `EosbSettlement` in status `Approved`, then `Paid` or `Reversed`, with evidence.
- **Rules:** SRC-BR-094, SRC-BR-095
- **Interfaces:** EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given an approved entitlement of SAR 35,000.00, when a settlement for SAR 35,000.00 is approved,
     then it exists as `Approved` and is included in the final settlement.
  2. Given the same settlement with a SAR 5,000.00 court-ordered adjustment and a recorded reason, when
     approved, then the amount is SAR 40,000.00 and the adjustment is evidenced.
  3. Given an approved settlement with no payment reference, when an actor attempts to mark it paid, then
     the module rejects it with SRC-E-050.

### 3.9 Final Settlement

#### SRC-FR-034 — Assemble a final settlement statement

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall assemble a leaver's final settlement from the approved EOSB, the
  payroll-supplied leave payout and other earnings, notice pay or notice shortfall, loan and advance
  deductions, and approved GOSI or WPS adjustments, and shall calculate the net settlement.
- **Preconditions:** The EOSB entitlement is `Approved`; payroll has supplied the leave and earning
  components; the termination date is final.
- **Trigger:** Leaver processing.
- **Outcome:** A `FinalSettlement` in status `Calculated` with a complete component list and totals.
- **Rules:** SRC-BR-096 to SRC-BR-099, SRC-CALC-012
- **Interfaces:** EXT-SRC-PYR-01, EXT-SRC-HRS-01
- **Acceptance criteria:**
  1. Given EOSB of SAR 35,000.00, leave payout of SAR 9,000.00, an air-ticket earning of SAR 2,000.00, and
     a loan deduction of SAR 7,000.00, when the statement is assembled, then total earnings are
     SAR 46,000.00, total deductions are SAR 7,000.00, and the net settlement is SAR 39,000.00.
  2. Given two EOSB components in the same statement, when assembly is attempted, then the module rejects
     it with SRC-E-051 because the EOSB may appear only once.
  3. Given deductions greater than earnings, when assembly is attempted, then the module raises
     SRC-E-052 and requires an approved recovery plan rather than a negative settlement.

#### SRC-FR-035 — Hand off the final settlement to payroll

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall send the approved final settlement to Payroll as a calculation result
  for payment and posting, shall store the handoff reference and acceptance result, and shall not create
  any journal or accounting entry itself.
- **Preconditions:** The final settlement is `Approved`.
- **Trigger:** Approval completion or scheduled handoff.
- **Outcome:** A `FinalSettlement` in status `HandedOff` or `Settled`, and a Payroll acknowledgement.
- **Rules:** SRC-BR-100, SRC-BR-101
- **Interfaces:** EXT-SRC-PYR-02
- **Acceptance criteria:**
  1. Given an approved settlement of SAR 39,000.00, when Payroll accepts the handoff, then the status is
     `HandedOff`, the handoff reference is stored, and no journal exists in SRC.
  2. Given the same handoff is replayed with the same result identifier, when Payroll receives it, then
     the replay returns the original acknowledgement and no second payment is created.
  3. Given Payroll rejects the handoff because the employee already received an off-cycle payment, when
     the rejection is recorded, then the settlement returns to `Approved` and the reason is shown.

### 3.10 Qiwa Contracts

#### SRC-FR-036 — Register or update a Qiwa employment contract

- **Priority:** Must
- **Actors:** HRS Administrator, Government Relations Officer
- **Statement:** The module shall submit an employment contract to Qiwa with its type, start and end
  dates, job title, occupation, wage terms, and employee and establishment identifiers, and shall record
  the authority reference and status.
- **Preconditions:** The employee profile and establishment identifiers are complete; the contract terms
  are approved by HRS.
- **Trigger:** Hire, contract renewal, or material contract change.
- **Outcome:** A `QiwaContract` in status `Submitted`, `Registered`, or `Authenticated`.
- **Rules:** SRC-BR-102 to SRC-BR-104
- **Interfaces:** EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given a new employee with an approved contract, when the contract is submitted and Qiwa returns
     reference `QW-2026-1187`, then the contract is `Registered` with that reference.
  2. Given an already authenticated contract for the same employee and start date, when a duplicate
     registration is attempted, then the module rejects it with SRC-E-060.
  3. Given a wage change to an authenticated contract, when the change is submitted, then the change is
     appended to `change_history` and the prior terms remain visible.

#### SRC-FR-037 — Monitor Qiwa authentication and contract expiry

- **Priority:** Must
- **Actors:** HRS Administrator, Saudi Compliance Officer
- **Statement:** The module shall check Qiwa contract status at each WPS file assembly and at the
  configured periodic interval, and shall raise an event when a contract is submitted but not
  authenticated, rejected, or expired.
- **Preconditions:** At least one `QiwaContract` exists.
- **Trigger:** WPS assembly, periodic check, or authority status change.
- **Outcome:** An updated contract status, a compliance event where required, and a WPS inclusion flag for
  the affected employee.
- **Rules:** SRC-BR-105 to SRC-BR-107
- **Interfaces:** EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given a contract in `Registered` status and an employee about to be included in a WPS file, when the
     status is checked under the default blocking configuration, then the line is rejected with
     SRC-E-061.
  2. Given a fixed-term contract whose end date passed without renewal, when the periodic check runs, then
     the contract is `Expired` and an event is opened.
  3. Given a contract rejected by Qiwa for an identity mismatch, when the response is recorded, then the
     contract is `Rejected`, the reason is stored, and correction is required before re-submission.

#### SRC-FR-038 — Check work-permit and Iqama validity for payroll eligibility

- **Priority:** Should
- **Actors:** HRS Administrator, Saudi Compliance Officer
- **Statement:** The module shall check the recorded Iqama and work-permit expiry dates before including
  an expatriate or GCC employee in a WPS file, shall warn when expiry falls within the configured warning
  window, and shall suspend payroll eligibility when the document has expired.
- **Preconditions:** Expiry dates are recorded on the employee profile or supplied by HRS.
- **Trigger:** WPS assembly, payroll eligibility check, or document renewal.
- **Outcome:** An eligibility status, a warning or suspension event, and an audit record.
- **Rules:** SRC-BR-108, SRC-BR-109
- **Interfaces:** EXT-SRC-HRS-01
- **Acceptance criteria:**
  1. Given an Iqama expiring on 2026-07-20 and a warning window of 30 days, when the 2026-06-25 WPS file
     is assembled, then a warning is raised but the line remains eligible.
  2. Given an Iqama that expired on 2026-05-31, when the June 2026 file is assembled, then the employee is
     suspended and the line is excluded with SRC-E-062.
  3. Given renewed Iqama evidence valid to 2027-05-31, when the renewal is recorded, then the profile is
     reinstated from the renewal effective date and the suspension event is resolved.

### 3.11 Nitaqat and Saudization

#### SRC-FR-039 — Capture a Nitaqat snapshot

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, HRS Administrator
- **Statement:** The module shall capture, for an establishment and period, the counts of Saudi employees
  by wage weight and of non-Saudi employees, calculate the weighted Saudi and total counts, and store the
  snapshot as immutable evidence.
- **Preconditions:** The establishment has an activity code and size band; the employee population and
  wage data for the period are available.
- **Trigger:** Monthly, quarterly, or ad-hoc Nitaqat review.
- **Outcome:** A `NitaqatSnapshot` with counts, weighted counts, percentage, target, band, and compliance
  result.
- **Rules:** SRC-BR-110 to SRC-BR-112, SRC-CALC-013
- **Interfaces:** EXT-SRC-HRS-01, EXT-SRC-PYR-01
- **Acceptance criteria:**
  1. Given 18 Saudis at or above SAR 4,000.00, 6 Saudis between SAR 3,000.00 and SAR 3,999.99, 2 Saudis
     below SAR 3,000.00, and 54 non-Saudis, when the snapshot is calculated, then the weighted Saudi count
     is 21.0, the weighted total is 75.0, and the Saudization percentage is 28.00%.
  2. Given the same population and a target of 28.00%, when the band is determined, then the establishment
     is compliant and the band is `MID_GREEN` under the configured thresholds.
  3. Given a snapshot already calculated for the establishment and period, when a second snapshot is
     requested, then a new snapshot is created and the earlier one remains unchanged.

#### SRC-FR-040 — Compute the Saudization percentage and band from parameters

- **Priority:** Must
- **Actors:** Saudi Compliance Officer
- **Statement:** The module shall determine the applicable Nitaqat target and band thresholds from the
  approved `SaudizationTarget` for the establishment's activity and size band and effective period, and
  shall not use a universal quota.
- **Preconditions:** An Active `SaudizationTarget` exists for the activity, size band, and period.
- **Trigger:** Snapshot calculation or target change.
- **Outcome:** The snapshot's target percentage, band, and compliant indicator.
- **Rules:** SRC-BR-113 to SRC-BR-115
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given configured thresholds of 40.00% Platinum, 32.00% High Green, 28.00% Mid Green, and 24.00% Low
     Green, when the Saudization percentage is 28.00%, then the band is `MID_GREEN` and compliant.
  2. Given the same thresholds and a percentage of 27.99%, when the band is determined, then the band is
     `LOW_GREEN` and the establishment is non-compliant.
  3. Given no Active target for the activity and size band, when the snapshot is calculated, then the
     band is `UNCLASSIFIED`, the compliance result is unknown, and SRC-E-070 is raised.

#### SRC-FR-041 — Simulate the Saudization impact of hiring or terminating

- **Priority:** Could
- **Actors:** Saudi Compliance Officer, HRS Administrator
- **Statement:** The module shall simulate the effect of proposed Saudi and non-Saudi hires or
  terminations on the weighted Saudization percentage and band without changing the actual snapshot or
  employee data.
- **Preconditions:** A current or hypothetical population and the applicable target exist.
- **Trigger:** Workforce planning request.
- **Outcome:** A simulation result showing the current and proposed percentage, band, and the gap to the
  next band.
- **Rules:** SRC-BR-116, SRC-CALC-013
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a current weighted Saudi count of 21.0 and total of 75.0, when five additional Saudis at or
     above SAR 4,000.00 are simulated, then the percentage becomes 32.50% and the band becomes
     `HIGH_GREEN`.
  2. Given the same population, when two Saudis are removed, then the percentage becomes 26.03% and the
     band becomes `LOW_GREEN`.
  3. Given a completed simulation, when the actual snapshot is read, then it is unchanged and the
     simulation is recorded separately.

### 3.12 Evidence, Deadlines, and Controls

#### SRC-FR-042 — Produce statutory evidence packs

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Internal Auditor
- **Statement:** The module shall produce a period evidence pack per establishment containing the
  approved rule pack, contribution calculations, filing and acceptance, payment evidence, WPS file hash
  and submission result, compliance snapshot, EOSB settlements, and Qiwa contract status, with a complete
  or incomplete indicator.
- **Preconditions:** The period has at least one filing or WPS file.
- **Trigger:** Audit request, authority inquiry, or period close.
- **Outcome:** A reproducible evidence pack index with immutable references and a list of missing items.
- **Rules:** SRC-BR-117, SRC-BR-118
- **Interfaces:** EXT-SRC-GOSI-01, EXT-SRC-MUDAD-01, EXT-SRC-QIWA-01
- **Acceptance criteria:**
  1. Given a completed June 2026 GOSI filing with payment evidence and an accepted WPS file, when the
     pack is produced, then it lists every required item as present and identifies the rule pack version.
  2. Given a filing accepted without payment evidence, when the pack is produced, then the pack is marked
     incomplete and the missing payment evidence is listed.
  3. Given the same pack is produced twice for the same period and establishment, then the content is
     reproducible and the evidence identifiers are unchanged.

#### SRC-FR-043 — Monitor regulatory deadlines and escalate

- **Priority:** Must
- **Actors:** Saudi Compliance Officer, Payroll Manager, Government Relations Officer
- **Statement:** The module shall maintain a regulatory calendar from the effective rule pack for GOSI
  filing and payment, WPS file submission, Qiwa authentication, EOSB payment, and Nitaqat review, and
  shall raise reminders and overdue escalations at the configured lead times.
- **Preconditions:** The establishment has an Active rule pack and at least one open obligation.
- **Trigger:** Daily calendar evaluation.
- **Outcome:** Deadline tasks with status, owner, due date, and escalation level.
- **Rules:** SRC-BR-119, SRC-BR-120
- **Interfaces:** EXT-SRC-GOSI-01, EXT-SRC-MUDAD-01
- **Acceptance criteria:**
  1. Given a GOSI filing due on 2026-07-15 and a reminder lead time of 5 days, when the calendar is
     evaluated on 2026-07-10, then a reminder is raised to the Payroll Manager and PRO.
  2. Given the same filing remains unsubmitted on 2026-07-16, when the calendar is evaluated, then an
     overdue event of severity `High` is raised and escalated to the Saudi Compliance Officer.
  3. Given a resignation settled on 2026-06-01, when the EOSB payment deadline is calculated under the
     configured two-week resignation rule, then the deadline is 2026-06-15 and is tracked until paid.

#### SRC-FR-044 — Enforce segregation of duties on regulatory submissions

- **Priority:** Must
- **Actors:** Internal Auditor, Payroll Manager
- **Statement:** The module shall prevent the same actor from preparing and approving a GOSI filing, WPS
  file, final settlement, rule pack, or EOSB settlement, and from approving and submitting the same
  authority content where the configured dual-control rule applies.
- **Preconditions:** The object is in a state that requires approval.
- **Trigger:** Approval or submission decision.
- **Outcome:** The action is rejected and recorded, or the approval is stored with the actor evidence.
- **Rules:** SRC-BR-121, SRC-BR-122
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a WPS file prepared by one actor, when the same actor attempts to approve it, then the module
     rejects the approval with SRC-E-041.
  2. Given a GOSI filing approved by one actor, when the same actor attempts to submit it under the
     configured dual-control rule, then the module rejects the submission with SRC-E-044.
  3. Given different actors in the preparer, approver, and submitter roles, when the filing is submitted,
     then the action succeeds and all three actor references are recorded.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Every rule has an identifier, a normative statement, its scope, the moment it is enforced, and the
business error raised when it is violated. "Timing" uses the business event, not a technical trigger.
Rules that are purely definitional have no error and are marked with an em dash.

#### 4.1.1 Rule packs and effective dating

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-001 | Saudi statutory rules apply only to legal entities whose registration country is `SA`; no other jurisdiction is silently treated as Saudi. | All calculations | Establishment setup and calculation | SRC-E-080 |
| SRC-BR-002 | Every rate, threshold, cap, deadline, weight, and factor is read from an effective-dated rule-pack value for the business date; no regulatory constant is embedded in a calculation. | All calculations | Calculation | SRC-E-006 |
| SRC-BR-003 | Two Active rule packs with the same pack code may not overlap in effective dates. | Rule packs | Pack creation and activation | SRC-E-002 |
| SRC-BR-004 | A rule pack may be activated only when its legal review is `Cleared` or `NotRequired` and the approver is not the preparer. | Rule packs | Approval and activation | SRC-E-004, SRC-E-005 |
| SRC-BR-005 | Activating a new version ends the prior Active version on the day before the new effective date. | Rule packs | Activation | — |
| SRC-BR-006 | A calculation, filing, WPS file, accrual, or entitlement keeps the rule-pack version it used; later packs do not rewrite it. | All evidence | Any later change | — |
| SRC-BR-007 | A change whose effective date is in the past requires an impact assessment and an approved correction route before any adjustment is made. | Rule packs | Activation with retroactive date | SRC-E-007 |

#### 4.1.2 Establishments and worker classification

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-008 | An establishment must have a unique unified establishment number and a GOSI establishment number before it is used in a filing or WPS file. | Establishments | Activation and filing | SRC-E-010, SRC-E-011 |
| SRC-BR-009 | Mudad and Qiwa establishment identifiers are required only when the corresponding channel is electronic; a manual channel requires the authority reference instead. | Establishments | Channel configuration | — |
| SRC-BR-010 | An employee is classified as `SAUDI`, `GCC`, or `EXPATRIATE`; only these categories affect statutory treatment. | Employees | Classification | — |
| SRC-BR-011 | A Saudi employee's GOSI track is `LEGACY` when first registration is before 2024-07-03 and `NEW` when first registration is on or after that date with no prior contribution period. | Saudi employees | Classification | SRC-E-013 |
| SRC-BR-012 | A manual track override requires a recorded reason and Legal Counsel review; an override may not be used to reduce a contribution without that evidence. | Saudi employees | Classification approval | SRC-E-012 |
| SRC-BR-013 | The `NEW` track requires both a first registration on or after 2024-07-03 and no prior contribution period under the civil pension or social insurance laws. | Saudi employees | Classification and calculation | SRC-E-013 |
| SRC-BR-014 | A GCC national is treated as non-Saudi for GOSI branches unless an approved reciprocal-coverage exemption is recorded for the employee and period. | GCC employees | Classification | SRC-E-014 |
| SRC-BR-015 | WPS inclusion requires an identity document, verified bank data, an occupation code, an active establishment, and an Approved classification. | Employees | WPS assembly | SRC-E-030 |
| SRC-BR-016 | An expired Iqama or work permit suspends payroll eligibility from the expiry date until renewed evidence is recorded. | Expatriate and GCC employees | Payroll eligibility check | SRC-E-062 |

#### 4.1.3 GOSI registration

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-017 | A registration request is effective on the employee's coverage start date, which is the later of the hire date and the date coverage begins. | Joiners | Registration | — |
| SRC-BR-018 | A GOSI contribution may be filed only for an employee whose registration is `Accepted` or `EvidencePending`. | Contributions | Filing preparation | SRC-E-020 |
| SRC-BR-019 | A deregistration request is effective on the termination date and closes the employee's coverage on that date. | Leavers | Deregistration | SRC-E-025 |
| SRC-BR-020 | The final contribution is `LEAVER` when the employee did not work the full month; it is a full-month contribution when the termination date is the last day of the month. | Leavers | Final contribution | — |
| SRC-BR-021 | The local registration state must agree with the authority state; a confirmed mismatch opens a compliance event and blocks the next filing until corrected. | Registrations | Status inquiry | SRC-E-020 |

#### 4.1.4 GOSI contributions

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-022 | Contributions are calculated by the `ANNUITY`, `OCCUPATIONAL_HAZARDS`, and `SANED` branches that apply to the employee's category. | Contributions | Calculation | — |
| SRC-BR-023 | The employee and employer rates are taken from the `GosiTrack` rate step whose effective range contains the contribution month. | Contributions | Calculation | SRC-E-006 |
| SRC-BR-024 | For a non-Saudi employee, annuity and SANED amounts are zero, the employee occupational-hazards rate is zero, and the employer occupational-hazards rate applies. | Non-Saudi employees | Calculation | — |
| SRC-BR-025 | Each branch amount is rounded to two decimals; the employee and employer totals are the sums of the rounded branch amounts, not a re-rounded total rate. | Contributions | Calculation | — |
| SRC-BR-026 | A contribution amount is never negative; a correction that would reduce a prior amount is expressed as a negative retro difference in a separate record. | Contributions | Calculation and correction | SRC-E-027 |
| SRC-BR-027 | The contributory wage is basic wage plus cash housing allowance plus any configured inclusion, and excludes allowances that the rule pack marks as non-contributory. | Contributions | Calculation | — |
| SRC-BR-028 | The monthly contributory wage is capped at the effective maximum, SAR 45,000.00 by default, before rates are applied. | Contributions | Calculation | — |
| SRC-BR-029 | Wage above the cap is not carried to another month, another branch, or another employee. | Contributions | Calculation | — |
| SRC-BR-030 | Proration uses the configured basis: calendar days in the contribution month or a 30-day month. | Joiners and leavers | Calculation | SRC-E-082 |
| SRC-BR-031 | The proration factor is contributed days divided by the days in the basis period; a full month has factor 1.000000. | Joiners and leavers | Calculation | — |
| SRC-BR-032 | A retroactive adjustment uses the cap and rate step of each affected month, not the current month's parameters. | Retro contributions | Calculation | — |
| SRC-BR-033 | The retro difference is the corrected contribution minus the original contribution, branch by branch, and may be negative. | Retro contributions | Calculation | — |
| SRC-BR-034 | A retro contribution is recorded in an open contribution month as `RETRO`, links to each original month, and never edits a closed filing. | Retro contributions | Correction | SRC-E-027 |
| SRC-BR-035 | A contribution calculation is reviewed by an actor other than the preparer before it can be filed. | Contributions | Review | SRC-E-021 |
| SRC-BR-036 | Review is blocked when an employee lacks an Approved classification, lacks a registration, or has an unexplained difference against the payroll extract. | Contributions | Review | SRC-E-013, SRC-E-022 |

#### 4.1.5 GOSI filing and payment

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-037 | A filing contains only the `Reviewed` contributions for its establishment and contribution month. | Filings | Preparation | SRC-E-023 |
| SRC-BR-038 | The filing due date is derived from the effective rule pack and the configured banking calendar; a non-banking due date moves in the configured direction. | Filings | Preparation | — |
| SRC-BR-039 | Submission requires an approver other than the preparer; a late submission requires a recorded reason. | Filings | Submission | SRC-E-041 |
| SRC-BR-040 | A filing reference is unique per establishment and contribution month, and a replay returns the original result rather than creating a second filing. | Filings | Submission | SRC-E-081 |
| SRC-BR-041 | A GOSI payment must equal the declared total with zero tolerance before the filing can be marked paid. | Filings | Payment reconciliation | SRC-E-024 |
| SRC-BR-042 | A payment reference may be used for only one filing. | Filings | Payment recording | SRC-E-026 |
| SRC-BR-043 | An amendment is linked to the original filing, preserves the original unchanged, and states whether it declares a difference or a restatement. | Filings | Amendment | — |
| SRC-BR-044 | When the authority does not permit a negative declaration, a reducing amendment is recorded as a forward adjustment and disclosed as such. | Filings | Amendment | SRC-E-027 |

#### 4.1.6 WPS file assembly and validation

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-045 | A WPS file is assembled only from a committed payroll run for the establishment and period. | WPS files | Assembly | SRC-E-040 |
| SRC-BR-046 | A WPS file contains at most one included line per employee for the payroll period. | WPS files | Assembly | SRC-E-036 |
| SRC-BR-047 | The line total is basic wage plus housing allowance plus other allowances minus total deductions. | WPS lines | Validation | SRC-E-032 |
| SRC-BR-048 | No wage component, deduction, or total in a WPS line may be negative. | WPS lines | Validation | SRC-E-032 |
| SRC-BR-049 | An included line must have a positive net pay. | WPS lines | Validation | SRC-E-032 |
| SRC-BR-050 | An included line must carry a national ID, Iqama, or GCC ID. | WPS lines | Validation | SRC-E-030 |
| SRC-BR-051 | Total deductions may not exceed the configured percentage, 50 percent by default, of the GOSI-registered basic wage. | WPS lines | Validation | SRC-E-031 |
| SRC-BR-052 | Total earnings may not exceed the GOSI-registered contributory wage by more than the configured percentage, 20 percent by default. | WPS lines | Validation | SRC-E-033 |
| SRC-BR-053 | The WPS basic wage must equal the GOSI-registered basic wage within the configured tolerance, zero by default. | WPS lines | Validation | SRC-E-034 |
| SRC-BR-054 | A second payment to the same employee in the same month is excluded as a duplicate and is not counted as a separate paid employee. | WPS lines | Validation | SRC-E-036 |
| SRC-BR-055 | A new expatriate is excluded from compliance counting for the first 90 days from entry, but may still appear as a paid line. | WPS compliance | Snapshot | — |
| SRC-BR-056 | A Saudi employee counts in compliance only after a full month of service at the establishment. | WPS compliance | Snapshot | — |
| SRC-BR-057 | An included line requires verified payee bank data with a valid IBAN or the configured bank identifier. | WPS lines | Validation | SRC-E-038 |
| SRC-BR-058 | An employee whose Qiwa contract is not `Authenticated` is blocked or warned according to the configured severity before WPS inclusion. | WPS lines | Validation | SRC-E-061 |
| SRC-BR-059 | The file control totals equal the sums of the corresponding line amounts. | WPS files | Validation and lock | SRC-E-035 |
| SRC-BR-060 | The file net total equals the payroll net for the included population within the configured zero tolerance. | WPS files | Validation and lock | SRC-E-035 |
| SRC-BR-061 | A WPS file is approved by an actor other than the preparer. | WPS files | Approval | SRC-E-041 |
| SRC-BR-062 | Locking freezes the lines, totals, and content hash; later correction requires a new file version. | WPS files | Lock | SRC-E-042 |
| SRC-BR-063 | A correction creates a new file that references the file it supersedes; the prior file is never edited. | WPS files | Regeneration | — |
| SRC-BR-064 | A superseded file cannot be submitted. | WPS files | Submission | SRC-E-043 |
| SRC-BR-065 | Only a locked file may be submitted. | WPS files | Submission | SRC-E-045 |
| SRC-BR-066 | Submission is idempotent by file reference; a replay returns the original submission result. | WPS files | Submission | SRC-E-081 |
| SRC-BR-067 | Every rejection is recorded at file level and, where the authority identifies them, at line level with its code and message. | WPS submissions | Response recording | — |
| SRC-BR-068 | A rejected file requires either a corrected superseding file or a documented justification accepted by the Compliance Officer before the case is closed. | WPS submissions | Rejection handling | SRC-E-043 |

#### 4.1.7 WPS compliance and penalties

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-069 | The employee compliance ratio is paid employees divided by eligible employees; the wage ratio is paid wages divided by wages due. | WPS compliance | Snapshot | — |
| SRC-BR-070 | Eligible employees are the GOSI-registered population minus employees with an explicit and evidenced exclusion. | WPS compliance | Snapshot | — |
| SRC-BR-071 | The governing compliance metric is configured; the default is employee count, with the wage ratio reported for information. | WPS compliance | Snapshot | — |
| SRC-BR-072 | The compliance threshold is configured; the default is 80.00 percent and compliance is met when the ratio is greater than or equal to the threshold. | WPS compliance | Snapshot | — |
| SRC-BR-073 | The late-payment penalty is SAR 10,000.00 per month, configurable by effective-dated rule pack. | WPS compliance | Penalty assessment | — |
| SRC-BR-074 | Two consecutive months of late or missing files raise a partial service-suspension risk. | WPS compliance | Event recording | — |
| SRC-BR-075 | Three consecutive months of late or missing files raise a full service-suspension risk. | WPS compliance | Event recording | — |
| SRC-BR-076 | Every violation is recorded with its type, period, severity, monetary amount where applicable, and authority reference where available. | WPS compliance | Detection and resolution | — |
| SRC-BR-077 | A new expatriate's compliance exclusion runs for 90 calendar days from the entry date, inclusive of the entry date. | WPS compliance | Snapshot | — |
| SRC-BR-078 | An employee absent outside the Kingdom for the whole period is excluded for that period. | WPS compliance | Snapshot | — |
| SRC-BR-079 | A court-case exclusion requires a court reference and Compliance Officer approval. | WPS compliance | Snapshot | — |
| SRC-BR-080 | An employee not registered with GOSI is excluded from the compliance population and reported for registration follow-up. | WPS compliance | Snapshot | — |
| SRC-BR-081 | A Saudi employee is counted from the first month in which the employee was present for the full month. | WPS compliance | Snapshot | — |

#### 4.1.8 EOSB

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-082 | EOSB accrues at half a month's wage for each of the first five years and one month's wage for each subsequent year. | EOSB | Calculation | — |
| SRC-BR-083 | EOSB is calculated on the last wage actually received, subject to the configured inclusions and any Article 86 commission agreement. | EOSB | Calculation | — |
| SRC-BR-084 | Fractions of a year are paid pro rata. | EOSB | Calculation | — |
| SRC-BR-085 | Service months equal complete calendar months plus the fraction of the final month actually worked. | EOSB | Calculation | — |
| SRC-BR-086 | The gross EOSB is `last_wage × (first_tier_months × 0.5 + second_tier_months × 1.0) / 12`, rounded once to SAR minor units. | EOSB | Calculation | — |
| SRC-BR-087 | The monthly accrual is the current wage times 0.5 divided by 12 in the first five years, and times 1.0 divided by 12 thereafter. | EOSB | Accrual | — |
| SRC-BR-088 | An accrual roll-forward carries the closing balance to the next period; a closed accrual is not edited and a correction is recorded in the next open period. | EOSB | Accrual close | — |
| SRC-BR-089 | On resignation with less than two years of service, no EOSB is payable. | EOSB | Settlement calculation | — |
| SRC-BR-090 | On resignation with at least two years and at most five years of service, one-third of the EOSB is payable. | EOSB | Settlement calculation | — |
| SRC-BR-091 | On resignation with more than five years and less than ten years of service, two-thirds of the EOSB is payable. | EOSB | Settlement calculation | — |
| SRC-BR-092 | On resignation with ten years of service or more, the full EOSB is payable. | EOSB | Settlement calculation | — |
| SRC-BR-093 | The full EOSB is payable on employer termination, force majeure, or the configured marriage or childbirth exception, with evidence. | EOSB | Settlement calculation | — |
| SRC-BR-094 | A settlement amount equals the net EOSB plus any approved adjustment, and the adjustment requires a reason. | EOSB settlements | Approval | SRC-E-053 |
| SRC-BR-095 | An EOSB settlement cannot be marked paid without a payment reference and evidence. | EOSB settlements | Payment | SRC-E-050 |

#### 4.1.9 Final settlement

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-096 | A final settlement contains the approved EOSB and every payroll-supplied earning and deduction needed to discharge the leaver. | Final settlements | Assembly | SRC-E-051 |
| SRC-BR-097 | The EOSB component appears exactly once and equals the approved entitlement. | Final settlements | Assembly | SRC-E-051 |
| SRC-BR-098 | The net settlement is total earnings minus total deductions. | Final settlements | Calculation | — |
| SRC-BR-099 | A negative net settlement is not paid; it requires an approved recovery plan and a separate receivable treatment in payroll. | Final settlements | Approval | SRC-E-052 |
| SRC-BR-100 | SRC hands the settlement to PYR as a calculation result and creates no journal. | Final settlements | Handoff | — |
| SRC-BR-101 | Handoff is idempotent by result identifier; a replay returns the original acknowledgement. | Final settlements | Handoff | SRC-E-054 |

#### 4.1.10 Qiwa contracts

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-102 | A contract requires type, start date, job title, occupation code, wage terms, employee identity, and establishment before submission. | Qiwa contracts | Submission | SRC-E-063 |
| SRC-BR-103 | A contract in `Registered` or `Authenticated` status must carry a Qiwa reference. | Qiwa contracts | Status update | — |
| SRC-BR-104 | A material contract change after authentication is appended to the change history; the prior terms remain visible. | Qiwa contracts | Change | — |
| SRC-BR-105 | Contract status is checked at every WPS file assembly and at the configured periodic interval. | Qiwa contracts | WPS assembly and check | SRC-E-061 |
| SRC-BR-106 | The WPS effect of an unauthenticated contract is blocking or warning according to the configured severity. | Qiwa contracts | WPS validation | SRC-E-061 |
| SRC-BR-107 | A contract whose fixed term has ended without renewal is `Expired` and is reported. | Qiwa contracts | Periodic check | SRC-E-064 |
| SRC-BR-108 | Iqama and work-permit expiry within the configured warning window raises a warning without blocking payroll. | Expatriate and GCC employees | Eligibility check | — |
| SRC-BR-109 | An expired Iqama or work permit suspends eligibility until renewed evidence is verified. | Expatriate and GCC employees | Eligibility check | SRC-E-062 |

#### 4.1.11 Nitaqat and Saudization

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-110 | Nitaqat counts use the employees active at the establishment during the measured period. | Nitaqat | Snapshot | SRC-E-071 |
| SRC-BR-111 | A Saudi employee with a monthly wage of SAR 4,000.00 or more has weight 1.0, from SAR 3,000.00 to SAR 3,999.99 has weight 0.5, and below SAR 3,000.00 has weight 0.0. | Nitaqat | Snapshot | — |
| SRC-BR-112 | A non-Saudi employee has weight 1.0. | Nitaqat | Snapshot | — |
| SRC-BR-113 | The Saudization percentage is the weighted Saudi count divided by the weighted total count, multiplied by 100. | Nitaqat | Snapshot | — |
| SRC-BR-114 | The target percentage and band thresholds come only from the Active `SaudizationTarget` for the activity, size band, and period. | Nitaqat | Snapshot | SRC-E-070 |
| SRC-BR-115 | No universal Saudi quota is applied by the module; an absent or unapproved target produces an `UNCLASSIFIED` result. | Nitaqat | Snapshot | SRC-E-070 |
| SRC-BR-116 | A what-if simulation is stored separately and never changes the actual snapshot or employee data. | Nitaqat | Simulation | — |

#### 4.1.12 Evidence, deadlines, and controls

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| SRC-BR-117 | An evidence pack lists every required regulatory item and marks the pack incomplete when any item is missing. | Evidence | Pack production | SRC-E-072 |
| SRC-BR-118 | Verified evidence is immutable; a correction is a new evidence record that references the prior one. | Evidence | Verification | — |
| SRC-BR-119 | Regulatory deadlines are derived from the effective rule pack and the configured banking calendar. | Deadlines | Calendar evaluation | — |
| SRC-BR-120 | Reminder and escalation lead times are configured per deadline type, with at least one reminder before the due date and one escalation after it. | Deadlines | Calendar evaluation | — |
| SRC-BR-121 | The preparer of a filing, WPS file, final settlement, rule pack, or EOSB settlement may not approve it. | Controls | Approval | SRC-E-041 |
| SRC-BR-122 | Where dual control is configured, the approver of authority content may not submit it. | Controls | Submission | SRC-E-044 |

### 4.2 Calculation Rules

Every calculation states its inputs, formula, rounding point and mode, sign convention, worked example,
and edge values. Amounts are SAR decimal strings with two decimals. Unless stated otherwise, rounding is
`ROUND_HALF_UP` to the target currency's minor units at the final monetary step only. *(Shared
definition, locally restated.)*

#### 4.2.1 SRC-CALC-001 — Contributory wage and cap

- **Inputs:** `basic_wage` (money), `housing_allowance` (money, cash only), `other_included_amounts`
  (money, from configured contributory elements), `wage_cap` (money, from the GosiTrack rate step),
  `cap_basis` (enum).
- **Formula:**
  `gross_wage_base = basic_wage + housing_allowance + other_included_amounts`
  `contributory_wage = MIN(gross_wage_base, wage_cap)`
- **Rounding:** Each input is already at two decimals. The sum and the `MIN` are exact; no rounding is
  applied before the cap. The cap itself is stored at two decimals.
- **Sign convention:** All inputs are non-negative. A negative input is a validation failure; the
  calculation never nets a negative allowance against a positive one.
- **Worked example A:** basic SAR 30,000.00 + housing SAR 20,000.00 = SAR 50,000.00, capped at
  SAR 45,000.00.
- **Worked example B:** basic SAR 9,000.00 + housing SAR 3,000.00 = SAR 12,000.00, below the cap, so the
  contributory wage is SAR 12,000.00.
- **Edge values:** Housing provided in kind contributes SAR 0.00 under the default inclusion rule; a
  capped wage equal to the cap is not "over cap"; a zero contributory wage produces a zero contribution
  record with a reason, not a skipped employee; an employee with no basic wage is rejected rather than
  treated as zero.

#### 4.2.2 SRC-CALC-002 — GOSI branch contributions

- **Inputs:** `contributory_wage` (money), `track_code`, the rate step effective in the contribution
  month with `annuity_employee_percent`, `annuity_employer_percent`, `hazards_employer_percent`,
  `saned_employee_percent`, `saned_employer_percent`.
- **Formula:** for each applicable branch `b`:
  `employee_amount(b) = ROUND_HALF_UP(contributory_wage × employee_rate(b), 2)`
  `employer_amount(b) = ROUND_HALF_UP(contributory_wage × employer_rate(b), 2)`
  `employee_total = SUM(employee_amount(b))`
  `employer_total = SUM(employer_amount(b))`
  `total_contribution = employee_total + employer_total`
- **Rounding:** Each branch amount is rounded independently to two decimals. Totals are sums of the
  rounded branch amounts; the total rate is never applied to the wage as a single multiplication.
- **Sign convention:** Amounts are non-negative. Rates are decimal fractions, so 9.75 percent is
  `0.0975`.
- **Worked example A (legacy, wage 12,000.00):** annuity employee SAR 1,080.00 and employer SAR 1,080.00;
  occupational hazards employer SAR 240.00; SANED employee SAR 90.00 and employer SAR 90.00. Employee
  total SAR 1,170.00; employer total SAR 1,410.00; total SAR 2,580.00.
- **Worked example B (new track at 2026-07-01, wage 12,000.00):** annuity 10.00 percent each gives
  SAR 1,200.00 each; hazards SAR 240.00; SANED SAR 90.00 each. Employee total SAR 1,290.00; employer total
  SAR 1,530.00; total SAR 2,820.00.
- **Worked example C (non-Saudi, wage 12,000.00):** annuity and SANED are not applicable; employer
  occupational hazards at 2.00 percent is SAR 240.00; employee total SAR 0.00; total SAR 240.00.
- **Edge values:** A zero rate produces a zero branch amount and the branch is retained for evidence; an
  unknown track or missing rate step blocks calculation with SRC-E-006; a rate change mid-month does not
  split the month, because the contribution month selects one rate step by its first day unless the rule
  pack explicitly defines a mid-month step.

#### 4.2.3 SRC-CALC-003 — Proration for joiners and leavers

- **Inputs:** capped monthly contributory wage, coverage start and end dates, contribution month,
  `proration_basis` (`CALENDAR_DAYS` or `THIRTY_DAY_MONTH`).
- **Formula:**
  `days_in_basis = days in the contribution month` for `CALENDAR_DAYS`, or `30` for `THIRTY_DAY_MONTH`
  `days_contributory = inclusive days of coverage inside the contribution month`
  `factor = days_contributory / days_in_basis`
  `prorated_wage = ROUND_HALF_UP(capped_monthly_wage × factor, 2)`
- **Rounding:** The factor is carried at 12 significant digits; the prorated wage is rounded to two
  decimals once, before branch rates are applied. Branch amounts are then rounded under SRC-CALC-002.
- **Sign convention:** Factor is between 0 and 1 for a partial month, exactly 1 for a full month.
- **Worked example A (calendar basis, July):** monthly wage SAR 12,000.00, joined 2026-07-17, 15 days of
  31; factor 0.483871; prorated wage SAR 5,806.45; legacy employee SAR 566.13 and employer SAR 682.26.
- **Worked example B (30-day basis, July):** the same joiner has 15 days of 30; factor 0.500000;
  prorated wage SAR 6,000.00; legacy employee SAR 585.00 and employer SAR 705.00.
- **Edge values:** A joiner on the first day and a leaver on the last day both have factor 1.000000; a
  February calendar basis uses 28 or 29 days; a coverage period entirely outside the month produces no
  contribution; a zero-day coverage period is rejected with SRC-E-082 rather than producing a zero
  contribution.

#### 4.2.4 SRC-CALC-004 — Retroactive contribution difference

- **Inputs:** original contribution per branch, corrected wage base for each affected month, that
  month's cap and rate step, the affected contribution months.
- **Formula:** for each month `m` and branch `b`:
  `corrected_amount(m,b) = ROUND_HALF_UP(MIN(corrected_wage_base(m), cap(m)) × rate(m,b), 2)`
  `difference(m,b) = corrected_amount(m,b) - original_amount(m,b)`
  `total_difference = SUM over m and b of difference(m,b)`
- **Rounding:** Each corrected branch amount is rounded to two decimals before subtraction, matching how
  the original was calculated. The total is the exact sum of the rounded differences.
- **Sign convention:** A positive difference is additional contribution payable; a negative difference
  is a credit. A single contribution record may contain positive and negative branch differences, but its
  declared net is the algebraic sum.
- **Worked example:** legacy employee, contributory wage corrected from SAR 10,000.00 to SAR 12,000.00
  effective 2026-05-01; May and June were filed at the old wage. Original total per month SAR 2,150.00;
  corrected total per month SAR 2,580.00; difference SAR 195.00 employee and SAR 235.00 employer per
  month; two months give SAR 390.00 employee, SAR 470.00 employer, and SAR 860.00 total.
- **Edge values:** The cap is applied separately in each month, so a correction above the cap in one
  month does not increase another; a rate change between the original and corrected month uses each
  month's own rate step; a retro for a closed filing is linked to an amendment and never edits the
  closed filing.

#### 4.2.5 SRC-CALC-005 — Control totals for filings and WPS files

- **Inputs:** a set of contribution records or WPS lines; the corresponding payroll control amounts.
- **Formula:**
  `record_count = COUNT(included records)`
  `total(field) = SUM(field over included records)`
  `net_total = total(basic_wage) + total(housing_allowance) + total(other_allowances) - total(total_deductions)`
  `difference = net_total - payroll_net_total`
- **Rounding:** Field sums are exact sums of two-decimal amounts; totals are not re-rounded. A zero
  tolerance applies unless a configuration states a rounding tolerance.
- **Sign convention:** Totals are non-negative; a negative difference is a shortfall against payroll, a
  positive difference is an excess.
- **Worked example:** three WPS lines with basic 6,000.00 / 4,000.00 / 3,000.00, housing 2,000.00 /
  1,500.00 / 1,000.00, other 500.00 / 0.00 / 250.00, and deductions 1,000.00 / 1,500.00 / 250.00. The
  totals are SAR 13,000.00 basic, SAR 4,500.00 housing, SAR 750.00 other, SAR 2,750.00 deductions, net
  SAR 15,500.00; line nets are 7,500.00, 4,000.00, and 4,000.00, which sum to 15,500.00.
- **Edge values:** Excluded lines are not included in any total; a zero-line file is invalid; a
  difference of SAR 0.01 blocks lock and raises SRC-E-035; a manually adjusted total is never accepted
  in place of the computed total.

#### 4.2.6 SRC-CALC-006 — WPS deduction cap

- **Inputs:** `total_deductions` (money), `gosi_basic_wage` (money), `deduction_cap_percent`
  (default 50.00 percent).
- **Formula:** `cap = ROUND_HALF_UP(gosi_basic_wage × deduction_cap_percent / 100, 2)`;
  the line passes when `total_deductions <= cap`.
- **Rounding:** The cap is rounded to two decimals before comparison. The comparison uses the rounded cap
  and the line's stated deductions, so a SAR 0.01 breach is a breach.
- **Sign convention:** Deductions and cap are non-negative. A negative deduction is a validation failure,
  not a negative cap.
- **Worked example A:** basic SAR 6,000.00 gives a cap of SAR 3,000.00; deductions of SAR 1,000.00 pass.
- **Worked example B:** basic SAR 4,000.00 gives a cap of SAR 2,000.00; deductions of SAR 2,500.00 fail by
  SAR 500.00 and raise SRC-E-031.
- **Edge values:** A zero basic wage gives a zero cap, so any deduction fails; the cap applies to the
  GOSI-registered basic wage, not the WPS basic wage, when the two differ; disciplinary fines remain
  subject to the separate statutory limit on fines per month, which the rule pack configures and the
  module reports even when the overall deduction cap is not breached.

#### 4.2.7 SRC-CALC-007 — WPS wage-increase test

- **Inputs:** `total_earnings` (basic + housing + other allowances), `gosi_contributory_wage`,
  `wage_increase_tolerance_percent` (default 20.00 percent).
- **Formula:**
  `increase_percent = (total_earnings - gosi_contributory_wage) / gosi_contributory_wage × 100`
  the line passes when `increase_percent <= wage_increase_tolerance_percent`.
- **Rounding:** The percentage is calculated at 6 decimal places and compared at 4 decimal places; it is
  reported at 2 decimal places. The monetary values are not rounded before the comparison.
- **Sign convention:** A negative increase is a reduction and passes this test; it is reported separately
  because an unexplained reduction may indicate an underpayment.
- **Worked example A:** total earnings SAR 8,500.00 against a GOSI contributory wage of SAR 8,000.00 gives
  6.2500 percent, which passes the 20 percent tolerance.
- **Worked example B:** total earnings SAR 10,000.00 against SAR 8,000.00 gives 25.0000 percent, which
  fails and raises SRC-E-033.
- **Edge values:** A zero GOSI contributory wage cannot be tested and blocks the line with SRC-E-039; an
  increase of exactly 20.0000 percent passes; the test basis (total earnings or basic wage) is configured
  and recorded on the file because authorities and legal interpretation may differ.

#### 4.2.8 SRC-CALC-008 — WPS compliance ratio

- **Inputs:** `gosi_registered_employee_count`, exclusion counts by reason, `paid_employee_count`,
  `wage_due_total`, `wage_paid_total`, `governing_metric`, `threshold`.
- **Formula:**
  `eligible_employee_count = gosi_registered_employee_count - SUM(exclusion counts)`
  `employee_compliance_ratio = paid_employee_count / eligible_employee_count`
  `wage_compliance_ratio = wage_paid_total / wage_due_total`
  `compliant = (ratio of the governing metric >= threshold)`
- **Rounding:** Ratios are calculated at 6 decimal places, stored at 4 decimal places, displayed as a
  percentage at 2 decimal places, and compared at 4 decimal places. The threshold is stored as a decimal
  fraction, so 80 percent is `0.8000`.
- **Sign convention:** Both ratios are between 0 and 1; a paid amount above the due amount is capped at
  1.0000 for the ratio and reported as an overpayment exception.
- **Worked example A:** 95 eligible employees and 76 paid gives 0.8000 (80.00 percent) against a 0.8000
  threshold, so the establishment is compliant.
- **Worked example B:** 96 eligible employees and 72 paid gives 0.7500 (75.00 percent), so the
  establishment is non-compliant and a `NON_COMPLIANCE_RATIO` event is opened.
- **Worked example C:** wage due SAR 1,000,000.00 and wage paid SAR 790,000.00 gives 0.7900 (79.00
  percent), which is reported as the wage ratio but does not change an employee-count result when that is
  the governing metric.
- **Edge values:** When `eligible_employee_count` is zero, the ratio is 0.0000 and the snapshot is marked
  non-compliant with reason "no eligible population" but without a penalty event; an excluded employee is
  removed from both the numerator and the denominator; a partially accepted file counts only accepted
  paid lines.

#### 4.2.9 SRC-CALC-009 — EOSB gross entitlement

- **Inputs:** `service_months` (decimal), `last_wage` components (basic + included housing and allowances,
  excluding commissions excluded by an Article 86 agreement), `first_tier_months`,
  `second_tier_months`.
- **Formula:**
  `last_wage_total = basic_wage + included_housing + included_other - excluded_commission`
  `first_tier_months = MIN(service_months, 60)`
  `second_tier_months = MAX(service_months - 60, 0)`
  `gross_eosb = ROUND_HALF_UP(last_wage_total × (first_tier_months × 0.5 + second_tier_months × 1.0) / 12, 2)`
- **Rounding:** The month factors are kept exact until the final multiplication; `entitlement_months` is
  stored for display only and is never rounded before the amount. The gross amount is rounded once to two
  decimals.
- **Sign convention:** Amounts and service months are non-negative. A negative last-wage component is a
  validation failure.
- **Worked example A:** 40 months of service, last wage SAR 15,000.00, first tier 40, second tier 0;
  entitlement months 1.666667; gross SAR 25,000.00.
- **Worked example B:** 72 months, last wage SAR 15,000.00; first tier 60, second tier 12; entitlement
  months 3.500000; gross SAR 52,500.00.
- **Worked example C:** 132 months, last wage SAR 15,000.00; first tier 60, second tier 72; entitlement
  months 8.500000; gross SAR 127,500.00.
- **Worked example D:** 40.5 months, last wage SAR 15,000.00; entitlement months 1.687500; gross
  SAR 25,312.50.
- **Edge values:** Service under one month is pro-rated by the partial-month fraction; the GOSI wage cap
  does not cap EOSB; a zero last wage produces zero EOSB but still requires a recorded reason; the
  Article 86 commission exclusion requires a written agreement reference.

#### 4.2.10 SRC-CALC-010 — Resignation factor and net EOSB

- **Inputs:** `service_months`, `termination_reason_category`, exception evidence, `gross_eosb`.
- **Formula:**
  `factor = 0` when reason is `RESIGNATION` and `service_months < 24`
  `factor = 1/3` when reason is `RESIGNATION` and `24 <= service_months <= 60`
  `factor = 2/3` when reason is `RESIGNATION` and `60 < service_months < 120`
  `factor = 1` when reason is `RESIGNATION` and `service_months >= 120`
  `factor = 1` for `EMPLOYER_TERMINATION`, `CONTRACT_EXPIRY`, `FORCE_MAJEURE`, `DEATH`, and an approved
  `MARRIAGE_CHILDBIRTH` exception
  `net_eosb = ROUND_HALF_UP(gross_eosb × factor, 2)`
- **Rounding:** The factor is kept as an exact rational until multiplication; the net amount is rounded
  once to two decimals. One-third of SAR 25,000.00 is SAR 8,333.33, not SAR 8,333.34.
- **Sign convention:** Factor is between 0 and 1; net EOSB is non-negative.
- **Worked example A:** 23 months, resignation, gross SAR 14,375.00, factor 0, net SAR 0.00.
- **Worked example B:** 40 months, resignation, gross SAR 25,000.00, factor one-third, net SAR 8,333.33.
- **Worked example C:** 72 months, resignation, gross SAR 52,500.00, factor two-thirds, net SAR 35,000.00.
- **Worked example D:** 132 months, resignation, gross SAR 127,500.00, factor 1, net SAR 127,500.00.
- **Worked example E:** 40 months, employer termination, gross SAR 25,000.00, factor 1, net SAR 25,000.00.
- **Edge values:** Exactly 24 months enters the one-third tier; exactly 60 months remains in the
  one-third tier because the law says "not more than five years"; exactly 120 months receives the full
  award; a resignation under two years has a zero net but the accrued expense already recorded remains a
  management estimate and is reversed through the accrual, not by editing the entitlement.

#### 4.2.11 SRC-CALC-011 — Monthly EOSB accrual

- **Inputs:** `wage_basis` (current monthly wage), `service_months_at_period_end`, accrual rates 0.5 and
  1.0 months per year.
- **Formula:** `annual_accrual_rate = 0.5` when `service_months_at_period_end < 60`, otherwise `1.0`;
  `monthly_accrual = ROUND_HALF_UP(wage_basis × annual_accrual_rate / 12, 2)`;
  `closing_accrued = opening_accrued + monthly_accrual`.
- **Rounding:** The monthly accrual is rounded to two decimals before being added to the opening balance;
  the roll-forward is the sum of rounded monthly amounts.
- **Sign convention:** Accrual is non-negative; a negative wage basis is rejected.
- **Worked example A:** wage SAR 15,000.00 at 24 months gives SAR 625.00 per month.
- **Worked example B:** the same wage after 60 completed months gives SAR 1,250.00 per month.
- **Edge values:** A period that crosses the 60-month boundary is split at the boundary so that the months
  before it accrue at 0.5 and the months after at 1.0; a closed period is not recalculated; a zero wage
  produces a zero accrual and an exception report.

#### 4.2.12 SRC-CALC-012 — Final settlement net

- **Inputs:** earnings components (`EOSB`, `LEAVE_PAYOUT`, `NOTICE_PAY`, `OTHER_EARNING`) and deduction
  components (`NOTICE_SHORTFALL`, `LOAN_DEDUCTION`, `ADVANCE_DEDUCTION`, `GOSI_ADJUSTMENT`,
  `WPS_ADJUSTMENT`, `OTHER_DEDUCTION`), each with a signed amount and source.
- **Formula:**
  `total_earnings = SUM(earning components)`
  `total_deductions = SUM(deduction components)`
  `net_settlement = total_earnings - total_deductions`
- **Rounding:** Each component is stated at two decimals; totals are exact sums; the net is not
  re-rounded.
- **Sign convention:** Earnings and deductions are entered as positive amounts and classified by type;
  the net may be negative only for reporting and requires the recovery path in SRC-BR-099.
- **Worked example:** EOSB SAR 35,000.00 + leave payout SAR 9,000.00 + air ticket SAR 2,000.00 = earnings
  SAR 46,000.00; loan deduction SAR 7,000.00 = deductions SAR 7,000.00; net SAR 39,000.00.
- **Edge values:** A GOSI or WPS adjustment may be an earning or a deduction depending on its sign and is
  classified explicitly; a zero net settlement is valid but requires approval; a duplicate component type
  is rejected except for `OTHER_EARNING` and `OTHER_DEDUCTION`, which may repeat with distinct notes.

#### 4.2.13 SRC-CALC-013 — Saudization percentage and band

- **Inputs:** counts of Saudi employees by wage weight, count of non-Saudi employees, wage-weight rules,
  target percentage, band thresholds.
- **Formula:**
  `weighted_saudi_count = saudi_full_weight × 1.0 + saudi_half_weight × 0.5 + saudi_zero_weight × 0.0`
  `weighted_total_count = weighted_saudi_count + non_saudi × 1.0`
  `saudization_percentage = weighted_saudi_count / weighted_total_count × 100`
  `band = the highest band whose min_percentage <= saudization_percentage`
  `compliant = saudization_percentage >= target_percentage`
- **Rounding:** Weighted counts are exact quarter units; the percentage is calculated at 6 decimal places,
  compared at 4 decimal places, and displayed at 2 decimal places. Threshold comparison uses the
  unrounded percentage, so 27.9999 percent is below a 28.00 percent threshold.
- **Sign convention:** Counts and percentages are non-negative; the percentage is capped at 100.00 for
  display when counts are corrected.
- **Worked example A:** 18 full-weight, 6 half-weight, 2 zero-weight Saudis and 54 non-Saudis give a
  weighted Saudi count of 21.0, a weighted total of 75.0, and 28.00 percent.
- **Worked example B:** adding five full-weight Saudis gives 26.0 of 80.0, or 32.50 percent, which is
  `HIGH_GREEN` under thresholds of 40/32/28/24.
- **Worked example C:** removing two full-weight Saudis gives 19.0 of 73.0, or 26.03 percent, which is
  `LOW_GREEN` and non-compliant against a 28.00 percent target.
- **Edge values:** A zero total workforce gives 0.00 percent and an `UNCLASSIFIED` result; a Saudi wage
  exactly SAR 4,000.00 is full weight and exactly SAR 3,000.00 is half weight; a Saudi below SAR 3,000.00
  is counted in the population but contributes zero weight.

### 4.3 Validation Rules

Validation rules state what is checked, on which object, at which business moment, and whether a failure
blocks the action or produces a warning. Blocking failures are raised as business errors in §4.4.

| Validation | Object | Checked when | Result on failure |
|---|---|---|---|
| Establishment completeness | `SaudiEstablishment` | Activation and every filing or WPS assembly | Blocking (SRC-E-010, SRC-E-011) |
| Rule-pack coverage | Any calculation | Calculation, filing, accrual, entitlement | Blocking (SRC-E-006) |
| Rule-pack overlap | `SaudiRulePack` | Creation and activation | Blocking (SRC-E-002) |
| Classification completeness | `SaudiEmployeeProfile` | Contribution calculation, WPS assembly | Blocking (SRC-E-013) |
| Identity presence | WPS line | Validation | Blocking (SRC-E-030) |
| Identity uniqueness | `SaudiEmployeeProfile` | Profile creation and WPS assembly | Blocking; duplicate identity cannot be paid twice |
| Non-negative amounts | Every money field in a contribution, WPS line, or settlement | Entry and validation | Blocking (SRC-E-032) |
| WPS total formula | WPS line | Validation | Blocking (SRC-E-032) |
| WPS positive net | WPS line | Validation | Blocking (SRC-E-032) |
| Deduction cap | WPS line | Validation | Blocking (SRC-E-031) |
| Wage-increase tolerance | WPS line | Validation | Blocking (SRC-E-033) |
| Basic-wage equality | WPS line | Validation | Blocking (SRC-E-034) |
| Duplicate payment | WPS file | Validation | Exclude duplicate line and report (SRC-E-036) |
| Bank verification | WPS line | Validation | Blocking (SRC-E-038) |
| Qiwa authentication | WPS line | Validation | Blocking or warning by configuration (SRC-E-061) |
| Document expiry | Employee profile | WPS assembly and daily eligibility check | Blocking for expired; warning inside the window (SRC-E-062) |
| Filing population | `GosiFiling` | Preparation | Blocking (SRC-E-023) |
| Filing totals | `GosiFiling` | Preparation and submission | Blocking (SRC-E-022, SRC-E-035) |
| Payment equality | `GosiFiling` | Payment recording | Blocking (SRC-E-024) |
| Amendment linkage | `GosiFiling` | Amendment preparation | Blocking if the original is not identified |
| EOSB service dates | `EosbEntitlement` | Calculation | Blocking if end precedes start or service is zero |
| EOSB wage completeness | `EosbEntitlement` | Calculation | Blocking if a required wage component is missing |
| Settlement conservation | `FinalSettlement` | Calculation and approval | Blocking (SRC-E-051, SRC-E-052) |
| Nitaqat population | `NitaqatSnapshot` | Calculation | Blocking if counts do not reconcile to active employees (SRC-E-071) |
| Saudization target | `NitaqatSnapshot` | Calculation | Warning and `UNCLASSIFIED` (SRC-E-070) |
| Evidence hash | `RegulatoryEvidence` | Verification | Blocking verification if the hash does not match |
| Currency | All statutory amounts | Entry and calculation | Blocking (SRC-E-080) |
| Approval separation | Filing, WPS file, settlement, rule pack | Approval | Blocking (SRC-E-041) |
| Submission separation | Authority content under dual control | Submission | Blocking (SRC-E-044) |
| Reference uniqueness | Filing, WPS file, payment, handoff | Creation and submission | Blocking duplicate creation (SRC-E-081) |

### 4.4 Error Catalog

Errors are business events with a business meaning. The class follows the local taxonomy:
`VALIDATION`, `POLICY`, `DUPLICATE`, `PERIOD`, `APPROVAL`, `RECONCILIATION`, `IMMUTABLE`, `DEPENDENCY`,
`COMPLIANCE`. *(Shared definition, locally restated.)*

#### 4.4.1 Rule packs and configuration

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-002 | VALIDATION | Rule-pack effective dates overlap an Active version of the same code | "This rule pack overlaps an active version for the same dates." | Adjust the effective range or supersede the active version first. |
| SRC-E-003 | VALIDATION | A parameter code is not in the configuration catalogue | "Parameter code is not recognised." | Correct the code or add the parameter to the catalogue through change control. |
| SRC-E-004 | APPROVAL | The rule-pack approver is the preparer | "The rule pack must be approved by a different actor." | Assign an authorized second approver. |
| SRC-E-005 | COMPLIANCE | Legal review is not cleared | "Legal review is still pending for this rule pack." | Complete Legal Counsel review or record a not-required decision. |
| SRC-E-006 | COMPLIANCE | No Active rule pack covers the business date | "No approved Saudi rule pack covers this date." | Load and approve a pack for the period. |
| SRC-E-007 | COMPLIANCE | A retroactive effective date has no approved impact assessment | "A retroactive rule change requires an approved impact assessment." | Run SRC-FR-003 and approve the correction route. |
| SRC-E-080 | VALIDATION | Legal entity is not Saudi or an amount is not SAR | "Saudi regulatory processing requires a Saudi entity and SAR amounts." | Correct the entity or currency; do not convert statutory amounts in this module. |

#### 4.4.2 Establishments and classification

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-010 | DUPLICATE | Unified establishment number already exists | "This unified establishment number is already registered." | Open the existing establishment or correct the number. |
| SRC-E-011 | VALIDATION | GOSI establishment number is missing | "The GOSI establishment number is required before use." | Enter the number from the GOSI registration. |
| SRC-E-012 | APPROVAL | Manual track override without Legal Counsel review | "A manual GOSI track override requires legal review." | Obtain and record the review, or use the automated track. |
| SRC-E-013 | VALIDATION | Classification missing, unapproved, or contradictory | "The worker classification is missing, unapproved, or contradictory." | Correct and approve the classification before calculating. |
| SRC-E-014 | COMPLIANCE | GCC reciprocal exemption is not approved | "No approved reciprocal-coverage exemption exists for this GCC employee." | Obtain approval or apply the non-Saudi treatment. |

#### 4.4.3 GOSI registration, contribution, and filing

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-020 | DUPLICATE | An open registration request exists | "An open GOSI registration already exists for this employee." | Complete or cancel the open request. |
| SRC-E-021 | APPROVAL | Reviewer is the preparer | "The reviewer must be different from the preparer." | Assign an independent reviewer. |
| SRC-E-022 | RECONCILIATION | Contribution total differs from the payroll extract | "The contribution total differs from payroll by the stated amount." | Investigate the employee or wage difference and record the explanation. |
| SRC-E-023 | VALIDATION | Filing contains an unfinished contribution | "The filing contains contributions that are not reviewed." | Complete review or remove the employee from the filing population. |
| SRC-E-024 | RECONCILIATION | Payment does not equal the declared total | "The GOSI payment does not equal the declared amount." | Correct the payment or record the shortfall and settle it. |
| SRC-E-025 | VALIDATION | Deregistration date precedes service start | "The deregistration date cannot precede the service start date." | Correct the termination or service date. |
| SRC-E-026 | DUPLICATE | Payment reference already used | "This payment reference is already recorded." | Use the correct reference or open the existing payment. |
| SRC-E-027 | POLICY | Negative amendment is not permitted | "A reducing amendment cannot be declared negatively; record a forward adjustment." | Record the credit as a forward adjustment with disclosure. |

#### 4.4.4 WPS file and submission

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-030 | VALIDATION | WPS line lacks a national ID or Iqama | "The employee has no national ID or Iqama for the wage file." | Complete the identity and revalidate. |
| SRC-E-031 | COMPLIANCE | Deductions exceed the cap | "Deductions exceed 50 percent of the GOSI basic wage by the stated amount." | Reduce deductions or obtain an approved correction before resubmission. |
| SRC-E-032 | COMPLIANCE | Net pay is zero or negative, or an amount is negative | "The WPS line total must be positive and no amount may be negative." | Correct the wage or deduction components. |
| SRC-E-033 | COMPLIANCE | Earnings exceed the GOSI wage tolerance | "Earnings exceed the GOSI-registered wage by more than 20 percent." | Align the wage, correct the GOSI registration, or document the approved reason. |
| SRC-E-034 | COMPLIANCE | Basic wage differs from GOSI basic wage | "The WPS basic wage does not equal the GOSI-registered basic wage." | Correct the wage or update the GOSI registration. |
| SRC-E-035 | RECONCILIATION | Control totals do not reconcile | "The file totals do not equal the line sums or the payroll total." | Correct the lines or the payroll extract; do not override the total. |
| SRC-E-036 | DUPLICATE | Duplicate payment to the same employee | "A second payment to this employee in the period is excluded as a duplicate." | Remove the duplicate line and confirm the intended payment. |
| SRC-E-038 | VALIDATION | Bank account is not verified | "The payee bank account is not verified." | Verify the account or use the approved manual payment evidence. |
| SRC-E-039 | VALIDATION | GOSI contributory wage is unavailable | "No GOSI contributory wage is available for the wage-increase test." | Complete the GOSI registration or correct the profile. |
| SRC-E-040 | DEPENDENCY | Payroll run is not committed | "The payroll run must be committed before a wage file can be assembled." | Commit the run or use the approved manual extract. |
| SRC-E-041 | APPROVAL | Approver is the preparer or is not authorized | "This document must be approved by a different authorized actor." | Assign an authorized second approver. |
| SRC-E-042 | IMMUTABLE | Edit attempted on a locked file | "The WPS file is locked and cannot be edited." | Create a superseding file. |
| SRC-E-043 | COMPLIANCE | Superseded or rejected file submitted | "This file cannot be submitted in its current state." | Submit only the current accepted-eligible file. |
| SRC-E-044 | APPROVAL | Submitter is the approver under dual control | "Dual control requires a submitter different from the approver." | Assign a different submitter. |
| SRC-E-045 | VALIDATION | File is not locked | "Only a locked wage file can be submitted." | Complete validation, approval, and lock. |

#### 4.4.5 EOSB and final settlement

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-050 | VALIDATION | Settlement paid without evidence | "Payment evidence is required before the settlement is marked paid." | Upload the payment receipt or bank confirmation. |
| SRC-E-051 | DUPLICATE | EOSB component appears more than once | "The final settlement may contain only one EOSB component." | Remove the duplicate component and reconcile totals. |
| SRC-E-052 | POLICY | Deductions exceed earnings | "Deductions exceed earnings; a recovery plan is required." | Approve a recovery plan and record the receivable. |
| SRC-E-053 | VALIDATION | Settlement amount does not match entitlement plus adjustment | "The settlement amount does not equal the approved entitlement." | Correct the amount or record the approved adjustment. |
| SRC-E-054 | DUPLICATE | Final settlement handoff already acknowledged | "This final settlement has already been handed to payroll." | Open the existing handoff or reverse it before resending. |

#### 4.4.6 Qiwa contracts

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-060 | DUPLICATE | Authenticated contract already exists | "An authenticated Qiwa contract already exists for this employee and start date." | Update the existing contract or use the change process. |
| SRC-E-061 | COMPLIANCE | Contract is not authenticated | "The Qiwa contract is not authenticated." | Complete authentication or obtain the configured exception approval. |
| SRC-E-062 | COMPLIANCE | Iqama or work permit expired | "The employee's Iqama or work permit has expired." | Renew the document and record the evidence before restoring eligibility. |
| SRC-E-063 | VALIDATION | Contract terms incomplete or invalid | "The contract is missing required terms or has invalid dates and wages." | Correct the contract terms before submission. |
| SRC-E-064 | COMPLIANCE | Contract expired | "The fixed-term contract has expired." | Renew or terminate the contract and update Qiwa. |

#### 4.4.7 Nitaqat, evidence, and controls

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| SRC-E-070 | COMPLIANCE | No Active Saudization target | "No approved Saudization target covers this activity and size band." | Load and approve the target; the result remains unclassified. |
| SRC-E-071 | VALIDATION | Nitaqat population does not reconcile | "The Nitaqat population does not reconcile to active employees." | Correct the population or the effective dates and recalculate. |
| SRC-E-072 | COMPLIANCE | Evidence pack is incomplete | "The evidence pack is missing required regulatory evidence." | Complete the missing evidence and regenerate the pack. |
| SRC-E-081 | DUPLICATE | Filing, file, or payment reference already exists | "This reference already exists." | Open the existing record or correct the reference. |
| SRC-E-082 | VALIDATION | Proration basis or coverage produces no valid contribution days | "No valid contribution days exist for this coverage period." | Correct the coverage dates or the proration basis. |

## 5. Algorithms

Algorithms are deterministic business procedures. They use the pseudocode conventions of this
specification: uppercase keywords, `LET` for assignment, `=` for equality, `<>` for inequality,
`ROUND_HALF_UP(x, c)` for ties-away-from-zero rounding to `c` decimals, and explicit error raising.
Every algorithm states its inputs, outputs, preconditions, postconditions, error behavior, and a worked
example.

**Configuration rule.** Every numeric threshold, rate, cap, deadline, weight, and tier boundary used by
an algorithm is the effective value of a parameter defined in §10 and carried by the Active rule pack.
Literals in the pseudocode are the configured defaults, shown only so the worked example can be
reproduced; an implementation reads the parameter and must not embed the literal.

### 5.1 SRC-ALG-001 — Resolve the Saudi rule pack and GOSI track

```text
ALGORITHM SRC-ALG-001 — Resolve the Saudi rule pack and GOSI track

INPUT:
  employee_id: uuid
  contribution_month: string(7)          // YYYY-MM
  new_entrant_cutoff_date: date          // SRC-CFG-008
OUTPUT:
  rule_pack_id: uuid
  classification_id: uuid
  track_code: enum(LEGACY | NEW | NOT_APPLICABLE)
  rate_step: object                      // branch rates, wage cap, effective range

PRECONDITIONS:
  - the employee has an active SaudiEmployeeProfile
  - the contribution month is a valid calendar month

POSTCONDITIONS:
  - exactly one Active rule pack covers the first day of the contribution month
  - exactly one rate step covers the first day of the contribution month
  - no contribution or filing is created by this algorithm

STEPS:
  1. LET month_start := first calendar day of contribution_month
  2. LET packs := SaudiRulePack WHERE jurisdiction = "SA"
                   AND status = "Active"
                   AND effective_from <= month_start
                   AND (effective_to IS NULL OR effective_to >= month_start)
  3. IF COUNT(packs) <> 1 THEN RAISE SRC-E-006
  4. LET class := WorkerClassification WHERE employee_id = employee_id
                   AND status = "Approved"
                   AND effective_from <= month_start
                   AND (effective_to IS NULL OR effective_to >= month_start)
  5. IF class IS NULL OR COUNT(class) > 1 THEN RAISE SRC-E-013
  6. LET profile := SaudiEmployeeProfile WHERE employee_id = employee_id AND status <> "Terminated"
  7. IF class.track_basis = "MANUAL_OVERRIDE" THEN
       IF class.legal_review_reference IS NULL THEN RAISE SRC-E-012
       LET track_code := class.gosi_track_code
     ELSE IF profile.nationality_category <> "SAUDI" THEN
       LET track_code := "NOT_APPLICABLE"
     ELSE IF profile.gosi_first_registration_date < new_entrant_cutoff_date THEN
       LET track_code := "LEGACY"
     ELSE IF profile.prior_contribution_period = true THEN
       LET track_code := "LEGACY"
     ELSE
       LET track_code := "NEW"
  8. IF profile.nationality_category = "GCC" AND no approved reciprocal exemption exists THEN
       LET track_code := "NOT_APPLICABLE"
  9. LET track := GosiTrack WHERE track_code = track_code
                   AND applicability matches profile.nationality_category
                   AND status = "Active"
 10. IF track IS NULL THEN RAISE SRC-E-006
 11. LET step := track.rate_steps WHERE effective_from <= month_start
                   AND (effective_to IS NULL OR effective_to >= month_start)
 12. IF COUNT(step) <> 1 THEN RAISE SRC-E-006
 13. RETURN packs[1].rule_pack_id, class.classification_id, track_code, step

ERRORS:
  - SRC-E-006 when no single pack or rate step covers the month
  - SRC-E-012 when a manual override lacks legal review
  - SRC-E-013 when the classification is missing, unapproved, or ambiguous

EXAMPLE:
  Employee A: Saudi, first GOSI registration 2024-06-30, no override.
  Contribution month 2026-07 → LEGACY; step effective 2025-07-01 has 9.75% employee,
  11.75% employer, SAR 45,000.00 cap.
  Employee B: Saudi, first registration 2024-07-04, prior contribution period false.
  Contribution month 2026-07 → NEW; step effective 2026-07-01 has 10.75% employee,
  12.75% employer, SAR 45,000.00 cap.
  Employee C: expatriate, contribution month 2026-07 → NOT_APPLICABLE (non-Saudi);
  occupational hazards employer rate 2.00%, no annuity or SANED.
```

### 5.2 SRC-ALG-002 — Calculate a GOSI contribution

```text
ALGORITHM SRC-ALG-002 — Calculate a GOSI contribution

INPUT:
  employee_id: uuid
  contribution_month: string(7)
  wage_input: object                     // basic_wage, housing_allowance, other_included_amounts
  service_start_date: date
  service_end_date: date or null
  proration_basis: enum(CALENDAR_DAYS | THIRTY_DAY_MONTH)
OUTPUT:
  contribution: GosiContribution          // status Calculated

PRECONDITIONS:
  - SRC-ALG-001 resolves a pack, classification, track, and rate step
  - all wage amounts are non-negative and in SAR

POSTCONDITIONS:
  - contribution.contributory_wage = MIN(wage base, step.wage_cap)
  - contribution.total_contribution = employee_total + employer_total
  - the contribution is persisted once for the employee and month as REGULAR, JOINER, or LEAVER

STEPS:
  1. LET resolved := SRC-ALG-001(employee_id, contribution_month)
  2. IF any wage amount < 0 OR wage currency <> "SAR" THEN RAISE SRC-E-080
  3. LET gross_base := wage_input.basic_wage
                        + wage_input.housing_allowance
                        + wage_input.other_included_amounts
  4. LET contributory := MIN(gross_base, resolved.rate_step.wage_cap)
  5. LET month_start := first day of contribution_month
     LET month_end := last day of contribution_month
     LET coverage_start := MAX(service_start_date, month_start)
     LET coverage_end := MIN(COALESCE(service_end_date, month_end), month_end)
  6. IF coverage_end < coverage_start THEN RAISE SRC-E-082
  7. LET days_in_basis := days in contribution_month IF proration_basis = "CALENDAR_DAYS"
                          ELSE 30
     LET days_contributory := coverage_end - coverage_start + 1
     LET factor := days_contributory / days_in_basis
  8. LET prorated_wage := ROUND_HALF_UP(contributory * factor, 2)
  9. LET branches := applicable branches for resolved.track_code and nationality category
 10. FOR EACH branch IN branches:
       LET employee_amount := ROUND_HALF_UP(prorated_wage * branch.employee_rate, 2)
       LET employer_amount := ROUND_HALF_UP(prorated_wage * branch.employer_rate, 2)
       APPEND {branch, employee_amount, employer_amount} TO contribution.branches
 11. LET employee_total := SUM(contribution.branches.employee_amount)
     LET employer_total := SUM(contribution.branches.employer_amount)
     LET total := employee_total + employer_total
 12. LET contribution_type := "JOINER" IF service_start_date inside contribution_month
                              ELSE "LEAVER" IF service_end_date inside contribution_month
                              ELSE "REGULAR"
 13. PERSIST contribution WITH status "Calculated", rule_pack_id, rate_step_effective_from,
       proration {days_contributory, days_in_basis, basis, factor}
 14. RETURN contribution

ERRORS:
  - SRC-E-006 when no pack or rate step covers the month
  - SRC-E-013 when the classification is missing or ambiguous
  - SRC-E-080 when an amount is negative or not SAR
  - SRC-E-082 when coverage produces no valid days

EXAMPLE A (legacy, full month):
  basic 9,000.00 + housing 3,000.00 = 12,000.00; cap 45,000.00; factor 1.000000.
  Annuity 1,080.00 each; hazards 240.00 employer; SANED 90.00 each.
  employee_total 1,170.00; employer_total 1,410.00; total 2,580.00.
EXAMPLE B (new track, July 2026, full month):
  same 12,000.00; annuity 1,200.00 each; hazards 240.00; SANED 90.00 each.
  employee_total 1,290.00; employer_total 1,530.00; total 2,820.00.
EXAMPLE C (legacy joiner, 2026-07-17, calendar basis):
  capped monthly wage 12,000.00; days 15 of 31; factor 0.483871;
  prorated 5,806.45; employee 566.13; employer 682.26; total 1,248.39.
```

### 5.3 SRC-ALG-003 — Calculate a retroactive GOSI adjustment

```text
ALGORITHM SRC-ALG-003 — Calculate a retroactive GOSI adjustment

INPUT:
  employee_id: uuid
  affected_months: list<string(7)>       // ordered ascending
  corrected_wage_by_month: map<string(7), object>
  target_contribution_month: string(7)   // open month that receives the adjustment
OUTPUT:
  retro_contributions: list<GosiContribution>   // contribution_type RETRO
  total_difference: money

PRECONDITIONS:
  - an approved wage, classification, or rule-impact correction identifies the affected months
  - the target contribution month is not closed
  - an original contribution exists for each affected month, or the month is documented as unregistered

POSTCONDITIONS:
  - each difference uses the cap and rate step of its own month
  - the original contributions are unchanged
  - the sum of retro differences equals the sum of the per-month differences

STEPS:
  1. LET differences := empty list
  2. FOR EACH month IN affected_months ORDER BY month ASC:
       LET resolved := SRC-ALG-001(employee_id, month)
       LET original := GosiContribution WHERE employee_id, month, type <> "RETRO", status <> "Reversed"
       LET corrected := calculate_branch_amounts(corrected_wage_by_month[month],
                          resolved.rate_step, resolved.track_code)
       FOR EACH branch IN corrected.branches:
         LET diff := branch.corrected_amount - COALESCE(original.branch_amount, 0)
         IF diff <> 0 THEN APPEND {month, branch, diff} TO differences
  3. IF differences IS EMPTY THEN RETURN empty list, 0.00
  4. CREATE retro WITH contribution_month = target_contribution_month,
       contribution_type = "RETRO", status = "Calculated",
       reverses_contribution_id = NULL,
       links[] = affected_months
  5. FOR EACH difference: SET retro branch amount := difference; APPEND original month reference
  6. LET retro.employee_total := SUM(employee differences)
     LET retro.employer_total := SUM(employer differences)
     LET retro.total_contribution := employee_total + employer_total
  7. RETURN [retro], retro.total_contribution

ERRORS:
  - SRC-E-006 when a month has no resolvable pack or rate step
  - SRC-E-027 when the correction must be declared as a forward adjustment
  - SRC-E-082 when a coverage period has no valid contribution days

EXAMPLE:
  Legacy employee; wage corrected from 10,000.00 to 12,000.00 effective 2026-05-01.
  May and June were filed at the old wage; target month July 2026.
  Original per month: 975.00 employee + 1,175.00 employer = 2,150.00.
  Corrected per month: 1,170.00 employee + 1,410.00 employer = 2,580.00.
  Difference per month: 195.00 employee + 235.00 employer = 430.00.
  Two months: 390.00 employee + 470.00 employer = 860.00 total difference.
```

### 5.4 SRC-ALG-004 — Assemble and validate a WPS file

```text
ALGORITHM SRC-ALG-004 — Assemble and validate a WPS file

INPUT:
  payroll_run_id: uuid
  establishment_id: uuid
  payroll_period: string(7)
  payroll_lines: list<PayrollEmployeeView>
  rule_pack: SaudiRulePack
  deduction_cap_percent: rate             // SRC-CFG-015
  wage_increase_tolerance_percent: rate   // SRC-CFG-016
  new_expat_days: int                     // SRC-CFG-017
  qiwa_severity: enum(BLOCK | WARN)       // SRC-CFG-025
OUTPUT:
  wps_file: WpsFile
  lines: list<WpsFileLine>
  exceptions: list<object>               // duplicates, exclusions, missing profiles

PRECONDITIONS:
  - the payroll run is Committed
  - the establishment is Active and has a unified establishment number
  - every payroll line is in SAR

POSTCONDITIONS:
  - every line satisfies the total formula and the positive-net rule
  - file control totals equal the sums of the lines
  - an employee appears at most once as a paid line in the period
  - compliance exclusions are recorded without removing a paid line from the file

STEPS:
  1. IF payroll_run.status <> "Committed" THEN RAISE SRC-E-040
  2. IF establishment.unified_establishment_number IS NULL
       OR establishment.gosi_establishment_number IS NULL THEN RAISE SRC-E-011
  3. CREATE file WITH status "Draft", payroll_period, pay_date, file_reference,
       format_version, rule_pack_id, payroll_run_id
     LET period_start := first day of payroll_period
     LET period_end := last day of payroll_period
  4. LET seen_employees := set of employee_id already in an Accepted or Locked file for the period
  5. FOR EACH payroll_line IN payroll_lines ORDER BY employee_id:
       LET profile := SaudiEmployeeProfile WHERE employee_id = payroll_line.employee_id
       IF profile IS NULL THEN
         APPEND {employee_id, reason: "PROFILE_MISSING"} TO exceptions
         CONTINUE
       IF payroll_line.employee_id IN seen_employees THEN
         APPEND {employee_id, reason: "DUPLICATE_PAYMENT"} TO exceptions
         RAISE_EVENT DUPLICATE_PAYMENT
         CONTINUE
       LET gross := payroll_line.basic_wage + payroll_line.housing_allowance
                    + SUM(payroll_line.other_allowances.amount)
       LET deductions := SUM(payroll_line.deductions.amount)
       LET net := gross - deductions
       LET codes := empty list
       IF payroll_line.basic_wage < 0 OR payroll_line.housing_allowance < 0
          OR deductions < 0 THEN APPEND "NEGATIVE_AMOUNT" TO codes
       IF net <= 0 THEN APPEND "ZERO_OR_NEGATIVE_NET" TO codes
       IF profile.identity_type IS NULL OR profile.identity_number_masked IS NULL
          THEN APPEND "MISSING_IDENTITY" TO codes
       IF profile.gosi_basic_wage IS NULL OR profile.gosi_contributory_wage IS NULL
          THEN APPEND "GOSI_WAGE_MISSING" TO codes
       ELSE
         IF deductions > ROUND_HALF_UP(profile.gosi_basic_wage * deduction_cap_percent / 100, 2)
            THEN APPEND "DEDUCTION_CAP" TO codes
         IF profile.gosi_contributory_wage > 0 AND
            (gross - profile.gosi_contributory_wage) / profile.gosi_contributory_wage
            > wage_increase_tolerance_percent / 100 THEN APPEND "WAGE_INCREASE" TO codes
         IF ABS(payroll_line.basic_wage - profile.gosi_basic_wage) > 0.00
            THEN APPEND "BASIC_MISMATCH" TO codes
       IF profile.payroll_bank_verified = false THEN APPEND "BANK_UNVERIFIED" TO codes
       LET contract := QiwaContract WHERE qiwa_contract_id = profile.qiwa_contract_id
       IF contract IS NULL OR contract.status <> "Authenticated"
          THEN IF qiwa_severity = "BLOCK" THEN APPEND "QIWA_NOT_AUTHENTICATED" TO codes
       IF (profile.iqama_expiry_date IS NOT NULL AND profile.iqama_expiry_date < period_end)
          OR (profile.work_permit_expiry_date IS NOT NULL
              AND profile.work_permit_expiry_date < period_end)
          THEN APPEND "DOCUMENT_EXPIRED" TO codes
       LET compliance := determine_compliance_flag(profile, period_start, period_end)
       APPEND line WITH basic, housing, other, deductions, net,
         gosi_basic_wage, gosi_contributory_wage, identity, bank,
         compliance_counted = compliance.counted,
         compliance_exclusion_reason = compliance.reason,
         validation_status = "Rejected" IF codes not empty ELSE "Valid",
         rejection_codes = codes
  6. LET file.totals := {SUM(basic), SUM(housing), SUM(other), SUM(deductions), SUM(net)}
     LET file.line_count := COUNT(lines)
     LET payroll_included_net := SUM(payroll_line net for lines that produced a WPS line)
  7. IF file.totals.net <> payroll_included_net THEN
       RAISE SRC-E-035
  8. IF any line.validation_status = "Rejected" THEN
       SET file.status := "Draft"
     ELSE
       SET file.status := "Validated"
  9. RETURN file, lines, exceptions

FUNCTION determine_compliance_flag(profile, period_start, period_end):
  IF profile.gosi_registration_status NOT IN ("Accepted", "EvidencePending")
    THEN RETURN {counted: false, reason: "NOT_GOSI_REGISTERED"}
  IF profile.nationality_category = "EXPATRIATE"
     AND period_end <= DATE_ADD(profile.entry_date, new_expat_days - 1)
    THEN RETURN {counted: false, reason: "NEW_EXPAT_90_DAYS"}
  IF profile.outside_kingdom_from <= period_start
     AND profile.outside_kingdom_to >= period_end
    THEN RETURN {counted: false, reason: "OUTSIDE_KINGDOM"}
  IF profile.court_case_reference IS NOT NULL
    THEN RETURN {counted: false, reason: "COURT_CASE"}
  IF profile.nationality_category = "SAUDI"
     AND (profile.hire_date > period_start
          OR (profile.termination_date IS NOT NULL AND profile.termination_date < period_end))
    THEN RETURN {counted: false, reason: "SAUDI_NOT_FULL_MONTH"}
  RETURN {counted: true, reason: "NONE"}

ERRORS:
  - SRC-E-011 when an establishment identifier is missing
  - SRC-E-030, SRC-E-031, SRC-E-032, SRC-E-033, SRC-E-034, SRC-E-038,
    SRC-E-039, SRC-E-061, SRC-E-062 for line-level rejection codes
  - SRC-E-035 when control totals do not reconcile to payroll
  - SRC-E-040 when the payroll run is not committed

EXAMPLE:
  Three payroll employees with basic 6,000.00 / 4,000.00 / 3,000.00,
  housing 2,000.00 / 1,500.00 / 1,000.00, other 500.00 / 0.00 / 250.00,
  and deductions 1,000.00 / 1,500.00 / 250.00.
  All three pass; totals are 13,000.00 basic, 4,500.00 housing, 750.00 other,
  2,750.00 deductions, 15,500.00 net; file status Validated.
  A fourth payroll line repeats employee 1: excluded as DUPLICATE_PAYMENT and
  the file still contains three lines.
  A line with basic 4,000.00 and deductions 2,500.00 is Rejected with
  DEDUCTION_CAP because the cap is 2,000.00.
```

### 5.5 SRC-ALG-005 — Assess WPS compliance and penalty exposure

```text
ALGORITHM SRC-ALG-005 — Assess WPS compliance and penalty exposure

INPUT:
  establishment_id: uuid
  payroll_period: string(7)
  accepted_file: WpsFile
  registered_population: list<SaudiEmployeeProfile>
  payroll_due_by_employee: map<uuid, money>
  governing_metric: enum(EMPLOYEE_COUNT | WAGE_AMOUNT)
  threshold: rate
  penalty_per_month: money
  suspension_thresholds: object{partial_months int, full_months int}
OUTPUT:
  snapshot: WpsComplianceSnapshot
  events: list<WpsComplianceEvent>

PRECONDITIONS:
  - the period's WPS file is Accepted or PartiallyAccepted
  - the GOSI-registered population for the period is known

POSTCONDITIONS:
  - eligible = registered - explicit exclusions
  - the snapshot records both ratios and the governing result
  - penalty exposure reflects unpaid or late months, not merely a low ratio

STEPS:
  1. LET period_start := first day of payroll_period
     LET period_end := last day of payroll_period
  2. LET registered_count := COUNT(registered_population)
  3. LET excluded := empty map
     FOR EACH profile IN registered_population:
       LET flag := determine_compliance_flag(profile, period_start, period_end)
       // same exclusion function as SRC-ALG-004
       IF flag.counted = false THEN
         SET excluded[flag.reason] := excluded[flag.reason] + 1
     LET excluded_count := SUM(excluded.values)
  4. LET eligible_count := registered_count - excluded_count
  5. LET paid_count := COUNT(DISTINCT accepted_file.lines WHERE compliance_counted = true)
  6. LET employee_ratio := paid_count / eligible_count IF eligible_count > 0 ELSE 0
  7. LET wage_due := SUM(payroll_due_by_employee[e] for eligible employees e)
     LET wage_paid := SUM(accepted_file.lines.net_pay WHERE compliance_counted = true)
     LET wage_ratio := MIN(wage_paid / wage_due, 1) IF wage_due > 0 ELSE 0
  8. LET governing_ratio := employee_ratio IF governing_metric = "EMPLOYEE_COUNT"
                            ELSE wage_ratio
  9. LET compliant := governing_ratio >= threshold
 10. CREATE snapshot WITH counts, ratios, governing_metric, threshold, compliant
 11. IF compliant = false THEN
       RAISE EVENT NON_COMPLIANCE_RATIO WITH severity "High"
 12. LET unpaid_months := COUNT consecutive periods in the last 12 where wages were unpaid
       or the file was late
 13. IF unpaid_months >= suspension_thresholds.partial_months THEN
       RAISE EVENT SERVICE_SUSPENSION WITH severity "Critical", scope "Partial"
 14. IF unpaid_months >= suspension_thresholds.full_months THEN
       RAISE EVENT SERVICE_SUSPENSION WITH severity "Critical", scope "Full"
 15. IF unpaid_months > 0 THEN
       LET exposure := penalty_per_month * unpaid_months
       RAISE EVENT PENALTY_ASSESSED WITH amount = exposure
 16. RETURN snapshot, events

ERRORS:
  - SRC-E-035 when the registered population and the accepted file population cannot be reconciled
  - SRC-E-006 when no Active rule pack supplies the compliance parameters

EXAMPLE A:
  registered 100; exclusions 5 (3 new expatriates, 2 Saudi not full month);
  eligible 95; paid 76; employee ratio 0.8000; threshold 0.8000 → compliant.
  Wage due 1,000,000.00; wage paid 790,000.00; wage ratio 0.7900 reported.
EXAMPLE B:
  registered 100; exclusions 4; eligible 96; paid 72; ratio 0.7500 → non-compliant.
  Two consecutive months unpaid: penalty exposure 2 × 10,000.00 = 20,000.00;
  partial suspension event at month 2; full suspension event at month 3.
```

### 5.6 SRC-ALG-006 — Calculate EOSB entitlement and resignation factor

```text
ALGORITHM SRC-ALG-006 — Calculate EOSB entitlement and resignation factor

INPUT:
  employee_id: uuid
  service_start_date: date
  service_end_date: date
  termination_reason_category: enum(...)
  last_wage_input: object{basic_wage, housing_allowance, included_other, excluded_commission}
  exception_evidence: object or null
  first_tier_limit_months: int            // SRC-CFG-021
  resignation_tiers: object{under_two_years_max int, two_to_five_max int, five_to_ten_max int}  // SRC-CFG-022
OUTPUT:
  entitlement: EosbEntitlement            // status Calculated

PRECONDITIONS:
  - service_end_date >= service_start_date
  - termination reason category is recorded
  - last-wage components are complete and non-negative

POSTCONDITIONS:
  - service_months = complete months + partial-month fraction
  - first_tier_months = MIN(service_months, first_tier_limit_months)
  - second_tier_months = MAX(service_months - first_tier_limit_months, 0)
  - net_eosb = gross_eosb × factor, rounded once

STEPS:
  1. LET complete_months := number of complete calendar months from service_start_date
       to service_end_date
  2. LET final_month_days := days in the calendar month containing service_end_date
     LET days_worked_in_final_month := day-of-month(service_end_date)
     LET partial := 0 IF service_end_date is the last day of its month
                    ELSE days_worked_in_final_month / final_month_days
  3. LET service_months := complete_months + partial
  4. LET first_tier := MIN(service_months, first_tier_limit_months)
     LET second_tier := MAX(service_months - first_tier_limit_months, 0)
  5. LET last_wage := last_wage_input.basic_wage
                      + last_wage_input.housing_allowance
                      + last_wage_input.included_other
                      - last_wage_input.excluded_commission
  6. LET gross := ROUND_HALF_UP(
         last_wage * (first_tier * 0.5 + second_tier * 1.0) / 12, 2)
  7. LET factor := 0
     IF termination_reason_category IN ("EMPLOYER_TERMINATION", "CONTRACT_EXPIRY",
                                        "FORCE_MAJEURE", "DEATH")
       THEN LET factor := 1
     ELSE IF termination_reason_category = "MARRIAGE_CHILDBIRTH"
       AND exception_evidence is verified THEN LET factor := 1
     ELSE IF service_months < resignation_tiers.under_two_years_max THEN LET factor := 0
     ELSE IF service_months <= resignation_tiers.two_to_five_max THEN LET factor := 1/3
     ELSE IF service_months < resignation_tiers.five_to_ten_max THEN LET factor := 2/3
     ELSE LET factor := 1
  8. LET net := ROUND_HALF_UP(gross * factor, 2)
  9. PERSIST entitlement WITH status "Calculated", factor_reason, calculation_basis
 10. RETURN entitlement

ERRORS:
  - SRC-E-013 when the termination category is missing or inconsistent
  - SRC-E-053 when the wage basis is incomplete

EXAMPLE A:
  2022-06-01 to 2025-10-01 = 40 complete months; partial 0; first tier 40; second 0.
  last wage 15,000.00; gross = 15,000 × (40 × 0.5) / 12 = 25,000.00.
  Resignation factor 1/3; net = 8,333.33.
EXAMPLE B:
  72 months; gross = 15,000 × (30 + 12) / 12 = 52,500.00; factor 2/3; net 35,000.00.
EXAMPLE C:
  132 months; gross = 15,000 × (30 + 72) / 12 = 127,500.00; factor 1; net 127,500.00.
EXAMPLE D:
  40.5 months; gross = 15,000 × (40.5 × 0.5) / 12 = 25,312.50;
  factor 1/3; net 8,437.50.
```

### 5.7 SRC-ALG-007 — Assemble a final settlement

```text
ALGORITHM SRC-ALG-007 — Assemble a final settlement

INPUT:
  employee_id: uuid
  entitlement: EosbEntitlement            // status Approved
  payroll_components: list<object{type, amount, source, evidence_ref}>
  manual_components: list<object{type, amount, note, approved_by}>
OUTPUT:
  final_settlement: FinalSettlement        // status Calculated

PRECONDITIONS:
  - the entitlement is Approved and belongs to the employee
  - the termination date and last working day are final
  - every component amount is in SAR and non-negative

POSTCONDITIONS:
  - exactly one EOSB component, equal to the entitlement's net EOSB
  - total earnings and total deductions equal the sums of their component types
  - net settlement = total earnings - total deductions

STEPS:
  1. LET components := empty list
  2. APPEND {type: "EOSB", amount: entitlement.net_eosb, source: "SRC"} TO components
  3. FOR EACH payroll_component IN payroll_components:
       IF payroll_component.type = "EOSB" THEN RAISE SRC-E-051
       APPEND payroll_component TO components
  4. FOR EACH manual_component IN manual_components:
       IF manual_component.approved_by IS NULL THEN RAISE SRC-E-053
       APPEND manual_component TO components
  5. LET total_earnings := SUM(components WHERE type IN
       ("EOSB", "LEAVE_PAYOUT", "NOTICE_PAY", "OTHER_EARNING"))
     LET total_deductions := SUM(components WHERE type IN
       ("NOTICE_SHORTFALL", "LOAN_DEDUCTION", "ADVANCE_DEDUCTION",
        "GOSI_ADJUSTMENT", "WPS_ADJUSTMENT", "OTHER_DEDUCTION"))
  6. LET net := total_earnings - total_deductions
  7. IF net < 0 THEN RAISE SRC-E-052
  8. PERSIST final_settlement WITH components, totals, net, status "Calculated"
  9. RETURN final_settlement

ERRORS:
  - SRC-E-051 when the EOSB component is duplicated
  - SRC-E-052 when deductions exceed earnings
  - SRC-E-053 when a manual component has no approval

EXAMPLE:
  EOSB 35,000.00; leave payout 9,000.00; air ticket 2,000.00;
  loan deduction 7,000.00.
  total earnings 46,000.00; total deductions 7,000.00; net 39,000.00.
  No journal is produced; after approval the result is handed to PYR through
  EXT-SRC-PYR-02.
```

### 5.8 SRC-ALG-008 — Capture a Nitaqat snapshot and classify the band

```text
ALGORITHM SRC-ALG-008 — Capture a Nitaqat snapshot and classify the band

INPUT:
  establishment_id: uuid
  period: string(7)
  population: list<object{employee_id, nationality_category, monthly_wage, active_from, active_to}>
  target: SaudizationTarget               // Active for activity, size band, period
  averaging_months: int
OUTPUT:
  snapshot: NitaqatSnapshot
  band: enum(PLATINUM | HIGH_GREEN | MID_GREEN | LOW_GREEN | RED | UNCLASSIFIED)

PRECONDITIONS:
  - the establishment has an activity code and size band
  - the population is the employee population active in the measured months
  - an Active target exists, or the result is UNCLASSIFIED

POSTCONDITIONS:
  - weighted counts use the configured wage weights
  - the percentage is calculated before any display rounding
  - the snapshot is immutable after creation

STEPS:
  1. IF target IS NULL THEN
       CREATE snapshot WITH band "UNCLASSIFIED", compliant false
       RAISE SRC-E-070
       RETURN snapshot, "UNCLASSIFIED"
  2. LET months := the last averaging_months months ending with period
  3. FOR EACH month IN months:
       LET active := population WHERE active_from <= month.end
                       AND (active_to IS NULL OR active_to >= month.start)
       LET full := COUNT(active WHERE nationality = "SAUDI" AND monthly_wage >= 4,000.00)
       LET half := COUNT(active WHERE nationality = "SAUDI"
                          AND monthly_wage >= 3,000.00 AND monthly_wage < 4,000.00)
       LET zero := COUNT(active WHERE nationality = "SAUDI" AND monthly_wage < 3,000.00)
       LET non_saudi := COUNT(active WHERE nationality <> "SAUDI")
       LET weighted_saudi_month := full * 1.0 + half * 0.5 + zero * 0.0
       LET weighted_total_month := weighted_saudi_month + non_saudi * 1.0
       APPEND {weighted_saudi_month, weighted_total_month} TO monthly_counts
  4. LET weighted_saudi := AVERAGE(monthly_counts.weighted_saudi_month)
     LET weighted_total := AVERAGE(monthly_counts.weighted_total_month)
  5. LET percentage := weighted_saudi / weighted_total * 100 IF weighted_total > 0 ELSE 0
  6. LET band := "RED"
     FOR EACH threshold IN target.band_thresholds ORDER BY min_percentage DESC:
       IF percentage >= threshold.min_percentage THEN
         LET band := threshold.band
         BREAK
  7. LET compliant := percentage >= target.target_percentage
  8. PERSIST snapshot WITH counts, weighted counts, percentage, target, band, compliant
  9. RETURN snapshot, band

ERRORS:
  - SRC-E-070 when no Active target exists
  - SRC-E-071 when the population cannot be reconciled to active employees

EXAMPLE:
  18 Saudis at or above 4,000.00; 6 between 3,000.00 and 3,999.99; 2 below 3,000.00;
  54 non-Saudis.
  weighted_saudi = 18 + 3 + 0 = 21.0; weighted_total = 21.0 + 54 = 75.0;
  percentage = 28.00%.
  Thresholds 40/32/28/24 → band MID_GREEN; target 28.00% → compliant.
  What-if: +5 full-weight Saudis → 26.0 / 80.0 = 32.50% → HIGH_GREEN.
  What-if: -2 full-weight Saudis → 19.0 / 73.0 = 26.03% → LOW_GREEN, non-compliant.
```

### 5.9 SRC-ALG-009 — Check Qiwa contract and document eligibility

```text
ALGORITHM SRC-ALG-009 — Check Qiwa contract and document eligibility

INPUT:
  employee_id: uuid
  period_start: date
  period_end: date
  contract: QiwaContract or null
  profile: SaudiEmployeeProfile
  qiwa_severity: enum(BLOCK | WARN)
  document_warning_days: int
OUTPUT:
  eligible: bool
  findings: list<object{code, severity, message}>

PRECONDITIONS:
  - the employee profile exists
  - the period is a valid payroll period

POSTCONDITIONS:
  - a missing or unauthenticated contract produces a finding at the configured severity
  - an expired Iqama or work permit always blocks eligibility
  - a contract expiring inside the period produces an expiry finding

STEPS:
  1. LET findings := empty list
  2. IF contract IS NULL THEN
       APPEND {code: "QIWA_MISSING", severity: qiwa_severity} TO findings
     ELSE IF contract.status <> "Authenticated" THEN
       APPEND {code: "QIWA_NOT_AUTHENTICATED", severity: qiwa_severity} TO findings
     ELSE IF contract.contract_type = "FIXED_TERM" AND contract.end_date < period_end THEN
       APPEND {code: "QIWA_EXPIRED", severity: "BLOCK"} TO findings
  3. IF profile.iqama_expiry_date IS NOT NULL AND profile.iqama_expiry_date < period_end THEN
       APPEND {code: "IQAMA_EXPIRED", severity: "BLOCK"} TO findings
       SET profile.status := "Suspended"
     ELSE IF profile.iqama_expiry_date <= DATE_ADD(period_end, document_warning_days) THEN
       APPEND {code: "IQAMA_EXPIRING", severity: "WARN"} TO findings
  4. IF profile.work_permit_expiry_date IS NOT NULL
        AND profile.work_permit_expiry_date < period_end THEN
       APPEND {code: "WORK_PERMIT_EXPIRED", severity: "BLOCK"} TO findings
       SET profile.status := "Suspended"
     ELSE IF profile.work_permit_expiry_date <= DATE_ADD(period_end, document_warning_days) THEN
       APPEND {code: "WORK_PERMIT_EXPIRING", severity: "WARN"} TO findings
  5. IF contract IS NOT NULL AND contract.status = "Authenticated" THEN
       LET contract_wage := contract.basic_wage + contract.housing_allowance
       IF ABS(contract_wage - profile.gosi_contributory_wage) > 0.00 THEN
         APPEND {code: "CONTRACT_WAGE_MISMATCH", severity: "WARN"} TO findings
  6. LET eligible := NOT ANY(findings WHERE severity = "BLOCK")
  7. RETURN eligible, findings

ERRORS:
  - SRC-E-061 when an unauthenticated contract blocks WPS inclusion
  - SRC-E-062 when an expired Iqama or work permit blocks payroll eligibility
  - SRC-E-064 when a fixed-term contract has expired

EXAMPLE:
  Contract authenticated on 2026-05-28 for a start date of 2026-06-01;
  Iqama valid to 2027-05-31; warning window 30 days.
  June 2026 check → no findings; eligible true.
  Contract only Registered → finding QIWA_NOT_AUTHENTICATED at BLOCK; eligible false.
  Iqama valid to 2026-06-30 with period end 2026-06-30 → IQAMA_EXPIRING warning only.
  Iqama valid to 2026-05-31 → IQAMA_EXPIRED; profile Suspended; eligible false.
```

## 6. End-to-End Processes

Each process describes the business sequence, the actors, the controls, the outputs, and the exception
paths. System steps are business events, not screen actions.

### 6.1 SRC-PROC-001 — Monthly Saudi payroll compliance cycle

- **Purpose:** Turn a committed Saudi payroll run into a paid GOSI obligation, an accepted WPS file, a
  compliance position, and a complete evidence pack.
- **Trigger:** Payroll run reaches `Committed` for a Saudi pay group.
- **Actors:** Payroll Specialist, Payroll Manager, Government Relations Officer, Finance and Treasury
  Officer, Saudi Compliance Officer.
- **Inputs:** Committed payroll run and employee lines; employee profiles; establishment data; the
  effective rule pack; the GOSI-registered wage values.

**Steps:**

1. Confirm the payroll run is `Committed`, the establishment is Active, and exactly one rule pack covers
   the contribution month.
2. Calculate GOSI contributions for the covered population (SRC-FR-011), applying the track, cap, and
   proration rules (SRC-FR-012, SRC-FR-013).
3. Review the contribution population and totals; resolve missing classifications, registration gaps,
   and payroll differences (SRC-FR-015).
4. Prepare the GOSI filing, confirm the due date, and submit or record the manual filing (SRC-FR-016,
   SRC-FR-017).
5. Record the GOSI payment and reconcile it to the accepted filing; close the filing only at zero
   difference (SRC-FR-018).
6. Assemble the WPS file from the same payroll run (SRC-FR-020), validate every line (SRC-FR-021), and
   prove the control totals (SRC-FR-022).
7. Approve and lock the WPS file; submit it through Mudad or record the manual submission (SRC-FR-023,
   SRC-FR-025).
8. Handle any rejection, correct the affected lines, and resubmit a superseding file (SRC-FR-026).
9. Calculate the compliance snapshot and record any violation or suspension exposure (SRC-FR-027,
   SRC-FR-028).
10. Produce the period evidence pack and confirm completeness before the period is closed (SRC-FR-042).

**Outputs:** Reviewed contributions, accepted GOSI filing and payment evidence, accepted WPS file and
submission evidence, compliance snapshot, violation register, evidence pack.

**Controls:** Preparer/approver separation on contributions and WPS files; zero-tolerance filing and
control-total reconciliation; authority references mandatory for acceptance; all evidence immutable.

**Exceptions:** No rule pack (SRC-E-006) stops the cycle; a rejected filing or WPS file returns to
correction; a payment shortfall remains open until settled; a compliance ratio below threshold escalates
to the Saudi Compliance Officer without blocking the next payroll.

### 6.2 SRC-PROC-002 — New joiner classification and GOSI registration

- **Purpose:** Ensure a new employee is correctly classified, registered, contracted, and eligible before
  the first wage file.
- **Trigger:** Hire date reached or first payroll inclusion.
- **Actors:** HRS Administrator, Saudi Compliance Officer, Government Relations Officer.
- **Inputs:** Identity, nationality, hire and service dates, contract terms, establishment, prior GOSI
  history.

**Steps:**

1. Create or update the `SaudiEmployeeProfile` with identity, nationality, occupation, contract type,
   bank data, and document expiry dates (SRC-FR-007).
2. Determine the nationality category and GOSI track from first registration and prior contribution
   evidence; approve the classification (SRC-FR-005, SRC-FR-006).
3. Register the employee with GOSI effective on the coverage start date (SRC-FR-008).
4. Submit or record the Qiwa contract and track its authentication (SRC-FR-036, SRC-FR-037).
5. Check Iqama and work-permit validity before the first WPS file (SRC-FR-038).
6. Record the authority acceptance and evidence; resolve any mismatch before calculation (SRC-FR-010).

**Outputs:** Approved classification, GOSI registration request and evidence, Qiwa contract status, WPS
eligibility flag.

**Controls:** Classification approval by a second actor; legal review for manual track overrides;
registration evidence required before filing; unauthenticated contract or expired document blocks WPS.

**Exceptions:** Rejected GOSI registration requires correction before the first contribution; a
contradictory cohort blocks calculation; a Qiwa rejection requires corrected contract terms.

### 6.3 SRC-PROC-003 — Leaver EOSB and final settlement

- **Purpose:** Calculate, approve, and hand off a compliant final settlement for a leaver.
- **Trigger:** Termination or resignation recorded with a final termination date.
- **Actors:** Payroll Specialist, Saudi Compliance Officer, Legal Counsel, Payroll Manager, Finance and
  Treasury Officer.
- **Inputs:** Service dates, termination reason category, last wage, leave payout and other payroll
  components, loans and advances, exception evidence.

**Steps:**

1. Confirm the termination date, last working day, and reason category; record exception evidence if
   claimed (SRC-FR-005).
2. Calculate the EOSB entitlement from service months, last wage, tier split, and factor (SRC-FR-030,
   SRC-FR-032).
3. Review and approve the entitlement; obtain Legal Counsel confirmation for disputed causes or
   exceptions (SRC-FR-033).
4. Obtain the leave payout, notice, and other components from payroll; assemble the final settlement
   (SRC-FR-034).
5. Confirm the net settlement, resolve negative net through a recovery plan, and approve (SRC-FR-034).
6. Hand off the approved settlement to PYR for payment and posting; store the acknowledgement
   (SRC-FR-035).
7. Deregister the employee from GOSI effective on the termination date (SRC-FR-009).
8. Record payment evidence, settle the EOSB settlement, and close the accrual (SRC-FR-033).

**Outputs:** Approved EOSB entitlement, final settlement statement, PYR handoff reference, deregistration
evidence, payment evidence.

**Controls:** EOSB appears once; net settlement conservation; separation of preparer and approver; no
journal from SRC; payment evidence before settlement is paid.

**Exceptions:** A negative net requires an approved recovery plan; a disputed termination cause requires
Legal Counsel; a missing leave component blocks the statement; a rehired leaver cancels the settlement
before handoff.

### 6.4 SRC-PROC-004 — WPS rejection and resubmission

- **Purpose:** Turn an authority rejection into a corrected, accepted file within the period.
- **Trigger:** Mudad returns `Rejected` or `PartiallyAccepted`.
- **Actors:** Government Relations Officer, Payroll Specialist, Payroll Manager, Saudi Compliance
  Officer.
- **Inputs:** Rejection response, rejection codes, file lines, payroll and employee data.

**Steps:**

1. Record the submission result and every file-level and line-level rejection (SRC-FR-026).
2. Map each rejection code to the affected employee and business cause (identity, deduction cap, wage
   mismatch, bank data, establishment identifier).
3. Decide whether the cause is data correction, payroll correction, or a justified authority
   clarification.
4. Correct the source data, regenerate the file, and revalidate (SRC-FR-024).
5. Approve and lock the superseding file; submit it with a new reference (SRC-FR-023, SRC-FR-025).
6. Record the acceptance, close the rejection case, and update the compliance snapshot (SRC-FR-027).
7. If the rejection is not resolved before the due date, record a late-file event and its penalty
   exposure (SRC-FR-028).

**Outputs:** Rejection record, corrected file, resubmission result, updated compliance snapshot, closed
case.

**Controls:** Rejected file cannot be resubmitted unchanged; superseded file cannot be submitted; every
attempt retained; no deletion of rejection evidence.

**Exceptions:** A file-level identifier error requires regenerating the whole file; an unresolved
identity error escalates to the Compliance Officer; a rejection after the due date triggers penalty
assessment.

### 6.5 SRC-PROC-005 — GOSI retroactive correction and amendment

- **Purpose:** Correct a prior contribution without rewriting history, and settle the difference through
  a compliant amendment.
- **Trigger:** Approved wage correction, classification correction, or rule-impact decision.
- **Actors:** Payroll Specialist, Payroll Manager, Saudi Compliance Officer, Government Relations
  Officer.
- **Inputs:** Original contributions, corrected wage or classification, affected months, rule packs for
  each month.

**Steps:**

1. Confirm the correction reason and approval, and identify the affected months (SRC-FR-014).
2. Calculate the retro difference per month and branch using each month's cap and rates (SRC-ALG-003).
3. Review the retro contribution and its link to the original months (SRC-FR-015).
4. If the original filing is open, include the difference in the current filing; if closed, create a
   linked amendment (SRC-FR-019).
5. Submit the amendment or the next filing, record the response, and update the evidence pack
   (SRC-FR-042).
6. Reconcile the payment and close the correction; leave the original filing and contribution unchanged.

**Outputs:** Retro contribution, amendment filing or adjusted current filing, payment evidence, updated
reconciliation.

**Controls:** Original records immutable; cap applied per month; amendment linked; negative declaration
converted to a forward adjustment where required.

**Exceptions:** A negative amendment not permitted becomes a forward adjustment; a missing original
contribution is treated as zero with a documented reason; a correction spanning a rate change uses each
month's rate.

### 6.6 SRC-PROC-006 — Nitaqat and Qiwa periodic review

- **Purpose:** Measure the establishment's Saudization position and contract compliance, and act before a
  band change or service restriction.
- **Trigger:** Monthly or quarterly review, Qiwa status change, or workforce plan.
- **Actors:** Saudi Compliance Officer, HRS Administrator, Government Relations Officer.
- **Inputs:** Active employee population and wages, activity and size band, Saudization target, Qiwa
  contract status, Iqama and work-permit validity.

**Steps:**

1. Capture the Nitaqat population and calculate the weighted counts and percentage (SRC-FR-039).
2. Determine the target and band from the approved parameters (SRC-FR-040).
3. Compare with the prior snapshot and identify the drivers of change.
4. Review Qiwa contract authentication and expiry exceptions (SRC-FR-037).
5. Review Iqama and work-permit expiries and their payroll effect (SRC-FR-038).
6. Simulate hiring or termination scenarios where a band change is at risk (SRC-FR-041).
7. Agree corrective actions, record the snapshot and the review evidence, and monitor the next period.

**Outputs:** Nitaqat snapshot, band and compliance result, Qiwa exception list, document expiry list,
simulation result, action log.

**Controls:** Snapshot immutable; target parameters approved and effective-dated; simulation separate
from actual; no universal quota asserted.

**Exceptions:** No Active target produces `UNCLASSIFIED` and an escalation; a population that does not
reconcile blocks the snapshot; an expired contract or document raises a compliance event.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: Payroll (`PYR`); its contract is defined in §7.2.1. Optional peers: Human
Resources (`HRS`), Cash and Bank (`CSB`), and General Ledger (`GNL`); their contracts and degraded modes
are defined in §7.2.2, §7.3, and §7.7. The external authorities GOSI, Mudad, and Qiwa are Required for
electronic filing and submission, with manual filing modes defined locally in §7.3.4 to §7.3.6 and
§7.7. Every external entity has a local view in §2.2, every interface has a local contract, stub, and
conformance scenarios, and every shared convention is restated locally.

**Ownership.** SRC owns the regulatory calculation, the rule-pack version used, the classification
decision, the contribution, filing, WPS file, compliance snapshot, EOSB entitlement and accrual, final
settlement statement, Qiwa contract record, Nitaqat snapshot, and regulatory evidence. SRC does not own
employees, contracts, compensation, payroll results, payroll liabilities, bank accounts, journals, or
employee document copies. It reads or snapshots them and never writes them directly.

| Data | Owner | SRC use | Snapshot point |
|---|---|---|---|
| Employee identity, contract, nationality, service, leave | HRS | Classification, Qiwa, WPS eligibility | Classification approval and WPS assembly |
| Payroll run, wage components, deductions, net pay, payment reference | PYR | GOSI calculation, WPS file, final settlement components | Contribution calculation and WPS lock |
| Bank accounts and payment execution | CSB | WPS payee data, GOSI payment evidence | WPS lock and payment recording |
| Account purposes, dimensions, period status | GNL | Report labels and reconciliation reference only | Report generation |
| GOSI registration and contribution facts | GOSI | Registration status, registered wage, filing response | Submission and response recording |
| WPS file acceptance, rejection, compliance | Mudad | Submission result, compliance ratio, penalties | Submission response |
| Qiwa contract registration and authentication | Qiwa | Contract status and expiry | Contract submission and WPS assembly |

**Dependency classification.**

| Interface | Peer | Classification | Why | If absent |
|---|---|---|---|---|
| EXT-SRC-PYR-01 | PYR | Required | SRC cannot calculate statutory obligations without committed wage data. | Manual payroll extract mode (§7.7); production allowed only with approval. |
| EXT-SRC-PYR-02 | PYR | Required | PYR must receive the calculated liabilities and settlement advice to post and pay. | Results remain in SRC; PYR posting and payment are incomplete. |
| EXT-SRC-HRS-01 | HRS | Optional | Employee and contract data can be maintained on the SRC profile. | Manual profile maintenance and Qiwa data entry. |
| EXT-SRC-CSB-01 | CSB | Optional | GOSI payments can be executed and evidenced outside the system. | Manual payment receipt and reconciliation. |
| EXT-SRC-GNL-01 | GNL | Optional | GNL adds labels and period context to reports; SRC never posts. | Reports omit account-purpose labels; calculations unaffected. |
| EXT-SRC-GOSI-01 | GOSI | Required for electronic filing | The authority is the filing destination. | Manual filing through the GOSI portal and evidence upload. |
| EXT-SRC-MUDAD-01 | Mudad | Required for electronic submission | Mudad is the WPS submission channel. | Manual portal or bank submission and evidence upload. |
| EXT-SRC-QIWA-01 | Qiwa | Required for electronic contract registration | Qiwa is the contract registration authority. | Manual contract entry and portal evidence. |

**Boundary rules.** SRC may read the current employee, payroll, bank, and GNL label data; it stores only
the values a filing, file, calculation, or settlement depends on. SRC never changes an employee's pay,
a payroll result, a bank account, a journal, or an authority record. A correction that originates in
another module is received as a new version or event and is processed through SRC's own correction
procedures.

### 7.2 Required Inbound Interfaces

#### 7.2.1 EXT-SRC-PYR-01 — Payroll run and employee data (v1.0.0)

- **Direction:** Outbound request from SRC, inbound response from PYR (SRC → PYR → SRC).
- **Dependency:** Required.
- **Owner:** PYR owns the payroll run, employee pay data, and payroll control totals.
- **Purpose:** Obtain the committed Saudi payroll run and its employee wage components, deductions, net
  pay, payment references, and control totals for GOSI calculation, WPS file assembly, and final
  settlement components.
- **Trigger:** A payroll run reaches `Committed`, or a compliance officer requests a re-extract for a
  corrected run.
- **Request:**

```json
{
  "request_id": "uuid",
  "legal_entity_id": "uuid",
  "payroll_run_id": "uuid",
  "extract_version": 1,
  "purpose": "GOSI_WPS",
  "requested_at": "2026-07-02T08:00:00+03:00"
}
```

- **Response:**

```json
{
  "request_id": "uuid",
  "payroll_run_id": "uuid",
  "status": "Committed",
  "legal_entity_id": "uuid",
  "pay_group_id": "uuid",
  "period_start": "2026-06-01",
  "period_end": "2026-06-30",
  "pay_date": "2026-07-01",
  "currency": "SAR",
  "totals": {"gross_amount": "184500.00", "deduction_amount": "18450.00", "net_amount": "166050.00", "employee_count": 12},
  "employees": [
    {
      "employee_id": "uuid",
      "employee_name": "A. Example",
      "identity_type": "NATIONAL_ID",
      "identity_number_masked": "1********7",
      "basic_wage": {"amount": "9000.00", "currency": "SAR"},
      "housing_allowance": {"amount": "3000.00", "currency": "SAR"},
      "other_allowances": [{"code": "TRANSPORT", "amount": {"amount": "500.00", "currency": "SAR"}}],
      "deductions": [{"code": "GOSI_EMPLOYEE", "amount": {"amount": "1170.00", "currency": "SAR"}, "category": "GOSI"}],
      "net_pay": {"amount": "11330.00", "currency": "SAR"},
      "bank_account_ref": "SA-001",
      "iban_masked": "SA** **** **** 1234",
      "payment_reference": "SAL-2026-06-0001",
      "payment_status": "Settled",
      "cost_center_id": "uuid"
    }
  ],
  "committed_at": "2026-07-01T18:30:00+03:00"
}
```

- **Success result:** The extract is accepted with a `request_id`, the run status is `Committed`, the
  employee count and totals reconcile to the run, and every active employee has the fields SRC requires.
- **Local external error expectations (PYR publishes its own code; the adapter maps it):** `EXT-SRC-PYR-101` run not found; `EXT-SRC-PYR-102` run is not
  committed; `EXT-SRC-PYR-103` extract version is older than the current run version; `EXT-SRC-PYR-104` payroll currency
  is not SAR; `EXT-SRC-PYR-105` an employee is missing a required wage or identity field.
- **Idempotency:** `request_id` plus `payroll_run_id` plus `extract_version` is unique. A replay returns
  the same extract and does not create a second extract; a request with a lower version is rejected as
  stale.
- **Timing:** After payroll commit and before the GOSI due date; a re-extract after a payroll reversal is
  a new version and invalidates any unlocked WPS file built from the old version.
- **Standalone stub:** A manual or file-based payroll extract adapter accepts the same JSON shape,
  records the source as `MANUAL_EXTRACT`, validates the same required fields and control totals, and
  reports `Committed`. The stub is a first-class production mode under §7.7, not only a test aid.
- **Data ownership:** PYR owns the payroll data. SRC stores the extract reference, the fields used, and
  the control totals as evidence; SRC never updates payroll data.
- **Conformance scenarios:**
  1. Committed run with 12 employees and reconciling totals → extract accepted once; SRC creates
     calculation-ready data and no duplicate extract.
  2. Run in `Approved` but not `Committed` → rejected with `EXT-SRC-PYR-102`; no GOSI calculation and no WPS
     file is created.
  3. Replay of the same `request_id` and version → identical response; no duplicate employees or lines.
  4. Re-extract after a payroll reversal → version 2 accepted, version 1 marked superseded, and any
     unlocked WPS file built from version 1 is invalidated.

#### 7.2.2 EXT-SRC-HRS-01 — Employment contract and workforce data (v1.0.0)

- **Direction:** Outbound request from SRC, inbound response from HRS.
- **Dependency:** Optional.
- **Owner:** HRS owns the employee, contract, job, nationality, and service data.
- **Purpose:** Obtain the nationality, identity, contract terms, service dates, Qiwa link, absence, and
  termination facts that SRC does not own.
- **Trigger:** Hire, contract change, leave, termination, or a classification review.
- **Request:** `request_id`, `legal_entity_id`, `employee_ids[]` or `as_of_date`, `fields_requested[]`.
- **Response:** One `EmploymentContractView` (§2.2.3) per employee, with `effective_from`, `as_of_date`,
  and `record_version`.
- **Success result:** A complete workforce record with an effective date and version.
- **Local external error expectations (HRS publishes its own code; the adapter maps it):** `EXT-SRC-HRS-201` employee not found; `EXT-SRC-HRS-202` no
  active employment contract; `EXT-SRC-HRS-203` nationality or identity data incomplete; `EXT-SRC-HRS-204` the
  requested version is not current.
- **Idempotency:** Read-only; the same request and version returns the same data. A newer
  `record_version` supersedes an older one for future calculations but does not rewrite an approved
  classification or a submitted file.
- **Timing:** Before classification, before Qiwa registration, and before each WPS assembly; a late
  change becomes an effective-dated correction.
- **Standalone stub:** A manual profile editor accepts the same fields and records the HRS Administrator
  as the source. The fields are the same; only the entry mechanism differs.
- **Data ownership:** HRS owns the employee and contract. SRC stores the regulatory profile and a
  snapshot of the fields used for a classification or filing.
- **Conformance scenarios:**
  1. Complete HRS record → classification can be approved and Qiwa submission can be prepared.
  2. No active contract → `EXT-SRC-HRS-202`; SRC still allows profile maintenance but blocks Qiwa submission.
  3. HRS record version 3 replaces version 2 → future calculations use version 3; an already approved
     classification remains until superseded by a new effective-dated classification.

### 7.3 Provided Outbound Interfaces

#### 7.3.1 EXT-SRC-PYR-02 — Regulatory calculation results to payroll (v1.0.0)

- **Direction:** Outbound request (SRC → PYR).
- **Dependency:** Required.
- **Owner:** PYR owns payroll liabilities, payroll expense, payments, and journals; SRC owns the
  calculation and its evidence.
- **Purpose:** Give PYR the approved GOSI employee and employer amounts, EOSB accrual and settlement
  advice, final settlement components, and the WPS file reference so PYR can record liabilities, pay the
  employee, and post its own journals.
- **Trigger:** A contribution set is `Reviewed`; an EOSB entitlement is `Approved`; a final settlement is
  `Approved`; or a WPS file is `Locked`.
- **Request:**

```json
{
  "result_id": "uuid",
  "result_type": "GOSI_CONTRIBUTION",
  "legal_entity_id": "uuid",
  "payroll_run_id": "uuid",
  "period": "2026-06",
  "currency": "SAR",
  "rule_pack_id": "uuid",
  "lines": [
    {
      "employee_id": "uuid",
      "component_type": "GOSI_EMPLOYEE_ANNUITY",
      "employee_amount": {"amount": "1080.00", "currency": "SAR"},
      "employer_amount": {"amount": "1080.00", "currency": "SAR"},
      "cost_center_id": "uuid",
      "evidence_ref": "uuid"
    }
  ],
  "totals": {
    "employee_total": {"amount": "1170.00", "currency": "SAR"},
    "employer_total": {"amount": "1410.00", "currency": "SAR"},
    "total_contribution": {"amount": "2580.00", "currency": "SAR"}
  },
  "approval": {"approved_by": "uuid", "approved_at": "2026-07-03T10:00:00+03:00"},
  "evidence_ref": "uuid"
}
```

- **Response:** `result_id`, `status` (`Accepted|Rejected|PartiallyAccepted`), `accepted_line_count`,
  `rejected[]` with `employee_id`, `component_type`, and `reason_code`, and `payroll_posting_reference`
  when PYR has posted.
- **Success result:** PYR accepts the result and records the liability or payment in its own journal and
  payment process; SRC stores the acceptance reference.
- **Local external error expectations (PYR publishes its own code; the adapter maps it):** `EXT-SRC-PYR-301` duplicate `result_id` with different
  content; `EXT-SRC-PYR-302` payroll period or run is closed; `EXT-SRC-PYR-303` employee is not in the referenced run;
  `EXT-SRC-PYR-304` amount or currency is invalid.
- **Idempotency:** `result_id` is unique. A replay with the same content returns the original
  acknowledgement; a replay with different content is rejected with `EXT-SRC-PYR-301`.
- **Timing:** Before PYR commits or pays the run; a late result becomes an off-cycle adjustment in the
  next open period.
- **Standalone stub:** Stores the result, validates totals and currency, returns `Accepted` with a
  deterministic acknowledgement, and exposes the stored result for reconciliation. No journal is
  produced by the stub.
- **Data ownership:** SRC owns the calculation result and evidence; PYR owns the accounting entry,
  liability balance, and payment. SRC never sends a journal.
- **Conformance scenarios:**
  1. Approved GOSI result → PYR accepts once; replay returns the same acknowledgement.
  2. PYR period closed → rejected with `EXT-SRC-PYR-302`; SRC keeps the result approved and raises a correction
     task.
  3. Final settlement of SAR 39,000.00 → PYR accepts and pays; SRC stores the handoff reference and
     creates no journal.

#### 7.3.2 EXT-SRC-CSB-01 — GOSI payment execution (v1.0.0)

- **Direction:** Outbound request (SRC → CSB).
- **Dependency:** Optional.
- **Owner:** CSB owns bank accounts, payment execution, and bank confirmations.
- **Purpose:** Ask CSB to pay an accepted GOSI filing to the authority and return the payment reference and
  settlement status. WPS salary payments are executed by PYR, not by SRC.
- **Trigger:** A GOSI filing is `Accepted` and the payment is due.
- **Request:** `payment_instruction_id`, `legal_entity_id`, `bank_account_ref`, `beneficiary`
  (`GOSI`), `bill_reference` (filing reference), `amount`, `currency` (`SAR`), `value_date`,
  `payment_method` (`SADAD|BANK_TRANSFER`), `description`.
- **Response:** `payment_instruction_id`, `status` (`Accepted|Rejected|Settled|Failed`),
  `payment_reference`, `settled_at`, `rejection_reason`.
- **Success result:** CSB accepts the instruction and later confirms settlement; SRC records the payment
  evidence and reconciles the filing.
- **Local external error expectations (CSB publishes its own code; the adapter maps it):** `EXT-SRC-CSB-401` bank account blocked or closed;
  `EXT-SRC-CSB-402` insufficient available balance; `EXT-SRC-CSB-403` invalid beneficiary or bill reference;
  `EXT-SRC-CSB-404` duplicate payment instruction.
- **Idempotency:** `payment_instruction_id` is unique; a replay returns the original status.
- **Timing:** Before the GOSI due date, allowing the bank cut-off.
- **Standalone stub:** Writes a payment instruction to the configured export, records a manual
  confirmation, and returns `Settled` with a manual reference.
- **Data ownership:** CSB owns execution and bank data; SRC owns the filing and the payment evidence
  reference.
- **Conformance scenarios:**
  1. Valid instruction → accepted, then settled; SRC marks the filing paid after reconciliation.
  2. Blocked account → rejected with `EXT-SRC-CSB-401`; filing stays accepted and a payment task remains open.
  3. Replay of the same instruction → no second payment; original result returned.

#### 7.3.3 EXT-SRC-GNL-01 — Ledger label and period inquiry (v1.0.0)

- **Direction:** Outbound request (SRC → GNL), read-only.
- **Dependency:** Optional.
- **Owner:** GNL owns account purposes, dimensions, and period status.
- **Purpose:** Label regulatory amounts with the ledger's account purposes and dimensions in evidence
  packs and reconciliation reports, and show the current period status. SRC does not post.
- **Trigger:** Evidence pack or reconciliation report generation.
- **Request:** `legal_entity_id`, `as_of_date`, `account_purposes[]`, `dimension_codes[]`.
- **Response:** purpose-to-label mapping, dimension values, `current_period_status`, `functional_currency`.
- **Success result:** Labels are stored on the report output only; they are not written back to the
  ledger.
- **Local external error expectations (GNL publishes its own code; the adapter maps it):** `EXT-SRC-GNL-501` no mapping for a purpose;
  `EXT-SRC-GNL-502` ledger is unavailable.
- **Idempotency:** Read-only; repeated requests for the same date return the same labels.
- **Timing:** At report production, never at calculation or submission.
- **Standalone stub:** Returns a locally configured label table and a period status of `Open`; reports
  remain usable without GNL.
- **Data ownership:** GNL owns the labels and period status; SRC stores the label snapshot used in a
  report.
- **Conformance scenarios:**
  1. Mapped purposes → report shows labels.
  2. Missing mapping → `EXT-SRC-GNL-501`; report shows the purpose code without a label.
  3. GNL unavailable → report is produced without labels and the degradation is noted.

#### 7.3.4 EXT-SRC-GOSI-01 — GOSI registration and filing submission (v1.0.0)

- **Direction:** Outbound request (SRC → GOSI).
- **Dependency:** Required for electronic filing; manual filing is the defined fallback.
- **Owner:** GOSI owns the contributor record, the contribution statement, and the acceptance decision.
- **Purpose:** Register or deregister a contributor, submit a monthly contribution filing, and receive the
  authority reference, acceptance, rejection, or certificate.
- **Trigger:** Registration request, monthly filing preparation, or amendment approval.
- **Request:**

```json
{
  "filing_reference": "GOSI-2026-06-0042",
  "establishment_number": "GOSI-EST-100245",
  "contribution_month": "2026-06",
  "amendment": false,
  "amendment_of": null,
  "totals": {
    "employee_total": {"amount": "6450.00", "currency": "SAR"},
    "employer_total": {"amount": "7725.00", "currency": "SAR"},
    "total_contribution": {"amount": "14175.00", "currency": "SAR"}
  },
  "employees": [
    {
      "identity_type": "NATIONAL_ID",
      "identity_number": "1********7",
      "basic_wage": {"amount": "9000.00", "currency": "SAR"},
      "housing_allowance": {"amount": "3000.00", "currency": "SAR"},
      "contributory_wage": {"amount": "12000.00", "currency": "SAR"},
      "annuity_employee": {"amount": "1170.00", "currency": "SAR"},
      "annuity_employer": {"amount": "1170.00", "currency": "SAR"},
      "hazards_employer": {"amount": "240.00", "currency": "SAR"},
      "saned_employee": {"amount": "90.00", "currency": "SAR"},
      "saned_employer": {"amount": "90.00", "currency": "SAR"}
    }
  ]
}
```

- **Response:** `filing_reference`, `authority_reference`, `status` (`Accepted|Rejected|Pending`),
  `accepted_count`, `rejected[]` with `identity_number`, `code`, and `message`,
  `certificate_reference`, `received_at`.
- **Success result:** The filing is accepted with an authority reference and evidence; the certificate is
  stored if issued.
- **Business errors (GOSI catalogue, restated locally):** `GOSI-E-601` invalid establishment;
  `GOSI-E-602` employee not registered; `GOSI-E-603` registered wage or branch amount mismatch;
  `GOSI-E-604` duplicate filing reference; `GOSI-E-605` contribution period not open;
  `GOSI-E-606` declared totals do not equal employee lines.
- **Idempotency:** `filing_reference` is unique per establishment and month. A replay returns the
  original result; a replay with changed content is rejected as a conflict.
- **Timing:** On or before the configured due date; a late filing is accepted with a late indicator and
  is reported.
- **Standalone stub:** Accepts any filing whose establishment exists, whose employee identities are
  present, and whose totals equal the employee lines; stores it and returns a deterministic reference.
  Rejects duplicates, unknown establishments, and mismatched totals.
- **Data ownership:** GOSI owns the contributor and contribution record; SRC stores the request, the
  response, and the evidence.
- **Conformance scenarios:**
  1. Valid filing → accepted once; replay returns the same authority reference.
  2. Employee not registered → rejected with `GOSI-E-602`; SRC opens a registration correction and keeps
     the filing unaccepted.
  3. Duplicate filing reference with different totals → conflict rejection; no second filing is created.
  4. Manual mode → the PRO records the portal receipt and reference; SRC stores it as verified evidence
     and marks the filing accepted with channel `MANUAL`.

#### 7.3.5 EXT-SRC-MUDAD-01 — WPS wage file submission (v1.0.0)

- **Direction:** Outbound request (SRC → Mudad).
- **Dependency:** Required for electronic submission; manual portal or bank submission is the defined
  fallback.
- **Owner:** Mudad and the Wage Protection Program own file acceptance, compliance assessment, and
  enforcement.
- **Purpose:** Submit the locked monthly wage file and receive acceptance, line rejections, the
  compliance ratio, and penalty or suspension notices.
- **Trigger:** WPS file is `Locked` and the submission window is open.
- **Request:**

```json
{
  "file_reference": "WPS-2026-06-001",
  "unified_establishment_number": "7001234567",
  "payroll_period": "2026-06",
  "pay_date": "2026-07-01",
  "format_version": "SIF-2026.1",
  "currency": "SAR",
  "control_totals": {
    "record_count": 3,
    "basic_wage": {"amount": "13000.00", "currency": "SAR"},
    "housing_allowance": {"amount": "4500.00", "currency": "SAR"},
    "other_allowances": {"amount": "750.00", "currency": "SAR"},
    "total_deductions": {"amount": "2750.00", "currency": "SAR"},
    "net_pay": {"amount": "15500.00", "currency": "SAR"}
  },
  "file_hash": "sha256:5f0c...",
  "lines": [
    {
      "identity_type": "NATIONAL_ID",
      "identity_number": "1********7",
      "employee_name": "A. Example",
      "bank_code": "RJHI",
      "iban": "SA** **** **** 1234",
      "basic_wage": {"amount": "6000.00", "currency": "SAR"},
      "housing_allowance": {"amount": "2000.00", "currency": "SAR"},
      "other_allowances": {"amount": "500.00", "currency": "SAR"},
      "total_deductions": {"amount": "1000.00", "currency": "SAR"},
      "net_pay": {"amount": "7500.00", "currency": "SAR"},
      "transfer_description": "SAL 2026-06",
      "transfer_reference": "TRF-0001",
      "transfer_date": "2026-07-01"
    }
  ]
}
```

- **Response:** `submission_reference`, `status` (`Accepted|PartiallyAccepted|Rejected`),
  `accepted_count`, `rejected_count`, `rejections[]` with `line_reference`, `code`, and `message`,
  `compliance_ratio`, `penalty_notices[]`, `suspension_status`.
- **Success result:** The file is accepted and the compliance ratio is recorded; line rejections are
  recorded against the affected employees.
- **Business errors (Mudad catalogue, restated locally):** `MUDAD-E-701` file format or layout invalid;
  `MUDAD-E-702` unified establishment number missing or mismatched; `MUDAD-E-703` currency not SAR;
  `MUDAD-E-704` total is zero, negative, or does not equal the line sum; `MUDAD-E-705` national ID or
  Iqama missing; `MUDAD-E-706` deduction cap exceeded; `MUDAD-E-707` basic wage differs from the GOSI
  wage; `MUDAD-E-708` duplicate file or duplicate payment; `MUDAD-E-709` payee bank data invalid.
- **Idempotency:** `file_reference` is unique for the establishment and period. A replay returns the
  original result; a superseded file reference is rejected with `MUDAD-E-708`.
- **Timing:** Within the configured filing window; a file received after the due date is accepted with a
  late indicator and is reported.
- **Standalone stub:** Accepts a file whose establishment number exists, whose totals equal the line
  sums, whose identities are present, and whose net amounts are positive; returns deterministic
  acceptances and rejections per line. It rejects duplicates and unknown establishments.
- **Data ownership:** Mudad owns the submission and compliance result; SRC stores the request, response,
  rejection reasons, and evidence hash.
- **Conformance scenarios:**
  1. Valid file → accepted once; SRC records the acceptance and recalculates the compliance snapshot.
  2. Deduction cap breach on one line → `PartiallyAccepted`; the line rejection is stored and a
     superseding file is required.
  3. Missing unified establishment number → whole file rejected with `MUDAD-E-702`; no line is accepted.
  4. Duplicate file reference replay → original result returned; no second submission.
  5. Manual mode → the PRO uploads the file, records the bank or portal receipt, and SRC stores it as
     evidence with channel `MANUAL_PORTAL`.

#### 7.3.6 EXT-SRC-QIWA-01 — Qiwa contract registration and status (v1.0.0)

- **Direction:** Outbound request (SRC → Qiwa).
- **Dependency:** Required for electronic contract registration; manual entry is the defined fallback.
- **Owner:** Qiwa owns the registered and authenticated contract and the establishment status.
- **Purpose:** Register or update an employment contract, retrieve its authentication status, and receive
  rejection or expiry information.
- **Trigger:** Hire, contract change, periodic status check, or WPS assembly.
- **Request:**

```json
{
  "request_id": "uuid",
  "action": "REGISTER",
  "establishment_id": "QIWA-EST-8821",
  "employee_identity": {
    "identity_type": "NATIONAL_ID",
    "identity_number": "1********7",
    "nationality_code": "SA"
  },
  "contract": {
    "contract_type": "INDEFINITE",
    "start_date": "2026-06-01",
    "end_date": null,
    "job_title": "Accountant",
    "occupation_code": "2411",
    "basic_wage": {"amount": "9000.00", "currency": "SAR"},
    "housing_allowance": {"amount": "3000.00", "currency": "SAR"},
    "other_allowances": {"amount": "500.00", "currency": "SAR"}
  },
  "contract_reference": null
}
```

- **Response:** `contract_reference`, `status` (`Registered|Authenticated|Rejected|Expired|Terminated`),
  `authenticated_at`, `rejection_reason`, `work_permit_status`, `establishment_status`.
- **Success result:** The contract is registered and its reference is stored; authentication is tracked
  until complete.
- **Business errors (Qiwa catalogue, restated locally):** `QIWA-E-801` identity does not match the
  authority record; `QIWA-E-802` duplicate or already authenticated contract; `QIWA-E-803` invalid
  contract terms or dates; `QIWA-E-804` establishment is suspended or inactive; `QIWA-E-805` work permit
  or occupation mismatch.
- **Idempotency:** `request_id` and the contract reference identify the request. A replay returns the
  original status; a material change is a new request with a new reference.
- **Timing:** At hire or contract change, and at each WPS assembly for a status check.
- **Standalone stub:** A local contract-status adapter validates the terms, stores the contract, and
  moves it through `Registered` and `Authenticated` deterministically. It rejects duplicates and invalid
  dates.
- **Data ownership:** Qiwa owns the registered contract; SRC stores the contract record, its status, and
  the authority evidence.
- **Conformance scenarios:**
  1. Valid contract → `Registered`, then `Authenticated` with a reference; SRC records the
     authentication timestamp.
  2. Duplicate contract for the same employee and start date → rejected with `QIWA-E-802`; the existing
     contract is unchanged.
  3. Identity mismatch → rejected with `QIWA-E-801`; no authentication and a WPS blocking finding.
  4. Establishment suspended → rejected with `QIWA-E-804`; SRC raises an establishment compliance event.

### 7.4 Published Events

Events are business facts in the past tense. Each event has a canonical name, version, trigger, ordering
key, idempotency key, minimum payload, and consumers. Consumers must tolerate unknown optional fields and
must be idempotent by `event_id`. *(Shared definition, locally restated.)*

```json
{
  "event": "evt.src.rule_pack.activated",
  "version": "1.0.0",
  "trigger": "A Saudi rule pack becomes Active",
  "key": "jurisdiction + pack_code",
  "idempotency": "rule_pack_id",
  "payload": {
    "rule_pack_id": "uuid",
    "pack_code": "SA-GOSI-WPS-2026",
    "version": 2,
    "effective_from": "2026-07-01",
    "approved_by": "uuid",
    "activated_at": "2026-06-20T09:00:00+03:00"
  },
  "consumers": ["PYR", "SRC reporting", "audit"]
}
```

```json
{
  "event": "evt.src.worker.classified",
  "version": "1.0.0",
  "trigger": "A worker classification is Approved",
  "key": "legal_entity_id + employee_id",
  "idempotency": "classification_id",
  "payload": {
    "classification_id": "uuid",
    "employee_id": "uuid",
    "establishment_id": "uuid",
    "nationality_category": "SAUDI",
    "gosi_track_code": "NEW",
    "effective_from": "2026-06-01",
    "approved_by": "uuid"
  },
  "consumers": ["PYR", "HRS", "audit"]
}
```

```json
{
  "event": "evt.src.gosi_contribution.calculated",
  "version": "1.0.0",
  "trigger": "A contribution is persisted as Calculated",
  "key": "establishment_id + contribution_month",
  "idempotency": "contribution_id",
  "payload": {
    "contribution_id": "uuid",
    "employee_id": "uuid",
    "establishment_id": "uuid",
    "contribution_month": "2026-07",
    "contribution_type": "REGULAR",
    "employee_total": "1170.00",
    "employer_total": "1410.00",
    "total_contribution": "2580.00",
    "rule_pack_id": "uuid"
  },
  "consumers": ["PYR", "SRC reporting", "audit"]
}
```

```json
{
  "event": "evt.src.gosi_filing.submitted",
  "version": "1.0.0",
  "trigger": "A GOSI filing is submitted or accepted",
  "key": "establishment_id + contribution_month",
  "idempotency": "filing_id + authority_reference",
  "payload": {
    "filing_id": "uuid",
    "establishment_id": "uuid",
    "contribution_month": "2026-06",
    "status": "Accepted",
    "authority_reference": "GOSI-2026-06-0042",
    "employee_total": "6450.00",
    "employer_total": "7725.00",
    "total_contribution": "14175.00"
  },
  "consumers": ["PYR", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.wps_file.generated",
  "version": "1.0.0",
  "trigger": "A WPS file is locked and ready for submission",
  "key": "establishment_id + payroll_period",
  "idempotency": "wps_file_id",
  "payload": {
    "wps_file_id": "uuid",
    "establishment_id": "uuid",
    "payroll_period": "2026-06",
    "line_count": 3,
    "net_pay": "15500.00",
    "file_hash": "sha256:5f0c...",
    "rule_pack_id": "uuid"
  },
  "consumers": ["PYR", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.wps_file.submitted",
  "version": "1.0.0",
  "trigger": "A WPS submission returns a final result",
  "key": "establishment_id + payroll_period",
  "idempotency": "submission_id",
  "payload": {
    "wps_file_id": "uuid",
    "submission_id": "uuid",
    "establishment_id": "uuid",
    "payroll_period": "2026-06",
    "status": "Accepted",
    "accepted_count": 3,
    "rejected_count": 0,
    "authority_reference": "MUDAD-2026-06-7712"
  },
  "consumers": ["PYR", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.wps_compliance.assessed",
  "version": "1.0.0",
  "trigger": "A compliance snapshot is calculated",
  "key": "establishment_id + payroll_period",
  "idempotency": "snapshot_id",
  "payload": {
    "snapshot_id": "uuid",
    "establishment_id": "uuid",
    "payroll_period": "2026-06",
    "employee_compliance_ratio": "0.8000",
    "wage_compliance_ratio": "0.7900",
    "threshold": "0.8000",
    "compliant": true
  },
  "consumers": ["PYR", "HRS", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.eosb.settled",
  "version": "1.0.0",
  "trigger": "An EOSB settlement is recorded as Paid",
  "key": "legal_entity_id + employee_id",
  "idempotency": "settlement_id",
  "payload": {
    "entitlement_id": "uuid",
    "settlement_id": "uuid",
    "employee_id": "uuid",
    "settlement_date": "2026-07-15",
    "amount": "35000.00",
    "currency": "SAR",
    "payment_reference": "PAY-2026-07-0091"
  },
  "consumers": ["PYR", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.final_settlement.approved",
  "version": "1.0.0",
  "trigger": "A final settlement is approved for handoff",
  "key": "legal_entity_id + employee_id",
  "idempotency": "final_settlement_id",
  "payload": {
    "final_settlement_id": "uuid",
    "employee_id": "uuid",
    "termination_date": "2026-06-30",
    "total_earnings": "46000.00",
    "total_deductions": "7000.00",
    "net_settlement": "39000.00",
    "currency": "SAR"
  },
  "consumers": ["PYR", "finance", "audit"]
}
```

```json
{
  "event": "evt.src.nitaqat.snapshot_taken",
  "version": "1.0.0",
  "trigger": "A Nitaqat snapshot is calculated",
  "key": "establishment_id + period",
  "idempotency": "snapshot_id",
  "payload": {
    "snapshot_id": "uuid",
    "establishment_id": "uuid",
    "period": "2026-06",
    "saudization_percentage": "28.00",
    "band": "MID_GREEN",
    "compliant": true,
    "target_percentage": "28.00"
  },
  "consumers": ["HRS", "finance", "audit"]
}
```

### 7.5 Consumed Events

| Event | Producer | SRC behavior | Duplicate | Out-of-order | Unknown |
|---|---|---|---|---|---|
| `evt.pyr.run.committed` | PYR | Create or refresh the compliance work item for the run; no calculation until the extract is requested. | Ignored by `payroll_run_id`. | An older run version does not replace a newer committed version; it is stored as history. | Ignored and logged. |
| `evt.pyr.run.paid` | PYR | Trigger the final WPS payment confirmation check and the next compliance snapshot. | Ignored by `payroll_run_id` and `payment_date`. | A payment for a closed period is recorded as late evidence only. | Ignored and logged. |
| `evt.hrs.employee.hired` | HRS | Create or update the Saudi profile and open classification and registration tasks. | Ignored by `employee_id` and `hire_date`. | A later hire date for an existing employee is treated as a correction with approval. | Ignored and logged. |
| `evt.hrs.employee.changed` | HRS | Apply the effective-dated change to the profile and, if material, open a reclassification task. | Ignored by `employee_id`, `change_type`, and `effective_date`. | A change with an earlier effective date is applied as a correction and flagged. | Ignored and logged. |
| `evt.hrs.employee.terminated` | HRS | Open the EOSB and final settlement task and set the coverage end date. | Ignored by `employee_id` and `termination_date`. | A termination earlier than an existing one requires approval and supersedes the later date. | Ignored and logged. |
| `evt.csb.payment.settled` | CSB | Match the GOSI payment to an accepted filing and record payment evidence. | Ignored by `payment_reference`. | A settlement for an already paid filing is stored as duplicate evidence and flagged. | Queued for manual matching. |

Consumed events carry at least `event_id`, `occurred_at`, `version`, `legal_entity_id`, and the business
identifiers shown. SRC records every consumed event in its audit trail with the processing outcome.

### 7.6 General Ledger Posting Contract

**SRC posts no journals.** This module produces no `JournalEntry`, no `JournalLine`, no debit, no credit,
no account code, no account purpose, no ledger identifier, and no posting period. It does not call a
ledger, does not select an accounting period, does not reverse a journal, and does not hold an accounting
balance. No entity in §2.1 contains an accounting amount that is intended for direct posting.

**Why.** Payroll expense, payroll liabilities, statutory payables, EOSB provisions, and penalty costs
arise from payroll and treasury events. The Payroll module (`PYR`) owns payroll calculation, payroll
liabilities, and the payroll journal; the Cash and Bank module (`CSB`) owns bank payment execution. SRC
owns the regulatory calculation, the authority-facing content, and the evidence. Duplicating a posting in
SRC would create a second source for the same liability and would violate the one-source-one-journal
rule.

**Who posts what.**

| Business event | Accounting consequence | Posting owner | SRC output |
|---|---|---|---|
| GOSI employee share withheld | Reduce net pay; increase GOSI payable | PYR | Employee branch amounts in the calculation result |
| GOSI employer share incurred | Employer contribution expense; increase GOSI payable | PYR | Employer branch amounts in the calculation result |
| GOSI filing paid | Reduce GOSI payable; reduce bank | PYR posts the liability and payment entry; CSB executes and confirms the bank movement | Filing reference and payment evidence |
| WPS salary transferred | Reduce payroll payable; reduce bank | PYR | WPS file reference and net pay by employee |
| EOSB accrued monthly | EOSB expense; increase EOSB provision | PYR, if its policy accrues EOSB | `EOSB_ACCRUAL` component and roll-forward |
| EOSB or final settlement paid | Reduce provision or record expense; reduce bank or payroll payable | PYR | `EOSB_SETTLEMENT`, `FINAL_SETTLEMENT_EARNING`, `FINAL_SETTLEMENT_DEDUCTION` components |
| WPS penalty assessed | Penalty expense; increase payable | PYR or the legal entity's own process | `WPS_PENALTY_EXPOSURE` amount and authority reference |
| WPS file generated or submitted | None | — | File reference, hash, and submission evidence |
| Qiwa contract registered, Nitaqat snapshot taken | None | — | Contract status and snapshot evidence |

**What SRC exports instead.** SRC sends `RegulatoryCalculationResult` to PYR through
`EXT-SRC-PYR-02`. The contract is defined in §7.3.1; the component vocabulary is:

| Component type | Amount basis | Typical PYR treatment |
|---|---|---|
| `GOSI_EMPLOYEE_ANNUITY` | Employee annuity branch amount | Employee deduction / statutory payable |
| `GOSI_EMPLOYEE_SANED` | Employee SANED branch amount | Employee deduction / statutory payable |
| `GOSI_EMPLOYER_ANNUITY` | Employer annuity branch amount | Employer contribution expense / statutory payable |
| `GOSI_EMPLOYER_HAZARDS` | Employer occupational-hazards branch amount | Employer contribution expense / statutory payable |
| `GOSI_EMPLOYER_SANED` | Employer SANED branch amount | Employer contribution expense / statutory payable |
| `EOSB_ACCRUAL` | Monthly accrual amount | EOSB expense / provision |
| `EOSB_SETTLEMENT` | Net EOSB payable | Provision or expense / payroll payable |
| `FINAL_SETTLEMENT_EARNING` | Earnings component | Payroll payable |
| `FINAL_SETTLEMENT_DEDUCTION` | Deduction component | Receivable or payroll payable reduction |
| `WPS_PENALTY_EXPOSURE` | Assessed penalty | Penalty expense / payable |

**Rounding and residuals.** SRC rounds each branch amount to SAR minor units before sending the result.
PYR must not re-round the branch amounts; it may record a rounding line only when its own account
structure requires a different rounding, and the difference must not exceed SAR 0.01 per employee. SRC
reports any such difference in the reconciliation report; it does not adjust the regulatory amount.

**Period and reversal.** SRC uses the contribution month, payroll period, and settlement date. PYR maps
them to its own posting period. A correction in SRC reverses the **calculation** (status `Reversed`) and
sends a new result with a new `result_id`; PYR reverses or adjusts its own journal. SRC never posts or
reverses a journal and never asks GNL to reverse one.

**Idempotency and rejection.** `result_id` is unique. A replay with identical content returns the
original acknowledgement; a replay with different content is a conflict. If PYR rejects a result, SRC keeps
the calculation in its prior status, records the rejection reason, informs the actor in business terms,
and does not retry a posting. The optional `EXT-SRC-GNL-01` inquiry is read-only and returns labels and
period status only; it never creates an entry.

### 7.7 Standalone and Degraded Modes

Each mode states what is lost, what still works, how the actor is informed, what is retained for later
completion, and whether the mode is permitted in production.

| Mode | What is lost | What still works | Actor information | Retained for completion | Production allowed |
|---|---|---|---|---|---|
| **PYR absent — manual payroll extract** | Automatic run extract, commit status, and live control-total check | Contribution calculation, WPS assembly and validation, EOSB, final settlement, filings, reporting | "Manual extract mode: the payroll extract is not system-verified; approval is required." | Extract file, source flag `MANUAL_EXTRACT`, approval, control totals | Yes, with Payroll Manager and Compliance Officer approval |
| **HRS absent** | Automatic contract, nationality, service, and leave feed | All calculations from the SRC profile; manual Qiwa status entry | "Workforce data is maintained locally; HRS feed is unavailable." | Profile change history, evidence, approval | Yes |
| **CSB absent** | Automated GOSI payment and bank confirmation | Filing, payment recording from a manual receipt, reconciliation | "Payment must be executed outside the system and the receipt recorded." | Payment instruction, manual receipt, bank reference | Yes |
| **GNL absent** | Account-purpose and dimension labels; period status context | All calculations, filings, files, and reports without labels | "Ledger labels are unavailable; report amounts are unlabeled." | Report output and the labels available at production time | Yes |
| **GOSI connectivity absent** | Electronic registration and filing submission | Calculation, filing content, manual portal filing, evidence upload | "GOSI is offline; file manually and record the authority reference." | Filing content, portal receipt, authority reference | Yes |
| **Mudad connectivity absent** | Electronic WPS submission and immediate response | File assembly, validation, lock, manual portal or bank submission, compliance assessment from recorded evidence | "Mudad is offline; submit through the portal or bank and record the result." | Locked file, hash, manual receipt, rejection list | Yes |
| **Qiwa connectivity absent** | Electronic contract registration and live status | Contract data maintenance, manual reference entry, WPS eligibility check from recorded status | "Qiwa is offline; record the contract reference and status from the portal." | Contract terms, portal reference, screenshot or letter | Yes, with dual control |
| **Full standalone** | All peer automation and all authority connectivity | Rule packs, classification, GOSI calculation, WPS file generation, EOSB, final settlement, Nitaqat, reports | "Standalone mode: all authority interactions are manual and evidence-based." | Imported extracts, manual evidence, approval trail | Yes for a legal entity whose payroll and authority interactions are external, with Compliance Officer approval |

**Required-peer development mode.** A development or acceptance team must be able to build and accept
SRC with no PYR implementation. The `EXT-SRC-PYR-01` stub accepts a JSON or file extract with the same
fields and control totals, returns `Committed`, and supports replay and stale-version rejection. The
`EXT-SRC-PYR-02` stub stores the result and returns an acknowledgement without posting. Appendix C lists
the complete kit.

**Manual filing control.** In every manual mode, the PRO records the authority reference, date, channel,
and evidence; the approver is different from the preparer; and the evidence is verified before the filing
or file is reported as accepted. A manual filing without evidence remains `Submitted`, not `Accepted`.

### 7.8 Contract Test Scenarios

The following scenarios are the acceptance suite for the local contracts. Each scenario is runnable
against the stub defined in the interface block.

| # | Interface | Scenario | Expected result |
|---|---|---|---|
| 1 | EXT-SRC-PYR-01 | Committed run with reconciling totals | Extract accepted once; no duplicate |
| 2 | EXT-SRC-PYR-01 | Run in `Approved` only | Rejected `EXT-SRC-PYR-102`; no calculation |
| 3 | EXT-SRC-PYR-01 | Replay of the same request and version | Identical response; no duplicate lines |
| 4 | EXT-SRC-PYR-01 | Re-extract with a lower version | Rejected `EXT-SRC-PYR-103`; current extract retained |
| 5 | EXT-SRC-PYR-01 | Manual extract with missing identity | Rejected `EXT-SRC-PYR-105`; employee listed |
| 6 | EXT-SRC-PYR-02 | Approved GOSI result | Accepted once; original acknowledgement on replay |
| 7 | EXT-SRC-PYR-02 | PYR period closed | Rejected `EXT-SRC-PYR-302`; result remains approved |
| 8 | EXT-SRC-PYR-02 | Replay with different content | Conflict `EXT-SRC-PYR-301`; no second posting |
| 9 | EXT-SRC-PYR-02 | Final settlement of SAR 39,000.00 | Accepted; SRC creates no journal |
| 10 | EXT-SRC-HRS-01 | Complete employee record | Classification and Qiwa submission possible |
| 11 | EXT-SRC-HRS-01 | No active contract | `EXT-SRC-HRS-202`; Qiwa submission blocked |
| 12 | EXT-SRC-HRS-01 | Older record version | Current data retained; no retroactive rewrite |
| 13 | EXT-SRC-CSB-01 | Valid GOSI payment | Accepted and settled; filing paid |
| 14 | EXT-SRC-CSB-01 | Blocked bank account | `EXT-SRC-CSB-401`; filing remains accepted |
| 15 | EXT-SRC-CSB-01 | Replay of payment instruction | No second payment |
| 16 | EXT-SRC-GNL-01 | All purposes mapped | Labels shown |
| 17 | EXT-SRC-GNL-01 | Missing purpose mapping | `EXT-SRC-GNL-501`; code shown without label |
| 18 | EXT-SRC-GNL-01 | GNL unavailable | Report produced without labels |
| 19 | EXT-SRC-GOSI-01 | Valid filing | Accepted once; reference stored |
| 20 | EXT-SRC-GOSI-01 | Employee not registered | `GOSI-E-602`; filing not accepted |
| 21 | EXT-SRC-GOSI-01 | Duplicate reference with different totals | Conflict; no second filing |
| 22 | EXT-SRC-GOSI-01 | Manual portal filing with receipt | Accepted with channel `MANUAL` |
| 23 | EXT-SRC-MUDAD-01 | Valid file | Accepted; snapshot calculated |
| 24 | EXT-SRC-MUDAD-01 | One line over the deduction cap | Partially accepted; line rejection stored |
| 25 | EXT-SRC-MUDAD-01 | Missing unified establishment number | Whole file rejected `MUDAD-E-702` |
| 26 | EXT-SRC-MUDAD-01 | Duplicate file reference | Original result returned; no second submission |
| 27 | EXT-SRC-MUDAD-01 | Manual portal submission | Accepted with channel `MANUAL_PORTAL` |
| 28 | EXT-SRC-QIWA-01 | Valid contract | Registered, then authenticated |
| 29 | EXT-SRC-QIWA-01 | Duplicate contract | `QIWA-E-802`; existing contract unchanged |
| 30 | EXT-SRC-QIWA-01 | Identity mismatch | `QIWA-E-801`; WPS blocking finding |
| 31 | EXT-SRC-QIWA-01 | Suspended establishment | `QIWA-E-804`; compliance event opened |
| 32 | Events | Duplicate `evt.pyr.run.committed` | Ignored by `payroll_run_id` |
| 33 | Events | Out-of-order `evt.hrs.employee.changed` | Earlier effective date applied as flagged correction |
| 34 | Events | Unknown event type | Ignored and logged; no state change |

## 8. Reports and Inquiries

Reports state the business question, grain, parameters, business columns, totals, drill-down target,
recipients, and reconciliation purpose. Layout is out of scope. All amounts are SAR.

### 8.1 SRC-RPT-001 — GOSI contribution register

- **Question:** What GOSI contribution was calculated for each employee and month, and how was it derived?
- **Grain:** One row per employee per contribution month, with one detail row per branch.
- **Parameters:** legal entity, establishment, contribution month, track, branch, employee, status.
- **Columns:** employee, identity (masked), nationality category, track, rate step, basic wage, housing,
  contributory wage, cap applied, annuity employee/employer, hazards employer, SANED employee/employer,
  employee total, employer total, total, proration factor, status, rule pack.
- **Totals:** employee and employer totals by branch and establishment; headcount; capped-wage count.
- **Drill-down:** contribution, wage base, classification, rule pack, filing.
- **Recipients:** Payroll Manager, Saudi Compliance Officer, Finance and Treasury Officer, auditor.
- **Reconciliation:** totals equal the GOSI filing and the PYR payroll liability movement for the period.

### 8.2 SRC-RPT-002 — GOSI filing reconciliation

- **Question:** Does each GOSI filing reconcile to its contributions, its payment, and the authority
  statement?
- **Grain:** One row per filing, with comparison lines for calculated, declared, paid, and authority
  amounts.
- **Parameters:** legal entity, establishment, contribution month, filing status.
- **Columns:** filing reference, authority reference, employee count, calculated employee/employer/total,
  declared totals, paid amount, authority statement amount, differences, due date, submission date,
  payment date, status.
- **Totals:** all amount columns; count of filings with non-zero difference.
- **Drill-down:** filing, contributions, payment evidence, authority statement.
- **Recipients:** Finance and Treasury Officer, Payroll Manager, auditor.
- **Reconciliation:** zero difference required for `Closed`; a non-zero difference blocks closure.

### 8.3 SRC-RPT-003 — GOSI retro and amendment register

- **Question:** Which prior periods were corrected, why, and what amount was adjusted?
- **Grain:** One row per retro or amendment contribution, with affected-month detail.
- **Parameters:** legal entity, establishment, employee, original month, target month, reason, status.
- **Columns:** employee, original month, corrected month, original amount, corrected amount, difference
  by branch, amendment filing reference, authority response, approval, status.
- **Totals:** positive and negative differences; net adjustment; count by reason.
- **Drill-down:** original contribution, retro contribution, amendment filing.
- **Recipients:** Payroll Specialist, Saudi Compliance Officer, auditor.
- **Reconciliation:** net adjustment equals the difference between amended and original filing totals.

### 8.4 SRC-RPT-004 — GOSI registration exception report

- **Question:** Which employees are unregistered, rejected, evidence-pending, or inconsistent with the
  authority?
- **Grain:** One row per employee registration exception.
- **Parameters:** establishment, status, exception type, hire date range, nationality category.
- **Columns:** employee, identity (masked), hire date, coverage start, registration status, authority
  reference, evidence status, days outstanding, blocking effect, owner.
- **Totals:** counts by status and exception type; oldest outstanding days.
- **Drill-down:** registration request, employee profile, evidence.
- **Recipients:** Government Relations Officer, Saudi Compliance Officer, HRS Administrator.
- **Reconciliation:** every active employee has a registration status of `Accepted` or a documented
  exception.

### 8.5 SRC-RPT-005 — WPS file control and validation report

- **Question:** Is the wage file complete, internally consistent, and ready for submission?
- **Grain:** One row per WPS file, with line-level validation detail.
- **Parameters:** establishment, payroll period, file status, validation status, rejection code.
- **Columns:** file reference, period, pay date, line count, basic, housing, other, deductions, net,
  payroll net, difference, rejected line count, warning count, hash, status, approver.
- **Totals:** all control totals; record count; rejected and warning counts.
- **Drill-down:** file, line, employee, payroll extract, rule pack.
- **Recipients:** Payroll Specialist, Payroll Manager, Saudi Compliance Officer.
- **Reconciliation:** file net equals payroll net for the included population; totals equal line sums.

### 8.6 SRC-RPT-006 — WPS rejection and resubmission log

- **Question:** What was rejected, why, and how was it resolved?
- **Grain:** One row per submission attempt, with rejection detail per line.
- **Parameters:** establishment, period, channel, status, rejection code, employee.
- **Columns:** file reference, submission reference, channel, submitted date, status, accepted count,
  rejected count, rejection code, affected employee, correction made, resubmission reference, days to
  resolution.
- **Totals:** attempts, accepted, rejected, average days to resolution, open cases.
- **Drill-down:** submission, line, correction file, evidence.
- **Recipients:** Government Relations Officer, Payroll Manager, auditor.
- **Reconciliation:** every rejected file has a later accepted file or an open case with a reason.

### 8.7 SRC-RPT-007 — WPS monthly compliance ratio

- **Question:** Is the establishment meeting the WPS compliance threshold, and which population drives the
  result?
- **Grain:** One row per establishment per payroll period, with exclusion detail.
- **Parameters:** legal entity, establishment, period range, governing metric, threshold.
- **Columns:** period, registered employees, new-expat exclusions, outside-Kingdom exclusions, court-case
  exclusions, non-GOSI exclusions, Saudi not-full-month exclusions, eligible, paid, employee ratio, wage
  due, wage paid, wage ratio, threshold, compliant, trend.
- **Totals:** counts and ratios; number of compliant and non-compliant periods.
- **Drill-down:** snapshot, WPS file, excluded employees, GOSI population.
- **Recipients:** Saudi Compliance Officer, Payroll Manager, Finance and Treasury Officer.
- **Reconciliation:** eligible equals registered minus exclusions; paid equals accepted WPS lines counted.

### 8.8 SRC-RPT-008 — WPS penalty and suspension exposure

- **Question:** What is the current penalty and service-suspension exposure, and what action is due?
- **Grain:** One row per open compliance event, with establishment exposure summary.
- **Parameters:** establishment, event type, severity, status, period range.
- **Columns:** establishment, event type, period, severity, months in arrears, amount, authority
  reference, suspension scope, owner, due action, status, resolution.
- **Totals:** total penalty exposure; count by severity and suspension scope.
- **Drill-down:** event, submission, payment, evidence.
- **Recipients:** Saudi Compliance Officer, Finance and Treasury Officer, Legal Counsel, executive
  management.
- **Reconciliation:** total exposure equals open `PENALTY_ASSESSED` amounts; resolved events show zero
  current exposure with the original amount retained.

### 8.9 SRC-RPT-009 — EOSB liability roll-forward

- **Question:** How did the EOSB liability move during the period, and does it reconcile to payroll?
- **Grain:** One row per employee per period, with establishment totals.
- **Parameters:** legal entity, establishment, period, employee, service band.
- **Columns:** employee, service start, service months, wage basis, opening accrued, monthly accrual,
  settlements, adjustments, closing accrued, last-wage entitlement estimate, difference.
- **Totals:** opening, accrual, settlements, adjustments, closing; headcount by service band.
- **Drill-down:** accrual, entitlement, settlement, employee profile.
- **Recipients:** Finance and Treasury Officer, Payroll Manager, auditor.
- **Reconciliation:** closing equals opening plus accrual minus settlements plus adjustments; the
  last-wage estimate is disclosed separately as a sensitivity, not as the accounting balance.

### 8.10 SRC-RPT-010 — EOSB entitlement statement

- **Question:** What EOSB is payable to an employee, and how was the amount derived?
- **Grain:** One row per entitlement, with service and wage detail.
- **Parameters:** employee, termination date range, reason category, status, establishment.
- **Columns:** employee, service start, service end, complete months, partial fraction, service months,
  first-tier months, second-tier months, last wage components, gross EOSB, resignation factor, factor
  reason, exceptions, net EOSB, rule pack, status.
- **Totals:** gross and net EOSB; count by reason category and factor.
- **Drill-down:** entitlement, service history, wage components, evidence.
- **Recipients:** Payroll Specialist, Legal Counsel, Finance and Treasury Officer.
- **Reconciliation:** net equals gross times factor; the statement is the evidence for the final
  settlement.

### 8.11 SRC-RPT-011 — EOSB settlement register

- **Question:** Which EOSB settlements were approved and paid, and what evidence supports them?
- **Grain:** One row per settlement.
- **Parameters:** legal entity, establishment, settlement date range, status, payment method.
- **Columns:** employee, entitlement, settlement date, amount, adjustment, payment method, payment
  reference, paid date, evidence, final settlement reference, status.
- **Totals:** approved, paid, reversed amounts; count outstanding.
- **Drill-down:** settlement, entitlement, final settlement, payment evidence.
- **Recipients:** Finance and Treasury Officer, Payroll Manager, auditor.
- **Reconciliation:** paid settlements equal the EOSB settlement components in PYR and the payment
  evidence.

### 8.12 SRC-RPT-012 — Final settlement register

- **Question:** What final settlements are in progress, approved, handed off, or settled?
- **Grain:** One row per final settlement, with component detail.
- **Parameters:** legal entity, termination date range, reason, status, employee.
- **Columns:** employee, termination date, reason, EOSB, leave payout, notice pay, other earnings, loans,
  advances, GOSI/WPS adjustments, total earnings, total deductions, net, handoff reference, payment
  reference, status.
- **Totals:** each component and net; count by status.
- **Drill-down:** final settlement, entitlement, PYR handoff, payment evidence.
- **Recipients:** Payroll Manager, Finance and Treasury Officer, HRS Administrator, auditor.
- **Reconciliation:** net equals earnings minus deductions; handoff total equals the PYR accepted result.

### 8.13 SRC-RPT-013 — Qiwa contract compliance report

- **Question:** Which employees lack an authenticated contract or have a contract that is expiring,
  rejected, or inconsistent with payroll?
- **Grain:** One row per employee contract.
- **Parameters:** establishment, contract status, start date range, occupation, expiry window.
- **Columns:** employee, identity (masked), contract type, start, end, job title, occupation, contract
  wage, GOSI wage, status, Qiwa reference, authenticated date, days to expiry, WPS impact.
- **Totals:** counts by status; employees blocked from WPS; expiring within the window.
- **Drill-down:** contract, employee profile, WPS line, evidence.
- **Recipients:** HRS Administrator, Government Relations Officer, Saudi Compliance Officer.
- **Reconciliation:** every employee included in a WPS file has an authenticated contract or an approved
  exception.

### 8.14 SRC-RPT-014 — Nitaqat snapshot and band report

- **Question:** What is the establishment's Saudization percentage and band for the period, and what
  changed?
- **Grain:** One row per establishment per snapshot.
- **Parameters:** legal entity, establishment, activity, size band, period range.
- **Columns:** period, activity, size band, full-weight Saudis, half-weight Saudis, zero-weight Saudis,
  non-Saudis, weighted Saudi count, weighted total, Saudization percentage, target, band, compliant,
  change from prior snapshot, rule pack.
- **Totals:** counts and weighted totals; count by band.
- **Drill-down:** snapshot, employee population, target parameters.
- **Recipients:** Saudi Compliance Officer, HRS Administrator, executive management.
- **Reconciliation:** percentage equals weighted Saudi divided by weighted total; band follows the
  approved target.

### 8.15 SRC-RPT-015 — Saudization what-if inquiry

- **Question:** What hiring or termination plan would move the establishment to the next Nitaqat band?
- **Grain:** One row per simulated scenario.
- **Parameters:** establishment, baseline snapshot, proposed Saudi hires by wage band, proposed non-Saudi
  hires, proposed terminations.
- **Columns:** scenario, baseline percentage and band, proposed percentage and band, change in weighted
  Saudi count, change in weighted total, gap to next band, required Saudi hires at the configured weight.
- **Totals:** scenario count; minimum hires to reach the next band.
- **Drill-down:** baseline snapshot, simulation detail.
- **Recipients:** HRS Administrator, Saudi Compliance Officer, workforce planning.
- **Reconciliation:** simulation only; it never changes the actual snapshot or employee data.

### 8.16 SRC-RPT-016 — Regulatory calendar and deadline status

- **Question:** Which regulatory obligations are due, overdue, or at risk, and who owns them?
- **Grain:** One row per obligation per establishment and period.
- **Parameters:** legal entity, establishment, obligation type, date range, status, owner.
- **Columns:** obligation, period, due date, reminder date, escalation date, owner, status, days
  remaining or overdue, related filing or file, last action.
- **Totals:** due, overdue, and at-risk counts by obligation type.
- **Drill-down:** filing, WPS file, contract, settlement, event.
- **Recipients:** Saudi Compliance Officer, Payroll Manager, Government Relations Officer, executive
  management.
- **Reconciliation:** every open obligation has a deadline derived from the effective rule pack.

### 8.17 SRC-RPT-017 — Employee compliance profile exception report

- **Question:** Which employee records are incomplete or inconsistent and would block a filing or WPS
  line?
- **Grain:** One row per employee exception.
- **Parameters:** establishment, exception type, nationality category, status, hire date range.
- **Columns:** employee, identity (masked), nationality category, track, registration status, Qiwa
  status, Iqama expiry, work-permit expiry, bank verification, missing fields, blocking effect, owner.
- **Totals:** counts by exception type; employees fully compliant.
- **Drill-down:** profile, registration, contract, WPS line.
- **Recipients:** HRS Administrator, Saudi Compliance Officer, Payroll Specialist.
- **Reconciliation:** every active employee either passes all profile checks or has an open exception.

### 8.18 SRC-RPT-018 — Regulatory evidence and audit pack

- **Question:** Is the period's regulatory evidence complete, verifiable, and reproducible?
- **Grain:** One row per required evidence item per establishment and period.
- **Parameters:** legal entity, establishment, period, evidence type, completeness status.
- **Columns:** evidence type, object reference, authority reference, channel, received date, verification
  status, hash, retention until, missing indicator, owner.
- **Totals:** required, present, verified, missing; completeness percentage.
- **Drill-down:** evidence record, related filing, file, settlement, contract, snapshot.
- **Recipients:** Internal Auditor, Saudi Compliance Officer, external auditor on request.
- **Reconciliation:** every accepted filing, WPS file, settlement, and contract submission has verified
  evidence; missing items block the completeness statement.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The following capability pairs must not be held by the same actor for the same object. Where an actor
holds both capabilities through a role combination, the module blocks the second action.

| # | Capability A | Capability B | Why |
|---|---|---|---|
| 1 | Prepare a contribution calculation | Review or approve the same calculation | Prevents self-certified statutory amounts. |
| 2 | Prepare a GOSI filing | Approve or submit the same filing | Prevents undisclosed authority declarations. |
| 3 | Prepare a WPS file | Approve or submit the same WPS file | Prevents unverified wage files from leaving the entity. |
| 4 | Maintain a rule pack or rate table | Approve or activate the same rule pack | Prevents unilateral rate changes. |
| 5 | Classify a worker or override a GOSI track | Approve the same classification | Prevents track manipulation that changes contribution amounts. |
| 6 | Prepare an EOSB entitlement or final settlement | Approve the same settlement | Prevents self-approved severance. |
| 7 | Record a GOSI payment | Reconcile and close the same filing | Prevents payment evidence from being self-certified. |
| 8 | Resolve a WPS compliance event | Waive the same event | Prevents suppression of violations. |
| 9 | Record a manual authority receipt | Verify the same receipt as evidence | Prevents unverified manual filings from appearing accepted. |
| 10 | Maintain establishment identifiers | Approve a manual filing that depends on them | Prevents identifier changes that hide a mismatch. |

### 9.2 Approval Matrix

| Object | Preparer | Required approver | Additional control | Threshold or condition |
|---|---|---|---|---|
| Saudi rule pack | Saudi Compliance Officer | Payroll Manager | Legal Counsel review; second approver ≠ preparer | Every new version and every retroactive effective date |
| GOSI contribution calculation | Payroll Specialist | Payroll Manager | Compliance Officer review when the total exceeds SAR 100,000.00 or a variance exceeds 5 percent of the prior month | Per establishment and month |
| GOSI filing | Payroll Specialist | Payroll Manager | Submission by the PRO under dual control | Every filing and amendment |
| WPS file | Payroll Specialist | Payroll Manager | Submission by the PRO under dual control | Every file and superseding file |
| EOSB entitlement | Payroll Specialist | Payroll Manager | Legal Counsel confirmation for a disputed cause, an exception, or a manual override | Every entitlement |
| Final settlement | Payroll Specialist | Payroll Manager | Finance and Treasury Officer approval above SAR 50,000.00 | Every settlement |
| EOSB or settlement adjustment | Payroll Manager | Finance and Treasury Officer | Legal Counsel for a court-ordered or disputed adjustment | Every adjustment |
| Manual filing or submission | Government Relations Officer | Saudi Compliance Officer | Evidence verification by a different actor | Every manual authority interaction |
| WPS compliance waiver | Saudi Compliance Officer | Legal Counsel | Internal Auditor notification | Every waiver |
| Nitaqat snapshot | Saudi Compliance Officer | HRS Manager | No approval required for a simulation | Actual snapshot only |

**Delegation.** An approver may delegate in writing for a stated period and object type. The delegate is
recorded on the approval; delegation does not remove the segregation rule, so the delegate must still be
different from the preparer. **Dual control** applies to authority submission: the actor who approves a
filing or WPS file may not be the actor who submits it where the configuration enables dual control.

### 9.3 Audit Trail

The module retains immutable evidence of:

1. Every rule-pack version, its parameters, source references, legal-review outcome, approver, and
   activation time.
2. Every worker classification, its basis, reasons, legal-review reference, approver, and effective date.
3. Every contribution calculation with the wage base, cap, proration, branch rates, rule pack, and actor.
4. Every filing, submission attempt, authority response, rejection reason, payment reference, and
   reconciliation result.
5. Every WPS file version, its line set, validation result, hash, approver, submission attempt, and
   supersession chain.
6. Every compliance snapshot, violation event, penalty assessment, suspension finding, and resolution.
7. Every EOSB entitlement, accrual, settlement, adjustment, and final settlement with its component
   sources and approvals.
8. Every Qiwa contract version, status change, rejection, authentication, and expiry.
9. Every Nitaqat snapshot, target version, and simulation.
10. Every manual override, waiver, delegation, and evidence verification.

**Immutability.** Submitted filings, locked WPS files, verified evidence, approved entitlements, settled
settlements, and calculated snapshots are never edited. A correction creates a new version with a
reference to the prior one. **Visibility.** Payroll and identity data are restricted to Payroll,
Compliance, HRS, Finance, and Audit roles; identity numbers are masked in reports and unmasked only for an
authorized authority submission. **Audit access.** The Internal Auditor can read all evidence and control
outcomes but cannot change a regulatory record.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| GOSI calculated vs declared vs paid vs authority statement | Each filing and period close | Zero | Investigate employee or branch difference; correct through a retro or amendment; never adjust the authority statement. |
| WPS file net vs payroll net for the included population | Each file lock and submission | Zero | Reject the lock; correct the file or the payroll extract; record the cause. |
| WPS population vs GOSI-registered population | Each compliance snapshot | Zero unexplained | Every registered employee is included or excluded with an evidenced reason; unresolved gaps raise an event. |
| EOSB accrual roll-forward vs last-wage entitlement estimate | Each period and termination | Zero roll-forward; estimate disclosed | Investigate service or wage changes; disclose the estimate difference; do not overwrite the accrual. |
| Final settlement vs PYR handoff and payment | Each settlement | Zero | Return to approved, correct the component, or record the payment failure. |
| Nitaqat population vs active employee population | Each snapshot | Zero | Correct effective dates or the population; block the snapshot if unresolved. |
| Rule pack used vs pack effective for the period | Each calculation and period close | Zero | Recalculate under the correct pack or record an approved retro correction. |

**Period controls.** A compliance period closes only when the filing is accepted or manually evidenced,
the payment is reconciled, the WPS file is accepted or has a documented open rejection case, the
compliance snapshot is calculated, and the evidence pack is complete. A closed period is read-only for
regulatory records; reopening requires the Saudi Compliance Officer and the Payroll Manager, a recorded
reason, and a new evidence pack version. SRC does not open or close an accounting period; PYR and GNL own
accounting periods.

### 9.5 Compliance and Retention

| Record | Jurisdiction | Minimum retention | Notes |
|---|---|---|---|
| GOSI contribution, filing, acceptance, payment | Saudi Arabia | 10 years after the contribution month | Includes the authority reference, statement, and certificate. |
| WPS file, hash, submission, rejection, compliance snapshot | Saudi Arabia | 10 years after the payroll period | The locked file and hash are retained even after supersession. |
| EOSB entitlement, accrual, settlement, final settlement | Saudi Arabia | 10 years after settlement or termination | Includes the service basis, last wage, factor, and payment evidence. |
| Qiwa contract record and status history | Saudi Arabia | Contract term plus 10 years | Includes every change history entry and authority reference. |
| Nitaqat snapshot and target parameters | Saudi Arabia | 10 years after the snapshot period | Snapshot is immutable. |
| Rule pack and legal review | Saudi Arabia | 10 years after supersession or retirement | Every version remains readable. |
| Audit trail, overrides, waivers, delegations | Saudi Arabia | 10 years | No deletion; legal hold overrides the retention end date. |

**Legal hold.** A hold suspends deletion for the affected employee, establishment, period, or authority
case until released by Legal Counsel. **Privacy.** Identity numbers, payroll amounts, and bank data are
restricted data; reports mask identifiers unless the recipient is authorized for an authority submission.
**Language.** Authority-facing content is retained in the language submitted; where the authority requires
Arabic, the Arabic version is the evidence and an English translation may be retained for internal use.
**No legal advice.** The module applies approved parameters and records evidence; it does not interpret
the law for a disputed case. Ambiguities are raised as open questions in §12.

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. Every parameter below is effective-dated
through a `SaudiRulePack`; a change creates a new pack version and follows the approval and legal-review
rules in §9.2. The defaults are the project's baseline for Saudi Arabia and are explicitly subject to
legal review; they are not statements of law. Values in the table are SAR unless stated otherwise.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| SRC-CFG-001 | Regulatory jurisdiction | enum | `SA` | `SA` | Module | Enables Saudi processing only; a non-SA legal entity is rejected. | Immediate on activation |
| SRC-CFG-002 | GOSI contributory wage cap | money | 45,000.00 | 0.00 to 100,000.00 | Legal entity / establishment | Caps basic plus included housing before rates; excess is not carried forward. | From the pack effective date |
| SRC-CFG-003 | GOSI contributory wage inclusions | array(enum) | `[BASIC_WAGE, CASH_HOUSING]` | `BASIC_WAGE`, `CASH_HOUSING`, `OTHER_CONFIGURED` | Legal entity | Determines which payroll components enter the contributory wage. | From the pack effective date |
| SRC-CFG-004 | Legacy track rates | object(rate) | employee 0.0975, employer 0.1175 | 0.0000 to 0.3000 each | Saudi legacy employees | Sets the legacy employee and employer total contribution rates. | From the pack effective date |
| SRC-CFG-005 | New track rate schedule | array(object) | 2025-07-01: 0.0975/0.1175; 2026-07-01: 0.1075/0.1275; 2027-07-01: 0.1125/0.1325; 2028-07-01: 0.1175/0.1375 | Ordered, non-overlapping steps; each rate 0.0000 to 0.3000 | Saudi new-track employees | Selects the employee and employer rates by contribution month; each step is separately approved. | Per step effective date |
| SRC-CFG-006 | Non-Saudi occupational-hazards rate | rate | 0.0200 | 0.0000 to 0.0500 | Expatriate and GCC employees (unless exempt) | Employer-only hazards contribution; employee rate is zero. | From the pack effective date |
| SRC-CFG-007 | SANED rate and split | object(rate) | total 0.0150; employee 0.0075; employer 0.0075 | Total 0.0000 to 0.0300; shares must sum to total | Saudi employees | Adds the unemployment-insurance branch to the contribution. | From the pack effective date |
| SRC-CFG-008 | New-entrant cutoff date | date | 2024-07-03 | Valid date | Saudi employees | First registration before the cutoff selects legacy; on or after selects new when no prior contribution exists. | From the pack effective date |
| SRC-CFG-009 | GOSI proration basis | enum | `CALENDAR_DAYS` | `CALENDAR_DAYS`, `THIRTY_DAY_MONTH` | Legal entity | Sets the denominator for joiner and leaver proration. | From the pack effective date |
| SRC-CFG-010 | GOSI filing due day | int | 15 | 1 to 28 | Legal entity | Day of the following month by which the filing and payment are due. | From the pack effective date |
| SRC-CFG-011 | Due-date banking rule | enum | `NEXT_BANKING_DAY` | `NEXT_BANKING_DAY`, `PREVIOUS_BANKING_DAY`, `NO_ADJUSTMENT` | Legal entity | Moves a non-banking due date in the configured direction. | From the pack effective date |
| SRC-CFG-012 | WPS file format version | string(20) | `SIF-2026.1` | Approved format versions | Establishment / channel | Selects the authority or bank layout used to render the logical file. | From the pack effective date |
| SRC-CFG-013 | WPS compliance threshold | rate | 0.8000 | 0.0000 to 1.0000 | Establishment | Minimum ratio for a compliant period; comparison is at four decimals. | From the pack effective date |
| SRC-CFG-014 | WPS governing metric | enum | `EMPLOYEE_COUNT` | `EMPLOYEE_COUNT`, `WAGE_AMOUNT` | Establishment | Chooses which ratio determines compliance; the other is reported for information. | From the pack effective date |
| SRC-CFG-015 | WPS deduction cap | percent | 50.00 | 0.00 to 100.00 | Establishment | Maximum deductions as a percentage of the GOSI-registered basic wage. | From the pack effective date |
| SRC-CFG-016 | WPS wage-increase tolerance | percent | 20.00 | 0.00 to 100.00 | Establishment | Maximum increase of WPS earnings over the GOSI-registered contributory wage. | From the pack effective date |
| SRC-CFG-017 | New-expatriate exclusion days | int | 90 | 0 to 180 | Establishment | Days from entry during which a new expatriate is excluded from compliance counting. | From the pack effective date |
| SRC-CFG-018 | WPS penalty per month | money | 10,000.00 | 0.00 to 100,000.00 | Legal entity | Penalty exposure per month of unpaid or late wages. | From the pack effective date |
| SRC-CFG-019 | Partial suspension threshold | int | 2 | 1 to 12 | Legal entity | Consecutive non-compliant months that raise a partial service-suspension risk. | From the pack effective date |
| SRC-CFG-020 | Full suspension threshold | int | 3 | 1 to 12 | Legal entity | Consecutive non-compliant months that raise a full service-suspension risk. | From the pack effective date |
| SRC-CFG-021 | EOSB tier rates | object(rate) | first 5 years 0.5 month/year; after 5 years 1.0 month/year | 0.0 to 1.0 each; first tier months 60 | Legal entity | Sets the gross EOSB accrual formula and monthly accrual. | From the pack effective date |
| SRC-CFG-022 | EOSB resignation tiers | array(object) | 0–<24 months 0; 24–60 months 1/3; >60–<120 months 2/3; >=120 months 1 | Ordered fractions 0 to 1 | Legal entity | Sets the resignation reduction; termination and approved exceptions use 1. | From the pack effective date |
| SRC-CFG-023 | EOSB wage inclusions | array(enum) | `[BASIC_WAGE, HOUSING, CONTRACTUAL_ALLOWANCES]`; commissions excluded only with an Article 86 agreement | Configurable set plus exclusion flag | Legal entity | Determines the last-wage basis and whether commissions are excluded. | From the pack effective date |
| SRC-CFG-024 | Qiwa authentication deadline | int | 30 | 0 to 90 days | Legal entity | Days from hire or contract start by which authentication is expected; overdue raises an event. | From the pack effective date |
| SRC-CFG-025 | Qiwa WPS severity | enum | `BLOCK` | `BLOCK`, `WARN` | Establishment | Whether an unauthenticated contract blocks a WPS line or only warns. | From the pack effective date |
| SRC-CFG-026 | Nitaqat wage weights | array(object) | >=4,000.00: 1.0; 3,000.00–3,999.99: 0.5; <3,000.00: 0.0 | Non-overlapping salary bands; weights 0.0 to 1.0 | Legal entity / activity | Determines the weighted Saudi count. | From the pack effective date |
| SRC-CFG-027 | Nitaqat band thresholds | array(object) | Platinum 40.00; High Green 32.00; Mid Green 28.00; Low Green 24.00; Red 0.00 | Descending percentages 0 to 100 | Activity and size band | Determines the reported band and compliance against the target. | From the pack effective date |
| SRC-CFG-028 | Evidence retention years | int | 10 | 5 to 30 | Legal entity | Sets `retention_until` on regulatory evidence and audit records. | From the pack effective date |

**Change handling.** A parameter change with a future effective date is activated at that date without
recalculating prior periods. A change with a past effective date triggers the impact assessment in
SRC-FR-003 and requires an approved correction route. A parameter that is not defined in this table
cannot be used by a rule pack; the module rejects the pack with SRC-E-003.

## 11. Edge Cases and Error Handling

| # | Edge case | Business handling | Result |
|---|---|---|---|
| 1 | Employee joins on the last day of the month | Proration gives one contributed day under the calendar basis; the contribution is `JOINER` and the amount is small but not zero. | Contribution created; no suppression of a legitimate amount. |
| 2 | Employee terminates on the first day of the month | One contributed day is charged; deregistration is effective on that day. | `LEAVER` contribution; registration closed. |
| 3 | Wage cap changes inside a contribution month | The rate step effective on the first day of the month applies for the whole month; a mid-month change requires a new pack step and an approved correction. | No automatic split; impact assessment required. |
| 4 | Retro correction spans a rate change | Each affected month uses its own cap and rate step; the difference is summed per branch. | Total may be positive in one month and negative in another; the net is disclosed. |
| 5 | WPS file has no eligible employees | The file is not submitted; a zero-population file is not a valid wage file. | SRC-E-035 or a validation failure; compliance snapshot records zero eligible and no penalty event. |
| 6 | WPS partial acceptance | Accepted lines count as paid; rejected lines are corrected in a superseding file; the compliance snapshot uses only accepted lines. | Partial result preserved; resubmission required. |
| 7 | Mudad is unavailable at the due date | The PRO submits through the bank or portal and records the receipt; a late-file event is recorded if the due date passed. | Manual evidence; penalty exposure assessed. |
| 8 | Qiwa contract expires mid-month | The contract is `Expired` from its end date; WPS inclusion for the period is blocked or warned by configuration; a renewal is required. | Compliance event; payroll eligibility flag. |
| 9 | Employee is on unpaid leave for the full month | No wage is paid, so no WPS line; the employee remains in the GOSI population unless deregistration applies. | Compliance exclusion `OUTSIDE_KINGDOM` or `OTHER` with justification. |
| 10 | Employee is outside the Kingdom for part of the month | The employee is not excluded for the full month; the line is included if a wage is paid and the partial absence is reported. | No full-period exclusion. |
| 11 | Rehire after a final settlement | The prior settlement remains settled; a new service period starts on the rehire date; EOSB service does not automatically bridge unless the business records a continuity decision. | New entitlement; prior evidence retained. |
| 12 | Employee dies | EOSB is payable at full factor to the estate; final settlement includes unpaid wages and leave; the payment method follows the legal entity's procedure. | `DEATH` reason; full factor; evidence required. |
| 13 | Court case exclusion is claimed without a reference | The exclusion is rejected; the employee remains eligible and unpaid status is reported. | No exclusion without evidence. |
| 14 | Backdated hire discovered after the filing | A retro registration and retro contribution are created; the prior filing is amended, not edited. | Amendment and retro difference. |
| 15 | Payroll extract is in a non-SAR currency | Statutory calculation is blocked; SRC does not convert statutory wages. | SRC-E-080; PYR must supply SAR payroll. |
| 16 | Manual evidence is lost or unreadable | The manual interaction remains `Submitted`, not `Accepted`; a replacement receipt or authority confirmation is required. | No false acceptance; exception reported. |
| 17 | Two rule packs become Active for the same date | Activation is blocked by the overlap guard; if data corruption creates two, calculation stops with SRC-E-006 and the Compliance Officer resolves it. | No calculation under ambiguous rules. |
| 18 | EOSB service is exactly 5 or 10 years | Exactly 5 years remains in the one-third resignation tier; exactly 10 years receives the full award. | Boundary is tested in SRC-CALC-010. |
| 19 | Final settlement would be negative | The settlement is not paid; an approved recovery plan and a receivable treatment in PYR are required. | SRC-E-052; no negative payment. |
| 20 | WPS deduction cap and disciplinary fine limit both apply | The stricter limit governs; the module reports both the cap test and the fine-limit warning. | Line rejected or warned; no hidden deduction. |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. **Saudi legal entity.** Every establishment processed by SRC belongs to a legal entity registered in
   Saudi Arabia and paid in SAR; foreign entities and non-SAR payroll are out of scope.
2. **PYR is the payroll source of truth.** SRC consumes committed payroll results and never recalculates
   gross-to-net, leave payout, loans, or net pay.
3. **Authority response is authoritative.** Where GOSI, Mudad, or Qiwa returns a registration, wage, or
   contract status, SRC records it as the authority position and reconciles rather than overwriting it.
4. **Establishment identifiers are maintained once.** The unified, GOSI, Mudad, and Qiwa numbers are
   stable business identifiers; a change is a controlled correction with evidence.
5. **Arabic authority content.** Where an authority requires Arabic, the Arabic file or form is the
   submitted evidence; the module's internal language does not change the authority content.
6. **No legal adjudication.** Termination cause and disputed entitlements are decided by HRS, Legal
   Counsel, or a court; SRC records the decision and applies the configured consequence.
7. **Parameter values are policy.** The defaults in §10 are a starting baseline and must be confirmed by
   Legal Counsel before production; they are not legal advice.
8. **Retention is a business policy.** The 10-year default is a baseline; a longer statutory, litigation,
   or legal-hold period overrides it.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution | Owner |
|---|---|---|---|---|
| SRC-OQ-001 | What is the exact new-track rate schedule and the effective date of each annual step after 2026-07-01? | Contribution amounts for new-track Saudis; wrong steps create under- or over-payment. | Confirm the schedule with GOSI and encode each step as a separately approved rule-pack version. | Legal Counsel / GOSI |
| SRC-OQ-002 | Does the SAR 45,000 cap apply to the non-Saudi occupational-hazards branch, and are non-cash benefits included? | Employer cost and filing totals for expatriates. | Confirm the cap basis per branch with GOSI; keep the cap and inclusion flags configurable per branch. | Legal Counsel / GOSI |
| SRC-OQ-003 | Are GCC nationals covered by Saudi GOSI, by their home-state scheme, or by a reciprocal arrangement? | Track, branch, and contribution treatment for GCC employees. | Confirm the reciprocal-coverage rule and require an approved exemption reference; default to non-Saudi hazards-only. | Legal Counsel / GOSI |
| SRC-OQ-004 | What is the exact GOSI filing and payment due date, and is proration based on calendar days or a 30-day month? | Late-filing exposure and joiner/leaver amounts. | Confirm with GOSI; keep both as effective-dated parameters with a documented default. | Payroll Manager / GOSI |
| SRC-OQ-005 | Is the WPS 50 percent deduction cap measured against the basic wage or total wage, and does it include all deduction types? | Line acceptance and employee net pay. | Confirm the measurement basis with HRSD/Mudad; configure the basis and the included deduction categories. | Legal Counsel / HRSD |
| SRC-OQ-006 | What compliance threshold and governing metric does Mudad apply in 2026, and does the SAR 10,000 penalty apply per month per establishment or per violation? | Compliance status and penalty exposure. | Confirm with Mudad/HRSD; keep the threshold, metric, and penalty unit configurable and disclosed. | Saudi Compliance Officer / HRSD |
| SRC-OQ-007 | Does the 90-day new-expatriate exclusion run from entry, work-permit start, or first payroll? | Eligible population and compliance ratio. | Confirm with Mudad; default to entry date and record the basis on the snapshot. | Saudi Compliance Officer / HRSD |
| SRC-OQ-008 | What counts as a "full month" for a Saudi employee in the compliance ratio? | Ratio denominator and fairness of the reported result. | Confirm with HRSD; default to hire on or before the first day and termination on or after the last day. | Saudi Compliance Officer / HRSD |
| SRC-OQ-009 | Which wage components are included in EOSB, and does an Article 86 commission-exclusion agreement require a specific form? | EOSB amount and employee disputes. | Confirm with Legal Counsel; require a written agreement reference and disclose the excluded amount. | Legal Counsel |
| SRC-OQ-010 | What Nitaqat weights, averaging period, and activity/size targets apply in 2026? | Band classification and Saudization planning. | Obtain the current MHRSD procedural guide; configure per activity and size band and review quarterly. | Saudi Compliance Officer / HRS |
| SRC-OQ-011 | What is the Qiwa contract authentication deadline, and should an unauthenticated contract block WPS or only warn? | WPS rejection risk and payroll continuity. | Confirm with Qiwa/HRSD; default to 30 days and `BLOCK`, with a documented exception process. | HRS Administrator / Qiwa |
| SRC-OQ-012 | What is the GOSI amendment window, and can a reducing amendment be declared as a negative amount? | Correction path and cash recovery. | Confirm with GOSI; default to difference declarations and convert negative declarations to forward adjustments. | Payroll Manager / GOSI |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources are official Saudi government publications. Access date is **2026-12-07**. Content was read
and paraphrased; no table or paragraph was copied.

| ID | Title | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | برنامج حماية الأجور (Wage Protection Program) | Ministry of Human Resources and Social Development (HRSD) | https://www.hrsd.gov.sa/knowledge-centre/initiatives/national-transformation-initiatives-bank/108808 | Wage-file fields, whole-file and line rejection rules, total formula, deduction and wage-increase rules, compliance indicator, SAR 10,000 penalty, suspension stages. Published 2025-06-11; page updated 2026-09-29. |
| S2 | Wage Protection Program: A Strategic Tool to Preserve Workers' Rights | HRSD | https://www.hrsd.gov.sa/en/media-center/news/%D8%A8%D8%B1%D9%86%D8%A7%D9%85%D8%AC-%D8%AD%D9%85%D8%A7%D9%8A%D8%A9-%D8%A7%D9%84%D8%A3%D8%AC%D9%88%D8%B1 | Mudad platform role, real-time verification, wage-file volume and observed compliance, wage data as an enforcement reference. Published 2026-03-11. |
| S3 | End-of-Service Award Regulations | HRSD | https://www.hrsd.gov.sa/en/knowledge-centre/articles/317 | Half-month first five years, one-month subsequent years, last wage, pro-rata, resignation tiers, force-majeure and marriage/childbirth exceptions, Article 86 agreement. Published 2020-08-19. |
| S4 | Labor Relations (Labor Law, Part Five) | HRSD | https://www.hrsd.gov.sa/en/node/5576001 | Articles 84–88 (EOSB formula, resignation tiers, exceptions, settlement deadline), Article 77 (unfair-dismissal compensation), Articles 75–76 (notice and pay in lieu), Article 70 (fine limits). |
| S5 | Labor Law (index) | HRSD | https://www.hrsd.gov.sa/en/knowledge-centre/%D9%86%D8%B8%D8%A7%D9%85-%D8%A7%D9%84%D8%B9%D9%85%D9%84 | Official structure and status of the Saudi Labor Law; used to locate the relevant parts and articles. |
| S6 | GOSI Announces Implementation of Social Insurance Law Provisions Starting Tuesday, July 1, 2025 | General Organization for Social Insurance (GOSI) | https://beta.gosi.gov.sa/en/news/0026062025 | Royal Decree No. M/273 dated 26/12/1445 AH (2 July 2024), effective 1 July 2025, applies to new entrants with no prior contribution period before 3 July 2024. Published 2025-06-26. |
| S7 | Social Insurance | GOSI | https://beta.gosi.gov.sa/en/social-insurance | Official branch framing (annuities, occupational hazards, SANED) and the social-insurance law reference used to structure GOSI calculations. |

**Access limitations, stated honestly.** The GOSI news page (S6) and social-insurance page (S7) are
dynamically rendered; the pages returned HTTP 200 but only their titles and metadata were retrievable in
this session. The S6 announcement scope and dates were confirmed through the page summary returned by the
search tool. The GOSI SANED FAQ, the Mudad portal, and the Qiwa portal were also attempted: the SANED FAQ
returned no rendered content, `mudad.com.sa` failed to fetch, and `qiwa.sa` returned a web-application
firewall rejection. Therefore **no Mudad or Qiwa page is cited**, and their detailed behavior is treated
as derived business analysis and marked for legal/authority verification. No source code, repository,
database schema, private API, or vendor internal design was used.

### 13.2 Derivation Notes

**S** = sourced from a public authority page listed in §13.1. **D** = derived business analysis by the
project; it carries no third-party claim and, where it states a rate or threshold, remains subject to
legal review.

| # | Statement | Basis |
|---|---|---|
| 1 | GOSI has annuities, occupational hazards, and SANED branches; occupational hazards is employer-funded at 2 percent. | S/D (S7 official branch framing; the 2 percent rate and branch composition are configurable and flagged) |
| 2 | SANED totals 1.5 percent, split 0.75 percent employee and 0.75 percent employer. | D/verify (GOSI law framing; SANED FAQ did not render, so the split is configurable and flagged) |
| 3 | Legacy Saudi track: employee 9.75 percent, employer 11.75 percent. | S/D (GOSI rate framing and the 9 percent annuity plus 2 percent hazards plus 0.75 percent SANED composition; recorded as configuration) |
| 4 | New track: 10.75 percent employee and 12.75 percent employer from 2026-07-01, with further annual steps. | S/D (S6 new-law scope; the step values are configuration and are flagged in SRC-OQ-001) |
| 5 | Contributory wage is basic plus cash housing, capped at SAR 45,000 per month. | S/D (GOSI practice and the GOSI law framing; cap and inclusions are configuration and flagged in SRC-OQ-002) |
| 6 | Non-Saudis are covered for employer-funded occupational hazards only, with no annuity or SANED. | S/D (GOSI branch structure; exact cap treatment flagged) |
| 7 | WPS file fields: net pay, bank account, name, bank, transfer description, basic, housing, other allowances, total deductions, national ID/Iqama, transfer reference, status, transfer date. | S (S1) |
| 8 | File total must equal basic + housing + other allowances − deductions; no negative or zero total; employee ID required. | S (S1) |
| 9 | Deductions above 50 percent of the GOSI basic wage, or an increase of more than 20 percent over the GOSI-registered wage, are violations; basic wage must equal the GOSI wage. | S (S1) |
| 10 | Duplicate monthly payments are excluded; new expatriates are excluded from compliance for 90 days; Saudi employees count only after a full month. | S (S1) |
| 11 | Compliance indicator is paid employees divided by GOSI-registered employees, with stated exclusions. | S (S1) |
| 12 | SAR 10,000 penalty per month; services suspended after 2 months (partial) and 3 months (full). | S (S1) |
| 13 | Compliance threshold of 80 percent and employee-count governing metric. | D (configurable baseline; S1 states the indicator but not this threshold, flagged in SRC-OQ-006) |
| 14 | EOSB is half a month per year for the first five years and one month per year thereafter, on the last wage, pro rata. | S (S3, S4 Article 84) |
| 15 | Resignation: none under 2 years, one-third at 2–5 years, two-thirds above 5 and below 10, full at 10 or more. | S (S3, S4 Article 85) |
| 16 | Full award on termination, force majeure, and the marriage/childbirth exception. | S (S3, S4 Article 87) |
| 17 | Article 77 unfair-dismissal compensation is separate from EOSB. | S (S4 Article 77) |
| 18 | EOSB and other entitlements are settled within one week of employer termination and two weeks of employee termination. | S (S4 Article 88) |
| 19 | Qiwa registers and authenticates contracts; authentication status affects WPS readiness. | S/D (HRSD/Qiwa service framing; Qiwa page blocked, so the detailed status model is derived) |
| 20 | Nitaqat weights: Saudi at SAR 4,000 or more = 1.0, SAR 3,000–3,999.99 = 0.5, below SAR 3,000 = 0.0. | D/verify (practitioner and secondary sources; configurable, flagged in SRC-OQ-010) |
| 21 | Band thresholds of 40/32/28/24 percent. | D (illustrative configuration, not a legal statement) |
| 22 | Entity model, identifiers, state machines, process flows, interfaces, events, reports, and controls. | D (project business analysis) |
| 23 | Default calendar-day proration and default employee-count compliance metric. | D (configurable defaults, flagged) |
| 24 | Difference-based amendment declaration and forward adjustment for negative amendments. | D (configurable correction policy, flagged in SRC-OQ-012) |

**Intellectual property.** All requirements are paraphrased in the project's own words. No vendor source
code, decompiled artifact, database schema, private API, or internal design document was consulted. No
quotation exceeds 25 words, and no quotation is used as a normative statement.

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| SRC-FR-001 | Maintain effective-dated Saudi rule packs | Must | 3.1 |
| SRC-FR-002 | Approve and activate a rule pack | Must | 3.1 |
| SRC-FR-003 | Detect the retroactive impact of a rule change | Must | 3.1 |
| SRC-FR-004 | Register a Saudi establishment | Must | 3.2 |
| SRC-FR-005 | Classify a worker for GOSI and WPS | Must | 3.2 |
| SRC-FR-006 | Assign the GOSI track and cohort | Must | 3.2 |
| SRC-FR-007 | Maintain the Saudi payroll compliance profile | Must | 3.2 |
| SRC-FR-008 | Register a joiner with GOSI | Must | 3.3 |
| SRC-FR-009 | Deregister a leaver from GOSI | Must | 3.3 |
| SRC-FR-010 | Track GOSI registration status and evidence | Must | 3.3 |
| SRC-FR-011 | Calculate monthly GOSI contributions | Must | 3.4 |
| SRC-FR-012 | Apply the contributory wage base and cap | Must | 3.4 |
| SRC-FR-013 | Prorate contributions for joiners and leavers | Must | 3.4 |
| SRC-FR-014 | Calculate retroactive GOSI adjustments | Must | 3.4 |
| SRC-FR-015 | Review and approve a contribution calculation | Must | 3.4 |
| SRC-FR-016 | Prepare the monthly GOSI filing | Must | 3.5 |
| SRC-FR-017 | Submit the GOSI filing or record a manual filing | Must | 3.5 |
| SRC-FR-018 | Record GOSI payment and reconcile | Must | 3.5 |
| SRC-FR-019 | Amend a filed GOSI contribution | Should | 3.5 |
| SRC-FR-020 | Assemble the monthly WPS file from committed payroll | Must | 3.6 |
| SRC-FR-021 | Validate WPS lines against the statutory rules | Must | 3.6 |
| SRC-FR-022 | Compute WPS control totals and file integrity values | Must | 3.6 |
| SRC-FR-023 | Approve and lock a WPS file | Must | 3.6 |
| SRC-FR-024 | Regenerate or supersede a WPS file | Should | 3.6 |
| SRC-FR-025 | Submit a WPS file or record a manual submission | Must | 3.7 |
| SRC-FR-026 | Handle a WPS rejection and resubmission | Must | 3.7 |
| SRC-FR-027 | Assess the monthly WPS compliance ratio | Must | 3.7 |
| SRC-FR-028 | Record WPS violations, penalties, and suspension exposure | Must | 3.7 |
| SRC-FR-029 | Identify employees excluded from WPS compliance counting | Must | 3.7 |
| SRC-FR-030 | Calculate an EOSB entitlement | Must | 3.8 |
| SRC-FR-031 | Accrue EOSB monthly | Must | 3.8 |
| SRC-FR-032 | Apply the resignation reduction and its exceptions | Must | 3.8 |
| SRC-FR-033 | Approve and evidence an EOSB settlement | Must | 3.8 |
| SRC-FR-034 | Assemble a final settlement statement | Must | 3.9 |
| SRC-FR-035 | Hand off the final settlement to payroll | Must | 3.9 |
| SRC-FR-036 | Register or update a Qiwa employment contract | Must | 3.10 |
| SRC-FR-037 | Monitor Qiwa authentication and contract expiry | Must | 3.10 |
| SRC-FR-038 | Check work-permit and Iqama validity for payroll eligibility | Should | 3.10 |
| SRC-FR-039 | Capture a Nitaqat snapshot | Must | 3.11 |
| SRC-FR-040 | Compute the Saudization percentage and band from parameters | Must | 3.11 |
| SRC-FR-041 | Simulate the Saudization impact of hiring or terminating | Could | 3.11 |
| SRC-FR-042 | Produce statutory evidence packs | Must | 3.12 |
| SRC-FR-043 | Monitor regulatory deadlines and escalate | Must | 3.12 |
| SRC-FR-044 | Enforce segregation of duties on regulatory submissions | Must | 3.12 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Ajeer** | The Qiwa service for temporary work permits; SRC records a permit reference when a temporary worker is paid. |
| **Annuities branch** | The GOSI pension branch for Saudi nationals; its rates depend on the legacy or new track. |
| **Article 77 compensation** | Saudi Labor Law compensation for termination for an illegitimate reason; separate from EOSB and not calculated by SRC as a payroll entitlement. |
| **Article 84** | The Saudi Labor Law article establishing half a month's wage for each of the first five years and one month's wage for each subsequent year, on the last wage, pro rata. |
| **Article 85** | The Saudi Labor Law article establishing the resignation reduction: none under 2 years, one-third from 2 to 5 years, two-thirds above 5 and below 10 years, full at 10 years or more. |
| **Article 86** | The Saudi Labor Law article permitting an agreement to exclude all or some commissions and similar variable pay from the EOSB wage basis. |
| **Article 88** | The Saudi Labor Law article requiring settlement of entitlements within one week of employer termination and two weeks of employee termination. |
| **Cohort** | The employee group defined by first GOSI registration date and prior contribution history, which selects the legacy or new track. |
| **Compliance ratio** | The proportion of the WPS-eligible population whose wages were transferred through WPS in the period. |
| **Contributory wage** | Basic wage plus cash housing allowance plus configured inclusions, capped at the effective monthly maximum. |
| **Control total** | A file-level sum (record count, basic, housing, other allowances, deductions, net) that must equal the sum of its lines. |
| **Contribution month** | The calendar month (`YYYY-MM`) to which a GOSI contribution, filing, or WPS file relates. |
| **Effective dating** | Selection of the rule value whose effective-from and effective-to range contains the business date; later changes do not rewrite past calculations. |
| **EOSB** | End-of-service benefit (end-of-service award or indemnity) under Articles 84–88 of the Saudi Labor Law. |
| **Establishment** | The employer unit registered with GOSI, Mudad, and Qiwa, identified by its establishment numbers and activity. |
| **Excluded population** | Employees not counted in the WPS compliance ratio for a stated and evidenced reason. |
| **Final settlement** | The leaver statement combining EOSB, leave payout, notice, other earnings, and deductions to a net amount payable through payroll. |
| **GCC national** | A national of a Gulf Cooperation Council member state working in Saudi Arabia; treated as non-Saudi for GOSI unless an approved reciprocal exemption applies. |
| **GOSI** | General Organization for Social Insurance, the Saudi social insurance authority. |
| **Iqama** | The Saudi residence permit for a foreign national; its expiry affects payroll eligibility. |
| **Last wage** | The wage actually received at termination, used as the EOSB basis, subject to configured inclusions and an Article 86 agreement. |
| **Legal hold** | A directive that suspends deletion of records relevant to a dispute, investigation, or authority case. |
| **Legacy track** | The GOSI rate table for Saudi nationals first registered before 2024-07-03. |
| **Manual filing mode** | The approved operating mode in which SRC generates authority content, the PRO submits it outside the system, and the response is recorded as evidence. |
| **Muqeem** | The Saudi residency and work-permit platform; SRC reads validity dates but does not process visas. |
| **Mudad** | The Saudi platform through which WPS wage files are submitted and compliance is monitored. |
| **New track** | The GOSI rate table for Saudi nationals first registered on or after 2024-07-03 with no prior contribution period under the civil pension or social insurance laws. |
| **Nitaqat** | The Saudi establishment-classification programme that bands employers by Saudization percentage against activity and size targets. |
| **Occupational hazards branch** | The GOSI branch covering work injuries; employer-funded, including for non-Saudis. |
| **Proration** | Reduction of a monthly contribution or entitlement for a partial month of coverage, using a configured day-count basis. |
| **Qiwa** | The Saudi labour platform for employment-contract registration and authentication. |
| **Regulatory evidence** | Immutable proof of a submission, response, payment, certificate, or manual filing, retained for audit and authority inquiry. |
| **Resignation factor** | The statutory fraction of EOSB payable on resignation, or 1 for termination and approved exceptions. |
| **Retroactive adjustment** | A contribution difference for a past month caused by corrected wage or classification data, filed in a later period. |
| **Rule pack** | A versioned, effective-dated set of Saudi regulatory parameters approved for use in a period. |
| **SANED** | The GOSI unemployment-insurance branch for Saudi nationals, with employee and employer shares. |
| **Saudi full month** | A month in which a Saudi employee was present at the establishment from the first day through the last day, used for compliance counting. |
| **Saudization percentage** | Weighted Saudi workforce count divided by weighted total workforce count, expressed as a percentage. |
| **Service months** | Complete calendar months of service plus the fraction of the final month actually worked. |
| **SIF** | The salary information file format used for the monthly WPS wage file. |
| **Track** | The GOSI rate table selected by the employee's cohort: legacy or new. |
| **Unified establishment number** | The Saudi establishment identifier used by the Ministry and banks; a missing or mismatched value rejects a WPS file entirely. |
| **Wage file** | The monthly salary information file submitted to Mudad. |
| **WPS** | The Saudi Wage Protection Program, which monitors wage payment timing and amount through Mudad and licensed banks. |

## Appendix C. Standalone Build Checklist

A team that has only this specification can build and accept SRC with the following kit. Every item is
defined inside this document.

**Data and configuration**

- [ ] `SaudiRulePack` with effective-dated parameters and the approval/legal-review lifecycle.
- [ ] `GosiTrack` rate steps for legacy, new, and non-Saudi coverage, including the SAR 45,000 cap.
- [ ] `SaudiEstablishment` with unified, GOSI, Mudad, and Qiwa identifiers and WPS channel.
- [ ] `SaudiEmployeeProfile` with identity, nationality, track, registration, GOSI comparison wages, Qiwa link, document expiry, and WPS exclusion reason.
- [ ] `WorkerClassification`, `GosiRegistration`, `GosiContribution`, and `GosiFiling` with their invariants.
- [ ] `WpsFile`, `WpsFileLine`, `WpsSubmission`, `WpsComplianceSnapshot`, and `WpsComplianceEvent`.
- [ ] `EosbEntitlement`, `EosbAccrual`, `EosbSettlement`, and `FinalSettlement`.
- [ ] `QiwaContract`, `NitaqatSnapshot`, `SaudizationTarget`, and `RegulatoryEvidence`.
- [ ] The 28 configuration parameters in §10 with their defaults and effective timing.

**Calculations and algorithms**

- [ ] Contributory wage and cap, GOSI branch amounts, proration, and retro difference (SRC-CALC-001 to 004).
- [ ] WPS control totals, deduction cap, wage-increase test, and compliance ratio (SRC-CALC-005 to 008).
- [ ] EOSB gross, resignation factor, accrual, final settlement, and Saudization percentage (SRC-CALC-009 to 013).
- [ ] The nine algorithms in §5, each with its worked example and error behavior.

**Interfaces and stubs**

- [ ] `EXT-SRC-PYR-01` payroll extract request/response with a file-based stub and replay handling.
- [ ] `EXT-SRC-PYR-02` calculation-result contract with a no-posting stub.
- [ ] `EXT-SRC-HRS-01` optional workforce contract with manual profile fallback.
- [ ] `EXT-SRC-CSB-01` optional GOSI payment contract with manual receipt fallback.
- [ ] `EXT-SRC-GNL-01` optional label inquiry with unlabeled-report fallback.
- [ ] `EXT-SRC-GOSI-01`, `EXT-SRC-MUDAD-01`, and `EXT-SRC-QIWA-01` authority contracts with manual-evidence fallbacks.
- [ ] All ten published events and six consumed events with duplicate and out-of-order behavior.
- [ ] The 34 contract test scenarios in §7.8.

**Reports, controls, and evidence**

- [ ] The 18 reports in §8 with their grain, parameters, totals, and drill-down targets.
- [ ] The ten segregation-of-duties pairs and the approval matrix in §9.1 and §9.2.
- [ ] The audit trail, seven reconciliations, period close, retention, and legal hold in §9.3 to §9.5.
- [ ] The 50 business errors in §4.4 with messages and recovery paths.
- [ ] The 20 edge cases in §11.
- [ ] The 12 legal-review open questions in §12, with owners and impacts.

**Acceptance**

- [ ] A Standalone Build can run the full monthly cycle from a manual payroll extract, produce a GOSI filing and a WPS file, record manual authority evidence, calculate compliance, and produce an EOSB settlement and final settlement.
- [ ] No acceptance scenario requires another module's specification or implementation.
- [ ] Every worked example in this specification reproduces its stated amount to two decimals.
- [ ] Every referenced identifier exists in this file, and every FR appears in Appendix A.

---

## Appendix D. Platform Conformance

**Normative for implementation.** This appendix restates the project platform profile in this
module's terms. It does not change business behavior. The platform is **PostgreSQL 16+**, numeric
values are **exact decimals (Java `BigDecimal` equivalent)**, and every tenant-scoped record carries
`tenant_id` as the leading part of its keys.

### D.1 Exact decimals

- All monetary, rate, quantity, percentage, tax, and hours values are exact base-10 decimals.
- Java uses `java.math.BigDecimal`, constructed from a decimal string; comparisons use `compareTo`;
  rounding uses `setScale(scale, RoundingMode.HALF_UP)` at the module's stated rounding points.
- PostgreSQL uses `NUMERIC(p,s)`; never `money`, `real`, `double precision`, `float4`, or `float8`.
- JSON/interface payloads carry decimal strings, never JSON numbers for money.
- No `float`, `double`, `Float`, or `Double` field may represent a business numeric value.

### D.2 PostgreSQL mapping

| Logical type | PostgreSQL | Notes |
|---|---|---|
| `money` | `NUMERIC(38,12)` | Final posting rounds to currency minor units |
| `rate` | `NUMERIC(38,18)` | At least 12 significant digits |
| `decimal(p,s)` | `NUMERIC(p,s)` | Increase precision/scale if the business range requires it |
| quantity | `NUMERIC(38,12)` | Unit of measure stored separately |
| percentage/share | `NUMERIC(18,8)` | 0–100 or 0–1 as the module states |
| `uuid` / `date` / `datetime` | `UUID` / `DATE` / `TIMESTAMPTZ` | Timestamps in UTC |
| status/code | `TEXT` + `CHECK` or lookup table | No PostgreSQL enum for evolving statuses |

Physical DDL, indexes, and partitioning remain implementation concerns; this appendix fixes only the
numeric and key semantics.

### D.3 Tenancy and natural keys

**Global data in this module:** Saudi rule-pack templates may be global library data; contributions, WPS files, settlements, contracts, and snapshots are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| GosiContribution | `(tenant_id, establishment_id, employee_id, contribution_month)` |
| WpsFile | `(tenant_id, establishment_id, wage_month, file_version)` |
| EosbEntitlement | `(tenant_id, employee_id, entitlement_id)` |
| QiwaContract | `(tenant_id, establishment_id, contract_number)` |
| NitaqatSnapshot | `(tenant_id, establishment_id, as_of_date)` |

Where an entity definition in §2 says "unique per legal entity", "unique per code", or similar, the
implicit leading component is `tenant_id`; the complete key is `(tenant_id, <stated scope>, <stated
identifier>)`.

### D.4 Conformance checks

- [ ] All numerics are `BigDecimal`/`NUMERIC`; no binary floating point in code, JSON, or SQL.
- [ ] Every tenant-scoped table has `tenant_id UUID NOT NULL`.
- [ ] Primary keys are `(tenant_id, id)`.
- [ ] Every natural unique key begins with `tenant_id`.
- [ ] Every composite foreign key includes `tenant_id`; no cross-tenant reference.
- [ ] Every tenant-scoped index leads with `tenant_id`.
- [ ] Events and interfaces carry `tenant_id`.
- [ ] Two tenants can hold the same natural key without collision.
- [ ] JSON money is a decimal string, never a JSON number.


*End of specification.*
