---
module_id: HRS
module_name: Human Resources
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: []
  optional: [PYR, GNL, CSB, FAS, GED]
provides_to: [PYR, GNL, CSB, FAS, GED]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Human Resources — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial Human Resources specification: organization structure, job and position management, employee master and data classification, employment lifecycle, compensation, benefits, leave and absence, time and attendance, performance, learning, recruiting, employee relations, offboarding, documents and compliance, payroll input and labor allocation, and workforce reporting. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added the optional `EXT-HRS-GED-01` employee/dependent master view for the GCC Employee Documents module and clarified the document-compliance boundary. Core HRS behavior unchanged. |
| 1.2.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Human Resources (HRS) module is the workforce system of record. It maintains the organization
structure, jobs and positions, the employee master, the employment lifecycle, compensation, benefits,
leave, time, performance, learning, recruiting, employee relations, and HRS compliance records. It
also produces the effective-dated inputs that payroll calculation and labor-cost accounting depend
on.

The module is built on one central discipline: **every workforce fact is effective-dated and
historically reconstructable**. A hire, transfer, promotion, compensation change, leave of absence,
or termination is recorded as a dated business event, not as an overwrite of a current value. Any
report or interface can therefore answer "what was true on date D" as well as "what is true now".
The module never rewrites recorded history; corrections are new, approved versions with a reason.

HRS is a record-keeping and decision-support module. It does not calculate gross-to-net pay, apply
tax or social-insurance rules, execute payments, or post journals. It supplies effective-dated
earnings, hours, leave, benefit and termination inputs to payroll, and effective-dated labor
allocation dimensions to the general ledger. Where those downstream modules are absent, HRS exports
the same contracts as files and continues to operate as a complete workforce administration system.

This specification is self-contained. Every external entity the module reads, every interface it
offers or consumes, every event it publishes, and every convention it relies on are defined in this
document. No other specification is required to build, test, or accept the module.

### 1.2 Business Outcomes

1. **One authoritative workforce record.** Each employee, employment, assignment, position, and
   compensation record has one owner and one effective-dated history, eliminating departmental
   spreadsheets and conflicting headcount figures.
2. **Historical reconstruction.** The module can reproduce headcount, FTE, organization structure,
   manager, cost center, job, grade, compensation, leave balance, and benefit coverage as of any
   past date, using the same records that were in force on that date.
3. **Controlled headcount.** Budgeted positions and headcount plans control hiring and transfers;
   overfill requires explicit, recorded approval.
4. **Correct and timely pay inputs.** Payroll receives a validated, reconciled input batch for each
   pay period containing earnings elements, paid and unpaid hours, overtime hours, leave, benefit
   contributions, and termination settlements.
5. **Auditable compensation decisions.** Every compensation change is submitted, approved by an
   authorized actor other than the submitter, effective-dated, and retained in history.
6. **Defensible leave accounting.** Accruals, proration, ceilings, carry-forward, expiry,
   encashment, negative balances, and termination payouts follow configured policy and are
   reconstructable.
7. **Compliant sensitive-data handling.** Personal, health, identity, bank, and disciplinary data
   are classified, access is restricted by role and purpose, and retention and legal hold are
   enforced.
8. **Complete employment lifecycle.** Hire, probation, confirmation, transfer, promotion, demotion,
   manager/location/type change, leave of absence, return, termination, retirement, and rehire are
   recorded with effective dates, reasons, approvals, and events.
9. **Clean exits.** Termination triggers a controlled checklist covering handover, assets, access,
   benefits, final pay inputs, and rehire eligibility, so nothing remains active after the last
   working day.
10. **Trusted workforce reporting.** Headcount, FTE, turnover, absence, vacancy, compensation
    distribution, compliance training, and payroll-input reconciliation are defined once and
    reported consistently.

### 1.3 In Scope

1. **Organization structure** — legal-entity reference, business unit, division, department, team,
   location, cost-center reference, reporting line, effective-dated organization changes, and
   as-of-date reconstruction.
2. **Job and position management** — job family, job catalog, grade and salary range, competencies,
   position control, budgeted versus filled positions, vacancy, and headcount plans.
3. **Employee master** — person and employee identity, contact and address history, dependents and
   emergency contacts, national and statutory identifiers, work eligibility and immigration data,
   education, skills, certifications, bank accounts, documents, and data classification.
4. **Employment lifecycle** — hire, contract, probation, confirmation, transfer, promotion,
   demotion, lateral move, manager change, location change, employment-type change, leave of
   absence, return, termination, retirement, and rehire.
5. **Compensation** — base salary and allowances, pay frequency and currency, effective-dated
   changes, grade-range validation, compa-ratio and range penetration, approval and confidentiality.
6. **Benefits** — plan catalog, eligibility, enrollment, dependents, qualifying life events,
   employee and employer contributions, coverage, termination, and parameterized continuation.
7. **Leave and absence** — leave types and policies, accruals, balances, carry-forward, expiry,
   encashment, negative balances, requests and approvals, holiday calendars, statutory leave
   parameters, and return-to-work.
8. **Time and attendance** — shifts, rosters, scheduled versus worked time, timesheets, overtime
   eligibility and hours, approvals, and payroll cutoff.
9. **Performance management** — cycles, goals, competencies, self/manager/peer reviews, ratings,
   calibration, development plans, and performance improvement plans.
10. **Learning and development** — course catalog, sessions, enrollment, completion, certification,
    compliance training, and training cost tracking.
11. **Recruiting** — requisitions, candidates, applications, screening, interviews, assessments,
    offers, background-check and work-eligibility contingencies, and conversion to employee.
12. **Employee relations and disciplinary** — grievance and disciplinary cases, investigations,
    warnings, suspension, outcomes, appeals, confidentiality, and legal hold.
13. **Offboarding** — resignation and termination initiation, notice, exit checklist, clearance,
    final pay inputs, benefit termination, and rehire eligibility.
14. **HRS documents and compliance** — contracts, letters, policies, acknowledgements, retention,
    legal hold, privacy consent, and statutory workforce extracts.
15. **Payroll input and labor allocation** — payroll input batches, reconciliation to payroll
    results, and labor-allocation dimension exports.
16. **Workforce reporting** — headcount and FTE, org chart and span of control, turnover, absence,
    vacancy, compensation distribution, benefits, training compliance, and exit status.

### 1.4 Out of Scope

The following are explicitly outside this module. They are named so that implementers do not absorb
another module's calculations or postings into HRS.

1. **Payroll calculation and payment.** Gross-to-net calculation, tax withholding, social-insurance
   contributions, statutory deductions, net-pay payment files, payslips, payroll liability
   accounting, and payroll year-end filings are owned by payroll (module PYR). HRS supplies inputs
   only.
2. **General-ledger postings.** HRS does not create journal entries, determine debit or credit
   accounts, choose account purposes, post labor cost, or reverse postings. The general ledger
   (module GNL) owns postings. HRS exports labor-allocation dimensions and payroll inputs.
3. **Bank and cash account master data.** Bank institutions, company bank accounts, signatories,
   and payment execution are owned by cash and bank (module CSB). HRS stores employee payee bank
   details as workforce data and exports them.
4. **Fixed-asset register.** Asset identification, cost, depreciation, impairment, and disposal are
   owned by fixed assets (module FAS). HRS records the employee custodian reference and requests
   custody clearance during offboarding.
5. **Recruitment marketing and sourcing channels.** Job-board posting, advertising spend, and
   sourcing-channel management are not modelled; the module starts at the approved requisition.
6. **Benefits carrier administration and claims adjudication.** HRS records plan design, eligibility,
   enrollment, and contributions. Medical claims, carrier billing, and network management are
   external.
7. **Legal advice and immigration decisions.** HRS records work-eligibility evidence and expiry. It
   does not determine legal status or provide legal advice.
8. **Time-clock hardware, biometric devices, and access-control systems.** HRS records time; device
   capture is external.
9. **User-interface layout, navigation, visual design, workflow technology, authentication,
   encryption, databases, APIs, and infrastructure.** Only business roles, business rules, logical
   data, and business interfaces are specified.
10. **Jurisdiction-specific statutory amounts and formulas as fixed values.** Statutory leave
    entitlements, retirement ages, notice minima, and retention periods are configuration with
    jurisdiction and effective date, not universal constants.
11. **Employee assistance programme clinical services, occupational health diagnosis, and insurance
    underwriting.** HRS records referrals, fit-for-work outcomes, and accommodations as business
    facts.
12. **Succession planning, global mobility, and HRS service delivery** beyond the assignment,
    compensation, work-eligibility, and case records described here. Succession pools, assignment
    allowances and tax equalization, employee request portals, and knowledge bases are candidate
    extensions, not required for this release.

### 1.5 Actors and Roles

Actors are business roles, not job titles or named people. One person may hold more than one role
only where the segregation-of-duties rules in §9.1 permit it.

| Actor | Business responsibility | Primary capabilities |
|---|---|---|
| **HRS Administrator** | Maintains employee, organization, position, document, and leave records; processes routine lifecycle transactions; prepares payroll input. | Organization, employee master, lifecycle, leave, time, documents, payroll input |
| **HRS Business Partner** | Advises managers on organization design, workforce planning, performance, employee relations, and compensation proposals; approves transactions within delegated authority. | Organization, position control, lifecycle, compensation, performance, employee relations |
| **Line Manager** | Owns team organization, rosters, timesheet and leave approvals, performance reviews, and confirmation recommendations. | Roster, time, leave approval, performance, probation |
| **Employee** | Maintains permitted personal data, submits leave and timesheet requests, acknowledges documents, enrolls in benefits where self-service is enabled, and views own records. | Employee master, leave, time, benefits, documents |
| **Recruiter** | Manages requisitions, candidates, applications, interviews, assessments, and offers. | Recruiting |
| **Compensation and Benefits Specialist** | Designs and administers compensation structures, grade ranges, benefit plans, eligibility, enrollment, and contribution reconciliation. | Compensation, benefits, reporting |
| **Payroll Liaison** | Reconciles HRS payroll inputs to payroll results, resolves variances, and confirms cutoff readiness. | Payroll input, time, leave, reconciliation |
| **Compliance Officer** | Monitors statutory leave, working-time, work-eligibility, training-compliance, retention, and legal-hold obligations; approves exceptions. | Documents, compliance, employee relations, reporting |
| **Data Protection Officer** | Approves sensitive-data access purposes, retention exceptions, erasure decisions, and legal-hold releases. | Employee master, documents, compliance |
| **HRS Director** | Holds final approval for overfill, out-of-range compensation, senior hires, terminations, disciplinary outcomes, and policy exceptions. | All capabilities; approval authority |
| **Auditor** | Reads records, approvals, history, and reconciliation evidence without changing them. | Reporting, audit trail |
| **Candidate** | Provides application data and consents to processing; receives and responds to offers. External to the workforce. | Recruiting |

### 1.6 Definitions Used in This Specification

#### 1.6.1 Business Terms

| Term | Definition |
|---|---|
| **Effective date** | The business date on which a recorded change takes effect. Effective dates may be past, current, or future. |
| **Effective period** | The half-open interval `[effective_from, effective_to)` during which a versioned record is in force. `effective_to = null` means open-ended. |
| **As-of date** | A date used to reconstruct the state of a record or a workforce measure. The record whose effective period contains the as-of date is the applicable version. |
| **Person** | A natural person known to the organization, whether or not currently employed. One person may have several employments over time. |
| **Employee** | The workforce identity of a person, with an employee number and a lifecycle status. The employee record survives termination and rehire. |
| **Employment** | A legal employment relationship between one employee and one legal entity, with a start date, contract terms, probation, notice, and end date. Rehire creates a new employment. |
| **Assignment** | The effective-dated allocation of an employee to a position, organization unit, location, cost center, manager, and FTE. An employee has one primary assignment and may have secondary assignments. |
| **Primary assignment** | The assignment that determines the employee's principal organization, manager, cost center, and FTE for reporting. Exactly one primary assignment exists per employee per date. |
| **Position** | A budgeted or unbudgeted establishment slot with a job, grade, organization unit, location, and budgeted FTE. A position may be filled by one or more assignments. |
| **Headcount plan** | An approved FTE budget for an organization unit over a period, used to control hiring and overfill. |
| **FTE (full-time equivalent)** | Contracted hours divided by the configured full-time weekly hours, capped at 1.0 per employee for workforce reporting. 40 full-time hours give 1.0 FTE; 20 hours give 0.5 FTE. |
| **Headcount** | The count of distinct employees with an active employment as of a date, counting concurrent assignments once. |
| **Job** | A reusable definition of work with a job family, level, grade range, and required competencies. |
| **Grade** | A compensation band with a minimum, midpoint, and maximum, shared by jobs. |
| **Compa-ratio** | Base compensation divided by the grade midpoint. |
| **Range penetration** | Position of compensation within the grade range: `(base − min) / (max − min)`. |
| **Probation** | An initial employment period during which confirmation is decided. |
| **Confirmation** | The decision that probation is successfully completed and employment becomes confirmed. |
| **Leave of absence (LOA)** | An approved period of continuous absence from work, paid or unpaid, that does not end employment. |
| **Leave type** | A category of absence such as annual leave, sick leave, parental leave, or unpaid leave, with paid/unpaid treatment and unit of measure. |
| **Leave policy** | The rules that govern a leave type: eligibility, accrual rate and frequency, bands, ceiling, carry-forward, expiry, encashment, and negative-balance limit. |
| **Accrual** | Leave earned by an employee for a period of service. |
| **Accrual term** | The period over which leave accrues and at whose end carry-forward and expiry are applied, for example a calendar year or a hire anniversary year. |
| **Carry-forward** | The part of an unused balance permitted to move into the next accrual term. |
| **Expiry** | The date on which carried-forward leave is forfeited if unused. |
| **Encashment** | The conversion of unused leave into a payment without ending employment, within policy limits. |
| **Leave payout** | The payment of unused leave on termination, calculated from the available balance and a daily rate. |
| **Negative balance** | A leave balance below zero, permitted only within the configured limit and with approval. |
| **Qualifying life event** | A change in an employee's circumstances (marriage, birth, adoption, divorce, death of a dependent, relocation) that permits a benefit election change outside open enrollment. |
| **Benefit contribution** | The employee or employer amount payable for benefit coverage for a period. |
| **Continuation coverage** | Parameterized extension of benefit coverage after termination or reduction in hours, at a configured duration and premium responsibility. |
| **Requisition** | An approved request to fill one or more positions or headcount units. |
| **Offer** | A formal proposal of employment to a candidate, with compensation, grade, start date, and contingencies. |
| **Employee relations (ER) case** | A recorded grievance, disciplinary matter, investigation, or appeal involving employees. |
| **Exit checklist** | The controlled list of offboarding activities and clearances that must be completed before an employee's record is closed. |
| **Final pay input** | The HRS-supplied earnings and deduction inputs for an employee's last pay period, including prorated salary, leave payout, and notice pay where applicable. |
| **Payroll input batch** | A versioned, controlled set of earnings, hours, leave, benefit, and termination inputs supplied to payroll for one pay group and period. |
| **Labor allocation** | The distribution of an employee's labor across cost centers, departments, locations, jobs, positions, or projects, expressed as percentages and FTE. |
| **Data classification** | The sensitivity label that determines who may access a data item and for what purpose. |
| **Special category data** | Personal data revealing health, racial or ethnic origin, religious belief, trade-union membership, sexual orientation, biometric identity, or criminal records, where applicable law treats it as requiring extra protection. |
| **Legal hold** | A directive that prevents deletion or alteration of records because of an investigation, claim, or regulatory request. |
| **Retention period** | The minimum and maximum period for which a record must be kept before lawful deletion. |
| **Snapshot** | A copy of values taken at a business point in time so that later master-data changes do not rewrite the evidence. |

#### 1.6.2 Shared Conventions, Locally Restated

The following conventions are used throughout this specification. They are restated here so that the
module can be implemented without reading any other document. *(Shared definitions, locally
restated.)*

**Money.** An amount is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are
exact decimal strings; binary floating point is never used. The default scale is the ISO 4217
minor-unit scale of the currency (USD 2, EUR 2, GBP 2, JPY 0, KWD 3). Internal calculation
precision is at least six decimal places; final monetary results are rounded to the currency's
minor units. Default rounding is half-up, ties away from zero. Amounts in different currencies are
never added or compared without conversion; this module does not perform currency conversion and
records each amount in its own currency.

**Dates and effective periods.** Calendar dates are ISO 8601 `YYYY-MM-DD`; timestamps are ISO 8601
with offset. Effective periods are half-open `[effective_from, effective_to)`. A record with
`effective_from = 2026-07-01` and `effective_to = 2026-10-01` is in force on 2026-07-01 and
2026-09-30 but not on 2026-10-01. `effective_to = null` means open-ended. The reserved date
`9999-12-31` is never used; open-ended records carry `null`.

**Rates.** This module stores no exchange rates. Where a rate is referenced (for example a benefit
premium rate or an overtime multiplier), the direction and unit are stated locally. Exchange-rate
conversion is outside this module.

**Rounding.** Leave quantities are held to two decimal places (0.01 day or 0.01 hour) and rounded
half-up at each accrual, adjustment, carry-forward, expiry, encashment, and payout step. FTE is held
to four decimal places and rounded half-up. Labor-allocation percentages are held to six decimal
places. Compensation amounts follow the currency minor unit. Intermediate calculations retain at
least six decimal places.

**Identifiers.** Every owned entity has an immutable internal `id` of type `uuid`. Business-visible
numbers (employee number, position code, requisition number, case number, batch number) come from
configured sequences that are unique within their stated scope and are never reused. External
references are stored as data, not used as internal identity.

**Snapshots.** A transaction that later depends on master data stores the values in force at the
transaction's snapshot point. Compensation at hire is snapshotted on the employment; benefit
coverage at enrollment is snapshotted on the enrollment; termination settlement snapshots the leave
balance and daily rate used. Later master-data changes do not rewrite these snapshots.

**Status vocabulary.** This module uses the following status names with these meanings. Module-local
extensions are listed in §2.4.

| Status set | Values used locally |
|---|---|
| Record lifecycle | `Draft`, `Submitted`, `Approved`, `Active`, `Suspended`, `Closed`, `Cancelled`, `Rejected`, `Superseded` |
| Employee | `PendingHire`, `Active`, `OnLeave`, `Suspended`, `Terminated` |
| Employment | `Draft`, `PendingStart`, `Probation`, `Confirmed`, `OnLeave`, `Suspended`, `Terminated` |
| Assignment and position | `Planned`, `Open`, `Filled`, `Frozen`, `Ended`, `Closed` |
| Request and approval | `Draft`, `Submitted`, `Approved`, `Rejected`, `Cancelled`, `Completed` |
| Export and batch | `Draft`, `Validated`, `Exported`, `Accepted`, `Rejected`, `Reconciled`, `Superseded` |

**Data classification.** Every employee data item carries one of five labels: `PUBLIC` (publishable,
for example work location), `INTERNAL` (normal workforce administration data), `CONFIDENTIAL`
(compensation, bank details, national identifiers, performance ratings), `RESTRICTED` (disciplinary
and investigation records, medical fit-for-work outcomes, legal-hold material), and
`SPECIAL_CATEGORY` (health data, diversity data where lawful, biometric data, criminal-record data).
Access rules are defined in §3.3 and §9.1.

**Local value sets.** The module uses ISO 4217 currency codes (USD, EUR, GBP, AED, SAR, INR, JPY,
KWD), ISO 3166-1 alpha-2 country codes, ISO 639-1 language codes, and ISO 8601 dates. All other
value sets are listed in this specification: organization unit types, employment types, termination
reasons, leave units, time entry types, benefit plan types, case types, and document types. No
external code list is required.

#### 1.6.3 Effective-Dating Model

Effective dating is the backbone of the module. The following rules apply to every effective-dated
entity (`OrgUnit`, `Position`, `Assignment`, `Compensation`, `BenefitEnrollment`, `LeavePolicy`,
`LeaveBalance`, and `Employment`).

1. A versioned record has `effective_from` (required), `effective_to` (nullable), `version_number`,
   `change_reason`, `approved_by`, and `supersedes_id`.
2. For the same business key, effective periods may not overlap. At most one version is in force on
   any date.
3. Changing a current record closes the current version on the day before the new version's
   effective date (`effective_to = new_effective_from`) and creates a new version with
   `effective_from = new_effective_from`. The closed version is immutable.
4. Future-dated versions are stored immediately but are not used for operational decisions until
   their effective date. Reports and interfaces select the version in force on the requested date.
5. A correction to a past period is a new version with `change_reason = CORRECTION`, an approval
   under §9.2, and an audit record. It never overwrites the prior version. Where the correction
   changes pay, leave, or benefits already supplied to payroll, the module generates a retro input.
6. Deleting a version is not permitted. A mistakenly created future version is `Cancelled` before
   it takes effect; a version that has taken effect is corrected by a subsequent version.
7. Queries without an explicit as-of date use the current date. Services that supply payroll or
   labor allocation always carry an explicit effective date or period.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the entities below. Logical structures use the JSON notation of this project: they
describe business content, invariants, and history, not a database schema or an API payload.
Implementations may store the data differently provided the business content, invariants, effective
periods, and audit evidence are preserved.

Effective-dated entities carry `effective_from`, `effective_to`, `version_number`, `change_reason`,
`supersedes_id`, and `approved_by` as described in §1.6.3. Where a field is marked `immutable`, it
cannot change after the record is created; a new version or a new entity is required.

#### 2.1.1 Organization and Work Design

```json
{
  "name": "OrgUnit",
  "kind": "aggregate_root",
  "description": "A business unit, division, department, team, or section in the organization hierarchy. Versions are effective-dated and never overwritten.",
  "identity": ["org_unit_id"],
  "fields": [
    {"name": "org_unit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "org_unit_code", "type": "string(20)", "required": true, "immutable": true, "description": "Business-visible code, unique for all versions of the unit."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "unit_type", "type": "enum(BUSINESS_UNIT|DIVISION|DEPARTMENT|TEAM|SECTION)", "required": true},
    {"name": "parent_org_unit_id", "type": "ref(OrgUnit)", "required": false, "description": "Null only for a top-level business unit."},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "description": "Legal entity from LegalEntityView (§2.2)."},
    {"name": "location_id", "type": "ref(Location)", "required": false},
    {"name": "cost_center_code", "type": "string(32)", "required": false, "description": "Cost center from CostCenterView (§2.2) or the local dimension register."},
    {"name": "manager_employee_id", "type": "ref(Employee)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Planned|Active|Closed)", "required": true},
    {"name": "version_number", "type": "int", "required": true, "description": "Starts at 1 and increases by one per version."},
    {"name": "change_reason", "type": "enum(NEW|REORGANIZATION|RENAME|MOVE|CLOSURE|CORRECTION)", "required": true},
    {"name": "supersedes_id", "type": "ref(OrgUnit)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": true}
  ],
  "invariants": [
    "effective_to IS NULL OR effective_to > effective_from",
    "for one org_unit_code, effective periods do not overlap",
    "parent_org_unit_id <> org_unit_id",
    "the parent chain contains no cycle",
    "a unit with status Closed has no active child unit and no active position"
  ],
  "lifecycle": "Planned -> Active -> Closed; a closed unit is reopened only by a new version with change_reason = REORGANIZATION."
}
```

```json
{
  "name": "Location",
  "kind": "entity",
  "description": "A physical work location with a country, time zone, and holiday calendar.",
  "identity": ["location_id"],
  "fields": [
    {"name": "location_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "location_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "address_lines", "type": "array(string(200))", "required": true, "description": "One to four address lines."},
    {"name": "city", "type": "string(80)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true, "description": "ISO 3166-1 alpha-2."},
    {"name": "time_zone", "type": "string(64)", "required": true, "description": "IANA time-zone identifier for roster and cutoff interpretation."},
    {"name": "holiday_calendar_id", "type": "ref(HolidayCalendar)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Closed)", "required": true}
  ],
  "invariants": [
    "country_code is a valid ISO 3166-1 alpha-2 code",
    "time_zone is a valid IANA identifier",
    "a closed location has no active position and no active assignment"
  ],
  "lifecycle": "Active -> Closed; no reopening once used by an assignment."
}
```

```json
{
  "name": "JobFamily",
  "kind": "entity",
  "description": "A group of related jobs used for career paths and compensation analysis.",
  "identity": ["job_family_id"],
  "fields": [
    {"name": "job_family_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "job_family_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "description", "type": "string(500)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": ["job_family_code is unique among all job families"],
  "lifecycle": "Active -> Inactive; an inactive family cannot be assigned to a new job."
}
```

```json
{
  "name": "Job",
  "kind": "entity",
  "description": "A reusable definition of work with a family, level, allowed grades, and required competencies.",
  "identity": ["job_id"],
  "fields": [
    {"name": "job_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "job_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "title", "type": "string(120)", "required": true},
    {"name": "job_family_id", "type": "ref(JobFamily)", "required": true},
    {"name": "job_level", "type": "string(20)", "required": false, "description": "Business level label such as IC3 or M2."},
    {"name": "default_grade_id", "type": "ref(Grade)", "required": true},
    {"name": "allowed_grade_ids", "type": "array(ref(Grade))", "required": true, "min_items": 1},
    {"name": "competencies", "type": "array(object {competency_code, required_level})", "required": false},
    {"name": "required_certification_codes", "type": "array(string(32))", "required": false},
    {"name": "overtime_eligible", "type": "bool", "required": true, "description": "Whether positions of this job may receive overtime hours."},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "default_grade_id is contained in allowed_grade_ids",
    "allowed_grade_ids refer to active grades",
    "job_code is unique"
  ],
  "lifecycle": "Active -> Inactive; an inactive job cannot be used for a new position but existing positions remain valid."
}
```

```json
{
  "name": "Grade",
  "kind": "entity",
  "description": "A compensation band with a minimum, midpoint, and maximum amount in one currency.",
  "identity": ["grade_id"],
  "fields": [
    {"name": "grade_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "grade_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "min_amount", "type": "money", "required": true},
    {"name": "midpoint_amount", "type": "money", "required": true},
    {"name": "max_amount", "type": "money", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "min_amount.amount <= midpoint_amount.amount <= max_amount.amount",
    "min_amount.currency = midpoint_amount.currency = max_amount.currency",
    "effective periods for one grade_code do not overlap"
  ],
  "lifecycle": "Versions become Active on their effective date and Inactive when superseded; history is retained."
}
```

```json
{
  "name": "Position",
  "kind": "aggregate_root",
  "description": "An establishment slot with a job, grade, organization unit, location, and budgeted FTE. Positions are effective-dated.",
  "identity": ["position_id"],
  "fields": [
    {"name": "position_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "position_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "title", "type": "string(120)", "required": true},
    {"name": "job_id", "type": "ref(Job)", "required": true},
    {"name": "grade_id", "type": "ref(Grade)", "required": true},
    {"name": "org_unit_id", "type": "ref(OrgUnit)", "required": true},
    {"name": "location_id", "type": "ref(Location)", "required": true},
    {"name": "cost_center_code", "type": "string(32)", "required": true},
    {"name": "budgeted_fte", "type": "decimal(5,4)", "required": true, "description": "Approved full-time-equivalent capacity, greater than zero."},
    {"name": "filled_fte", "type": "decimal(5,4)", "required": true, "description": "Derived from active assignments; never edited directly."},
    {"name": "headcount_plan_id", "type": "ref(HeadcountPlan)", "required": false},
    {"name": "reports_to_position_id", "type": "ref(Position)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Open|Filled|Frozen|Closed)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "budgeted_fte > 0",
    "filled_fte <= budgeted_fte unless an approved overfill exists",
    "filled_fte = SUM(active primary and secondary assignment.fte on the same position)",
    "a position with filled_fte > 0 cannot be Closed",
    "status IN (Approved, Open, Filled, Frozen) implies approved_by IS NOT NULL",
    "job_id = job of the position and grade_id is contained in job.allowed_grade_ids"
  ],
  "lifecycle": "HRS-SM-004"
}
```

```json
{
  "name": "HeadcountPlan",
  "kind": "entity",
  "description": "An approved FTE budget for an organization unit over a period, used for workforce planning and overfill control.",
  "identity": ["headcount_plan_id"],
  "fields": [
    {"name": "headcount_plan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "org_unit_id", "type": "ref(OrgUnit)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "budgeted_fte", "type": "decimal(7,4)", "required": true},
    {"name": "approved_fte", "type": "decimal(7,4)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Active|Closed)", "required": true},
    {"name": "approval", "type": "object {requested_by, approved_by, approved_at, policy_id}", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "period_end > period_start",
    "budgeted_fte > 0",
    "for one org_unit and overlapping period there is at most one Active plan",
    "approved_fte IS NOT NULL when status IN (Approved, Active)"
  ],
  "lifecycle": "Draft -> Submitted -> Approved -> Active -> Closed; a revised plan is a new version and supersedes the prior version from its effective period."
}
```

#### 2.1.2 Workforce Identity and Employment

```json
{
  "name": "Person",
  "kind": "aggregate_root",
  "description": "A natural person known to the organization. Personal data is classified field by field and effective-dated where history matters.",
  "identity": ["person_id"],
  "fields": [
    {"name": "person_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "display_name", "type": "string(160)", "required": true, "classification": "INTERNAL"},
    {"name": "family_name", "type": "string(80)", "required": true, "classification": "INTERNAL"},
    {"name": "given_names", "type": "string(120)", "required": true, "classification": "INTERNAL"},
    {"name": "date_of_birth", "type": "date", "required": true, "classification": "CONFIDENTIAL"},
    {"name": "gender", "type": "enum(FEMALE|MALE|NON_BINARY|UNDISCLOSED)", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "nationality_country_code", "type": "string(2)", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "national_ids", "type": "array(object {id_type, country_code, value, issued_on, expires_on, classification})", "required": false, "description": "National identity, tax, and social-security identifiers; values are masked on display."},
    {"name": "personal_email", "type": "string(254)", "required": false, "classification": "INTERNAL"},
    {"name": "personal_phone", "type": "string(32)", "required": false, "classification": "INTERNAL"},
    {"name": "addresses", "type": "array(object {address_id, lines[], city, region, postal_code, country_code, effective_from, effective_to})", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "dependents", "type": "array(object {dependent_id, name, date_of_birth, relationship, classification, effective_from, effective_to})", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "emergency_contacts", "type": "array(object {name, relationship, phone, email})", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "work_eligibility", "type": "array(object {eligibility_id, permit_type, permit_number_masked, issuing_country_code, valid_from, valid_to, evidence_document_id, status})", "required": false, "classification": "RESTRICTED"},
    {"name": "education", "type": "array(object {institution, qualification, field_of_study, completed_on, verified})", "required": false, "classification": "INTERNAL"},
    {"name": "skills", "type": "array(object {skill_code, proficiency, last_used_on})", "required": false, "classification": "INTERNAL"},
    {"name": "privacy_consents", "type": "array(object {purpose, lawful_basis, granted_on, withdrawn_on, evidence_document_id})", "required": false, "classification": "RESTRICTED"}
  ],
  "invariants": [
    "date_of_birth < current date",
    "at least one national_id with id_type = NATIONAL_ID exists before an employment can be confirmed",
    "address effective periods do not overlap",
    "a work-eligibility record is valid only when valid_from <= valid_to and its evidence document is not void",
    "dependents are not employees of the same legal entity unless independently hired"
  ],
  "lifecycle": "Person records are never deleted while any employment exists; inactive persons are retained under the retention policy."
}
```

```json
{
  "name": "Employee",
  "kind": "aggregate_root",
  "description": "The workforce identity of a person, with a stable employee number and lifecycle status. Survives termination and rehire.",
  "identity": ["employee_id"],
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "person_id", "type": "ref(Person)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(PendingHire|Active|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "first_hire_date", "type": "date", "required": true},
    {"name": "latest_hire_date", "type": "date", "required": true},
    {"name": "latest_termination_date", "type": "date", "required": false},
    {"name": "current_employment_id", "type": "ref(Employment)", "required": false},
    {"name": "rehire_eligible", "type": "bool", "required": true},
    {"name": "rehire_reason", "type": "string(500)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "employee_number is unique across all statuses",
    "latest_hire_date >= first_hire_date",
    "latest_termination_date IS NULL OR latest_termination_date >= latest_hire_date",
    "status = Terminated implies latest_termination_date IS NOT NULL and current_employment_id IS NULL",
    "status IN (Active, OnLeave, Suspended) implies one current employment with status in (Probation, Confirmed, OnLeave, Suspended)"
  ],
  "lifecycle": "HRS-SM-001"
}
```

```json
{
  "name": "Employment",
  "kind": "aggregate_root",
  "description": "A legal employment relationship with one legal entity, including contract terms, probation, notice, and termination. Rehire creates a new employment.",
  "identity": ["employment_id"],
  "fields": [
    {"name": "employment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_name", "type": "string(200)", "required": true, "description": "Snapshot of the legal-entity name at hire; later master-data changes do not rewrite it."},
    {"name": "employment_type", "type": "enum(PERMANENT|FIXED_TERM|TEMPORARY|INTERN|APPRENTICE|CONSULTANT)", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true, "description": "Pay group from PayGroupView or the local pay-group register."},
    {"name": "work_pattern", "type": "enum(FULL_TIME|PART_TIME|CASUAL)", "required": true},
    {"name": "start_date", "type": "date", "required": true, "immutable": true},
    {"name": "end_date", "type": "date", "required": false, "description": "Fixed-term end date or agreed end date."},
    {"name": "probation_start", "type": "date", "required": false},
    {"name": "probation_end", "type": "date", "required": false},
    {"name": "probation_extension_count", "type": "int", "required": true, "default": 0},
    {"name": "confirmation_date", "type": "date", "required": false},
    {"name": "notice_period_value", "type": "int", "required": true},
    {"name": "notice_period_unit", "type": "enum(DAYS|WEEKS|MONTHS)", "required": true},
    {"name": "status", "type": "enum(Draft|PendingStart|Probation|Confirmed|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "termination_type", "type": "enum(RESIGNATION|DISMISSAL|REDUNDANCY|RETIREMENT|END_OF_CONTRACT|DEATH|OTHER)", "required": false},
    {"name": "termination_reason_code", "type": "string(32)", "required": false},
    {"name": "last_working_day", "type": "date", "required": false},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "rehire_eligible", "type": "bool", "required": false},
    {"name": "contract_amendments", "type": "array(object {amendment_id, effective_date, field_name, old_value, new_value, document_id, approved_by})", "required": false},
    {"name": "contract_document_id", "type": "ref(HRDocument)", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "end_date IS NULL OR end_date >= start_date",
    "probation_end IS NULL OR probation_end >= probation_start",
    "probation_start >= start_date",
    "confirmation_date IS NULL OR confirmation_date >= probation_end",
    "termination_date IS NULL OR termination_date >= start_date",
    "last_working_day IS NULL OR termination_date = last_working_day",
    "an employee has at most one employment in status in (PendingStart, Probation, Confirmed, OnLeave, Suspended) at any time"
  ],
  "lifecycle": "HRS-SM-002"
}
```

```json
{
  "name": "Assignment",
  "kind": "aggregate_root",
  "description": "The effective-dated placement of an employee into a position, organization unit, location, cost center, manager, and FTE. One primary assignment exists per employee per date.",
  "identity": ["assignment_id"],
  "fields": [
    {"name": "assignment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "employment_id", "type": "ref(Employment)", "required": true, "immutable": true},
    {"name": "assignment_type", "type": "enum(PRIMARY|SECONDARY)", "required": true},
    {"name": "position_id", "type": "ref(Position)", "required": true},
    {"name": "job_id", "type": "ref(Job)", "required": true, "description": "Derived from the position at the effective date."},
    {"name": "grade_id", "type": "ref(Grade)", "required": true},
    {"name": "org_unit_id", "type": "ref(OrgUnit)", "required": true},
    {"name": "location_id", "type": "ref(Location)", "required": true},
    {"name": "cost_center_code", "type": "string(32)", "required": true},
    {"name": "manager_employee_id", "type": "ref(Employee)", "required": false, "description": "Required for a primary assignment."},
    {"name": "fte", "type": "decimal(5,4)", "required": true, "description": "Contracted FTE of this assignment, greater than zero and at most 1.0."},
    {"name": "allocation_percent", "type": "decimal(9,6)", "required": true, "description": "Labor distribution share for this assignment; the employee's active shares sum to 100.000000."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Planned|Active|Ended|Cancelled)", "required": true},
    {"name": "change_reason", "type": "enum(NEW_HIRE|TRANSFER|PROMOTION|DEMOTION|LATERAL_MOVE|MANAGER_CHANGE|LOCATION_CHANGE|TYPE_CHANGE|REORGANIZATION|CORRECTION|OTHER)", "required": true},
    {"name": "version_number", "type": "int", "required": true},
    {"name": "supersedes_id", "type": "ref(Assignment)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": true}
  ],
  "invariants": [
    "0 < fte <= 1.0",
    "0 < allocation_percent <= 100.000000",
    "effective_to IS NULL OR effective_to > effective_from",
    "for one employee, effective periods of primary assignments do not overlap",
    "at most one PRIMARY assignment is in force on any date",
    "the sum of allocation_percent of active assignments per employee per date is exactly 100.000000",
    "manager_employee_id IS NOT NULL for a PRIMARY assignment",
    "manager_employee_id <> employee_id"
  ],
  "lifecycle": "HRS-SM-003"
}
```

```json
{
  "name": "Compensation",
  "kind": "aggregate_root",
  "description": "An effective-dated compensation record for an employment, including base pay, allowances, grade, currency, and approval evidence.",
  "identity": ["compensation_id"],
  "fields": [
    {"name": "compensation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "employment_id", "type": "ref(Employment)", "required": true, "immutable": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "pay_type", "type": "enum(SALARY|HOURLY)", "required": true},
    {"name": "base_amount", "type": "money", "required": true},
    {"name": "pay_frequency", "type": "enum(ANNUAL|MONTHLY|HOURLY)", "required": true},
    {"name": "allowances", "type": "array(object {allowance_code, amount, frequency, taxable})", "required": false},
    {"name": "grade_id", "type": "ref(Grade)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Active|Superseded|Rejected|Cancelled)", "required": true},
    {"name": "change_reason", "type": "enum(HIRE|PROMOTION|ANNUAL_REVIEW|MARKET_ADJUSTMENT|DEMOTION|TRANSFER|CORRECTION|OTHER)", "required": true},
    {"name": "change_percent", "type": "decimal(7,4)", "required": false, "description": "Percentage change from the prior base amount, calculated and stored for approval thresholds."},
    {"name": "approval", "type": "object {requested_by, requested_at, approved_by, approved_at, policy_id, decision_reason}", "required": false},
    {"name": "supersedes_id", "type": "ref(Compensation)", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "base_amount.amount > 0",
    "effective_to IS NULL OR effective_to > effective_from",
    "for one employee, effective periods of compensation records in status in (Approved, Active) do not overlap",
    "status = Active implies approval.approved_by IS NOT NULL and approval.approved_by <> approval.requested_by",
    "change_percent = ROUND_HALF_UP((base_amount - prior.base_amount) / prior.base_amount * 100, 4) when a prior record exists; null for a HIRE",
    "allowance currencies equal base_amount.currency"
  ],
  "lifecycle": "HRS-SM-005"
}
```

```json
{
  "name": "EmployeeBankAccount",
  "kind": "entity",
  "description": "An employee payee bank account. The full number is restricted; only a masked value is displayed after verification.",
  "identity": ["bank_account_id"],
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "account_holder_name", "type": "string(160)", "required": true},
    {"name": "bank_name", "type": "string(120)", "required": true},
    {"name": "bank_country_code", "type": "string(2)", "required": true},
    {"name": "account_number", "type": "string(34)", "required": true, "classification": "RESTRICTED", "description": "Full payee account number, stored protected; disclosed only to authorized payroll roles and to the payroll interface."},
    {"name": "account_number_masked", "type": "string(34)", "required": true, "classification": "CONFIDENTIAL", "description": "Derived display value such as **** **** 1234; never reveals more than the last four characters."},
    {"name": "iban", "type": "string(34)", "required": false, "classification": "CONFIDENTIAL"},
    {"name": "swift_bic", "type": "string(11)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "account_type", "type": "enum(CURRENT|SAVINGS)", "required": true},
    {"name": "is_primary", "type": "bool", "required": true},
    {"name": "verification_status", "type": "enum(PENDING|VERIFIED|FAILED|SUPERSEDED)", "required": true},
    {"name": "verified_by", "type": "uuid", "required": false},
    {"name": "verified_at", "type": "datetime", "required": false},
    {"name": "submitted_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "evidence_document_id", "type": "ref(HRDocument)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "change_reason", "type": "enum(NEW|EMPLOYEE_REQUEST|BANK_CHANGE|CORRECTION)", "required": true}
  ],
  "invariants": [
    "at most one account with is_primary = true per employee",
    "a verified account has verified_by, approved_by, and evidence_document_id",
    "approved_by <> submitted_by and approved_by <> verified_by",
    "effective periods for one employee and account do not overlap",
    "currency is a valid ISO 4217 code",
    "account_number_masked ends with the last four characters of account_number and reveals no other characters"
  ],
  "lifecycle": "PENDING -> VERIFIED or FAILED; a replacement account supersedes the prior account from its effective date."
}
```

#### 2.1.3 Benefits

```json
{
  "name": "BenefitPlan",
  "kind": "aggregate_root",
  "description": "A benefit plan with eligibility rules, coverage tiers, contributions, waiting period, and parameterized continuation.",
  "identity": ["benefit_plan_id"],
  "fields": [
    {"name": "benefit_plan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plan_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "plan_type", "type": "enum(MEDICAL|DENTAL|VISION|LIFE|DISABILITY|RETIREMENT|WELLNESS|OTHER)", "required": true},
    {"name": "carrier_name", "type": "string(120)", "required": false},
    {"name": "legal_entity_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "eligibility", "type": "object {employment_types[], min_fte, min_service_months, grade_ids[], country_codes[]}", "required": true},
    {"name": "waiting_period_days", "type": "int", "required": true, "description": "Calendar days after hire before coverage eligibility."},
    {"name": "coverage_tiers", "type": "array(object {tier_code, tier_name, employee_contribution, employer_contribution, coverage_amount})", "required": true, "min_items": 1},
    {"name": "continuation", "type": "object {allowed, max_months, premium_percent, eligibility_reason_codes[]}", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive|Closed)", "required": true},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "waiting_period_days >= 0",
    "every coverage tier has employee_contribution.currency = employer_contribution.currency",
    "continuation.premium_percent >= 100 when continuation.allowed = true",
    "effective_to IS NULL OR effective_to > effective_from"
  ],
  "lifecycle": "Draft -> Active -> Inactive -> Closed; changes to contributions or eligibility are new effective-dated versions."
}
```

```json
{
  "name": "BenefitEnrollment",
  "kind": "aggregate_root",
  "description": "An employee's effective-dated election of a benefit plan, including covered dependents, contributions, life event, and continuation.",
  "identity": ["benefit_enrollment_id"],
  "fields": [
    {"name": "benefit_enrollment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "employment_id", "type": "ref(Employment)", "required": true},
    {"name": "benefit_plan_id", "type": "ref(BenefitPlan)", "required": true},
    {"name": "coverage_tier_code", "type": "string(24)", "required": true},
    {"name": "covered_dependents", "type": "array(object {dependent_id, name, date_of_birth, relationship})", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Active|Terminated|Cancelled)", "required": true},
    {"name": "election_reason", "type": "enum(NEW_HIRE|OPEN_ENROLLMENT|LIFE_EVENT|CORRECTION)", "required": true},
    {"name": "life_event", "type": "object {event_type, event_date, reported_date, evidence_document_id}", "required": false},
    {"name": "employee_contribution", "type": "money", "required": true},
    {"name": "employer_contribution", "type": "money", "required": true},
    {"name": "contribution_frequency", "type": "enum(MONTHLY|PER_PAY_PERIOD|ANNUAL)", "required": true},
    {"name": "payroll_deduction_code", "type": "string(24)", "required": false},
    {"name": "continuation", "type": "object {elected, start_date, end_date, premium_amount, premium_responsibility}", "required": false},
    {"name": "approval", "type": "object {approved_by, approved_at, policy_id}", "required": false}
  ],
  "invariants": [
    "effective_to IS NULL OR effective_to > effective_from",
    "at most one enrollment in status Active exists per employee and plan on a date",
    "covered dependents exist in Person.dependents for the employee's person",
    "employee_contribution.currency = employer_contribution.currency = plan contribution currency",
    "life_event.event_date <= effective_from when election_reason = LIFE_EVENT",
    "continuation.end_date = continuation.start_date + plan.continuation.max_months - 1 day when continuation is elected"
  ],
  "lifecycle": "HRS-SM-008"
}
```

#### 2.1.4 Leave and Time

```json
{
  "name": "LeaveType",
  "kind": "entity",
  "description": "A category of absence with paid/unpaid treatment, unit of measure, statutory flag, and eligibility.",
  "identity": ["leave_type_id"],
  "fields": [
    {"name": "leave_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "leave_type_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "category", "type": "enum(ANNUAL|SICK|PARENTAL|STATUTORY|UNPAID|COMPASSIONATE|STUDY|OTHER)", "required": true},
    {"name": "unit", "type": "enum(DAYS|HOURS)", "required": true},
    {"name": "paid", "type": "bool", "required": true},
    {"name": "statutory", "type": "bool", "required": true},
    {"name": "jurisdiction_country_code", "type": "string(2)", "required": false, "description": "Set when statutory = true; the statutory rule applies only in this jurisdiction."},
    {"name": "eligibility", "type": "object {employment_types[], min_service_months, min_fte, grade_ids[]}", "required": true},
    {"name": "requires_evidence", "type": "bool", "required": true},
    {"name": "requires_approval", "type": "bool", "required": true},
    {"name": "allow_negative", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "leave_type_code is unique",
    "jurisdiction_country_code IS NOT NULL when statutory = true",
    "unit = HOURS implies the policy accrual and request quantities are hours"
  ],
  "lifecycle": "Active -> Inactive; inactive types remain valid for history and open requests."
}
```

```json
{
  "name": "LeavePolicy",
  "kind": "aggregate_root",
  "description": "The effective-dated accrual, ceiling, carry-forward, expiry, encashment, negative-balance, and payout rules for one leave type.",
  "identity": ["leave_policy_id"],
  "fields": [
    {"name": "leave_policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "leave_type_id", "type": "ref(LeaveType)", "required": true, "immutable": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "accrual_method", "type": "enum(MONTHLY|ANNUAL_UPFRONT|PER_PAY_PERIOD|NONE)", "required": true},
    {"name": "accrual_rate", "type": "decimal(7,4)", "required": false, "description": "Base rate per accrual period in the leave unit."},
    {"name": "accrual_bands", "type": "array(object {min_completed_years, max_completed_years, rate})", "required": false, "description": "Service-based rate bands; the band is selected from completed service years at the accrual date."},
    {"name": "ceiling", "type": "decimal(7,2)", "required": false, "description": "Maximum balance; no accrual is credited above it."},
    {"name": "carry_forward_max", "type": "decimal(7,2)", "required": true, "description": "Maximum days or hours carried into the next term."},
    {"name": "carry_forward_expiry_months", "type": "int", "required": true, "description": "Months after the new term start when carried leave expires; 0 means no expiry."},
    {"name": "encashment_max_per_year", "type": "decimal(7,2)", "required": true},
    {"name": "negative_limit", "type": "decimal(7,2)", "required": true, "description": "Maximum negative balance permitted; zero means none."},
    {"name": "proration_basis", "type": "enum(CALENDAR_DAYS|WORKING_DAYS)", "required": true},
    {"name": "payout_rate_basis", "type": "enum(ANNUAL_SALARY_DIV_260|MONTHLY_SALARY_DIV_21_67|CONTRACTUAL_DAILY_RATE)", "required": true},
    {"name": "approval_policy_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Superseded)", "required": true},
    {"name": "version_number", "type": "int", "required": true},
    {"name": "supersedes_id", "type": "ref(LeavePolicy)", "required": false}
  ],
  "invariants": [
    "accrual_method <> NONE implies accrual_rate > 0 OR accrual_bands is not empty",
    "accrual bands do not overlap and cover completed service from 0 upward",
    "ceiling IS NULL OR ceiling >= carry_forward_max",
    "carry_forward_max >= 0 and encashment_max_per_year >= 0 and negative_limit >= 0",
    "for one leave type, effective periods do not overlap"
  ],
  "lifecycle": "Draft -> Active -> Superseded on the effective date of a new version; the superseded version remains readable for history."
}
```

```json
{
  "name": "LeaveBalance",
  "kind": "aggregate_root",
  "description": "The balance and movement history of one leave type for one employee in one accrual term. Movements are append-only.",
  "identity": ["leave_balance_id"],
  "fields": [
    {"name": "leave_balance_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "leave_type_id", "type": "ref(LeaveType)", "required": true, "immutable": true},
    {"name": "leave_policy_id", "type": "ref(LeavePolicy)", "required": true},
    {"name": "accrual_term_start", "type": "date", "required": true},
    {"name": "accrual_term_end", "type": "date", "required": true},
    {"name": "unit", "type": "enum(DAYS|HOURS)", "required": true},
    {"name": "opening_balance", "type": "decimal(9,2)", "required": true, "description": "Carried-forward quantity available at term start after prior-term expiry."},
    {"name": "accrued_to_date", "type": "decimal(9,2)", "required": true},
    {"name": "taken_to_date", "type": "decimal(9,2)", "required": true},
    {"name": "adjustments", "type": "decimal(9,2)", "required": true, "description": "Signed manual adjustments; may be negative."},
    {"name": "encashed_to_date", "type": "decimal(9,2)", "required": true},
    {"name": "expired_to_date", "type": "decimal(9,2)", "required": true},
    {"name": "available_balance", "type": "decimal(9,2)", "required": true},
    {"name": "carry_forward_lots", "type": "array(object {lot_id, quantity, expires_on, source_term_end})", "required": false},
    {"name": "movements", "type": "array(object {movement_id, movement_type, quantity, effective_date, source_ref, reason, approved_by})", "required": true},
    {"name": "status", "type": "enum(Open|Closed)", "required": true},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "accrual_term_end >= accrual_term_start",
    "available_balance = opening_balance + accrued_to_date + adjustments - taken_to_date - encashed_to_date - expired_to_date",
    "available_balance >= -negative_limit of the active policy",
    "movement quantities are non-zero; TAKEN and ENCASHED and EXPIRED movements are positive",
    "SUM(movements.quantity grouped by movement_type) equals the corresponding field",
    "a closed balance is not changed except by an approved correction that reopens it"
  ],
  "lifecycle": "Open -> Closed at accrual-term end; reopening for correction requires HRS Director approval and an audit record."
}
```

```json
{
  "name": "LeaveRequest",
  "kind": "aggregate_root",
  "description": "A request to take leave, with dates, quantity, approval, overlap and coverage evidence.",
  "identity": ["leave_request_id"],
  "fields": [
    {"name": "leave_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "leave_type_id", "type": "ref(LeaveType)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "start_half_day", "type": "bool", "required": true},
    {"name": "end_half_day", "type": "bool", "required": true},
    {"name": "quantity", "type": "decimal(7,2)", "required": true, "description": "Working days or hours after excluding holidays and non-working days."},
    {"name": "unit", "type": "enum(DAYS|HOURS)", "required": true},
    {"name": "reason_code", "type": "string(32)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Rejected|Cancelled|Completed)", "required": true},
    {"name": "balance_at_request", "type": "decimal(9,2)", "required": true},
    {"name": "overlap_checked", "type": "bool", "required": true},
    {"name": "coverage_percent", "type": "decimal(5,2)", "required": false, "description": "Team availability after approval, used for coverage rules."},
    {"name": "retrospective", "type": "bool", "required": true},
    {"name": "approval", "type": "object {manager_employee_id, manager_decision, hr_decision, approved_by, approved_at, rejection_reason}", "required": false},
    {"name": "evidence_document_ids", "type": "array(ref(HRDocument))", "required": false},
    {"name": "cancellation_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "end_date >= start_date",
    "quantity > 0",
    "start_half_day = false when start_date = end_date and unit = HOURS",
    "status = Approved implies balance_at_request + negative_limit >= quantity",
    "an employee has no other Approved or Completed request overlapping the same dates",
    "quantity equals the working days or hours between start_date and end_date inclusive, less holidays and non-working days, adjusted for half days"
  ],
  "lifecycle": "HRS-SM-006"
}
```

```json
{
  "name": "HolidayCalendar",
  "kind": "entity",
  "description": "A published calendar of public and company holidays used to determine working days and leave quantities.",
  "identity": ["holiday_calendar_id"],
  "fields": [
    {"name": "holiday_calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calendar_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "location_ids", "type": "array(ref(Location))", "required": true},
    {"name": "holidays", "type": "array(object {holiday_date, name, is_paid, observed_date, jurisdiction})", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Published|Superseded)", "required": true},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "no two holidays in one calendar have the same observed_date",
    "observed_date is used instead of holiday_date when they differ",
    "a Published calendar is immutable; a change creates a new version"
  ],
  "lifecycle": "Draft -> Published -> Superseded; published versions remain available for historical working-day calculations."
}
```

```json
{
  "name": "Shift",
  "kind": "entity",
  "description": "A reusable shift definition with start and end times, breaks, working days, and premium conditions.",
  "identity": ["shift_id"],
  "fields": [
    {"name": "shift_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "shift_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "start_time", "type": "string(5)", "required": true, "description": "HH:MM in the location time zone."},
    {"name": "end_time", "type": "string(5)", "required": true},
    {"name": "overnight", "type": "bool", "required": true},
    {"name": "break_minutes", "type": "int", "required": true},
    {"name": "days_of_week", "type": "array(enum(MON|TUE|WED|THU|FRI|SAT|SUN))", "required": true},
    {"name": "premium_rules", "type": "array(object {premium_code, multiplier, condition})", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "end_time <> start_time",
    "overnight = true implies end_time < start_time",
    "break_minutes >= 0 and break_minutes < shift duration in minutes",
    "premium multipliers are greater than or equal to 1.0"
  ],
  "lifecycle": "Active -> Inactive; existing rosters keep the version in force on the roster date."
}
```

```json
{
  "name": "Roster",
  "kind": "aggregate_root",
  "description": "A published schedule of shifts for an organization unit or location over a period.",
  "identity": ["roster_id"],
  "fields": [
    {"name": "roster_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "roster_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "org_unit_id", "type": "ref(OrgUnit)", "required": true},
    {"name": "location_id", "type": "ref(Location)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "lines", "type": "array(object {roster_line_id, employee_id, shift_id, work_date, planned_start, planned_end, planned_hours, premium_codes[]})", "required": true},
    {"name": "status", "type": "enum(Draft|Published|Closed|Cancelled)", "required": true},
    {"name": "published_by", "type": "uuid", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "period_end >= period_start",
    "a line work_date is within the roster period",
    "an employee has at most one line per work_date",
    "planned_hours = (planned_end - planned_start - break) / 60",
    "rest between consecutive planned shifts is at least the configured minimum rest hours",
    "a Published roster is changed only by a new version with change evidence"
  ],
  "lifecycle": "Draft -> Published -> Closed; a published roster can be superseded by a new version before period end."
}
```

```json
{
  "name": "TimeSheet",
  "kind": "aggregate_root",
  "description": "An employee's time record for a period, with worked, leave, overtime, training, and travel entries and approval evidence.",
  "identity": ["timesheet_id"],
  "fields": [
    {"name": "timesheet_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "timesheet_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "employment_id", "type": "ref(Employment)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "entries", "type": "array(object {entry_id, work_date, entry_type, shift_id, start_at, end_at, hours, leave_request_id, project_code, cost_center_code, premium_codes[], note})", "required": true, "min_items": 1},
    {"name": "total_hours", "type": "decimal(7,2)", "required": true},
    {"name": "overtime_hours", "type": "decimal(7,2)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Rejected|Locked|Exported)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "lock_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "period_end >= period_start",
    "every entry work_date is within the timesheet period",
    "entries for one employee do not overlap in time",
    "entry hours <= 24 for any one date",
    "total_hours = SUM(entries.hours)",
    "entry_type IN (PAID_LEAVE, UNPAID_LEAVE) implies leave_request_id is an Approved leave request for that date",
    "status IN (Approved, Locked, Exported) implies approved_by IS NOT NULL",
    "an approved timesheet is immutable until reopened by HRS with a reason"
  ],
  "lifecycle": "HRS-SM-007"
}
```

#### 2.1.5 Performance, Learning, and Recruiting

```json
{
  "name": "PerformanceCycle",
  "kind": "aggregate_root",
  "description": "A performance period with goal-setting, review, calibration, and closure phases.",
  "identity": ["performance_cycle_id"],
  "fields": [
    {"name": "performance_cycle_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cycle_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "goal_setting_end", "type": "date", "required": true},
    {"name": "review_end", "type": "date", "required": true},
    {"name": "rating_scale", "type": "array(object {rating_code, label, value})", "required": true},
    {"name": "calibration_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Planned|GoalSetting|Review|Calibration|Closed)", "required": true}
  ],
  "invariants": [
    "period_end > period_start",
    "goal_setting_end <= review_end <= period_end",
    "rating scale values are strictly increasing",
    "a closed cycle is not reopened"
  ],
  "lifecycle": "Planned -> GoalSetting -> Review -> Calibration -> Closed; each transition is a recorded business event."
}
```

```json
{
  "name": "PerformanceReview",
  "kind": "aggregate_root",
  "description": "One employee's review in a cycle: goals, competencies, self and manager assessment, peer input, rating, calibration, development plan, and improvement plan.",
  "identity": ["performance_review_id"],
  "fields": [
    {"name": "performance_review_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "performance_cycle_id", "type": "ref(PerformanceCycle)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "manager_employee_id", "type": "ref(Employee)", "required": true},
    {"name": "goals", "type": "array(object {goal_id, description, weight, target, actual, rating})", "required": true, "min_items": 1},
    {"name": "competencies", "type": "array(object {competency_code, expected_level, assessed_level, rating})", "required": false},
    {"name": "self_assessment", "type": "string(4000)", "required": false},
    {"name": "manager_assessment", "type": "string(4000)", "required": false},
    {"name": "peer_reviews", "type": "array(object {reviewer_employee_id, rating, comments, submitted_at})", "required": false},
    {"name": "overall_rating", "type": "decimal(4,2)", "required": false},
    {"name": "calibrated_rating", "type": "decimal(4,2)", "required": false},
    {"name": "calibration_reason", "type": "string(500)", "required": false},
    {"name": "development_plan", "type": "string(2000)", "required": false},
    {"name": "improvement_plan", "type": "object {active, start_date, end_date, objectives[], outcome}", "required": false},
    {"name": "status", "type": "enum(Draft|SelfAssessment|ManagerReview|Calibrated|Finalized|Acknowledged)", "required": true},
    {"name": "employee_acknowledged_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "SUM(goals.weight) = 100.00",
    "overall_rating is within the cycle rating scale",
    "calibrated_rating IS NOT NULL implies calibration_reason IS NOT NULL",
    "status = Finalized implies manager_assessment IS NOT NULL",
    "status = Acknowledged implies employee_acknowledged_at IS NOT NULL",
    "improvement_plan.end_date > improvement_plan.start_date when active = true"
  ],
  "lifecycle": "HRS-SM-015"
}
```

```json
{
  "name": "Course",
  "kind": "entity",
  "description": "A learning course with provider, duration, cost, competencies, and certification validity.",
  "identity": ["course_id"],
  "fields": [
    {"name": "course_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "course_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "title", "type": "string(160)", "required": true},
    {"name": "provider", "type": "string(120)", "required": false},
    {"name": "category", "type": "enum(COMPLIANCE|TECHNICAL|LEADERSHIP|SAFETY|LANGUAGE|OTHER)", "required": true},
    {"name": "duration_hours", "type": "decimal(6,2)", "required": true},
    {"name": "cost", "type": "money", "required": true},
    {"name": "competency_codes", "type": "array(string(32))", "required": false},
    {"name": "mandatory_for_job_ids", "type": "array(ref(Job))", "required": false},
    {"name": "certification_validity_months", "type": "int", "required": false, "description": "Null when the course does not issue a certificate."},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "duration_hours > 0",
    "cost.amount >= 0",
    "certification_validity_months IS NULL OR certification_validity_months > 0"
  ],
  "lifecycle": "Active -> Inactive; an inactive course cannot open a new session."
}
```

```json
{
  "name": "CourseSession",
  "kind": "aggregate_root",
  "description": "A scheduled delivery of a course with capacity, instructor, location, and enrollments.",
  "identity": ["course_session_id"],
  "fields": [
    {"name": "course_session_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "session_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "course_id", "type": "ref(Course)", "required": true},
    {"name": "start_at", "type": "datetime", "required": true},
    {"name": "end_at", "type": "datetime", "required": true},
    {"name": "location_id", "type": "ref(Location)", "required": false},
    {"name": "instructor", "type": "string(120)", "required": false},
    {"name": "capacity", "type": "int", "required": true},
    {"name": "cost_center_code", "type": "string(32)", "required": false},
    {"name": "enrollments", "type": "array(object {enrollment_id, employee_id, status, enrolled_at, completed_at, score, cost, certification_id})", "required": true},
    {"name": "status", "type": "enum(Planned|Open|Full|Completed|Cancelled)", "required": true}
  ],
  "invariants": [
    "end_at > start_at",
    "capacity > 0",
    "COUNT(enrollments WHERE status IN (Enrolled, Attended)) <= capacity",
    "a session cannot be Completed while an enrollment is Enrolled without an outcome"
  ],
  "lifecycle": "Planned -> Open -> Full -> Completed or Cancelled; Completed is terminal."
}
```

```json
{
  "name": "Certification",
  "kind": "entity",
  "description": "A certification held by an employee, whether from a course, an external body, or a statutory authority.",
  "identity": ["certification_id"],
  "fields": [
    {"name": "certification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "course_id", "type": "ref(Course)", "required": false},
    {"name": "certification_code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "issuing_body", "type": "string(120)", "required": true},
    {"name": "issued_on", "type": "date", "required": true},
    {"name": "expires_on", "type": "date", "required": false},
    {"name": "jurisdiction_country_code", "type": "string(2)", "required": false},
    {"name": "status", "type": "enum(Pending|Active|Expired|Revoked)", "required": true},
    {"name": "document_id", "type": "ref(HRDocument)", "required": false}
  ],
  "invariants": [
    "expires_on IS NULL OR expires_on >= issued_on",
    "status = Expired implies expires_on <= current date",
    "certification_code and employee_id are unique for one issue date"
  ],
  "lifecycle": "Pending -> Active -> Expired or Revoked; expiry is recalculated daily from expires_on."
}
```

```json
{
  "name": "Requisition",
  "kind": "aggregate_root",
  "description": "An approved request to fill headcount, linked to a position, headcount plan, job, grade, and budget.",
  "identity": ["requisition_id"],
  "fields": [
    {"name": "requisition_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "requisition_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "position_id", "type": "ref(Position)", "required": false},
    {"name": "headcount_plan_id", "type": "ref(HeadcountPlan)", "required": false},
    {"name": "org_unit_id", "type": "ref(OrgUnit)", "required": true},
    {"name": "job_id", "type": "ref(Job)", "required": true},
    {"name": "grade_id", "type": "ref(Grade)", "required": true},
    {"name": "headcount", "type": "int", "required": true},
    {"name": "fte", "type": "decimal(5,4)", "required": true},
    {"name": "budgeted_annual_cost", "type": "money", "required": true},
    {"name": "justification", "type": "string(2000)", "required": true},
    {"name": "recruiter_employee_id", "type": "ref(Employee)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Open|OnHold|Filled|Cancelled|Closed)", "required": true},
    {"name": "approval", "type": "object {requested_by, approved_by, approved_at, policy_id}", "required": false},
    {"name": "opened_at", "type": "datetime", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "headcount > 0 and 0 < fte <= 1.0",
    "status IN (Open, Filled, Closed) implies approval.approved_by IS NOT NULL",
    "filled headcount never exceeds requisition headcount",
    "budgeted_annual_cost.amount > 0"
  ],
  "lifecycle": "HRS-SM-009"
}
```

```json
{
  "name": "Candidate",
  "kind": "aggregate_root",
  "description": "An external applicant with contact data, consent, work-eligibility status, and a retention date.",
  "identity": ["candidate_id"],
  "fields": [
    {"name": "candidate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "display_name", "type": "string(160)", "required": true},
    {"name": "email", "type": "string(254)", "required": true},
    {"name": "phone", "type": "string(32)", "required": false},
    {"name": "country_code", "type": "string(2)", "required": false},
    {"name": "work_eligibility_status", "type": "enum(UNKNOWN|VERIFIED|NOT_ELIGIBLE|PENDING_EVIDENCE)", "required": true},
    {"name": "source", "type": "enum(DIRECT|REFERRAL|AGENCY|JOB_BOARD|OTHER)", "required": false},
    {"name": "resume_document_id", "type": "ref(HRDocument)", "required": false},
    {"name": "consent", "type": "object {granted_on, withdrawn_on, retention_until, purpose}", "required": true},
    {"name": "status", "type": "enum(Active|Hired|Rejected|Withdrawn|Archived)", "required": true}
  ],
  "invariants": [
    "email is unique among active candidates",
    "consent.granted_on IS NOT NULL",
    "retention_until >= consent.granted_on",
    "a candidate with status Hired has at least one application with status Hired"
  ],
  "lifecycle": "Active -> Hired or Rejected or Withdrawn -> Archived at retention_until."
}
```

```json
{
  "name": "Application",
  "kind": "aggregate_root",
  "description": "A candidate's application to one requisition, including screening, interviews, assessments, and offer.",
  "identity": ["application_id"],
  "fields": [
    {"name": "application_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "application_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "candidate_id", "type": "ref(Candidate)", "required": true, "immutable": true},
    {"name": "requisition_id", "type": "ref(Requisition)", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Received|Screening|Interviewing|Assessment|Offer|Hired|Rejected|Withdrawn|OnHold)", "required": true},
    {"name": "applied_on", "type": "date", "required": true},
    {"name": "screening", "type": "object {score, notes, screened_by, screened_at}", "required": false},
    {"name": "interviews", "type": "array(object {interview_id, round, scheduled_at, interviewer_employee_id, mode, score, feedback, recommendation})", "required": false},
    {"name": "assessments", "type": "array(object {name, score, result, completed_on})", "required": false},
    {"name": "offer", "type": "object {offer_id, status, base_amount, grade_id, start_date, benefits_eligible, contingencies[], approval, extended_on, expires_on, responded_on, decline_reason}", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "converted_employee_id", "type": "ref(Employee)", "required": false}
  ],
  "invariants": [
    "one application per candidate and requisition",
    "status = Hired implies offer.status = Accepted and candidate.work_eligibility_status = VERIFIED and converted_employee_id IS NOT NULL",
    "offer.base_amount.currency is a valid ISO 4217 code",
    "offer.expires_on >= offer.extended_on",
    "interview scores are within the configured assessment scale"
  ],
  "lifecycle": "HRS-SM-010"
}
```

#### 2.1.6 Employee Relations, Documents, Exit, and Payroll Input

```json
{
  "name": "ERCase",
  "kind": "aggregate_root",
  "description": "A confidential grievance, disciplinary, investigation, or appeal case with findings, outcome, and appeal.",
  "identity": ["er_case_id"],
  "fields": [
    {"name": "er_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "case_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "case_type", "type": "enum(GRIEVANCE|DISCIPLINARY|INVESTIGATION|APPEAL|HARASSMENT|WHISTLEBLOWING|OTHER)", "required": true},
    {"name": "subject_employee_id", "type": "ref(Employee)", "required": true},
    {"name": "complainant_employee_id", "type": "ref(Employee)", "required": false},
    {"name": "assigned_investigator_id", "type": "ref(Employee)", "required": false},
    {"name": "confidential", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Open|UnderInvestigation|PendingDecision|Closed|Appealed|Reopened)", "required": true},
    {"name": "opened_on", "type": "date", "required": true},
    {"name": "target_close_on", "type": "date", "required": false},
    {"name": "allegations", "type": "string(4000)", "required": true},
    {"name": "findings", "type": "string(4000)", "required": false},
    {"name": "outcome", "type": "object {outcome_type, effective_date, warning_level, warning_expiry, suspension_start, suspension_end, approved_by}", "required": false},
    {"name": "appeal", "type": "object {filed_on, grounds, decided_on, decision}", "required": false},
    {"name": "legal_hold", "type": "bool", "required": true},
    {"name": "document_ids", "type": "array(ref(HRDocument))", "required": false}
  ],
  "invariants": [
    "subject_employee_id <> assigned_investigator_id",
    "status = Closed implies findings IS NOT NULL and outcome.approved_by IS NOT NULL",
    "outcome.approved_by <> assigned_investigator_id",
    "legal_hold = true prevents deletion of the case and its documents",
    "warning_expiry = outcome.effective_date + the configured duration for outcome.warning_level - 1 day when a warning is issued"
  ],
  "lifecycle": "HRS-SM-012"
}
```

```json
{
  "name": "HRDocument",
  "kind": "aggregate_root",
  "description": "A controlled HRS document or letter with template version, classification, issue, acknowledgement, retention, and legal hold.",
  "identity": ["document_id"],
  "fields": [
    {"name": "document_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "document_type", "type": "enum(CONTRACT|OFFER_LETTER|CONFIRMATION_LETTER|WARNING_LETTER|TERMINATION_LETTER|POLICY|ACKNOWLEDGEMENT|WORK_ELIGIBILITY|BANK_EVIDENCE|OTHER)", "required": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": false},
    {"name": "candidate_id", "type": "ref(Candidate)", "required": false},
    {"name": "template_id", "type": "string(32)", "required": true},
    {"name": "template_version", "type": "string(16)", "required": true},
    {"name": "issued_on", "type": "date", "required": false},
    {"name": "issued_by", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Draft|Issued|Acknowledged|Superseded|Void)", "required": true},
    {"name": "classification", "type": "enum(PUBLIC|INTERNAL|CONFIDENTIAL|RESTRICTED|SPECIAL_CATEGORY)", "required": true},
    {"name": "acknowledgement", "type": "object {acknowledged_by, acknowledged_at, method}", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "retention_until", "type": "date", "required": true},
    {"name": "legal_hold", "type": "bool", "required": true}
  ],
  "invariants": [
    "employee_id IS NOT NULL OR candidate_id IS NOT NULL OR document_type = POLICY",
    "issued_on IS NOT NULL when status IN (Issued, Acknowledged, Superseded)",
    "issued_by IS NOT NULL when status IN (Issued, Acknowledged)",
    "status = Acknowledged implies acknowledgement.acknowledged_at IS NOT NULL",
    "retention_until >= issued_on",
    "a document under legal hold is never deleted or superseded without approval"
  ],
  "lifecycle": "HRS-SM-013"
}
```

```json
{
  "name": "ExitChecklist",
  "kind": "aggregate_root",
  "description": "The controlled offboarding checklist for one termination, with owners, due dates, evidence, waivers, and final-pay readiness.",
  "identity": ["exit_checklist_id"],
  "fields": [
    {"name": "exit_checklist_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "checklist_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "ref(Employee)", "required": true, "immutable": true},
    {"name": "employment_id", "type": "ref(Employment)", "required": true, "immutable": true},
    {"name": "termination_date", "type": "date", "required": true},
    {"name": "last_working_day", "type": "date", "required": true},
    {"name": "status", "type": "enum(Initiated|InProgress|Completed|Waived|Cancelled)", "required": true},
    {"name": "items", "type": "array(object {item_code, description, owner_role, due_date, mandatory, status, completed_on, evidence_document_id, waiver_reason})", "required": true, "min_items": 1},
    {"name": "final_pay_input_status", "type": "enum(NotReady|Ready|Exported|Accepted)", "required": true},
    {"name": "rehire_eligible", "type": "bool", "required": true},
    {"name": "completed_on", "type": "date", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "last_working_day = termination_date",
    "post-exit items, such as final settlement confirmation, have due dates after the last working day and are identified in the item description",
    "status = Completed implies no item with mandatory = true and status = Pending",
    "status = Completed implies completed_on IS NOT NULL and approved_by IS NOT NULL",
    "final_pay_input_status in (Exported, Accepted) implies all mandatory final-pay items are Completed",
    "items with status = Waived have waiver_reason"
  ],
  "lifecycle": "HRS-SM-014"
}
```

```json
{
  "name": "PayrollInputBatch",
  "kind": "aggregate_root",
  "description": "A versioned, controlled set of payroll inputs for one pay group and period, with control totals and reconciliation evidence.",
  "identity": ["payroll_input_batch_id"],
  "fields": [
    {"name": "payroll_input_batch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_number", "type": "string(24)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pay_group_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "cutoff_at", "type": "datetime", "required": true},
    {"name": "status", "type": "enum(Draft|Validated|Exported|Accepted|Rejected|Reconciled|Superseded)", "required": true},
    {"name": "lines", "type": "array(object {line_id, employee_id, employment_id, employee_snapshot, payee, earnings[], deductions[], employer_contributions[], termination, leave_balance_snapshot[]})", "required": true, "min_items": 1},
    {"name": "control_totals", "type": "object {employee_count, gross_earnings, employee_deductions, employer_contributions, net_input}", "required": true},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "export_id", "type": "uuid", "required": false},
    {"name": "pr_response", "type": "object {status, accepted_at, rejected_at, errors[]}", "required": false},
    {"name": "reconciliation", "type": "object {status, variance, reconciled_by, reconciled_at, notes}", "required": false},
    {"name": "version_number", "type": "int", "required": true}
  ],
  "invariants": [
    "period_end >= period_start",
    "control_totals.employee_count = COUNT(lines)",
    "control_totals.gross_earnings = SUM(lines.earnings.amount WHERE amount IS NOT NULL)",
    "control_totals.employee_deductions = SUM(lines.deductions.amount)",
    "control_totals.employer_contributions = SUM(lines.employer_contributions.amount)",
    "control_totals.net_input = control_totals.gross_earnings - control_totals.employee_deductions",
    "an Exported batch is immutable; corrections create a new version",
    "at most one batch in status in (Validated, Exported, Accepted, Reconciled) exists per pay group and period"
  ],
  "lifecycle": "HRS-SM-016"
}
```

### 2.2 External Entity Views

The module references the following data owned by other business domains. Each view states the
minimum fields HRS relies on, the owner, the freshness expectation, and the fallback that keeps HRS
operational when the owner is absent. No peer is Required; every fallback is a production-allowed
local capability described further in §7.7.

```json
{
  "name": "LegalEntityView",
  "owner": "External organization master (legal-entity records)",
  "purpose": "Identify the legal employer for an employment, payroll batch, and labor allocation.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country_code", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when an employment is created and when a payroll batch is prepared. The employment stores legal_entity_id and legal_entity_name as a snapshot.",
  "fallback": "A local legal-entity register is maintained by HRS configuration. It must contain the same fields and effective dates; records created against the local register are reconciled if the external master later becomes available."
}
```

```json
{
  "name": "CostCenterView",
  "owner": "General-ledger dimension master or an external finance master",
  "purpose": "Validate and describe the cost center carried on positions, assignments, timesheets, and labor-allocation exports.",
  "fields": [
    {"name": "cost_center_code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "parent_cost_center_code", "type": "string(32)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Validated when a position or assignment is created or changed and when a labor-allocation export is produced.",
  "fallback": "A local dimension register stores cost-center codes, names, legal entities, and validity dates. It is maintained by HRS configuration and exported with the labor-allocation file so the consumer can validate it."
}
```

```json
{
  "name": "CurrencyView",
  "owner": "Currency master (multi-currency domain)",
  "purpose": "Confirm the currency code, minor units, and rounding mode used for compensation and benefit amounts.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when a compensation or benefit amount is created or changed.",
  "fallback": "The module embeds the ISO 4217 minor-unit table for the currencies it supports and uses half-up rounding. The embedded table is configuration, not a rate source; HRS performs no currency conversion."
}
```

```json
{
  "name": "PayGroupView",
  "owner": "Payroll",
  "purpose": "Determine the pay group, pay frequency, period boundaries, and payroll cutoff for an employment.",
  "fields": [
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "pay_group_code", "type": "string(24)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_frequency", "type": "enum(MONTHLY|SEMI_MONTHLY|BIWEEKLY|WEEKLY)", "required": true},
    {"name": "cutoff_day_offset", "type": "int", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when an employment is created and at each payroll batch.",
  "fallback": "A local pay-group register holds the same fields. HRS can create and maintain pay groups locally; the payroll input file carries the pay-group code and period so the receiver can map it."
}
```

```json
{
  "name": "PayrollRunView",
  "owner": "Payroll",
  "purpose": "Reconcile HRS payroll input batches to payroll calculation results.",
  "fields": [
    {"name": "payroll_run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Committed|Paid|Reversed|Closed)", "required": true},
    {"name": "totals", "type": "object {gross_earnings, employee_deductions, employer_contributions, net_total}", "required": false}
  ],
  "freshness": "Read after a payroll run is calculated and again after it is committed.",
  "fallback": "The payroll liaison records the payroll result totals manually against the batch; the reconciliation report uses the recorded totals and marks the source as MANUAL."
}
```

```json
{
  "name": "BankAccountView",
  "owner": "Cash and bank",
  "purpose": "Verify that an employee's payee bank is known and active before the bank details are used in payroll.",
  "fields": [
    {"name": "bank_id", "type": "uuid", "required": true},
    {"name": "bank_name", "type": "string(120)", "required": true},
    {"name": "country_code", "type": "string(2)", "required": true},
    {"name": "swift_bic", "type": "string(11)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when an employee bank account is added or changed.",
  "fallback": "A local bank directory holds bank names, countries, and BIC codes. The employee bank record is verified against the local directory and supporting evidence; the export marks verification source as LOCAL."
}
```

```json
{
  "name": "AssetCustodyView",
  "owner": "Fixed assets",
  "purpose": "Identify assets held by an employee as custodian and confirm custody clearance during offboarding.",
  "fields": [
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "description", "type": "string(200)", "required": true},
    {"name": "custodian_employee_id", "type": "uuid", "required": false},
    {"name": "custody_start_date", "type": "date", "required": false},
    {"name": "custody_end_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Transferred|Disposed|Retired)", "required": true}
  ],
  "freshness": "Read at offboarding clearance and when a custodian is assigned.",
  "fallback": "The exit checklist records a manual custody declaration signed by the employee and the asset owner. The asset list is free-text with an optional external reference; no asset master data is created in HRS."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business rule |
|---|---|---|
| `Person` — `Employee` | 1 : 0..1 | A person has at most one employee identity in this module. A person who is never hired remains a candidate or is deleted under retention policy. |
| `Employee` — `Employment` | 1 : 1..N | One employment per hire or rehire. At most one employment is active per employee at a time; a new employment is created only after the prior employment has ended. |
| `Employment` — `Assignment` | 1 : 1..N | Every employment has exactly one primary assignment while it is active, plus optional secondary assignments. |
| `Position` — `Assignment` | 1 : 0..N | A position may be filled by one full-time assignment or several part-time assignments. |
| `OrgUnit` — `Position` | 1 : 0..N | A position belongs to exactly one organization unit at a time; changes are effective-dated. |
| `OrgUnit` — `OrgUnit` | 1 : 0..N | Parent-child hierarchy; cycles are prohibited. |
| `Job` — `Position` | 1 : 0..N | A position uses exactly one job; the job must be active when the position is created. |
| `Grade` — `Position` | 1 : 0..N | A position uses one grade contained in the job's allowed grades. |
| `Employee` — `Compensation` | 1 : 1..N | Exactly one compensation record is active for an employed employee on any date. |
| `Employee` — `BenefitEnrollment` | 1 : 0..N | One active enrollment per plan per date; several plans may be active at once. |
| `BenefitPlan` — `BenefitEnrollment` | 1 : 0..N | Enrollment references the plan version in force on the coverage start date. |
| `LeaveType` — `LeavePolicy` | 1 : 1..N | One active policy per leave type per date; historical versions remain readable. |
| `Employee` — `LeaveBalance` | 1 : 0..N | One balance per leave type per accrual term. |
| `LeaveType` — `LeaveRequest` | 1 : 0..N | A request uses one leave type and the policy in force at the request start date. |
| `HolidayCalendar` — `Location` | 1 : 0..N | A location may reference one holiday calendar; a calendar may serve several locations. |
| `Shift` — `Roster` | 1 : 0..N | Roster lines reference the shift version in force on the work date. |
| `Employee` — `TimeSheet` | 1 : 0..N | One timesheet per employee per period; periods do not overlap. |
| `PerformanceCycle` — `PerformanceReview` | 1 : 0..N | One review per employee per cycle. |
| `Course` — `CourseSession` | 1 : 0..N | A session delivers one course; courses may have many sessions. |
| `CourseSession` — `Certification` | 1 : 0..N | A completed session may issue one certification per employee. |
| `Requisition` — `Application` | 1 : 0..N | One application per candidate per requisition. |
| `Candidate` — `Application` | 1 : 0..N | A candidate may apply to several requisitions. |
| `Employee` — `ERCase` | 1 : 0..N | An employee may be subject, complainant, investigator, or witness; these roles are recorded on the case. |
| `Employment` — `ExitChecklist` | 1 : 0..1 | One checklist per termination. |
| `PayrollInputBatch` — `Employee` | N : 1 | Each batch line references one employee and one employment; an employee appears at most once per batch. |

### 2.4 State Machines and Lifecycles

Each state has a business meaning. Every transition names the business event, the guard, the target
state, and the observable side effects. Terminal states are explicit. A transition is never defined
only by an interaction; it always corresponds to a recorded business decision.

#### HRS-SM-001 — Employee lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `PendingHire` | Hire becomes effective | Employment start date reached; contract acknowledged; work eligibility verified | `Active` | Employee available to payroll and reporting; `evt.hrs.employee.hired` published |
| `Active` | Leave of absence approved | LOA start date reached | `OnLeave` | Employment `OnLeave`; FTE reduced to 0 for unpaid leave; benefit continuation evaluated |
| `OnLeave` | Return from leave | Return date reached; fit-for-work evidence where required | `Active` | Employment restored to prior status; FTE restored |
| `Active` | Suspension approved | Disciplinary authority recorded | `Suspended` | Employment `Suspended`; payroll notified through batch |
| `Suspended` | Suspension lifted | Review completed | `Active` | Employment restored |
| `Active`, `OnLeave`, `Suspended` | Termination effective | Exit checklist initiated; final pay input prepared | `Terminated` | Employment terminated; assignments ended; benefits ended or continuation elected; `evt.hrs.employee.terminated` published |
| `Terminated` | Rehire becomes effective | Rehire eligible; new employment starts | `Active` | New employment and assignment created; `latest_hire_date` updated; `evt.hrs.employee.hired` published |

`Terminated` is a resting state, not a permanent one: rehire returns the same employee identity to
`Active` with a new employment. A terminated employee cannot be assigned, promoted, or enrolled.

#### HRS-SM-002 — Employment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Hire approved | All mandatory employment fields complete | `PendingStart` | Primary assignment planned; onboarding checklist created |
| `Draft` | Hire cancelled | No start date reached | `Cancelled` | Person and employee retained for audit; no payroll input |
| `PendingStart` | Start date reached, probation applies | Probation terms recorded | `Probation` | Employee `Active`; payroll input event |
| `PendingStart` | Start date reached, no probation | Contract recorded | `Confirmed` | Employee `Active`; confirmation date set |
| `Probation` | Confirmation approved | Manager recommendation and HRS approval | `Confirmed` | Confirmation date set; payroll event |
| `Probation` | Probation extended | Extension within configured maximum | `Probation` | `probation_end` extended; extension count incremented |
| `Probation`, `Confirmed` | Leave of absence approved | LOA start date reached | `OnLeave` | Prior status stored for return |
| `OnLeave` | Return from leave | Return date and evidence | previous state | Prior status restored |
| `Probation`, `Confirmed`, `OnLeave` | Suspension | Disciplinary decision | `Suspended` | Prior status stored |
| `Suspended` | Suspension lifted | Review completed | previous state | Prior status restored |
| `Probation`, `Confirmed`, `OnLeave`, `Suspended` | Termination effective | Termination approved; last working day set | `Terminated` | Final pay input prepared; exit checklist initiated, not necessarily completed |

`Terminated` and `Cancelled` are terminal for an employment. Rehire creates a new employment.

#### HRS-SM-003 — Assignment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Planned` | Effective date reached | Employment active; position has capacity | `Active` | Position `filled_fte` increased; employee org and manager updated |
| `Planned` | Change cancelled before effect | No payroll input exported | `Cancelled` | Position capacity released |
| `Active` | Superseded by a new assignment | New assignment effective on the next day | `Ended` | `effective_to` set to the new assignment's start; position capacity released |
| `Active` | Termination effective | Last working day reached | `Ended` | Assignment closed; labor allocation ends |

`Ended` and `Cancelled` are terminal. A correction to an ended assignment is a new version, not a
reopening.

#### HRS-SM-004 — Position lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Position approved | Job, grade, org unit, location, budgeted FTE valid | `Approved` | Position available for requisition or direct hire |
| `Approved` | Position opened | Requisition approved or direct hire authorized | `Open` | Vacancy visible in position control |
| `Open` | Fully filled | `filled_fte = budgeted_fte` | `Filled` | Vacancy closed |
| `Filled` | Incumbent leaves | `filled_fte < budgeted_fte` | `Open` | Vacancy reopened |
| `Open`, `Filled` | Position frozen | HRS Director approval | `Frozen` | No new assignment; incumbents remain |
| `Frozen` | Freeze lifted | Approval | `Open` or `Filled` | Position returns to prior fill state |
| `Open`, `Filled`, `Frozen` | Position closed | `filled_fte = 0`; closure approved | `Closed` | Position removed from active establishment |

`Closed` and `Draft`-cancelled positions are terminal. A position with active incumbents cannot close.

#### HRS-SM-005 — Compensation lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Submitted for approval | Amount, grade, currency, effective date valid | `Submitted` | Approval request recorded |
| `Submitted` | Approved | Approver authorized; approver <> submitter; thresholds met | `Approved` | Approval evidence stored; future-dated change visible only from its effective date |
| `Submitted` | Rejected | Approver decision | `Rejected` | Requester notified; no payroll effect |
| `Approved` | Effective date reached | This is the first compensation record or a prior active record exists | `Active` | Prior record, if any, becomes `Superseded`; `evt.hrs.compensation.changed` published |
| `Approved`, `Draft`, `Submitted` | Cancelled before effect | No payroll input exported | `Cancelled` | No effect |

`Superseded`, `Rejected`, and `Cancelled` are terminal.

#### HRS-SM-006 — Leave request lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Submitted | Dates, type, and quantity valid | `Submitted` | Approval routed to manager |
| `Submitted` | Approved | Balance sufficient or negative permitted; no overlap; coverage rule met; approver authorized | `Approved` | Balance reserved; `evt.hrs.leave.approved` published |
| `Submitted` | Rejected | Approver decision | `Rejected` | Requester notified |
| `Approved` | Leave completed | End date passed | `Completed` | Balance reduced by quantity |
| `Approved` | Cancelled | Cancellation before start date or approved cancellation | `Cancelled` | Reservation released |
| `Draft`, `Submitted` | Cancelled | Requester cancels | `Cancelled` | No effect |

`Rejected`, `Cancelled`, and `Completed` are terminal.

#### HRS-SM-007 — Timesheet lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Submitted | Entries valid; leave entries linked to approved leave | `Submitted` | Manager approval request |
| `Submitted` | Approved | Manager authority; no unresolved exception | `Approved` | Hours available for payroll |
| `Submitted` | Rejected | Manager decision | `Rejected` | Employee corrects and resubmits |
| `Rejected` | Corrected | Employee edits | `Draft` | Prior rejection reason retained |
| `Approved` | Locked | Payroll cutoff reached or batch exported | `Locked` | Timesheet immutable |
| `Locked` | Reopened | HRS authority and reason; cutoff not finally closed | `Draft` | Correction possible; payroll variance flagged |
| `Locked` | Exported | Batch accepted | `Exported` | Hours consumed by payroll input |

`Exported` is terminal. A locked timesheet is reopened only with HRS approval and a reason.

#### HRS-SM-008 — Benefit enrollment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Submitted | Eligibility satisfied; dependents valid; evidence present | `Submitted` | Approval or automatic validation |
| `Submitted` | Approved | Plan rules and life-event window satisfied | `Approved` | Contributions determined |
| `Submitted` | Rejected | Ineligible or evidence invalid | `Rejected` | Employee notified |
| `Approved` | Coverage starts | Effective date reached | `Active` | Deduction input generated |
| `Active` | Coverage ends | Termination, plan end, or waiver | `Terminated` | Contribution stops; continuation evaluated |
| `Draft`, `Submitted`, `Approved` | Cancelled | Before coverage start | `Cancelled` | No deduction |

`Terminated`, `Rejected`, and `Cancelled` are terminal.

#### HRS-SM-009 — Requisition lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Submitted | Position or headcount plan, job, grade, budget complete | `Submitted` | Approval request |
| `Submitted` | Approved | Approver authorized; headcount available or overfill approved | `Approved` | Requisition available to recruiting |
| `Submitted` | Rejected | Approver decision | `Rejected` | Requester notified |
| `Approved` | Opened | Recruiter assigned | `Open` | Applications accepted |
| `Open` | On hold | Business decision | `OnHold` | Applications retained; no new offers |
| `OnHold` | Reopened | Hold lifted | `Open` | Applications accepted |
| `Open` | Filled | Accepted offer or hire reaches requisition headcount | `Filled` | Requisition no longer accepts applications |
| `Filled` | Closed | Hire completed and position filled | `Closed` | Requisition archived |
| `Open`, `OnHold`, `Approved` | Cancelled | Business decision | `Cancelled` | No hire; headcount released |

`Filled` without closure remains open for reporting; `Closed`, `Cancelled`, and `Rejected` are
terminal.

#### HRS-SM-010 — Application and offer lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Received` | Screening starts | Candidate consent valid | `Screening` | Screener assigned |
| `Screening` | Screening passed | Score at or above threshold | `Interviewing` | Interview rounds scheduled |
| `Screening` | Screening failed | Score below threshold | `Rejected` | Reason recorded |
| `Interviewing` | Interviews completed | All required rounds scored | `Assessment` | Assessment scheduled or waived |
| `Assessment` | Offer approved | Assessment passed; offer within grade range or exception approved | `Offer` | Offer extended to candidate |
| `Offer` | Offer accepted | Work eligibility verified; contingencies cleared | `Hired` | Employee and employment created; requisition headcount updated |
| any active state | Rejected or withdrawn | Decision recorded | `Rejected` or `Withdrawn` | Candidate notified; retention clock set |
| any active state | Hold | Business decision | `OnHold` | Application retained |

Offer sub-states are `Draft -> Submitted -> Approved -> Extended -> Accepted` or `Declined`,
`Expired`, or `Withdrawn`. `Hired`, `Rejected`, and `Withdrawn` are terminal.

#### HRS-SM-011 — Performance cycle lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Planned` | Cycle opened | Dates and rating scale configured | `GoalSetting` | Goals can be created |
| `GoalSetting` | Goal setting closed | All active employees have goals with weights summing to 100 | `Review` | Self and manager reviews open |
| `Review` | Review closed | Required reviews submitted | `Calibration` | Calibration sessions scheduled |
| `Review` | Review closed without calibration | `calibration_required = false` | `Closed` | Ratings finalized |
| `Calibration` | Calibration completed | All rating changes have reasons and approval | `Closed` | Ratings locked |

`Closed` is terminal; a new cycle is created for the next period.

#### HRS-SM-012 — Employee relations case lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Open` | Investigation starts | Investigator assigned; no conflict of interest | `UnderInvestigation` | Evidence access restricted |
| `UnderInvestigation` | Investigation completed | Findings recorded | `PendingDecision` | Decision-maker assigned; investigator excluded |
| `PendingDecision` | Case closed | Outcome approved by authorized actor | `Closed` | Outcome letter issued; warning or termination applied |
| `Closed` | Appeal filed | Within appeal window and on permitted grounds | `Appealed` | Appeal reviewer assigned |
| `Appealed` | Appeal upheld | Appeal decision recorded | `Reopened` | New investigation or decision required |
| `Appealed` | Appeal dismissed | Appeal decision recorded | `Closed` | Original outcome stands |
| `Reopened` | Investigation restarts | Investigator assigned | `UnderInvestigation` | Prior findings retained |

`Closed` is terminal when no appeal is pending. A legal hold prevents deletion in every state.

#### HRS-SM-013 — HRS document lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Issued | Authorized issuer; mandatory template clauses present; content hash recorded | `Issued` | Document available to recipient; retention date set |
| `Issued` | Acknowledged | Recipient acknowledgement recorded | `Acknowledged` | Acknowledgement evidence stored |
| `Issued` | Voided | Error identified before acknowledgement | `Void` | Document removed from active use; audit retained |
| `Issued`, `Acknowledged` | Superseded | Replacement issued | `Superseded` | New document references the prior document |

`Void` and `Superseded` are terminal.

#### HRS-SM-014 — Exit checklist lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Initiated` | Work starts | Owner assigned to each item | `InProgress` | Items become actionable |
| `InProgress` | Completed | All mandatory items completed or waived with reason; approved by HRS | `Completed` | Final pay input marked ready; rehire eligibility recorded |
| `Initiated`, `InProgress` | Waived | HRS Director approval with reason | `Waived` | Termination proceeds without checklist |
| `Initiated`, `InProgress` | Cancelled | Termination cancelled | `Cancelled` | Employee remains active |

`Completed`, `Waived`, and `Cancelled` are terminal.

#### HRS-SM-015 — Performance review lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Self-assessment opened | Goals finalized | `SelfAssessment` | Employee input accepted |
| `SelfAssessment` | Self-assessment submitted | Required fields complete | `ManagerReview` | Manager input accepted |
| `ManagerReview` | Manager review submitted | All goals and competencies rated | `Calibrated` or `Finalized` | Rating calculated |
| `Calibrated` | Calibration completed | Any rating change has a reason and approval | `Finalized` | Rating locked |
| `Finalized` | Employee acknowledgement recorded | Employee has seen the outcome | `Acknowledged` | Development plan shared |

`Acknowledged` is terminal. An employee declining to acknowledge is recorded without changing the
rating.

#### HRS-SM-016 — Payroll input batch lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| `Draft` | Validated | All lines valid; control totals equal line sums; no duplicate employee | `Validated` | Batch ready for export |
| `Validated` | Exported | Export authorized; cutoff reached | `Exported` | Content hash and export ID stored; peer response awaited |
| `Exported` | Accepted by payroll | Receiver validates format, employees, and totals | `Accepted` | Acceptance evidence stored |
| `Exported` | Rejected by payroll | Receiver reports business errors | `Rejected` | Errors preserved; correction creates a new version |
| `Accepted` | Reconciled | HRS reconciles input to payroll results | `Reconciled` | Reconciliation evidence signed off |
| `Validated`, `Exported`, `Accepted` | Superseded | New version issued for the same pay group and period | `Superseded` | Prior version retained; one current version remains |

`Reconciled` and `Superseded` are terminal. A rejected batch is corrected through a new version,
never edited in place.

#### Other lifecycles

| Entity | Lifecycle |
|---|---|
| `OrgUnit` | `Planned -> Active -> Closed`. A closed unit is reopened only by a new version with a reorganization reason. |
| `HeadcountPlan` | `Draft -> Submitted -> Approved -> Active -> Closed`; revisions create versions. |
| `Certification` | `Pending -> Active -> Expired` or `Revoked`; expiry is derived daily from `expires_on`. |
| `CourseSession` | `Planned -> Open -> Full -> Completed` or `Cancelled`; `Completed` is terminal. |
| `Job`, `Grade`, `Location`, `JobFamily`, `LeaveType`, `Shift` | `Active -> Inactive`; history remains readable and existing records keep the version in force on their effective date. |
| `HolidayCalendar` | `Draft -> Published -> Superseded`; publication is a controlled version. |

### 2.5 Key Invariants

Invariants are predicates that must hold after every committed business transaction. The check
column states when enforcement occurs.

| ID | Invariant | Check |
|---|---|---|
| INV-001 | For one business key, effective periods of a versioned entity do not overlap and at most one version is in force on any date. | Entry and continuous |
| INV-002 | An employee has exactly one primary assignment in force on any date; secondary assignments do not create a second primary. | Entry and continuous |
| INV-003 | The active assignment allocation percentages of one employee sum to exactly `100.000000` on any date. | Entry, before labor-allocation export |
| INV-004 | An employee's workforce FTE is `MIN(1.0, SUM(active assignment FTE))`; concurrent assignments are counted once for headcount. | Report and export time |
| INV-005 | `position.filled_fte <= position.budgeted_fte` unless an approved overfill record exists. | Entry |
| INV-006 | At most one `Active` headcount plan exists for one organization unit and overlapping period. | Entry |
| INV-007 | An employee has at most one employment in an active state at any time. | Entry |
| INV-008 | At most one compensation record is `Active` per employee; approved future records do not overlap active or other approved records. | Entry and continuous |
| INV-009 | A compensation record becomes `Active` only after approval by an actor other than the submitter. | Approval |
| INV-010 | `available_balance = opening_balance + accrued_to_date + adjustments - taken_to_date - encashed_to_date - expired_to_date` for every leave balance. | Continuous |
| INV-011 | A leave request cannot overlap another approved or completed request for the same employee. | Approval |
| INV-012 | `timesheet.total_hours = SUM(entries.hours)` and entries within one timesheet do not overlap in time. | Submit and approval |
| INV-013 | An employee has at most one `Active` benefit enrollment per plan on any date. | Approval and continuous |
| INV-014 | A payroll input batch's control totals equal the sums of its lines: employee count, gross earnings, employee deductions, employer contributions, and net input. | Validation and export |
| INV-015 | A labor-allocation export's percentages sum to `100.000000` per employee per effective date. | Before export |
| INV-016 | `termination_date = last_working_day`; no assignment or position incumbency remains active after that date; benefit coverage ends on the plan's coverage end date and may continue only under an approved continuation. | Termination |
| INV-017 | An approved timesheet, issued document, exported batch, active compensation record, and posted leave balance are immutable; corrections are new versions. | Continuous |
| INV-018 | A document or case under legal hold is never deleted, voided, or superseded without Data Protection Officer and Compliance Officer approval. | Deletion and change |
| INV-019 | Special-category and restricted data are visible only to roles holding an approved purpose; every access is recorded. | Read |
| INV-020 | A terminated employee cannot receive a new assignment, promotion, benefit enrollment, or positive compensation change after the termination date, except an approved continuation election or a correction. | Entry |
| INV-021 | An ER case outcome is approved by an actor who is neither the investigator nor the subject. | Outcome |
| INV-022 | Every state transition in §2.4 produces an audit event with actor, time, reason, before-summary, and after-summary. | Continuous |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement is one business decision and uses the
MoSCoW priority scale: **Must** (required for go-live), **Should** (important, has a documented
workaround), **Could** (desirable), and **Won't this release** (excluded and recorded in §1.4 or
§12). Every requirement lists at least one positive and one failure acceptance criterion. Numeric
examples use the conventions of §1.6.2.

### 3.1 Organization Structure

#### HRS-FR-001 — Maintain effective-dated organization units

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner
- **Statement:** The module shall maintain organization units of type business unit, division,
  department, team, or section with a unique code, name, legal entity, parent unit, location,
  cost-center reference, manager, and effective period, and shall create a new version rather than
  overwrite an existing one when a unit is renamed, moved, or reorganized.
- **Preconditions:** The legal entity exists in LegalEntityView or in the local legal-entity
  register; the location is active on the effective date.
- **Trigger:** An organization design decision.
- **Outcome:** A new `OrgUnit` version is in force from its effective date; the prior version is
  closed on the preceding day and remains readable.
- **Rules:** HRS-BR-001, HRS-BR-002, HRS-BR-003
- **Acceptance criteria:**
  1. Given department `D100` named "Finance" in force from 2026-01-01, when a version effective
     2026-07-01 renames it to "Financial Control", then the prior version has `effective_to =
     2026-07-01`, a query as of 2026-06-30 returns "Finance", and a query as of 2026-07-01 returns
     "Financial Control".
  2. Given an existing version effective 2026-01-01 to 2026-07-01, when a new version is submitted
     with `effective_from = 2026-06-01`, then the module rejects it with HRS-E-001 and leaves the
     existing versions unchanged.
  3. Given a unit with an active child unit, when closure is requested for a date on which the child
     is still active, then the module rejects the closure with HRS-E-003.

#### HRS-FR-002 — Enforce hierarchy and reporting-line integrity

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner
- **Statement:** The module shall prevent organization hierarchies that contain a cycle, prevent a
  unit from being its own parent, and require every primary assignment to name exactly one manager
  who holds an active employment on the assignment's effective date; a secondary (matrix) manager
  may be recorded separately without creating a second primary reporting line.
- **Preconditions:** The units and employees referenced exist and are effective-dated.
- **Trigger:** Creation or change of an organization unit or assignment.
- **Outcome:** A valid hierarchy and a single primary reporting line per employee per date.
- **Rules:** HRS-BR-002, HRS-BR-005, HRS-BR-006
- **Acceptance criteria:**
  1. Given units A, B, and C where B's parent is A and C's parent is B, when A is submitted with
     parent C, then the module rejects it with HRS-E-002.
  2. Given an assignment effective 2026-07-01 whose proposed manager's employment ends 2026-06-30,
     when the assignment is submitted, then the module rejects it with HRS-E-004.
  3. Given an employee with primary manager M and secondary manager N, when the assignment is
     saved, then the primary reporting line reports to M and the matrix relationship to N is
     recorded without changing headcount or span-of-control counts.

#### HRS-FR-003 — Apply and reconstruct effective-dated organization changes

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director, HRS Administrator
- **Statement:** The module shall hold future-dated organization changes in a pending state, apply
  them only on their effective date, require approval before they take effect, and answer as-of-date
  queries for the organization structure, reporting line, position, and cost center using the
  versions in force on that date.
- **Preconditions:** The change has an effective date, a reason, and an approver under §9.2.
- **Trigger:** Approval of an organization change.
- **Outcome:** The change is visible only from its effective date; affected employees receive an
  `evt.hrs.employee.changed` event; history is reconstructable.
- **Rules:** HRS-BR-001, HRS-BR-002, HRS-BR-004
- **Interfaces:** EXT-HRS-PYR-01 (changed assignments affect the next payroll input)
- **Acceptance criteria:**
  1. Given an approved move of employee E1 from department `D100` to `D200` effective 2026-07-01,
     when the organization is queried as of 2026-06-30, then E1 appears in `D100`; when queried as
     of 2026-07-01, E1 appears in `D200`.
  2. Given a future-dated reorganization that is not yet approved, when a payroll input batch is
     prepared for a period before the effective date, then the batch uses the old organization and
     cost-center values and the unapproved change is excluded.
  3. Given a retroactive correction to an organization change that affects a period already
     supplied to payroll, when the correction is approved, then the module records the reason,
     creates a new version, and emits a retro payroll input for the affected period.

### 3.2 Job and Position Management

#### HRS-FR-004 — Maintain the job catalog and grade structure

- **Priority:** Must
- **Actors:** HRS Business Partner, Compensation and Benefits Specialist
- **Statement:** The module shall maintain job families, jobs, grades, and the competency and
  certification requirements of each job, with a default grade and a set of allowed grades, and
  shall reject a job whose default grade is not one of its allowed grades or whose allowed grades
  span different currencies.
- **Preconditions:** The job family and grades exist and are active.
- **Trigger:** Creation or revision of a job or grade.
- **Outcome:** A reusable job definition with a valid grade range and competency profile.
- **Rules:** HRS-BR-007, HRS-BR-008
- **Acceptance criteria:**
  1. Given grade G3 with a midpoint of 80,000.00 USD, when a job is created with default grade G3
     and allowed grades G2, G3, and G4, then the job is active and can be used by a position.
  2. Given a job whose default grade G5 is not contained in its allowed grades G2 to G4, when the
     job is submitted, then the module rejects it with HRS-E-003.
  3. Given grades G3 in USD and G4 in EUR, when one job is configured with both as allowed grades,
     then the module rejects the configuration with HRS-E-003 because a job's grade range must share
     one currency.

#### HRS-FR-005 — Create, change, and close positions with fill control

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Administrator, HRS Director
- **Statement:** The module shall maintain effective-dated positions with a job, grade,
  organization unit, location, cost center, and budgeted FTE; derive filled FTE from active
  assignments; reject an assignment that would make filled FTE exceed budgeted FTE unless an
  approved overfill exists; and reject closure of a position that still has active incumbents.
- **Preconditions:** The job, grade, organization unit, location, and cost center are valid on the
  position's effective date.
- **Trigger:** Workforce planning decision or hiring need.
- **Outcome:** A position in `Draft`, `Approved`, `Open`, `Filled`, `Frozen`, or `Closed` state with
  accurate filled FTE.
- **Rules:** HRS-BR-009, HRS-BR-010, HRS-BR-011
- **Acceptance criteria:**
  1. Given position `P-100` with `budgeted_fte = 1.0000` filled by assignments of 0.5000 and 0.5000,
     when a third assignment of 0.2500 is submitted, then the module rejects it with HRS-E-005
     because filled FTE would become 1.2500.
  2. Given position `P-100` with one active incumbent, when closure is requested, then the module
     rejects it with HRS-E-037 and lists the incumbents.
  3. Given an approved overfill of 0.5000 FTE for `P-100`, when a 0.5000 assignment is added, then
     the module accepts it, records the overfill approval reference, and reports filled FTE as
     1.5000 against a budget of 1.0000.

#### HRS-FR-006 — Maintain headcount plans and control overfill

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director
- **Statement:** The module shall maintain approved headcount plans by legal entity, organization
  unit, and period, and shall compare proposed hires, position creation, and assignments against
  the plan, requiring explicit HRS Director approval when the planned FTE would be exceeded.
- **Preconditions:** An active headcount plan exists for the organization unit and period, or the
  organization unit is configured as unplanned.
- **Trigger:** Hire, position creation, or assignment whose effective date falls in the plan period.
- **Outcome:** Planned FTE is respected; any overfill is approved and evidenced.
- **Rules:** HRS-BR-012, HRS-BR-013
- **Acceptance criteria:**
  1. Given a plan for department `D100` of 10.0000 FTE with 9.5000 FTE filled, when a 1.0000 FTE
     hire effective 2026-08-01 is proposed, then the module calculates a planned total of 10.5000
     FTE and requires HRS Director approval before the hire can be approved.
  2. Given the same plan without overfill approval, when the hire is submitted, then the module
     rejects it with HRS-E-006.
  3. Given an approved overfill to 11.0000 FTE, when the hire is approved, then the plan records
     10.5000 FTE filled against 11.0000 FTE approved and the approval evidence is retained.

### 3.3 Employee Master and Sensitive Data

#### HRS-FR-007 — Register a person and employee with duplicate detection

- **Priority:** Must
- **Actors:** HRS Administrator, Recruiter
- **Statement:** The module shall register a person and an employee identity with a unique employee
  number, legal name, date of birth, at least one national identifier, and contact data, and shall
  detect a probable duplicate before creating a new employee record by comparing national
  identifiers, date of birth, and normalized name.
- **Preconditions:** The hire is approved or the person is being registered for a confirmed offer.
- **Trigger:** New hire or conversion of an accepted offer.
- **Outcome:** A `Person` and `Employee` in `PendingHire` status with a unique employee number.
- **Rules:** HRS-BR-014, HRS-BR-015
- **Acceptance criteria:**
  1. Given no matching national identifier or name-and-date-of-birth combination, when a person
     "Amina Yusuf" born 1992-04-11 is registered, then a new person and employee are created with
     status `PendingHire` and a unique employee number.
  2. Given an existing employee with national identifier `AE-784-1992-004411`, when a second record
     with the same identifier is submitted, then the module blocks creation with HRS-E-007 and shows
     the existing employee as a probable match.
  3. Given a person with the same name but a different date of birth and no matching national
     identifier, when the record is submitted, then the module creates the record but flags it for
     duplicate review.

#### HRS-FR-008 — Maintain personal, contact, dependent, and emergency data with history

- **Priority:** Must
- **Actors:** Employee, HRS Administrator, HRS Business Partner
- **Statement:** The module shall maintain personal, contact, address, dependent, and emergency
  contact data with effective dates where history matters, shall preserve prior values, and shall
  require evidence and HRS approval for changes to national identifiers, date of birth, and
  dependents used for benefits.
- **Preconditions:** The person and employee exist.
- **Trigger:** Employee request, statutory document, or HRS correction.
- **Outcome:** Updated person data with history, evidence, and classification labels.
- **Rules:** HRS-BR-016, HRS-BR-017
- **Acceptance criteria:**
  1. Given an employee with address A effective 2025-01-01, when a new address B effective
     2026-08-01 is recorded, then address A remains queryable for dates before 2026-08-01 and
     address B is current from 2026-08-01.
  2. Given a request to change a national identifier with no supporting document, when the change
     is submitted, then the module rejects it with HRS-E-009 until evidence is attached.
  3. Given a dependent added for benefit coverage, when the dependent's date of birth is later than
     the employee's date of birth minus 16 years and the relationship is CHILD, then the module
     accepts the dependent but flags the record for verification.

#### HRS-FR-009 — Classify employee data and enforce access by role and purpose

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, Compliance Officer, Data Protection Officer
- **Statement:** The module shall assign a data classification to every employee data item,
  restrict access to `CONFIDENTIAL`, `RESTRICTED`, and `SPECIAL_CATEGORY` data to roles with a
  recorded business purpose, mask restricted values on display and export, and record every access
  to restricted data in the audit trail.
- **Preconditions:** Roles and classifications are configured as in §9.1 and §10.
- **Trigger:** A read, change, or export of employee data.
- **Outcome:** Access is permitted or denied according to role, classification, and purpose; the
  attempt is logged.
- **Rules:** HRS-BR-018, HRS-BR-019
- **Acceptance criteria:**
  1. Given a line manager, when the manager requests a team member's compensation record labelled
     `CONFIDENTIAL`, then the module denies access with HRS-E-009 and records the attempt.
  2. Given a Compensation and Benefits Specialist with an approved compensation purpose, when the
     same record is requested, then the module returns it and logs the access.
  3. Given an export of employee data that includes bank account numbers and national identifiers,
     when the export is produced for a role without `RESTRICTED` access, then the module masks the
     values and records the export.

#### HRS-FR-010 — Maintain employee bank accounts with controlled change

- **Priority:** Must
- **Actors:** Employee, HRS Administrator, Payroll Liaison
- **Statement:** The module shall store employee payee bank accounts, display only a masked account
  number after verification, require supporting evidence and approval by a second actor for a
  change of bank details, and designate at most one primary account per employee.
- **Preconditions:** The employee has an active employment and a valid work eligibility record.
- **Trigger:** New bank account, bank change, or correction.
- **Outcome:** A verified or pending bank account with masked display and change evidence.
- **Rules:** HRS-BR-020, HRS-BR-021
- **Interfaces:** EXT-HRS-CSB-01 (bank verification), EXT-HRS-PYR-01 (bank details in payroll input)
- **Acceptance criteria:**
  1. Given an employee with no bank account, when account ending 4411 at "Example Bank" is added
     with evidence, then the account is stored as `PENDING`, the masked value `**** **** 4411` is
     displayed, and the full value is visible only to authorized payroll roles.
  2. Given a request to replace the primary account, when the same actor who submitted the change
     also approves it, then the module rejects the approval with HRS-E-011.
  3. Given a verified primary account and a new account added as primary, when the change is
     approved effective 2026-09-01, then the old account becomes non-primary from that date and the
     payroll input for September carries the new account.

#### HRS-FR-011 — Maintain work eligibility and statutory identifiers

- **Priority:** Must
- **Actors:** HRS Administrator, Compliance Officer
- **Statement:** The module shall record work-eligibility permits and statutory identifiers with
  issuing country, validity dates, evidence, and status, shall alert HRS before expiry, and shall
  block hire, confirmation, or a new assignment when work eligibility is missing or expired.
- **Preconditions:** The person and employee exist.
- **Trigger:** Hire, confirmation, assignment change, permit renewal, or expiry monitoring.
- **Outcome:** A current work-eligibility record; blocked or flagged transactions where evidence is
  insufficient.
- **Rules:** HRS-BR-022, HRS-BR-023
- **Acceptance criteria:**
  1. Given a permit valid to 2026-12-31, when the employee is confirmed on 2026-10-01, then
     confirmation succeeds because the permit is valid on that date.
  2. Given a permit that expired on 2026-08-31, when a new assignment effective 2026-09-15 is
     submitted, then the module rejects the assignment with HRS-E-010.
  3. Given a permit expiring within 90 days, when the daily expiry check runs, then an alert is
     raised to HRS and the Compliance Officer, and the employee record is flagged as "expiring".

### 3.4 Employment Lifecycle

#### HRS-FR-012 — Hire or rehire an employee

- **Priority:** Must
- **Actors:** HRS Administrator, Recruiter, HRS Business Partner
- **Statement:** The module shall convert an accepted offer or an approved direct hire into an
  employment with a start date, legal entity, pay group, employment type, work pattern, probation
  terms, contract document, and one primary assignment, and shall create a new employment for a
  rehire without reopening the terminated employment.
- **Preconditions:** The offer is accepted or the hire is approved; the candidate's work eligibility
  is verified; the position has capacity and the headcount plan is not exceeded without approval.
- **Trigger:** Hire approval or accepted offer.
- **Outcome:** Employee in `PendingHire`, employment in `PendingStart`, primary assignment in
  `Planned`, onboarding checklist initiated, and `evt.hrs.employee.hired` published on the start date.
- **Rules:** HRS-BR-024, HRS-BR-025
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given an accepted offer with start date 2026-08-01 and a verified work-eligibility record,
     when the hire is approved on 2026-07-20, then the employee is `PendingHire`, the employment is
     `PendingStart`, the primary assignment is `Planned` from 2026-08-01, and the contract is
     issued before the start date.
  2. Given a former employee whose `rehire_eligible = false`, when a rehire is attempted, then the
     module rejects it with HRS-E-012.
  3. Given a rehire effective 2026-10-01 for an employee terminated 2025-06-30, when the hire is
     approved, then a new employment is created, the employee number is retained, prior service is
     available for service-length rules, and the benefit waiting period restarts unless the
     configured rehire rule preserves it.

#### HRS-FR-013 — Record employment contract terms and probation

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner
- **Statement:** The module shall record the contract type, fixed-term end date, work pattern,
  notice period and unit, probation start and end, and the contract document, and shall derive the
  probation end date from the probation months using an inclusive end-date convention.
- **Preconditions:** The employment exists.
- **Trigger:** Hire or contract amendment.
- **Outcome:** Contract terms recorded; probation end, notice period, and document reference set.
- **Rules:** HRS-BR-026
- **Acceptance criteria:**
  1. Given a hire on 2026-08-01 with a three-month probation, when the contract is recorded, then
     `probation_end = 2026-10-31` (start plus three months minus one day).
  2. Given a fixed-term end date of 2027-07-31 and a start date of 2026-08-01, when the contract is
     recorded, then the end date is accepted and an expiry alert is set 90 days before 2027-07-31.
  3. Given a fixed-term end date before the start date, when the contract is submitted, then the
     module rejects it with HRS-E-036.

#### HRS-FR-014 — Confirm or extend probation

- **Priority:** Must
- **Actors:** Line Manager, HRS Business Partner, HRS Administrator
- **Statement:** The module shall record a confirmation decision or a probation extension before the
  probation end date, allow at most one extension within the configured maximum, apply the
  configured auto-confirmation rule when no decision is recorded, and issue a confirmation or
  extension letter.
- **Preconditions:** The employment is in `Probation`.
- **Trigger:** Manager recommendation before probation end, or the probation end date.
- **Outcome:** Employment in `Confirmed`, or `Probation` with an extended end date and evidence.
- **Rules:** HRS-BR-027
- **Acceptance criteria:**
  1. Given probation ending 2026-10-31 and a manager confirmation recommendation on 2026-10-15,
     when HRS approves, then the employment becomes `Confirmed` effective 2026-11-01 and a
     confirmation letter is issued.
  2. Given a probation already extended once from 2026-10-31 to 2027-01-31, when a second extension
     is submitted, then the module rejects it with HRS-E-014.
  3. Given no decision by 2026-10-31 and `auto_confirm = true`, when the end date passes, then the
     employment becomes `Confirmed` effective 2026-11-01 and the automatic decision is recorded
     with its configuration source.

#### HRS-FR-015 — Change an employee's assignment

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Administrator, Line Manager, HRS Director
- **Statement:** The module shall apply an effective-dated assignment change covering transfer,
  promotion, demotion, lateral move, manager change, location change, cost-center change, or
  employment-type change by closing the current assignment on the day before the effective date and
  creating a new assignment, while enforcing position capacity, one primary assignment, and an
  allocation total of exactly 100 percent.
- **Preconditions:** The new position is open and has capacity; the employee is active; work
  eligibility is valid; any required compensation change is approved.
- **Trigger:** Approved transfer, promotion, demotion, or organization change.
- **Outcome:** New assignment in force from the effective date; prior assignment `Ended`; position
  filled FTE, manager, org unit, and cost center updated; payroll input event emitted.
- **Rules:** HRS-BR-028
- **Interfaces:** EXT-HRS-PYR-01, EXT-HRS-GNL-01
- **Acceptance criteria:**
  1. Given a promotion effective 2026-07-01, when the change is approved, then the old assignment
     has `effective_to = 2026-07-01`, the new assignment has `effective_from = 2026-07-01`, and a
     query as of 2026-06-30 shows the old job and grade while a query as of 2026-07-01 shows the
     new ones.
  2. Given a primary assignment at 70 percent allocation and a proposed secondary assignment at 40
     percent, when the secondary assignment is submitted, then the module rejects it with HRS-E-015
     because the active allocation total would be 110 percent.
  3. Given a manager-only change effective 2026-09-01 with no change to position or pay, when the
     change is approved, then a new assignment version records the new manager, the position and
     compensation remain unchanged, and the reporting line as of 2026-09-01 reflects the new
     manager.

#### HRS-FR-016 — Start and return from a leave of absence

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, Line Manager
- **Statement:** The module shall record a paid or unpaid leave of absence with a start date, an
  expected end date, a leave reason, and any statutory basis; set the employee and employment to
  `OnLeave`; set FTE to zero for unpaid leave; preserve benefit continuation eligibility; and
  process the return with a return date and any required fit-for-work evidence.
- **Preconditions:** The employee is `Active` or `Suspended`; the leave type is eligible; evidence
  is attached where required.
- **Trigger:** Approved leave of absence or return.
- **Outcome:** Employee and employment `OnLeave` for the leave period; an effective-dated
  assignment FTE change; payroll input reflecting paid or unpaid absence; return restores the prior
  state.
- **Rules:** HRS-BR-029
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given an unpaid leave of absence from 2026-05-01 to 2026-08-31, when it is approved, then the
     employee is `OnLeave`, the primary assignment FTE for the period is 0.0000, the payroll input
     for May through August carries unpaid absence, and the expected return date is 2026-09-01.
  2. Given the same leave and a return on 2026-07-15, when the return is processed, then the leave
     ends on 2026-07-15, FTE is restored from 2026-07-16, and leave accrual for the period is
     recalculated and adjusted.
  3. Given a return that requires fit-for-work evidence and no evidence is attached, when the
     return is submitted, then the module blocks the return with HRS-E-010 and keeps the employee
     `OnLeave`.

#### HRS-FR-017 — Terminate employment or process retirement

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director, Line Manager, HRS Administrator
- **Statement:** The module shall record a termination or retirement with a termination type,
  reason code, notice period, last working day, and termination date; calculate the last working
  day from the notice period; verify retirement eligibility against the configured age and service
  requirements; and initiate the exit checklist and final-pay inputs.
- **Preconditions:** The employment is active; the termination date is not earlier than the start
  date; required approvals are recorded.
- **Trigger:** Resignation, dismissal, redundancy, retirement, end of contract, death, or other
  termination decision.
- **Outcome:** Employment `Terminated`; assignments ended; benefits ended or continuation elected;
  exit checklist initiated; `evt.hrs.employee.terminated` published.
- **Rules:** HRS-BR-030
- **Interfaces:** EXT-HRS-PYR-01, EXT-HRS-FAS-01
- **Acceptance criteria:**
  1. Given a resignation received 2026-09-01 with a 30-day notice period, when the termination is
     approved, then the last working day and termination date are 2026-09-30.
  2. Given retirement eligibility of age 60 with 10 completed years of service, when an employee
     aged 58 with 12 years of service is submitted for retirement, then the module rejects it with
     HRS-E-036.
  3. Given a termination date earlier than the employment start date, when the termination is
     submitted, then the module rejects it with HRS-E-036.

### 3.5 Compensation

#### HRS-FR-018 — Record effective-dated compensation

- **Priority:** Must
- **Actors:** Compensation and Benefits Specialist, HRS Business Partner, HRS Administrator
- **Statement:** The module shall record an effective-dated compensation record with base amount,
  pay type, pay frequency, currency, allowances, grade, and change reason, maintain exactly one
  active record per employee, and reject overlapping periods for the same employee.
- **Preconditions:** The employment is active or pending; the grade is active; the currency is
  supported.
- **Trigger:** Hire, promotion, annual review, market adjustment, demotion, transfer, or correction.
- **Outcome:** A `Draft` compensation record that can be submitted for approval; no payroll effect
  until approved and effective.
- **Rules:** HRS-BR-031
- **Acceptance criteria:**
  1. Given an active annual salary of 60,000.00 USD from 2026-01-01, when a new salary of
     66,000.00 USD effective 2026-07-16 is recorded and approved, then the prior record has
     `effective_to = 2026-07-16` and a query as of 2026-07-15 returns 60,000.00 while a query as of
     2026-07-16 returns 66,000.00.
  2. Given an existing record effective 2026-01-01 to 2026-07-16, when a new record effective
     2026-06-01 is submitted, then the module rejects it with HRS-E-017.
  3. Given a base amount of 0.00 or a negative allowance, when the record is submitted, then the
     module rejects it as invalid and does not create an active record.

#### HRS-FR-019 — Approve compensation changes with segregation of duties

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director, Compensation and Benefits Specialist
- **Statement:** The module shall route a submitted compensation change to an approver authorized by
  the configured approval matrix, reject approval by the submitter or by an actor without sufficient
  authority, apply the percentage threshold that determines whether HRS Director approval is
  required, and activate the change only on its effective date.
- **Preconditions:** The compensation record is `Submitted`; the approval policy is configured.
- **Trigger:** Submission of a compensation change.
- **Outcome:** `Approved`, `Rejected`, or `Cancelled` record with approval evidence; active
  compensation changes only from the effective date.
- **Rules:** HRS-BR-032
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a 10.00 percent increase submitted by an HRS Business Partner, when the same HRS Business
     Partner approves it, then the module rejects the approval with HRS-E-018.
  2. Given a 12.00 percent increase and a configured threshold of 10.00 percent for HRS Director
     approval, when only an HRS Business Partner approves, then the module rejects the approval with
     HRS-E-018 and keeps the record `Submitted`.
  3. Given a change effective 2026-08-01 approved on 2026-09-05, when the effective date is in a
     payroll period already supplied, then the module records it as a retroactive change and emits
     a retro input for August.

#### HRS-FR-020 — Validate compensation against grade range and calculate compa-ratio

- **Priority:** Should
- **Actors:** Compensation and Benefits Specialist, HRS Business Partner
- **Statement:** The module shall compare base compensation with the grade minimum, midpoint, and
  maximum, calculate compa-ratio and range penetration, apply the configured block-or-warn mode for
  out-of-range amounts, and require an approved exception when the mode blocks.
- **Preconditions:** The grade has a valid minimum, midpoint, and maximum in the same currency as
  the compensation.
- **Trigger:** Compensation submission or grade change.
- **Outcome:** Compa-ratio and range penetration stored with the record; out-of-range amounts
  blocked or flagged with an exception.
- **Rules:** HRS-BR-033, HRS-CALC-006, HRS-CALC-007
- **Acceptance criteria:**
  1. Given base compensation of 72,000.00 USD and a grade midpoint of 80,000.00 USD, when the record
     is validated, then compa-ratio is 0.9000 (90.00 percent).
  2. Given the same grade with a minimum of 60,000.00 and a maximum of 100,000.00, when range
     penetration is calculated, then it is 0.3000 (30.00 percent) because
     `(72,000.00 - 60,000.00) / (100,000.00 - 60,000.00) = 0.3000`.
  3. Given a proposed base of 105,000.00 against a maximum of 100,000.00 and a configured mode of
     `BLOCK`, when the record is submitted without an approved exception, then the module rejects it
     with HRS-E-019.

#### HRS-FR-021 — Protect compensation confidentiality and provide history

- **Priority:** Must
- **Actors:** Employee, Compensation and Benefits Specialist, HRS Business Partner, Auditor
- **Statement:** The module shall treat compensation amounts and grades as `CONFIDENTIAL`, allow an
  employee to view their own current and historical compensation, restrict other access to approved
  roles and purposes, record every access, and provide an as-of-date compensation history with the
  approver, effective date, and change reason for each record.
- **Preconditions:** The employee and compensation records exist.
- **Trigger:** Compensation inquiry, history request, or export.
- **Outcome:** Authorized users see complete history; unauthorized users see a denial and the
  attempt is audited.
- **Rules:** HRS-BR-034
- **Acceptance criteria:**
  1. Given an employee with two compensation records, when the employee views their own history,
     then both records are returned with effective dates and change reasons, and no other employee's
     data is visible.
  2. Given a line manager without a compensation purpose, when the manager requests a team member's
     compensation history, then the module denies access with HRS-E-009.
  3. Given an export requested by an auditor with read-only compensation purpose, when the export is
     produced, then the amounts are included, the export is watermarked with the requester and
     purpose, and the access is recorded.

### 3.6 Benefits

#### HRS-FR-022 — Maintain benefit plans and eligibility rules

- **Priority:** Must
- **Actors:** Compensation and Benefits Specialist, HRS Director, HRS Administrator
- **Statement:** The module shall maintain effective-dated benefit plans with plan type, carrier,
  legal entities, eligibility by employment type, minimum FTE, minimum service, grade, and country,
  a waiting period, coverage tiers with employee and employer contributions, and parameterized
  continuation rules.
- **Preconditions:** The legal entities and grades referenced exist.
- **Trigger:** Plan design or annual renewal.
- **Outcome:** An active plan version with eligibility, contribution, and continuation rules.
- **Rules:** HRS-BR-035
- **Acceptance criteria:**
  1. Given a medical plan with a 30-day waiting period and a minimum FTE of 0.5000, when a 20-hour
     employee (0.5000 FTE) is evaluated, then the employee is eligible; a 16-hour employee (0.4000
     FTE) is not eligible.
  2. Given a plan version effective 2026-01-01 and a renewal version effective 2027-01-01, when an
     enrollment starts coverage on 2026-11-01, then the enrollment uses the 2026 contribution
     amounts and the 2027 version applies only to coverage starting on or after 2027-01-01.
  3. Given a coverage tier whose employee contribution currency differs from its employer
     contribution currency, when the plan is submitted, then the module rejects it with HRS-E-003.

#### HRS-FR-023 — Enroll employees and dependents, including life events

- **Priority:** Must
- **Actors:** Employee, HRS Administrator, Compensation and Benefits Specialist
- **Statement:** The module shall enroll an eligible employee and covered dependents during new-hire
  enrollment, annual open enrollment, or within the configured window after a qualifying life event,
  determine the coverage start date from the waiting period and the event date, require evidence
  where the plan or event requires it, and reject duplicate active enrollments.
- **Preconditions:** The employee is eligible under the plan version in force on the coverage start
  date; dependents are recorded on the person.
- **Trigger:** New hire, open enrollment, or reported qualifying life event.
- **Outcome:** An enrollment in `Submitted` or `Active` state with coverage dates, dependents, and
  evidence; payroll deduction input from the coverage start date.
- **Rules:** HRS-BR-036, HRS-BR-037
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a hire on 2026-04-16, a plan waiting period of 30 days, and monthly coverage start on the
     first day of the following month, when the employee enrolls, then eligibility is reached on
     2026-05-16 and coverage starts on 2026-06-01.
  2. Given the birth of a child on 2026-06-15 reported on 2026-06-20, when the life-event
     enrollment is submitted within the 30-day window, then the dependent is added and coverage is
     effective 2026-06-15.
  3. Given a life event reported 47 days after the event date with a 30-day window and no approved
     exception, when the enrollment is submitted, then the module rejects it with HRS-E-031.
  4. Given an existing active enrollment in the same plan, when a second active enrollment is
     submitted without a qualifying event, then the module rejects it with HRS-E-032.

#### HRS-FR-024 — Calculate contributions and produce payroll deduction inputs

- **Priority:** Must
- **Actors:** Compensation and Benefits Specialist, Payroll Liaison
- **Statement:** The module shall calculate employee and employer benefit contributions from the
  plan tier in force, prorate a partial coverage month by calendar days, apply the pre-tax or
  post-tax treatment of the plan, carry unpaid contributions as arrears, and include the resulting
  deductions and employer contributions in the payroll input batch.
- **Preconditions:** An active enrollment exists for the coverage period.
- **Trigger:** Payroll cutoff or coverage change.
- **Outcome:** Contribution amounts and payroll input lines; arrears tracked when a contribution is
  not deducted.
- **Rules:** HRS-BR-038, HRS-CALC-008
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a full-month employee contribution of 120.00 USD and employer contribution of 300.00 USD,
     when coverage starts on 2026-06-15 in a 30-day month, then the prorated employee contribution
     is 64.00 and the employer contribution is 160.00, because each is multiplied by 16/30.
  2. Given a terminated employee whose coverage ends on 2026-09-30, when the September batch is
     produced, then the full September employee contribution of 75.00 and employer contribution of
     112.50 are included.
  3. Given an employee contribution that could not be deducted because net pay was insufficient,
     when the next batch is produced, then the unpaid amount appears as arrears and is included in
     the employee deductions total.

#### HRS-FR-025 — Terminate, continue, or waive benefits

- **Priority:** Must
- **Actors:** Compensation and Benefits Specialist, HRS Administrator, Employee
- **Statement:** The module shall end benefit coverage on the plan's coverage end date, which is
  either the termination date or the end of the termination month as configured for the plan, unless
  continuation is elected; calculate continuation duration and premium from the plan's parameterized
  rules; record the employee's election or waiver; and provide the resulting contribution input to
  payroll and the continuation notice to the employee.
- **Preconditions:** The employment is terminating or the employee's hours or eligibility change.
- **Trigger:** Termination, reduction in hours, or plan eligibility change.
- **Outcome:** Coverage terminated or continued with dates, premium, and responsibility recorded.
- **Rules:** HRS-BR-039, HRS-CALC-008
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a termination on 2026-09-30, when coverage is terminated without continuation, then the
     coverage end date is 2026-09-30 and the October payroll input contains no contribution for the
     plan.
  2. Given a total monthly premium of 420.00 USD and a continuation rule of 18 months at 102 percent,
     when the employee elects continuation, then the monthly continuation premium is 428.40
     (420.00 × 1.02) for 18 months beginning 2026-10-01 and ending 2028-03-31.
  3. Given an employee who neither elects nor waives continuation within the configured window, when
     the window closes, then the module records a deemed waiver, terminates coverage, and retains
     the notice evidence.

### 3.7 Leave and Absence

#### HRS-FR-026 — Maintain leave types, policies, accrual rules, and eligibility

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, Compliance Officer
- **Statement:** The module shall maintain leave types and effective-dated leave policies with
  accrual method, rate or service-based bands, unit of measure, ceiling, carry-forward maximum,
  carry-forward expiry, encashment maximum, negative-balance limit, proration basis, payout-rate
  basis, eligibility, evidence requirements, and approval policy, and shall parameterize statutory
  leave by jurisdiction and effective date.
- **Preconditions:** The leave type and approval policy exist.
- **Trigger:** Policy design, annual review, or statutory change.
- **Outcome:** An active leave policy that governs accrual, balances, requests, and payouts.
- **Rules:** HRS-BR-040, HRS-BR-041
- **Acceptance criteria:**
  1. Given a monthly policy of 1.7500 days with bands 0–4 completed years at 1.7500, 5–9 years at
     2.0000, and 10 or more years at 2.2500, when the policy is activated, then the bands are
     accepted and a new hire accrues at 1.7500 until the fifth service anniversary.
  2. Given a statutory maternity leave type of 90 calendar days in jurisdiction `AE` effective
     2026-01-01 with 12 weeks paid, when the policy is activated, then the jurisdiction, effective
     date, duration, and paid weeks are recorded as configuration and requests are validated against
     them.
  3. Given accrual bands 0–4 and 4–9, when the policy is submitted, then the module rejects it with
     HRS-E-003 because the bands overlap at four completed years.

#### HRS-FR-027 — Accrue leave and maintain balances

- **Priority:** Must
- **Actors:** HRS Administrator, Payroll Liaison
- **Statement:** The module shall accrue leave on each configured accrual date, prorate the first
  and last accrual period for hire and termination by the policy's proration basis, reduce accrual
  for unpaid leave where the policy requires it, cap the balance at the policy ceiling, apply
  service-band changes from the accrual date on which the higher band is reached, and record every
  movement in the balance history.
- **Preconditions:** The employee has an eligible balance and an active policy.
- **Trigger:** Accrual date, hire, termination, leave of absence, return, or approved adjustment.
- **Outcome:** Updated `LeaveBalance` with movement records and a recalculated available balance.
- **Rules:** HRS-BR-042, HRS-BR-043, HRS-CALC-001, HRS-CALC-002, HRS-ALG-002
- **Acceptance criteria:**
  1. Given a monthly accrual of 1.7500 days and a hire on 2026-03-16, when March, April, and May are
     accrued and 2.00 days are taken in May, then the March accrual is 0.90 (1.7500 × 16/31 =
     0.9032, rounded to 0.90), April and May accrue 1.75 each, and the balance at 2026-05-31 is
     2.40.
  2. Given a balance of 24.60 days before a November accrual of 1.75 days and a ceiling of 25.00
     days, when the accrual runs, then only 0.40 days are credited and the balance becomes 25.00.
  3. Given a termination on 2026-09-15 and a monthly accrual of 1.75 days, when the final accrual
     runs, then September accrues 0.88 days (1.75 × 15/30 = 0.875, rounded half-up to 0.88).

#### HRS-FR-028 — Carry forward, expire, and encash leave

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, Compensation and Benefits Specialist
- **Statement:** The module shall at the end of each accrual term carry forward at most the policy
  maximum, forfeit the excess, create carry-forward lots with an expiry date, consume expiring lots
  before current-term accruals, expire unused carried leave on the expiry date, allow encashment up
  to the policy maximum, and calculate a termination payout from the available balance.
- **Preconditions:** The accrual term is ending or the employment is terminating.
- **Trigger:** Accrual-term close, encashment request, or termination.
- **Outcome:** New-term opening balance, forfeiture and expiry records, encashment payment input, or
  termination payout input.
- **Rules:** HRS-BR-044, HRS-BR-045, HRS-BR-046, HRS-CALC-003, HRS-CALC-004, HRS-ALG-003
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a balance of 8.40 days at 2026-12-31, a carry-forward maximum of 5.00 days, and a
     three-month expiry, when the 2026 term closes, then 5.00 days are carried to 2027, 3.40 days
     are forfeited, and the carried lot expires on 2027-03-31.
  2. Given the 5.00 carried days and 1.75 days accrued in each of January, February, and March 2027,
     when 2.00 days are taken by 2027-03-31 and the carried lot expires, then 3.00 carried days
     expire and the balance after expiry is 5.25 days (5.00 + 5.25 accrued − 2.00 taken − 3.00
     expired).
  3. Given a termination on 2026-09-30 with an available balance of 6.25 days, an annual salary of
     78,000.00 USD, and a payout basis of annual salary divided by 260, when the final payout is
     calculated, then the daily rate is 300.00 and the payout is 1,875.00 USD (6.25 × 300.00).

#### HRS-FR-029 — Submit and approve leave requests

- **Priority:** Must
- **Actors:** Employee, Line Manager, HRS Business Partner
- **Statement:** The module shall validate a leave request against the applicable policy, calculate
  its quantity in working days or hours using the holiday calendar, check the available balance and
  the negative-balance limit, prevent overlapping approved leave, evaluate the configured coverage
  rule, and route the request for approval.
- **Preconditions:** The employee is active or on leave, the leave type is eligible, and the holiday
  calendar for the location is published.
- **Trigger:** Employee leave request or retrospective leave entry.
- **Outcome:** `Approved`, `Rejected`, or `Cancelled` request; approved leave reserves and later
  consumes balance and produces `evt.hrs.leave.approved`.
- **Rules:** HRS-BR-047, HRS-BR-048, HRS-CALC-002, HRS-ALG-002
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a request from 2026-09-07 to 2026-09-11 with no holidays in the period, when the request
     is calculated, then the quantity is 5.00 working days.
  2. Given an available balance of 2.40 days and a request for 5.00 days with a negative limit of
     3.00 days, when the request is submitted, then it is rejected with HRS-E-020.
  3. Given an approved request from 2026-09-07 to 2026-09-09, when a second request from 2026-09-09
     to 2026-09-11 is submitted, then the module rejects it with HRS-E-021.
  4. Given a request that would leave the team below the configured minimum coverage, when it is
     submitted, then it is routed to the HRS Business Partner rather than the line manager.
  5. Given an approved request cancelled before its start date, when the cancellation is recorded,
     then the reserved balance is released and the request is `Cancelled`.

#### HRS-FR-030 — Maintain holiday calendars and determine working days

- **Priority:** Must
- **Actors:** HRS Administrator, Compliance Officer
- **Statement:** The module shall maintain published holiday calendars per country and location with
  holiday date, observed date, paid status, and jurisdiction, and shall use the calendar in force
  for the employee's location to determine working days for leave quantities, shift premiums,
  overtime, and cutoff calculations.
- **Preconditions:** The location and calendar exist; the calendar is published for the relevant
  period.
- **Trigger:** Leave request, timesheet, roster, or calendar publication.
- **Outcome:** Correct working-day counts and holiday treatment; published calendars remain
  available for historical calculations.
- **Rules:** HRS-BR-049
- **Acceptance criteria:**
  1. Given a published calendar with a public holiday on 2026-09-09, when leave is requested from
     2026-09-07 to 2026-09-11, then the quantity is 4.00 working days, not 5.00.
  2. Given two locations in different countries, when the same calendar period is used, then each
     location uses its own calendar and a holiday in one location does not reduce leave in the other.
  3. Given an unpublished draft calendar for 2027, when a leave request for 2027 is submitted, then
     the module blocks the request until the calendar is published.

#### HRS-FR-031 — Record statutory and unpaid leave with return-to-work controls

- **Priority:** Must
- **Actors:** HRS Business Partner, Compliance Officer, Line Manager, Employee
- **Statement:** The module shall record statutory and unpaid leave using the parameterized
  jurisdiction rules for duration, paid weeks, eligibility, notice, and evidence, shall prevent
  denial of statutory leave when the employee meets the configured eligibility conditions, and shall
  require a return-to-work record with fit-for-work evidence where the leave type requires it.
- **Preconditions:** The leave type identifies a jurisdiction and the employee is eligible under the
  rule in force on the leave start date.
- **Trigger:** Statutory leave request, statutory absence notification, or return from statutory
  leave.
- **Outcome:** Statutory leave recorded with evidence; return-to-work record; payroll input for paid
  and unpaid periods.
- **Rules:** HRS-BR-050, HRS-BR-051
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a statutory maternity rule of 90 calendar days with 12 weeks paid in jurisdiction `AE`
     effective 2026-01-01, when an eligible employee requests maternity leave, then the module
     records 90 calendar days and identifies the 12 paid weeks and the remaining unpaid weeks as
     separate payroll input periods.
  2. Given an employee who meets the statutory eligibility conditions, when a manager rejects the
     statutory leave request, then the module overrides the rejection to `Approved` and records the
     statutory basis and the manager's objection.
  3. Given a return from sick leave that requires fit-for-work evidence, when the return is
     submitted without evidence, then the module blocks the return with HRS-E-010 and keeps the
     employee `OnLeave`.

#### HRS-FR-032 — Adjust leave balances with approval and enforce negative limits

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, HRS Director
- **Statement:** The module shall allow an authorized user to adjust a leave balance with a reason
  code, effective date, amount, and approval, shall record the adjustment as an append-only
  movement, shall enforce the policy's negative-balance limit, and shall reject an adjustment to a
  closed accrual term unless the term is reopened by HRS Director approval.
- **Preconditions:** The balance exists and its accrual term is open, or a reopen approval is
  recorded.
- **Trigger:** Correction, policy exception, settlement, or approved negative balance.
- **Outcome:** Adjusted balance with approval and audit evidence.
- **Rules:** HRS-BR-052, HRS-BR-053
- **Acceptance criteria:**
  1. Given a balance of 2.40 days and an approved adjustment of +2.00 days effective 2026-06-01,
     when the adjustment is recorded, then the balance becomes 4.40 days and the movement history
     shows the reason and approver.
  2. Given a balance of 1.00 day, a negative limit of 3.00 days, and a request for 5.00 days, when
     the request is submitted, then the module rejects it with HRS-E-020 because the resulting
     balance would be −4.00 days.
  3. Given a balance of 1.00 day and a request for 2.00 days with HRS Director approval, when the
     negative request is approved, then the balance becomes −1.00 day and remains within the
     negative limit.
  4. Given a closed 2025 accrual term, when an adjustment is submitted without a reopen approval,
     then the module rejects it with HRS-E-023.

### 3.8 Time and Attendance

#### HRS-FR-033 — Maintain shifts and premium conditions

- **Priority:** Should
- **Actors:** HRS Administrator, Line Manager
- **Statement:** The module shall maintain effective-dated shifts with start and end times, an
  overnight indicator, break duration, working days, time zone, and premium conditions, and shall
  calculate planned hours from the shift duration less breaks.
- **Preconditions:** The location's time zone is configured.
- **Trigger:** Shift definition or revision.
- **Outcome:** Active shift versions usable by rosters and timesheets.
- **Rules:** HRS-BR-054
- **Acceptance criteria:**
  1. Given a night shift from 22:00 to 06:00 with a 60-minute break and a 1.25 premium, when the
     shift is saved, then it is an overnight shift with 7.00 planned hours and the premium condition
     applies to the whole shift.
  2. Given a shift from 22:00 to 06:00 without the overnight indicator, when it is submitted, then
     the module rejects it because the end time is earlier than the start time.
  3. Given a break of 500 minutes on an 8-hour shift, when it is submitted, then the module rejects
     it because the break exceeds the shift duration.

#### HRS-FR-034 — Build and publish rosters

- **Priority:** Should
- **Actors:** Line Manager, HRS Administrator
- **Statement:** The module shall build a roster for an organization unit or location over a period,
  assign employees to shifts, check that an employee is not double-booked, enforce the configured
  minimum rest period between shifts, and publish the roster as an effective-dated version.
- **Preconditions:** Shifts and employees exist; the period has a holiday calendar.
- **Trigger:** Weekly or periodic scheduling.
- **Outcome:** A published roster with planned hours, premium codes, and change evidence.
- **Rules:** HRS-BR-055
- **Acceptance criteria:**
  1. Given a roster for the week beginning 2026-09-07 with three employees covering 24 hours per
     day, when the roster is published, then each line has a shift, planned hours, and premium codes,
     and employees can acknowledge the published version.
  2. Given a shift ending at 23:00 and the next shift starting at 08:00 the following day, when the
     roster line is saved with a minimum rest of 11 hours, then the module rejects the line because
     only 9 hours of rest are available.
  3. Given a published roster, when a shift is changed after publication, then the module creates a
     new version, records the reason and approver, and notifies affected employees.

#### HRS-FR-035 — Capture and submit timesheets

- **Priority:** Must
- **Actors:** Employee, Line Manager, HRS Administrator
- **Statement:** The module shall capture time entries by date and type (worked, paid leave, unpaid
  leave, overtime, training, travel) with start and end times or hours, shift, project, cost center,
  and premium codes; link leave entries to approved leave requests; calculate total and overtime
  hours; compare scheduled roster hours with worked hours and report the variance; and submit the
  timesheet for approval.
- **Preconditions:** The employee has an active employment and an approved leave request for any
  leave entry.
- **Trigger:** End of a time period or employee submission.
- **Outcome:** A submitted timesheet with accurate totals and linked evidence.
- **Rules:** HRS-BR-056, HRS-BR-057
- **Acceptance criteria:**
  1. Given a timesheet from 2026-09-01 to 2026-09-15 with 80.00 worked hours and 8.00 paid leave
     hours linked to an approved request, when it is submitted, then the total is 88.00 hours and
     the leave entry references the approved request.
  2. Given two entries on 2026-09-03 from 08:00 to 12:00 and from 11:00 to 15:00, when the timesheet
     is submitted, then the module rejects it because the entries overlap.
  3. Given a leave entry with no approved leave request, when the timesheet is submitted, then the
     module rejects it with HRS-E-022.

#### HRS-FR-036 — Determine overtime eligibility and calculate overtime hours

- **Priority:** Must
- **Actors:** Line Manager, HRS Administrator, Payroll Liaison
- **Statement:** The module shall determine overtime eligibility from the job and employment type,
  apply the configured daily and weekly thresholds, require pre-approval or a recorded retrospective
  reason, calculate overtime and holiday or weekend hours, and supply the resulting hours to payroll;
  the module shall not calculate overtime pay.
- **Preconditions:** The employee's job is overtime-eligible and the timesheet or roster provides the
  worked hours.
- **Trigger:** Timesheet submission or overtime approval.
- **Outcome:** Overtime hours by category and premium code in the payroll input; no monetary
  overtime calculation in HRS.
- **Rules:** HRS-BR-058, HRS-BR-059
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a 40-hour weekly threshold and 45.00 worked hours in the week beginning 2026-09-07, when
     the week is calculated, then 5.00 overtime hours are recorded at the standard overtime premium.
  2. Given 10.00 hours worked on a published public holiday, when the timesheet is approved, then
     10.00 holiday hours are recorded with the holiday premium code, separately from weekly
     overtime.
  3. Given an employee whose job has `overtime_eligible = false`, when 6.00 hours beyond the daily
     threshold are submitted, then the module records the hours as regular hours and rejects the
     overtime claim with HRS-E-026.

#### HRS-FR-037 — Approve timesheets and enforce payroll cutoff

- **Priority:** Must
- **Actors:** Line Manager, Payroll Liaison, HRS Administrator
- **Statement:** The module shall require manager approval before a timesheet contributes to
  payroll, lock approved timesheets at the configured payroll cutoff, exclude unapproved timesheets
  from the current batch and report them, and route approved changes after the cutoff to the next
  batch as retroactive input for the original period.
- **Preconditions:** The timesheet is submitted; the payroll calendar and cutoff are configured.
- **Trigger:** Manager approval or payroll cutoff.
- **Outcome:** Approved timesheets included in the batch; late changes carried as retro input; locked
  timesheets immutable without HRS reopening.
- **Rules:** HRS-BR-060, HRS-BR-061
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a September cutoff of 2026-09-18 18:00, when a timesheet is approved on 2026-09-17, then
     it is included in the September batch and locked at the cutoff.
  2. Given a timesheet approved on 2026-09-22, after the September cutoff, when the next batch is
     prepared, then the hours are included with retro period 2026-09 and a retro reason.
  3. Given a locked timesheet, when an employee attempts to edit it, then the module rejects the
     edit with HRS-E-025 and requires HRS reopening.
  4. Given an unapproved timesheet at cutoff, when the batch is validated, then the timesheet is
     excluded, the employee is listed on the cutoff exception report, and the batch records the
     exclusion.

### 3.9 Performance Management

#### HRS-FR-038 — Run performance cycles with goals and competencies

- **Priority:** Should
- **Actors:** HRS Business Partner, Line Manager, Employee
- **Statement:** The module shall run a performance cycle with goal-setting, review, calibration, and
  closure dates; require each employee's goals to carry weights that sum to 100.00 percent; support
  cascaded goals; and record a mid-cycle check-in.
- **Preconditions:** The cycle is configured with a rating scale and dates.
- **Trigger:** Cycle opening or goal-setting deadline.
- **Outcome:** Active cycle with goals and competencies for each employee.
- **Rules:** HRS-BR-062
- **Acceptance criteria:**
  1. Given a 2026 cycle from 2026-01-01 to 2026-12-31, when the cycle opens for goal setting, then
     employees and managers can create goals with weights and a mid-cycle check-in date.
  2. Given goals weighted 50, 30, and 20 percent, when the goals are submitted, then the total is
     100.00 percent and the goals are accepted.
  3. Given goals weighted 50, 30, and 10 percent, when they are submitted, then the module rejects
     them because the total is 90.00 percent.
  4. Given a cascaded goal from a manager, when the employee's goal is created, then the parent goal
     reference is retained and a change to the parent is visible to the employee.

#### HRS-FR-039 — Conduct self, manager, and peer reviews with ratings

- **Priority:** Should
- **Actors:** Employee, Line Manager, HRS Business Partner
- **Statement:** The module shall collect a self-assessment, a manager assessment, and optional peer
  input, calculate the overall rating from goal weights and ratings, require the manager review
  before finalization, and record employee acknowledgement without allowing the employee to change
  the rating.
- **Preconditions:** Goals and competencies are finalized.
- **Trigger:** Review phase opening or reviewer submission.
- **Outcome:** A finalized review with overall rating, comments, peer input, and acknowledgement
  status.
- **Rules:** HRS-BR-063, HRS-CALC-009
- **Acceptance criteria:**
  1. Given goal weights of 50, 30, and 20 percent and ratings of 4, 3, and 5 on a 1–5 scale, when
     the overall rating is calculated, then it is 3.90 (`0.50 × 4 + 0.30 × 3 + 0.20 × 5 = 3.90`).
  2. Given a review without a manager assessment, when finalization is attempted, then the module
     blocks it.
  3. Given a finalized review, when the employee acknowledges it, then the acknowledgement is
     recorded with the timestamp and the rating is unchanged.
  4. Given peer reviews marked anonymous, when the employee views the review, then peer comments are
     shown without reviewer identity.

#### HRS-FR-040 — Calibrate ratings and manage improvement plans

- **Priority:** Should
- **Actors:** HRS Business Partner, HRS Director, Line Manager
- **Statement:** The module shall support a calibration session in which ratings may be changed with
  a recorded reason and approval, shall prevent a calibrated rating from being changed again outside
  calibration, shall manage a performance improvement plan with objectives, start and end dates,
  checkpoints, and an outcome, and shall record the business decision to link a finalized rating to
  a compensation review cycle without calculating any increase in HRS.
- **Preconditions:** Reviews are complete; calibration is required for the cycle.
- **Trigger:** Calibration session or performance concern.
- **Outcome:** Calibrated rating with evidence, or an active improvement plan with recorded
  checkpoints and outcome.
- **Rules:** HRS-BR-064
- **Acceptance criteria:**
  1. Given a manager rating of 3.90 and a calibrated rating of 4.00, when the calibration change is
     recorded, then the reason and approver are stored and the review becomes `Calibrated`.
  2. Given a calibrated review, when a manager attempts to change the rating outside calibration,
     then the module rejects the change.
  3. Given an improvement plan from 2026-09-01 to 2026-10-30, when checkpoints are recorded, then
     the plan has at least two checkpoints and an outcome of `Passed`, `Failed`, or `Extended` is
     required at the end date.

### 3.10 Learning and Development

#### HRS-FR-041 — Maintain the course catalog and sessions

- **Priority:** Should
- **Actors:** HRS Administrator, Line Manager, Compliance Officer
- **Statement:** The module shall maintain courses with category, duration, cost, competencies,
  mandatory job assignments, and certification validity, and shall schedule sessions with dates,
  location, instructor, capacity, and cost center.
- **Preconditions:** The course exists and is active.
- **Trigger:** Training need or compliance requirement.
- **Outcome:** Active course and session definitions with capacity and cost.
- **Rules:** HRS-BR-065
- **Acceptance criteria:**
  1. Given a mandatory compliance course of 8.00 hours costing 500.00 USD, when it is assigned to a
     job, then all employees in that job are shown as requiring the course.
  2. Given a session with capacity 20 and 20 enrolled employees, when a 21st enrollment is
     submitted, then the employee is placed on a waitlist rather than enrolled.
  3. Given a session whose end time is earlier than its start time, when it is submitted, then the
     module rejects it.

#### HRS-FR-042 — Enroll, complete, and certify training

- **Priority:** Should
- **Actors:** Employee, Line Manager, HRS Administrator, Compliance Officer
- **Statement:** The module shall enroll employees in sessions, record attendance, completion,
  assessment score, and training cost, issue a certification with an expiry date where the course
  provides one, and report mandatory training that is incomplete or expired.
- **Preconditions:** The session is open and the employee is eligible.
- **Trigger:** Enrollment, attendance, completion, or certification expiry.
- **Outcome:** Completion record, certification, cost record, and compliance status.
- **Rules:** HRS-BR-066, HRS-CALC-012
- **Acceptance criteria:**
  1. Given a course completed on 2026-09-15 with a certification validity of 24 months, when the
     certification is issued, then `expires_on = 2028-09-14` (completion plus 24 months minus one
     day).
  2. Given a certification that expired on 2026-08-31, when the daily compliance check runs, then
     the employee is flagged as non-compliant and the Compliance Officer is notified.
  3. Given a mandatory course with no completion record for an employee, when the compliance report
     runs, then the employee appears as incomplete and the report shows the due date.

### 3.11 Recruiting

#### HRS-FR-043 — Raise and approve requisitions linked to position and headcount

- **Priority:** Must
- **Actors:** Line Manager, HRS Business Partner, HRS Director, Recruiter
- **Statement:** The module shall create a requisition linked to a position or headcount plan, with
  job, grade, headcount, FTE, budgeted annual cost, and justification, and shall require approval
  under the configured thresholds before recruiting begins.
- **Preconditions:** The position is `Approved` or `Open`, or the headcount plan has available FTE.
- **Trigger:** Approved hiring need.
- **Outcome:** A requisition in `Approved` or `Open` state with approval evidence.
- **Rules:** HRS-BR-067, HRS-BR-068
- **Acceptance criteria:**
  1. Given an open position with 1.0000 FTE vacancy and a headcount plan with available FTE, when a
     requisition for 1.0000 FTE and 66,000.00 USD annual cost is submitted and approved, then
     recruiting can begin.
  2. Given a plan with no available FTE and no overfill approval, when the requisition is submitted,
     then the module rejects it with HRS-E-006.
  3. Given a requisition without a position or an active headcount plan, when it is submitted, then
     the module rejects it as not linked to approved headcount.

#### HRS-FR-044 — Manage candidates, applications, screening, and interviews

- **Priority:** Should
- **Actors:** Recruiter, Line Manager, Candidate
- **Statement:** The module shall record candidates with consent and retention dates, accept
  applications against requisitions, record screening scores, interview rounds, interviewers,
  scores, feedback and recommendations, prevent duplicate applications to the same requisition, and
  retain candidate data only for the configured period.
- **Preconditions:** The requisition is open; the candidate has granted consent.
- **Trigger:** Application received, screening decision, or interview completion.
- **Outcome:** Application progress with screening, interview, and assessment evidence; candidate
  data archived or deleted at the retention date.
- **Rules:** HRS-BR-069, HRS-BR-070
- **Acceptance criteria:**
  1. Given a candidate who applies to two open requisitions, when the applications are created, then
     two applications exist and each has its own screening and interview record.
  2. Given the same candidate applying twice to one requisition, when the second application is
     submitted, then the module rejects it as a duplicate.
  3. Given a rejected candidate with a 12-month retention period from the decision date 2026-09-30,
     when the retention date 2027-09-30 is reached, then the candidate is archived and personal data
     is deleted unless a legal hold applies.
  4. Given an interview score outside the configured assessment scale, when the feedback is
     submitted, then the module rejects the score.

#### HRS-FR-045 — Extend, approve, and convert offers

- **Priority:** Must
- **Actors:** Recruiter, HRS Business Partner, HRS Director, Candidate
- **Statement:** The module shall produce an offer with base compensation, grade, start date, benefit
  eligibility, and contingencies; require approval under the configured threshold and an exception
  when the offer exceeds the grade maximum; track acceptance, decline, expiry, and withdrawal; and
  convert an accepted and cleared offer into a pending hire.
- **Preconditions:** The application is at the offer stage; work eligibility and background-check
  contingencies are defined.
- **Trigger:** Hiring decision.
- **Outcome:** Offer `Extended`, `Accepted`, `Declined`, `Expired`, or `Withdrawn`; accepted offer
  converts to an employee in `PendingHire`.
- **Rules:** HRS-BR-071, HRS-BR-072
- **Acceptance criteria:**
  1. Given a proposed annual salary of 66,000.00 USD within the grade range of 60,000.00 to
     100,000.00, when the offer is approved by the authorized approver, then it is extended to the
     candidate.
  2. Given a proposed salary of 105,000.00 USD above the grade maximum of 100,000.00, when the offer
     is submitted without an approved exception, then the module rejects it with HRS-E-033.
  3. Given an offer accepted on 2026-07-20 with a start date of 2026-08-01, when the work-eligibility
     check is verified and the background check is cleared, then the candidate is converted to an
     employee in `PendingHire` and the requisition headcount is updated.
  4. Given a background check that is not cleared, when acceptance is recorded, then the offer is
     withdrawn and the application is rejected with the reason recorded.

### 3.12 Employee Relations and Disciplinary

#### HRS-FR-046 — Record and manage confidential employee-relations cases

- **Priority:** Should
- **Actors:** HRS Business Partner, Compliance Officer, HRS Director, Employee
- **Statement:** The module shall record a grievance, disciplinary, investigation, harassment,
  whistleblowing, or appeal case with subject, complainant, investigator, case type, allegations,
  target close date, and confidentiality, and shall restrict access to the case to authorized ER
  roles and the parties' permitted summaries.
- **Preconditions:** The case type and ER roles are configured.
- **Trigger:** Grievance, disciplinary referral, or whistleblowing report.
- **Outcome:** A case in `Open` or `UnderInvestigation` state with access controls and evidence.
- **Rules:** HRS-BR-073, HRS-BR-074
- **Acceptance criteria:**
  1. Given a grievance case opened by an employee, when the case is saved, then only ER roles and
     the assigned investigator can view the full case; the employee can view a permitted summary of
     their own case.
  2. Given an investigator who is the subject's line manager, when the investigator is assigned,
     then the module blocks the assignment because of the conflict of interest.
  3. Given a case marked confidential, when a non-ER manager requests it, then the module denies
     access with HRS-E-009 and records the attempt.

#### HRS-FR-047 — Conduct investigations and record outcomes, warnings, and appeals

- **Priority:** Should
- **Actors:** HRS Business Partner, Compliance Officer, HRS Director
- **Statement:** The module shall record an investigation plan, interviews, evidence, findings, a
  disciplinary hearing, an outcome, a warning with an expiry date, and an appeal within the
  configured window, and shall require the outcome to be approved by an actor who is neither the
  investigator nor the subject.
- **Preconditions:** The case is under investigation.
- **Trigger:** Investigation completion, hearing, or appeal filing.
- **Outcome:** Findings, approved outcome, warning record, or appeal decision; dismissal triggers the
  termination process.
- **Rules:** HRS-BR-075, HRS-BR-076
- **Acceptance criteria:**
  1. Given an investigation completed on 2026-08-31, when the outcome is submitted, then the
     outcome requires approval by an authorized actor other than the investigator.
  2. Given a written warning effective 2026-09-01 with a 12-month duration, when the warning is
     issued, then it expires on 2027-08-31 and is considered in later disciplinary decisions until
     that date.
  3. Given an outcome of dismissal, when the outcome is approved, then the module initiates the
     termination process and the exit checklist.
  4. Given an appeal filed 7 days after the outcome, when the appeal window is 7 days, then the
     appeal is accepted; an appeal filed on day 8 is rejected.

#### HRS-FR-048 — Apply suspension, legal hold, and confidentiality controls

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director, Compliance Officer, Data Protection Officer
- **Statement:** The module shall record a suspension with a start date, review date, pay treatment,
  and reason; set the employee to `Suspended` while preserving the employment relationship; place a
  legal hold on the case and its documents where required; and prevent deletion or disclosure of
  restricted case data except to authorized roles.
- **Preconditions:** A disciplinary or investigation case exists; suspension is approved.
- **Trigger:** Suspension decision, legal hold notice, or review date.
- **Outcome:** Employee and employment `Suspended` or restored; legal hold recorded; access
  restricted.
- **Rules:** HRS-BR-077, HRS-BR-078
- **Acceptance criteria:**
  1. Given a suspension from 2026-09-01 with a review after 10 working days, when it is recorded,
     then the employee is `Suspended`, the review date is 2026-09-14, and the payroll input carries
     the configured suspension pay treatment.
  2. Given a suspension review that finds no grounds, when the review is recorded, then the employee
     returns to the prior status and the assignment is restored.
  3. Given a legal hold placed on a case, when the retention date is reached, then the module blocks
     deletion with HRS-E-035 and records the hold.
  4. Given a legal hold, when a user without `RESTRICTED` access requests the case, then the module
     denies access and records the attempt.

### 3.13 Offboarding

#### HRS-FR-049 — Initiate offboarding and calculate notice and last working day

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Administrator, Line Manager, HRS Director
- **Statement:** The module shall initiate offboarding from a resignation, dismissal, redundancy,
  retirement, end of contract, or other termination, calculate the last working day from the
  applicable notice period and unit, allow notice to be waived or shortened only with the configured
  approval, and record the exit interview requirement.
- **Preconditions:** The termination is approved under §9.2; the employment is active.
- **Trigger:** Resignation received, termination decision, or retirement approval.
- **Outcome:** An exit checklist, a calculated last working day, and notice-pay input where notice is
  not worked.
- **Rules:** HRS-BR-079, HRS-CALC-005
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a resignation received 2026-09-01 with a 30-day notice period, when offboarding is
     initiated, then the last working day is 2026-09-30.
  2. Given a resignation on 2026-09-01 with a three-month notice period, when offboarding is
     initiated, then the last working day is 2026-11-30.
  3. Given a request to waive 30 days of notice, when the waiver is approved by the HRS Director,
     then the last working day becomes the approved earlier date and the payroll input includes
     notice pay in lieu where the policy requires it.
  4. Given an exit interview required by policy, when offboarding is initiated, then an exit
     interview item is added to the checklist with an owner and due date.

#### HRS-FR-050 — Complete the exit checklist and clearance

- **Priority:** Must
- **Actors:** HRS Administrator, Line Manager, Employee, Compliance Officer
- **Statement:** The module shall create an exit checklist with the configured mandatory items for
  handover, documents, assets, access, finance, benefits, and exit interview, assign an owner and due
  date to each item, require evidence or an approved waiver before completion, and request asset
  custody clearance where the fixed-assets peer is available.
- **Preconditions:** The termination and last working day are recorded.
- **Trigger:** Offboarding initiation or checklist item completion.
- **Outcome:** A completed, waived, or cancelled checklist with evidence; final-pay readiness
  determined by mandatory item completion.
- **Rules:** HRS-BR-080, HRS-BR-081
- **Interfaces:** EXT-HRS-FAS-01
- **Acceptance criteria:**
  1. Given the default eight-item checklist, when two items are waived with reasons approved by the
     HRS Director, then the remaining six must be completed before the checklist can be completed.
  2. Given a mandatory asset-return item and a custody response listing two assets still held, when
     the item is marked complete, then the module rejects the completion until both assets are
     returned or the item is waived with approval.
  3. Given all mandatory items completed and HRS approval recorded, when the checklist is completed,
     then the final-pay input status becomes `Ready` and the completion date and approver are
     stored.

#### HRS-FR-051 — Produce final pay inputs and deactivate workforce records

- **Priority:** Must
- **Actors:** HRS Administrator, Payroll Liaison, Compensation and Benefits Specialist
- **Statement:** The module shall produce the final-period payroll inputs for prorated salary,
  unpaid absence, leave payout, notice pay in lieu, benefit deductions, and any configured
  termination earnings; end the assignment on the termination date and end or continue benefit
  coverage according to the plan's coverage-end rule; retain bank, document, and historical records;
  and record rehire eligibility.
- **Preconditions:** The termination date and last working day are recorded; the leave balance and
  benefit enrollments are known.
- **Trigger:** Termination effective or final payroll cutoff.
- **Outcome:** Final pay lines in a payroll input batch; assignments ended; benefits ended or
  continued; checklist final-pay status `Exported` or `Accepted`.
- **Rules:** HRS-BR-082, HRS-BR-083, HRS-CALC-004, HRS-CALC-006
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given a termination on 2026-09-15, a monthly salary of 6,000.00 USD, a 30-day month, and 15
     eligible calendar days, when the final input is prepared, then prorated salary is 3,000.00 USD
     (6,000.00 × 15/30).
  2. Given the same termination with an available leave balance of 6.25 days and a daily rate of
     300.00 USD, when the final input is prepared, then the leave payout is 1,875.00 USD.
  3. Given the same termination with a full September employee benefit contribution of 75.00 USD
     under the plan's end-of-month coverage rule, when the final input is prepared, then the
     deduction is included in full, the assignment ends on 2026-09-15, and the benefit coverage ends
     on 2026-09-30.
  4. Given an employee terminated for cause and marked not rehire-eligible, when the record is
     closed, then `rehire_eligible = false` and the reason is retained for future hiring checks.

### 3.14 HRS Documents and Compliance

#### HRS-FR-052 — Generate, issue, and acknowledge HRS documents

- **Priority:** Must
- **Actors:** HRS Administrator, HRS Business Partner, Employee
- **Statement:** The module shall generate controlled HRS documents from versioned templates with
  mandatory clauses, record the template version and content hash, issue the document to the
  recipient, record acknowledgement, and classify the document according to its content.
- **Preconditions:** The template is active and contains all mandatory clauses for the document type.
- **Trigger:** Hire, confirmation, warning, termination, policy issue, or employee request.
- **Outcome:** A document in `Issued` or `Acknowledged` state with version, hash, and evidence.
- **Rules:** HRS-BR-084, HRS-BR-085
- **Acceptance criteria:**
  1. Given an active contract template version 3.2 containing all mandatory clauses, when a contract
     is generated for a hire effective 2026-08-01, then the document records template 3.2, a content
     hash, and the issue date, and can be acknowledged before the start date.
  2. Given a termination letter template missing the mandatory notice clause, when a document is
     generated, then the module rejects the issue and identifies the missing clause.
  3. Given an issued policy acknowledgement, when the employee acknowledges it, then the
     acknowledgement is stored with the method and timestamp and the document becomes
     `Acknowledged`.

#### HRS-FR-053 — Manage retention, legal hold, and deletion

- **Priority:** Must
- **Actors:** Compliance Officer, Data Protection Officer, HRS Administrator
- **Statement:** The module shall apply a retention schedule by document type, record type, and
  jurisdiction, retain records until the retention date, block deletion while a legal hold applies,
  delete or anonymize records at the end of retention with approval and evidence, and support an
  employee access or erasure request subject to legal obligations.
- **Preconditions:** The retention schedule is configured for the record type and jurisdiction.
- **Trigger:** Retention date reached, legal hold placed or released, or data-subject request.
- **Outcome:** Records retained, held, deleted, or anonymized with audit evidence.
- **Rules:** HRS-BR-086, HRS-BR-087, HRS-BR-088
- **Acceptance criteria:**
  1. Given an employee terminated 2026-09-30 with a seven-year retention period, when the retention
     date 2033-09-30 is reached and no legal hold applies, then the record becomes eligible for
     deletion and the deletion requires Data Protection Officer approval.
  2. Given the same record under legal hold on 2033-09-30, when deletion is attempted, then the
     module blocks deletion with HRS-E-035 and retains the record until the hold is released.
  3. Given an approved erasure request for data that the employer must retain for statutory
     reporting, when the request is processed, then the module retains the statutory minimum,
     anonymizes the rest, and records the decision and legal basis.

#### HRS-FR-054 — Produce statutory and compliance workforce extracts

- **Priority:** Should
- **Actors:** Compliance Officer, HRS Administrator
- **Statement:** The module shall produce jurisdiction-specific workforce extracts for headcount,
  new hires, leavers, work eligibility, working time, training compliance, and other configured
  obligations, with jurisdiction, effective date, period, record counts, and control totals, and
  shall support a manual export when no external reporting service exists.
- **Preconditions:** The jurisdiction and reporting period are configured.
- **Trigger:** Statutory filing deadline or compliance review.
- **Outcome:** A control-totalled extract with a content hash and retention evidence.
- **Rules:** HRS-BR-089, HRS-BR-090
- **Acceptance criteria:**
  1. Given jurisdiction `AE` and calendar year 2026 with average headcount 120, 12 new hires, and 12
     leavers, when the workforce extract is produced, then the counts reconcile to the lifecycle
     register and the extract records the period and jurisdiction.
  2. Given an extract that includes compensation amounts, when the configuration marks compensation
     as excluded, then amounts are omitted and only the required workforce fields are included.
  3. Given an extract produced for filing, when it is finalized, then a content hash and control
     totals are stored and the extract is retained for the configured filing-retention period.

### 3.15 Payroll Input and Labor Allocation

#### HRS-FR-055 — Generate a payroll input batch at cutoff

- **Priority:** Must
- **Actors:** Payroll Liaison, HRS Administrator
- **Statement:** The module shall generate a payroll input batch for a pay group and period
  containing effective-dated earnings, paid and unpaid hours, overtime hours, leave, benefit
  contributions, and termination settlements; validate every line and control total; and export the
  batch to payroll or to a local file when payroll is absent.
- **Preconditions:** The payroll cutoff is reached or an authorized early generation is requested;
  timesheets, leave, compensation, benefits, and termination data are final for the period.
- **Trigger:** Payroll cutoff or manual batch generation.
- **Outcome:** A validated batch with control totals, content hash, export ID, and response status.
- **Rules:** HRS-BR-091, HRS-BR-092, HRS-CALC-010, HRS-ALG-004
- **Interfaces:** EXT-HRS-PYR-01
- **Acceptance criteria:**
  1. Given employees A, B, and C with base earnings 5,000.00, 4,200.00, and 3,000.00; a −200.00
     unpaid-absence earning for B; leave payout 1,875.00 for C; employee deductions 120.00, 100.00,
     and 75.00; and employer contributions 180.00, 150.00, and 112.50, when the batch is validated,
     then the control totals are employee count 3, gross earnings 13,875.00, employee deductions
     295.00, employer contributions 442.50, and net input 13,580.00.
  2. Given a batch for a pay group and period that already has a non-superseded batch, when a second
     batch is generated, then the module rejects it with HRS-E-038.
  3. Given an employee with no verified bank account, when the batch is validated, then the employee
     is listed as a blocking exception and the batch cannot be exported until the account is
     verified or the payment method is changed.
  4. Given a validated batch, when the same export request is replayed with the same `batch_id` and
     `version`, then the module returns the original result and does not duplicate the batch.

#### HRS-FR-056 — Reconcile payroll input to payroll results

- **Priority:** Must
- **Actors:** Payroll Liaison, HRS Business Partner, Auditor
- **Statement:** The module shall compare each exported payroll input batch with the payroll result
  reported by payroll, or with manually recorded result totals when payroll is absent, identify
  variances by employee and element, require a resolution and a new version or a documented
  acceptance for each variance, and record a signed reconciliation.
- **Preconditions:** The batch is `Exported` or `Accepted`; payroll result totals are available or
  manually recorded.
- **Trigger:** Payroll calculation result or period close.
- **Outcome:** A reconciliation record with status, variance, resolver, and evidence.
- **Rules:** HRS-BR-093, HRS-BR-094, HRS-ALG-005
- **Interfaces:** EXT-HRS-PYR-01 (response), PayrollRunView
- **Acceptance criteria:**
  1. Given an input batch with gross earnings of 13,875.00 and a payroll result of 13,915.00, when
     reconciliation runs, then the variance is +40.00 and the batch is not marked reconciled.
  2. Given a +40.00 variance caused by an unpaid-leave adjustment from 200.00 to 160.00, when the
     Payroll Liaison records the explanation and the HRS Business Partner approves it, then the
     reconciliation is recorded as `Reconciled` with the variance and evidence.
  3. Given a variance with no explanation, when period close is attempted, then the module reports
     the batch as unreconciled and blocks the HRS period-close checklist item.

#### HRS-FR-057 — Export labor allocation dimensions

- **Priority:** Must
- **Actors:** HRS Administrator, Payroll Liaison, Financial Controller
- **Statement:** The module shall export effective-dated labor-allocation dimensions for each
  employee and assignment, including legal entity, cost center, organization unit, location, job,
  position, optional project, FTE, and allocation percentage, validate that active allocation
  percentages sum to 100.000000 per employee per date, and provide the export to the general ledger
  or to a local file without creating any journal entry.
- **Preconditions:** Active assignments and cost centers are valid for the effective period.
- **Trigger:** Payroll period, organization change, or period close.
- **Outcome:** A labor-allocation export file with control totals, content hash, and export ID; no
  debit, credit, or journal is produced.
- **Rules:** HRS-BR-095, HRS-BR-096, HRS-ALG-006
- **Interfaces:** EXT-HRS-GNL-01
- **Acceptance criteria:**
  1. Given an employee with 60.000000 percent allocation to cost center `CC-100` and 40.000000
     percent to `CC-200`, when the export is validated, then the total is 100.000000 percent and both
     lines are included.
  2. Given allocations of 60.000000 and 30.000000 percent, when the export is validated, then the
     module rejects it with HRS-E-029.
  3. Given an export effective 2026-07-01 that was already accepted, when the same export is
     replayed, then the module returns the original export ID and does not create a second version.
  4. Given any labor-allocation export, when the export completes, then no journal entry exists and
     the module records that the accounting consequence is owned by payroll and the general ledger.

### 3.16 Workforce Reporting

#### HRS-FR-058 — Produce headcount and FTE reports as of a date

- **Priority:** Must
- **Actors:** HRS Business Partner, HRS Director, Auditor
- **Statement:** The module shall report headcount and FTE as of a selected date using effective-dated
  assignments, count each employee once across concurrent assignments, exclude contractors unless
  configured, include or exclude unpaid leave according to configuration, and provide drill-down to
  employees, positions, and organization units.
- **Preconditions:** Effective-dated assignments, positions, and organization units exist.
- **Trigger:** Management reporting, period close, or audit request.
- **Outcome:** Headcount and FTE by legal entity, organization unit, location, job, and grade with
  reconciliation to the employee register.
- **Rules:** HRS-BR-097, HRS-CALC-005, HRS-ALG-007
- **Acceptance criteria:**
  1. Given six employees as of 2026-06-30 with assignment FTE values of 1.0000, 0.5000, 0.7500,
     1.0000, 0.0000 on unpaid leave, and 1.0000 across two concurrent 0.5000 assignments, when the
     report runs, then headcount is 6 and FTE is 4.2500.
  2. Given department A holding the first four employees and department B holding the last two, when
     the report is grouped by department, then A shows 4 employees and 3.2500 FTE and B shows 2
     employees and 1.0000 FTE.
  3. Given a query as of a past date, when the report runs, then it uses the assignments and
     organization units in force on that date and reconciles to the lifecycle register for that date.

#### HRS-FR-059 — Produce turnover, absence, vacancy, and span-of-control metrics

- **Priority:** Should
- **Actors:** HRS Business Partner, HRS Director, Auditor
- **Statement:** The module shall calculate turnover from leavers and average headcount, absence rate
  from absent days and scheduled days, vacancy rate from vacant FTE and budgeted FTE, and span of
  control from direct reports per manager, with the period, formula, and inclusion rules stated on
  each result.
- **Preconditions:** Effective-dated lifecycle, leave, time, and position records exist for the
  period.
- **Trigger:** Monthly workforce review or period close.
- **Outcome:** Metrics with numerator, denominator, period, and drill-down.
- **Rules:** HRS-BR-098, HRS-CALC-011, HRS-ALG-010
- **Acceptance criteria:**
  1. Given 12 leavers in 2026 and an average headcount of 120, when turnover is calculated, then it
     is 10.00 percent.
  2. Given 1,500 absent days and 30,000 scheduled days in 2026, when the absence rate is calculated,
     then it is 5.00 percent.
  3. Given 10.0000 vacant FTE against 130.0000 budgeted FTE, when the vacancy rate is calculated,
     then it is 7.69 percent (10.0000 / 130.0000 = 0.076923, rounded to 7.69 percent).
  4. Given a manager with six direct reports, when span of control is reported, then the manager's
     span is 6 and the direct reports are listed for drill-down.

#### HRS-FR-060 — Produce compensation distribution and compliance reports

- **Priority:** Should
- **Actors:** Compensation and Benefits Specialist, HRS Director, Compliance Officer
- **Statement:** The module shall report compensation distribution by grade, compa-ratio band, and
  range penetration; produce lawful pay-equity analysis where configured with small-cell suppression;
  report mandatory training and certification compliance; and suppress any cell that could identify
  an individual.
- **Preconditions:** Compensation, grade, training, and certification data are available.
- **Trigger:** Annual reward review, pay-equity review, or compliance review.
- **Outcome:** Aggregate reports with suppressed small cells and drill-down only where access is
  authorized.
- **Rules:** HRS-BR-099, HRS-BR-100
- **Acceptance criteria:**
  1. Given an employee with base 72,000.00 USD and a grade midpoint of 80,000.00 USD, when the
     compensation distribution is reported, then the employee appears in the 90.00 percent
     compa-ratio band.
  2. Given a pay-equity analysis cell containing fewer than five employees, when the report is
     produced, then the cell is suppressed and the suppression is disclosed.
  3. Given a compliance review of a mandatory course, when 95 of 100 required employees have a
     current completion, then the report shows 95.00 percent compliance and lists the five
     exceptions only to authorized roles.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are normative. "Timing" states when the rule is enforced; "Error" names the business error
raised when the rule is violated, or `—` when the rule is a definition that does not itself raise an
error.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| HRS-BR-001 | Versioned records use half-open effective periods and may not overlap for the same business key. | All effective-dated entities | Entry and continuous | HRS-E-001 |
| HRS-BR-002 | A future-dated change is stored but has no operational effect before its effective date. | All effective-dated entities | Every read and export | — |
| HRS-BR-003 | A version that has taken effect is immutable; corrections create a new version with a reason and approval. | All effective-dated entities | Change | HRS-E-001 |
| HRS-BR-004 | Every hire, change, leave, termination, and rehire records an effective date, a reason code, and the approval required by §9.2. | Lifecycle transactions | Submit | HRS-E-040 |
| HRS-BR-005 | An employee has exactly one primary manager on any date; a secondary matrix manager does not create a second primary line. | Assignments | Entry | HRS-E-004 |
| HRS-BR-006 | An employee cannot be their own manager and a reporting line cannot contain a cycle. | Assignments and org units | Entry | HRS-E-002 |
| HRS-BR-007 | A job's default grade is one of its allowed grades and all allowed grades share one currency. | Jobs | Entry | HRS-E-003 |
| HRS-BR-008 | An inactive job cannot be used for a new position; existing positions keep their job. | Positions | Position creation | HRS-E-003 |
| HRS-BR-009 | A position has budgeted FTE greater than zero, and filled FTE is derived from active assignments and never edited directly. | Positions | Entry and continuous | HRS-E-003 |
| HRS-BR-010 | A position with active incumbents cannot be closed. | Positions | Closure | HRS-E-037 |
| HRS-BR-011 | Filling a position above its budgeted FTE requires an approved overfill reference. | Positions and assignments | Assignment approval | HRS-E-005 |
| HRS-BR-012 | A headcount plan is approved before it is used, and only one Active plan exists for one organization unit and overlapping period. | Headcount plans | Approval | HRS-E-006 |
| HRS-BR-013 | Planned FTE may be exceeded only with HRS Director approval recorded on the hire or position. | Headcount control | Hire and position approval | HRS-E-006 |
| HRS-BR-014 | A new employee record requires duplicate detection on national identifier, date of birth, and normalized name. | Employee registration | Create | HRS-E-007 |
| HRS-BR-015 | Employee numbers are unique, immutable, and never reused, including after termination. | Employee registration | Create | HRS-E-008 |
| HRS-BR-016 | Changes to national identifiers, date of birth, and benefit dependents require supporting evidence and HRS approval. | Person data | Change | HRS-E-009 |
| HRS-BR-017 | Address, dependent, and emergency-contact history is effective-dated; prior values remain readable. | Person data | Change | — |
| HRS-BR-018 | Every employee data item has one classification label from §1.6.2; unclassified data is not stored. | Employee data | Create and change | HRS-E-003 |
| HRS-BR-019 | Access to `CONFIDENTIAL`, `RESTRICTED`, and `SPECIAL_CATEGORY` data requires a role, a recorded purpose, and audit logging; exports mask values the requester may not see. | Employee data | Read and export | HRS-E-009 |
| HRS-BR-020 | A bank account displays only a masked number after verification; the full value is restricted to authorized payroll roles. | Bank accounts | Display and export | HRS-E-009 |
| HRS-BR-021 | A bank detail change requires supporting evidence and approval by an actor other than the submitter; at most one account is primary. | Bank accounts | Change | HRS-E-011 |
| HRS-BR-022 | Hire, confirmation, and new assignment require a work-eligibility record valid on the effective date. | Employment lifecycle | Approval | HRS-E-010 |
| HRS-BR-023 | Work-eligibility expiry raises alerts at 90 and 30 days and blocks transactions after expiry. | Work eligibility | Daily and transaction | HRS-E-010 |
| HRS-BR-024 | A hire requires an accepted offer or approved direct hire, verified work eligibility, position capacity, and headcount availability. | Hire | Approval | HRS-E-006 |
| HRS-BR-025 | A rehire requires `rehire_eligible = true` and creates a new employment with service continuity and benefit waiting rules from configuration. | Rehire | Approval | HRS-E-012 |
| HRS-BR-026 | Probation end is calculated as start plus probation months minus one day; fixed-term end must not precede the start date. | Contracts | Entry | HRS-E-036 |
| HRS-BR-027 | Probation may be extended at most once and not beyond the configured maximum; auto-confirmation follows configuration. | Confirmation | Probation end | HRS-E-014 |
| HRS-BR-028 | An assignment change closes the prior assignment on the day before the new effective date and preserves an allocation total of exactly 100.000000 percent. | Assignments | Change | HRS-E-015 |
| HRS-BR-029 | A leave of absence sets the employee and employment to `OnLeave`, sets FTE to zero when unpaid, prorates accrual, and requires fit-for-work evidence on return where configured. | Leave of absence | Start and return | HRS-E-010 |
| HRS-BR-030 | A termination date may not precede the employment start date; retirement requires the configured age and completed service; an exit checklist is always initiated. | Termination | Approval | HRS-E-036 |
| HRS-BR-031 | A compensation record has a positive base amount, one currency, a valid grade, and no overlapping period for the same employee. | Compensation | Entry | HRS-E-017 |
| HRS-BR-032 | A compensation change is approved by an authorized actor other than the submitter, and the configured percentage threshold determines the required approver. | Compensation approval | Approval | HRS-E-018 |
| HRS-BR-033 | Compensation outside the grade range is blocked or warned according to configuration; a blocked amount requires an approved exception. | Compensation | Validation | HRS-E-019 |
| HRS-BR-034 | Compensation is `CONFIDENTIAL`; an employee sees their own record, and every other access requires an approved role and purpose. | Compensation | Read | HRS-E-009 |
| HRS-BR-035 | Benefit eligibility is determined by the plan version in force on the coverage start date, including waiting period and minimum FTE. | Benefits | Enrollment | HRS-E-030 |
| HRS-BR-036 | A life-event election is accepted only within the configured window after the event date, with evidence where required. | Benefits | Enrollment | HRS-E-031 |
| HRS-BR-037 | An employee has at most one Active enrollment per benefit plan on any date. | Benefits | Enrollment | HRS-E-032 |
| HRS-BR-038 | Contributions follow the coverage tier, are prorated by calendar days for a partial coverage month, and are classified pre-tax or post-tax; unpaid amounts become arrears. | Benefits | Payroll input | HRS-E-028 |
| HRS-BR-039 | Coverage ends on the plan's coverage end date, either the termination date or the end of the termination month, unless continuation is elected; continuation duration and premium follow the plan's parameterized rule. | Benefits | Termination | HRS-E-003 |
| HRS-BR-040 | A leave policy states accrual method, rate or bands, unit, ceiling, carry-forward maximum, expiry, encashment maximum, negative limit, proration basis, payout basis, and eligibility; statutory leave states jurisdiction and effective date. | Leave policy | Activation | HRS-E-003 |
| HRS-BR-041 | Accrual bands do not overlap and cover completed service from zero upward. | Leave policy | Activation | HRS-E-003 |
| HRS-BR-042 | Accrual is prorated for hire, termination, and unpaid leave using the policy's proration basis. | Leave accrual | Accrual run | HRS-E-023 |
| HRS-BR-043 | Accrual is capped at the policy ceiling; excess accrual is not credited. | Leave accrual | Accrual run | — |
| HRS-BR-044 | Carry-forward cannot exceed the policy maximum; the excess is forfeited at term end. | Leave term close | Term close | — |
| HRS-BR-045 | Carried leave is held in lots with expiry dates and expiring lots are consumed before current-term accruals. | Leave balance | Every deduction | — |
| HRS-BR-046 | Encashment is limited to the policy maximum per year; termination pays the available balance unless the policy excludes it. | Leave encashment | Request and termination | HRS-E-020 |
| HRS-BR-047 | A leave request requires sufficient balance or an approved negative balance, no overlap with approved leave, and satisfaction of the coverage rule. | Leave requests | Approval | HRS-E-020, HRS-E-021 |
| HRS-BR-048 | A half-day request is permitted only for a day-unit leave type and only at the start or end of the request. | Leave requests | Entry | HRS-E-022 |
| HRS-BR-049 | Working days and holiday treatment use the Published holiday calendar in force for the employee's location; observed dates replace nominal dates. | Leave and time | Calculation | — |
| HRS-BR-050 | Statutory leave cannot be denied when the employee meets the configured eligibility conditions; the statutory basis is recorded. | Statutory leave | Approval | HRS-E-022 |
| HRS-BR-051 | A return from statutory or medical leave that requires fit-for-work evidence is blocked until the evidence is recorded. | Statutory leave | Return | HRS-E-010 |
| HRS-BR-052 | A manual leave adjustment requires a reason code, an effective date, and approval by an authorized actor other than the requester. | Leave balances | Adjustment | HRS-E-024 |
| HRS-BR-053 | A balance may go negative only within the policy limit and only with the approval the policy requires. | Leave balances | Request and adjustment | HRS-E-020 |
| HRS-BR-054 | A shift has different start and end times, an explicit overnight indicator, and a break shorter than the shift duration. | Shifts | Entry | HRS-E-003 |
| HRS-BR-055 | A roster line does not double-book an employee and respects the configured minimum rest period between shifts. | Rosters | Publish | HRS-E-015 |
| HRS-BR-056 | Timesheet entries do not overlap in time and no date exceeds 24 hours. | Timesheets | Submit | HRS-E-025 |
| HRS-BR-057 | A paid or unpaid leave entry references an Approved leave request for that date. | Timesheets | Submit | HRS-E-022 |
| HRS-BR-058 | Overtime applies only where the job and employment type are eligible. | Overtime | Timesheet approval | HRS-E-026 |
| HRS-BR-059 | Overtime thresholds, premium codes, and pre-approval requirements follow configuration; retrospective approval requires a reason. | Overtime | Calculation | HRS-E-026 |
| HRS-BR-060 | A timesheet contributes to payroll only after manager approval. | Timesheets | Payroll input | HRS-E-027 |
| HRS-BR-061 | Approved timesheets lock at payroll cutoff; changes after cutoff are supplied in the next batch with a retro period. | Timesheets | Cutoff | HRS-E-027 |
| HRS-BR-062 | Performance goals carry weights that sum to exactly 100.00 percent. | Performance | Goal submission | HRS-E-003 |
| HRS-BR-063 | A review is finalized only when the required self and manager components are complete; the overall rating uses goal weights. | Performance | Finalization | HRS-E-003 |
| HRS-BR-064 | A calibrated rating change requires a reason and approval; an improvement plan has a start date, an end date, and at least two checkpoints. | Performance | Calibration and plan | HRS-E-003 |
| HRS-BR-065 | A course session has a valid duration, a positive capacity, and an active course; enrollment beyond capacity goes to a waitlist. | Learning | Session and enrollment | HRS-E-003 |
| HRS-BR-066 | A certification's expiry is derived from its issue date and validity period; expired certifications fail compliance checks. | Learning | Daily and report | — |
| HRS-BR-067 | A requisition is linked to an approved position or headcount plan and is approved before recruiting starts. | Recruiting | Approval | HRS-E-006 |
| HRS-BR-068 | Requisition headcount, FTE, and budgeted cost are positive; filled headcount never exceeds requisition headcount. | Recruiting | Entry and hire | HRS-E-006 |
| HRS-BR-069 | A candidate has a recorded consent and retention date; data is archived or deleted at the retention date unless a legal hold applies. | Recruiting | Create and retention | HRS-E-035 |
| HRS-BR-070 | A candidate may have only one application per requisition. | Recruiting | Create | HRS-E-007 |
| HRS-BR-071 | An offer within the grade range is approved by the authorized approver; an offer outside the range requires an approved exception. | Offers | Approval | HRS-E-033 |
| HRS-BR-072 | An offer converts to a hire only when accepted, work eligibility is verified, and contingencies are cleared. | Offers | Conversion | HRS-E-034 |
| HRS-BR-073 | ER cases are confidential; full access is limited to authorized ER roles and the assigned investigator. | Employee relations | Read | HRS-E-009 |
| HRS-BR-074 | An investigator with a conflict of interest cannot be assigned to the case. | Employee relations | Assignment | HRS-E-040 |
| HRS-BR-075 | An ER outcome is approved by an actor who is neither the investigator nor the subject. | Employee relations | Outcome | HRS-E-040 |
| HRS-BR-076 | A warning has a start date and expiry; an appeal is accepted only within the configured window. | Employee relations | Outcome and appeal | HRS-E-003 |
| HRS-BR-077 | A suspension records a start date, review date, pay treatment, and reason; the review occurs within the configured working days. | Employee relations | Suspension | HRS-E-003 |
| HRS-BR-078 | A legal hold blocks deletion, voiding, and supersession of the case and its documents until released. | Compliance | Any change | HRS-E-035 |
| HRS-BR-079 | Last working day is calculated from the notice period and unit; waiver or shortening requires the configured approval. | Offboarding | Initiation | HRS-E-036 |
| HRS-BR-080 | An exit checklist contains the configured mandatory items, each with an owner and due date; completion requires all mandatory items completed or waived with approval. | Offboarding | Completion | HRS-E-041 |
| HRS-BR-081 | Asset custody clearance is required where the asset-custody interface is available, and manually evidenced where it is not. | Offboarding | Completion | HRS-E-041 |
| HRS-BR-082 | Final pay inputs include prorated salary, unpaid absence, leave payout, notice pay in lieu, benefit deductions, and configured termination earnings. | Offboarding | Final pay | HRS-E-028 |
| HRS-BR-083 | On termination, assignments end on the termination date, benefit coverage ends or continues, and the employee is not available for new assignments. | Offboarding | Termination | HRS-E-036 |
| HRS-BR-084 | HRS documents use an active template version containing all mandatory clauses for the document type. | Documents | Issue | HRS-E-003 |
| HRS-BR-085 | An issued document records its template version, content hash, classification, issuer, and retention date; acknowledgement is recorded when received. | Documents | Issue and acknowledgement | HRS-E-003 |
| HRS-BR-086 | A retention schedule defines the minimum and maximum retention by record type and jurisdiction. | Compliance | Continuous | — |
| HRS-BR-087 | Deletion at the retention date requires approval and evidence; a legal hold overrides the retention date. | Compliance | Deletion | HRS-E-035 |
| HRS-BR-088 | A data-subject access or erasure request is fulfilled within the statutory period, subject to retention obligations and legal hold. | Compliance | Request | HRS-E-035 |
| HRS-BR-089 | A statutory extract states its jurisdiction, effective date, period, and record scope. | Compliance | Extract | — |
| HRS-BR-090 | A statutory extract stores record counts, control totals, and a content hash. | Compliance | Extract | HRS-E-028 |
| HRS-BR-091 | A payroll input batch is generated only at cutoff or with authorized early generation, and only from final timesheet, leave, compensation, benefit, and termination data. | Payroll input | Generation | HRS-E-027 |
| HRS-BR-092 | An exported payroll input batch is immutable; corrections create a new version and the prior version is superseded. | Payroll input | Export and correction | HRS-E-001 |
| HRS-BR-093 | Every exported payroll batch is reconciled to payroll results or to manually recorded result totals. | Payroll input | Period close | HRS-E-028 |
| HRS-BR-094 | Every reconciliation variance has an explanation and an approval; an unresolved variance blocks the HRS period-close checklist. | Payroll input | Reconciliation | HRS-E-028 |
| HRS-BR-095 | Labor allocation carries effective-dated legal entity, cost center, organization unit, location, job, position, optional project, FTE, and allocation percentage for each employee. | Labor allocation | Export | HRS-E-029 |
| HRS-BR-096 | Active allocation percentages sum to exactly 100.000000 per employee per effective date. | Labor allocation | Export | HRS-E-029 |
| HRS-BR-097 | Headcount counts distinct employees once; FTE is the capped sum of active assignment FTE; contractors are excluded unless configured. | Reporting | Report | — |
| HRS-BR-098 | Turnover, absence, vacancy, and span metrics state their numerator, denominator, period, and inclusion rules. | Reporting | Report | — |
| HRS-BR-099 | Compensation and pay-equity reports are aggregate and suppress any cell with fewer than the configured minimum group size. | Reporting | Report | — |
| HRS-BR-100 | Pay-equity analysis is produced only where lawful and configured, using the protected categories permitted by jurisdiction. | Reporting | Report | — |

### 4.2 Calculation Rules

Every calculation states its inputs, formula, rounding point and mode, sign convention, worked
example, and edge behavior. Unless a rule states otherwise, quantities are rounded half-up to two
decimal places at the point shown, and monetary results are rounded to the currency's minor unit.

#### HRS-CALC-001 — Leave accrual for a period

- **Inputs:** `rate` (days or hours per accrual period, from the base rate or the service band in
  force at the accrual date); `eligible_days` (calendar or working days employed in the period);
  `period_days` (calendar or working days in the period); `current_balance`; `ceiling`.
- **Formula:**
  `gross_accrual = ROUND_HALF_UP(rate × eligible_days / period_days, 2)`
  `credit = MIN(gross_accrual, MAX(ceiling − current_balance, 0))`
  `new_balance = current_balance + credit`
- **Rounding:** Gross accrual to 0.01 day/hour; credit inherits the same scale. Round once, at the
  gross accrual, before applying the ceiling.
- **Sign convention:** Accrual is positive. A negative adjustment is a separate movement type.
- **Worked example:** Rate 1.7500 days, March has 31 days, employee hired 2026-03-16, so 16 eligible
  days: `1.7500 × 16 / 31 = 0.9032`, rounded to `0.90`. With a balance of 24.60 and a ceiling of
  25.00, a November accrual of 1.75 gives `MIN(1.75, MAX(25.00 − 24.60, 0)) = 0.40`.
- **Edge cases:** A hire on the last day of the month accrues one day's fraction. A leap-year
  February uses 29 calendar days. A balance above the ceiling receives no credit until it falls
  below the ceiling. A null ceiling means no cap. A termination accrues through the last working
  day.

#### HRS-CALC-002 — Leave balance and quantity available for a new request

- **Inputs:** `opening_balance`, `accrued_to_date`, `adjustments`, `taken_to_date`,
  `encashed_to_date`, `expired_to_date`, and approved future requests not yet taken.
- **Formula:**
  `balance = opening_balance + accrued_to_date + adjustments − taken_to_date − encashed_to_date − expired_to_date`
  `available_for_request = balance − SUM(approved future requests not yet taken)`
- **Rounding:** Each component is held to 0.01; the balance is not re-rounded after the subtraction.
- **Sign convention:** `taken`, `encashed`, and `expired` are positive deductions; `adjustments` is
  signed.
- **Worked example:** Opening 0.00, accrued 21.00, taken 12.60, no adjustments, encashment, or
  expiry gives `0.00 + 21.00 − 12.60 = 8.40` days. If 2.00 days are already approved for a future
  date, the quantity available for a new request is `8.40 − 2.00 = 6.40` days.
- **Edge cases:** A negative balance is allowed only within the policy limit. A closed term is not
  recalculated except through a reopen. Encashment reduces the balance but does not affect taken
  leave.

#### HRS-CALC-003 — Carry-forward, expiry, and encashment

- **Inputs:** `term_end_balance`, `carry_forward_max`, `carry_forward_expiry_months`,
  `encashment_max_per_year`, `already_encashed`, `available_balance`, `daily_rate`.
- **Formula:**
  `carry_forward = MIN(MAX(term_end_balance, 0), carry_forward_max)`
  `forfeited = MAX(term_end_balance − carry_forward, 0)`
  `expiry_date = new_term_start + carry_forward_expiry_months months − 1 day`
  `encashable = MIN(requested, encashment_max_per_year − already_encashed, available_balance)`
  `encashment_amount = ROUND_HALF_UP(encashable × daily_rate, 2)`
- **Rounding:** Carry-forward and forfeiture to 0.01 day/hour; encashment amount to the currency
  minor unit, rounded once after multiplying.
- **Sign convention:** Carry-forward is a positive opening balance; forfeiture and expiry are
  deductions; encashment is a deduction from the balance and a positive payment input.
- **Worked example:** Balance 8.40 days, carry maximum 5.00, expiry 3 months: carry 5.00 and forfeit
  3.40; the lot expires on 2027-03-31. Encashing 5.00 days at 300.00 per day gives 1,500.00.
- **Edge cases:** `carry_forward_expiry_months = 0` means no expiry. If the term start is the last
  day of a month, month-end conventions apply. An encashment request above the available balance is
  limited to the balance and flagged for approval.

#### HRS-CALC-004 — Termination leave payout

- **Inputs:** `available_balance`, `annual_base_amount` or `monthly_base_amount`, `payout_rate_basis`,
  `contractual_daily_rate` where applicable, and the policy's payout eligibility.
- **Formula:**
  `daily_rate = annual_base / 260` when basis is `ANNUAL_SALARY_DIV_260`
  `daily_rate = monthly_base / 21.67` when basis is `MONTHLY_SALARY_DIV_21_67`
  `daily_rate = contractual_daily_rate` when basis is `CONTRACTUAL_DAILY_RATE`
  `payout = ROUND_HALF_UP(MAX(available_balance, 0) × daily_rate, 2)`
- **Rounding:** Daily rate to six decimal places; payout to the currency minor unit.
- **Sign convention:** Payout is a positive earning input. A negative balance produces zero payout
  and a separate recovery item, never a negative earning.
- **Worked example:** Annual salary 78,000.00 USD, basis annual divided by 260: daily rate
  `78,000.00 / 260 = 300.00`. Balance 6.25 days: payout `6.25 × 300.00 = 1,875.00 USD`.
- **Edge cases:** A policy that excludes payout produces zero. A balance encashed earlier in the
  year reduces the available balance. Different currencies between base and payout are not
  converted; the payout uses the compensation currency.

#### HRS-CALC-005 — Notice period and last working day

- **Inputs:** `notice_start_date`, `notice_value`, `notice_unit` (`DAYS`, `WEEKS`, `MONTHS`),
  `waiver` and `waiver_effective_date`.
- **Formula:**
  `last_working_day = notice_start_date + notice_value units − 1 day`
  For months, add calendar months first, then subtract one day (month-end conventions apply).
- **Rounding:** None; calendar arithmetic with inclusive last day.
- **Sign convention:** Positive notice extends the last working day; a waiver replaces the computed
  date with the approved date.
- **Worked example:** 30 days from 2026-09-01 gives `2026-09-01 + 30 − 1 = 2026-09-30`. Three months
  from 2026-09-01 gives `2026-12-01 − 1 = 2026-11-30`.
- **Edge cases:** Notice starting on 31 January with one month ends on 28 February in a non-leap
  year. A waiver cannot move the last working day before the notice start date. Statutory minimum
  notice overrides a shorter contractual period where the jurisdiction requires it.

#### HRS-CALC-006 — Compensation proration for a mid-period hire, change, or termination

- **Inputs:** `segment_monthly_amount`, `eligible_days`, `period_days`, and the basis
  (`CALENDAR_DAYS` or `WORKING_DAYS`).
- **Formula:**
  `segment_amount = ROUND_HALF_UP(segment_monthly_amount × eligible_days / period_days, 2)`
  `prorated_total = SUM(segment_amount)` for each compensation segment in the period.
- **Rounding:** Round each segment once to the currency minor unit, then sum. Do not round the
  monthly amount before multiplying.
- **Sign convention:** Positive earnings. Unpaid absence is a separate deduction input.
- **Worked example:** Monthly salary 6,000.00, hired 2026-04-16, 15 eligible calendar days in a
  30-day month: `6,000.00 × 15/30 = 3,000.00`. A change from 5,000.00 to 5,500.00 effective
  2026-07-16 in a 31-day month: `5,000.00 × 15/31 = 2,419.35` plus
  `5,500.00 × 16/31 = 2,838.71`, total 5,258.06.
- **Edge cases:** A termination on the first day of a month yields one eligible day if that day is
  the last working day. Working-days basis uses working days in the period and requires a published
  holiday calendar. A change effective on the first day uses the new amount for the whole period.

#### HRS-CALC-007 — Compa-ratio and range penetration

- **Inputs:** `base_amount`, `grade_min`, `grade_midpoint`, `grade_max`, all in one currency.
- **Formula:**
  `compa_ratio = base_amount / grade_midpoint`
  `range_penetration = (base_amount − grade_min) / (grade_max − grade_min)`
- **Rounding:** Ratios to four decimal places; percentages to two decimal places.
- **Sign convention:** A ratio of 1.0000 means exactly at midpoint; above 1.0000 is above midpoint.
- **Worked example:** Base 72,000.00, midpoint 80,000.00, minimum 60,000.00, maximum 100,000.00:
  compa-ratio `72,000 / 80,000 = 0.9000` (90.00 percent); range penetration
  `(72,000 − 60,000) / (100,000 − 60,000) = 12,000 / 40,000 = 0.3000` (30.00 percent).
- **Edge cases:** A missing or zero midpoint yields no compa-ratio and a configuration exception. A
  zero-width range yields no range penetration. Different currencies are rejected, never converted.

#### HRS-CALC-008 — Benefit contribution, proration, and continuation premium

- **Inputs:** `tier_employee_contribution`, `tier_employer_contribution`, `eligible_days`,
  `days_in_month`, `total_premium`, `continuation_premium_percent`.
- **Formula:**
  `employee_contribution = ROUND_HALF_UP(tier_employee_contribution × eligible_days / days_in_month, 2)`
  `employer_contribution = ROUND_HALF_UP(tier_employer_contribution × eligible_days / days_in_month, 2)`
  `continuation_premium = ROUND_HALF_UP(total_premium × continuation_premium_percent / 100, 2)`
- **Rounding:** Each contribution to the currency minor unit, rounded once after multiplication.
- **Sign convention:** Employee contribution is a deduction; employer contribution is an employer
  cost and is never deducted from pay.
- **Worked example:** Employee 120.00 and employer 300.00 for a full month; coverage starts on
  2026-06-15, giving 16 eligible days in a 30-day month: employee `120.00 × 16/30 = 64.00`, employer
  `300.00 × 16/30 = 160.00`. Continuation of a 420.00 total premium at 102 percent gives
  `420.00 × 1.02 = 428.40`.
- **Edge cases:** Coverage from the first day and through the last day is a full month. A mid-month
  termination prorates the final month unless the plan extends coverage to the end of the
  termination month, in which case the full final month applies. Arrears are separate positive
  deductions in a later period.

#### HRS-CALC-009 — Performance overall rating

- **Inputs:** Goal `weight_i` and `rating_i` for each goal; the cycle's rating scale.
- **Formula:** `overall_rating = ROUND_HALF_UP(SUM(weight_i / 100 × rating_i), 2)`.
- **Rounding:** Two decimal places, once after summing.
- **Sign convention:** Higher ratings are better; the scale's direction is configured and stated on
  the cycle.
- **Worked example:** Weights 50, 30, 20 and ratings 4, 3, 5:
  `0.50 × 4 + 0.30 × 3 + 0.20 × 5 = 2.00 + 0.90 + 1.00 = 3.90`.
- **Edge cases:** Weights that do not sum to 100.00 block calculation. A missing rating blocks
  finalization. Calibration may replace the calculated rating only with a reason and approval.

#### HRS-CALC-010 — Payroll input totals and control totals

- **Inputs:** Batch lines, each with earnings, employee deductions, and employer contributions in
  the batch currency.
- **Formula:**
  `gross_earnings = SUM(lines.earnings.amount WHERE amount IS NOT NULL)`
  `employee_deductions = SUM(lines.deductions.amount)`
  `employer_contributions = SUM(lines.employer_contributions.amount)`
  `net_input = gross_earnings − employee_deductions`
  `employee_count = COUNT(DISTINCT lines.employee_id)`
- **Rounding:** Each line amount is already at the currency minor unit; totals are exact sums and
  are not re-rounded.
- **Sign convention:** Earnings are positive, except an unpaid-absence earning line, which is
  negative and reduces gross. Deductions and employer contributions are reported as positive amounts
  in their own totals; `net_input` is gross minus employee deductions.
- **Worked example:** A 13,875.00 gross, 295.00 employee deductions, and 442.50 employer
  contributions produce net input `13,875.00 − 295.00 = 13,580.00` and employer cost
  `13,875.00 + 442.50 = 14,317.50`.
- **Edge cases:** A negative net input is flagged, not silently paid. Mixed currencies in one batch
  are rejected; one batch has one currency. Zero-value lines are retained only when they carry
  informational meaning and do not affect totals.

#### HRS-CALC-011 — Workforce metrics

- **Inputs:** Leavers, average headcount, absent days, scheduled days, vacant FTE, budgeted FTE,
  direct reports.
- **Formula:**
  `turnover_rate = leavers / average_headcount × 100`
  `absence_rate = absent_days / scheduled_days × 100`
  `vacancy_rate = vacant_fte / budgeted_fte × 100`
  `span_of_control = COUNT(direct reports)`
- **Rounding:** Percentages to two decimal places; FTE to four decimal places; counts are integers.
- **Sign convention:** Rates are positive percentages. A zero denominator yields "not applicable",
  never zero.
- **Worked example:** 12 leavers and average headcount 120 give 10.00 percent; 1,500 absent days and
  30,000 scheduled days give 5.00 percent; 10.0000 vacant FTE and 130.0000 budgeted FTE give
  `7.6923 → 7.69` percent.
- **Edge cases:** Average headcount is the mean of period-start and period-end headcount, or the
  mean of monthly headcounts when the period spans months; the method is stated on the report.
  Employees on unpaid leave are included in headcount and excluded from FTE according to
  configuration.

#### HRS-CALC-012 — Certification expiry

- **Inputs:** `issued_on`, `validity_months`.
- **Formula:** `expires_on = issued_on + validity_months months − 1 day`.
- **Rounding:** None; calendar month arithmetic with end-of-month convention.
- **Sign convention:** Expiry is the last valid day; the certification is invalid from the following
  day.
- **Worked example:** Completion on 2026-09-15 with 24 months' validity gives
  `2028-09-15 − 1 day = 2028-09-14`.
- **Edge cases:** Issue on 31 January with one month's validity expires on 28 February (29 February
  in a leap year). A null validity means no expiry and the certification remains Active until
  revoked.

### 4.3 Validation Rules

Validation rules are field- and transaction-level checks. They are enforced before the business
decision is recorded and never partially save a transaction.

| Area | Validation | Error |
|---|---|---|
| Effective dates | `effective_from` is present; `effective_to` is null or later than `effective_from`; periods for one business key do not overlap. | HRS-E-001 |
| Organization | Parent unit is not the unit itself and does not create a cycle; a unit with active children or positions cannot close. | HRS-E-002, HRS-E-003 |
| Manager | A primary assignment names one manager who is employed and active on the effective date; the manager is not the employee. | HRS-E-004 |
| Position | `budgeted_fte > 0`; job and grade are valid; grade is allowed by the job; filled FTE does not exceed budget without overfill approval. | HRS-E-003, HRS-E-005 |
| Headcount | A plan is approved before use; planned FTE is not exceeded without approval. | HRS-E-006 |
| Employee | National identifier, date of birth, and normalized name are checked for duplicates; employee number is unique. | HRS-E-007, HRS-E-008 |
| Person data | National identifier changes require evidence; dependent date of birth and relationship are valid; address periods do not overlap. | HRS-E-009 |
| Classification | Every stored data item has a classification label; a downgrade requires Data Protection Officer approval. | HRS-E-009, HRS-E-040 |
| Bank account | Account identifier, currency, country, and account holder are present; one primary account; evidence attached; approver is not the submitter. | HRS-E-011 |
| Work eligibility | A valid record exists for hire, confirmation, and new assignment; permit expiry is not before the effective date. | HRS-E-010 |
| Employment | Start date present; fixed-term end not before start; probation end not before probation start; one active employment at any time. | HRS-E-013, HRS-E-036 |
| Rehire | `rehire_eligible = true`; new employment does not overlap an active employment. | HRS-E-012, HRS-E-013 |
| Assignment | FTE greater than zero and at most 1.0; allocation percentages sum to exactly 100.000000; position has capacity; primary manager present. | HRS-E-015, HRS-E-016 |
| Compensation | Base amount positive; currency and frequency valid; grade valid; no overlap; approval by an authorized actor other than the submitter. | HRS-E-017, HRS-E-018 |
| Grade range | Base amount within minimum and maximum, or an approved exception exists when the mode is `BLOCK`. | HRS-E-019 |
| Leave request | Quantity positive; dates ordered; balance sufficient or negative permitted; no overlap; type eligible; half-day only for day unit. | HRS-E-020, HRS-E-021, HRS-E-022 |
| Leave adjustment | Reason code present; approver is not the requester; term open or reopened with approval. | HRS-E-023, HRS-E-024 |
| Timesheet | Entries do not overlap; hours per date at most 24; leave entries link to approved leave; period not locked. | HRS-E-022, HRS-E-025 |
| Overtime | Job and employment type eligible; threshold exceeded; pre-approval or retrospective reason present. | HRS-E-026 |
| Payroll batch | Cutoff reached; no duplicate batch; all lines valid; control totals equal line sums; batch currency is single. | HRS-E-027, HRS-E-028, HRS-E-038 |
| Labor allocation | Every active assignment has a valid cost center and dimension; percentages sum to 100.000000. | HRS-E-029 |
| Benefits | Employee eligible under the plan version; life event within window; no duplicate active enrollment. | HRS-E-030, HRS-E-031, HRS-E-032 |
| Offer | Offer within grade range or exception approved; start date after the application date; expiry not before extension. | HRS-E-033 |
| Conversion | Work eligibility verified and contingencies cleared before conversion to hire. | HRS-E-034 |
| ER case | Investigator is not the subject or a conflicted party; outcome approver is independent; warning and appeal dates valid. | HRS-E-040 |
| Exit | Termination date not before hire; last working day calculated; mandatory checklist items complete or waived. | HRS-E-036, HRS-E-041 |
| Documents | Template is active and contains mandatory clauses; issuer authorized; retention date present. | HRS-E-003 |
| Retention | Deletion only at or after the retention date; no legal hold; approval recorded. | HRS-E-035 |
| Duplicate records | Duplicate employee, application, benefit enrollment, and payroll batch are detected before creation. | HRS-E-007, HRS-E-032, HRS-E-038 |

### 4.4 Error Catalog

Business errors have a business meaning, a message suitable for the actor, and a recovery path.
Errors do not expose technical detail. The class follows the project's business error classes:
`VALIDATION`, `POLICY`, `DUPLICATE`, `APPROVAL`, `IMMUTABLE`, `DEPENDENCY`, `COMPLIANCE`,
`RECONCILIATION`.

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| HRS-E-001 | `VALIDATION` | Effective period overlaps or a versioned record would be overwritten. | "The effective dates overlap an existing version of this record." | Choose non-overlapping dates or correct the existing version with a new version. |
| HRS-E-002 | `VALIDATION` | Organization hierarchy would contain a cycle. | "This parent would create a reporting or organization cycle." | Choose a different parent. |
| HRS-E-003 | `VALIDATION` | Invalid organization, job, grade, plan, policy, shift, document, or other configuration reference. | "The selected reference is not valid for this date or configuration." | Select a valid reference or correct the configuration. |
| HRS-E-004 | `POLICY` | Manager is not employed or not active on the effective date. | "The selected manager is not active on the effective date." | Choose an active manager or change the effective date. |
| HRS-E-005 | `POLICY` | Position filled FTE would exceed budgeted FTE. | "This assignment would overfill the position." | Reduce FTE, choose another position, or obtain overfill approval. |
| HRS-E-006 | `POLICY` | Headcount plan would be exceeded. | "This action exceeds the approved headcount plan for the organization unit." | Obtain HRS Director overfill approval or revise the plan. |
| HRS-E-007 | `DUPLICATE` | Probable duplicate employee or duplicate application. | "A matching record already exists." | Open the existing record or confirm the difference with evidence. |
| HRS-E-008 | `DUPLICATE` | Employee number already used. | "This employee number is already in use." | Use the next number from the configured sequence. |
| HRS-E-009 | `COMPLIANCE` | Access to restricted data is not authorized or required evidence is missing. | "You are not authorized to access this information, or required evidence is missing." | Request the appropriate role or attach the required evidence. |
| HRS-E-010 | `COMPLIANCE` | Work eligibility missing or expired, or return-to-work evidence missing. | "A valid work-eligibility or return-to-work record is required." | Record the permit or evidence before proceeding. |
| HRS-E-011 | `APPROVAL` | Bank detail change lacks evidence or independent approval. | "Bank detail changes require evidence and approval by a second authorized user." | Attach evidence and obtain independent approval. |
| HRS-E-012 | `POLICY` | Rehire is not permitted. | "This former employee is not eligible for rehire." | Obtain HRS Director approval or record the correct rehire eligibility. |
| HRS-E-013 | `POLICY` | An active employment already exists for the employee. | "An active employment already exists for this employee." | End the existing employment before creating a new one. |
| HRS-E-014 | `POLICY` | Probation extension limit exceeded. | "Probation may be extended only once within the configured maximum." | Confirm, terminate, or obtain a policy exception. |
| HRS-E-015 | `VALIDATION` | Assignment allocation or roster conflicts with an existing record. | "The assignment or roster conflicts with an existing allocation or rest-period rule." | Correct the allocation or shift dates. |
| HRS-E-016 | `POLICY` | Position is not open or has no capacity. | "The selected position is not open for assignment." | Choose an open position or reopen the position. |
| HRS-E-017 | `VALIDATION` | Compensation periods overlap. | "The compensation effective period overlaps an existing record." | Correct the effective dates. |
| HRS-E-018 | `APPROVAL` | Compensation approval lacks authority or segregation. | "This change requires a different or more senior approver." | Route to an authorized approver who is not the submitter. |
| HRS-E-019 | `POLICY` | Compensation outside the grade range without exception. | "The proposed compensation is outside the grade range." | Adjust the amount or obtain an approved exception. |
| HRS-E-020 | `POLICY` | Insufficient leave balance or negative limit exceeded. | "The request exceeds the available leave balance or the negative-balance limit." | Reduce the request or obtain the required approval. |
| HRS-E-021 | `VALIDATION` | Leave request overlaps approved leave. | "This request overlaps leave that is already approved." | Choose different dates or cancel the existing request. |
| HRS-E-022 | `VALIDATION` | Leave type not eligible, statutory rule not met, or leave entry not linked to an approved request. | "This leave type or entry is not valid for the employee or date." | Select an eligible type or link the approved request. |
| HRS-E-023 | `IMMUTABLE` | Accrual term is closed. | "This leave term is closed and cannot be changed without an approved reopen." | Obtain HRS Director approval to reopen the term. |
| HRS-E-024 | `APPROVAL` | Leave adjustment lacks a reason or independent approval. | "A leave adjustment requires a reason and approval by another authorized user." | Record the reason and obtain approval. |
| HRS-E-025 | `IMMUTABLE` | Timesheet is locked or the period is closed. | "This timesheet is locked and cannot be edited." | Ask HRS to reopen it with a reason. |
| HRS-E-026 | `POLICY` | Overtime is not eligible or not approved. | "Overtime is not eligible or not approved for this employee." | Record the hours as regular time or obtain approval. |
| HRS-E-027 | `POLICY` | Payroll cutoff has passed or timesheet is unapproved. | "The payroll cutoff has passed; this change will be included in the next period." | Confirm the retro treatment or obtain cutoff exception approval. |
| HRS-E-028 | `RECONCILIATION` | Payroll input control totals or payroll result totals do not reconcile. | "The payroll input totals do not reconcile with the payroll result." | Investigate the variance and correct or approve it with evidence. |
| HRS-E-029 | `VALIDATION` | Labor allocation does not sum to 100.000000 percent. | "Labor allocation must total 100 percent for each employee and date." | Correct the allocation percentages. |
| HRS-E-030 | `POLICY` | Employee is not eligible for the benefit plan. | "The employee is not eligible for this benefit plan on the coverage date." | Select an eligible plan or correct the eligibility data. |
| HRS-E-031 | `POLICY` | Life event reported outside the allowed window. | "The life event was reported after the allowed window." | Obtain an approved exception or enroll at the next open enrollment. |
| HRS-E-032 | `DUPLICATE` | Duplicate active benefit enrollment. | "An active enrollment already exists for this plan." | Change or terminate the existing enrollment. |
| HRS-E-033 | `POLICY` | Offer outside the grade range without exception. | "The offer is outside the approved grade range." | Adjust the offer or obtain an approved exception. |
| HRS-E-034 | `COMPLIANCE` | Work eligibility not verified before conversion. | "Work eligibility must be verified before the candidate can be hired." | Complete the verification or withdraw the offer. |
| HRS-E-035 | `COMPLIANCE` | Legal hold prevents deletion, voiding, or supersession. | "This record is under legal hold and cannot be changed or deleted." | Obtain release from the Compliance Officer and Data Protection Officer. |
| HRS-E-036 | `VALIDATION` | Invalid employment, termination, retirement, or notice date or eligibility. | "The employment or termination dates are not valid for this action." | Correct the dates or confirm eligibility. |
| HRS-E-037 | `POLICY` | Position has active incumbents. | "This position still has active incumbents." | End or transfer the incumbents before closing the position. |
| HRS-E-038 | `DUPLICATE` | A current payroll input batch already exists for the pay group and period. | "A payroll input batch already exists for this pay group and period." | Open the existing batch or supersede it with a new version. |
| HRS-E-039 | `COMPLIANCE` | A data classification is being lowered without approval. | "Lowering the classification of this data requires Data Protection Officer approval." | Obtain approval and record the purpose. |
| HRS-E-040 | `APPROVAL` | Approval authority is insufficient, segregation is violated, or the actor is conflicted. | "This action requires a different or more senior approver." | Route to an authorized, non-conflicted approver. |
| HRS-E-041 | `POLICY` | A mandatory exit checklist item is incomplete or unwaived. | "A mandatory exit item is still outstanding." | Complete the item or obtain an approved waiver. |

## 5. Algorithms

Algorithms use neutral pseudocode. `ROUND_HALF_UP(x, c)` rounds to `c` decimal places, ties away
from zero. Dates are calendar dates; `ADD_MONTHS(d, m)` applies end-of-month convention. Every
algorithm states its rounding points and error behavior and includes a worked example. Algorithms
operate on the entities, rules, and calculations defined earlier in this specification; no external
algorithm is assumed.

### HRS-ALG-001 — Resolve effective-dated assignments as of a date

```text
ALGORITHM HRS-ALG-001 — Resolve assignments
INPUT:
  employee_id: uuid
  as_of_date: date
OUTPUT:
  primary_assignment: Assignment
  assignments: list<Assignment>
  total_fte: decimal(5,4)
  total_allocation: decimal(9,6)

PRECONDITIONS:
  - as_of_date is a valid calendar date

STEPS:
  1. LET rows := all Assignment records WHERE employee_id = employee_id
       AND effective_from <= as_of_date
       AND (effective_to IS NULL OR effective_to > as_of_date)
       AND status IN (Active, Planned)
  2. IF COUNT(rows) = 0 THEN RAISE HRS-E-015 ("no assignment in force")
  3. LET primary := rows WHERE assignment_type = PRIMARY
  4. IF COUNT(primary) <> 1 THEN RAISE HRS-E-015 ("primary assignment count")
  5. LET total_fte := MIN(1.0, SUM(rows.fte))
  6. LET total_allocation := SUM(rows.allocation_percent)
  7. IF total_allocation <> 100.000000 THEN RAISE HRS-E-015 ("allocation total")
  8. RETURN primary[0], rows ORDER BY effective_from, assignment_type, assignment_id, total_fte,
       total_allocation
```

- **Postconditions:** Exactly one primary assignment is returned; the allocation total is
  `100.000000`; the FTE total is capped at `1.0`.
- **Worked example:** Employee E1 has assignment A1 (`2026-01-01` to `2026-07-01`, primary,
  100.000000 percent) and A2 (`2026-07-01` to open, primary, 100.000000 percent). As of
  `2026-06-30` the algorithm returns A1; as of `2026-07-01` it returns A2. Employee E6 has a primary
  0.5000 FTE assignment at 60.000000 percent and a secondary 0.5000 FTE assignment at 40.000000
  percent; the result is one primary, total FTE `1.0000`, total allocation `100.000000`.

### HRS-ALG-002 — Post leave accrual for a period

```text
ALGORITHM HRS-ALG-002 — Post accrual
INPUT:
  leave_type_id: uuid
  accrual_date: date
OUTPUT:
  movements: list<LeaveMovement>

PRECONDITIONS:
  - accrual_date is the last day of the accrual period
  - an Active LeavePolicy exists for the leave type on accrual_date

STEPS:
  1. LET policy := the LeavePolicy version in force on accrual_date
  2. IF policy IS NULL THEN RAISE HRS-E-003
  3. FOR EACH employee with an active employment and an eligible LeaveBalance:
       3.1 LET balance := the Open LeaveBalance for the current accrual term
       3.2 IF balance IS NULL THEN create an empty Open balance with opening_balance = 0
       3.3 IF balance.status = Closed THEN RAISE HRS-E-023
       3.4 LET service_years := COMPLETED_YEARS(employee.service_start, accrual_date)
       3.5 LET rate := policy.accrual_rate, overridden by the matching accrual band for service_years
       3.6 LET eligible_days := days in the period on which the employee is employed and not on
           unpaid leave, using policy.proration_basis
       3.7 LET period_days := calendar or working days in the period, matching the proration basis
       3.8 LET gross := ROUND_HALF_UP(rate * eligible_days / period_days, 2)
       3.9 LET credit := MIN(gross, MAX(policy.ceiling - balance.available_balance, 0))
       3.10 IF credit > 0 THEN append movement {type: ACCRUAL, quantity: credit,
            effective_date: accrual_date} and update the balance fields
  4. RECOMPUTE available_balance using HRS-CALC-002 for every changed balance
  5. RETURN all appended movements
```

- **Errors:** HRS-E-003 for a missing policy; HRS-E-023 for a closed term.
- **Worked example:** Monthly rate 1.7500 days. Hire `2026-03-16`: March accrual
  `1.75 × 16/31 = 0.9032 → 0.90`; April `1.75`; May `1.75`. Taking 2.00 days in May leaves
  `0.90 + 1.75 + 1.75 − 2.00 = 2.40`. With a balance of 24.60 before a 1.75 accrual and a ceiling of
  25.00, the credit is 0.40.

### HRS-ALG-003 — Close a leave year and create carry-forward lots

```text
ALGORITHM HRS-ALG-003 — Close leave term
INPUT:
  leave_type_id: uuid
  term_end: date
OUTPUT:
  next_term_opening: list<LeaveBalance>
  lots: list<CarryForwardLot>

PRECONDITIONS:
  - term_end is the last day of the accrual term
  - every balance for the term has been accrued through term_end

STEPS:
  1. FOR EACH Open LeaveBalance for the leave type and term:
       1.1 LET available := HRS-CALC-002(balance)
       1.2 LET carry := MIN(MAX(available, 0), policy.carry_forward_max)
       1.3 LET forfeited := MAX(available - carry, 0)
       1.4 IF carry > 0 THEN
             IF policy.carry_forward_expiry_months = 0 THEN LET expires_on := null
             ELSE LET expires_on :=
               ADD_MONTHS(term_end + 1 day, policy.carry_forward_expiry_months) - 1 day
             create a lot {quantity: carry, expires_on: expires_on, source_term_end: term_end}
       1.5 Append movement {type: CARRY_FORWARD, quantity: carry, effective_date: term_end + 1 day}
       1.6 IF forfeited > 0 THEN append movement {type: FORFEITURE, quantity: forfeited,
             effective_date: term_end}
       1.7 Close the balance for the term
       1.8 Create the next-term balance with opening_balance = carry and the new lot
  2. RETURN the next-term balances and lots
```

- **Worked example:** Balance 8.40, carry maximum 5.00, expiry 3 months: carry 5.00, forfeit 3.40,
  lot expires `2027-03-31`. The next term opens with 5.00. If 2.00 days are taken by `2027-03-31`
  from the carried lot, 3.00 expire and the remaining balance is `5.00 + 5.25 − 2.00 − 3.00 = 5.25`.
- **Errors:** No error is raised for forfeiture; it is a policy outcome. A closed balance cannot be
  processed twice; the second run detects the close and does nothing.

### HRS-ALG-004 — Compose a payroll input batch

```text
ALGORITHM HRS-ALG-004 — Compose payroll input
INPUT:
  legal_entity_id: uuid
  pay_group_id: uuid
  period_start: date
  period_end: date
OUTPUT:
  batch: PayrollInputBatch

PRECONDITIONS:
  - the pay group is active and belongs to the legal entity
  - the period end is not before the period start
  - no non-superseded batch exists for the same pay group and period

STEPS:
  1. IF a current batch exists THEN RAISE HRS-E-038
  2. LET cutoff := configured cutoff for the pay group and period
  3. FOR EACH employee with an employment in force during the period:
       3.1 LET assignment := HRS-ALG-001(employee_id, period_end)
       3.2 LET comp_segments := compensation records overlapping the period
       3.3 LET base := SUM(HRS-CALC-006(segment) for each segment)
       3.4 LET timesheet := the Approved/Locked timesheet for the period
       3.5 LET paid_leave_hours := SUM of leave entries linked to Approved leave
       3.6 LET unpaid_leave := SUM of unpaid absence hours and days in the period
       3.7 LET overtime := SUM of eligible overtime hours from the timesheet
       3.8 LET benefits := active enrollments overlapping the period, using HRS-CALC-008
       3.9 LET termination := final-pay inputs when the termination date falls in the period
       3.10 Build the line with earnings, deductions, employer contributions, termination, and
            a leave-balance snapshot
  4. LET totals := HRS-CALC-010(lines)
  5. IF any employee has no verified bank account and payment is by bank THEN add a blocking
       exception and do not export
  6. LET hash := HASH(canonical serialization of lines and totals)
  7. RETURN batch in status Validated with totals, hash, and exceptions
```

- **Errors:** HRS-E-038 duplicate batch; HRS-E-027 cutoff or unapproved timesheet; HRS-E-028 total
  mismatch; HRS-E-010 missing work eligibility.
- **Worked example:** Employees A, B, and C produce base earnings `5,000.00 + 4,200.00 + 3,000.00 =
  12,200.00`, leave payout `1,875.00`, and a −200.00 unpaid-absence earning, giving gross `13,875.00`.
  Employee deductions are `120.00 + 100.00 + 75.00 = 295.00`; employer contributions are
  `180.00 + 150.00 + 112.50 = 442.50`; net input is `13,580.00`; employer cost is `14,317.50`.
  Overtime hours, where applicable, are carried as hours and priced by payroll, so they are not
  included in the HRS amount totals.

### HRS-ALG-005 — Reconcile payroll input to payroll results

```text
ALGORITHM HRS-ALG-005 — Reconcile batch
INPUT:
  batch_id: uuid
  payroll_result: PayrollRunView or manual totals
OUTPUT:
  reconciliation: ReconciliationRecord

PRECONDITIONS:
  - batch.status IN (Exported, Accepted)
  - payroll_result covers the same pay group and period

STEPS:
  1. LET input := the payroll input batch and its lines
  2. LET result := payroll_result lines or totals
  3. IF result is line-level THEN
       3.1 FOR EACH employee match input.line to result.line
       3.2 LET gross_variance := result.gross - input.gross
       3.3 LET deduction_variance := result.deductions - input.deductions
       3.4 LET employer_variance := result.employer_contributions - input.employer_contributions
     ELSE
       3.5 LET gross_variance := result.gross_total - input.control_totals.gross_earnings
       3.6 LET deduction_variance := result.deduction_total - input.control_totals.employee_deductions
       3.7 LET employer_variance := result.employer_total - input.control_totals.employer_contributions
  4. IF any variance <> 0 THEN
       4.1 Require an explanation and an approval for each variance
       4.2 IF no explanation THEN RETURN status = VarianceOpen
  5. LET reconciled := status Reconciled with variance totals, resolver, approver, and timestamp
  6. RETURN reconciled
```

- **Worked example:** Input gross 13,875.00 and payroll result 13,915.00 give a variance of +40.00.
  The cause is employee B's unpaid leave adjusted from 200.00 to 160.00, a difference of 40.00. The
  variance is explained and approved, and the batch is reconciled with a +40.00 gross variance and a
  +40.00 net variance.
- **Errors:** HRS-E-028 for an unexplained variance or a total mismatch.

### HRS-ALG-006 — Build the labor-allocation export

```text
ALGORITHM HRS-ALG-006 — Labor allocation export
INPUT:
  legal_entity_id: uuid
  effective_date: date
OUTPUT:
  export: LaborAllocationExport

PRECONDITIONS:
  - effective_date is a valid date
  - every active assignment has a cost center valid on effective_date

STEPS:
  1. FOR EACH employee with an active employment on effective_date:
       1.1 LET rows := HRS-ALG-001(employee_id, effective_date)
       1.2 LET total := SUM(rows.allocation_percent)
       1.3 IF total <> 100.000000 THEN RAISE HRS-E-029
       1.4 FOR EACH assignment in rows:
             append line {employee_id, legal_entity_id, cost_center_code, org_unit_id, location_id,
             job_id, position_id, project_code (optional), fte, allocation_percent,
             effective_from, effective_to}
  2. LET employee_count := COUNT(DISTINCT employee_id)
  3. LET allocation_total := SUM(lines.allocation_percent)
  4. LET hash := HASH(canonical serialization)
  5. IF export_id already exists with the same hash THEN RETURN the existing export
  6. RETURN export with control totals and hash; no journal entry is created
```

- **Worked example:** Employee E6 has a primary 0.5000 FTE assignment at `CC-100` with 60.000000
  percent and a secondary 0.5000 FTE assignment at `CC-200` with 40.000000 percent. The export has
  two lines and a per-employee allocation total of `100.000000`. If the percentages are 60.000000 and
  30.000000, the export is rejected with HRS-E-029.
- **Errors:** HRS-E-029 for an allocation total other than 100.000000; HRS-E-003 for an invalid cost
  center.

### HRS-ALG-007 — Compute headcount and FTE rollup

```text
ALGORITHM HRS-ALG-007 — Headcount and FTE
INPUT:
  as_of_date: date
  grouping: enum(LEGAL_ENTITY, ORG_UNIT, LOCATION, JOB, GRADE)
OUTPUT:
  rows: list<{group, headcount, fte}>

STEPS:
  1. LET employees := distinct employees with an employment in force on as_of_date and status IN
       (Active, OnLeave, Suspended)
  2. EXCLUDE employees whose employment_type = CONSULTANT unless included_by_configuration
  3. FOR EACH employee:
       3.1 LET assignments := HRS-ALG-001(employee_id, as_of_date).assignments
       3.2 LET fte := SUM(assignments.fte)
       3.3 IF the employee is on unpaid leave THEN LET fte := 0
       3.4 LET fte := MIN(1.0, fte)
       3.5 Attribute the employee once to the primary assignment's grouping value
  4. LET headcount := COUNT(employees) per group
  5. LET fte_total := SUM(employee fte) per group
  6. RETURN rows ordered by grouping value
```

- **Worked example:** Six employees on `2026-06-30`: 1.0000, 0.5000, 0.7500, 1.0000, 0.0000 on
  unpaid leave, and 1.0000 from two concurrent 0.5000 assignments. Headcount is 6 and FTE is
  `1.0000 + 0.5000 + 0.7500 + 1.0000 + 0.0000 + 1.0000 = 4.2500`. Department A holds the first four
  (4 employees, 3.2500 FTE) and department B holds the last two (2 employees, 1.0000 FTE).
- **Errors:** None; missing assignments for an active employee are reported as a data-quality
  exception, not silently dropped.

### HRS-ALG-008 — Determine benefit eligibility and coverage dates

```text
ALGORITHM HRS-ALG-008 — Benefit eligibility
INPUT:
  employee_id: uuid
  plan_id: uuid
  event_date: date
  event_type: enum(NEW_HIRE, OPEN_ENROLLMENT, LIFE_EVENT, CORRECTION)
OUTPUT:
  eligible: bool
  coverage_start: date
  coverage_end: date
  employee_contribution: money
  employer_contribution: money

STEPS:
  1. LET plan := the BenefitPlan version in force on event_date
  2. IF plan IS NULL THEN RAISE HRS-E-003
  3. LET employment := the employment in force on event_date
  4. LET eligible := employment matches plan.eligibility (employment type, FTE, service, grade,
       country)
  5. IF NOT eligible THEN RAISE HRS-E-030
  6. IF event_type = NEW_HIRE THEN
       6.1 LET eligible_date := employment.start_date + plan.waiting_period_days
       6.2 LET coverage_start := first day of the month following eligible_date
     ELSE IF event_type = LIFE_EVENT THEN
       6.3 IF event_date + window_days < reported_date THEN RAISE HRS-E-031
       6.4 LET coverage_start := event_date
     ELSE
       6.5 LET coverage_start := the later of event_date and the first day of the next month
  7. LET coverage_end := NULL unless a termination or plan end date applies
  8. LET contributions := HRS-CALC-008(plan tier, coverage_start, period end)
  9. RETURN eligible, coverage_start, coverage_end, contributions
```

- **Worked example:** Hire `2026-04-16`, waiting period 30 days: eligible date `2026-05-16`,
  coverage start `2026-06-01`. A birth on `2026-06-15` reported within the 30-day window has coverage
  start `2026-06-15`; the 16 eligible days of June produce employee 64.00 and employer 160.00 from
  full-month contributions of 120.00 and 300.00.
- **Errors:** HRS-E-030 ineligible; HRS-E-031 late life event; HRS-E-032 duplicate enrollment.

### HRS-ALG-009 — Calculate final pay inputs on termination

```text
ALGORITHM HRS-ALG-009 — Final pay inputs
INPUT:
  employment_id: uuid
  termination_date: date
  last_working_day: date
OUTPUT:
  final_lines: list<PayrollInputLine>

STEPS:
  1. LET employment := the employment being terminated
  2. IF termination_date < employment.start_date THEN RAISE HRS-E-036
  3. LET final_salary := HRS-CALC-006(monthly base, eligible days through last_working_day)
  4. LET payout := HRS-CALC-004(available leave balance, payout basis)
  5. LET notice_pay := 0
     IF notice is not worked and the policy requires payment THEN
       LET notice_pay := ROUND(monthly base / working days in month * unworked notice days, 2)
  6. LET benefit_deduction := active enrollments for the final month, using HRS-CALC-008
  7. LET termination_earnings := configured termination earnings for the reason code
  8. Build final lines: base, unpaid absence, payout, notice pay, termination earnings, benefit
       deductions, employer contributions
  9. RECOMPUTE totals with HRS-CALC-010 and attach the exit checklist reference
 10. RETURN final_lines
```

- **Worked example:** Termination `2026-09-15`, monthly salary 6,000.00, 15 eligible calendar days
  in September: final salary `3,000.00`. Leave balance 6.25 days at a 300.00 daily rate: payout
  `1,875.00`. September employee benefit 75.00 and employer 112.50. The final input totals 4,875.00
  in earnings before any other termination earnings, with 75.00 in employee deductions.
- **Errors:** HRS-E-036 invalid termination date; HRS-E-020 if the leave balance is negative and the
  policy requires recovery rather than payout.

### HRS-ALG-010 — Compute workforce metrics

```text
ALGORITHM HRS-ALG-010 — Workforce metrics
INPUT:
  period_start: date
  period_end: date
  filters: legal_entity, org_unit, location
OUTPUT:
  metrics: {turnover_rate, absence_rate, vacancy_rate, span_of_control}

STEPS:
  1. LET start_headcount := HRS-ALG-007(period_start).headcount
  2. LET end_headcount := HRS-ALG-007(period_end).headcount
  3. LET average_headcount := (start_headcount + end_headcount) / 2
  4. LET leavers := COUNT(terminations with termination_date in period)
  5. LET turnover_rate := IF average_headcount = 0 THEN NULL
       ELSE ROUND_HALF_UP(leavers / average_headcount * 100, 2)
  6. LET absent_days := SUM(approved absence days in period)
  7. LET scheduled_days := SUM(scheduled working days for employees in period)
  8. LET absence_rate := IF scheduled_days = 0 THEN NULL
       ELSE ROUND_HALF_UP(absent_days / scheduled_days * 100, 2)
  9. LET vacant_fte := SUM(position.budgeted_fte - position.filled_fte) WHERE positive
 10. LET budgeted_fte := SUM(position.budgeted_fte)
 11. LET vacancy_rate := IF budgeted_fte = 0 THEN NULL
       ELSE ROUND_HALF_UP(vacant_fte / budgeted_fte * 100, 2)
 12. LET span := COUNT(direct reports) for each manager
 13. RETURN metrics with numerator, denominator, and period for each value
```

- **Worked example:** Start headcount 118 and end headcount 122 give an average of 120; 12 leavers
  give 10.00 percent turnover. 1,500 absent days against 30,000 scheduled days give 5.00 percent.
  10.0000 vacant FTE against 130.0000 budgeted FTE gives 7.69 percent vacancy. A manager with six
  direct reports has a span of 6.
- **Errors:** None; a zero denominator returns "not applicable" with an explanation rather than a
  numeric zero.

## 6. End-to-End Processes

Processes describe how requirements combine into business outcomes. Steps name the responsible role
and the resulting business record. Exceptions state what stops the process and how it is recovered.

### HRS-PROC-001 — Hire to payroll-ready

**Trigger:** An approved hiring need. **Actors:** Line Manager, Recruiter, HRS Business Partner, HRS
Administrator, Compensation and Benefits Specialist, Payroll Liaison.

1. The line manager and HRS Business Partner confirm the position, headcount availability, job,
   grade, and budget; a requisition is raised and approved (HRS-FR-043, HRS-FR-005, HRS-FR-006).
2. The recruiter manages applications, interviews, assessments, and the offer; the offer is approved
   and accepted (HRS-FR-044, HRS-FR-045).
3. Work eligibility is verified and recorded; a missing or expired permit stops the process
   (HRS-FR-011, HRS-E-010).
4. HRS approves the hire, creating a `PendingHire` employee, a `PendingStart` employment, and a
   `Planned` primary assignment (HRS-FR-012).
5. HRS records contract terms and probation, issues the contract, and collects acknowledgement
   (HRS-FR-013, HRS-FR-052).
6. The employee provides personal, contact, emergency, dependent, and bank data; controlled changes
   are evidenced (HRS-FR-008, HRS-FR-010).
7. On the start date the employment becomes `Probation` or `Confirmed`, the employee becomes
   `Active`, the assignment becomes `Active`, and `evt.hrs.employee.hired` is published
   (HRS-SM-001, HRS-SM-002).
8. The employee enrolls in benefits within the new-hire window; coverage start is calculated
   (HRS-FR-023, HRS-ALG-008).
9. At the first payroll cutoff the employee's compensation, benefit deductions, and any paid or
   unpaid time are included in the payroll input batch and reconciled (HRS-FR-055, HRS-FR-056).

**Outcome:** An active employee with a complete record, confirmed contract, benefit coverage, and a
reconciled first pay input.

**Exceptions:** duplicate identity (HRS-E-007); position overfill (HRS-E-005); headcount overrun
(HRS-E-006); missing work eligibility (HRS-E-010); missing verified bank account (blocking payroll
exception).

### HRS-PROC-002 — Organization change and position control

**Trigger:** Reorganization, growth, or cost reduction. **Actors:** HRS Business Partner, HRS Director,
HRS Administrator, Financial Controller.

1. HRS drafts the future organization structure, positions, and headcount plan with effective dates
   (HRS-FR-001, HRS-FR-005, HRS-FR-006).
2. Approval is obtained under the approval matrix; an overlapping effective period or a hierarchy
   cycle stops the change (HRS-FR-003, HRS-E-001, HRS-E-002).
3. Approved versions are stored and take effect on their dates; before that date, current operations
   continue to use the prior versions (HRS-BR-002).
4. Affected employees are reassigned with effective-dated assignments; the allocation total must
   remain 100.000000 percent and positions must have capacity (HRS-FR-015, HRS-ALG-001).
5. The labor-allocation export is produced for the effective date and validated (HRS-FR-057,
   HRS-ALG-006).
6. The next payroll input uses the new organization and cost-center values; a change affecting a
   period already paid produces a retro input (HRS-FR-055).
7. As-of reports reconstruct the old and new structures for management and audit (HRS-FR-058).

**Outcome:** The organization change is applied once, on its effective date, with positions,
assignments, labor allocation, payroll inputs, and history consistent.

**Exceptions:** position overfill (HRS-E-005); headcount overrun (HRS-E-006); allocation not 100
percent (HRS-E-015, HRS-E-029); conflicting effective dates (HRS-E-001).

### HRS-PROC-003 — Monthly time, leave, and payroll input close

**Trigger:** Payroll calendar cutoff. **Actors:** Employee, Line Manager, HRS Administrator, Payroll
Liaison, Compensation and Benefits Specialist.

1. The pay-group calendar and cutoff are published; employees and managers are notified of the
   deadline (HRS-CFG-019).
2. Employees submit timesheets; managers approve or reject them; unapproved timesheets are excluded
   (HRS-FR-035, HRS-FR-037).
3. Leave requests are approved and accruals for the period are posted; carry-forward and expiry run
   at term end (HRS-FR-027, HRS-FR-028, HRS-FR-029, HRS-ALG-002, HRS-ALG-003).
4. Overtime is validated for eligibility and approval (HRS-FR-036).
5. HRS generates and validates the payroll input batch with control totals and blocking exceptions
   (HRS-FR-055, HRS-ALG-004).
6. The batch is exported to payroll or to the local file contract; an acceptance or rejection is
   recorded (EXT-HRS-PYR-01).
7. Payroll calculates; HRS reconciles the batch to the payroll result, explains every variance, and
   signs off (HRS-FR-056, HRS-ALG-005).
8. The period is locked for time and leave; late changes are carried as retro input to the next
   batch (HRS-FR-037, HRS-BR-061).

**Outcome:** A reconciled payroll input for the period, a locked time and leave record, and an
evidenced close.

**Exceptions:** unapproved timesheet excluded (HRS-E-027); duplicate batch (HRS-E-038); control-total
mismatch (HRS-E-028); unresolved reconciliation variance blocks the close checklist; leave term
closed (HRS-E-023).

### HRS-PROC-004 — Compensation change cycle

**Trigger:** Annual review, promotion, market adjustment, or correction. **Actors:** Compensation and
Benefits Specialist, HRS Business Partner, HRS Director, Payroll Liaison.

1. The specialist prepares an effective-dated compensation change with reason, amount, grade, and
   currency (HRS-FR-018).
2. The system validates the grade range, calculates compa-ratio and range penetration, and blocks or
   warns according to configuration (HRS-FR-020, HRS-CALC-007).
3. The change is submitted and routed by threshold; the submitter cannot approve their own change
   (HRS-FR-019, HRS-BR-032).
4. Approval is recorded with policy, actor, timestamp, and decision; a rejection or cancellation
   closes the request without payroll effect (HRS-SM-005).
5. On the effective date the change becomes `Active` and the prior record is `Superseded`;
   `evt.hrs.compensation.changed` is published (HRS-FR-019).
6. The change flows into the payroll input from its effective date; a retroactive change produces a
   retro input and is flagged (HRS-FR-055).
7. The compensation letter is issued and acknowledged; history remains available as of any date
   (HRS-FR-052, HRS-FR-021).

**Outcome:** An approved, effective-dated compensation change with correct pay input, letter, and
auditable history.

**Exceptions:** overlapping periods (HRS-E-017); self-approval or insufficient authority (HRS-E-018);
outside grade range without exception (HRS-E-019); retroactive change after cutoff.

### HRS-PROC-005 — Termination and offboarding to final pay

**Trigger:** Resignation, dismissal, redundancy, retirement, or end of contract. **Actors:** HRS
Business Partner, HRS Director, Line Manager, HRS Administrator, Payroll Liaison, Compliance Officer.

1. The termination is approved and recorded with type, reason, notice period, and last working day
   (HRS-FR-017, HRS-FR-049, HRS-CALC-005).
2. The exit checklist is initiated with owners and due dates; asset custody clearance is requested
   where the fixed-assets peer is available (HRS-FR-050, EXT-HRS-FAS-01).
3. Benefits are terminated or continuation is elected and calculated (HRS-FR-025, HRS-CALC-008).
4. Final pay inputs are prepared for prorated salary, unpaid absence, leave payout, notice pay in
   lieu, benefit deductions, and configured termination earnings (HRS-FR-051, HRS-ALG-009).
5. The final batch is validated, exported, and reconciled; a missing mandatory checklist item keeps
   the final pay status from becoming ready (HRS-FR-055, HRS-FR-056, HRS-E-041).
6. The assignment and benefit coverage end on the termination date; the employee becomes
   `Terminated`; `evt.hrs.employee.terminated` is published (HRS-SM-001, HRS-SM-002).
7. Documents, retention dates, legal holds, and rehire eligibility are recorded; the exit interview
   is completed (HRS-FR-052, HRS-FR-053).

**Outcome:** A clean exit with final pay, returned assets, ended access and benefits, retained
records, and a recorded rehire decision.

**Exceptions:** invalid termination date (HRS-E-036); outstanding mandatory checklist item (HRS-E-041);
outstanding custody; final-pay variance (HRS-E-028); legal hold preventing deletion (HRS-E-035).

### HRS-PROC-006 — Annual benefits enrollment and life events

**Trigger:** Plan renewal or open-enrollment window. **Actors:** Compensation and Benefits Specialist,
HRS Director, Employee, HRS Administrator, Payroll Liaison.

1. Plans and contribution tiers are renewed as effective-dated versions; the HRS Director approves
   the design (HRS-FR-022).
2. The open-enrollment window opens; employees review plans and elect coverage for themselves and
   dependents (HRS-FR-023).
3. Eligibility, dependent data, and evidence are validated; ineligible or duplicate elections are
   rejected (HRS-FR-023, HRS-E-030, HRS-E-032).
4. Elections are approved and contributions calculated for the new coverage period (HRS-FR-024,
   HRS-CALC-008).
5. The first payroll input after coverage start includes the new deductions and employer
   contributions; deductions are reconciled to payroll results (HRS-FR-055, HRS-FR-056).
6. Qualifying life events during the year are processed within the configured window and change
   coverage from the event date (HRS-FR-023, HRS-ALG-008).
7. Enrollment, contribution, and reconciliation reports are retained as evidence (HRS-FR-060,
   HRS-RPT-012).

**Outcome:** Correct coverage and contributions for the plan year, with reconciled payroll
deductions and evidenced elections.

**Exceptions:** late life event (HRS-E-031); ineligible employee or dependent (HRS-E-030); duplicate
active enrollment (HRS-E-032); contribution variance at reconciliation (HRS-E-028).

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: **none**; the module has no required inbound interface. Optional
peers: **Payroll (PYR)**, **General Ledger (GNL)**, **Cash and Bank (CSB)**, and **Fixed Assets (FAS)**;
their contracts are defined in §7.3, and the behavior when they are absent is defined in §7.7.
Every external entity used by the module has a local view in §2.2, every interface has a local
contract, stub, and conformance scenarios in §7.8, and every event is defined in §7.4 and §7.5.

**HRS owns:** organization units, locations, job families, jobs, grades, positions, headcount plans,
persons, employees, employments, assignments, compensation records and their history, employee bank
accounts as payee data, benefit plans and enrollments, leave types, policies, balances, requests,
holiday calendars, shifts, rosters, timesheets, performance cycles and reviews, courses, sessions,
certifications, requisitions, candidates, applications and offers, employee-relations cases, HRS
documents, exit checklists, and payroll input batches.

**HRS reads or snapshots:** legal entities, cost centers and other ledger dimensions, currency
metadata, pay groups, payroll run results, bank directory data, and asset custody data. HRS never
writes these records; it stores the identifier and the values needed as business evidence.

| Boundary question | This module's answer |
|---|---|
| Who calculates pay? | **Payroll (PYR)**. HRS supplies earnings, hours, leave, benefit, and termination inputs. HRS does not calculate gross-to-net, tax, social insurance, or net pay. |
| Who posts journals? | **General Ledger (GNL)**, through the modules that own the economic event. **HRS posts nothing.** HRS defines no debit, credit, account purpose, posting template, journal schema, or reversal. |
| Who pays employees? | **Payroll (PYR)** and the payment execution owner. HRS supplies the payee bank details and never executes a payment. |
| Who owns bank master data? | **Cash and Bank (CSB)**. HRS owns the employee payee account record and exports it. |
| Who owns assets and custody? | **Fixed Assets (FAS)**. HRS records the employee custodian reference and requests custody clearance at offboarding. |
| What does HRS supply? | Effective-dated payroll inputs and labor-allocation dimensions, as defined in §7.3 and §7.6. |
| What happens with no peer? | HRS remains fully operational: it exports the payroll input and labor allocation as local files, stores bank details with masked display and exports the authorized payee record, and records custody manually. All degraded modes are production-allowed. |
| Who owns statutory employee documents? | HRS owns the employee and dependent master; an optional GCC Employee Documents (GED) module may own the statutory document register, copies, expiry, and renewals. HRS exposes the employee/dependent master through `EXT-HRS-GED-01` and never transfers ownership of the employment record. When GED is absent, HRS's `HRDocument` and work-eligibility records remain the evidence. |

### 7.2 Required Inbound Interfaces

There are **no required inbound interfaces**. The module operates as a complete workforce
administration system with no peer present. The following local capabilities replace a required
inbound contract:

1. **Local legal-entity register.** HRS maintains legal-entity identifiers, names, registration
   countries, functional currencies, and status. Each employment snapshots the legal entity.
2. **Local dimension register.** HRS maintains cost-center codes, names, legal entities, and
   effective dates for validation and labor-allocation export.
3. **Local pay-group register.** HRS maintains pay-group code, legal entity, frequency, period
   pattern, and cutoff offset. The payroll input file carries the pay-group code.
4. **Manual payroll result import.** When payroll is absent, the Payroll Liaison records or imports
   result totals by employee and element; reconciliation (§7.3, HRS-FR-056) uses those totals and
   marks the source `MANUAL`.
5. **Manual custody declaration.** When fixed assets is absent, the exit checklist records a signed
   custody declaration from the employee and the asset owner.

The optional dimension-validation request `EXT-HRS-GNL-02` in §7.3 uses the local dimension register
as its stub and fallback. No requirement in this specification depends on a required inbound
message.

### 7.3 Provided Outbound Interfaces

All interfaces are **Optional**. Each is versioned `1.0.0`. The module must pass its own acceptance
suite against the stub before the peer exists.

**Peer error codes.** The codes below are defined locally in this specification as the receiving
module's business errors. They are not imported from, and do not require, another module
specification. Each interface's error behavior refers to this register.

| Code | Local meaning |
|---|---|
| `EXT-HRS-PYR-101` | The payroll receiver does not know the employee or employment. |
| `EXT-HRS-PYR-102` | The payroll period is closed for input. |
| `EXT-HRS-PYR-103` | A batch with the same identifier and version already exists. |
| `EXT-HRS-PYR-104` | An element code is not valid for the pay group. |
| `EXT-HRS-PYR-105` | The batch control totals do not equal the line sums. |
| `EXT-HRS-GNL-201` | A cost center or dimension value is unknown on the effective date. |
| `EXT-HRS-GNL-202` | Labor allocation does not total 100.000000 percent for an employee. |
| `EXT-HRS-GNL-203` | An export with the same identifier and content hash already exists. |
| `EXT-HRS-GNL-204` | The dimension-validation service is unavailable. |
| `EXT-HRS-CSB-301` | The bank is not found in the bank directory. |
| `EXT-HRS-CSB-302` | The account identifier format is invalid. |
| `EXT-HRS-CSB-303` | The bank-verification service is unavailable. |
| `EXT-HRS-FAS-401` | The asset register is unavailable. |
| `EXT-HRS-FAS-402` | The employee reference is not found in the asset register. |

#### EXT-HRS-PYR-01 — Payroll input batch (v1.0.0)

- **Direction:** Outbound request, this module → payroll; response payroll → this module.
- **Dependency:** Optional.
- **Owner:** Payroll accepts and validates the batch; HRS owns the batch content.
- **Purpose:** Supply effective-dated earnings, hours, leave, benefits, and termination inputs for
  one pay group and period so payroll can calculate pay.
- **Trigger:** Payroll cutoff, or an authorized early generation.
- **Request contract:**

```json
{
  "batch_id": "uuid",
  "batch_number": "PAY-2026-09-001",
  "version": 1,
  "legal_entity_id": "uuid",
  "pay_group_id": "uuid",
  "period_start": "2026-09-01",
  "period_end": "2026-09-30",
  "cutoff_at": "2026-09-18T18:00:00+04:00",
  "currency": "USD",
  "lines": [
    {
      "line_id": "uuid",
      "employee_id": "uuid",
      "employment_id": "uuid",
      "employee": {
        "display_name": "A. Yusuf",
        "date_of_birth": "1992-04-11",
        "hire_date": "2026-08-01",
        "legal_entity_id": "uuid",
        "employment_type": "PERMANENT",
        "work_pattern": "FULL_TIME",
        "tax_residency_country_code": "AE",
        "national_ids": [
          {"id_type": "TAX_ID", "country_code": "AE", "value": "784-1992-004411-1"}
        ]
      },
      "payee": {
        "bank_name": "Example Bank",
        "account_number": "012345678901234567890",
        "account_number_masked": "**** **** 4411",
        "iban": "AE070331234567890123456",
        "swift_bic": "EBILAEAD",
        "currency": "USD",
        "verification_status": "VERIFIED"
      },
      "earnings": [
        {"element_code": "BASE", "amount": {"amount": "5000.00", "currency": "USD"},
         "hours": null, "leave_type_id": null, "effective_from": "2026-09-01",
         "effective_to": "2026-09-30", "retro_period": null, "taxable": true}
      ],
      "deductions": [
        {"element_code": "BEN_EMPLOYEE", "amount": {"amount": "120.00", "currency": "USD"},
         "benefit_enrollment_id": "uuid", "pre_tax": true}
      ],
      "employer_contributions": [
        {"element_code": "BEN_EMPLOYER", "amount": {"amount": "180.00", "currency": "USD"},
         "benefit_enrollment_id": "uuid"}
      ],
      "termination": {
        "termination_date": "2026-09-15",
        "reason_code": "RESIGNATION",
        "final_pay_required": true,
        "leave_payout_days": "6.25",
        "leave_payout_amount": {"amount": "1875.00", "currency": "USD"},
        "notice_pay_amount": null
      },
      "leave_balance_snapshot": [
        {"leave_type_id": "uuid", "available_days": "6.25", "unit": "DAYS"}
      ]
    }
  ],
  "control_totals": {
    "employee_count": 3,
    "gross_earnings": "13875.00",
    "employee_deductions": "295.00",
    "employer_contributions": "442.50",
    "net_input": "13580.00"
  },
  "content_hash": "sha256:9f2c..."
}
```

The excerpt above shows employee A's line; employee B's line carries 4,200.00 base and a −200.00
unpaid-absence earning, and employee C's line carries 3,000.00 prorated base, 1,875.00 leave payout,
and 75.00 / 112.50 benefit contributions. Hours-only earnings, such as overtime, carry `hours` with a
null amount and are priced by payroll; they are excluded from the HRS amount totals.

- **Response contract:** `{"batch_id": "uuid", "accepted": true, "accepted_at": "datetime",
  "pr_run_id": "uuid", "errors": []}`. A rejection returns `accepted = false` and one or more
  errors `{"code": "EXT-HRS-PYR-101", "employee_id": "uuid|null", "element_code": "string|null",
  "message": "string"}`. The code is one of the locally defined EXT-HRS-PYR-101 to EXT-HRS-PYR-105 below.
- **Local external error expectations** (the provider publishes its own codes; the adapter maps them to these local meanings): `EXT-HRS-PYR-101` unknown employee or employment; `EXT-HRS-PYR-102` pay period
  closed; `EXT-HRS-PYR-103` duplicate batch; `EXT-HRS-PYR-104` invalid element code; `EXT-HRS-PYR-105` control-total
  mismatch.
- **Success result:** Batch accepted with a payroll run reference; HRS stores the response as
  evidence.
- **Idempotency:** `batch_id` plus `version`. A replay of the same pair returns the original
  response and creates no second payroll input. A new version supersedes the prior version.
- **Timing:** Before payroll calculation for the period. HRS does not report the batch as accepted
  until a success response is recorded.
- **Data ownership:** Payroll may store the batch and its lines. Payroll must not alter HRS employee,
  compensation, leave, or benefit records; corrections flow back as errors to a new HRS version.
- **Standalone stub:** Accept a batch with a valid schema and known employees; validate that control
  totals equal line sums and that one currency is used; store it; return a deterministic
  `pr_run_id`; reject duplicate `batch_id + version`, unknown employees, and total mismatches.
- **Conformance scenarios:**
  1. Valid batch with three employees and control totals 13,875.00 / 295.00 / 442.50 / 13,580.00 →
     accepted once; replay returns the same `pr_run_id`.
  2. Unknown employee identifier → rejected with `EXT-HRS-PYR-101`; no partial acceptance.
  3. Control total 13,875.00 while lines sum to 13,915.00 → rejected with `EXT-HRS-PYR-105`.
  4. Duplicate batch for the same pay group and period → rejected with `EXT-HRS-PYR-103`; HRS opens or
     supersedes the existing batch.

#### EXT-HRS-GNL-01 — Labor allocation dimensions (v1.0.0)

- **Direction:** Outbound request, this module → general ledger; response general ledger → this
  module.
- **Dependency:** Optional.
- **Owner:** General ledger validates and stores the dimensions; HRS owns the allocation content.
- **Purpose:** Supply the effective-dated distribution of each employee's labor across legal
  entity, cost center, organization unit, location, job, position, and optional project so that
  labor cost can be allocated. **No journal entry is produced by this interface.**
- **Trigger:** Payroll period, organization change, or period close.
- **Request contract:**

```json
{
  "export_id": "uuid",
  "legal_entity_id": "uuid",
  "effective_date": "2026-07-01",
  "lines": [
    {"employee_id": "uuid", "cost_center_code": "CC-100", "org_unit_id": "uuid",
     "location_id": "uuid", "job_id": "uuid", "position_id": "uuid", "project_code": "PRJ-7",
     "fte": "0.5000", "allocation_percent": "60.000000",
     "effective_from": "2026-07-01", "effective_to": null}
  ],
  "control_totals": {"employee_count": 1, "line_count": 2, "allocation_total": "100.000000"},
  "content_hash": "sha256:4b1d..."
}
```

- **Response contract:** `{"export_id": "uuid", "accepted": true, "validated_at": "datetime",
  "errors": []}`; rejection errors follow the same shape as the payroll response.
- **Local external error expectations** (the provider publishes its own codes; the adapter maps them to these local meanings): `EXT-HRS-GNL-201` unknown cost center or dimension value; `EXT-HRS-GNL-202`
  allocation does not total 100.000000; `EXT-HRS-GNL-203` duplicate export identifier.
- **Idempotency:** `export_id` plus content hash. Replaying the same export returns the original
  result. A changed allocation is a new export with a new identifier.
- **Timing:** Before the labor cost is allocated for the period; HRS does not wait for a journal,
  because HRS creates none.
- **Data ownership:** The general ledger may store dimension values and the allocation snapshot. It
  must not change HRS assignments or compensation.
- **Standalone stub:** Validate the schema, known cost centers, and the 100.000000 total per
  employee; store the export; return a deterministic acceptance. Reject duplicates and unknown
  dimensions.
- **Conformance scenarios:**
  1. Two lines for one employee at 60.000000 and 40.000000 percent → accepted; no journal created.
  2. Lines at 60.000000 and 30.000000 percent → rejected with `EXT-HRS-GNL-202`.
  3. Replay of the same `export_id` and hash → returns the original acceptance.
  4. Unknown cost center `CC-999` → rejected with `EXT-HRS-GNL-201`; HRS retains the export for correction.

#### EXT-HRS-GNL-02 — Dimension validation (v1.0.0)

- **Direction:** Outbound request for validation, this module → general ledger; response general
  ledger → this module.
- **Dependency:** Optional.
- **Owner:** General ledger owns the chart of dimensions.
- **Purpose:** Confirm that cost centers, organization-unit dimension values, and legal-entity
  references used by HRS are valid on a date.
- **Trigger:** Position or assignment creation, payroll batch validation, or labor-allocation
  export.
- **Request contract:** `{"request_id": "uuid", "legal_entity_id": "uuid",
  "as_of_date": "2026-07-01", "cost_center_codes": ["CC-100", "CC-200"],
  "org_unit_codes": ["D100"]}`.
- **Response contract:** `{"request_id": "uuid", "valid": false,
  "results": [{"code": "CC-100", "valid": true},
  {"code": "CC-999", "valid": false, "reason": "not found"}]}`.
- **Local external error expectations** (the provider publishes its own codes; the adapter maps them to these local meanings): `EXT-HRS-GNL-204` dimension service unavailable; the caller falls back
  to the local register.
- **Idempotency:** `request_id`; the request is a read and creates no business effect.
- **Timing:** Before the dependent record is saved. Failure falls back to the local register and is
  recorded as a validation source.
- **Data ownership:** The general ledger returns validation only; HRS stores the result and the
  source (`PEER` or `LOCAL`).
- **Standalone stub:** Validate against the local dimension register and return the same response
  shape with `source = LOCAL`.
- **Conformance scenarios:**
  1. All codes valid → `valid = true`; the position is saved.
  2. One unknown code → `valid = false` with the specific code; the position is not saved.
  3. Peer unavailable → HRS uses the local register, records `source = LOCAL`, and continues.

#### EXT-HRS-CSB-01 — Employee bank detail verification (v1.0.0)

- **Direction:** Outbound request, this module → cash and bank; response cash and bank → this module.
- **Dependency:** Optional.
- **Owner:** Cash and bank owns the bank directory and validation rules.
- **Purpose:** Confirm that the employee's bank is known, active, and consistent with the supplied
  account details before the account is verified for payroll.
- **Trigger:** Employee bank account creation or change.
- **Request contract:** `{"request_id": "uuid", "employee_id": "uuid", "bank_name": "Example Bank",
  "bank_country_code": "AE", "swift_bic": "EBILAEAD",
  "iban": "AE070331234567890123456", "currency": "USD"}`.
- **Response contract:** `{"request_id": "uuid", "verified": true, "bank_id": "uuid",
  "masked_account": "**** **** 3456", "checked_at": "datetime", "reason": null}`.
- **Local external error expectations** (the provider publishes its own codes; the adapter maps them to these local meanings): `EXT-HRS-CSB-301` bank not found; `EXT-HRS-CSB-302` invalid account format;
  `EXT-HRS-CSB-303` verification service unavailable.
- **Idempotency:** `request_id`; verification is a read and creates no bank master data.
- **Timing:** Before the bank account becomes `VERIFIED`; a pending account can still be stored and
  does not block the employee record.
- **Data ownership:** Cash and bank returns verification only. HRS stores the employee payee account
  and its evidence; it does not create a company bank account.
- **Standalone stub:** Validate the bank against the local bank directory and the IBAN account
  format; return `verified = true` and a deterministic masked value, with `source = LOCAL`.
- **Conformance scenarios:**
  1. Known bank and valid IBAN → verified; the account becomes `VERIFIED` after independent
     approval.
  2. Invalid IBAN format → `verified = false` with `EXT-HRS-CSB-302`; the account remains `PENDING`.
  3. Service unavailable → HRS records `source = LOCAL`, uses the local directory, and flags the
     account for annual attestation.

#### EXT-HRS-FAS-01 — Asset custodian reference and custody clearance (v1.0.0)

- **Direction:** Outbound request, this module → fixed assets; response fixed assets → this module.
- **Dependency:** Optional.
- **Owner:** Fixed assets owns the asset register and custody link.
- **Purpose:** Provide the custodian reference when an employee holds assets, and request custody
  clearance at offboarding so the exit checklist can be completed.
- **Trigger:** Asset assignment to an employee, or offboarding checklist initiation.
- **Request contract:** `{"request_id": "uuid",
  "operation": "CUSTODIAN_REFERENCE|CUSTODY_CLEARANCE", "employee_id": "uuid",
  "as_of_date": "2026-09-30"}`.
- **Response contract:** `{"request_id": "uuid", "employee_id": "uuid",
  "assets_held": [{"asset_id": "uuid", "description": "Laptop", "custody_start_date": "2025-02-01"}],
  "clearance": false, "checked_at": "datetime", "source": "PEER|LOCAL"}`.
- **Local external error expectations** (the provider publishes its own codes; the adapter maps them to these local meanings): `EXT-HRS-FAS-401` asset register unavailable; `EXT-HRS-FAS-402` employee
  reference not found.
- **Idempotency:** `request_id` plus `employee_id` plus date; a replay returns the same snapshot.
- **Timing:** Custody clearance is requested before the last working day and must be resolved before
  the checklist item is completed.
- **Data ownership:** Fixed assets owns the asset and custody records. HRS stores only the reference,
  the clearance result, and the checklist evidence.
- **Standalone stub:** Return `assets_held = []`, `clearance = null`, `source = LOCAL`; HRS requires a
  manual custody declaration and records it as checklist evidence.
- **Conformance scenarios:**
  1. Two assets held → `clearance = false`; the asset-return item remains open.
  2. No assets held → `clearance = true`; the item can be completed.
  3. Peer unavailable → `source = LOCAL`, manual declaration required, and the degradation is
     recorded in §7.7.

#### EXT-HRS-GED-01 — Employee and dependent master view (v1.0.0)

- **Direction:** Outbound response (HRS → GED), in response to a GED synchronisation request.
- **Dependency:** Optional. GED may use its manual master mode when this interface is absent.
- **Owner:** HRS (owns the employee, employment, and dependent identity data).
- **Purpose:** Give the statutory document register the minimum employee and dependent identity,
  employment, nationality, and status data it needs to resolve document requirements.
- **Trigger:** GED onboarding/synchronisation, a hire/change/termination event, or a scheduled
  reconciliation.
- **Request contract:** `{"request_id": "uuid", "legal_entity_id": "uuid", "as_of": "2026-12-07",
  "changed_since": "datetime|null", "include_dependents": true}`.
- **Response contract:** `{"request_id": "uuid", "as_of": "2026-12-07", "batch_id": "uuid",
  "employees": [{"employee_id": "uuid", "person_id": "uuid", "legal_entity_id": "uuid",
  "display_name": "string", "nationality_country_code": "AE", "employee_category": "NATIONAL|
  EXPATRIATE|GCC|DOMESTIC|OTHER", "employment_status": "Active|OnLeave|Suspended|Terminated",
  "hire_date": "date", "termination_date": "date|null", "job_id": "uuid", "position_id": "uuid",
  "department_id": "uuid", "dependents": [{"dependent_id": "uuid", "relationship": "SPOUSE|CHILD|
  OTHER", "display_name": "string", "nationality_country_code": "AE", "date_of_birth": "date",
  "residency_status": "string|null"}]}], "next_cursor": "string|null", "content_hash": "string"}`.
- **Local external error expectations** (GED publishes its own codes; the adapter maps them):
  `EXT-HRS-GED-401` employee not found; `EXT-HRS-GED-402` dependent data restricted; `EXT-HRS-GED-403`
  synchronisation cursor invalid.
- **Idempotency:** `request_id` plus `batch_id` plus `content_hash`; a replay returns the same batch.
- **Timing:** At onboarding and at least daily while the document register is active; a termination
  is supplied before the final working day.
- **Data ownership:** HRS owns the employee/dependent master. GED stores a snapshot and document
  records only; it never writes HRS data.
- **Standalone stub:** Return a deterministic employee with two dependents and `next_cursor = null`;
  an unknown `legal_entity_id` returns an empty batch, not a fabricated employee.
- **Conformance scenarios:**
  1. Active UAE expatriate with spouse and one child → one employee, two dependents, nationality and
     category present.
  2. Terminated employee after the as-of date → status `Terminated`, termination date present, no
     active work-eligibility assumption.
  3. Replay of the same `request_id` and `batch_id` → same `content_hash`, no duplicate snapshot.

### 7.4 Published Events

Events are business facts in the past tense. Each event has a canonical name, a version, a trigger,
an ordering key, an idempotency key, and consumers. Delivery is at-least-once. Consumers must be
idempotent by `event_id`, must tolerate unknown optional fields, and must apply events by their
effective date rather than by arrival order. HRS publishes in effective-date order per key and
retries with the same `event_id`.

```json
{
  "event": "evt.hrs.employee.hired",
  "version": "1.0.0",
  "trigger": "Hire effective date reached and employee becomes Active",
  "key": "legal_entity_id + employee_id",
  "idempotency_key": "event_id",
  "consumers": ["PYR", "GNL", "CSB"],
  "payload": {
    "event_id": "uuid",
    "employee_id": "uuid",
    "person_id": "uuid",
    "employment_id": "uuid",
    "legal_entity_id": "uuid",
    "hire_date": "date",
    "employment_type": "PERMANENT",
    "work_pattern": "FULL_TIME",
    "pay_group_id": "uuid",
    "job_id": "uuid",
    "position_id": "uuid",
    "org_unit_id": "uuid",
    "location_id": "uuid",
    "cost_center_code": "CC-100",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.hrs.employee.changed",
  "version": "1.0.0",
  "trigger": "Approved effective-dated change to an employee's assignment, organization, manager, location, cost center, grade, or employment terms",
  "key": "legal_entity_id + employee_id",
  "idempotency_key": "event_id",
  "consumers": ["PYR", "GNL"],
  "payload": {
    "event_id": "uuid",
    "employee_id": "uuid",
    "employment_id": "uuid",
    "assignment_id": "uuid",
    "legal_entity_id": "uuid",
    "change_type": "TRANSFER|PROMOTION|DEMOTION|MANAGER_CHANGE|LOCATION_CHANGE|TYPE_CHANGE|COST_CENTER_CHANGE|OTHER",
    "effective_date": "date",
    "changed_fields": ["org_unit_id", "cost_center_code", "manager_employee_id"],
    "before_summary": {"org_unit_id": "uuid", "cost_center_code": "CC-100"},
    "after_summary": {"org_unit_id": "uuid", "cost_center_code": "CC-200"},
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.hrs.employee.terminated",
  "version": "1.0.0",
  "trigger": "Termination or retirement becomes effective",
  "key": "legal_entity_id + employee_id",
  "idempotency_key": "event_id",
  "consumers": ["PYR", "GNL", "CSB"],
  "payload": {
    "event_id": "uuid",
    "employee_id": "uuid",
    "employment_id": "uuid",
    "legal_entity_id": "uuid",
    "termination_date": "date",
    "last_working_day": "date",
    "termination_type": "RESIGNATION|DISMISSAL|REDUNDANCY|RETIREMENT|END_OF_CONTRACT|DEATH|OTHER",
    "reason_code": "string",
    "final_pay_required": true,
    "rehire_eligible": false,
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.hrs.leave.approved",
  "version": "1.0.0",
  "trigger": "Leave request approved",
  "key": "legal_entity_id + employee_id",
  "idempotency_key": "event_id",
  "consumers": ["PYR"],
  "payload": {
    "event_id": "uuid",
    "leave_request_id": "uuid",
    "employee_id": "uuid",
    "legal_entity_id": "uuid",
    "leave_type_id": "uuid",
    "start_date": "date",
    "end_date": "date",
    "quantity": "5.00",
    "unit": "DAYS|HOURS",
    "paid": true,
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.hrs.compensation.changed",
  "version": "1.0.0",
  "trigger": "Approved compensation change becomes Active",
  "key": "legal_entity_id + employee_id",
  "idempotency_key": "event_id",
  "consumers": ["PYR"],
  "payload": {
    "event_id": "uuid",
    "employee_id": "uuid",
    "employment_id": "uuid",
    "legal_entity_id": "uuid",
    "compensation_id": "uuid",
    "effective_date": "date",
    "change_reason": "PROMOTION|ANNUAL_REVIEW|MARKET_ADJUSTMENT|DEMOTION|TRANSFER|CORRECTION|OTHER",
    "new_compensation": {
      "base_amount": {"amount": "66000.00", "currency": "USD"},
      "pay_frequency": "ANNUAL",
      "grade_id": "uuid"
    },
    "approval_id": "uuid",
    "occurred_at": "datetime"
  }
}
```

| Event | Ordering key | Duplicate behavior | Out-of-order behavior |
|---|---|---|---|
| `evt.hrs.employee.hired` | `legal_entity_id + employee_id` | A replay with the same `event_id` is ignored by the consumer and has no second effect. | A hire arriving after a later change is applied first by effective date; the consumer replays missing effective-dated changes from the payroll input contract. |
| `evt.hrs.employee.changed` | `legal_entity_id + employee_id` | Ignored by `event_id`; the latest effective version wins. | An older change arriving after a newer one is retained but does not overwrite the newer effective version; the consumer re-resolves as of the requested date. |
| `evt.hrs.employee.terminated` | `legal_entity_id + employee_id` | Ignored by `event_id`; a duplicate final-pay request is not created. | A termination arriving before an earlier change does not reopen the employment; effective-dated history is preserved. |
| `evt.hrs.leave.approved` | `legal_entity_id + employee_id` | Ignored by `event_id`; the leave request is applied once. | Leave events are applied by start date; a cancellation arriving later is a separate approved cancellation and reduces the paid quantity. |
| `evt.hrs.compensation.changed` | `legal_entity_id + employee_id` | Ignored by `event_id`; no duplicate pay change. | The consumer applies the compensation version effective on the pay period date; a later-arriving older version does not replace a newer one. |

### 7.5 Consumed Events

Both consumed events are **Optional**. They exist only to improve reconciliation when payroll is
present. When they are absent, the Payroll Liaison records result totals manually.

```json
{
  "event": "evt.pyr.run.calculated",
  "version": "1.0.0",
  "producer": "PYR",
  "trigger": "Payroll run calculated for a pay group and period",
  "key": "legal_entity_id + pay_group_id + period_end",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "legal_entity_id": "uuid",
    "pay_group_id": "uuid",
    "period_start": "date",
    "period_end": "date",
    "gross_total": "money",
    "net_total": "money",
    "occurred_at": "datetime"
  }
}
```

```json
{
  "event": "evt.pyr.run.committed",
  "version": "1.0.0",
  "producer": "PYR",
  "trigger": "Payroll run committed with its accounting entry",
  "key": "legal_entity_id + pay_group_id + period_end",
  "payload": {
    "event_id": "uuid",
    "payroll_run_id": "uuid",
    "legal_entity_id": "uuid",
    "pay_group_id": "uuid",
    "pay_date": "date",
    "net_total": "money",
    "journal_id": "uuid",
    "occurred_at": "datetime"
  }
}
```

**Consumption rules.** HRS records the result against the matching payroll input batch. A duplicate
`event_id` is ignored. A result for an older period does not overwrite a newer reconciliation for the
same batch. An event with an unknown `payroll_run_id` is retained as an unmatched result and shown on
the reconciliation report; it is not discarded. Unknown optional fields are ignored. HRS does not
consume the payroll journal as an accounting record and does not post anything in response.

### 7.6 General Ledger Posting Contract

#### 7.6.1 No posting by this module

**HRS does not post journals.** The module creates no journal entry, no journal line, no debit or
credit, no account purpose mapping, no posting template, no reversal, no period selection for
accounting, and no rounding residual. It has no journal JSON schema and no `source_event_id` for a
ledger. The accounting consequences of hiring, compensation, leave, time, benefits, and termination
are recognized by payroll when it calculates and commits pay, and by the general ledger when it
accepts the resulting journals. HRS has no account purposes and maps to no chart of accounts.

| Business event | Accounting consequence | HRS action | Posting owner |
|---|---|---|---|
| Hire, transfer, promotion, demotion | Future payroll expense and labor allocation change | Emit effective-dated assignment, compensation, and labor-allocation data | PYR calculates; GNL posts the payroll journal; GNL allocates by the HRS dimension export |
| Compensation change | Future payroll expense change | Emit an effective-dated compensation input and event | PYR calculates; GNL posts |
| Leave taken, leave accrual, leave payout | Payroll expense, leave liability or payout | Emit paid/unpaid hours and payout inputs | PYR calculates and posts through its own journal contract |
| Timesheet and overtime | Payroll expense | Emit hours and overtime inputs | PYR calculates and posts |
| Benefit enrollment and contribution | Payroll deduction, employer benefit cost, benefit payable | Emit employee and employer contribution inputs | PYR calculates and posts |
| Termination | Final payroll expense and settlement | Emit final pay inputs, leave payout, and termination date | PYR calculates and posts |
| Organization and cost-center change | Allocation of labor cost across dimensions | Emit the labor-allocation dimension export | GNL consumes the dimensions; PYR/GNL own the amounts and postings |

#### 7.6.2 Payroll input contract (what HRS exports instead of a journal)

The complete JSON shape is defined in `EXT-HRS-PYR-01`. The contract is:

| Contract element | Content | Rule |
|---|---|---|
| Batch header | `batch_id`, `batch_number`, `version`, `legal_entity_id`, `pay_group_id`, `period_start`, `period_end`, `cutoff_at`, `currency`, `content_hash` | One currency per batch; one current non-superseded batch per pay group and period. |
| Employee line | `line_id`, `employee_id`, `employment_id`, `employee`, `payee`, `earnings[]`, `deductions[]`, `employer_contributions[]`, `termination`, `leave_balance_snapshot[]` | One line per employee per batch. |
| Employee snapshot | `display_name`, `date_of_birth`, `hire_date`, `legal_entity_id`, `employment_type`, `work_pattern`, `tax_residency_country_code`, `national_ids[]` | Minimum identity and tax-jurisdiction data payroll needs; restricted fields are sent only to authorized payroll. |
| Earnings | `element_code`, `amount` or `hours`, `leave_type_id`, `effective_from`, `effective_to`, `retro_period`, `taxable` | Amounts are exact decimals in the batch currency; hours are decimal strings. `retro_period` identifies a prior period being corrected. |
| Deductions | `element_code`, `amount`, `benefit_enrollment_id`, `pre_tax` | Employee contributions only; employer amounts are never deducted from pay. |
| Employer contributions | `element_code`, `amount`, `benefit_enrollment_id` | Employer cost inputs; not part of net pay. |
| Termination | `termination_date`, `reason_code`, `final_pay_required`, `leave_payout_days`, `leave_payout_amount`, `notice_pay_amount` | Present only when the termination falls in the period. |
| Leave snapshot | `leave_type_id`, `available_days`, `unit` | Evidence of the balance used for payout and of the balance carried forward. |
| Control totals | `employee_count`, `gross_earnings`, `employee_deductions`, `employer_contributions`, `net_input` | Must equal the sums of the lines exactly; a mismatch rejects the batch. |

Semantics: earnings are positive except an unpaid-absence earning line, which is negative and reduces
gross; employee deductions and employer contributions are positive amounts in their own totals;
`net_input = gross_earnings − employee_deductions`; the batch currency is the pay group's currency;
a line may carry a null amount with hours when payroll owns the rate, and such hours are excluded
from the amount totals. Rounding is at the line, to the currency minor unit, before totals are
computed. The batch is immutable after export; a correction is a new version with a new `batch_id`
and the prior version marked `Superseded`. Idempotency is `batch_id + version`. A rejection leaves HRS
data intact and produces a corrected version.

#### 7.6.3 Labor-allocation dimension contract (what HRS exports instead of a journal)

The complete JSON shape is defined in `EXT-HRS-GNL-01`. The contract is:

| Contract element | Content | Rule |
|---|---|---|
| Export header | `export_id`, `legal_entity_id`, `effective_date`, `content_hash` | One export per legal entity and effective date; immutable once accepted. |
| Allocation line | `employee_id`, `cost_center_code`, `org_unit_id`, `location_id`, `job_id`, `position_id`, `project_code`, `fte`, `allocation_percent`, `effective_from`, `effective_to` | Effective-dated; one line per employee and dimension combination. |
| Control totals | `employee_count`, `line_count`, `allocation_total` | `allocation_total` is the sum of all line percentages; each employee's lines sum to `100.000000`. |
| Accounting content | **None** | No account code, debit, credit, amount, currency, journal, or posting date. The export distributes dimensions, not money. |

Semantics: allocation percentages are decimal strings with six decimal places; `fte` has four
decimal places; percentages for one employee on one date sum to exactly `100.000000`; residual
rounding from percentage derivation is assigned to the employee's primary assignment before export.
The export is a reference-data instruction. GNL or payroll decides the amounts and the postings.

#### 7.6.4 Period, reversal, rounding, idempotency, and rejection

- **Period:** HRS has no accounting period. Its operational period is the pay-group cutoff and the
  leave accrual term. It does not select or reopen a ledger period.
- **Reversal:** HRS does not reverse journals. An incorrect payroll input is superseded by a new
  version; an incorrect labor allocation is superseded by a new export. The prior version remains
  for audit.
- **Rounding:** Payroll input amounts are rounded per line to the currency minor unit before totals;
  labor-allocation percentages are held to six decimal places and must total exactly. HRS has no
  journal rounding residual because it has no journal.
- **Idempotency:** Payroll input is keyed by `batch_id + version`; labor allocation by `export_id +
  content_hash`. Replaying either returns the original result and creates no second business effect.
- **Rejection:** If a peer rejects an export, HRS keeps the batch or export, records the peer error,
  alerts the Payroll Liaison or HRS Administrator in business terms, and allows a corrected version.
  No financial posting is created or reversed by HRS, because HRS never posted.

### 7.7 Standalone and Degraded Modes

No peer is Required, so every mode below is **production-allowed**. The module informs the actor in
business terms, retains the data needed to complete the interaction later, and never blocks core
workforce administration.

| Peer absent | Capability lost | What still works | Actor message | Retained for later | Production allowed |
|---|---|---|---|---|---|
| **Payroll (PYR)** | Automated gross-to-net calculation, payslip generation, payment execution, automated result reconciliation | Org, employee lifecycle, compensation, benefits, leave, time, performance, learning, recruiting, ER, offboarding, and reporting; payroll input is generated to the local file contract and imported manually into any payroll process | "Payroll is not connected. The payroll input file has been generated with control totals and is ready for manual processing." | The validated batch, control totals, content hash, and exported file; result totals can be recorded manually for reconciliation | Yes |
| **General Ledger (GNL)** | Automated dimension validation and automatic consumption of the labor-allocation export | Local dimension register; labor allocation validated locally and exported as a file; HRS has no posting to lose | "The general ledger is not connected. Labor allocation has been validated locally and exported for finance." | The export, local dimension register, validation results, and content hash | Yes |
| **Cash and Bank (CSB)** | Automated bank verification and bank master lookup | Bank details are stored, masked, evidenced, independently approved, and exported to payroll; local bank directory used for format checks | "Bank verification is local. The account has been checked against the local directory and is pending annual attestation." | The account record, evidence, verification source, and attestation date | Yes |
| **Fixed Assets (FAS)** | Automated asset custody lookup and clearance | Exit checklist records a manual custody declaration signed by the employee and the asset owner; no asset master is created | "Asset custody is confirmed manually for this exit." | The signed declaration, asset description, and checklist evidence | Yes |

**No-peer mode.** With no peers at all, HRS remains a complete workforce administration system:
employee records, organization, positions, compensation, benefits, leave, time, performance,
learning, recruiting, ER, offboarding, documents, and reporting all operate. Payroll input and labor
allocation are produced as versioned local files. No journal exists, so no accounting function is
lost from HRS's scope.

### 7.8 Contract Test Scenarios

Every interface and every event is accepted against the stub defined with it. The scenarios below
are the minimum acceptance suite.

| ID | Interface or event | Scenario | Expected result |
|---|---|---|---|
| CT-01 | EXT-HRS-PYR-01 | Valid batch for three employees with control totals 13,875.00 / 295.00 / 442.50 / 13,580.00 | Accepted once; `pr_run_id` returned; replay returns the same result |
| CT-02 | EXT-HRS-PYR-01 | Duplicate `batch_id` and `version` | Rejected with `EXT-HRS-PYR-103`; no second effect |
| CT-03 | EXT-HRS-PYR-01 | Line sum 13,915.00 but control total 13,875.00 | Rejected with `EXT-HRS-PYR-105`; no partial acceptance |
| CT-04 | EXT-HRS-PYR-01 | Unknown employee identifier | Rejected with `EXT-HRS-PYR-101`; employee identified in the error |
| CT-05 | EXT-HRS-GNL-01 | Employee at 60.000000 and 40.000000 percent | Accepted; no journal created |
| CT-06 | EXT-HRS-GNL-01 | Employee at 60.000000 and 30.000000 percent | Rejected with `EXT-HRS-GNL-202` |
| CT-07 | EXT-HRS-GNL-01 | Replay of the same `export_id` and hash | Original acceptance returned; no duplicate export |
| CT-08 | EXT-HRS-GNL-01 | Unknown cost center `CC-999` | Rejected with `EXT-HRS-GNL-201`; export retained for correction |
| CT-09 | EXT-HRS-GNL-02 | All cost centers valid on the date | `valid = true`; dependent record saved |
| CT-10 | EXT-HRS-GNL-02 | One invalid cost center | `valid = false` with the specific code; record not saved |
| CT-11 | EXT-HRS-GNL-02 | Peer unavailable | Local register used; `source = LOCAL`; record saved |
| CT-12 | EXT-HRS-CSB-01 | Known bank and valid IBAN | `verified = true`; account becomes `VERIFIED` after independent approval |
| CT-13 | EXT-HRS-CSB-01 | Invalid IBAN format | `verified = false` with `EXT-HRS-CSB-302`; account remains `PENDING` |
| CT-14 | EXT-HRS-CSB-01 | Peer unavailable | Local verification; `source = LOCAL`; annual attestation required |
| CT-15 | EXT-HRS-FAS-01 | Employee holds two assets | `clearance = false`; asset-return item remains open |
| CT-16 | EXT-HRS-FAS-01 | Employee holds no assets | `clearance = true`; item can be completed |
| CT-17 | EXT-HRS-FAS-01 | Peer unavailable | `source = LOCAL`; manual declaration required |
| CT-18 | `evt.hrs.employee.hired` | Same event delivered twice | Consumer applies it once by `event_id` |
| CT-19 | `evt.hrs.employee.changed` | Older change arrives after a newer change | Older change does not overwrite the newer effective version |
| CT-20 | `evt.hrs.employee.terminated` | Termination arrives after final pay input was exported | Consumer records the termination; no duplicate final pay |
| CT-21 | `evt.hrs.leave.approved` | Leave approval replayed | Applied once; no duplicate paid leave |
| CT-22 | `evt.hrs.compensation.changed` | Compensation event arrives out of order | Consumer applies the version effective on the pay period date |
| CT-23 | Standalone, no PYR | Generate the payroll input file and record manual result totals | File contains control totals and hash; reconciliation uses `MANUAL` source |
| CT-24 | Standalone, no GNL | Export labor allocation with the local register | File validates at 100.000000; no journal and no account purpose |
| CT-25 | Standalone, no CSB or FAS | Verify a bank locally and complete custody manually | Account is `PENDING` until attestation; checklist records the signed declaration |

## 8. Reports and Inquiries

Reports are defined by the business question, grain, parameters, columns, totals, drill-down target,
recipients, and reconciliation purpose. Layout and chart type are out of scope.

#### HRS-RPT-001 — Headcount and FTE

- **Business question:** How many people and how much FTE do we have as of a date, by legal entity,
  organization unit, location, job, or grade?
- **Grain:** One row per grouping combination and as-of date.
- **Parameters:** As-of date, grouping, legal entity, include/exclude unpaid leave, include/exclude
  contractors.
- **Columns:** Grouping value, headcount, FTE, active count, on-leave count, vacant FTE.
- **Totals:** Headcount and FTE totals per grouping and overall.
- **Drill-down:** Employee and assignment list.
- **Recipients:** HRS Business Partners, HRS Director, finance business partners.
- **Reconciliation purpose:** Reconcile to the employee register and position control; explain any
  difference between headcount and payroll employee count.

#### HRS-RPT-002 — Organization chart and span of control

- **Business question:** What does the organization look like on a date, and how many people does
  each manager directly and indirectly lead?
- **Grain:** One row per manager and organization unit as of the date.
- **Parameters:** As-of date, legal entity, organization unit, include secondary relationships.
- **Columns:** Manager, organization unit, direct reports, indirect reports, span of control, FTE
  managed, vacancy under the manager.
- **Totals:** Headcount and FTE under each manager.
- **Drill-down:** Direct and indirect report list.
- **Recipients:** HRS Business Partners, HRS Director.
- **Reconciliation purpose:** Confirm reporting-line integrity and that every active employee has one
  primary manager.

#### HRS-RPT-003 — Position control and vacancy

- **Business question:** Which positions are budgeted, filled, vacant, frozen, or overfilled?
- **Grain:** One row per position as of a date.
- **Parameters:** Legal entity, organization unit, position status, job, grade, as-of date.
- **Columns:** Position code, title, job, grade, organization unit, location, budgeted FTE, filled
  FTE, vacancy FTE, status, incumbents, overfill reference.
- **Totals:** Budgeted, filled, and vacant FTE.
- **Drill-down:** Position and assignment list.
- **Recipients:** HRS Business Partners, hiring managers, finance.
- **Reconciliation purpose:** Reconcile position FTE to the headcount plan and to active
  assignments.

#### HRS-RPT-004 — Employee master register

- **Business question:** What is the current and historical employee population, and which records
  are incomplete or expiring?
- **Grain:** One row per employee.
- **Parameters:** Legal entity, organization unit, status, hire-date range, data classification.
- **Columns:** Employee number, display name, job, position, organization unit, location, manager,
  status, hire date, latest termination date, work-eligibility expiry, bank verification status.
- **Totals:** Employee count by status.
- **Drill-down:** Employee record, subject to classification access.
- **Recipients:** HRS Administrators, auditors.
- **Reconciliation purpose:** Reconcile headcount, payroll input employee count, and work-eligibility
  exceptions.

#### HRS-RPT-005 — Lifecycle event register

- **Business question:** Which hires, changes, leaves, returns, terminations, retirements, and
  rehires happened in a period?
- **Grain:** One row per lifecycle event.
- **Parameters:** Period, event type, legal entity, organization unit, reason code.
- **Columns:** Event date, employee, event type, from-value, to-value, reason, approver, effective
  date, event identifier.
- **Totals:** Event counts by type and organization.
- **Drill-down:** The employment, assignment, or compensation record.
- **Recipients:** HRS Business Partners, auditors, payroll liaison.
- **Reconciliation purpose:** Reconcile headcount movement and payroll input changes to recorded
  events.

#### HRS-RPT-006 — Turnover analysis

- **Business question:** How many employees left, why, and how does turnover compare by organization
  and period?
- **Grain:** One row per period and organization unit.
- **Parameters:** Period, organization unit, legal entity, voluntary/involuntary, reason code.
- **Columns:** Average headcount, leavers, voluntary leavers, involuntary leavers, turnover rate,
  prior-period rate, top reason.
- **Totals:** Weighted turnover rate for the selected scope.
- **Drill-down:** Leaver list and termination records.
- **Recipients:** HRS Director, HRS Business Partners.
- **Reconciliation purpose:** Reconcile leavers to the lifecycle register and to final-pay batches.

#### HRS-RPT-007 — Leave balance and leave liability

- **Business question:** What leave has each employee accrued, taken, carried, encashed, or
  forfeited, and what is the value of the outstanding balance?
- **Grain:** One row per employee and leave type as of a date.
- **Parameters:** As-of date, leave type, legal entity, organization unit, minimum balance.
- **Columns:** Opening balance, accrued, taken, adjustments, encashed, expired, available balance,
  daily rate, liability amount.
- **Totals:** Days and liability amount by leave type and organization.
- **Drill-down:** Balance movement history and leave requests.
- **Recipients:** HRS Administrators, finance, auditors.
- **Reconciliation purpose:** Verify the balance equation and reconcile payout inputs to payroll.
  The liability amount is management information for finance; it is not a journal from HRS.

#### HRS-RPT-008 — Absence analysis

- **Business question:** How much absence is occurring, by type, organization, and period, and is it
  increasing?
- **Grain:** One row per employee, leave type, and period.
- **Parameters:** Period, organization unit, leave category, statutory/non-statutory.
- **Columns:** Scheduled days, absent days, absence rate, episodes, average episode length, paid and
  unpaid split.
- **Totals:** Absence rate and days by organization.
- **Drill-down:** Leave requests and timesheet entries.
- **Recipients:** Line managers, HRS Business Partners, compliance.
- **Reconciliation purpose:** Reconcile to approved leave and to payroll paid/unpaid leave inputs.

#### HRS-RPT-009 — Time, overtime, and cutoff exceptions

- **Business question:** Which timesheets, overtime claims, and late changes will affect the payroll
  input, and which are exceptions?
- **Grain:** One row per employee and pay period.
- **Parameters:** Pay group, period, exception type, organization unit.
- **Columns:** Scheduled hours, worked hours, scheduled-versus-worked variance, approved hours,
  overtime hours, unapproved timesheets, late changes, retro hours, excluded employees, exception
  reason.
- **Totals:** Hours and exception counts.
- **Drill-down:** Timesheet and payroll input line.
- **Recipients:** Payroll Liaison, line managers, HRS Administrators.
- **Reconciliation purpose:** Reconcile approved timesheets to the payroll input hours and control
  totals.

#### HRS-RPT-010 — Compensation distribution and compa-ratio

- **Business question:** How is compensation distributed across grades and ranges, and where are
  employees positioned relative to midpoint?
- **Grain:** One row per grade and compa-ratio band.
- **Parameters:** As-of date, legal entity, grade, organization unit, currency.
- **Columns:** Employee count, minimum, midpoint, maximum, average base, median base, compa-ratio
  band, average range penetration.
- **Totals:** Count and average base by grade; no individual amounts in aggregate cells below the
  suppression threshold.
- **Drill-down:** Authorized employee-level list.
- **Recipients:** Compensation and Benefits Specialist, HRS Director.
- **Reconciliation purpose:** Reconcile active compensation records to the base earnings in payroll
  input.

#### HRS-RPT-011 — Compensation change audit

- **Business question:** Which compensation changes were made, by whom, for what reason, and with
  what approval?
- **Grain:** One row per compensation change.
- **Parameters:** Period, legal entity, change reason, approver, status.
- **Columns:** Employee, prior amount, new amount, change percent, effective date, submitted by,
  approved by, policy, status, retro flag.
- **Totals:** Change count and total value by reason and approver.
- **Drill-down:** The compensation record and approval evidence.
- **Recipients:** Auditors, Compensation and Benefits Specialist, HRS Director.
- **Reconciliation purpose:** Reconcile approved changes to the payroll input and detect changes
  without approval.

#### HRS-RPT-012 — Benefits enrollment and contribution reconciliation

- **Business question:** Who is enrolled in which plan, what should be deducted, and what was
  actually deducted through payroll?
- **Grain:** One row per employee and plan for a plan period.
- **Parameters:** Plan year, legal entity, plan, coverage tier, reconciliation status.
- **Columns:** Coverage tier, covered dependents, employee contribution, employer contribution,
  payroll deduction, variance, coverage start and end.
- **Totals:** Contribution totals and variance.
- **Drill-down:** Enrollment and payroll input line.
- **Recipients:** Compensation and Benefits Specialist, Payroll Liaison.
- **Reconciliation purpose:** Reconcile HRS-calculated contributions to payroll deductions and
  identify arrears or over-deductions.

#### HRS-RPT-013 — Payroll input register and reconciliation

- **Business question:** Which payroll input batches were produced, accepted, rejected, and
  reconciled, and what were their control totals?
- **Grain:** One row per batch and employee line, with a batch summary.
- **Parameters:** Pay group, period, legal entity, batch status, reconciliation status.
- **Columns:** Batch number, version, employee, gross earnings, employee deductions, employer
  contributions, net input, payroll result, variance, reconciliation status.
- **Totals:** Control totals and variances per batch.
- **Drill-down:** Batch line, export response, and reconciliation evidence.
- **Recipients:** Payroll Liaison, HRS Business Partner, auditors.
- **Reconciliation purpose:** Primary evidence that HRS inputs equal payroll results or that every
  variance is explained and approved.

#### HRS-RPT-014 — Labor allocation by dimension

- **Business question:** How is employee labor distributed across cost centers, departments,
  locations, jobs, positions, and projects for a period?
- **Grain:** One row per employee and dimension combination.
- **Parameters:** Effective date or period, legal entity, cost center, organization unit, project.
- **Columns:** Employee, cost center, organization unit, location, job, position, project, FTE,
  allocation percentage, employee allocation total.
- **Totals:** Employee count, line count, and allocation total; every employee must total
  100.000000 percent.
- **Drill-down:** Assignment and export line.
- **Recipients:** Financial Controller, payroll, HRS Business Partners.
- **Reconciliation purpose:** Verify the 100 percent allocation rule and reconcile the exported
  dimensions to active assignments.

#### HRS-RPT-015 — Compliance training and certification expiry

- **Business question:** Who is required to complete mandatory training or hold a certification,
  and who is incomplete or expired?
- **Grain:** One row per employee and required course or certification.
- **Parameters:** As-of date, jurisdiction, organization unit, mandatory only, days to expiry.
- **Columns:** Course or certification, due date, completion date, score, expiry date, status, days
  to expiry, manager.
- **Totals:** Compliance percentage and exception count.
- **Drill-down:** Training record and certification document.
- **Recipients:** Compliance Officer, line managers, HRS Business Partners.
- **Reconciliation purpose:** Reconcile the mandatory roster to completion records and to
  certification expiry.

#### HRS-RPT-016 — Recruiting pipeline

- **Business question:** Which requisitions are open, how full is the pipeline, and how long is it
  taking to fill?
- **Grain:** One row per requisition and stage.
- **Parameters:** Legal entity, organization unit, requisition status, period.
- **Columns:** Requisition, position, headcount, applications, screened, interviewed, offers,
  accepted, hires, days open, target fill date.
- **Totals:** Headcount and applications by requisition and organization.
- **Drill-down:** Application and offer.
- **Recipients:** Recruiters, hiring managers, HRS Business Partners.
- **Reconciliation purpose:** Reconcile requisition headcount to hires and accepted offers.

#### HRS-RPT-017 — Employee relations case register

- **Business question:** Which ER cases are open, ageing, closed, or under appeal, and what outcomes
  were recorded?
- **Grain:** One row per case.
- **Parameters:** Period, case type, status, organization unit, investigator.
- **Columns:** Case number, type, subject (restricted), investigator, opened date, target close,
  status, outcome type, warning expiry, appeal status, age in days.
- **Totals:** Case counts and ageing buckets.
- **Drill-down:** Case record, only for authorized ER roles.
- **Recipients:** HRS Business Partners, Compliance Officer, HRS Director; auditors receive
  aggregated, de-identified counts.
- **Reconciliation purpose:** Reconcile disciplinary outcomes to warnings and terminations, and
  confirm no case is deleted while under legal hold.

#### HRS-RPT-018 — Exit checklist status

- **Business question:** Which exits are in progress, what is outstanding, and which final pay
  inputs are ready?
- **Grain:** One row per termination and exit checklist.
- **Parameters:** Period, organization unit, checklist status, final-pay status.
- **Columns:** Employee, termination date, last working day, mandatory items complete, items
  pending, items waived, asset clearance, final-pay status, rehire eligibility, completion date.
- **Totals:** Checklist counts by status and overdue item count.
- **Drill-down:** Checklist item and evidence.
- **Recipients:** HRS Business Partners, Payroll Liaison, Compliance Officer.
- **Reconciliation purpose:** Reconcile terminations to final-pay batches and confirm no mandatory
  clearance is outstanding.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

Segregation is stated as business capability pairs that must not be held by the same actor for the
same transaction. Where an organization is too small to separate the roles, the conflict is recorded
as an approved, time-bound exception by the HRS Director and reviewed by the auditor.

| Conflicting capability pair | Why it conflicts | Control |
|---|---|---|
| Create or change an employee record **vs** approve the payroll input containing that employee | A fictitious or altered employee could be paid | Different actors; payroll input approval checks the employee master change log |
| Submit a compensation change **vs** approve it | Unauthorized pay increase | Approver must not be the submitter (HRS-BR-032) |
| Submit a bank detail change **vs** approve or verify it | Payment diversion | Independent approver and evidence (HRS-BR-021) |
| Request leave **vs** approve the same leave | Unauthorized absence | Manager or HRS approver other than the requester; self-approval blocked |
| Submit a timesheet **vs** approve the same timesheet | Inflated hours or overtime | Manager approval; HRS audit sample |
| Initiate a termination **vs** approve the final pay input | Improper final settlement | HRS Business Partner approves final pay; HRS Director approves dismissal |
| Enroll in a benefit plan **vs** reconcile benefit contributions to payroll | Undetected benefit error | Benefits Specialist reconciles; employee cannot reconcile their own deduction |
| Investigate an ER case **vs** approve its outcome | Predetermined outcome | Independent outcome approver (HRS-BR-075) |
| Create a position or headcount plan **vs** approve it | Unbudgeted headcount | HRS Director or delegated approver |
| Generate a payroll input batch **vs** reconcile it to payroll results | Self-review of errors | Payroll Liaison reconciles; HRS Business Partner signs off |
| Issue an HRS document **vs** acknowledge it as the recipient | False acknowledgement | Recipient acknowledges; HRS cannot acknowledge on the recipient's behalf except with recorded evidence |
| Change a data classification **vs** approve access to the newly restricted data | Unauthorized disclosure | Data Protection Officer approves classification downgrades and access exceptions |
| Approve a retention deletion **vs** execute it | Premature destruction | Data Protection Officer and Compliance Officer approve; HRS Administrator executes |

### 9.2 Approval Matrix

Approval thresholds are configuration. The matrix below is the default; each row states the policy
that must be recorded with the approval evidence.

| Object or action | Condition | Required approver | Delegation | Dual control |
|---|---|---|---|---|
| Hire | Any hire | HRS Business Partner | Time-bound, recorded | No |
| Hire | Director level or above, or over headcount plan | HRS Director | Time-bound, recorded | No |
| Headcount overfill | Planned FTE exceeded | HRS Director | Not delegable | No |
| Position creation or closure | Any position | HRS Business Partner | Time-bound, recorded | No |
| Compensation change | Increase up to and including 10.00 percent | HRS Business Partner | Time-bound, recorded | No |
| Compensation change | Increase above 10.00 percent and up to 25.00 percent | HRS Director | Not delegable | No |
| Compensation change | Increase above 25.00 percent, or outside grade range | HRS Director and Reward Committee | Not delegable | Yes, two approvers |
| Bank detail change | Any change | HRS Administrator and Payroll Liaison, different actors | Not delegable | Yes, two actors |
| Leave request | Within balance and coverage rule | Line Manager | Time-bound, recorded | No |
| Leave request | Negative balance or coverage exception | HRS Business Partner | Time-bound, recorded | No |
| Timesheet | Any timesheet | Line Manager | Time-bound, recorded | No |
| Timesheet reopening after lock | Any reopening | HRS Administrator with reason | Not delegable | No |
| Termination | Resignation or end of contract | HRS Business Partner | Time-bound, recorded | No |
| Termination | Dismissal, redundancy, or retirement | HRS Director | Not delegable | No |
| Final pay input | Any termination | HRS Business Partner and Payroll Liaison | Not delegable | Yes, two actors |
| Benefit plan design | New plan or contribution change | HRS Director | Not delegable | No |
| Offer | Within grade range | HRS Business Partner | Time-bound, recorded | No |
| Offer | Above grade maximum | HRS Director | Not delegable | No |
| Requisition | Within headcount plan | Line Manager and HRS Business Partner | Time-bound, recorded | No |
| Requisition | Above headcount plan | HRS Director | Not delegable | No |
| ER outcome | Warning or suspension | HRS Director, not the investigator | Not delegable | No |
| ER outcome | Dismissal | HRS Director and Compliance Officer | Not delegable | Yes, two approvers |
| Payroll input export | Any batch | HRS Business Partner | Time-bound, recorded | No |
| Labor allocation export | Any export | HRS Business Partner | Time-bound, recorded | No |
| Retention deletion | Any deletion | Data Protection Officer and Compliance Officer | Not delegable | Yes, two approvers |
| Data access exception | Restricted or special category | Data Protection Officer | Not delegable | No |

An approval records the object, policy, requestor, approver, role, decision, timestamp, and reason.
Delegation is recorded with a start and end date and cannot exceed the delegator's authority. A
delegated approval is attributed to both actors. The **Reward Committee** is a dual-control body of
the HRS Director and one additional director authorized for reward decisions; its approval is
recorded as two decisions under the same policy.

### 9.3 Audit Trail

The module retains the following evidence. It is readable by authorized auditors and cannot be
changed by any actor.

1. **Effective-dated history.** Every version of an organization unit, position, assignment,
   compensation, leave policy, leave balance, benefit enrollment, and employment is retained with
   its effective period, version number, change reason, and supersession link.
2. **Lifecycle events.** Every state transition in §2.4 records the actor, role, timestamp, reason,
   before-summary, and after-summary.
3. **Approval evidence.** Every approval records the policy, requestor, approver, role, decision,
   timestamp, delegation reference where used, and any rejection reason.
4. **Sensitive access.** Every read, change, export, or attempted access to `CONFIDENTIAL`,
   `RESTRICTED`, or `SPECIAL_CATEGORY` data records the actor, role, purpose, record, field set, and
   outcome.
5. **Compensation history.** Every compensation record retains its approver, effective date, change
   reason, and prior amount, and cannot be deleted while the employee record is retained.
6. **Documents.** Every document retains its template identifier and version, content hash, issuer,
   issue date, acknowledgement evidence, classification, and retention date.
7. **Exports and batches.** Every payroll input batch and labor allocation export retains its
   content hash, control totals, export ID, peer response, and supersession chain.
8. **Reconciliation.** Every reconciliation records the input totals, result totals, variance,
   explanation, approver, and timestamp.
9. **Legal hold.** Every hold records the authority, scope, start date, review date, release date,
   and the records affected.
10. **Deletion.** Every deletion or anonymization records the approval, legal basis, record scope,
    and date. Deleted content is not recoverable through normal business access.

### 9.4 Reconciliation and Period Controls

HRS closes its own operational period before payroll calculation. The HRS close checklist has four
items: time and leave finalized; compensation and benefits final; payroll input validated and
exported; payroll input reconciled. The first three must be complete before payroll calculates; the
fourth must be complete before the HRS period is signed off.

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Leave balance equation `opening + accrued + adjustments − taken − encashed − expired = available` | Continuous and at each accrual | Zero | Correct the movement with an approved adjustment; investigate the source |
| Leave balances vs approved future leave | Each accrual and term close | Zero | Recalculate reservations; correct unapproved or stale requests |
| Position filled FTE vs active assignments | Continuous and at period close | Zero | Correct the assignment or position; overfill requires approval |
| Headcount vs payroll input employee count | Each payroll batch | Zero | Investigate missing or extra employees; hold the batch if unresolved |
| Benefit contributions vs payroll deductions | Each payroll batch | Zero except documented rounding at the currency minor unit | Record arrears or correct the enrollment; variance report |
| Payroll input control totals vs line sums | Each batch validation and export | Zero | Correct the line data; reject the batch |
| Payroll input vs payroll results | Each payroll run | Zero except explained and approved variances | Explain, approve, and correct in the next batch; unresolved variance blocks sign-off |
| Labor allocation per employee | Each export | Exactly 100.000000 percent | Correct the assignment allocation; reject the export |
| Statutory and compliance extracts vs source registers | Each extract | Zero | Re-run the extract; retain both versions with evidence |

**Period controls.** The time and leave period is locked at payroll cutoff. A reopen requires HRS
Administrator authority and a reason, and any resulting change is supplied as retro input. The leave
accrual term closes after the final accrual and before the next term opens; a reopen requires HRS
Director approval. HRS does not open, close, or reopen a general-ledger period and has no authority
over accounting periods.

**Correction windows.** A correction to a closed time or leave period is allowed only through the
reopen process, with evidence, and is reported on the next reconciliation. A correction to a
payroll input already accepted by payroll is a new batch version and a retro input; it never edits
the prior batch.

### 9.5 Compliance and Retention

**Jurisdiction-specific rules.** The following are configuration with jurisdiction and effective
date, not universal rules: statutory leave types, durations, paid weeks, eligibility, notice
minima, retirement age and service, working-time limits and rest periods, minimum wage references
(used only as a validation flag, not a payroll calculation), work-eligibility requirements, and
record-retention periods. HRS records the jurisdiction on the employee's employment and applies the
rule in force on the relevant date. HRS does not provide legal advice or determine immigration status.

**Data protection principles.** Locally restated: process employee data lawfully, fairly, and
transparently; collect it for specified and legitimate purposes; minimize it; keep it accurate;
retain it only as long as necessary; protect its integrity and confidentiality; and be able to
demonstrate compliance. Consent is not used as the routine basis for employment processing where
the employment relationship makes consent non-free; the module records the lawful basis and any
consent where consent is genuinely appropriate. Special category data requires an additional
condition and tighter access.

**Records and retention.** The default retention period is seven years after the end of employment
for the employee file, contracts, lifecycle events, compensation history, leave records, time
records, training records, ER outcomes, and exit checklists, unless a jurisdiction requires a
longer period or a legal hold applies. Recruiting candidate data is retained for the configured
period after the decision, default 12 months. Documents under legal hold are retained until release.
Retention periods are configuration and are stated on each document and record.

**Legal hold.** A legal hold may be placed by the Compliance Officer or Data Protection Officer on
an employee, case, document set, or period. It prevents deletion, voiding, and supersession, and it
overrides retention expiry. Release requires both the Compliance Officer and the Data Protection
Officer and is recorded.

**Statutory workforce reporting.** HRS produces the extracts in HRS-FR-054 with jurisdiction, period,
record counts, control totals, and content hash. Payroll statutory filings, tax statements, and
social-insurance filings are outside HRS and remain with payroll.

**Auditor access.** Auditors receive read-only access to approvals, effective-dated history,
reconciliation evidence, and aggregated ER metrics. Access to identifiable ER or special-category
data requires a recorded purpose and Data Protection Officer approval.

## 10. Configuration Parameters

Configuration is business policy. Each parameter states its scope and effective timing; a change
that affects an open period or an exported batch is applied from the next period unless the
parameter states otherwise. Parameters are versioned and approved under §9.2.

| ID | Parameter | Type | Default | Allowed values or range | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| HRS-CFG-001 | Full-time weekly hours | decimal(5,2) | 40.00 | 1.00–168.00 | Legal entity | Denominator for FTE; 20 contracted hours give 0.5000 FTE | New assignments and reports from the effective date |
| HRS-CFG-002 | FTE cap per employee | decimal(4,2) | 1.00 | 0.10–2.00 | Module | Caps the sum of concurrent assignment FTE for workforce reporting | Reports and exports from the effective date |
| HRS-CFG-003 | Headcount inclusion rules | object {include_unpaid_leave: bool, include_contractors: bool} | {true, false} | Boolean pair | Legal entity | Defines which populations count in headcount and FTE | Reports from the effective date |
| HRS-CFG-004 | Probation defaults | object {default_months: int, max_extension_months: int, auto_confirm: bool} | {3, 3, false} | Months 0–12; extension 0–6 | Legal entity / employment type | Default probation length, maximum extension, and automatic confirmation | New employments from the effective date |
| HRS-CFG-005 | Default notice period | object {value: int, unit: DAYS\|WEEKS\|MONTHS} | {30, DAYS} | 0–365 days equivalent | Grade / employment type | Default notice used to calculate the last working day | Terminations from the effective date |
| HRS-CFG-006 | Retirement eligibility | object {age: int, min_service_years: int} | {60, 10} | Age 50–75; service 0–40 | Jurisdiction | Minimum age and completed service for retirement | Retirements from the effective date |
| HRS-CFG-007 | Leave year start | enum(CALENDAR_YEAR\|HIRE_ANNIVERSARY\|CUSTOM) | CALENDAR_YEAR | Listed values; custom month and day | Leave policy | Defines the accrual term and carry-forward date | Next accrual term |
| HRS-CFG-008 | Leave accrual defaults | object {frequency: MONTHLY\|PER_PAY_PERIOD\|ANNUAL, ceiling: decimal} | {MONTHLY, 25.00} | Frequency list; ceiling 0–999.99 | Leave policy | Default accrual frequency and maximum balance | Next accrual run |
| HRS-CFG-009 | Maximum carry-forward | decimal(7,2) | 5.00 | 0.00–999.99 | Leave policy | Maximum leave moved into the next term; excess forfeited | Next term close |
| HRS-CFG-010 | Carry-forward expiry months | int | 3 | 0–24; 0 means no expiry | Leave policy | Expiry date of carried leave | Next term close |
| HRS-CFG-011 | Maximum encashment per year | decimal(7,2) | 5.00 | 0.00–999.99 | Leave policy | Maximum leave convertible to pay without termination | Next request |
| HRS-CFG-012 | Negative leave limit | decimal(7,2) | 3.00 | 0.00–99.99 | Leave policy | Maximum negative balance; zero prohibits negative | Next request |
| HRS-CFG-013 | Leave payout daily-rate basis | enum(ANNUAL_SALARY_DIV_260\|MONTHLY_SALARY_DIV_21_67\|CONTRACTUAL_DAILY_RATE) | ANNUAL_SALARY_DIV_260 | Listed values | Jurisdiction / leave policy | Daily rate used for encashment and termination payout | Terminations and encashments from the effective date |
| HRS-CFG-014 | Overtime thresholds | object {daily_hours: decimal, weekly_hours: decimal} | {8.00, 40.00} | 0–24 daily; 0–168 weekly | Legal entity / job | Hours beyond the threshold are overtime hours | Timesheets from the effective date |
| HRS-CFG-015 | Benefit waiting period | int | 30 | 0–365 | Benefit plan | Days after hire before benefit eligibility | New enrollments |
| HRS-CFG-016 | Life-event window | int | 30 | 0–180 | Benefit plan / jurisdiction | Days after a qualifying event within which an election is accepted | New life-event elections |
| HRS-CFG-017 | Continuation terms | object {premium_percent: decimal, max_months: int} | {102.00, 18} | 100.00–200.00; 1–36 months | Benefit plan / jurisdiction | Premium and maximum duration of continuation coverage | New terminations |
| HRS-CFG-018 | Compensation approval threshold | decimal(5,2) | 10.00 | 0.00–100.00 | Legal entity | Percentage increase above which HRS Director approval is required | Compensation changes submitted after the change |
| HRS-CFG-019 | Payroll cutoff | object {day_of_month: int, time: string, time_zone: string} | {20, "18:00", location time zone} | Day 1–28; valid time and zone | Pay group | Last moment for inclusion in the current payroll input batch | Next pay period |
| HRS-CFG-020 | Grade-range enforcement mode | enum(BLOCK\|WARN) | BLOCK | Listed values | Legal entity | Blocks or warns when compensation is outside the grade range | Compensation validation after the change |
| HRS-CFG-021 | Headcount overfill approval required | bool | true | Boolean | Legal entity | Requires HRS Director approval when planned FTE is exceeded | Hires and positions from the effective date |
| HRS-CFG-022 | Duplicate match threshold | decimal(3,2) | 0.85 | 0.50–1.00 | Module | Similarity above which a name-and-date-of-birth match is flagged as probable duplicate | New employee records |
| HRS-CFG-023 | Retention defaults | object {employee_years_after_termination: int, candidate_months_after_decision: int} | {7, 12} | Employee 1–30; candidate 1–60 | Jurisdiction | Default retention periods, subject to legal hold | New records and retention runs |
| HRS-CFG-024 | Minimum rest between shifts | decimal(4,2) | 11.00 | 0.00–24.00 | Jurisdiction / location | Minimum rest before a roster line is accepted | Rosters published after the change |
| HRS-CFG-025 | Payroll export format | enum(JSON_V1\|CSV_V1) | JSON_V1 | Listed values | Legal entity | Format of the payroll input file when payroll is absent or file-based | Next export |
| HRS-CFG-026 | Reporting small-cell minimum | int | 5 | 1–50 | Jurisdiction / report | Minimum group size before an aggregate cell is suppressed | Reports run after the change |

## 11. Edge Cases and Error Handling

| # | Edge case | Handling | Result or error |
|---|---|---|---|
| 1 | An employee is hired and terminated on the same day | The employment start and termination dates are equal; one day of salary is prorated; the exit checklist is initiated and completed with a waiver where no work occurred | Valid record; final pay for one day |
| 2 | A hire falls on 29 February or the last day of a month | Calendar-day proration uses the actual number of days in the month; month arithmetic uses end-of-month convention | Correct proration; no invalid date |
| 3 | A termination date is earlier than the start date | The termination is rejected before any record changes | HRS-E-036 |
| 4 | A rehire occurs before the former employee's benefit waiting period or service continuity rule is satisfied | The configured rehire rule determines waiting period and service continuity; the prior employment remains terminated | New employment; HRS-E-012 if not eligible |
| 5 | An employee holds concurrent assignments in two organization units | One employee and one employment; each assignment has its own allocation; headcount counts the employee once; FTE is capped per HRS-CFG-002; labor allocation splits between the cost centers | Valid record; no double count |
| 6 | Leave spans the end of an accrual term | The request is split into the days falling in each term; the new term's carry-forward lot is consumed according to expiry order | Correct deduction from each term |
| 7 | A leave request covers only a public holiday | The quantity is zero working days; the request is rejected as having no working days | HRS-E-022 |
| 8 | Carry-forward expires on a non-working day | Expiry takes effect on the stated calendar date; the balance is reduced on that date | Correct expiry; no accrual effect |
| 9 | A negative leave balance exists at termination | Payout is zero; the negative balance is recorded as a recovery item for payroll or a written-off adjustment with approval | No negative earning; recovery input or approved write-off |
| 10 | A compensation change is effective on the payroll cutoff date | The change is included in the current batch if approved before the cutoff; otherwise it is a retro input for the next batch | Correct inclusion or retro flag |
| 11 | A retroactive compensation change is approved after the batch was accepted by payroll | A new batch version carries the difference with `retro_period`; the prior batch remains immutable | Retro input; reconciliation variance explained |
| 12 | A benefit life event occurs during unpaid leave | Eligibility is evaluated against the plan and employment status; coverage may continue under the plan's leave rule; contributions become arrears if unpaid | Enrollment or deferral with evidence |
| 13 | Work eligibility expires during the notice period | The employee can complete the notice; a new assignment or rehire is blocked until a valid record exists | Termination proceeds; HRS-E-010 on new assignment |
| 14 | A verified bank account is closed or rejected by the bank | The account is marked failed; the employee is a blocking payroll exception until a new account is verified; the prior payment is not retried without approval | Blocking exception; HRS-E-011 if approval missing |
| 15 | The same person appears in two legal entities as two employee records | Duplicate detection uses national identifier across legal entities; the records are flagged and merged under Data Protection Officer approval where they are the same person | HRS-E-007 or approved merge |
| 16 | A timesheet is submitted after the cutoff | It is excluded from the current batch and included in the next batch with a retro period; the employee appears on the exception report | Retro input; HRS-E-027 |
| 17 | A payroll batch export is replayed after acceptance | The idempotency key returns the original result; no second batch or payment input is created | No duplicate effect |
| 18 | Asset custody cannot be confirmed because fixed assets is unavailable | A signed manual custody declaration is recorded; the checklist item is completed with that evidence; the limitation is disclosed | Checklist completes; audit note |
| 19 | A legal hold is placed after the retention date but before deletion | Deletion is blocked; the record remains until the hold is released by both the Compliance Officer and Data Protection Officer | HRS-E-035 |
| 20 | An employee declines to acknowledge a performance review or policy | The refusal is recorded with the employee's statement; the rating or policy remains in force; escalation is recorded | Review or document stays `Finalized` or `Issued` with refusal evidence |
| 21 | A termination occurs during probation | The shortened notice configured for probation applies; the confirmation process is cancelled; final pay follows the normal termination path | Valid termination; no confirmation |
| 22 | A position is closed while an open requisition references it | Closure is rejected until the requisition is cancelled or moved to another position | HRS-E-037 or requisition correction |
| 23 | Two approved leave requests are made non-overlapping but a shift change later makes them overlap | The roster or shift change is checked against approved leave; the conflicting change is rejected or escalated | Roster conflict rejected; leave remains |
| 24 | A payroll input batch contains an employee whose compensation is not yet approved | The line is excluded or the batch is blocked, depending on the configured validation mode; the employee is listed as an exception | Batch exception; no unapproved pay |

## 12. Assumptions and Open Questions

**Assumptions.**

1. Each employee has one active employment at a time; multiple assignments within that employment
   express part-time, matrix, or project work. A rehire after termination creates a new employment.
2. The organization uses a single primary reporting line per employee and records matrix
   relationships as secondary information.
3. Payroll, when present, is the only calculator of gross-to-net pay, tax, social insurance, and
   net pay; this module never reproduces those calculations.
4. Journals, account purposes, and posting periods belong to the general ledger; HRS has no posting
   role and does not define any.
5. Jurisdiction-specific statutory values are supplied as configuration with jurisdiction and
   effective date; the module does not embed them.
6. The default currency of a payroll input batch is the pay group's currency; a batch does not mix
   currencies.
7. Effective-dated versions are stored, not recalculated from audit logs; the version table is the
   source of historical truth.
8. Leave quantities are held to two decimal places in the leave unit, and FTE to four decimal
   places.

| ID | Open question | Impact | Suggested resolution |
|---|---|---|---|
| HRS-OQ-001 | Should workforce FTE cap an employee with concurrent assignments at 1.0, or report the actual sum above 1.0? | Headcount and cost-allocation reporting differ for employees with multiple part-time roles | Cap at 1.0 for workforce reporting (current default); allow the uncapped sum in position and labor-allocation reports |
| HRS-OQ-002 | Should employees on unpaid leave of absence count in headcount, and should they count in FTE? | Management reporting and turnover denominators change | Count in headcount and exclude from FTE (current default); expose both measures on HRS-RPT-001 |
| HRS-OQ-003 | On rehire, should the employee number be retained and should prior service count for accrual bands and benefits? | Employee identity, leave accrual, and benefit waiting periods | Retain the employee number; retain service for leave bands; restart benefits unless the plan states otherwise |
| HRS-OQ-004 | Which leave payout daily-rate basis should be the default: annual salary divided by 260, monthly salary divided by 21.67, or a contractual daily rate? | Termination payout amounts | Keep the basis configurable per jurisdiction; default to annual salary divided by 260 for monthly salaried staff |
| HRS-OQ-005 | May line managers view team compensation within their approval scope? | Compensation confidentiality and manager decision quality | Default no; grant a scoped, audited view only where the role has an approved compensation purpose |
| HRS-OQ-006 | Who bears the continuation premium for benefits, and is the continuation statutory or policy-based? | Employee cost and compliance | Parameterize premium responsibility and duration per plan and jurisdiction; record the election and notice evidence |
| HRS-OQ-007 | Should statutory leave rules be configured per country, per region, or per legal entity? | Statutory compliance and configuration effort | Configure per jurisdiction with optional legal-entity overrides; state the jurisdiction on every rule |
| HRS-OQ-008 | How should retention periods interact with employee erasure requests across jurisdictions? | Privacy compliance and legal defensibility | Retain statutory minimum records, anonymize the rest, and record the legal basis for refusal; require Data Protection Officer approval |
| HRS-OQ-009 | Should small organizations be allowed to record a permanent SoD exception? | Control strength versus practicality | Allow time-bound, HRS Director-approved exceptions only; review with the auditor annually |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources below were opened on 2026-12-06. They informed terminology and common business practice;
no source code, database schema, private API, or internal vendor design document was used. The
requirements are the project's own business analysis and do not reproduce source text.

| # | Source | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|---|
| S1 | Oracle Human Resources Management Systems Compensation and Benefits Management Guide — Leave and Absence Management | Oracle | https://docs.oracle.com/cd/E26401_01/doc.122/e59055/T230581T230583.htm | 2026-12-06 | Accrual terms, accrual frequency, service-based accrual bands, ceilings, carry-forward, expiry, proration for new hires and suspended assignments, and the net-accrual concept |
| S2 | GDPR for HRS in 2026: UK Compliance Guide | DavidsonMorris | https://www.davidsonmorris.com/gdpr-for-hr/ | 2026-12-06 | Data protection principles, lawful basis, special category data, data minimisation, retention, and accountability for HRS records |
| S3 | HRS Compliance & Risk | DavidsonMorris | https://www.davidsonmorris.com/hr-compliance-risk/ | 2026-12-06 | HRS compliance framework, records and document control, employment-lifecycle governance, and employee-relations controls |
| S4 | Employee Exit Checklist: Complete Offboarding Guide for HRS | Keka | https://www.keka.com/employee-exit-checklist | 2026-12-06 | Offboarding checklist content: confirm resignation, notice, leave balance, handover, access, company property, and final settlement |
| S5 | What is full-time equivalent (FTE)? How to calculate it | Oyster | https://www.oysterhr.com/library/what-is-fte | 2026-12-06 | FTE as contracted hours divided by full-time hours, and the conversion of part-time hours to an FTE value |

One additional source, a public-sector workforce-metrics PDF from the Australian Public Service
Commission, could not be opened because the publisher blocked automated access (HTTP 403). It is not
cited and did not inform any requirement.

### 13.2 Derivation Notes

`S` marks a statement informed by a public source; `D` marks the project's own business analysis.
Derived statements carry no third-party claim.

| ID | Statement | Type | Derivation |
|---|---|---|---|
| DN-01 | Accrual terms may be calendar-year, hire-anniversary, or rolling, and carry-forward, ceiling, and expiry are policy parameters. | S | S1 describes fixed and variable term starts, ceilings, carry-over, and expiry; the parameter set is our design. |
| DN-02 | Net leave available is opening plus accrual plus adjustments minus taken, encashed, and expired. | S | S1's net accrual concept (accrued plus carried over minus taken) is extended with encashment, expiry, and adjustments. |
| DN-03 | Accrual is prorated for hire, termination, and unpaid leave. | S | S1 prorates accruals for new hires, terminations, and suspended assignments; the proration basis and examples are ours. |
| DN-04 | FTE equals contracted hours divided by full-time hours; 20 of 40 hours is 0.5000 FTE. | S | S5 states the FTE ratio; the four-decimal precision and cap are our design. |
| DN-05 | Workforce FTE caps concurrent assignments at 1.0 per employee. | D | Our choice to avoid double counting; recorded as HRS-OQ-001. |
| DN-06 | Employee data is classified as public, internal, confidential, restricted, or special category, with access by role and purpose. | D | Our design informed by S2's principles of purpose limitation, minimisation, and special-category protection. |
| DN-07 | Retention defaults to seven years after termination and is jurisdiction-configurable. | D | A common business default; the actual period must be set per jurisdiction and is recorded as an assumption, not a legal claim. |
| DN-08 | An exit checklist covers notice, handover, property, access, leave balance, and final settlement. | S | S4 lists these offboarding activities; the mandatory-item, owner, due-date, and waiver model is ours. |
| DN-09 | Documents are issued from versioned templates with a content hash, acknowledgement, classification, and retention date. | D | Our design informed by S3's document-control guidance. |
| DN-10 | HRS does not post journals; it exports labor-allocation dimensions and payroll inputs instead. | D | Project boundary: payroll owns calculation and postings. No source is claimed. |
| DN-11 | Labor allocation is expressed as percentages that sum to 100.000000 per employee per date. | D | Our design for deterministic dimension export and reconciliation. |
| DN-12 | A payroll input batch carries control totals, a content hash, and idempotency by batch and version. | D | Our design for a controlled, reconcilable interface. |
| DN-13 | Every effective-dated record uses half-open periods and is never overwritten. | D | Our historical-reconstruction model; common effective-dating practice informed the terminology. |
| DN-14 | Compensation changes require an approver other than the submitter and thresholds determine the approver. | D | Our control design; thresholds are configuration. |
| DN-15 | Compa-ratio is base divided by midpoint and range penetration is the position within the minimum-to-maximum range. | D | Standard reward-analysis formulas; our worked examples verify them. |
| DN-16 | Turnover is leavers divided by average headcount; absence is absent days divided by scheduled days; vacancy is vacant FTE divided by budgeted FTE. | D | Standard workforce-metric formulas; our definitions state the inclusion rules. |
| DN-17 | Benefits eligibility uses the plan version in force on the coverage start date and life-event elections are windowed. | D | Our design; common benefits-administration practice informed the concepts. |
| DN-18 | Statutory leave, retirement age, notice minima, working time, and retention are configuration with jurisdiction and effective date. | D | Project rule for jurisdiction-specific law; the values are deliberately not fixed in the specification. |
| DN-19 | Rehire creates a new employment and does not reopen the terminated employment. | D | Our model for clean service and audit history; recorded as HRS-OQ-003. |
| DN-20 | Changes after payroll cutoff are supplied as retroactive input rather than editing an exported batch. | D | Our immutability and reconciliation model. |
| DN-21 | Pay-equity reporting suppresses cells below a minimum group size. | D | Our privacy safeguard; the threshold is configuration. |
| DN-22 | ER investigations separate the investigator from the outcome approver. | D | Our segregation-of-duties design informed by S3's governance guidance. |

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| HRS-FR-001 | Maintain effective-dated organization units | Must | 3.1 |
| HRS-FR-002 | Enforce hierarchy and reporting-line integrity | Must | 3.1 |
| HRS-FR-003 | Apply and reconstruct effective-dated organization changes | Must | 3.1 |
| HRS-FR-004 | Maintain the job catalog and grade structure | Must | 3.2 |
| HRS-FR-005 | Create, change, and close positions with fill control | Must | 3.2 |
| HRS-FR-006 | Maintain headcount plans and control overfill | Must | 3.2 |
| HRS-FR-007 | Register a person and employee with duplicate detection | Must | 3.3 |
| HRS-FR-008 | Maintain personal, contact, dependent, and emergency data with history | Must | 3.3 |
| HRS-FR-009 | Classify employee data and enforce access by role and purpose | Must | 3.3 |
| HRS-FR-010 | Maintain employee bank accounts with controlled change | Must | 3.3 |
| HRS-FR-011 | Maintain work eligibility and statutory identifiers | Must | 3.3 |
| HRS-FR-012 | Hire or rehire an employee | Must | 3.4 |
| HRS-FR-013 | Record employment contract terms and probation | Must | 3.4 |
| HRS-FR-014 | Confirm or extend probation | Must | 3.4 |
| HRS-FR-015 | Change an employee's assignment | Must | 3.4 |
| HRS-FR-016 | Start and return from a leave of absence | Must | 3.4 |
| HRS-FR-017 | Terminate employment or process retirement | Must | 3.4 |
| HRS-FR-018 | Record effective-dated compensation | Must | 3.5 |
| HRS-FR-019 | Approve compensation changes with segregation of duties | Must | 3.5 |
| HRS-FR-020 | Validate compensation against grade range and calculate compa-ratio | Should | 3.5 |
| HRS-FR-021 | Protect compensation confidentiality and provide history | Must | 3.5 |
| HRS-FR-022 | Maintain benefit plans and eligibility rules | Must | 3.6 |
| HRS-FR-023 | Enroll employees and dependents, including life events | Must | 3.6 |
| HRS-FR-024 | Calculate contributions and produce payroll deduction inputs | Must | 3.6 |
| HRS-FR-025 | Terminate, continue, or waive benefits | Must | 3.6 |
| HRS-FR-026 | Maintain leave types, policies, accrual rules, and eligibility | Must | 3.7 |
| HRS-FR-027 | Accrue leave and maintain balances | Must | 3.7 |
| HRS-FR-028 | Carry forward, expire, and encash leave | Must | 3.7 |
| HRS-FR-029 | Submit and approve leave requests | Must | 3.7 |
| HRS-FR-030 | Maintain holiday calendars and determine working days | Must | 3.7 |
| HRS-FR-031 | Record statutory and unpaid leave with return-to-work controls | Must | 3.7 |
| HRS-FR-032 | Adjust leave balances with approval and enforce negative limits | Must | 3.7 |
| HRS-FR-033 | Maintain shifts and premium conditions | Should | 3.8 |
| HRS-FR-034 | Build and publish rosters | Should | 3.8 |
| HRS-FR-035 | Capture and submit timesheets | Must | 3.8 |
| HRS-FR-036 | Determine overtime eligibility and calculate overtime hours | Must | 3.8 |
| HRS-FR-037 | Approve timesheets and enforce payroll cutoff | Must | 3.8 |
| HRS-FR-038 | Run performance cycles with goals and competencies | Should | 3.9 |
| HRS-FR-039 | Conduct self, manager, and peer reviews with ratings | Should | 3.9 |
| HRS-FR-040 | Calibrate ratings and manage improvement plans | Should | 3.9 |
| HRS-FR-041 | Maintain the course catalog and sessions | Should | 3.10 |
| HRS-FR-042 | Enroll, complete, and certify training | Should | 3.10 |
| HRS-FR-043 | Raise and approve requisitions linked to position and headcount | Must | 3.11 |
| HRS-FR-044 | Manage candidates, applications, screening, and interviews | Should | 3.11 |
| HRS-FR-045 | Extend, approve, and convert offers | Must | 3.11 |
| HRS-FR-046 | Record and manage confidential employee-relations cases | Should | 3.12 |
| HRS-FR-047 | Conduct investigations and record outcomes, warnings, and appeals | Should | 3.12 |
| HRS-FR-048 | Apply suspension, legal hold, and confidentiality controls | Must | 3.12 |
| HRS-FR-049 | Initiate offboarding and calculate notice and last working day | Must | 3.13 |
| HRS-FR-050 | Complete the exit checklist and clearance | Must | 3.13 |
| HRS-FR-051 | Produce final pay inputs and deactivate workforce records | Must | 3.13 |
| HRS-FR-052 | Generate, issue, and acknowledge HRS documents | Must | 3.14 |
| HRS-FR-053 | Manage retention, legal hold, and deletion | Must | 3.14 |
| HRS-FR-054 | Produce statutory and compliance workforce extracts | Should | 3.14 |
| HRS-FR-055 | Generate a payroll input batch at cutoff | Must | 3.15 |
| HRS-FR-056 | Reconcile payroll input to payroll results | Must | 3.15 |
| HRS-FR-057 | Export labor allocation dimensions | Must | 3.15 |
| HRS-FR-058 | Produce headcount and FTE reports as of a date | Must | 3.16 |
| HRS-FR-059 | Produce turnover, absence, vacancy, and span-of-control metrics | Should | 3.16 |
| HRS-FR-060 | Produce compensation distribution and compliance reports | Should | 3.16 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Accrual** | Leave earned by an employee for a period of service, credited on the policy's accrual date. |
| **Accrual term** | The period over which leave accrues and at whose end carry-forward and expiry apply, such as a calendar year or a hire-anniversary year. |
| **Allocation percentage** | The share of an employee's labor distribution assigned to one assignment, expressed to six decimal places; active shares sum to 100.000000. |
| **As-of date** | The date used to reconstruct which version of a record was in force. |
| **Assignment** | The effective-dated placement of an employee into a position, organization unit, location, cost center, manager, and FTE. |
| **Benefit contribution** | The employee or employer amount payable for coverage for a period. |
| **Candidate** | An external applicant with consent, contact data, and a retention date who is not yet an employee. |
| **Carry-forward** | The part of an unused leave balance permitted to move into the next accrual term. |
| **Compa-ratio** | Base compensation divided by the grade midpoint. |
| **Confirmation** | The decision that probation is successfully completed and employment becomes confirmed. |
| **Continuation coverage** | Parameterized extension of benefit coverage after termination or reduced hours, with a configured duration and premium responsibility. |
| **Cost center** | A finance dimension used to collect labor cost, referenced by positions, assignments, timesheets, and labor allocation. |
| **Data classification** | The sensitivity label (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`, `SPECIAL_CATEGORY`) that determines access. |
| **Dependent** | A family member recorded on a person and eligible to be covered by a benefit plan. |
| **Effective date** | The business date on which a recorded change takes effect. |
| **Effective period** | The half-open interval `[effective_from, effective_to)` in which a version is in force. |
| **Employee** | The workforce identity of a person, with an employee number and lifecycle status; it survives termination and rehire. |
| **Employment** | A legal employment relationship with one legal entity, including contract, probation, notice, and termination. |
| **Encashment** | Conversion of unused leave into payment without ending employment, within policy limits. |
| **ER case** | A recorded grievance, disciplinary, investigation, harassment, whistleblowing, or appeal matter. |
| **Exit checklist** | The controlled list of offboarding activities and clearances required before an employee's record is closed. |
| **Expiry** | The date on which carried-forward leave or a certification ceases to be valid. |
| **Final pay input** | The HRS-supplied earnings and deduction inputs for an employee's last pay period. |
| **FTE (full-time equivalent)** | Contracted hours divided by full-time hours, capped per employee for workforce reporting. |
| **Grade** | A compensation band with a minimum, midpoint, and maximum in one currency. |
| **Headcount** | The count of distinct employees with an active employment on a date, counting concurrent assignments once. |
| **Headcount plan** | An approved FTE budget for an organization unit over a period. |
| **Holiday calendar** | A published set of public and company holidays used to determine working days. |
| **HRS document** | A controlled contract, letter, policy, acknowledgement, or evidence record with a template version and retention date. |
| **Job** | A reusable definition of work with a job family, level, allowed grades, and competencies. |
| **Job family** | A group of related jobs used for career paths and compensation analysis. |
| **Labor allocation** | The effective-dated distribution of an employee's labor across cost centers, departments, locations, jobs, positions, or projects. |
| **Legal hold** | A directive that prevents deletion or alteration of records for an investigation, claim, or regulatory request. |
| **Leave balance** | The opening, accrued, taken, adjusted, encashed, expired, and available quantity for one leave type in one accrual term. |
| **Leave of absence (LOA)** | An approved continuous absence that does not end employment. |
| **Leave policy** | The rules governing accrual, ceiling, carry-forward, expiry, encashment, negative balance, payout, and eligibility for a leave type. |
| **Leave request** | A dated request to take leave, with quantity, approval, and evidence. |
| **Leave type** | A category of absence such as annual, sick, parental, statutory, or unpaid. |
| **Life event** | A qualifying change in an employee's circumstances that permits a benefit election change outside open enrollment. |
| **Negative balance** | A leave balance below zero, permitted only within the policy limit and with approval. |
| **Offer** | A formal proposal of employment with compensation, grade, start date, and contingencies. |
| **Organization unit** | A business unit, division, department, team, or section in the effective-dated hierarchy. |
| **Payroll input batch** | A versioned, controlled set of earnings, hours, leave, benefit, and termination inputs for one pay group and period. |
| **Performance cycle** | A performance period with goal-setting, review, calibration, and closure phases. |
| **Performance review** | One employee's goals, competencies, assessments, rating, calibration, and development plan in a cycle. |
| **Person** | A natural person known to the organization, whether or not currently employed. |
| **Position** | An establishment slot with a job, grade, organization unit, location, and budgeted FTE. |
| **Primary assignment** | The assignment that determines an employee's principal organization, manager, cost center, and FTE. |
| **Probation** | An initial employment period during which confirmation is decided. |
| **Range penetration** | The position of compensation within the grade range: `(base − min) / (max − min)`. |
| **Rehire** | A new employment for a former employee, subject to rehire eligibility and service rules. |
| **Requisition** | An approved request to fill headcount, linked to a position or headcount plan. |
| **Retention period** | The minimum and maximum period for which a record is kept before lawful deletion. |
| **Roster** | A published schedule of shifts for an organization unit or location over a period. |
| **Service length** | Completed years, months, and days of employment used for accrual bands, retirement, and notices. |
| **Shift** | A reusable work pattern with start and end times, breaks, working days, and premium conditions. |
| **Snapshot** | Values copied at a business point in time so later master-data changes do not rewrite evidence. |
| **Special category data** | Personal data such as health, ethnicity, religion, trade-union membership, sexual orientation, biometrics, or criminal records that requires extra protection. |
| **Timesheet** | An employee's time record for a period, with worked, leave, overtime, training, and travel entries. |
| **Work eligibility** | The permit, right, or evidence that allows a person to work in a jurisdiction for a period. |

## Appendix C. Standalone Build Checklist

A team can build and accept this module with this document alone. The checklist lists everything the
standalone build needs.

- [ ] **Entities:** all 35 owned entities in §2.1 are implemented with their fields, types, required
      flags, invariants, and lifecycles.
- [ ] **Effective dating:** half-open periods, version numbers, supersession links, and as-of-date
      resolution work for organization, positions, assignments, compensation, policies, balances,
      enrollments, and employment.
- [ ] **External views:** the seven views in §2.2 exist locally with owner, freshness, and fallback.
- [ ] **State machines:** the 16 state machines in §2.4 are enforced, including terminal states,
      reopen paths, and audit side effects.
- [ ] **Invariants:** the 22 invariants in §2.5 are checked at entry, continuously, or at the stated
      timing.
- [ ] **Requirements:** all 60 FRs in §3 are implemented and traceable to Appendix A.
- [ ] **Rules:** the 100 rules in §4.1 are enforced with the stated timing and error.
- [ ] **Calculations:** the 12 calculations in §4.2 are implemented with the stated rounding,
      sign convention, worked example, and edge behavior.
- [ ] **Algorithms:** the 10 algorithms in §5 are implemented with the stated inputs, outputs,
      preconditions, postconditions, errors, and worked example.
- [ ] **Errors:** the 41 errors in §4.4 exist with business messages and recovery paths.
- [ ] **Processes:** the six processes in §6 run end to end, including their exceptions.
- [ ] **Interfaces:** all five outbound interfaces in §7.3 are implemented with their request and
      response contracts, peer error codes, idempotency, timing, and stub.
- [ ] **Events:** the five published events in §7.4 and the two consumed events in §7.5 are
      implemented with payloads, ordering keys, and duplicate and out-of-order behavior.
- [ ] **No posting:** the module creates no journal, journal line, account purpose, or posting
      template; §7.6 is satisfied by the payroll input and labor-allocation exports only.
- [ ] **Standalone files:** the payroll input file and labor allocation file can be produced and
      consumed with the local contracts when no peer exists.
- [ ] **Local registers:** legal entities, cost centers, pay groups, currencies, and banks can be
      maintained locally with effective dates.
- [ ] **Degraded modes:** every mode in §7.7 is exercisable and production-allowed, with the actor
      message and retained evidence.
- [ ] **Contract tests:** all 25 scenarios in §7.8 pass against the stubs.
- [ ] **Reports:** the 18 reports in §8 produce the stated grain, parameters, columns, totals,
      drill-down, and reconciliation purpose.
- [ ] **Controls:** the 13 segregation pairs and the approval matrix in §9.1 and §9.2 are enforced.
- [ ] **Audit:** the ten evidence classes in §9.3 are retained and readable by an auditor.
- [ ] **Reconciliation:** the nine reconciliations and period controls in §9.4 are operable.
- [ ] **Compliance:** jurisdiction-specific rules are configuration with jurisdiction and effective
      date; retention and legal hold follow §9.5.
- [ ] **Configuration:** the 26 parameters in §10 have defaults, scopes, and effective timing.
- [ ] **Edge cases:** the 24 cases in §11 produce the stated handling and result.
- [ ] **Open questions:** the nine questions in §12 are answered or explicitly accepted before
      approval.
- [ ] **Glossary:** every specialized term used in a requirement appears in Appendix B.
- [ ] **Self-containment:** no requirement needs another module's specification or an external
      project file; all normative content is in this file.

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

**Global data in this module:** country, currency, and standard code lists are global reference data; employee, organization, leave, time, and document records are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Employee | `(tenant_id, legal_entity_id, employee_number)` |
| Position | `(tenant_id, legal_entity_id, position_code, effective_from)` |
| LeaveRequest | `(tenant_id, employee_id, request_number)` |
| HRDocument | `(tenant_id, employee_id, document_type, document_number, version)` |
| BenefitEnrollment | `(tenant_id, employee_id, plan_id, effective_from)` |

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

