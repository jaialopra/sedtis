---
module_id: PYR
module_name: Payroll
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [HRS, CSB, MCR, FAS]
provides_to: [GNL, CSB, HRS, FAS]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Payroll — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial specification: pay groups, pay elements, gross-to-net, statutory deductions, run lifecycle, payments, postings, controls. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Payroll module (module ID `PYR`). Payroll
turns an employee's contractual pay, approved variable inputs, and jurisdiction rules into a
calculated, approved, posted, and paid payroll: gross earnings, employee deductions, employer
contributions, net pay, payslips, statutory reports, and payroll liabilities.

The module is the single owner of payroll calculation. It computes what each employee is owed and
what must be withheld or contributed by the employer; it records the resulting liabilities; it
produces the payment instruction for net pay; and it emits the payroll journal to the general ledger.
It does not own the employee record, does not execute bank payments, and does not own the ledger.

This specification is written for business stakeholders who confirm the rules, and for an independent
implementation team that must build, test, and accept the module using this document alone.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Employees are paid correctly and on time | Net pay equals gross pay less lawful deductions; pay date is met for every committed run. |
| Withholding and contributions are correct per jurisdiction and period | Tax and social insurance recomputed from effective-dated parameter tables; year-to-date figures reconcile. |
| Payroll cost is allocated and posted without manual journals | Every committed run produces one balanced journal with cost-center allocation; no payroll expense is keyed manually. |
| Liabilities are visible and discharged | Each statutory and voluntary liability is tracked from withholding to remittance at zero residual. |
| Changes and corrections are auditable | Every pay change, retro adjustment, reversal, and manual payment carries actor, reason, evidence, and approval. |
| Payroll can run without other modules | Manual employee input, a journal stub, single currency, and manual payment confirmation are sufficient to complete a payroll. |
| Employees and authorities receive required documents | Payslips and statutory/year-end reports are produced from committed data and are reproducible. |

### 1.3 In Scope

1. Pay groups, payroll calendars, pay periods, cut-offs, pay dates, and off-cycle runs.
2. Pay element definitions: earnings, deductions, employer contributions, accruals, and balances,
   with taxability, contributory flags, priority, formula, rounding, cost mapping, and effective dates.
3. Employee pay data: compensation, pay grade, cost allocation, payment methods and splits, tax
   profile, statutory identifiers, residency, benefits, loans, garnishments, and opening balances.
4. Time, leave, bonus, commission, expense-reimbursement, and manual adjustment inputs, including
   validation and cut-off behavior.
5. Gross-to-net calculation: earnings aggregation, taxable and contributory bases, pre-tax and
   post-tax deductions, income tax, social insurance, net pay, employer contributions, rounding.
6. Income tax withholding: progressive bands, filing status, exemptions, credits, supplemental wage
   rules, cumulative and non-cumulative methods, effective-dated tables, and year-to-date true-up.
7. Social insurance: employee and employer rates, floors, caps, categories, contribution bases,
   proration, and exempt categories.
8. Overtime, shift and holiday premiums, proration, and mid-period changes.
9. Retroactive pay, arrears, prior-period adjustments, correction runs, and reversals.
10. Leave pay, statutory sick pay, leave payout, severance/gratuity/end-of-service benefit (EOSB),
    notice pay, and final settlement.
11. Loans and advances, garnishments and protected earnings, and benefit deductions.
12. Payroll run lifecycle: draft, validation, simulation, calculation, review, approval, commit,
    payment, close, reversal, off-cycle and correction runs.
13. Payments: bank transfer, cheque, cash, split payment, post-dated cheque instruction, bank file
    control totals, returns, reissues, stop payment, and unclaimed pay.
14. Payslips, employee statements, statutory reports, year-end statements, and filing extracts.
15. Accounting: cost allocation, payroll journals, liabilities, accruals, reversals, payment
    postings, foreign-currency payroll, and reconciliation to the ledger.
16. Multi-country and multi-currency payroll within one legal entity or across legal entities.
17. Controls: segregation of duties, approvals, audit trail, reconciliation, period controls, and
    retention.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Employee master data, contracts, job/position, org structure, leave entitlement accrual rules as HRS records | Owned by the HRS domain; this module consumes a defined view or manual import and snapshots what it uses. Payroll does compute the *paid value* of leave, not the entitlement record of record. |
| Bank payment execution, bank connectivity, bank statement reconciliation | Owned by the Cash and Bank domain. Payroll produces a payment instruction and a bank file; execution status is returned. |
| Ledger, chart of accounts, periods, journal acceptance, financial statements | Owned by the General Ledger domain. Payroll emits journals under the contract in §7.6. |
| Currency master, exchange-rate publication, revaluation, translation | Owned by the MultiCurrency domain. Payroll reads rates and recognizes realized differences on payroll settlement only. |
| Asset register, depreciation, capitalization decisions | Owned by the Fixed Assets domain. Payroll provides a labor-capitalization advice; it does not capitalize. |
| Benefit plan administration, pension scheme administration, investment choices | Owned by HRS or an external administrator; payroll receives contribution amounts and rates. |
| Legal determination of tax residence, garnishment validity, or severance entitlement | Payroll applies parameterized rules and recorded orders; legal advice and case adjudication are external. |
| Statutory filing transmission and authority acknowledgements | Payroll produces the filing extract and records the filing reference; the transmission channel is external. |
| Recruitment, performance, training, workforce planning | HRS domain. |
| Expense claim adjudication and supplier payment | ACP / expense domain. Payroll pays only reimbursements explicitly routed to it. |
| User interface, navigation, visual design, technology, data storage, protocols | Project-wide exclusion. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| Payroll Manager | Owns payroll policy and configuration; approves payroll runs, off-cycle runs, reversals, and statutory parameter sets; accountable for payroll accuracy. |
| Payroll Specialist | Maintains pay data and inputs, runs validation and calculation, resolves exceptions, prepares payments and statutory returns. |
| Payroll Approver | Independent second approval of a calculated run, manual payments, retro adjustments above threshold, and pay-rate or bank-detail changes. |
| HRS Liaison | Supplies or confirms employee, compensation, leave, and time data; resolves HRS-data exceptions; does not approve payroll. |
| Finance Controller | Approves payroll cost, accruals, and liability reconciliation; signs off the payroll-to-ledger reconciliation. |
| Tax Accountant | Maintains and approves tax and social-insurance parameter tables, reviews withholding, approves statutory reports and corrections. |
| Treasury/Bank Liaison | Confirms funding, releases the bank file, and reports bank rejections and returns. |
| Employee | Receives payslip and year-end statement; raises payroll queries; may authorize voluntary deductions and payment splits. |
| External Bank | Executes payment instructions; returns rejects, returns, and settlement confirmations. |
| Statutory Authority | Receives filings and remittances; issues assessments and orders. |
| Auditor | Inspects payroll evidence, approvals, calculations, reconciliations, and change history. |
| Payroll Data Steward | Maintains the manual employee import, element configuration, and mapping tables; cannot approve runs or payments. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Pay group** | A set of employees paid on the same calendar, frequency, currency, and jurisdiction rule set. Drives one payroll run per period. |
| **Pay period** | A dated interval (start, end, pay date, input cut-off) belonging to a payroll calendar, for which one regular run is calculated. |
| **Pay element** | A defined component of pay: earning, deduction, employer contribution, accrual, or balance movement. The definition (not the employee) carries taxability, priority, formula, and cost mapping. |
| **Earning** | A pay element that increases gross pay (basic, overtime, bonus, commission, leave pay, retro pay, severance). |
| **Deduction** | A pay element withheld from gross pay (tax, social insurance, pension, loan installment, garnishment, benefit premium). |
| **Employer contribution** | A cost borne by the employer that is not deducted from the employee (employer social insurance, employer pension, levies, insurance). |
| **Pre-tax deduction** | A deduction that reduces the base on which income tax is calculated, and only where the jurisdiction rule permits it. |
| **Post-tax deduction** | A deduction taken after income tax has been calculated. |
| **Gross pay** | Sum of earning elements for the employee in the period, before any deduction. |
| **Taxable pay** | Gross pay adjusted by pre-tax deductions and jurisdiction-specific inclusions/exclusions, on which income tax is calculated. |
| **Contributory pay** | The pay base on which social insurance is calculated, after the scheme's floor, cap, and exclusions. |
| **Net pay** | Gross pay less employee deductions, floored at zero under the configured negative-net policy. The amount payable to the employee. |
| **Employer cost** | Gross pay plus employer contributions for the period. |
| **Gross-to-net** | The ordered calculation from earnings through deductions to net pay and employer cost. |
| **YTD** | Year-to-date: accumulated amounts for the tax year of the jurisdiction, per employee and element. |
| **Retro pay** | Pay for a past period, calculated as the difference between the entitlement at the corrected rate and what was actually paid. |
| **Arrears** | Earned but unpaid amounts carried from an earlier period, including late inputs and underpayments. |
| **Proration** | Reduction of a period amount for part-period employment or absence, using a stated day basis. |
| **Proration basis** | The agreed day count used to prorate: working days, calendar days, fixed 30-day month, or actual hours. |
| **Protected earnings** | The part of net pay that a garnishment or deduction order may not reach, defined by the jurisdiction rule. |
| **Disposable earnings** | Earnings remaining after statutory deductions, used as the base for garnishment limits. |
| **Garnishment** | A court or authority order requiring the employer to withhold and remit part of an employee's pay. |
| **Severance / gratuity / EOSB** | A terminal payment for loss of employment or end of service, computed from service length and a defined wage base under jurisdiction rules. |
| **Loan / advance** | A sum paid to the employee that is recovered through future payroll deductions. |
| **Off-cycle run** | A payroll run outside the regular calendar, for corrections, terminations, bonuses, or missed pay. |
| **Correction run** | A run that adjusts a previously committed or paid run, either by adjustment payment or by reversal and recalculation. |
| **Commit** | The irreversible business step that fixes a run's calculated amounts, creates payslips and liabilities, posts the journal, and releases the payment instruction. |
| **Bank file** | The outbound payment instruction file for a bank, carrying payments plus control totals (record count, total amount). |
| **Control total** | A total computed independently of the detail and used to prove the completeness of a file or report. |
| **Payslip** | The employee statement of earnings, deductions, net pay, employer contributions, and balances for a pay period. |
| **Shadow payroll** | A host-country payroll that records notional taxable pay for an employee who remains on a home-country payroll, used for compliance reporting. |
| **Cost allocation** | Split of payroll cost across cost centers, projects, or other dimensions, with a rounding residual rule. |
| **Rounding residual** | The difference between a rounded total and the sum of rounded components; assigned to a stated line or account. |
| **Tax year** | The jurisdiction's annual assessment period, which may differ from the fiscal year and may start mid-month. |
| **Filing status** | The employee's declared tax category (for example single, married, head of household) that selects a tax table. |
| **Supplementary wage** | A payment not part of regular wages (bonus, commission, retro pay, leave payout) that may attract a separate withholding method. |
| **Jurisdiction rule set** | The effective-dated collection of tax bands, credits, social-insurance rates, caps, and rounding rules for one country or region. |
| **Element priority** | Integer order in which elements are calculated and applied; lower numbers calculate earlier and deductions are applied in ascending priority. |
| **Committed run** | A run in status `Committed` or later whose amounts, payslips, and journal are frozen. |
| **Balances** | Accumulated amounts kept per employee and element (for example leave days, loan balance, YTD gross) carried across periods. |

*(Shared definitions: money, dates, rates, statuses, account purposes, and event names are locally restated in §4, §5, §7 and Appendix B; no external document is needed.)*

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the following business entities. Fields are logical: an implementation may store them
differently provided the business content, invariants, effective dating, and history are preserved.
Types follow the local vocabulary: `string(n)`, `uuid`, `int`, `bool`, `decimal(p,s)`, `money`,
`date`, `datetime`, `rate`, `enum(...)`, `ref(Entity)`, `array(T)`. An entity without a `lifecycle`
reference is a transaction record rather than a lifecycle object: `PayrollRunEmployee` and
`YearToDateBalance` follow the state of their run, and `PaymentResult` is append-only.

#### 2.1.1 PayGroup

```json
{
  "name": "PayGroup",
  "kind": "aggregate_root",
  "description": "A population of employees paid on one calendar, frequency, currency and jurisdiction rule set.",
  "identity": ["pay_group_id"],
  "fields": [
    {"name": "pay_group_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(24)", "required": true, "immutable": true, "description": "Business code unique per legal entity."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true, "description": "ISO 3166-1 alpha-2 country of the applicable rule set."},
    {"name": "currency", "type": "string(3)", "required": true, "description": "ISO 4217 payment currency of the group."},
    {"name": "pay_frequency", "type": "enum(WEEKLY|BIWEEKLY|SEMI_MONTHLY|MONTHLY|ANNUAL)", "required": true},
    {"name": "proration_basis", "type": "enum(WORKING_DAYS|CALENDAR_DAYS|FIXED_30_DAY|ACTUAL_HOURS)", "required": true},
    {"name": "tax_regime_id", "type": "ref(TaxTable)", "required": false, "description": "Default regime when the employee tax profile does not override it."},
    {"name": "si_scheme_ids", "type": "array(uuid)", "required": true, "description": "Social-insurance schemes applied to the group, in calculation order."},
    {"name": "default_payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|CASH|POST_DATED_CHEQUE)", "required": true},
    {"name": "payslip_lead_days", "type": "int", "required": true, "description": "Days before pay date by which payslips must be issued; may be negative where law allows after payment."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Closed)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "invariants": [
    "currency, jurisdiction_code and pay_frequency never change after the group has a committed run",
    "status = Closed implies no period of the group has status Open"
  ],
  "lifecycle": "PYR-SM-006"
}
```

#### 2.1.2 PayrollCalendar

```json
{
  "name": "PayrollCalendar",
  "kind": "entity",
  "description": "The dated period structure for one pay group, including cut-offs and pay dates.",
  "identity": ["calendar_id"],
  "fields": [
    {"name": "calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true, "immutable": true},
    {"name": "frequency", "type": "enum(WEEKLY|BIWEEKLY|SEMI_MONTHLY|MONTHLY|ANNUAL)", "required": true},
    {"name": "anchor_date", "type": "date", "required": true, "description": "First period start; later periods are generated from it."},
    {"name": "input_cut_off_offset_days", "type": "int", "required": true, "description": "Calendar days before period end when variable input closes."},
    {"name": "pay_date_offset_days", "type": "int", "required": true, "description": "Calendar days after period end when pay is due."},
    {"name": "holiday_calendar_ref", "type": "string(40)", "required": false, "description": "Local holiday set used for banking-day adjustment."},
    {"name": "periods", "type": "array(PayPeriod)", "required": true, "description": "Generated periods; contiguous and non-overlapping."},
    {"name": "status", "type": "enum(Draft|Active|Closed)", "required": true}
  ],
  "invariants": [
    "periods are contiguous: period[n].end_date + 1 day = period[n+1].start_date",
    "no two periods of the same calendar overlap",
    "pay_date >= end_date for every period unless the group is configured for advance payment"
  ],
  "lifecycle": "PYR-SM-007"
}
```

#### 2.1.3 PayPeriod

```json
{
  "name": "PayPeriod",
  "kind": "entity",
  "description": "One dated payroll period with its input cut-off, pay date and processing status.",
  "identity": ["period_id"],
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calendar_id", "type": "ref(PayrollCalendar)", "required": true, "immutable": true},
    {"name": "period_number", "type": "int", "required": true, "description": "Sequence within the tax year, starting at 1."},
    {"name": "tax_year", "type": "int", "required": true},
    {"name": "start_date", "type": "date", "required": true, "immutable": true},
    {"name": "end_date", "type": "date", "required": true, "immutable": true},
    {"name": "input_cut_off", "type": "datetime", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Planned|Open|InputClosed|Paid|Closed)", "required": true},
    {"name": "regular_run_id", "type": "uuid", "required": false, "description": "The one regular run for this period."},
    {"name": "off_cycle_run_ids", "type": "array(uuid)", "required": true}
  ],
  "invariants": [
    "at most one regular run per period",
    "status = InputClosed implies no payroll input may be added or changed for the period except through an approved correction",
    "status = Closed implies every run of the period is Closed or Reversed"
  ],
  "lifecycle": "PYR-SM-007"
}
```

#### 2.1.4 PayElementDefinition

```json
{
  "name": "PayElementDefinition",
  "kind": "aggregate_root",
  "description": "The effective-dated rule for one component of pay; carries taxability, priority, formula, rounding and cost mapping.",
  "identity": ["element_id", "version"],
  "fields": [
    {"name": "element_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true, "description": "Increments on each definition change; committed runs keep the version used."},
    {"name": "code", "type": "string(24)", "required": true, "description": "Stable business code, unique within the module."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "element_type", "type": "enum(EARNING|DEDUCTION|EMPLOYER_CONTRIBUTION|ACCRUAL|BALANCE)", "required": true},
    {"name": "deduction_timing", "type": "enum(NOT_APPLICABLE|PRE_TAX|POST_TAX|EMPLOYER_PAID)", "required": true},
    {"name": "taxable", "type": "bool", "required": true, "description": "Whether the amount enters the income-tax base."},
    {"name": "contributory", "type": "bool", "required": true, "description": "Whether the amount enters the social-insurance base."},
    {"name": "priority", "type": "int", "required": true, "description": "10..900; lower calculates earlier and deductions apply earlier."},
    {"name": "formula_type", "type": "enum(FIXED_AMOUNT|PERCENT_OF_BASE|RATE_X_QUANTITY|BALANCE_DRIVEN|EXTERNAL_INPUT|TAX_ENGINE|SI_ENGINE|LOAN_INSTALLMENT|ORDER_DRIVEN)", "required": true},
    {"name": "formula", "type": "string(400)", "required": false, "description": "Expression over base element codes, quantities and rates using +, -, x, / and the functions MAX, MIN, ROUND."},
    {"name": "base_element_codes", "type": "array(string(24))", "required": true, "description": "Elements this definition calculates from; empty for external inputs."},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "rounding_scale", "type": "int", "required": true, "description": "Decimal places for the element result; usually the currency minor units."},
    {"name": "rounding_point", "type": "enum(PER_LINE|PER_EMPLOYEE_PERIOD|PER_RUN)", "required": true},
    {"name": "cost_account_purpose", "type": "string(40)", "required": true, "description": "Account purpose used when posting this element's cost, for example PAYROLL_EXPENSE."},
    {"name": "cost_allocation_required", "type": "bool", "required": true},
    {"name": "payslip_visible", "type": "bool", "required": true},
    {"name": "arrears_allowed", "type": "bool", "required": true},
    {"name": "allow_negative", "type": "bool", "required": true, "description": "Whether a negative result (recovery, correction) is permitted."},
    {"name": "balance_code", "type": "string(24)", "required": false, "description": "Balance this element accumulates (leave days, loan balance, YTD bucket)."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Retired)", "required": true}
  ],
  "invariants": [
    "priority is unique within a pay group's element set",
    "effective periods of versions of the same element_id do not overlap",
    "element_type = EMPLOYER_CONTRIBUTION implies deduction_timing = EMPLOYER_PAID",
    "element_type = EARNING implies deduction_timing = NOT_APPLICABLE",
    "a committed run's payslip lines reference exactly the element version used at calculation"
  ],
  "lifecycle": "PYR-SM-008"
}
```

#### 2.1.5 EmployeePayData

```json
{
  "name": "EmployeePayData",
  "kind": "aggregate_root",
  "description": "The effective-dated payroll record of one employee: compensation, allocation, payment, tax profile and attachments.",
  "identity": ["pay_data_id"],
  "fields": [
    {"name": "pay_data_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "base_amount", "type": "money", "required": true, "description": "Contracted base pay per pay frequency."},
    {"name": "pay_grade", "type": "string(20)", "required": false},
    {"name": "standard_hours", "type": "decimal(6,2)", "required": true, "description": "Contracted hours per period; basis for hourly proration and overtime."},
    {"name": "fte", "type": "decimal(5,4)", "required": true},
    {"name": "cost_center_id", "type": "uuid", "required": true},
    {"name": "project_id", "type": "uuid", "required": false},
    {"name": "cost_split", "type": "array(object{dimension_type, dimension_id, percent})", "required": true, "description": "Allocation shares; percents sum to 100.0000."},
    {"name": "payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|CASH|POST_DATED_CHEQUE|SPLIT)", "required": true},
    {"name": "bank_splits", "type": "array(object{bank_account_ref, percent, fixed_amount, remainder})", "required": false},
    {"name": "tax_profile_id", "type": "ref(TaxProfile)", "required": true},
    {"name": "statutory_ids", "type": "array(object{scheme, identifier})", "required": true},
    {"name": "residency_country", "type": "string(2)", "required": true},
    {"name": "work_country", "type": "string(2)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Superseded|Ended)", "required": true},
    {"name": "change_reason", "type": "string(240)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "effective periods of one employee's pay data do not overlap",
    "SUM(cost_split.percent) = 100.0000",
    "bank_splits contain at most one remainder line and fixed amounts do not exceed net pay",
    "tax_profile.jurisdiction equals pay_group.jurisdiction_code unless an expatriate arrangement is recorded"
  ],
  "lifecycle": "PYR-SM-005"
}
```

#### 2.1.6 TaxProfile

```json
{
  "name": "TaxProfile",
  "kind": "entity",
  "description": "The employee's declared withholding position for one jurisdiction.",
  "identity": ["tax_profile_id"],
  "fields": [
    {"name": "tax_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "filing_status", "type": "string(24)", "required": true, "description": "Value from the jurisdiction table, for example SINGLE, MARRIED, HEAD_OF_HOUSEHOLD."},
    {"name": "tax_code", "type": "string(20)", "required": false, "description": "Jurisdiction code expressing allowances, for example a numeric allowance code."},
    {"name": "exemptions", "type": "array(object{code, amount, currency, effective_from})", "required": true},
    {"name": "credits", "type": "array(object{code, amount, currency, effective_from})", "required": true},
    {"name": "supplemental_method", "type": "enum(FLAT_RATE|AGGREGATE|REGULAR_RATE)", "required": true},
    {"name": "residency_status", "type": "enum(RESIDENT|NON_RESIDENT|TEMPORARY|EXEMPT)", "required": true},
    {"name": "reciprocal_relief_code", "type": "string(20)", "required": false},
    {"name": "certificate_reference", "type": "string(40)", "required": false, "description": "Evidence for a non-standard allowance or exemption."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Expired|Rejected)", "required": true}
  ],
  "invariants": [
    "a tax profile cannot be Active without an effective_from date and a filing_status valid for the jurisdiction",
    "exemption and credit amounts are non-negative",
    "changing filing_status takes effect from a date, never retroactively for a committed run"
  ]
}
```

#### 2.1.7 TaxTable

```json
{
  "name": "TaxTable",
  "kind": "aggregate_root",
  "description": "An approved, effective-dated withholding parameter set: bands, credits and the calculation method for one jurisdiction, tax year, frequency and filing status.",
  "identity": ["tax_table_id"],
  "fields": [
    {"name": "tax_table_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "tax_year", "type": "int", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": true},
    {"name": "pay_frequency", "type": "enum(WEEKLY|BIWEEKLY|SEMI_MONTHLY|MONTHLY|ANNUAL)", "required": true},
    {"name": "filing_status", "type": "string(24)", "required": true},
    {"name": "calculation_method", "type": "enum(CUMULATIVE|NON_CUMULATIVE|ANNUALISED_CURRENT|FLAT_RATE)", "required": true},
    {"name": "bands", "type": "array(object{seq, lower_limit, upper_limit, rate, fixed_amount})", "required": true, "description": "Band limits apply to the base remaining after standard_allowance; band[0].lower_limit = 0; upper_limit null means unbounded. Limits are per pay period."},
    {"name": "standard_allowance", "type": "money", "required": true, "description": "Per-period allowance applied before bands; may be zero."},
    {"name": "credits", "type": "array(object{code, amount, currency, refundable})", "required": true},
    {"name": "supplemental_rules", "type": "array(object{threshold, rate, method})", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "rounding_point", "type": "enum(PER_BAND|PER_PERIOD_TOTAL)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Superseded)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "source_reference", "type": "string(120)", "required": true, "description": "Publication or instrument that the table reproduces."}
  ],
  "invariants": [
    "bands are ordered by seq and are contiguous: band[n].lower_limit = band[n-1].upper_limit",
    "band[0].lower_limit = 0 and exactly one band has upper_limit = null",
    "status = Approved requires approved_by, approved_at and source_reference",
    "effective periods for the same jurisdiction, tax year, frequency and filing status do not overlap",
    "a tax table is never edited after approval; a correction is a new table version"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.8 SocialInsuranceScheme

```json
{
  "name": "SocialInsuranceScheme",
  "kind": "aggregate_root",
  "description": "An effective-dated social-insurance or statutory contribution scheme with floors, caps, categories and employee/employer split.",
  "identity": ["scheme_id", "version"],
  "fields": [
    {"name": "scheme_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "code", "type": "string(24)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "base_basis", "type": "enum(GROSS|AFTER_PRE_TAX|TAXABLE)", "required": true, "description": "Which pay amount the contribution base is taken from."},
    {"name": "employee_floor", "type": "money", "required": true, "description": "Earnings below the employee floor are not contributory for the employee."},
    {"name": "employer_floor", "type": "money", "required": true, "description": "Earnings below the employer floor are not contributory for the employer; it may differ from the employee floor."},
    {"name": "cap_amount", "type": "money", "required": false, "description": "Earnings above the cap are not contributory; null means uncapped."},
    {"name": "cap_period", "type": "enum(PER_PERIOD|ANNUAL)", "required": true},
    {"name": "employee_rate", "type": "rate", "required": true},
    {"name": "employer_rate", "type": "rate", "required": true},
    {"name": "above_cap_rate", "type": "rate", "required": false, "description": "Rate applied above the cap where the jurisdiction continues a reduced contribution; null or 0 stops contributions."},
    {"name": "default_category_code", "type": "string(24)", "required": true, "description": "Category applied when the employee has no specific category for the scheme."},
    {"name": "categories", "type": "array(object{category_code, employee_rate, employer_rate, employee_floor, employer_floor, cap_amount, exempt})", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "rounding_point", "type": "enum(PER_PERIOD_TOTAL|PER_COMPONENT)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Superseded)", "required": true},
    {"name": "source_reference", "type": "string(120)", "required": true}
  ],
  "invariants": [
    "0 <= employee_floor <= cap_amount and 0 <= employer_floor <= cap_amount where a cap exists",
    "employee_rate and employer_rate are non-negative and each at most 1",
    "category overrides replace, never add to, the scheme rates",
    "effective periods of versions of one scheme code do not overlap"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.9 PayrollInput

```json
{
  "name": "PayrollInput",
  "kind": "entity",
  "description": "A dated, sourced amount or quantity that feeds a pay element for one employee and period.",
  "identity": ["input_id"],
  "fields": [
    {"name": "input_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true},
    {"name": "period_id", "type": "ref(PayPeriod)", "required": true},
    {"name": "element_code", "type": "string(24)", "required": true},
    {"name": "input_type", "type": "enum(HOURS|DAYS|AMOUNT|RATE|PERCENT|UNITS)", "required": true},
    {"name": "quantity", "type": "decimal(12,4)", "required": false},
    {"name": "amount", "type": "money", "required": false},
    {"name": "source", "type": "enum(MANUAL|HR_TIME|HR_LEAVE|BONUS_FILE|COMMISSION_FILE|EXPENSE|IMPORT|SYSTEM)", "required": true},
    {"name": "source_reference", "type": "string(80)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Captured|Validated|Rejected|Applied|Cancelled)", "required": true},
    {"name": "rejection_reason", "type": "string(240)", "required": false},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "applied_run_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "exactly one of quantity or amount is present",
    "status = Applied implies applied_run_id is present and the period is not Closed",
    "an input for a period whose status is InputClosed cannot transition to Applied except through an approved correction"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.10 PayrollRun

```json
{
  "name": "PayrollRun",
  "kind": "aggregate_root",
  "description": "One calculation of one pay group for one period, from draft to close or reversal.",
  "identity": ["payroll_run_id"],
  "fields": [
    {"name": "payroll_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_number", "type": "string(24)", "required": true, "immutable": true, "description": "Business number from the run sequence."},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true, "immutable": true},
    {"name": "period_id", "type": "ref(PayPeriod)", "required": true, "immutable": true},
    {"name": "run_type", "type": "enum(REGULAR|OFF_CYCLE|CORRECTION|TERMINATION|SUPPLEMENTAL)", "required": true},
    {"name": "calculation_version", "type": "int", "required": true, "description": "Increments on each recalculation; committed version is frozen."},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Committed|Paid|Closed|Reversed|Cancelled)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "employee_count", "type": "int", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "deduction_total", "type": "money", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "employer_contribution_total", "type": "money", "required": true},
    {"name": "employer_cost_total", "type": "money", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": false},
    {"name": "calculated_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "committed_at", "type": "datetime", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false, "description": "Journal accepted by the ledger for this run."},
    {"name": "payment_batch_id", "type": "uuid", "required": false},
    {"name": "off_cycle_request_ref", "type": "string(40)", "required": false},
    {"name": "reversal_of_run_id", "type": "uuid", "required": false},
    {"name": "reversal_reason", "type": "string(240)", "required": false},
    {"name": "source_event_id", "type": "uuid", "required": true, "description": "Idempotency key of the payroll commit."}
  ],
  "invariants": [
    "gross_total = SUM(run employees.gross) and net_total = SUM(run employees.net)",
    "deduction_total = gross_total - net_total + SUM(negative net carried forward), per PYR-CALC-013",
    "status in (Committed, Paid, Closed) implies journal_id and committed_at are present",
    "status = Reversed implies reversal_of_run_id is null and a matching reversal run references this run",
    "no two non-reversed runs of type REGULAR exist for one period"
  ],
  "lifecycle": "PYR-SM-001"
}
```

#### 2.1.11 PayrollRunEmployee

```json
{
  "name": "PayrollRunEmployee",
  "kind": "entity",
  "description": "The calculated result for one employee in one run, including every element line and its allocation.",
  "identity": ["run_employee_id"],
  "fields": [
    {"name": "run_employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payroll_run_id", "type": "ref(PayrollRun)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pay_data_snapshot", "type": "object", "required": true, "description": "Employee identity, pay group, base pay, cost allocation, tax profile and bank splits as at calculation."},
    {"name": "lines", "type": "array(object{element_code, element_version, seq, type, quantity, rate, amount, taxable, contributory, cost_center_id, project_id})", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "contributory_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "employee_si_amount", "type": "money", "required": true},
    {"name": "employer_si_amount", "type": "money", "required": true},
    {"name": "other_deduction_amount", "type": "money", "required": true, "description": "All employee deductions other than tax and social insurance, including pre-tax deductions."},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "employer_cost_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Calculated|Excluded|Error)", "required": true},
    {"name": "exception_codes", "type": "array(string(12))", "required": true},
    {"name": "payment_split", "type": "array(object{bank_account_ref, amount})", "required": false}
  ],
  "invariants": [
    "gross_amount = SUM(lines where type = EARNING)",
    "net_amount = gross_amount - tax_amount - employee_si_amount - other_deduction_amount, where other_deduction_amount includes every pre-tax and post-tax employee deduction",
    "employer_cost_amount = gross_amount + employer_si_amount + SUM(lines where type = EMPLOYER_CONTRIBUTION)",
    "status = Calculated requires no blocking exception code"
  ]
}
```

#### 2.1.12 Payslip

```json
{
  "name": "Payslip",
  "kind": "aggregate_root",
  "description": "The employee-facing statement for one employee and run, with lines and year-to-date balances.",
  "identity": ["payslip_id"],
  "fields": [
    {"name": "payslip_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payslip_number", "type": "string(32)", "required": true},
    {"name": "payroll_run_id", "type": "ref(PayrollRun)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "pay_date", "type": "date", "required": true},
    {"name": "issue_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object{element_code, description, quantity, rate, amount, category})", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "deduction_total", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "employer_contributions", "type": "array(object{scheme, amount})", "required": true},
    {"name": "ytd", "type": "object{gross, taxable, tax, employee_si, employer_si, net}", "required": true},
    {"name": "leave_balances", "type": "array(object{leave_type, balance_days})", "required": false},
    {"name": "status", "type": "enum(Draft|Issued|Superseded|Void)", "required": true},
    {"name": "supersedes_payslip_id", "type": "uuid", "required": false},
    {"name": "delivery_method", "type": "enum(ELECTRONIC|PRINTED|PORTAL)", "required": true}
  ],
  "invariants": [
    "net_amount = gross_amount - deduction_total",
    "payslip lines equal the committed run employee lines for visible elements",
    "status = Issued implies issue_date is present",
    "a superseded payslip is retained and never edited"
  ],
  "lifecycle": "PYR-SM-002"
}
```

#### 2.1.13 RetroAdjustment

```json
{
  "name": "RetroAdjustment",
  "kind": "entity",
  "description": "A calculated difference between the entitlement at a corrected rate and the amount actually paid for a past period.",
  "identity": ["retro_id"],
  "fields": [
    {"name": "retro_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "element_code", "type": "string(24)", "required": true},
    {"name": "origin_period_id", "type": "ref(PayPeriod)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "old_rate", "type": "rate", "required": true},
    {"name": "new_rate", "type": "rate", "required": true},
    {"name": "quantity", "type": "decimal(12,4)", "required": true, "description": "Hours, days or periods covered by the difference."},
    {"name": "difference_amount", "type": "money", "required": true},
    {"name": "tax_method", "type": "enum(CURRENT_PERIOD|PRIOR_PERIOD_ADJUSTMENT)", "required": true},
    {"name": "reason", "type": "string(240)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Applied|Reversed)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "applied_run_id", "type": "uuid", "required": false},
    {"name": "evidence_ref", "type": "string(80)", "required": true}
  ],
  "invariants": [
    "difference_amount = (new_rate - old_rate) * quantity, rounded once per CALC-008",
    "status = Applied implies applied_run_id is present and the difference appears exactly once in YTD",
    "a retro adjustment for a Closed tax year requires the configured prior-year procedure"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.14 Loan

```json
{
  "name": "Loan",
  "kind": "aggregate_root",
  "description": "An employee advance or loan recovered through payroll deductions.",
  "identity": ["loan_id"],
  "fields": [
    {"name": "loan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "loan_type", "type": "string(24)", "required": true},
    {"name": "principal", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "disbursement_date", "type": "date", "required": true},
    {"name": "interest_rate", "type": "rate", "required": false, "description": "Annual nominal rate; null or 0 for an interest-free advance."},
    {"name": "installment_amount", "type": "money", "required": true},
    {"name": "installments_total", "type": "int", "required": true},
    {"name": "installments_paid", "type": "int", "required": true},
    {"name": "outstanding_balance", "type": "money", "required": true},
    {"name": "schedule", "type": "array(object{seq, due_period_id, opening, interest, principal, installment, closing})", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Active|Settled|WrittenOff|Cancelled)", "required": true},
    {"name": "approval_ref", "type": "string(40)", "required": false},
    {"name": "early_settlement_date", "type": "date", "required": false}
  ],
  "invariants": [
    "outstanding_balance = principal + SUM(schedule.interest) - SUM(schedule.principal applied)",
    "SUM(schedule.installment) = principal + SUM(schedule.interest) within the final-installment adjustment",
    "outstanding_balance >= 0",
    "status = Settled implies outstanding_balance = 0"
  ],
  "lifecycle": "PYR-SM-003"
}
```

#### 2.1.15 Garnishment

```json
{
  "name": "Garnishment",
  "kind": "aggregate_root",
  "description": "A court or authority order to withhold and remit part of an employee's pay, with priority and protected-earnings rule.",
  "identity": ["garnishment_id"],
  "fields": [
    {"name": "garnishment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "order_type", "type": "enum(CREDITOR|CHILD_SUPPORT|SPOUSAL_SUPPORT|TAX_LEVY|STUDENT_LOAN|BANKRUPTCY|OTHER)", "required": true},
    {"name": "issuing_authority", "type": "string(120)", "required": true},
    {"name": "order_reference", "type": "string(60)", "required": true, "description": "Unique per authority; duplicate detection key."},
    {"name": "priority", "type": "int", "required": true, "description": "1 = highest; used when orders compete for the same protected-earnings headroom."},
    {"name": "amount_basis", "type": "enum(FIXED_AMOUNT|PERCENT_OF_DISPOSABLE|PERCENT_OF_GROSS|TIERED)", "required": true},
    {"name": "amount", "type": "money", "required": false},
    {"name": "rate", "type": "rate", "required": false},
    {"name": "protected_earnings_rule", "type": "object{rule_type, floor_amount, percent_limit, multiple_of_minimum_wage}", "required": true},
    {"name": "total_to_withhold", "type": "money", "required": false, "description": "Null for open-ended orders."},
    {"name": "withheld_to_date", "type": "money", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": false},
    {"name": "remittance_target", "type": "object{payee_name, reference, method}", "required": true},
    {"name": "status", "type": "enum(Received|Active|Suspended|Completed|Expired|Cancelled)", "required": true},
    {"name": "case_reference", "type": "string(60)", "required": false}
  ],
  "invariants": [
    "exactly one of amount or rate is present",
    "withheld_to_date <= total_to_withhold where a total is set",
    "priority is unique among Active orders for one employee",
    "status = Completed implies withheld_to_date = total_to_withhold"
  ],
  "lifecycle": "PYR-SM-004"
}
```

#### 2.1.16 BenefitEnrollment

```json
{
  "name": "BenefitEnrollment",
  "kind": "entity",
  "description": "An employee's elected benefit and its contribution amounts, used to generate recurring deductions and employer contributions.",
  "identity": ["enrollment_id"],
  "fields": [
    {"name": "enrollment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "benefit_code", "type": "string(24)", "required": true},
    {"name": "employee_amount", "type": "money", "required": false},
    {"name": "employee_rate", "type": "rate", "required": false},
    {"name": "employer_amount", "type": "money", "required": false},
    {"name": "employer_rate", "type": "rate", "required": false},
    {"name": "pre_tax", "type": "bool", "required": true},
    {"name": "frequency", "type": "enum(PER_PAY_PERIOD|MONTHLY|ANNUAL)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "provider_reference", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Active|Suspended|Ended)", "required": true},
    {"name": "arrears_balance", "type": "money", "required": true}
  ],
  "invariants": [
    "at least one of employee_amount, employee_rate, employer_amount, employer_rate is present",
    "pre_tax can only be true where the benefit_code is flagged pre-tax eligible for the jurisdiction",
    "an ended enrollment cannot generate new deductions but may recover its arrears balance"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.17 PaymentInstruction

```json
{
  "name": "PaymentInstruction",
  "kind": "aggregate_root",
  "description": "The instruction to pay one employee's net pay on one value date, by one or more methods.",
  "identity": ["payment_instruction_id"],
  "fields": [
    {"name": "payment_instruction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payroll_run_id", "type": "ref(PayrollRun)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "method", "type": "enum(BANK_TRANSFER|CHEQUE|CASH|POST_DATED_CHEQUE|SPLIT)", "required": true},
    {"name": "payee_snapshot", "type": "object{payee_name, bank_account_ref, masked_account, cheque_name}", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Proposed|Approved|SentToBank|Settled|PartiallySettled|Failed|Returned|Reversed|Cancelled)", "required": true},
    {"name": "bank_reference", "type": "string(40)", "required": false},
    {"name": "return_reason", "type": "string(120)", "required": false},
    {"name": "reissue_of_payment_id", "type": "uuid", "required": false},
    {"name": "cash_cheque_number", "type": "string(20)", "required": false},
    {"name": "unclaimed_since", "type": "date", "required": false}
  ],
  "invariants": [
    "amount > 0",
    "SUM(split amounts) = amount for a split payment",
    "status = Settled implies bank_reference is present",
    "status = Returned implies return_reason is present",
    "a payment is never edited after SentToBank; corrections are reissues or reversals"
  ],
  "lifecycle": "PYR-SM-009"
}
```

#### 2.1.18 PaymentResult

```json
{
  "name": "PaymentResult",
  "kind": "entity",
  "description": "A bank or cashier response to a payment instruction: settlement, rejection, return or reversal.",
  "identity": ["payment_result_id"],
  "fields": [
    {"name": "payment_result_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_instruction_id", "type": "ref(PaymentInstruction)", "required": true},
    {"name": "result_type", "type": "enum(SETTLED|REJECTED|RETURNED|REVERSED|PARTIAL)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "reason_code", "type": "string(20)", "required": false},
    {"name": "reason_text", "type": "string(240)", "required": false},
    {"name": "bank_reference", "type": "string(40)", "required": false},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "source", "type": "enum(BANK_FILE|BANK_CONFIRMATION|MANUAL|CASHIER)", "required": true}
  ],
  "invariants": [
    "result_type in (REJECTED, RETURNED) requires reason_code or reason_text",
    "SUM(SETTLED and PARTIAL amounts) for one instruction <= instruction.amount",
    "results are append-only"
  ]
}
```

#### 2.1.19 BankFile

```json
{
  "name": "BankFile",
  "kind": "aggregate_root",
  "description": "A generated payment file with independently computed control totals, released to a bank.",
  "identity": ["bank_file_id"],
  "fields": [
    {"name": "bank_file_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "file_reference", "type": "string(32)", "required": true, "immutable": true},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true},
    {"name": "payroll_run_ids", "type": "array(uuid)", "required": true},
    {"name": "bank_account_ref", "type": "string(40)", "required": true},
    {"name": "format_code", "type": "string(24)", "required": true, "description": "Configured bank format identifier."},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "record_count", "type": "int", "required": true},
    {"name": "control_total", "type": "money", "required": true},
    {"name": "payment_instruction_ids", "type": "array(uuid)", "required": true},
    {"name": "hash_digest", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Generated|Released|Accepted|Rejected|Cancelled)", "required": true},
    {"name": "generated_by", "type": "uuid", "required": true},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "rejection_reason", "type": "string(240)", "required": false}
  ],
  "invariants": [
    "record_count = COUNT(payment_instruction_ids)",
    "control_total = SUM(payment instructions.amount)",
    "control_total reconciles to the committed run net_total less payments not included in the file",
    "status = Released implies released_by is present and released_by is not generated_by",
    "a released file is immutable"
  ],
  "lifecycle": "PYR-SM-010"
}
```

#### 2.1.20 YearToDateBalance

```json
{
  "name": "YearToDateBalance",
  "kind": "entity",
  "description": "Accumulated per-employee, per-element, per-tax-year figures used for cumulative tax, statutory reports and payslips.",
  "identity": ["ytd_id"],
  "fields": [
    {"name": "ytd_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "tax_year", "type": "int", "required": true},
    {"name": "element_code", "type": "string(24)", "required": false, "description": "Null for the employee-level totals row."},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "taxable_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "employee_si_amount", "type": "money", "required": true},
    {"name": "employer_si_amount", "type": "money", "required": true},
    {"name": "deduction_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "employer_cost_amount", "type": "money", "required": true},
    {"name": "quantity_balance", "type": "decimal(14,4)", "required": false, "description": "Day or unit balance for BALANCE elements."},
    {"name": "last_run_id", "type": "uuid", "required": true},
    {"name": "updated_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "YTD equals the sum of committed run results for the tax year, excluding reversed runs",
    "YTD is never edited directly; it moves only through commit and reversal",
    "YTD for a Closed tax year is immutable"
  ]
}
```

#### 2.1.21 PayrollPosting

```json
{
  "name": "PayrollPosting",
  "kind": "entity",
  "description": "The record of a payroll journal emitted to the ledger, its acceptance result and any reversal.",
  "identity": ["payroll_posting_id"],
  "fields": [
    {"name": "payroll_posting_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payroll_run_id", "type": "ref(PayrollRun)", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "entry_type", "type": "enum(COMMIT|PAYMENT|REVERSAL|ACCRUAL|ACCRUAL_REVERSAL|REMIT|FX|TERMINATION)", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "source_event_id", "type": "uuid", "required": true},
    {"name": "total_debit", "type": "money", "required": true},
    {"name": "total_credit", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Pending|Posted|Rejected|Reversed)", "required": true},
    {"name": "rejection_code", "type": "string(20)", "required": false},
    {"name": "reverses_journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "total_debit = total_credit in the ledger functional currency",
    "status = Posted implies journal_id is present",
    "status = Rejected leaves the run uncommitted and records the rejection code",
    "one source_event_id produces at most one journal per ledger"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.22 PayrollReconciliation

```json
{
  "name": "PayrollReconciliation",
  "kind": "aggregate_root",
  "description": "A controlled comparison of independent payroll totals for a run, period, liability or bank file.",
  "identity": ["reconciliation_id"],
  "fields": [
    {"name": "reconciliation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scope", "type": "enum(RUN|PERIOD|LIABILITY|BANK_FILE|YTD_TO_GL)", "required": true},
    {"name": "reference_id", "type": "uuid", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "deduction_total", "type": "money", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "liability_total", "type": "money", "required": true},
    {"name": "ledger_total", "type": "money", "required": false},
    {"name": "difference", "type": "money", "required": true},
    {"name": "tolerance", "type": "money", "required": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Reconciled|SignedOff|Reopened)", "required": true},
    {"name": "prepared_by", "type": "uuid", "required": true},
    {"name": "signed_off_by", "type": "uuid", "required": false},
    {"name": "break_items", "type": "array(object{description, amount, owner, resolution})", "required": true},
    {"name": "evidence_ref", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "difference = expected_total - observed_total for the scope",
    "status = SignedOff requires |difference| <= tolerance and signed_off_by not equal to prepared_by",
    "a signed-off reconciliation is immutable; reopening requires authority and a reason"
  ],
  "lifecycle": "PYR-SM-011"
}
```

#### 2.1.23 StatutoryReport

```json
{
  "name": "StatutoryReport",
  "kind": "aggregate_root",
  "description": "A jurisdiction filing or year-end statement produced from committed payroll data.",
  "identity": ["statutory_report_id"],
  "fields": [
    {"name": "statutory_report_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "report_type", "type": "enum(TAX_SUMMARY|SI_CONTRIBUTIONS|NEW_HIRES|TERMINATIONS|YEAR_END_STATEMENT|CORRECTION_FILING|LEVY_RETURN)", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "pay_group_id", "type": "ref(PayGroup)", "required": true},
    {"name": "tax_year", "type": "int", "required": true},
    {"name": "period_id", "type": "uuid", "required": false},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Filed|Rejected|Corrected)", "required": true},
    {"name": "filed_at", "type": "datetime", "required": false},
    {"name": "filing_reference", "type": "string(40)", "required": false},
    {"name": "totals", "type": "object{gross, taxable, tax, employee_si, employer_si, headcount}", "required": true},
    {"name": "correction_of_report_id", "type": "uuid", "required": false},
    {"name": "evidence_ref", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "totals are derived from committed runs and equal the corresponding YTD figures",
    "status = Filed implies filing_reference and filed_at are present",
    "a corrected filing references the original report"
  ],
  "lifecycle": "PYR-SM-011"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned elsewhere. The module stores a snapshot at the
point stated; later changes to the source do not rewrite the snapshot.

#### 2.2.1 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master (external to this module)",
  "purpose": "Identify the employing entity, its registration country and functional currency.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "tax_identifier", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when a pay group is configured and when a statutory report is produced.",
  "fallback": "If unavailable, the module uses the last recorded snapshot and blocks new pay groups and statutory filings that require a registration number."
}
```

#### 2.2.2 LedgerView

```json
{
  "name": "LedgerView",
  "owner": "General Ledger module (external to this module)",
  "purpose": "Resolve account purposes to accounts, validate the posting period and receive journals.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "account_purposes", "type": "array(object{purpose, account_code, required_dimensions})", "required": true},
    {"name": "periods", "type": "array(object{period_id, fiscal_year, period_number, start_date, end_date, status})", "required": true},
    {"name": "rounding_policy", "type": "enum(ROUNDING_ACCOUNT|LARGEST_LINE)", "required": true}
  ],
  "freshness": "Period status is read immediately before each posting; account mapping is read at commit.",
  "fallback": "If unavailable, the module uses the last cached mapping and refuses to commit a run whose posting period status cannot be confirmed."
}
```

#### 2.2.3 EmployeeView

```json
{
  "name": "EmployeeView",
  "owner": "Human Resources module (external to this module)",
  "purpose": "Identify the employee, employment status, hire and termination dates and organizational assignment.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "display_name", "type": "string(160)", "required": true},
    {"name": "hire_date", "type": "date", "required": true},
    {"name": "termination_date", "type": "date", "required": false},
    {"name": "termination_reason", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true},
    {"name": "department_id", "type": "uuid", "required": false},
    {"name": "job_id", "type": "uuid", "required": false},
    {"name": "pay_group_id", "type": "uuid", "required": false}
  ],
  "freshness": "Received on hire and on change; snapshotted at calculation.",
  "fallback": "Without HRS the module accepts a manual employee import (§3.3) and treats the imported record as the source until HRS data is enabled."
}
```

#### 2.2.4 CompensationView

```json
{
  "name": "CompensationView",
  "owner": "Human Resources module (external to this module)",
  "purpose": "Supply approved compensation changes with effective dates.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "base_amount", "type": "money", "required": true},
    {"name": "frequency", "type": "enum(WEEKLY|BIWEEKLY|SEMI_MONTHLY|MONTHLY|ANNUAL)", "required": true},
    {"name": "allowances", "type": "array(object{code, amount, currency})", "required": true},
    {"name": "pay_grade", "type": "string(20)", "required": false},
    {"name": "approval_reference", "type": "string(40)", "required": false}
  ],
  "freshness": "Received when a compensation change is approved; snapshotted at calculation.",
  "fallback": "Without HRS, compensation is maintained on EmployeePayData with the same effective dating and approval rules."
}
```

#### 2.2.5 LeaveAndTimeView

```json
{
  "name": "LeaveAndTimeView",
  "owner": "Human Resources module (external to this module)",
  "purpose": "Supply approved time, absence and leave that affect pay or leave balances.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "record_type", "type": "enum(TIME|LEAVE|ABSENCE)", "required": true},
    {"name": "leave_type", "type": "string(24)", "required": false},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "quantity", "type": "decimal(12,4)", "required": true},
    {"name": "unit", "type": "enum(HOURS|DAYS)", "required": true},
    {"name": "paid", "type": "bool", "required": true},
    {"name": "approval_reference", "type": "string(40)", "required": false}
  ],
  "freshness": "Received on approval; must arrive before the period input cut-off to be paid in that period.",
  "fallback": "Without HRS, time and leave are captured as PayrollInput records and approved in this module."
}
```

#### 2.2.6 BankAccountView

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank module (external to this module)",
  "purpose": "Identify the employer bank account that funds payroll and the employee payee account reference.",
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
  "freshness": "Read at payment generation; payment keeps an immutable payee snapshot.",
  "fallback": "Without CSB, the module records the account reference locally and produces a payment file for manual release; unverified accounts require approval before inclusion."
}
```

#### 2.2.7 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency module (external to this module)",
  "purpose": "Convert payroll amounts between payment, transaction and functional currencies.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "source", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Superseded)", "required": true}
  ],
  "freshness": "Read at commit and at payment; the rate used is stored on the posting.",
  "fallback": "Without MCR, the module operates in a single currency or uses a manually entered rate with approval, marked as a manual rate."
}
```

#### 2.2.8 StatutoryParameterView

```json
{
  "name": "StatutoryParameterView",
  "owner": "External statutory rule service (optional, external to this module)",
  "purpose": "Supply jurisdiction parameter sets (bands, rates, floors, caps, filing deadlines) with effective dates.",
  "fields": [
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "parameter_set_code", "type": "string(40)", "required": true},
    {"name": "tax_year", "type": "int", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": true},
    {"name": "payload", "type": "object", "required": true, "description": "Bands, rates, floors, caps and deadlines in the structure of TaxTable and SocialInsuranceScheme."},
    {"name": "source_reference", "type": "string(120)", "required": true},
    {"name": "published_at", "type": "datetime", "required": true}
  ],
  "freshness": "Checked at the start of every payroll cycle; an approved parameter set is copied locally with its effective dates.",
  "fallback": "Without the service, parameters are maintained manually in TaxTable and SocialInsuranceScheme under the approval rules of §9.2 and are equally valid for calculation."
}
```

### 2.3 Entity Relationships

```text
PayGroup 1---1 PayrollCalendar 1---* PayPeriod 1---* PayrollRun
PayrollRun 1---* PayrollRunEmployee *---1 EmployeePayData *---1 TaxProfile
PayrollRun 1---1 BankFile 1---* PaymentInstruction 1---* PaymentResult
PayrollRun 1---* Payslip
PayrollRun 1---1 PayrollPosting (per entry type)
PayGroup 1---* PayElementDefinition
EmployeePayData 1---* BenefitEnrollment
EmployeePayData 1---* Garnishment
EmployeePayData 1---* Loan
PayrollRunEmployee 1---* RetroAdjustment (applied in a run)
EmployeePayData 1---1 YearToDateBalance (per tax year, plus per-element rows)
PayrollRun 1---* PayrollReconciliation
PayGroup 1---* StatutoryReport
```

Ownership boundaries inside the module:

1. `PayGroup`, `PayrollCalendar`, `PayPeriod`, `PayElementDefinition` are configuration aggregates.
   Changes are effective-dated and approved; committed runs keep the version used.
2. `EmployeePayData`, `TaxProfile`, `BenefitEnrollment`, `Loan`, `Garnishment` are employee-level
   records; only this module writes them, and only through the change rules of §3.3.
3. `PayrollRun`, `PayrollRunEmployee`, `Payslip`, `PaymentInstruction`, `BankFile`, `PaymentResult`,
   `YearToDateBalance`, `PayrollPosting`, `PayrollReconciliation`, `StatutoryReport` are
   transaction records produced by processing. Once committed they are immutable except through the
   reversal, correction, reissue, and supersession paths defined in this specification.
4. `RetroAdjustment` is created by calculation but approved as a business adjustment; it is applied
   to exactly one run and never re-applied.

### 2.4 State Machines and Lifecycles

#### PYR-SM-001 — PayrollRun lifecycle

| State | Meaning |
|---|---|
| Draft | Run created; inputs may still change; no amounts are fixed. |
| Calculated | All employees calculated for one calculation_version; results may be reviewed and recalculated. |
| Approved | An authorized approver accepted the calculated version; recalculating returns the run to Calculated with a new version. |
| Committed | Amounts frozen; payslips issued, liabilities and journal created, payment instructions proposed. |
| Paid | Every payment instruction of the run is Settled or the run is paid manually with evidence. |
| Closed | Period liability and reconciliation complete; no further processing except reversal. |
| Reversed | A reversal run has fully negated this run's amounts and postings. |
| Cancelled | Abandoned before commit; no financial effect. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create run | Pay group Active; period exists; no other non-cancelled regular run for the period | Draft | Run number issued |
| Draft | Validate | Every included employee has pay data, tax profile and valid payment method | Draft | Exception list produced; no amounts |
| Draft | Calculate | Validation has no blocking exception | Calculated | RunEmployee results, totals, calculation_version = 1 |
| Calculated | Recalculate | Actor authorized; nothing committed | Calculated | New calculation_version; prior version retained for comparison |
| Calculated | Approve | Approver authorized; SoD satisfied; all blocking exceptions cleared | Approved | Approval evidence stored |
| Approved | Commit | Posting period open; journal accepted; net payable > 0 or zero-pay policy satisfied | Committed | Journal posted, payslips issued, liabilities recorded, payment instructions Proposed |
| Committed | Record payment | All instructions Settled or manual payment evidenced | Paid | Payment postings completed |
| Paid | Close | Liabilities remitted or scheduled; reconciliation signed off | Closed | Period may close; YTD frozen for the run |
| Committed | Reverse | Reversal authorized; reason recorded; period accepts journal | Reversed | Reversal journal, YTD negated, payslips superseded, liabilities reversed |
| Paid | Reverse | Reversal authorized; payment recovery plan recorded | Reversed | Reversal journal, recovery instruction created |
| Draft | Cancel | No commit occurred | Cancelled | Run retained for audit |
| Calculated | Cancel | Nothing committed; approval not yet given | Cancelled | Approval evidence voided with reason |
| Approved | Cancel | Manager authorizes | Cancelled | Approval and reason retained |

Terminal states: `Closed`, `Reversed`, `Cancelled`. A `Reversed` run is never reopened; the correction
is a new run.

#### PYR-SM-002 — Payslip lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Issue | Run reaches Committed | Issued | Issue date set; delivery queued; `evt.pyr.payslip.issued` published |
| Issued | Supersede | Reversal or correction produces a replacement | Superseded | Original retained; replacement links to it |
| Issued | Void | Payslip issued in error before delivery | Void | Reason recorded; replacement required |
| Draft | Issue | Run commits | Issued | — |

#### PYR-SM-003 — Loan lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Propose | Employee eligible; amount within limit | Draft | Schedule generated |
| Draft | Approve | Approver authorized; SoD satisfied | Approved | Disbursement instruction created |
| Approved | Disburse | Payment confirmed | Active | Receivable posted; installments scheduled |
| Active | Final installment | outstanding_balance = 0 | Settled | Receivable cleared |
| Active | Write off | Authorized write-off with reason | WrittenOff | Loss posted; no further recovery |
| Active | Early settle | Employee pays balance or final deduction | Settled | Interest adjustment per CALC-010 |
| Draft/Approved | Cancel | Before disbursement | Cancelled | No receivable |

#### PYR-SM-004 — Garnishment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Receive order | Order reference unique; employee exists | Received | Evidence attached |
| Received | Activate | Order validated and employment active | Active | Order enters deduction priority queue |
| Active | Suspend | Authority instruction or insufficient headroom over consecutive periods | Suspended | Withholding stops; arrears tracked |
| Suspended | Reactivate | Cause removed | Active | Withholding resumes at current priority |
| Active | Complete | total_to_withhold reached | Completed | Remittance reconciled; order closed |
| Active | Expire | end_date passed | Expired | Last withholding calculated |
| Received/Active | Cancel | Order withdrawn or invalid | Cancelled | Reason recorded; any withheld amount refunded through payroll |

#### PYR-SM-005 — EmployeePayData lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Employee exists; pay group Active | Draft | Effective-dated record |
| Draft | Activate | Required fields valid; approval where policy requires | Active | Prior version truncated to day before effective_from and set to Superseded |
| Active | End | Termination or transfer | Ended | No further calculation after effective_to |
| Active | Supersede | New effective-dated version activated | Superseded | History retained |

#### PYR-SM-006 — PayGroup lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create | Legal entity active; jurisdiction and currency valid | Draft | — |
| Draft | Activate | Calendar exists; element set complete | Active | Available for runs |
| Active | Suspend | Business decision | Suspended | No new runs; existing runs continue |
| Suspended | Reactivate | Cause removed | Active | — |
| Active | Close | All periods Closed | Closed | Immutable configuration |

#### PYR-SM-007 — PayPeriod and calendar lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Planned | Open | Reached open date or manual open | Open | Inputs accepted |
| Open | Close input | Input cut-off reached | InputClosed | Late inputs rejected or queued as arrears |
| InputClosed | Record payment | Regular run Paid | Paid | Payment evidence |
| Paid | Close period | All runs Closed or Reversed; reconciliation signed off | Closed | No further postings |

#### PYR-SM-008 — PayElementDefinition lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Activate | Formula valid; priority unique; effective_from not before prior version end | Active | Usable by calculation from effective date |
| Active | Retire | No committed run after effective_to | Retired | Not selectable for new inputs; history retained |

#### PYR-SM-009 — PaymentInstruction lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Propose | Run committed | Proposed | Included in bank file candidate set |
| Proposed | Approve | Approver authorized; bank details verified or approved | Approved | Eligible for file generation |
| Approved | Send to bank | File released and accepted | SentToBank | File control totals recorded |
| SentToBank | Settle | Bank confirms | Settled | Payment posting; `evt.pyr.run.paid` when whole run settles |
| SentToBank | Partial | Bank confirms part | PartiallySettled | Residual instruction remains |
| SentToBank | Fail | Bank rejects | Failed | Reason recorded; reissue path |
| SentToBank | Return | Bank returns after credit | Returned | Recovery instruction; liability reinstated |
| Settled | Reverse | Authorized reversal | Reversed | Reversal posting |
| Proposed/Approved | Cancel | Before release | Cancelled | Removed from file |

#### PYR-SM-010 — BankFile lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Generate | All instructions Approved; control totals recomputed | Generated | Hash and totals stored |
| Generated | Release | Releaser authorized and different from generator | Released | File transmitted; evidence stored |
| Released | Accept | Bank acknowledgement | Accepted | Instructions move to SentToBank |
| Released | Reject | Bank rejection | Rejected | Instructions return to Approved; reason recorded |
| Generated | Cancel | Before release | Cancelled | Instructions remain Approved |

#### PYR-SM-011 — Supporting record lifecycles

Status transitions for records that do not warrant a separate state machine.

| Entity | From | Business event | To | Side effects |
|---|---|---|---|---|
| PayrollInput | Captured | Validation passes | Validated | Eligible for calculation |
| PayrollInput | Captured/Validated | Validation fails | Rejected | Reason recorded; excluded from calculation |
| PayrollInput | Validated | Applied to a run | Applied | Applied run reference stored; input immutable |
| PayrollInput | Captured/Validated | Withdrawn before use | Cancelled | Retained for audit |
| RetroAdjustment | Draft | Approval | Approved | Approval evidence stored |
| RetroAdjustment | Approved | Included in a run | Applied | Difference paid once; YTD corrected |
| RetroAdjustment | Applied | Reversal of the applying run | Reversed | Difference removed from YTD; not reapplied automatically |
| BenefitEnrollment | Active | Suspension | Suspended | No new deduction; arrears tracked |
| BenefitEnrollment | Suspended | Reactivation | Active | Deduction resumes |
| BenefitEnrollment | Active/Suspended | End date reached | Ended | No new deduction; arrears remain recoverable |
| PayrollPosting | Pending | Ledger accepts | Posted | Journal ID stored; run may commit |
| PayrollPosting | Pending | Ledger rejects | Rejected | Reason stored; run remains uncommitted |
| PayrollPosting | Posted | Run reversed | Reversed | Mirror journal posted |
| StatutoryReport | Draft | Approval | Approved | Filing evidence prepared |
| StatutoryReport | Approved | Filing recorded | Filed | Filing reference and date stored |
| StatutoryReport | Filed | Correction accepted | Corrected | New report references the original |
| PayrollReconciliation | InProgress | All breaks resolved within tolerance | Reconciled | Evidence attached |
| PayrollReconciliation | Reconciled | Independent sign-off | SignedOff | Immutable; period may close |
| PayrollReconciliation | SignedOff | New break identified | Reopened | Authority and reason recorded |
| TaxTable / SocialInsuranceScheme | Draft | Approval | Approved | Usable from its effective date |
| TaxTable / SocialInsuranceScheme | Approved | New version approved | Superseded | Retained for reproduction of committed runs |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| PYR-INV-001 | Gross pay of a run employee = SUM of its earning lines. | At calculation and commit |
| PYR-INV-002 | Net pay = gross pay − employee tax − employee social insurance − employee deductions, floored at zero by policy. | At calculation and commit |
| PYR-INV-003 | Employer cost = gross pay + SUM of employer contribution lines. | At calculation and commit |
| PYR-INV-004 | Run totals equal the sum of run employee totals for every total field. | At calculation, commit, and payment |
| PYR-INV-005 | Each committed run has exactly one commit journal per ledger; its debits equal its credits in functional currency. | At commit |
| PYR-INV-006 | YTD balances equal the sum of committed, non-reversed runs for the tax year. | At commit and reversal |
| PYR-INV-007 | No employee appears twice in the same run. | At validation |
| PYR-INV-008 | A committed run's amounts, lines, and element versions never change. | Continuously |
| PYR-INV-009 | Payment instructions for a run total the run's net payable, less amounts not yet paid. | At file generation and payment |
| PYR-INV-010 | Withheld liabilities (tax, social insurance, benefits, garnishments, loans) equal remittances plus outstanding liability at all times. | At remittance and period close |
| PYR-INV-011 | Protected earnings are never breached: net after protected deductions is at least the jurisdiction floor. | At calculation |
| PYR-INV-012 | A loan's outstanding balance equals disbursed principal plus interest charged less principal recovered. | After each commit |
| PYR-INV-013 | A retro adjustment is applied exactly once; the same difference never appears in two runs. | At application |
| PYR-INV-014 | Every statutory report total equals the corresponding YTD totals for its population. | At report approval |
| PYR-INV-015 | Cost allocation percentages sum to 100.0000 per employee; the allocated amount equals the posted expense. | At commit |
| PYR-INV-016 | No posting is made to a period that is not Open, or SoftClosed with adjustment authority. | At commit and remittance |

---

## 3. Functional Requirements

Priorities use MoSCoW. Every requirement is acceptable using this specification plus the stubs in
§7.7 and §7.8. Monetary examples use ISO 4217 minor units; every example states its currency,
jurisdiction and effective date.

### 3.1 Pay Groups and Calendars

#### PYR-FR-001 — Define a pay group

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Data Steward
- **Statement:** The module shall record a pay group with a unique code, legal entity, jurisdiction,
  payment currency, pay frequency, proration basis, default payment method, and payslip lead days
  before any employee or period can be assigned to it.
- **Rules:** PYR-BR-001, PYR-BR-003
- **Acceptance criteria:**
  1. Given an active legal entity in country `GB` with functional currency `GBP`, when a pay group is
     created with frequency `MONTHLY` and proration basis `WORKING_DAYS`, then the group exists in
     status `Draft` and can be activated once a calendar exists.
  2. Given a pay group with a committed run, when an actor attempts to change its currency from `GBP`
     to `EUR`, then the module rejects the change with PYR-E-002 and the group is unchanged.
  3. Given a pay group whose jurisdiction is not supported by any approved tax table, when activation
     is attempted, then the module rejects it with PYR-E-011.

#### PYR-FR-002 — Generate and maintain the payroll calendar

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall generate a contiguous, non-overlapping sequence of pay periods for a
  pay group for a stated horizon, each with period start, period end, input cut-off, pay date and tax
  year, and shall prevent manual edits that would break continuity.
- **Rules:** PYR-BR-002, PYR-BR-004
- **Acceptance criteria:**
  1. Given a monthly group anchored at 2026-01-01, when a 12-period calendar is generated, then 12
     periods exist, period 1 runs 2026-01-01 to 2026-01-31 and period 12 runs 2026-12-01 to
     2026-12-31, and the periods are contiguous.
  2. Given a generated calendar, when an actor changes period 4's end date from 2026-04-30 to
     2026-04-29, then the module rejects the edit with PYR-E-003 because period 5 would start on
     2026-04-30 and overlap.
  3. Given a period with status `InputClosed`, when a new period is generated for the following month,
     then the existing period's dates and status are unchanged.

#### PYR-FR-003 — Determine the pay date and banking-day adjustment

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Specialist
- **Statement:** The module shall calculate each period's pay date from the configured offset after the
  period end, and shall move it to the previous banking day when it falls on a non-banking day, unless
  the jurisdiction requires the following banking day.
- **Rules:** PYR-BR-003
- **Acceptance criteria:**
  1. Given a period ending 2026-05-31 with a pay-date offset of 0 days and a rule of previous banking
     day, when 2026-05-31 is a Sunday, then the pay date is 2026-05-29 (Friday).
  2. Given the same period and an offset of 25 calendar days, when the calculated date is a public
     holiday, then the pay date moves to the previous banking day and the change is recorded with the
     holiday reference.
  3. Given a pay date earlier than the period end for a group not configured for advance payment, when
     the calendar is validated, then the module rejects it with PYR-E-004.

#### PYR-FR-004 — Request and approve an off-cycle run

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager, Payroll Approver
- **Statement:** The module shall record an off-cycle request with run type, reason, population,
  amount basis, pay date and approval, and shall prevent an off-cycle run from being created without
  an approved request.
- **Rules:** PYR-BR-038
- **Acceptance criteria:**
  1. Given a committed June run and an employee omitted from it, when an off-cycle request is raised
     with reason "omitted employee", approved by the Payroll Manager and calculated, then a run of
     type `OFF_CYCLE` exists for the same period with net pay equal to the omitted amount and no
     duplicate of the original run's amounts.
  2. Given an off-cycle request without approval, when a run is created, then the module rejects it
     with PYR-E-030 and no run exists.
  3. Given an approved off-cycle request for a period whose status is `Closed`, when the run is
     committed, then the module rejects the commit with PYR-E-031 unless the period is reopened with
     authority.

### 3.2 Pay Elements and Definitions

#### PYR-FR-005 — Define a pay element

- **Priority:** Must
- **Actors:** Payroll Manager, Tax Accountant
- **Statement:** The module shall record a pay element definition with element type, taxability,
  contributory flag, deduction timing, priority, formula type and formula, rounding, cost account
  purpose, payslip visibility, arrears permission, and effective dates.
- **Rules:** PYR-BR-005, PYR-BR-006, PYR-BR-018
- **Acceptance criteria:**
  1. Given a deduction element "Pension 5%" with deduction timing `PRE_TAX`, contributory flag false,
     priority 200 and formula `5% of BASIC`, when saved and activated effective 2026-04-01, then the
     element is available to calculations from that date.
  2. Given a deduction element with priority 200, when another active element in the same pay group is
     saved with priority 200, then the module rejects it with PYR-E-006.
  3. Given an element of type `EMPLOYER_CONTRIBUTION`, when it is saved with deduction timing
     `PRE_TAX`, then the module rejects it with PYR-E-007.

#### PYR-FR-006 — Version and effective-date element definitions

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall keep every element definition version with its effective period, use
  the version effective on the pay period end date for calculation, and preserve the version used on
  each committed payslip line.
- **Rules:** PYR-BR-006
- **Acceptance criteria:**
  1. Given element "Overtime" version 1 effective to 2026-06-30 and version 2 effective 2026-07-01
     with a multiplier change from 1.5 to 1.75, when the June and July periods are calculated, then
     June uses version 1 and July uses version 2.
  2. Given a committed July run, when element version 2 is retired, then the committed payslip lines
     still show version 2 and the amounts do not change.
  3. Given a request to activate a version effective 2026-07-01 while version 1 is effective to
     2026-07-31, when saved, then the module rejects the overlap with PYR-E-008.

#### PYR-FR-007 — Order elements by priority

- **Priority:** Must
- **Actors:** Payroll Manager
- **Statement:** The module shall calculate earning elements in ascending priority order and apply
  deduction elements in ascending priority order against the pay available at that point, so that a
  later deduction sees the effect of earlier deductions.
- **Rules:** PYR-BR-005, PYR-CALC-001
- **Acceptance criteria:**
  1. Given elements Basic (priority 100), Overtime (120), Tax (800), Pension (200) and Loan (700),
     when a period is calculated, then earnings are summed before deductions, Pension applies before
     Loan, and Tax applies after the pre-tax pension.
  2. Given a loan installment of 500.00 and available pay of 300.00 after higher-priority deductions,
     when the loan element is applied, then the deduction is limited to 300.00 and the shortfall is
     recorded as loan arrears.
  3. Given two deduction elements with equal priority, when the run is validated, then the module
     rejects the configuration with PYR-E-006.

#### PYR-FR-008 — Maintain balance-bearing elements

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall maintain balances for elements that carry a balance (leave days,
  loan principal, benefit arrears, YTD buckets), update them only through committed runs and
  approved balance adjustments, and expose the balance before and after each transaction.
- **Rules:** PYR-BR-035, PYR-BR-037
- **Acceptance criteria:**
  1. Given an employee with 18.0 leave days accrued and a 3.0-day payout in a committed run, when the
     run commits, then the leave balance is 15.0 days and the movement is recorded against the run.
  2. Given a loan balance of 3,000.00 and a final deduction of 3,000.00, when the run commits, then
     the balance is 0.00 and the loan status becomes `Settled`.
  3. Given a manual balance adjustment without approval, when it is submitted, then the module rejects
     it with PYR-E-026.

#### PYR-FR-009 — Handle arrears per element

- **Priority:** Should
- **Actors:** Payroll Specialist
- **Statement:** The module shall record unpaid amounts as element arrears when an element is marked
  arrears-allowed and the amount cannot be paid in the period, and shall carry them to the next
  calculated run with their origin period.
- **Rules:** PYR-BR-014, PYR-BR-030
- **Acceptance criteria:**
  1. Given an employee whose overtime input arrives after the June cut-off, when the June run
     calculates, then the overtime is not paid in June, an arrears record for June exists with the
     amount, and the July run includes it as a distinct line with origin period June.
  2. Given arrears of 400.00 carried into July, when July commits, then YTD gross increases by 400.00
     and the arrears record is closed with the applied run reference.
  3. Given an element with `arrears_allowed = false` and an unpaid amount, when the period closes,
     then the module raises PYR-E-015 instead of carrying an arrears balance.

### 3.3 Employee Pay Data

#### PYR-FR-010 — Maintain employee pay data

- **Priority:** Must
- **Actors:** Payroll Specialist, HRS Liaison
- **Statement:** The module shall record effective-dated employee pay data including pay group, base
  pay, frequency, standard hours, FTE, cost center and cost split, payment method and splits, tax
  profile, statutory identifiers, residency and work country.
- **Rules:** PYR-BR-009, PYR-BR-013
- **Acceptance criteria:**
  1. Given an employee hired 2026-04-13 with base pay 5,000.00 `GBP` monthly, when pay data effective
     2026-04-13 is activated, then the employee is included in the April run with proration from the
     hire date.
  2. Given a cost split of 60% to cost center `CC-100` and 40% to `CC-200`, when a run commits, then
     the expense is allocated 3,000.00 and 2,000.00 for gross pay of 5,000.00 and the allocated total
     equals the posted expense.
  3. Given a cost split of 60% and 30%, when pay data is activated, then the module rejects it with
     PYR-E-010.

#### PYR-FR-011 — Import employee data manually when HRS is absent

- **Priority:** Must
- **Actors:** Payroll Data Steward, Payroll Manager
- **Statement:** The module shall accept a manual employee import containing employee identity,
  pay group, compensation, tax profile, bank details and cost allocation, validate it row by row, reject
  the whole file on structural errors, and treat imported records as authoritative only while the HRS
  feed is disabled.
- **Rules:** PYR-BR-012
- **Acceptance criteria:**
  1. Given a file with 120 valid rows, when imported, then 120 employee pay records exist, a batch
     reference is recorded, and the import summary reports 120 accepted and 0 rejected.
  2. Given a file in which two rows carry the same employee number, when imported, then the second row
     is rejected with PYR-E-012, the first is accepted, and the summary reports 1 rejected row.
  3. Given an import while the HRS feed is enabled, when submitted, then the module rejects the import
     with PYR-E-013 and no records are created.

#### PYR-FR-012 — Control pay-rate and bank-detail changes

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Approver, Payroll Manager
- **Statement:** The module shall require independent approval for a base-pay change above the
  configured threshold and for any change to payment bank details, and shall delay the first use of new
  bank details by the configured waiting period.
- **Rules:** PYR-BR-010, PYR-BR-011
- **Acceptance criteria:**
  1. Given a base-pay change of 12.0% for an employee, above the 10.0% threshold, when submitted
     without approval, then the change remains `Draft` and the run uses the prior approved rate.
  2. Given bank details changed on 2026-06-02 with a 5-day waiting period, when the June run pays on
     2026-06-25, then the new account may be used; when an off-cycle run pays on 2026-06-04, then the
     payment is held with PYR-E-021.
  3. Given a bank-detail change approved by the same actor who requested it, when approved, then the
     module rejects the approval with PYR-E-020.

#### PYR-FR-013 — Configure tax profile and payment splits

- **Priority:** Must
- **Actors:** Payroll Specialist, Tax Accountant, Employee
- **Statement:** The module shall record a jurisdiction tax profile (filing status, allowance code,
  exemptions, credits, residency, supplemental method, certificate reference) and a payment split
  (fixed amounts plus at most one remainder), and shall use them in calculation and payment.
- **Rules:** PYR-BR-013, PYR-BR-022
- **Acceptance criteria:**
  1. Given a tax profile with filing status `SINGLE` and a standard allowance, when the period is
     calculated, then the tax table for `SINGLE`, the period frequency and the effective date is used
     and the table ID is stored on the result.
  2. Given a split of 1,200.00 to account A and the remainder to account B on net pay of 3,554.83,
     when payment instructions are generated, then A receives 1,200.00, B receives 2,354.83, and the
     total is 3,554.83.
  3. Given fixed split amounts of 1,200.00 and 2,500.00 against net pay of 3,554.83, when the run is
     committed, then the module rejects the split with PYR-E-022.

### 3.4 Time, Leave and Variable Inputs

#### PYR-FR-014 — Capture time and attendance inputs

- **Priority:** Must
- **Actors:** Payroll Specialist, HRS Liaison
- **Statement:** The module shall capture or import approved hours, overtime, shift assignments,
  absence and leave for each employee and period, with quantity, unit, source and approval reference,
  and shall reject hours that exceed the maximum configured for a period without approval.
- **Rules:** PYR-BR-014, PYR-BR-028
- **Acceptance criteria:**
  1. Given 6.0 approved overtime hours at 1.5 times an hourly rate of 24.00, when the period is
     calculated, then the overtime earning is 216.00 for those hours.
  2. Given an employee with 38.0 standard hours and an input of 210.0 hours in a weekly period with a
     configured maximum of 168.0, when captured, then the module rejects the input with PYR-E-016.
  3. Given the same overtime input submitted twice with the same source reference, when the second is
     captured, then the module rejects it as a duplicate with PYR-E-017 and the first remains.

#### PYR-FR-015 — Capture bonuses, commissions and one-time payments

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall capture bonus, commission, incentive and one-time payments as
  earning inputs with an element code, amount, currency, period and business reference, and shall
  classify them as supplemental or regular according to the element definition.
- **Rules:** PYR-BR-024, PYR-BR-038
- **Acceptance criteria:**
  1. Given an approved bonus of 2,000.00 on the supplemental element "Annual bonus", when the period
     is calculated, then the bonus appears as a separate gross line and is withheld under the
     configured supplemental method.
  2. Given a commission file with a row that references an employee who is not in the pay group, when
     imported, then that row is rejected with PYR-E-018 and other rows are accepted.
  3. Given a one-time payment scheduled for a period that is `InputClosed`, when captured, then the
     input is held for the next period and reported as arrears with the original period.

#### PYR-FR-016 — Validate inputs and enforce the cut-off

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall validate every payroll input before calculation (employee in group,
  element active, quantity or amount present, non-negative unless permitted, approval present where
  required, no duplicate) and shall stop accepting inputs for a period at its input cut-off.
- **Rules:** PYR-BR-014, PYR-BR-015, PYR-BR-016
- **Acceptance criteria:**
  1. Given 40 inputs for a period with 3 missing approvals, when validation runs, then 37 inputs are
     `Validated`, 3 are `Rejected` with PYR-E-019, and calculation is blocked until the rejected inputs
     are corrected or excluded.
  2. Given a period whose cut-off passed at 2026-06-20T18:00, when an input is captured on
     2026-06-21, then the input is dated to the next period and marked as arrears.
  3. Given a negative deduction input of −50.00 without a reason, when captured, then the module
     rejects it with PYR-E-023.

### 3.5 Gross-to-Net Calculation

#### PYR-FR-017 — Calculate gross pay

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate gross pay as the sum of all earning elements for the
  period, applying each element's formula, quantity, rate, rounding rule and priority, and shall
  produce one line per element per employee for audit and payslip.
- **Rules:** PYR-BR-005, PYR-BR-017, PYR-CALC-001
- **Acceptance criteria:**
  1. Given basic pay of 5,000.00, no other earnings and a monthly period, when calculated, then gross
     pay is 5,000.00 with one basic line.
  2. Given basic pay 5,000.00 and a retro earning of 400.00, when calculated, then gross pay is
     5,400.00 and the two lines are separately visible.
  3. Given an earning element whose formula references a base element that is not present for the
     employee, when calculated, then the employee is flagged with PYR-E-024 and the run is blocked
     from approval until the element is corrected or excluded.

#### PYR-FR-018 — Determine taxable and contributory bases

- **Priority:** Must
- **Actors:** Payroll Specialist, Tax Accountant
- **Statement:** The module shall derive taxable pay and contributory pay from the element flags and
  the jurisdiction rules, applying pre-tax deductions to the taxable base and the scheme's base basis
  to the contributory base, and shall never derive a negative base.
- **Rules:** PYR-BR-018, PYR-BR-019, PYR-CALC-002
- **Acceptance criteria:**
  1. Given gross pay 5,000.00 and a pre-tax pension of 250.00, when calculated, then taxable pay is
     4,750.00 and contributory pay remains 5,000.00 where the scheme base is gross.
  2. Given gross pay 5,000.00 and pre-tax deductions of 5,400.00, when calculated, then the taxable
     base is 0.00, the 400.00 excess is carried forward or refunded per policy, and the employee is
     flagged with PYR-E-025.
  3. Given a non-taxable earning of 300.00 and a taxable earning of 1,000.00, when calculated, then
     taxable pay is 1,000.00 and gross pay is 1,300.00.

#### PYR-FR-019 — Apply pre-tax and post-tax deductions in priority order

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall apply pre-tax deductions before income tax and post-tax deductions
  after income tax and social insurance, in ascending element priority, and shall cap each deduction at
  the pay available for it unless the element permits a negative result.
- **Rules:** PYR-BR-005, PYR-BR-007, PYR-BR-018, PYR-CALC-001
- **Acceptance criteria:**
  1. Given gross 5,000.00, pre-tax pension 250.00, tax 852.67, employee social insurance 267.50 and
     post-tax medical 75.00, when calculated, then net pay is 3,554.83.
  2. Given a post-tax deduction of 900.00 with only 500.00 available after higher-priority deductions
     and no arrears permission, when applied, then the deduction is capped at 500.00 and the shortfall
     raises PYR-E-027.
  3. Given a pre-tax deduction priority higher than the tax element, when configured, then the module
     rejects the configuration with PYR-E-028 because tax must calculate after pre-tax deductions.

#### PYR-FR-020 — Calculate net pay and employer cost

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall calculate net pay as gross pay less employee deductions, apply the
  configured negative-net policy when deductions exceed pay, and calculate employer cost as gross pay
  plus employer contributions, recording both at employee and run level.
- **Rules:** PYR-BR-020, PYR-CALC-013
- **Acceptance criteria:**
  1. Given gross 5,000.00, employee deductions 250.00 pension, 852.67 tax, 267.50 social insurance and
     75.00 medical, when calculated, then net pay is 3,554.83 and employer cost is 5,837.45 with
     employer social insurance of 687.45 and employer pension of 150.00.
  2. Given gross 1,000.00 and deductions totalling 1,200.00 with policy `REJECT`, when calculated,
     then the employee is blocked with PYR-E-029 and the run cannot be approved.
  3. Given the same figures with policy `CARRY_FORWARD`, when calculated, then net pay is 0.00 and
     200.00 is carried as an employee arrears balance for recovery in the next period.

### 3.6 Income Tax and Social Insurance

#### PYR-FR-021 — Withhold income tax from effective-dated tables

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Specialist
- **Statement:** The module shall calculate income tax from the approved tax table selected by
  jurisdiction, tax year, pay frequency, filing status and effective date, applying the standard
  allowance, progressive bands, non-refundable credits and the table's rounding rule.
- **Rules:** PYR-BR-022, PYR-CALC-003
- **Acceptance criteria:**
  1. Given monthly taxable pay of 4,750.00 for tax year 2026/27 in England and Wales with a standard
     allowance of 1,047.50, a 20% band on the first 3,141.67 above the allowance and a 40% band above
     that, when calculated, then tax is 852.67 (20% of 3,141.67 = 628.334, plus 40% of 560.83 =
     224.332, total 852.666 rounded once).
  2. Given the same employee with taxable pay below the standard allowance, when calculated, then tax
     is 0.00 and no negative tax is produced.
  3. Given a period whose effective date falls after a table's `effective_to`, when calculated, then
     the module blocks with PYR-E-011 rather than using a stale table.

#### PYR-FR-022 — Apply supplemental wage rules

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Specialist
- **Statement:** The module shall withhold tax on supplemental payments using the method configured for
  the jurisdiction and the employee's tax profile (flat rate, aggregate with regular pay, or regular
  rate), record the method used on the payslip line, and apply any configured threshold above which a
  higher flat rate applies.
- **Rules:** PYR-BR-024, PYR-CALC-005
- **Acceptance criteria:**
  1. Given a bonus of 2,000.00 on a supplemental element with method `FLAT_RATE` and a configured
     rate of 22%, when calculated, then withholding is 440.00 and the payslip line records the method.
  2. Given the same bonus with method `AGGREGATE`, when calculated, then the bonus is added to regular
     taxable pay and tax is recalculated on the aggregate for the period.
  3. Given cumulative supplemental payments in the tax year exceeding the configured high-rate
     threshold of 1,000,000.00, when the next supplemental payment is calculated, then the portion
     above the threshold is withheld at the configured higher rate.

#### PYR-FR-023 — Reconcile tax year to date

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Specialist
- **Statement:** The module shall recalculate cumulative tax liability at each period for cumulative
  methods, compare it with tax already withheld in the tax year, and adjust the current period
  withholding by the difference, recording the adjustment as a separate payslip line.
- **Rules:** PYR-BR-023, PYR-CALC-004
- **Acceptance criteria:**
  1. Given year-to-date taxable pay including period 12 of 57,000.00, tax already withheld in periods
     1-11 of 9,379.37 and a recalculated annual liability of 10,232.00, when period 12 is calculated,
     then period 12 tax is 852.63 and year-to-date tax equals 10,232.00 (0.04 less than twelve equal
     installments of 852.67).
  2. Given a mid-year tax table change effective from a period already processed, when the next period
     is calculated, then the cumulative recalculation applies the new table from its effective date
     and produces the correct adjustment without editing prior committed runs.
  3. Given a tax profile change effective after a committed run, when the next run calculates, then
     the change applies prospectively and the prior payslip is unchanged.

#### PYR-FR-024 — Calculate social insurance with floor and cap

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Specialist
- **Statement:** The module shall calculate employee and employer social insurance from the approved
  scheme using the scheme's base basis, floor, cap, category overrides and rounding, and shall record
  the employee and employer amounts separately.
- **Rules:** PYR-BR-025, PYR-BR-026, PYR-CALC-006
- **Acceptance criteria:**
  1. Given monthly gross 5,000.00 in scheme `GB-NI-2026` with employee rate 8% from 1,048.00 to
     4,189.00 and 2% above, when calculated, then employee contribution is 267.50 (251.28 plus 16.22).
  2. Given monthly gross 6,500.00 in the same scheme, when calculated, then employee contribution is
     297.50 (251.28 plus 46.22) and the amount above the cap is charged at 2% only.
  3. Given a scheme with a cap of 30,000.00 and earnings of 40,000.00 in a monthly period, when
     calculated, then the contribution base is 30,000.00 and no contribution is calculated on the
     excess.

### 3.7 Overtime, Premiums and Proration

#### PYR-FR-025 — Calculate overtime and premium pay

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate overtime and premium pay from approved hours and the
  element's multiplier, applying daily and weekly thresholds, shift, weekend and holiday
  differentials configured for the jurisdiction and pay group.
- **Rules:** PYR-BR-028, PYR-CALC-008
- **Acceptance criteria:**
  1. Given a weekly period with 38.0 standard hours at 24.00 per hour, 6.0 overtime hours at 1.5
     times and 20.0 shift hours at a differential of 2.00, when calculated, then basic pay is 912.00,
     overtime is 216.00, shift premium is 40.00 and gross pay is 1,168.00.
  2. Given a jurisdiction with a weekly threshold of 40.0 hours, when 42.0 hours are worked, then only
     2.0 hours attract the overtime multiplier and 40.0 are paid at the standard rate.
  3. Given overtime hours without approval, when calculated, then the overtime element is not applied
     and the employee is flagged with PYR-E-032.

#### PYR-FR-026 — Prorate part-period pay

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall prorate period amounts for hires, terminations, unpaid absence and
  part-period employment using the pay group's proration basis, and shall use the same basis for pay
  and for absence deductions within a run.
- **Rules:** PYR-BR-029, PYR-CALC-007
- **Acceptance criteria:**
  1. Given a monthly salary of 5,000.00, a 22-working-day month and a hire on the twelfth working day,
     when calculated on a working-day basis, then basic pay is 2,727.27 (5,000.00 × 12 ÷ 22).
  2. Given the same facts on a calendar-day basis with 16 of 30 days eligible, when calculated, then
     basic pay is 2,666.67 and the run records the basis used.
  3. Given 3 unpaid days in a 22-day month, when calculated on a working-day basis, then basic pay is
     4,318.18 (5,000.00 × 19 ÷ 22).

#### PYR-FR-027 — Process mid-period changes

- **Priority:** Must
- **Actors:** Payroll Specialist, HRS Liaison
- **Statement:** The module shall split a pay period at the effective date of a hire, termination,
  pay-rate change or cost-center change, calculate each segment with its own effective-dated data, and
  present the segments as separate lines on the payslip.
- **Rules:** PYR-BR-009, PYR-BR-029
- **Acceptance criteria:**
  1. Given a salary change from 4,800.00 to 5,100.00 effective 2026-06-16 in a 30-day month, when
     calculated, then June basic pay is 4,950.00 (15 days at 160.00 plus 15 days at 170.00) under the
     calendar-day basis.
  2. Given a termination effective 2026-06-14, when the June run calculates, then the employee is paid
     to 2026-06-14 only and the final-settlement process is triggered.
  3. Given a cost-center change effective mid-period, when the run commits, then the expense is
     allocated between both cost centers in proportion to the segments and the total equals gross pay.

### 3.8 Retroactive Pay, Arrears and Corrections

#### PYR-FR-028 — Calculate retroactive pay differences

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Approver
- **Statement:** The module shall calculate a retroactive difference for each affected past period as
  the corrected entitlement less the amount actually paid, with quantity, old rate, new rate, origin
  period, reason and evidence, and shall require approval above the configured threshold.
- **Rules:** PYR-BR-030, PYR-CALC-009
- **Acceptance criteria:**
  1. Given a salary increase from 5,000.00 to 5,200.00 effective 2026-04-01 processed in June, when
     the retro adjustment is calculated, then the April and May differences are 200.00 each and the
     total retro amount is 400.00.
  2. Given a retro adjustment of 5,000.00 above a threshold of 2,000.00, when submitted without
     approval, then it remains `Draft` and is not applied to any run.
  3. Given a retro adjustment already applied in a committed run, when it is selected for another run,
     then the module rejects the application with PYR-E-033.

#### PYR-FR-029 — Apply retroactive tax and year-to-date treatment

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Specialist
- **Statement:** The module shall apply the configured retro tax method (current-period taxation or
  prior-period adjustment), correct year-to-date balances exactly once, and record the method and the
  resulting tax difference on the payslip.
- **Rules:** PYR-BR-031, PYR-CALC-009
- **Acceptance criteria:**
  1. Given retro pay of 400.00 taxed in the current period at a marginal rate of 40% with a 5%
     pre-tax pension, when calculated, then pension is 20.00, taxable retro pay is 380.00, tax is
     152.00 and net retro pay is 228.00.
  2. Given the same retro with method `PRIOR_PERIOD_ADJUSTMENT`, when applied, then the April and May
     periods are recalculated in a correction run, the year-to-date tax is corrected, and the current
     period shows the adjustment line.
  3. Given a retro adjustment that would reopen a closed tax year without the configured prior-year
     procedure, when applied, then the module rejects it with PYR-E-034.

#### PYR-FR-030 — Process correction and reversal runs

- **Priority:** Must
- **Actors:** Payroll Manager, Payroll Approver
- **Statement:** The module shall correct a committed or paid run either by an adjustment run
  (difference only) or by a reversal run that negates the original amounts and postings and is
  followed by a recalculated run, and shall never edit the original run.
- **Rules:** PYR-BR-039
- **Acceptance criteria:**
  1. Given a committed run with an overstated bonus of 500.00, when an adjustment run is committed,
     then the adjustment recovers 500.00 gross plus the associated tax and the original run is
     unchanged.
  2. Given a run reversed after payment, when the reversal commits, then a reversal journal equal and
     opposite to the original is posted, year-to-date balances return to their prior values, and
     recovery instructions exist for the net pay already paid.
  3. Given a reversal without a reason or without an authorized approver, when attempted, then the
     module rejects it with PYR-E-035.

### 3.9 Leave Pay and Termination Settlement

#### PYR-FR-031 — Calculate paid leave and statutory absence pay

- **Priority:** Must
- **Actors:** Payroll Specialist, HRS Liaison
- **Statement:** The module shall pay approved paid leave at the employee's base rate, calculate
  statutory absence pay from the jurisdiction's parameterized scheme, and reduce pay for unpaid
  absence using the pay group's proration basis.
- **Rules:** PYR-BR-032, PYR-CALC-007
- **Acceptance criteria:**
  1. Given 2.0 approved paid leave days in a 22-working-day month with a monthly salary of 5,000.00,
     when calculated, then leave pay is 454.55 and total basic plus leave pay equals 5,000.00.
  2. Given 3.0 unpaid absence days in the same month, when calculated, then pay is reduced by 681.82
     and the reduction is shown as a separate line.
  3. Given statutory sick pay with a waiting period of 3 days and a maximum of 28 weeks, when an
     absence of 10 days is processed, then only 7 days are paid at the statutory rate.

#### PYR-FR-032 — Calculate leave payout and severance on termination

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate termination entitlements from parameterized jurisdiction
  rules: unused leave payout at the valuation rate, severance/gratuity/end-of-service benefit from
  service length and the defined wage base with any cap, and notice pay per the applicable rule.
- **Rules:** PYR-BR-033, PYR-CALC-010
- **Acceptance criteria:**
  1. Given 18.0 unused leave days valued at 400.00 per day on termination, when calculated, then the
     leave payout is 7,200.00.
  2. Given basic wage 12,000.00 per month, 30-day month basis, service of 6 years 3 months and a rule
     of 21 days per year for the first 5 years and 30 days per year thereafter, when calculated, then
     the entitlement is 142.5 days and the gratuity is 57,000.00.
  3. Given a scheme cap of 24 months' total remuneration of 18,000.00 per month, when the computed
     entitlement exceeds 432,000.00, then the payable amount is capped at 432,000.00 and the cap is
     shown on the settlement statement.

#### PYR-FR-033 — Produce the final settlement

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Approver
- **Statement:** The module shall assemble the final settlement for a terminating employee from final
  earnings, leave payout, severance, notice pay, outstanding loans, benefit arrears and other lawful
  deductions, apply protected-earnings limits, and produce a final payslip and settlement statement.
- **Rules:** PYR-BR-034, PYR-BR-036
- **Acceptance criteria:**
  1. Given gratuity 57,000.00, leave payout 7,200.00, notice pay 12,000.00 and an outstanding loan of
     3,000.00, when the final settlement is calculated, then the net settlement is 73,200.00 and the
     loan balance is 0.00.
  2. Given an outstanding loan of 90,000.00 and settlement earnings of 73,200.00 before loan recovery,
     when calculated, then garnishments are applied first under their protected-earnings floor, loan
     recovery is limited to what remains so that net settlement is never negative, and the residual
     loan is recorded as a receivable shown on the settlement statement.
  3. Given a termination without a termination date, when final settlement is attempted, then the
     module rejects it with PYR-E-036.

### 3.10 Loans, Garnishments and Benefits

#### PYR-FR-034 — Administer loans and advances

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Approver
- **Statement:** The module shall record a loan or advance with principal, disbursement date, interest
  rate, installment amount, number of installments and schedule, recover installments through payroll
  in element priority order, adjust the final installment so the balance clears exactly, and support
  early settlement and write-off.
- **Rules:** PYR-BR-035, PYR-CALC-011
- **Acceptance criteria:**
  1. Given a loan of 12,000.00 at 6% annual interest over 24 monthly installments, when the schedule
     is generated, then month 1 has interest 60.00, principal 471.85 and closing balance 11,528.15.
  2. Given the same loan, when the final installment is calculated, then it is 531.82 rather than
     531.85 so that the balance clears to 0.00.
  3. Given an active loan and a termination, when the final settlement is calculated, then the
     outstanding balance is recovered in the settlement subject to protected earnings and the loan
     status becomes `Settled` or the residual becomes a receivable.

#### PYR-FR-035 — Administer garnishments and protected earnings

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall record garnishment and support orders with issuing authority,
  reference, priority, amount basis, protected-earnings rule and remittance target, and shall
  calculate withholding so that protected earnings are never breached and competing orders are
  satisfied in priority order.
- **Rules:** PYR-BR-036, PYR-CALC-012
- **Acceptance criteria:**
  1. Given weekly disposable earnings of 900.00, a 25% limit and a floor of 30 times the minimum
     hourly wage of 7.25, when calculated, then the maximum withholding is 225.00.
  2. Given weekly disposable earnings of 250.00, when calculated, then withholding is 32.50 because
     the protected floor of 217.50 leaves only that amount available.
  3. Given two active orders with priorities 1 and 2, when the available headroom is insufficient for
     both, then the lower-priority order is reduced or suspended and the shortfall is recorded.

#### PYR-FR-036 — Administer benefit deductions

- **Priority:** Must
- **Actors:** Payroll Specialist, HRS Liaison
- **Statement:** The module shall generate employee and employer benefit contributions from active
  enrollments, apply pre-tax or post-tax treatment according to the plan and jurisdiction, recover
  arrears, and stop deductions from the effective end date.
- **Rules:** PYR-BR-037
- **Acceptance criteria:**
  1. Given an active enrollment with an employee contribution of 75.00 post-tax and an employer
     contribution of 150.00, when calculated, then the employee net pay is reduced by 75.00 and the
     employer cost includes 150.00.
  2. Given a pre-tax enrollment flagged ineligible for pre-tax treatment in the jurisdiction, when the
     run is validated, then the enrollment is rejected with PYR-E-041.
  3. Given an enrollment ending 2026-06-30 with arrears of 40.00, when July is calculated, then no new
     contribution is generated and the 40.00 arrears is recovered.

### 3.11 Payroll Run Lifecycle

#### PYR-FR-037 — Validate a payroll run

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall validate every included employee before calculation, producing
  blocking and advisory exceptions for missing pay data, missing tax profile, invalid bank details,
  missing approvals, negative net, unapproved pay changes and minimum-wage breaches, and shall block
  calculation on blocking exceptions.
- **Rules:** PYR-BR-038, PYR-BR-021
- **Acceptance criteria:**
  1. Given 100 included employees of whom 3 have no active tax profile, when validation runs, then the
     run reports 3 blocking exceptions, 97 employees ready, and calculation is unavailable until the
     exceptions are resolved or the employees are excluded.
  2. Given an employee whose hourly rate is below the applicable minimum wage, when validation runs,
     then an advisory exception is raised with PYR-E-049 and the run may proceed only if the configured
     policy allows it.
  3. Given an employee with a payment method `BANK_TRANSFER` and no bank account, when validation runs,
     then a blocking exception is raised with PYR-E-037.

#### PYR-FR-038 — Simulate a payroll run

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager, Finance Controller
- **Statement:** The module shall simulate a run without committing it, producing gross-to-net results,
  cost totals, liability totals and variance against the prior period, and shall leave no journal,
  payslip, liability or payment instruction behind.
- **Rules:** PYR-BR-038
- **Acceptance criteria:**
  1. Given a simulated run for June, when simulation completes, then a result set exists with gross
     5,000.00 and net 3,554.83, and no journal, payslip, liability or payment instruction exists.
  2. Given a prior period gross of 4,800.00 and a simulated gross of 5,000.00, when simulation
     completes, then the variance report shows +200.00 and +4.17%.
  3. Given a simulation that produces a blocking exception, when the actor reviews the result, then the
     exception is listed with the employee and the reason, and no financial record is created.

#### PYR-FR-039 — Calculate and review a payroll run

- **Priority:** Must
- **Actors:** Payroll Specialist, Payroll Manager
- **Statement:** The module shall calculate all included employees for one calculation version,
  produce per-employee and run totals, a payroll register, an exception list and a variance report, and
  shall allow recalculation before approval while retaining prior versions for comparison.
- **Rules:** PYR-BR-017, PYR-CALC-001
- **Acceptance criteria:**
  1. Given 100 employees with gross totalling 500,000.00, when the run is calculated, then the run
     total equals the sum of employee gross amounts to the minor unit and the register lists every
     employee.
  2. Given a calculated run, when an input is corrected and the run recalculated, then
     `calculation_version` becomes 2, version 1 remains available for comparison, and the register
     reflects version 2.
  3. Given a calculated run with one employee in error, when the Payroll Manager reviews, then the
     employee can be excluded with a reason and the totals recalculate without that employee.

#### PYR-FR-040 — Approve and commit a payroll run

- **Priority:** Must
- **Actors:** Payroll Approver, Payroll Manager
- **Statement:** The module shall require independent approval of a calculated run and shall commit it
  only when the period is open, the journal is accepted by the ledger, and every blocking exception is
  cleared, committing all employees as one unit or none.
- **Rules:** PYR-BR-038, PYR-BR-047
- **Acceptance criteria:**
  1. Given an approved run for an open period with an accepted journal, when commit completes, then the
     run is `Committed`, payslips are `Issued`, liabilities exist for every deduction, and the payment
     instruction is `Proposed`.
  2. Given a commit where the ledger rejects the journal because the period is closed, when commit is
     attempted, then no employee is committed, the run remains `Approved`, and PYR-E-031 is recorded
     with the ledger error.
  3. Given an approver who is also the actor who calculated the run in a jurisdiction requiring
     segregation, when approval is attempted, then it is rejected with PYR-E-038.

#### PYR-FR-041 — Close and lock a payroll period

- **Priority:** Must
- **Actors:** Payroll Manager, Finance Controller
- **Statement:** The module shall close a payroll period only when every run is `Closed` or
  `Reversed`, liabilities are remitted or scheduled, and the reconciliation is signed off, and shall
  prevent new inputs, runs and postings for the closed period.
- **Rules:** PYR-BR-040
- **Acceptance criteria:**
  1. Given a paid run, a signed-off reconciliation and remittances scheduled, when the period is
     closed, then its status is `Closed` and any new input for it is rejected with PYR-E-039.
  2. Given an open liability of 852.67 with no remittance, when close is attempted, then it is
     rejected with PYR-E-040 and the period remains `Paid`.
  3. Given a closed period, when an authorized user reopens it with a reason, then the reopening is
     recorded in the audit trail and the period returns to `Open` for adjustment only.

### 3.12 Payments

#### PYR-FR-042 — Generate payment instructions and splits

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall generate one payment instruction per employee per run from the
  committed net pay, applying the payment method and split rules, snapshotting the payee details, and
  shall not generate an instruction for zero or negative net pay; a post-dated cheque instruction
  carries its instrument date and is released to the cheque process rather than the immediate bank
  file.
- **Rules:** PYR-BR-013, PYR-BR-041
- **Acceptance criteria:**
  1. Given a committed run with net pay of 3,554.83 and a single bank account, when instructions are
     generated, then one instruction exists for 3,554.83 with status `Proposed`.
  2. Given a split of 1,200.00 fixed and the remainder, when instructions are generated, then two
     split lines exist totalling 3,554.83 and the payee snapshot records both accounts.
  3. Given an employee with net pay of 0.00, when instructions are generated, then no payment
     instruction is created and the reason is recorded on the run employee.
  4. Given a payment method `POST_DATED_CHEQUE` with an instrument date 30 days after the pay date,
     when instructions are generated, then the instruction records the future cheque date and is
     excluded from the immediate bank file.

#### PYR-FR-043 — Produce bank files with control totals

- **Priority:** Must
- **Actors:** Payroll Specialist, Treasury/Bank Liaison
- **Statement:** The module shall generate a bank file for a released set of approved payment
  instructions, compute record count and total amount independently of the detail, store the hash and
  totals, and require release by an actor other than the generator.
- **Rules:** PYR-BR-042
- **Acceptance criteria:**
  1. Given 25 approved instructions totalling 88,871.25, when the file is generated, then the file
     records 25 records and a control total of 88,871.25, and both equal the instruction set.
  2. Given a file whose detail total differs from the recomputed control total, when release is
     attempted, then it is rejected with PYR-E-042 and no file is transmitted.
  3. Given a file generated by one actor, when the same actor attempts release, then it is rejected
     with PYR-E-043.

#### PYR-FR-044 — Record payment results, returns and reissues

- **Priority:** Must
- **Actors:** Treasury/Bank Liaison, Payroll Specialist
- **Statement:** The module shall record bank settlement, rejection, partial settlement and return for
  each instruction, reinstate the liability for a returned payment, and create a reissue instruction
  only after approval.
- **Rules:** PYR-BR-043
- **Acceptance criteria:**
  1. Given a payment of 3,554.83 settled on 2026-06-25, when the result is recorded, then the
     instruction is `Settled`, the run becomes `Paid` when all instructions settle, and the payable is
     cleared.
  2. Given a returned payment of 3,554.83 with reason "account closed", when recorded, then the
     liability is reinstated, a recovery item exists, and no automatic repayment occurs.
  3. Given an approved reissue to a corrected account, when generated, then the new instruction
     references the returned instruction and the original remains `Returned`.

#### PYR-FR-045 — Handle stop payment, unclaimed pay and manual payments

- **Priority:** Should
- **Actors:** Payroll Specialist, Payroll Approver, Treasury/Bank Liaison
- **Statement:** The module shall support stop payment of a cheque, manual confirmation of cash or
  cheque payment, and movement of unpaid amounts to an unclaimed-pay liability after the configured
  period, with approval and evidence for each action.
- **Rules:** PYR-BR-043, PYR-BR-044
- **Acceptance criteria:**
  1. Given a cheque payment of 1,450.00 stopped before clearing, when the stop is approved, then the
     instruction is `Cancelled`, the liability remains outstanding and a reissue can be requested.
  2. Given an unclaimed amount of 1,450.00 outstanding for 180 days against a configured 90-day limit,
     when the aging process runs, then the amount moves to the unclaimed-pay liability and the
     employee record shows the claim reference.
  3. Given a manual cash payment without approval, when recorded as settled, then the module rejects
     it with PYR-E-044.

#### PYR-FR-046 — Remit withheld amounts

- **Priority:** Must
- **Actors:** Payroll Specialist, Finance Controller
- **Statement:** The module shall track each withheld liability (income tax, employee and employer
  social insurance, benefit contributions, garnishments, loan recovery) to its remittance due date,
  record remittance and reference, and report overdue liabilities.
- **Rules:** PYR-BR-045
- **Acceptance criteria:**
  1. Given income tax withheld of 852.67 with a due date of 2026-07-22, when remitted on 2026-07-20,
     then the liability is cleared and the remittance reference is stored.
  2. Given a liability due 2026-07-22 and not remitted by 2026-07-23, when the exception report runs,
     then the liability appears as overdue with days overdue and responsible role.
  3. Given a remittance of 900.00 against a liability of 852.67, when recorded, then the overpayment
     is held as a credit and reported, not netted silently against another liability.

### 3.13 Payslips, Statutory Reporting and Year-End

#### PYR-FR-047 — Issue payslips

- **Priority:** Must
- **Actors:** Payroll Specialist, Employee
- **Statement:** The module shall issue a payslip for every committed run employee by the configured
  lead time before the pay date, showing earnings, pre-tax and post-tax deductions, employer
  contributions, net pay, year-to-date figures and leave balances where applicable, and shall retain
  superseded versions.
- **Rules:** PYR-BR-045
- **Acceptance criteria:**
  1. Given a run committed on 2026-06-20 with a pay date of 2026-06-25 and a lead time of 2 days,
     when the run commits, then payslips are issued no later than 2026-06-23.
  2. Given a payslip for gross 5,000.00, deductions 1,445.17 and net 3,554.83, when issued, then the
     payslip shows the three components, employer contributions of 837.45 and year-to-date totals.
  3. Given a payslip superseded by a correction, when the employee views the current statement, then
     the superseded version is identifiable and remains retained.

#### PYR-FR-048 — Produce statutory reports and filing extracts

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Manager
- **Statement:** The module shall produce jurisdiction statutory reports (tax summary, social-insurance
  contributions, new hires, terminations, levy returns) from committed data for the required period,
  with due dates, filing reference and correction filings linked to the original.
- **Rules:** PYR-BR-046
- **Acceptance criteria:**
  1. Given a closed June period with tax withheld of 852.67 and social insurance of 954.95, when the
     monthly statutory report is produced, then its totals equal the sum of committed employee amounts
     for those liabilities and the headcount matches the run.
  2. Given a filed report later found to understate tax by 120.00, when a correction filing is
     produced, then it references the original report and reports the 120.00 difference, and the
     original remains `Filed`.
  3. Given a report produced for a period containing a reversed run, when totals are calculated, then
     the reversed run is excluded and the reversal is shown as a separate reconciling line.

#### PYR-FR-049 — Produce year-end statements

- **Priority:** Must
- **Actors:** Tax Accountant, Payroll Manager
- **Statement:** The module shall produce year-end tax and earnings statements per employee from
  year-to-date balances after the final period of the tax year, reconcile the total to the statutory
  returns, and support corrected statements.
- **Rules:** PYR-BR-046
- **Acceptance criteria:**
  1. Given a tax year with year-to-date gross of 60,000.00, tax of 10,232.00 and employee social
     insurance of 3,210.00, when the year-end statement is produced, then each figure equals the
     year-to-date balance and the statement total equals the annual return total.
  2. Given a late retro adjustment after year-end processing but before filing, when the statement is
     regenerated, then the corrected values appear and a correction statement is issued.
  3. Given an employee terminated mid-year, when year-end statements are produced, then the employee
     receives a statement covering the paid periods only.

### 3.14 Accounting, Reconciliation and Multi-Country

#### PYR-FR-050 — Allocate payroll cost to dimensions

- **Priority:** Must
- **Actors:** Payroll Specialist, Finance Controller
- **Statement:** The module shall allocate each employee's payroll cost to cost centers, projects and
  other configured dimensions using the employee's allocation, rounding each allocated amount to the
  currency minor unit and assigning the residual so that allocated amounts equal the posted total.
- **Rules:** PYR-BR-048, PYR-CALC-014
- **Acceptance criteria:**
  1. Given gross pay of 5,000.00 split 60% and 40%, when allocated, then the amounts are 3,000.00 and
     2,000.00 and the total equals 5,000.00.
  2. Given gross pay of 1,000.01 split in three equal parts, when allocated, then two parts are 333.34
     and one is 333.33, and the total equals 1,000.01.
  3. Given an employee with no cost center, when the run is validated, then a blocking exception is
     raised with PYR-E-045.

#### PYR-FR-051 — Post payroll journals to the ledger

- **Priority:** Must
- **Actors:** Payroll Specialist
- **Statement:** The module shall post one balanced journal per committed run for gross expense,
  employer contributions, employee deductions, statutory liabilities, net payable and rounding, plus
  separate journals for payment, remittance, accrual, reversal and foreign-exchange differences, using
  the contract in §7.6.
- **Rules:** PYR-BR-047, PYR-CALC-015
- **Acceptance criteria:**
  1. Given a committed run with gross 5,000.00, employer contributions 837.45 and net 3,554.83, when
     the journal is posted, then debits total 5,837.45, credits total 5,837.45 and the ledger returns a
     journal ID.
  2. Given a ledger rejection for an invalid account purpose, when the posting is attempted, then the
     run remains `Approved`, the rejection is recorded on `PayrollPosting`, and no partial journal
     exists.
  3. Given a replayed posting request with the same `source_event_id`, when the ledger receives it,
     then the original journal is returned and no second journal is posted.

#### PYR-FR-052 — Reconcile payroll to the ledger

- **Priority:** Must
- **Actors:** Finance Controller, Payroll Manager
- **Statement:** The module shall reconcile, per run and per period, gross-to-net totals, liability
  movements, payment totals and ledger postings, with a stated tolerance, and shall record breaks,
  owners and resolutions before sign-off.
- **Rules:** PYR-BR-050, PYR-CALC-015
- **Acceptance criteria:**
  1. Given a run with gross 5,000.00, deductions 1,445.17, net 3,554.83, employer contributions 837.45
     and posted debits of 5,837.45, when reconciliation runs, then the difference is 0.00 and the
     reconciliation can be signed off by a second actor.
  2. Given a ledger balance that differs from the payroll liability by 0.01 beyond tolerance, when
     reconciliation runs, then it is `InProgress` with a break item and cannot be signed off.
  3. Given a bank file whose control total differs from the sum of settled and outstanding
     instructions, when bank reconciliation runs, then the difference is reported with the affected
     instructions.

#### PYR-FR-053 — Run multi-country and multi-currency payroll

- **Priority:** Should
- **Actors:** Payroll Manager, Tax Accountant, Finance Controller
- **Statement:** The module shall operate multiple jurisdictions and currencies within one legal entity
  or across legal entities, apply each pay group's rule set and payment currency, convert to the
  ledger's functional currency at the stated rate, and report in both currencies.
- **Rules:** PYR-BR-049
- **Acceptance criteria:**
  1. Given two pay groups in `GBP` and `EUR` under one legal entity with functional currency `GBP`,
     when both runs commit, then each posts in its transaction currency with functional amounts
     converted at the commit rate and the ledger balances.
  2. Given a net payable of 3,554.83 `EUR` committed at a rate of 0.8500 to `GBP`, when the journal is
     posted, then the payable is 3,021.61 `GBP`; when paid at 0.8420, then the settlement is
     2,993.17 `GBP` and the 28.44 difference is a realized gain.
  3. Given a pay group whose currency has no approved rate for the commit date, when commit is
     attempted, then it is rejected with PYR-E-046 and the run remains `Approved`.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are normative statements with a scope, an enforcement point and the error raised when violated.
Rules marked *(policy)* are configurable business policy; the default is stated.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PYR-BR-001 | A pay group has exactly one legal entity, jurisdiction, payment currency, pay frequency and proration basis. | Pay groups | Configuration | PYR-E-002 |
| PYR-BR-002 | Calendar periods are contiguous, non-overlapping, and a period has at most one regular run. | Calendars, runs | Generation, run creation | PYR-E-003, PYR-E-047 |
| PYR-BR-003 | The pay date is derived from the period end plus the configured offset and adjusted to a banking day per the configured direction. | Calendars | Generation | PYR-E-004 |
| PYR-BR-004 | The input cut-off precedes the pay date by at least the configured processing days. | Calendars | Generation | PYR-E-005 |
| PYR-BR-005 | Element priority is unique within a pay group; earnings calculate in ascending priority, then deductions apply in ascending priority. | Elements, calculation | Configuration, calculation | PYR-E-006 |
| PYR-BR-006 | Element definitions are effective-dated and versioned; a committed payslip keeps the version used. | Elements | Calculation, commit | PYR-E-008 |
| PYR-BR-007 | A deduction may not reduce net pay below zero unless the element permits a negative result or the negative-net policy says otherwise. | Calculation | Calculation | PYR-E-027 |
| PYR-BR-008 | Employer contributions never reduce employee net pay and are always additional employer cost. | Calculation | Calculation | PYR-E-007 |
| PYR-BR-009 | Pay data changes are effective-dated; a committed period is never rewritten by a later change. | Pay data | Change, calculation | PYR-E-035 |
| PYR-BR-010 | A base-pay change above the configured percentage threshold requires independent approval. | Pay data | Change | PYR-E-019 |
| PYR-BR-011 | A change to payment bank details requires independent approval and cannot be used for the first configured number of days. | Pay data, payments | Change, payment | PYR-E-020, PYR-E-021 |
| PYR-BR-012 | A manual employee import is row-validated, duplicate-checked, and authoritative only while the HRS feed is disabled. | Employee data | Import | PYR-E-012, PYR-E-013 |
| PYR-BR-013 | Payment splits consist of fixed amounts and at most one remainder line; the total equals net pay. | Payments | Payment generation | PYR-E-022 |
| PYR-BR-014 | Inputs received after the cut-off are rejected or queued as arrears for the next period; they are never back-dated into a closed input period. | Inputs | Capture | PYR-E-039 |
| PYR-BR-015 | An input is unique by employee, element, period and source reference. | Inputs | Capture, import | PYR-E-017 |
| PYR-BR-016 | A negative or zero-value input requires a reason and approval. | Inputs | Capture | PYR-E-023 |
| PYR-BR-017 | Gross-to-net follows the fixed calculation order of PYR-CALC-001 and may not be reordered by configuration. | Calculation | Calculation | PYR-E-028 |
| PYR-BR-018 | Pre-tax treatment applies only where the element is flagged pre-tax and the jurisdiction permits it; the treatment used is shown on the payslip. | Calculation | Calculation | PYR-E-041 |
| PYR-BR-019 | Taxable and contributory bases are never negative; excess pre-tax deductions carry forward or are refunded per policy. | Calculation | Calculation | PYR-E-025 |
| PYR-BR-020 | Negative net pay is never paid; it is handled by the configured policy: reject the employee, carry forward the shortfall, or reduce voluntary deductions. | Calculation | Calculation, commit | PYR-E-029 |
| PYR-BR-021 | The minimum-wage check is advisory and blocks commit only where the jurisdiction policy sets it to blocking. | Calculation | Validation, commit | PYR-E-049 |
| PYR-BR-022 | The tax table is selected by jurisdiction, tax year, pay frequency, filing status and effective date at the period end; a missing table blocks calculation. | Tax | Calculation | PYR-E-011 |
| PYR-BR-023 | Under a cumulative method, tax is recalculated on year-to-date pay each period and the difference is applied in the current period. | Tax | Calculation | PYR-E-011 |
| PYR-BR-024 | Supplemental payments use the method configured for the jurisdiction and tax profile; the method is recorded on the payslip line. | Tax | Calculation | PYR-E-011 |
| PYR-BR-025 | Social insurance is calculated on the scheme's base basis after applying its floor and cap for the scheme period. | Social insurance | Calculation | PYR-E-011 |
| PYR-BR-026 | A scheme category overrides the scheme's standard rates and limits for that employee. | Social insurance | Calculation | PYR-E-011 |
| PYR-BR-027 | Tax and social-insurance parameter sets are approved, effective-dated, and immutable once used by a committed run. | Parameters | Approval, commit | PYR-E-011 |
| PYR-BR-028 | Overtime applies only to eligible elements, from approved hours, above the configured daily or weekly thresholds. | Overtime | Calculation | PYR-E-032 |
| PYR-BR-029 | One proration basis applies per run; a mid-period change splits the period at its effective date. | Proration | Calculation | PYR-E-004 |
| PYR-BR-030 | Retro pay equals the difference between corrected and paid entitlement per origin period; a closed tax year requires the prior-year procedure. | Retro | Calculation, application | PYR-E-034 |
| PYR-BR-031 | Retro tax treatment is configured and year-to-date balances are corrected exactly once. | Retro, tax | Application | PYR-E-033 |
| PYR-BR-032 | Paid leave is paid at the employee's base rate; unpaid absence reduces pay on the run's proration basis. | Leave | Calculation | PYR-E-016 |
| PYR-BR-033 | Severance, gratuity and end-of-service benefits follow the jurisdiction parameter set, use the defined wage base and service length, and respect any cap. | Termination | Calculation | PYR-E-036 |
| PYR-BR-034 | Final settlement clears loans and advances before payment, subject to protected earnings; any residual becomes a receivable. | Termination | Settlement | PYR-E-036 |
| PYR-BR-035 | A loan's final installment is adjusted so the balance clears exactly; interest follows the approved schedule. | Loans | Calculation | PYR-E-026 |
| PYR-BR-036 | Garnishments are withheld in priority order and never breach protected earnings. | Garnishments | Calculation | PYR-E-035 |
| PYR-BR-037 | Benefit contributions follow the enrollment's effective dates, pre-tax eligibility and arrears balance. | Benefits | Calculation | PYR-E-041 |
| PYR-BR-038 | Commit requires independent approval, an open posting period, an accepted journal and no blocking exception; it applies to all included employees or none. | Runs | Commit | PYR-E-030, PYR-E-031 |
| PYR-BR-039 | A reversal requires authority and a reason, negates year-to-date balances, and is followed by a new run; the original is never edited. | Runs | Reversal | PYR-E-035 |
| PYR-BR-040 | Period close requires every run Closed or Reversed, liabilities remitted or scheduled, and a signed-off reconciliation. | Periods | Close | PYR-E-039, PYR-E-040 |
| PYR-BR-041 | Payment is made only to a verified or explicitly approved bank account, and never to an account in its waiting period. | Payments | Payment generation | PYR-E-021, PYR-E-037 |
| PYR-BR-042 | A bank file's control totals are recomputed independently before release, and the releaser is not the generator. | Payments | File release | PYR-E-042, PYR-E-043 |
| PYR-BR-043 | A returned or rejected payment reinstates the liability; a reissue requires approval and references the original. | Payments | Result handling | PYR-E-044 |
| PYR-BR-044 | Unpaid amounts move to an unclaimed-pay liability after the configured period and remain claimable. | Payments | Aging | PYR-E-044 |
| PYR-BR-045 | Payslips are issued from committed data by the configured lead time; statutory reports and year-end statements use committed data only. | Reporting | Issue, filing | PYR-E-048 |
| PYR-BR-046 | Statutory report and year-end statement totals equal the corresponding year-to-date balances for their population. | Reporting | Filing | PYR-E-048 |
| PYR-BR-047 | Every commit, payment, remittance, accrual and reversal produces a balanced journal with a unique source event. | Accounting | Posting | PYR-E-031 |
| PYR-BR-048 | Cost allocations sum to the posted expense; any rounding residual is assigned to the largest allocated line. | Accounting | Calculation | PYR-E-045 |
| PYR-BR-049 | Foreign-currency payroll retains the transaction currency and rate; functional amounts are rounded once per line and the residual follows the ledger rounding policy. | Accounting | Posting | PYR-E-046 |
| PYR-BR-050 | Payroll liability reconciliation has zero tolerance except documented rounding, and a break blocks sign-off. | Accounting | Reconciliation | PYR-E-040 |

### 4.2 Calculation Rules

Every calculation states its inputs, formula, rounding point and mode, sign convention, worked
example and edge cases. Amounts are decimal strings. Examples state currency and effective date.

**Conventions used by every calculation** *(shared definitions, locally restated)*:

- **Money:** `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are exact
  decimals, never binary floating point. The scale is the ISO 4217 minor-unit scale of the currency
  (GBP 2, USD 2, JPY 0, KWD 3). Internal calculation precision is at least 6 decimal places; final
  monetary results are rounded once to the target currency's minor units.
- **Rounding:** half-up (ties away from zero) unless a parameter set states a statutory alternative;
  the rounding point is named in each calculation and may be per line, per employee-period or per run.
- **Dates:** calendar dates are ISO 8601 `YYYY-MM-DD`; timestamps carry an offset. Period boundaries
  are inclusive of both start and end dates.
- **Rates:** a rate is quoted as 1 unit of `from_currency` = rate units of `to_currency`, with rate
  type and effective date. Inversion is rounded to 12 decimal places before use. Conversion rounds
  once at the target currency unless a statutory rule requires intermediate rounding.
- **Sign convention:** earnings and deductions are positive amounts; net payable is positive; a
  negative result is a recovery item and is never paid as a negative instruction.
- **Dimensions and account purposes:** dimension names and account purposes are the local values in
  §7.6.2; no external code list is required.

#### PYR-CALC-001 — Gross-to-net calculation order

- **Inputs:** approved inputs, employee pay data, element definitions, tax table, social-insurance
  scheme, benefit enrollments, loans, garnishments, proration factor, prior year-to-date.
- **Formula (fixed order):**
  1. `GROSS` = Σ earning element amounts (ascending priority), each rounded at its element rounding point.
  2. `PRE_TAX` = Σ pre-tax deduction amounts, capped at available pay.
  3. `TAXABLE` = `GROSS` − pre-tax deductions permitted for tax + taxable additions − exempt amounts.
  4. `TAX` = tax engine on `TAXABLE` (PYR-CALC-003/004/005).
  5. `EE_SI` = social insurance on the scheme base (PYR-CALC-006).
  6. `POST_TAX` = Σ post-tax deductions (ascending priority), including garnishments and loan
     installments under their own rules (PYR-CALC-011/012).
  7. `NET` = `GROSS` − `PRE_TAX` − `TAX` − `EE_SI` − `POST_TAX`, floored at zero.
  8. `EMPLOYER_COST` = `GROSS` + Σ employer contributions.
  9. Update balances and year-to-date.
- **Rounding:** each element at its own `rounding_point`; tax and social insurance at their table
  rounding points; `NET` rounded once to currency minor units at the end.
- **Sign convention:** earnings positive, deductions positive, `NET` positive payable to employee.
  Negative net is converted by policy, never posted as a negative payment.
- **Worked example (GBP, pay period June 2026, tax year 2026/27):** gross 5,000.00; pre-tax pension
  250.00; taxable 4,750.00; tax 852.67; employee social insurance 267.50; post-tax medical 75.00; net
  3,554.83; employer social insurance 687.45; employer pension 150.00; employer cost 5,837.45.
- **Edge cases:** pre-tax deductions exceed gross → taxable 0 and excess per policy;
  zero gross with an active loan → no deduction, loan arrears; employee excluded → no lines.

#### PYR-CALC-002 — Taxable and contributory base determination

- **Inputs:** gross lines with element flags, jurisdiction inclusions/exclusions, pre-tax deductions,
  scheme base basis.
- **Formula:** `TAXABLE = Σ(line.amount where line.taxable) − Σ(pre_tax where permitted)`;
  `CONTRIBUTORY = base_basis = GROSS ? GROSS : base_basis = AFTER_PRE_TAX ? GROSS − PRE_TAX :
  TAXABLE`, restricted to contributory elements.
- **Rounding:** bases kept at full internal precision; rounded to minor units only when a rate is
  applied.
- **Sign convention:** bases non-negative; a negative intermediate is set to zero and flagged.
- **Worked example:** gross 5,000.00 (all taxable and contributory); pre-tax pension 250.00; taxable
  4,750.00; contributory 5,000.00 because the scheme base is gross.
- **Edge cases:** non-taxable allowance 300.00 plus taxable 1,000.00 → taxable 1,000.00, gross 1,300.00;
  pre-tax deduction above gross → base 0.00, excess carried.

#### PYR-CALC-003 — Progressive income tax with bands, allowance and credits

- **Inputs:** taxable pay for the period, tax table (bands with per-period limits and rates, standard
  allowance, credits), rounding rule.
- **Formula:**
  `BASE = MAX(0, TAXABLE − standard_allowance)`;
  for each band in ascending order: `BAND_AMOUNT = MAX(0, MIN(BASE, band.upper) − band.lower)`;
  `TAX_EXACT = Σ(BAND_AMOUNT × band.rate) + Σ(band.fixed_amount where defined)`;
  `TAX = MAX(0, ROUND(TAX_EXACT − non_refundable_credits, 2))`.
- **Rounding:** per band at full precision, total rounded once per `rounding_point`
  (`PER_PERIOD_TOTAL` default), half-up unless the table states otherwise.
- **Sign convention:** tax is a positive deduction; credits reduce tax but never below zero unless
  refundable.
- **Worked example (GBP, England and Wales, 2026/27, monthly):** taxable 4,750.00; allowance
  1,047.50; base 3,702.50; band 1 (20% on the first 3,141.67 of base) = 628.334; band 2 (40% on the
  remaining 560.83) = 224.332; total 852.666 → **852.67**.
- **Edge cases:** base below allowance → 0.00; base above the top band → top rate applies to the
  excess; missing band → configuration error PYR-E-011; credit larger than tax → 0.00 unless
  refundable; per-period band limits are derived from annual limits by dividing by the periods per
  year and rounding to the currency minor unit, and the derived limits are stored in the table.

#### PYR-CALC-004 — Cumulative tax recalculation and true-up

- **Inputs:** year-to-date taxable pay including the current period, year-to-date tax already withheld,
  tax table for the current period.
- **Formula:** `LIABILITY_YTD = TAX_FUNCTION(TAXABLE_YTD)` using the table effective in the current
  period; `TAX_PERIOD = LIABILITY_YTD − TAX_WITHHELD_YTD`; if negative, the period tax is negative
  (refund) and is applied as a negative deduction.
- **Rounding:** liability rounded once at year-to-date level; period amount rounded to minor units.
- **Sign convention:** positive = withhold; negative = refund through payroll.
- **Worked example (GBP, 2026/27, monthly):** year-to-date taxable 57,000.00; annual liability
  10,232.00; tax withheld in periods 1–11 at 852.67 each = 9,379.37; period 12 tax = 852.63. Net pay in
  period 12 = 5,000.00 − 250.00 − 852.63 − 267.50 − 75.00 = **3,554.87**; total year net 42,658.00.
- **Edge cases:** first period has no history → liability equals period tax; a refund larger than the
  period's net pay is capped at net pay and the remainder carried to the next period.

#### PYR-CALC-005 — Supplemental wage withholding

- **Inputs:** supplemental amount, method (`FLAT_RATE`, `AGGREGATE`, `REGULAR_RATE`), flat rate,
  high-rate threshold and rate, year-to-date supplemental total, regular taxable pay.
- **Formula:**
  `FLAT_RATE`: `TAX = ROUND(AMOUNT × rate, 2)` for the portion at or below the threshold, plus
  `ROUND(portion_above × high_rate, 2)`;
  `AGGREGATE`: `TAX = TAX_FUNCTION(REGULAR_TAXABLE + AMOUNT) − TAX(REGULAR_TAXABLE)`;
  `REGULAR_RATE`: the supplemental amount enters the normal period calculation.
- **Rounding:** once at the supplemental total, half-up.
- **Sign convention:** positive withholding.
- **Worked example (USD, federal supplemental parameter set effective 2018-01-01):** bonus 2,000.00 at
  a flat rate of 22% → **440.00**; the same bonus with an aggregate method and regular taxable pay of
  4,750.00 produces the difference between tax on 6,750.00 and tax on 4,750.00.
- **Edge cases:** cumulative supplemental pay crossing the high-rate threshold in the period → split
  the amount at the threshold; negative supplemental (recovery) → reduce withholding at the same rate,
  never below zero tax for the period.

#### PYR-CALC-006 — Social insurance with floor and cap

- **Inputs:** contributory pay, scheme employee and employer floors, cap, cap period, employee and
  employer rates, category overrides, above-cap rate, rounding rule.
- **Formula:**
  `EE_BASE = MIN(MAX(CONTRIBUTORY, employee_floor), cap)` where a cap exists;
  `ER_BASE = MIN(MAX(CONTRIBUTORY, employer_floor), cap)`;
  `EE = ROUND(EE_BASE × employee_rate, 2) + ROUND(MAX(0, CONTRIBUTORY − cap) × above_cap_rate, 2)`;
  `ER = ROUND(ER_BASE × employer_rate, 2)`; contributions are zero when `CONTRIBUTORY < floor` unless
  the scheme defines a minimum contribution.
- **Rounding:** per component, half-up unless the scheme states otherwise.
- **Sign convention:** positive amounts; employee amount reduces net, employer amount increases cost.
- **Worked example A (GBP, scheme `GB-NI-2026` effective 2026-04-06, monthly):** contributory 5,000.00;
  employee floor 1,048.00; cap 4,189.00; 8% within, 2% above → 3,141.00 × 8% = 251.28; 811.00 × 2% =
  16.22; employee **267.50**; employer floor 417.00, employer rate 15% on (5,000.00 − 417.00) =
  **687.45**.
- **Worked example B (illustrative configured scheme, not a statutory rate set; jurisdiction
  `XX`, effective 2026-01-01):** floor 1,000.00, cap 30,000.00, employee 5%, employer 8%, monthly
  contributory 40,000.00 → base 30,000.00; employee **1,500.00**; employer **2,400.00**.
- **Edge cases:** earnings below floor → 0.00; no cap → full earnings contributory; annual cap with
  monthly payroll → cumulative year-to-date base tested before applying the cap; category exempt →
  0.00 both sides.

#### PYR-CALC-007 — Proration for part-period pay and absence

- **Inputs:** period amount, period start and end, employee start and end dates or absence dates,
  proration basis, working-day calendar.
- **Formula:**
  `WORKING_DAYS`: `AMOUNT × eligible_working_days ÷ period_working_days`;
  `CALENDAR_DAYS`: `AMOUNT × eligible_calendar_days ÷ period_calendar_days`;
  `FIXED_30_DAY`: `AMOUNT × eligible_days ÷ 30`;
  `ACTUAL_HOURS`: `AMOUNT × paid_hours ÷ standard_hours`.
- **Rounding:** once per prorated element, half-up to currency minor units.
- **Sign convention:** positive pay for eligible time; absence reduces pay by the same basis.
- **Worked example (GBP, June 2026, 22 working days, 30 calendar days, salary 5,000.00):** hire on the
  twelfth working day → working-day pay 5,000.00 × 12 ÷ 22 = **2,727.27**; calendar-day pay with 16 of
  30 days → **2,666.67**; 3 unpaid days → 5,000.00 × 19 ÷ 22 = **4,318.18**.
- **Edge cases:** hire on a non-working day → count from the next working day; period with 23 working
  days → denominator follows the calendar; leap February → 29 calendar days; termination mid-day →
  half day counted per the configured day fraction; absence spanning periods → split at period end.

#### PYR-CALC-008 — Overtime and premium pay

- **Inputs:** approved hours by category, hourly rate, multiplier, daily and weekly thresholds,
  premium type (multiplicative or additive differential), averaging period.
- **Formula:** `HOURLY_RATE = base_amount × 12 ÷ (52 × weekly_standard_hours)` for salaried employees,
  or the stated hourly rate for hourly employees;
  `OVERTIME = MAX(0, hours − threshold) × HOURLY_RATE × multiplier`;
  `SHIFT_PREMIUM = premium_hours × differential`;
  premium-only elements pay `hours × HOURLY_RATE × (multiplier − 1)` when the base hours are already paid.
- **Rounding:** per element line, half-up; hourly rate kept at 6 decimal places before multiplication.
- **Sign convention:** positive earnings.
- **Worked example (GBP, weekly period, 2026):** 38.0 standard hours at 24.00 = 912.00; 6.0 overtime
  hours at 1.5 × 24.00 = 216.00; 20.0 shift hours at 2.00 differential = 40.00; gross **1,168.00**.
- **Edge cases:** 42.0 hours against a 40.0 threshold → only 2.0 hours at the multiplier; holiday
  worked at 2.0 times; averaging over 4 weeks uses the average of weekly hours against the threshold;
  overtime on a day that is also a public holiday uses the higher of the applicable rules, never both.

#### PYR-CALC-009 — Retroactive pay difference

- **Inputs:** origin period(s), old and new rate, quantity (hours, days or periods), effective date,
  prior paid amount, tax method.
- **Formula:** for each origin period `p`:
  `ENTITLEMENT_p = new_rate × quantity_p` (prorated where the effective date falls mid-period);
  `DIFFERENCE_p = ENTITLEMENT_p − PAID_p`; `RETRO_TOTAL = Σ DIFFERENCE_p`.
- **Rounding:** per origin period and per element, half-up; the total is the sum of rounded
  differences.
- **Sign convention:** positive = underpayment to employee; negative = overpayment recovered.
- **Worked example (GBP, June 2026 run, increase effective 2026-04-01 from 5,000.00 to 5,200.00):**
  April difference 200.00, May difference 200.00, retro total **400.00**; pre-tax pension 5% = 20.00;
  taxable retro 380.00; tax at 40% = 152.00; net retro **228.00**.
- **Edge cases:** effective date mid-period → prorate the difference for the part period; retro across
  a tax-year boundary → apply the prior-year procedure; negative retro exceeding current pay → recover
  per the negative-net policy; retro for a reversed run → exclude the reversed amounts first.

#### PYR-CALC-010 — Leave payout and severance / gratuity / EOSB

- **Inputs:** unused leave days, leave valuation rate, service start and end dates, wage base, benefit
  formula parameters (days per year by service band), cap, daily-rate basis.
- **Formula:**
  `LEAVE_PAYOUT = leave_balance_days × daily_rate`;
  `DAILY_RATE = monthly_basic ÷ 30` for `FIXED_30_DAY`, or `monthly_basic × 12 ÷ 365` for
  `CALENDAR_365`;
  `SERVICE_YEARS = complete years + complete months ÷ 12`;
  `EOSB = Σ over bands (days_per_year_band × service_years_in_band) × daily_rate`;
  `PAYABLE = MIN(EOSB, cap_months × monthly_total_remuneration)` where a cap applies.
- **Rounding:** daily rate at 6 decimal places; final amounts half-up to minor units.
- **Sign convention:** positive termination earnings; deductions applied afterwards by PYR-CALC-001.
- **Worked example (AED, Dubai, Federal Decree-Law No. 33 of 2021 as configured, effective
  2022-02-02):** monthly basic 12,000.00, 30-day basis → daily 400.00. Service 6 years 3 months;
  first 5 years at 21 days = 105.0 days; remaining 1.25 years at 30 days = 37.5 days; total 142.5 days
  → gratuity **57,000.00**. Unused leave 18.0 days → **7,200.00**. Cap of 24 months' total
  remuneration of 18,000.00 = 432,000.00 is not binding.
- **Edge cases:** service below the qualifying period → leave payout only, no gratuity; unpaid
  absence excluded from service; cap binding → payable equals cap; death in service → configured
  beneficiary payment; leave balance negative → no payout and a recoverable amount per policy.

#### PYR-CALC-011 — Loan installment and interest

- **Inputs:** principal, annual nominal rate, number of installments, payment frequency, first
  installment date.
- **Formula:** monthly rate `i = annual_rate ÷ periods_per_year`;
  if `i = 0`: `INSTALLMENT = ROUND(principal ÷ n, 2)`;
  else `INSTALLMENT = ROUND(principal × i ÷ (1 − (1 + i)^−n), 2)`;
  per period: `INTEREST = ROUND(opening × i, 2)`; `PRINCIPAL = INSTALLMENT − INTEREST`;
  `CLOSING = opening − PRINCIPAL`; the final installment equals `opening + final interest` so the
  balance clears exactly.
- **Rounding:** interest and installment to minor units per period; final installment absorbs the
  residual.
- **Sign convention:** positive recovery reduces net pay; the loan receivable is an asset.
- **Worked example (GBP, 6% annual, 24 monthly installments, principal 12,000.00):** `i = 0.005`;
  installment **531.85**; month 1 opening 12,000.00, interest 60.00, principal 471.85, closing
  11,528.15; month 2 interest 57.64, principal 474.21; final installment **531.82** clears the balance.
- **Edge cases:** interest-free loan → equal principal installments; early settlement → interest to the
  settlement date only; installment larger than outstanding → cap at outstanding; missed installment →
  arrears balance and no interest capitalization unless configured.

#### PYR-CALC-012 — Garnishment and protected earnings

- **Inputs:** disposable earnings, order basis and amount or rate, protected-earnings rule, order
  priority, existing deductions, year-to-date withheld.
- **Formula:** `DISPOSABLE = NET before garnishment` (after statutory deductions and, where the rule
  requires, after protected voluntary deductions);
  `LIMIT = MIN(percent_limit × DISPOSABLE, DISPOSABLE − protected_floor)` for the lesser-of rule;
  `FLOOR = multiple_of_minimum_wage × minimum_hourly_wage × periods_per_year_scaling`;
  `WITHHOLD = MIN(order_amount_or_rate_derived, remaining headroom)`; orders applied in ascending
  priority; a later order receives only the remaining headroom.
- **Rounding:** per order, half-up; headroom tracked at minor units.
- **Sign convention:** positive withholding reduces net; never produces a negative net.
- **Worked example (USD, federal CCPA Title III as amended, effective 1970-07-01, weekly period;
  federal minimum wage 7.25 effective 2009-07-24):** disposable 900.00; 25% = 225.00; floor 30 × 7.25 =
  217.50, excess = 682.50; lesser = **225.00**. With disposable 250.00: 25% = 62.50; excess = 32.50;
  lesser = **32.50**, protected 217.50.
- **Worked example (USD, monthly):** disposable 3,800.00; floor 217.50 × 52 ÷ 12 = 942.50; 25% =
  950.00; support order at 30% = 1,140.00; creditor order 950.00; total 2,090.00 within the 2,857.50
  headroom; net after garnishment **1,710.00**.
- **Edge cases:** headroom zero → no withholding and order remains active; order total reached
  mid-period → withhold only the remainder; support and creditor orders compete → priority and the
  applicable support limit; termination → final settlement subject to the same floor.

#### PYR-CALC-013 — Net pay, negative net and rounding residual

- **Inputs:** gross, pre-tax deductions, tax, employee social insurance, post-tax deductions, policy.
- **Formula:** `NET_EXACT = GROSS − PRE_TAX − TAX − EE_SI − POST_TAX`;
  `NET = MAX(0, ROUND(NET_EXACT, 2))` for payment;
  shortfall = `MAX(0, −NET_EXACT)`, handled by policy `REJECT`, `CARRY_FORWARD` or
  `REDUCE_VOLUNTARY`.
- **Rounding:** each component is already rounded; net is rounded once at the end; the run total is the
  sum of employee net amounts, never a separately rounded total.
- **Sign convention:** net payable positive; a negative result is a recovery item, not a payment.
- **Worked example (GBP):** 5,000.00 − 250.00 − 852.67 − 267.50 − 75.00 = **3,554.83**; with a
  deduction of 1,200.00 on gross 1,000.00, net exact = −200.00 → under `CARRY_FORWARD` net payable
  0.00 and 200.00 carried.
- **Edge cases:** zero net → no payment instruction, payslip issued with zero net; net below the
  protected floor → blocked; rounding difference between sum of lines and net → adjusted on the
  employee's last line and disclosed; multi-currency → residual to the rounding account only.

#### PYR-CALC-014 — Cost allocation

- **Inputs:** cost amount (gross or employer cost per allocation rule), allocation percentages or
  fixed shares, dimensions, rounding rule.
- **Formula:** `ALLOC_i = ROUND(cost × percent_i ÷ 100, 2)`;
  `RESIDUAL = cost − Σ ALLOC_i`; assign `RESIDUAL` to the line with the largest `ALLOC_i` (ties: the
  lowest dimension sequence), so `Σ ALLOC_i = cost`.
- **Rounding:** per line, half-up; residual explicitly assigned.
- **Sign convention:** positive expense; a negative cost (recovery) allocates with the same rule and
  the residual sign follows the cost.
- **Worked example:** cost 5,000.00 at 60% and 40% → 3,000.00 and 2,000.00, residual 0.00. Cost
  1,000.01 split in three equal parts rounds to 333.34, 333.34 and 333.34 (total 1,000.02); the −0.01
  residual is assigned to the first line, giving 333.33, 333.34 and 333.34, which totals 1,000.01.
- **Edge cases:** percentages with four decimals → allowed, sum must be 100.0000; cost center missing
  → blocking exception; multiple cost bases (gross vs employer cost) → each allocated with its own
  residual; zero cost → no lines.

#### PYR-CALC-015 — Payroll reconciliation identities

- **Inputs:** run employee results, run totals, postings, payments, liabilities, year-to-date balances.
- **Formula:**
  `GROSS = Σ employee gross`; `DEDUCTIONS = Σ employee deductions`; `NET = GROSS − DEDUCTIONS`;
  `EMPLOYER_COST = GROSS + Σ employer contributions`;
  `LIABILITY_CLOSING = LIABILITY_OPENING + WITHHELD − REMITTED ± ADJUSTMENTS`;
  `GL_EXPENSE = Σ debit lines to expense purposes`; `GL_LIABILITIES = Σ credit lines to liability
  purposes`; `DIFFERENCE = GL_EXPENSE − (EMPLOYER_COST + adjustments)`.
- **Rounding:** all comparisons at currency minor units; tolerance 0.00 except a documented rounding
  line.
- **Sign convention:** liabilities credit-positive; payments debit liabilities.
- **Worked example (GBP):** gross 5,000.00; deductions 1,445.17 (pension 250.00, tax 852.67, employee
  SI 267.50, medical 75.00); net 3,554.83; employer contributions 837.45 (SI 687.45, pension 150.00);
  employer cost 5,837.45; posted debits 5,837.45; liability credits 5,837.45; difference **0.00**.
- **Edge cases:** reversal → both sides negate and the difference remains 0.00; foreign currency →
  compare in functional currency; partially paid run → payment plus outstanding liability equals net.

### 4.3 Validation Rules

| ID | Validation | Applies to | Blocking | Error |
|---|---|---|---|---|
| PYR-VAL-001 | Employee has active pay data covering the period and belongs to the run's pay group. | Run validation | Yes | PYR-E-014 |
| PYR-VAL-002 | Employee has an active tax profile for the pay group jurisdiction and period. | Run validation | Yes | PYR-E-011 |
| PYR-VAL-003 | Tax table exists for the jurisdiction, tax year, frequency, filing status and effective date. | Calculation | Yes | PYR-E-011 |
| PYR-VAL-004 | Social-insurance scheme is approved and effective for the period. | Calculation | Yes | PYR-E-011 |
| PYR-VAL-005 | Every input references an active element and an employee in the group. | Input validation | Yes | PYR-E-018 |
| PYR-VAL-006 | No duplicate input for employee, element, period and source reference. | Input validation | Yes | PYR-E-017 |
| PYR-VAL-007 | Required approvals present for inputs, pay changes and retro adjustments. | Run validation | Yes | PYR-E-019 |
| PYR-VAL-008 | Payment method has a valid destination: bank account verified, cheque name, or cash authorization. | Run validation | Yes | PYR-E-037 |
| PYR-VAL-009 | Cost allocation exists and totals 100%. | Run validation | Yes | PYR-E-045 |
| PYR-VAL-010 | Net pay is non-negative after policy application. | Calculation | Conditional | PYR-E-029 |
| PYR-VAL-011 | Gross hourly rate is at or above the applicable minimum wage. | Run validation | Configurable | PYR-E-049 |
| PYR-VAL-012 | Deduction priority is consistent with the fixed calculation order (tax after pre-tax). | Configuration | Yes | PYR-E-028 |
| PYR-VAL-013 | Element formula references only active elements of the same pay group. | Configuration | Yes | PYR-E-024 |
| PYR-VAL-014 | Period is open for posting and not past its input cut-off for new inputs. | Commit, input | Yes | PYR-E-031, PYR-E-039 |
| PYR-VAL-015 | Bank file control totals equal the recomputed totals. | File release | Yes | PYR-E-042 |
| PYR-VAL-016 | Reconciliation difference is within tolerance before sign-off. | Period close | Yes | PYR-E-040 |
| PYR-VAL-017 | Approver is independent of the actor who prepared or calculated the item. | Approval | Yes | PYR-E-038 |
| PYR-VAL-018 | Statutory report totals equal year-to-date balances for the population. | Filing | Yes | PYR-E-048 |

### 4.4 Error Catalog

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| PYR-E-001 | DUPLICATE | Pay group code already exists for the legal entity | "A pay group with this code already exists." | Use the existing group or choose another code. |
| PYR-E-002 | IMMUTABLE | Attempt to change currency, jurisdiction, frequency or proration basis of a group with committed runs | "Pay group rules cannot change after a committed run." | Create a new pay group and transfer employees from a future date. |
| PYR-E-003 | VALIDATION | Calendar periods overlap or leave a gap | "Period dates must be contiguous and must not overlap." | Correct the period dates. |
| PYR-E-004 | VALIDATION | Pay date before period end, or pay date outside the allowed window | "Pay date is outside the permitted window for this pay group." | Correct the offset or the pay date. |
| PYR-E-005 | VALIDATION | Missing period or cut-off after the pay date | "The calendar has an invalid cut-off or a missing period." | Regenerate or correct the calendar. |
| PYR-E-006 | VALIDATION | Duplicate element priority in a pay group | "Priority is already used by another element." | Choose a free priority. |
| PYR-E-007 | VALIDATION | Invalid element type and deduction-timing combination | "This element type cannot use the selected deduction timing." | Correct the element definition. |
| PYR-E-008 | VALIDATION | Element versions overlap in effective dates | "Element versions may not overlap." | Adjust the effective dates. |
| PYR-E-009 | VALIDATION | Element formula cannot be parsed or references an unknown token | "The formula is not valid." | Correct the formula. |
| PYR-E-010 | VALIDATION | Cost allocation does not total 100% | "Cost allocation must total 100%." | Correct the percentages. |
| PYR-E-011 | COMPLIANCE | No approved tax table or scheme for the jurisdiction and date | "No approved statutory parameters exist for this period." | Load and approve the parameter set. |
| PYR-E-012 | DUPLICATE | Duplicate employee in an import file | "This employee appears more than once in the file." | Keep one row and re-import. |
| PYR-E-013 | POLICY | Manual import attempted while the HRS feed is enabled | "Manual import is not permitted while the HRS feed is active." | Use the HRS feed or obtain a policy exception. |
| PYR-E-014 | VALIDATION | Employee has no active pay data for the period or is not in the pay group | "Employee has no pay data for this period." | Create or correct pay data. |
| PYR-E-015 | POLICY | Arrears arise on an element that does not allow arrears | "This element cannot carry arrears." | Pay the amount or change the element policy. |
| PYR-E-016 | VALIDATION | Hours exceed the configured period maximum | "Hours exceed the maximum for this period." | Correct the input or obtain approval. |
| PYR-E-017 | DUPLICATE | Input already exists for employee, element, period and source | "This input has already been recorded." | Amend the existing input instead. |
| PYR-E-018 | VALIDATION | Input references an unknown employee or inactive element | "The input refers to a person or element that is not valid for this pay group." | Correct the reference. |
| PYR-E-019 | APPROVAL | Required approval is missing | "This item requires approval before it can be applied." | Obtain the approval. |
| PYR-E-020 | APPROVAL | Same actor requests and approves a change | "The approver must be different from the requester." | Use an independent approver. |
| PYR-E-021 | POLICY | New bank details are within the waiting period or unverified | "Payment details are not yet usable for this payment." | Wait for the period or obtain explicit approval. |
| PYR-E-022 | VALIDATION | Payment split exceeds net pay or has more than one remainder | "Payment split does not equal net pay." | Correct the split. |
| PYR-E-023 | VALIDATION | Negative or zero input without a reason | "A negative or zero input requires a reason and approval." | Provide the reason and approval. |
| PYR-E-024 | VALIDATION | Element formula base is missing for the employee | "A required base element is missing." | Add the base element or correct the formula. |
| PYR-E-025 | VALIDATION | Pre-tax deductions exceed gross pay | "Pre-tax deductions exceed gross pay." | Correct the deduction or approve carry-forward. |
| PYR-E-026 | APPROVAL | Balance adjustment or loan change without approval | "Balance adjustments require approval." | Obtain approval. |
| PYR-E-027 | POLICY | Deduction exceeds the pay available for it | "The deduction was limited to the pay available." | Record arrears or adjust the deduction. |
| PYR-E-028 | VALIDATION | Configuration would break the fixed calculation order | "Tax must calculate after pre-tax deductions." | Correct the element priority. |
| PYR-E-029 | POLICY | Negative net pay under the REJECT policy | "Deductions exceed pay; the employee cannot be paid." | Reduce voluntary deductions or change the policy. |
| PYR-E-030 | APPROVAL | Off-cycle run without an approved request | "An off-cycle run requires an approved request." | Raise and approve the request. |
| PYR-E-031 | PERIOD | Posting period closed or ledger rejected the journal | "The payroll cannot be committed because the accounting period is closed." | Reopen the period with authority or post to an open period. |
| PYR-E-032 | APPROVAL | Overtime hours without approval | "Overtime hours are not approved." | Obtain approval or remove the hours. |
| PYR-E-033 | DUPLICATE | Retro adjustment already applied | "This retro adjustment has already been applied." | Reverse the original application first. |
| PYR-E-034 | COMPLIANCE | Retro would reopen a closed tax year | "This adjustment requires the prior-year correction procedure." | Follow the prior-year procedure. |
| PYR-E-035 | APPROVAL | Reversal or back-dated change without authority or reason | "This action requires authority and a reason." | Obtain authority and record the reason. |
| PYR-E-036 | VALIDATION | Termination settlement without a termination date or required data | "Termination data is incomplete." | Complete the termination record. |
| PYR-E-037 | VALIDATION | Payment method has no valid destination | "No valid payment destination exists." | Capture and verify bank details. |
| PYR-E-038 | APPROVAL | Segregation of duties violated | "The same person cannot perform both steps." | Assign an independent actor. |
| PYR-E-039 | IMMUTABLE | Input or run for a closed period | "The period is closed for changes." | Reopen with authority or process in the next period. |
| PYR-E-040 | RECONCILIATION | Period close with outstanding liability or unreconciled balance | "Liabilities or reconciliation are not complete." | Remit or schedule the liability and complete reconciliation. |
| PYR-E-041 | POLICY | Benefit treated as pre-tax where not eligible | "This benefit is not eligible for pre-tax treatment." | Change the enrollment to post-tax. |
| PYR-E-042 | RECONCILIATION | Bank file control totals do not reconcile | "The bank file totals do not reconcile." | Regenerate the file; do not release. |
| PYR-E-043 | APPROVAL | Generator and releaser are the same actor | "A different person must release the bank file." | Assign an independent releaser. |
| PYR-E-044 | APPROVAL | Manual payment or unclaimed-pay movement without approval | "This payment action requires approval." | Obtain approval and evidence. |
| PYR-E-045 | VALIDATION | Missing or invalid cost allocation | "A cost center or allocation is missing." | Correct the allocation. |
| PYR-E-046 | RATE | No approved exchange rate for the posting date | "No approved exchange rate exists for this date." | Publish or approve a rate. |
| PYR-E-047 | DUPLICATE | A regular run already exists for the period | "A regular run already exists for this period." | Use an off-cycle or correction run. |
| PYR-E-048 | RECONCILIATION | Statutory report totals differ from year-to-date balances | "Report totals do not match payroll balances." | Investigate before filing. |
| PYR-E-049 | COMPLIANCE | Gross hourly rate is below the applicable minimum wage and the policy is blocking | "Pay is below the applicable minimum wage." | Correct the rate or obtain a documented exemption before commit. |

---

## 5. Algorithms

Algorithms use the project's neutral pseudocode: uppercase keywords, `LET x := expression`,
`ROUND_HALF_UP(x, c)`, and money that preserves currency. Every algorithm states its errors and a
worked example.

### 5.1 PYR-ALG-001 — Gross-to-net calculation

```text
ALGORITHM PYR-ALG-001 — Calculate gross-to-net for one employee in one run

INPUT:
  employee: EmployeePayData snapshot
  inputs: list<PayrollInput>              // approved, for the period
  elements: list<PayElementDefinition>    // version effective at period end
  tax_table: TaxTable
  si_schemes: list<SocialInsuranceScheme>
  enrollments: list<BenefitEnrollment>
  loans: list<Loan>
  garnishments: list<Garnishment>
  prior_ytd: YearToDateBalance
OUTPUT:
  result: PayrollRunEmployee
  ytd_after: YearToDateBalance

PRECONDITIONS:
  - employee.status = Active or the run is a TERMINATION run
  - every element is Active and effective at period end
  - tax_table.status = Approved and si_schemes[*].status = Approved

POSTCONDITIONS:
  - result.gross = SUM(earning lines)
  - result.net = MAX(0, gross - pre_tax - tax - ee_si - post_tax)
  - result.employer_cost = gross + SUM(employer contribution lines)
  - ytd_after = prior_ytd + result, for a committed run only

STEPS:
  1. LET lines := []
  2. LET gross := 0
  3. FOR EACH element IN elements ORDER BY priority ASC:
       IF element.type = EARNING THEN
         LET amount := EVALUATE(element, inputs, employee, base_amounts = lines)
         IF element.balance_code <> null THEN CHECK_BALANCE(element, amount)
         APPEND line{element, amount} TO lines
         LET gross := gross + amount
  4. LET pre_tax := 0
  5. FOR EACH element IN elements WHERE type = DEDUCTION
       AND timing = PRE_TAX ORDER BY priority ASC:
         LET requested := EVALUATE(element, inputs, employee, base_amounts = lines)
         LET available := gross - pre_tax
         LET amount := MIN(requested, available)
         IF requested > available THEN RAISE PYR-E-027 AND RECORD arrears
         LET pre_tax := pre_tax + amount
         APPEND line{element, amount} TO lines
  6. LET taxable := MAX(0, gross - SUM(pre_tax where permitted by tax_table))
  7. LET tax := PYR-ALG-002(taxable, employee.tax_profile, tax_table, prior_ytd)
  8. LET ee_si := 0; LET er_si := 0; LET er_other := 0
  9. FOR EACH scheme IN si_schemes ORDER BY scheme.sequence:
       LET contribution := PYR-ALG-003(gross, pre_tax, scheme, employee, prior_ytd)
       LET ee_si := ee_si + contribution.employee
       LET er_si := er_si + contribution.employer
 10. LET post_tax := 0
 11. FOR EACH element IN elements WHERE type = DEDUCTION
       AND timing = POST_TAX ORDER BY priority ASC:
         LET available := gross - pre_tax - tax - ee_si - post_tax
         LET requested := EVALUATE(element, garnishments, loans, enrollments)
         LET amount := MIN(requested, available)      // garnishments use PYR-ALG-007
         LET post_tax := post_tax + amount
         APPEND line{element, amount} TO lines
 12. FOR EACH element IN elements WHERE type = EMPLOYER_CONTRIBUTION:
       LET amount := EVALUATE(element)
       LET er_other := er_other + amount
       APPEND line{element, amount} TO lines
 13. LET employer_cost := gross + er_si + er_other
 14. LET net_exact := gross - pre_tax - tax - ee_si - post_tax
 15. IF net_exact < 0 THEN
       LET shortfall := ABS(net_exact)
       APPLY negative_net_policy(shortfall)
       LET net := 0
     ELSE LET net := ROUND_HALF_UP(net_exact, MINOR_UNITS(currency))
 16. LET result := {lines, gross, taxable, tax, ee_si, er_si, er_other, post_tax, net, employer_cost}
 17. RETURN result, prior_ytd + result

ERRORS:
  - PYR-E-011 if tax_table or a scheme is missing, unapproved, or not effective
  - PYR-E-024 if an element base is missing
  - PYR-E-025 if pre-tax deductions exceed gross and no carry-forward policy
  - PYR-E-027 if a deduction is capped by available pay
  - PYR-E-029 if net is negative and the policy is REJECT

EXAMPLE:
  Gross 5,000.00; pre-tax pension 250.00; taxable 4,750.00; tax 852.67; employee SI 267.50;
  post-tax medical 75.00; net 3,554.83; employer SI 687.45; employer pension 150.00;
  employer cost 5,837.45.
```

### 5.2 PYR-ALG-002 — Tax table lookup and cumulative true-up

```text
ALGORITHM PYR-ALG-002 — Calculate income tax for a period

INPUT:
  taxable_period: money
  profile: TaxProfile
  table: TaxTable                        // selected by jurisdiction, tax year, frequency,
                                         // filing status, effective date at period end
  prior_ytd: YearToDateBalance
OUTPUT:
  tax_period: money

PRECONDITIONS:
  - table.status = Approved
  - table.effective_from <= period.end_date <= table.effective_to

POSTCONDITIONS:
  - tax_period >= 0 unless a refund is permitted by the method
  - prior_ytd.tax + tax_period = liability for taxable pay to date (cumulative method)

STEPS:
  1. IF table.calculation_method = NON_CUMULATIVE THEN
       LET base := MAX(0, taxable_period - table.standard_allowance)
       RETURN TAX_BANDS(base, table)
  2. LET taxable_ytd := prior_ytd.taxable + taxable_period
  3. LET liability_ytd := TAX_BANDS(MAX(0, taxable_ytd - table.standard_allowance), table)
  4. LET credit := SUM(table.credits where applicable to profile)
  5. LET liability_ytd := MAX(0, liability_ytd - credit)
  6. LET tax_period := liability_ytd - prior_ytd.tax
  7. IF tax_period < 0 AND refunds_not_permitted THEN LET tax_period := 0
  8. IF tax_period > period_net_available THEN
       RECORD carry_forward := tax_period - period_net_available
       LET tax_period := period_net_available
  9. RETURN ROUND_HALF_UP(tax_period, 2)

FUNCTION TAX_BANDS(base, table):
  1. LET total := 0
  2. FOR EACH band IN table.bands ORDER BY seq ASC:
       LET width := MAX(0, MIN(base, band.upper_limit) - band.lower_limit)
       LET total := total + width * band.rate + band.fixed_amount
  3. RETURN ROUND_HALF_UP(total, table.rounding_scale)

ERRORS:
  - PYR-E-011 if no table is effective for the period
  - PYR-E-025 if the taxable base is negative after adjustments

EXAMPLE:
  Monthly taxable 4,750.00; allowance 1,047.50; base 3,702.50;
  20% on 3,141.67 = 628.334; 40% on 560.83 = 224.332; total 852.666 → 852.67.
  At period 12 with year-to-date taxable 57,000.00 and year-to-date tax 9,379.37,
  liability 10,232.00 → period tax 852.63.
```

### 5.3 PYR-ALG-003 — Social insurance contribution

```text
ALGORITHM PYR-ALG-003 — Calculate one scheme's employee and employer contribution

INPUT:
  gross: money
  pre_tax: money
  scheme: SocialInsuranceScheme
  employee: EmployeePayData snapshot
  prior_ytd: YearToDateBalance
OUTPUT:
  contribution: {employee, employer, employee_base, employer_base, category}

PRECONDITIONS:
  - scheme.status = Approved and effective for the period
  - employee has a category applicable to the scheme, defaulting to the standard category

POSTCONDITIONS:
  - 0 <= contribution.employee
  - employee_base = MIN(MAX(base_basis_amount, employee_floor), cap) where a cap exists
  - employer_base = MIN(MAX(base_basis_amount, employer_floor), cap) where a cap exists

STEPS:
  1. LET category := SELECT scheme.categories WHERE employee.category = category_code
                     ELSE scheme.categories WHERE category_code = scheme.default_category_code
  2. IF category.exempt THEN RETURN {0, 0, 0, 0, category}
  3. LET basis_amount :=
       IF scheme.base_basis = GROSS THEN gross
       ELSE IF scheme.base_basis = AFTER_PRE_TAX THEN gross - pre_tax
       ELSE taxable
  4. IF scheme.cap_period = ANNUAL AND scheme.cap_amount <> null THEN
       LET remaining_cap := scheme.cap_amount - prior_ytd.contributory
       LET basis_amount := MIN(basis_amount, remaining_cap)
  5. LET ee_cap := COALESCE(category.cap_amount, scheme.cap_amount, infinity)
  6. LET er_cap := COALESCE(category.cap_amount, scheme.cap_amount, infinity)
  7. LET ee_base := MIN(MAX(basis_amount, category.employee_floor), ee_cap)
  8. LET er_base := MIN(MAX(basis_amount, category.employer_floor), er_cap)
  9. LET employee_amt := ROUND_HALF_UP(ee_base * category.employee_rate, 2)
 10. LET employer_amt := ROUND_HALF_UP(er_base * category.employer_rate, 2)
 11. IF ee_cap <> infinity AND basis_amount > ee_cap
       AND scheme.above_cap_rate > 0 THEN
       LET excess := basis_amount - ee_cap
       LET employee_amt := employee_amt + ROUND_HALF_UP(excess * scheme.above_cap_rate, 2)
 12. RETURN {employee_amt, employer_amt, ee_base, er_base, category}

ERRORS:
  - PYR-E-011 if the scheme or category is missing or unapproved

EXAMPLE:
  Gross 5,000.00; employee floor 1,048.00; cap 4,189.00; employee 8% within and 2% above;
  employer floor 417.00 at 15%.
  employee = 3,141.00 × 8% + 811.00 × 2% = 251.28 + 16.22 = 267.50;
  employer = 4,583.00 × 15% = 687.45.
```

### 5.4 PYR-ALG-004 — Proration and mid-period change

```text
ALGORITHM PYR-ALG-004 — Split a period and prorate an amount

INPUT:
  amount: money
  period_start, period_end: date
  change_date: date
  basis: enum(WORKING_DAYS|CALENDAR_DAYS|FIXED_30_DAY|ACTUAL_HOURS)
  working_calendar: list<date>
OUTPUT:
  segments: list<{from, to, days, amount}>

PRECONDITIONS:
  - period_start <= change_date <= period_end
POSTCONDITIONS:
  - SUM(segments.amount) = ROUND_HALF_UP(amount, 2)
  - segments are contiguous and cover the period

STEPS:
  1. LET total_days := DAYS(period_start, period_end, basis)
  2. LET first_days := DAYS(period_start, change_date - 1, basis)
  3. LET second_days := total_days - first_days
  4. LET first_amount := ROUND_HALF_UP(amount * first_days / total_days, 2)
  5. LET second_amount := amount - first_amount          // residual stays in the second segment
  6. RETURN [{period_start, change_date - 1, first_days, first_amount},
             {change_date, period_end, second_days, second_amount}]

ERRORS:
  - PYR-E-004 if change_date is outside the period or the basis is not configured

EXAMPLE:
  Amount 5,000.00; June 2026 (22 working days); hire on the twelfth working day:
  first segment 10 days = 2,272.73; second segment 12 days = 2,727.27; total 5,000.00.
  Calendar basis, 16 of 30 days: 2,666.67; 3 unpaid days in 22: 681.82 deducted.
```

### 5.5 PYR-ALG-005 — Retroactive pay

```text
ALGORITHM PYR-ALG-005 — Calculate and apply retroactive pay

INPUT:
  employee: EmployeePayData
  origin_periods: list<PayPeriod>       // periods affected by the change
  old_rate, new_rate: rate
  effective_date: date
  element: PayElementDefinition
  paid_amounts: map<period_id, money>
  tax_method: enum(CURRENT_PERIOD|PRIOR_PERIOD_ADJUSTMENT)
OUTPUT:
  adjustments: list<RetroAdjustment>
  total: money

PRECONDITIONS:
  - new_rate is approved and effective from effective_date
  - no adjustment for the same element and origin period is already Applied

POSTCONDITIONS:
  - for each period: difference = entitlement - paid
  - total = SUM(differences); applied exactly once

STEPS:
  1. LET adjustments := []
  2. FOR EACH period IN origin_periods ORDER BY period_number ASC:
       LET qty := QUANTITY(period, element, employee)
       LET entitlement :=
         IF effective_date > period.start_date AND effective_date <= period.end_date
           THEN PRORATE(new_rate * qty, period, effective_date, element)
           ELSE new_rate * qty
       LET difference := ROUND_HALF_UP(entitlement - paid_amounts[period], 2)
       IF difference <> 0 THEN
         APPEND RetroAdjustment{period, old_rate, new_rate, qty, difference} TO adjustments
  3. LET total := SUM(adjustments.difference)
  4. IF tax_method = PRIOR_PERIOD_ADJUSTMENT THEN
       CREATE correction run for affected periods; recalculate tax and YTD
     ELSE
       ADD total to the current run as a supplemental earning
  5. MARK each adjustment Applied with the applied run reference
  6. RETURN adjustments, total

ERRORS:
  - PYR-E-033 if an adjustment is already applied
  - PYR-E-034 if an origin period belongs to a closed tax year without the prior-year procedure

EXAMPLE:
  Salary 5,000.00 → 5,200.00 effective 2026-04-01; June run; April and May arrears:
  differences 200.00 and 200.00; total 400.00; pension 5% = 20.00; taxable 380.00; tax at 40% =
  152.00; net retro 228.00.
```

### 5.6 PYR-ALG-006 — Termination settlement

```text
ALGORITHM PYR-ALG-006 — Calculate a final settlement

INPUT:
  employee: EmployeePayData
  termination_date: date
  service_start: date
  leave_balance_days: decimal
  monthly_basic, monthly_total_remuneration: money
  rule_set: EOSB parameters (bands, days per year, cap, daily basis, qualifying service)
  loans: list<Loan>
  garnishments: list<Garnishment>
  minimum_wage: money
  period_scale: decimal
  notice_rule: {days, pay_in_lieu}
OUTPUT:
  settlement: {earnings[], deductions[], garnishment_total, loan_recovery, net, statement}

PRECONDITIONS:
  - termination_date >= service_start
  - final earnings period is calculated or calculable
POSTCONDITIONS:
  - net >= 0
  - garnishment withholding respects the protected-earnings floor of PYR-ALG-007
  - loan balances and garnishment totals reflect the settlement

STEPS:
  1. LET final_earnings := CALCULATE_FINAL_PERIOD(employee, termination_date)
  2. LET daily_rate :=
       IF rule_set.daily_basis = FIXED_30_DAY THEN monthly_basic / 30
       ELSE monthly_basic * 12 / 365
  3. LET leave_payout := ROUND_HALF_UP(leave_balance_days * daily_rate, 2)
  4. LET service := SERVICE_YEARS(service_start, termination_date)
  5. IF service >= rule_set.qualifying_service THEN
       LET days := 0
       FOR EACH band IN rule_set.bands ORDER BY from_year ASC:
         LET band_end := COALESCE(band.to_year, service)
         LET years_in_band := MAX(0, MIN(service, band_end) - band.from_year)
         LET days := days + years_in_band * band.days_per_year
       LET gratuity := ROUND_HALF_UP(days * daily_rate, 2)
       IF rule_set.cap_months <> null THEN
         LET gratuity := MIN(gratuity, rule_set.cap_months * monthly_total_remuneration)
     ELSE LET gratuity := 0
  6. LET notice_pay := IF notice_rule.pay_in_lieu
       THEN ROUND_HALF_UP(notice_rule.days * daily_rate, 2) ELSE 0
  7. LET gross := SUM(final_earnings) + leave_payout + gratuity + notice_pay
  8. LET deductions := statutory_deductions(gross) + benefit_arrears
  9. LET garnishment_total := PYR-ALG-007(gross - deductions, garnishments, minimum_wage,
                                          period_scale)
 10. LET loan_recovery := 0
 11. FOR EACH loan IN loans ORDER BY loan_id:
       LET room := MAX(0, gross - deductions - garnishment_total - loan_recovery)
       LET recovery := MIN(loan.outstanding_balance, room)
       LET loan_recovery := loan_recovery + recovery
       IF recovery < loan.outstanding_balance THEN
         RECORD residual as receivable
 12. LET net := gross - deductions - garnishment_total - loan_recovery
 13. RETURN settlement with statement lines and balances

ERRORS:
  - PYR-E-036 if termination date or required settlement data is missing
  - PYR-E-027 if a deduction is capped by available pay

EXAMPLE (AED, Dubai, rule set effective 2022-02-02):
  Monthly basic 12,000.00; 30-day basis; daily 400.00; service 6 years 3 months;
  gratuity days = 5 × 21 + 1.25 × 30 = 142.5 → 57,000.00;
  leave 18.0 days → 7,200.00; notice 30 days → 12,000.00; loan recovery 3,000.00;
  net settlement 73,200.00.
```

### 5.7 PYR-ALG-007 — Garnishment allocation across orders

```text
ALGORITHM PYR-ALG-007 — Allocate withholding across competing orders

INPUT:
  disposable: money                      // net before garnishment
  orders: list<Garnishment>              // Active, start_date <= pay_date <= end_date
  minimum_wage: money
  period_scale: decimal                  // periods per year relative to the floor basis
OUTPUT:
  allocations: list<{order, amount}>
  total: money
  protected_amount: money

PRECONDITIONS:
  - every order has a valid protected-earnings rule
  - disposable >= 0

POSTCONDITIONS:
  - 0 <= total <= MAX(0, disposable - floor)
  - disposable - total >= floor
  - for each order: allocated <= order remaining, in priority order

STEPS:
  1. LET floor := MAX over orders of (rule.multiple_of_minimum_wage * minimum_wage * period_scale)
                 or rule.floor_amount
  2. LET headroom := MAX(0, disposable - floor)
  3. LET cap := MIN(disposable * rule.percent_limit, headroom)
  4. LET total := 0
  5. FOR EACH order IN orders ORDER BY priority ASC:
       LET remaining_order :=
         IF order.total_to_withhold = null THEN infinity
         ELSE order.total_to_withhold - order.withheld_to_date
       LET requested :=
         IF order.amount_basis = FIXED_AMOUNT THEN order.amount
         ELSE IF order.amount_basis = PERCENT_OF_DISPOSABLE THEN disposable * order.rate
         ELSE IF order.amount_basis = TIERED THEN TIER_AMOUNT(disposable, order.tiers)
         ELSE disposable * order.rate
       LET room := MIN(cap - total, headroom - total)
       LET amount := ROUND_HALF_UP(MIN(requested, remaining_order, MAX(0, room)), 2)
       IF amount > 0 THEN APPEND {order, amount} TO allocations
       LET total := total + amount
  6. LET protected_amount := disposable - total
  7. RETURN allocations, total, protected_amount

ERRORS:
  - PYR-E-035 if an order has no valid protected-earnings rule or duplicate priority
  - PYR-E-027 if a garnishment is capped by available pay

EXAMPLE (USD, federal CCPA, monthly):
  disposable 3,800.00; floor 217.50 × 52 / 12 = 942.50; headroom 2,857.50;
  order 1 support 30% = 1,140.00; order 2 creditor 25% = 950.00; total 2,090.00;
  protected amount 1,710.00.
```

### 5.8 PYR-ALG-008 — Validate, calculate, approve and commit a run

```text
ALGORITHM PYR-ALG-008 — Process one payroll run through commit

INPUT:
  run: PayrollRun
  period: PayPeriod
  employees: list<EmployeePayData>
  actor: user, role
OUTPUT:
  run: PayrollRun                     // Committed or unchanged with exceptions
  exceptions: list<{employee, code, severity}>

PRECONDITIONS:
  - run.status IN (Draft, Calculated, Approved)
  - period.status = Open or InputClosed
POSTCONDITIONS:
  - on success: run.status = Committed, one journal, one payslip per employee, liabilities,
    payment instructions; all or nothing
  - on failure: no employee is committed and run.status is unchanged

STEPS:
  1. LET exceptions := []
  2. FOR EACH employee IN employees:
       VALIDATE pay data, tax profile, payment method, cost allocation, approvals, minimum wage
       APPEND failures TO exceptions
  3. IF ANY exception.severity = BLOCKING THEN
       RETURN run, exceptions
  4. FOR EACH employee: LET result := PYR-ALG-001(employee)
  5. LET totals := SUM(result fields)
  6. LET run := run with calculation_version + 1, status = Calculated, totals
  7. IF actor.role cannot approve OR approval missing THEN RETURN run marked Calculated
  8. LET posting := PYR-ALG-010(run)            // cost allocation and journal
  9. LET response := POST_JOURNAL(posting)     // EXT-PYR-GNL-01, idempotent by source_event_id
 10. IF response.status <> ACCEPTED THEN
       RECORD PayrollPosting{status = Rejected, response.code}
       RAISE PYR-E-031
       RETURN run marked Approved
 11. BEGIN ATOMIC
       SET run.status = Committed, committed_at = now()
       FOR EACH result: CREATE Payslip (Issue), CREATE liability records
       CREATE PaymentInstruction per employee (Proposed)
       UPDATE YearToDateBalance
     END ATOMIC
 12. PUBLISH evt.pyr.run.committed
 13. RETURN run, exceptions

ERRORS:
  - PYR-E-030 if an off-cycle run has no approved request
  - PYR-E-031 if the posting period is closed or the ledger rejects the journal
  - PYR-E-038 if the approver is not independent
  - PYR-E-039 if the period does not accept the commit

EXAMPLE:
  A run with gross 5,000.00 and net 3,554.83: validation has no blocking exception, the journal is
  accepted, the run becomes Committed, one payslip is issued and one payment instruction for
  3,554.83 is Proposed.
```

### 5.9 PYR-ALG-009 — Bank file generation and control totals

```text
ALGORITHM PYR-ALG-009 — Generate and release a bank payment file

INPUT:
  instructions: list<PaymentInstruction>   // Approved, same currency and value date
  bank_account: BankAccountView
  format: BankFileFormat
  release_actor: user
OUTPUT:
  file: BankFile

PRECONDITIONS:
  - every instruction.status = Approved
  - every instruction.currency = bank_account.currency
POSTCONDITIONS:
  - file.record_count = COUNT(instructions)
  - file.control_total = SUM(instructions.amount)
  - file.status = Released only if release_actor <> generated_by

STEPS:
  1. LET detail := []
  2. FOR EACH instruction IN instructions ORDER BY employee_id:
       APPEND format_line(instruction) TO detail
  3. LET count := COUNT(detail)
  4. LET total := SUM(instructions.amount)
  5. LET recomputed := SUM(PARSE_AMOUNT(line) FOR line IN detail)
  6. IF recomputed <> total THEN RAISE PYR-E-042
  7. LET hash := HASH(detail + count + total)
  8. LET file := CREATE BankFile{record_count = count, control_total = total, hash_digest = hash,
                                  status = Generated}
  9. IF release_actor = file.generated_by THEN RAISE PYR-E-043
 10. SET file.status = Released, released_by = release_actor
 11. FOR EACH instruction: SET status = SentToBank
 12. RETURN file

ERRORS:
  - PYR-E-042 if control totals do not reconcile
  - PYR-E-043 if the generator releases the file
  - PYR-E-046 if no rate exists for a currency conversion

EXAMPLE:
  25 approved instructions totalling 88,871.25: the file carries 25 records and 88,871.25;
  the recomputed detail total matches; a second actor releases it.
```

### 5.10 PYR-ALG-010 — Cost allocation and journal assembly

```text
ALGORITHM PYR-ALG-010 — Build the payroll journal for a run

INPUT:
  run: PayrollRun
  results: list<PayrollRunEmployee>
  purpose_map: map<purpose, account_code>
  period: PayPeriod
  ledger_currency: string
OUTPUT:
  journal: JournalEntry

PRECONDITIONS:
  - run.status IN (Approved, Committed)
  - every cost allocation totals 100%
POSTCONDITIONS:
  - SUM(debit) = SUM(credit) in ledger currency
  - every line has an account purpose mapped to an account
  - source_event_id is unique per ledger

STEPS:
  1. LET lines := []
  2. FOR EACH result IN results:
       FOR EACH earning line IN result.lines WHERE type = EARNING:
         FOR EACH allocation IN result.cost_split:
           LET amount := PYR-CALC-014(line.amount, allocation.percent)
           APPEND line{account_purpose = element.cost_account_purpose,
                       debit = amount, dimensions = allocation.dimensions,
                       memo = element.code} TO lines
  3. FOR EACH employer contribution IN results:
       APPEND line{account_purpose = PAYROLL_EMPLOYER_EXPENSE, debit = amount} TO lines
  4. FOR EACH employee deduction IN results:
       APPEND line{account_purpose = deduction.liability_purpose, credit = amount} TO lines
  5. APPEND line{account_purpose = PAYROLL_PAYABLE, credit = run.net_total} TO lines
  6. LET total_debit := SUM(lines.debit); LET total_credit := SUM(lines.credit)
  7. LET residual := total_debit - total_credit
  8. IF residual <> 0 THEN
       IF ledger_currency <> run.currency THEN
         APPEND line{account_purpose = ROUNDING, debit or credit = ABS(residual)} TO lines
       ELSE RAISE PYR-E-031
  9. CONVERT each line to ledger currency at the rate for period.end_date, rounding once per line
 10. LET journal := {posting_date = period.end_date, period_id = period.period_id,
                      source_module = PYR, source_document_id = run.payroll_run_id,
                      source_event_id = run.source_event_id, lines}
 11. IF SUM(debit in ledger currency) <> SUM(credit in ledger currency) THEN RAISE PYR-E-031
 12. RETURN journal

ERRORS:
  - PYR-E-031 if the journal does not balance or an account purpose is unmapped
  - PYR-E-045 if a cost allocation is missing
  - PYR-E-046 if no exchange rate exists

EXAMPLE:
  Debits: payroll expense 5,000.00 + employer expense 837.45 = 5,837.45.
  Credits: net payable 3,554.83 + tax payable 852.67 + social insurance payable 954.95 +
  benefit payable 400.00 + medical payable 75.00 = 5,837.45.
```

### 5.11 PYR-ALG-011 — Payroll reconciliation

```text
ALGORITHM PYR-ALG-011 — Reconcile a run to payments and the ledger

INPUT:
  run: PayrollRun
  results: list<PayrollRunEmployee>
  payments: list<PaymentInstruction>
  postings: list<PayrollPosting>
  liabilities: list<LiabilityBalance>
  tolerance: money
OUTPUT:
  reconciliation: PayrollReconciliation

PRECONDITIONS:
  - run.status IN (Committed, Paid, Closed, Reversed)
POSTCONDITIONS:
  - every difference is explained by a break item or is within tolerance
  - reconciliation is SignedOff only by an actor other than the preparer

STEPS:
  1. LET gross := SUM(results.gross)
  2. LET deductions := SUM(results.deductions)
  3. LET net := SUM(results.net)
  4. LET employer_cost := SUM(results.employer_cost)
  5. ASSERT gross - deductions = net
  6. LET paid := SUM(payments where status IN (Settled, PartiallySettled))
  7. LET outstanding := SUM(payments where status IN (Proposed, Approved, SentToBank, Failed, Returned))
  8. ASSERT paid + outstanding = net
  9. LET gl_expense := SUM(postings.lines where purpose = PAYROLL_EXPENSE or
                            PAYROLL_EMPLOYER_EXPENSE, debit) - credits
 10. LET liability_movement := SUM(liabilities.closing) - SUM(liabilities.opening)
 11. LET difference := gl_expense - employer_cost
 12. APPEND break items for each ASSERT failure or difference > tolerance
 13. SET status := IF break_items empty THEN Reconciled ELSE InProgress
 14. RETURN reconciliation

ERRORS:
  - PYR-E-040 if a break remains at close
  - PYR-E-042 if payment totals do not reconcile to net pay

EXAMPLE:
  gross 5,000.00; deductions 1,445.17; net 3,554.83; employer cost 5,837.45; paid 3,554.83;
  outstanding 0.00; gl expense 5,837.45; difference 0.00 → Reconciled.
```

### 5.12 PYR-ALG-012 — Loan amortization schedule

```text
ALGORITHM PYR-ALG-012 — Build a loan repayment schedule

INPUT:
  principal: money
  annual_rate: rate
  installments: int
  periods_per_year: int
  first_period: PayPeriod
OUTPUT:
  schedule: list<{seq, period, opening, interest, principal, installment, closing}>

PRECONDITIONS:
  - principal > 0; installments >= 1; annual_rate >= 0
POSTCONDITIONS:
  - SUM(principal) = principal
  - closing of the last period = 0.00
  - SUM(installment) = principal + SUM(interest)

STEPS:
  1. LET i := annual_rate / periods_per_year
  2. IF i = 0 THEN LET installment := ROUND_HALF_UP(principal / installments, 2)
     ELSE LET installment := ROUND_HALF_UP(principal * i / (1 - (1 + i) ** (-installments)), 2)
  3. LET opening := principal
  4. FOR seq FROM 1 TO installments:
       LET interest := ROUND_HALF_UP(opening * i, 2)
       LET principal_part := installment - interest
       IF seq = installments THEN
         LET principal_part := opening
         LET installment_seq := opening + interest
       ELSE LET installment_seq := installment
       LET closing := opening - principal_part
       APPEND {seq, period, opening, interest, principal_part, installment_seq, closing}
       LET opening := closing
  5. RETURN schedule

ERRORS:
  - PYR-E-026 if the schedule cannot clear the balance within the stated installments

EXAMPLE:
  Principal 12,000.00; 6% annual; 24 monthly installments; i = 0.005; installment 531.85;
  month 1: opening 12,000.00, interest 60.00, principal 471.85, closing 11,528.15;
  month 2: interest 57.64, principal 474.21, closing 11,053.94;
  month 24: installment 531.82, closing 0.00.
```

---

## 6. End-to-End Processes

### 6.1 PYR-PROC-001 — Regular monthly payroll cycle

| Element | Description |
|---|---|
| Trigger | The period input cut-off is reached, or the Payroll Manager starts the cycle early. |
| Actors | Payroll Specialist, Payroll Manager, Payroll Approver, Finance Controller, Treasury/Bank Liaison. |
| Preconditions | Pay group Active; periods generated; parameter sets approved; employees have pay data. |
| Inputs | Approved time/leave, bonuses, commissions, one-time payments, pay changes, retro adjustments. |
| Outputs | Committed run, payslips, journal, payment instructions, statutory liabilities, reconciliation. |

Steps:

1. **Prepare (day −5 to cut-off).** The Payroll Specialist confirms the period, checks that approved
   tax and social-insurance parameter sets are effective, imports or captures variable inputs, and
   resolves missing approvals. Late inputs are queued as arrears (PYR-BR-014).
2. **Validate.** The run is created and validated (PYR-FR-037). Blocking exceptions are cleared or the
   employee is excluded with a reason; advisory exceptions are reviewed and accepted.
3. **Simulate.** An optional simulation (PYR-FR-038) is compared with the prior period and the budget;
   variances above the configured threshold are explained in the run notes.
4. **Calculate and review.** The run is calculated (PYR-FR-039); the register, exception list, cost
   summary and liability summary are reviewed. Recalculation creates a new version.
5. **Approve.** An approver independent of the preparer approves the run (PYR-FR-040, PYR-E-038). A run
   above the approval threshold requires the second approver in the matrix.
6. **Commit.** The journal is posted (PYR-FR-051); payslips are issued (PYR-FR-047); liabilities and
   payment instructions are created. A rejection leaves the run Approved and nothing committed.
7. **Pay.** Instructions are approved, the bank file is generated and released by a second actor
   (PYR-FR-043), and results are recorded (PYR-FR-044). When every instruction settles, the run becomes
   Paid.
8. **Remit and reconcile.** Statutory and voluntary liabilities are remitted (PYR-FR-046), the run and
   period are reconciled (PYR-FR-052), and the Finance Controller signs off.
9. **Close.** The period is closed (PYR-FR-041). YTD is frozen for the run; any later correction is an
   off-cycle or correction run.

Controls in the process: cut-off enforcement, blocking validation, independent approval, commit
atomicity, bank-file dual control, reconciliation sign-off.

### 6.2 PYR-PROC-002 — Off-cycle and correction run

| Element | Description |
|---|---|
| Trigger | Missed pay, termination, bonus outside the cycle, error in a committed run, or a returned payment. |
| Actors | Payroll Specialist, Payroll Manager, Payroll Approver. |
| Preconditions | An approved off-cycle or correction request exists; the population and amount basis are stated. |
| Outputs | Off-cycle or correction run, journal, payslip, payment instruction, updated YTD. |

Steps:

1. Raise the request with type (`OFF_CYCLE`, `CORRECTION`, `TERMINATION`, `SUPPLEMENTAL`), reason,
   population and amount basis; approval follows the matrix in §9.2.
2. For a correction, choose the method: **adjustment** (difference only, original stays) or
   **reversal and recalculate** (original negated, new run created). Reversal requires the Payroll
   Manager and a recorded reason (PYR-BR-039).
3. Create the run linked to the original request; validate and calculate with the period's effective
   parameter sets, or with the original period's parameters where the correction restates that period.
4. Approve and commit. For a reversal, post the reversal journal and negate YTD before the replacement
   run commits.
5. Pay the difference. If the original was overpaid, create a recovery instruction or a negative
   adjustment in the next run per the negative-net policy.
6. Reconcile the original, the correction and the YTD movement; record evidence in the run notes.

Exceptions: an off-cycle run against a Closed period requires reopening with authority (PYR-E-031); a
correction that would reopen a closed tax year requires the prior-year procedure (PYR-E-034).

### 6.3 PYR-PROC-003 — Termination and final pay

| Element | Description |
|---|---|
| Trigger | Termination recorded with a termination date and reason. |
| Actors | HRS Liaison, Payroll Specialist, Payroll Manager, Payroll Approver. |
| Preconditions | Termination date, service start date, leave balance and outstanding loans are known. |
| Outputs | Final settlement, final payslip, loan and garnishment closure or transfer, journal. |

Steps:

1. Receive or capture the termination; confirm the last working day, notice arrangement and any
   garden-leave or pay-in-lieu instruction.
2. Calculate final period earnings to the termination date using the run's proration basis.
3. Calculate leave payout, severance/gratuity/EOSB and notice pay from the jurisdiction parameter set
   (PYR-CALC-010), applying the cap and the qualifying service rule.
4. Apply statutory deductions, benefit arrears and loan recovery subject to protected earnings
   (PYR-ALG-006). Residual loan balances become a receivable; garnishments are completed or closed.
5. Approve and commit the final run; issue the final payslip and settlement statement; post the
   settlement journal (template T9 in §7.6).
6. Close the employee's pay data and stop future inclusion. Retain the settlement evidence for the
   retention period in §9.5.

Exceptions: missing termination date blocks settlement (PYR-E-036); a settlement that cannot preserve
protected earnings is escalated before payment.

### 6.4 PYR-PROC-004 — Year-end and statutory reporting

| Element | Description |
|---|---|
| Trigger | Final period of the tax year is paid and closed, or a filing deadline approaches. |
| Actors | Tax Accountant, Payroll Manager, Finance Controller. |
| Preconditions | All runs of the tax year are Committed or Reversed; YTD is reconciled to the ledger. |
| Outputs | Statutory returns, year-end statements, reconciliation, filing evidence. |

Steps:

1. Confirm the tax year's final period is closed and no uncommitted run remains.
2. Reconcile YTD per employee and per liability to the ledger and to remittances (PYR-ALG-011).
3. Produce statutory reports (PYR-FR-048) and year-end statements (PYR-FR-049); compare totals with the
   returns and with the general ledger control accounts.
4. Obtain approval, file, and record the filing reference and date. A correction filing references
   the original.
5. Freeze the tax-year YTD; later adjustments use the prior-year procedure and, where required, a
   correction statement.
6. Retain reports, evidence and reconciliations for the retention period.

### 6.5 PYR-PROC-005 — Payment execution and return handling

| Element | Description |
|---|---|
| Trigger | A run commits and payment instructions become Proposed. |
| Actors | Payroll Specialist, Payroll Approver, Treasury/Bank Liaison. |
| Preconditions | Net pay totals reconcile; bank account verified; value date agreed. |
| Outputs | Released bank file, settlement results, returns, reissues, unclaimed-pay records. |

Steps:

1. Generate payment instructions (PYR-FR-042); confirm the total equals the run's net payable.
2. Approve instructions; generate the bank file and verify control totals (PYR-FR-043).
3. Release by an actor other than the generator; transmit to the bank.
4. Record settlement, rejection, partial settlement and returns (PYR-FR-044). A return reinstates the
   liability and creates a recovery item.
5. Reissue after approval to corrected details, referencing the original instruction.
6. Age unclaimed cash and cheque payments; after the configured period, move them to the unclaimed-pay
   liability (PYR-FR-045).

### 6.6 PYR-PROC-006 — Period-end reconciliation and close

| Element | Description |
|---|---|
| Trigger | All runs of the period are paid. |
| Actors | Payroll Specialist, Finance Controller, Payroll Manager. |
| Preconditions | Payment results recorded; liabilities identified. |
| Outputs | Signed-off reconciliation, liability schedule, closed payroll period. |

Steps:

1. Run the reconciliation for gross-to-net, employer cost, liabilities, payments and ledger postings
   (PYR-FR-052).
2. Investigate every break: unposted journal, duplicate payment, missing remittance, currency
   difference. Record owner and resolution.
3. Confirm liabilities are remitted or scheduled with due dates; overdue items are escalated.
4. Obtain Finance Controller sign-off; the signer is not the preparer.
5. Close the payroll period; confirm no further inputs or postings are accepted.
6. Report the period result and open items to the payroll governance review.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: GNL; its contract is defined in §7.2 and §7.6. Optional peers: HRS, CSB,
MCR, FAS; degraded modes are defined in §7.7. Every external entity used normatively has a local view in
§2.2, every interface has a local contract in §7.2–§7.3, every event has a local payload in §7.4–§7.5,
and every requirement is acceptable against the stubs in §7.7 and the scenarios in §7.8. Module IDs
appear only as informative identifiers; no requirement depends on reading another specification.
Peer error codes that appear in interface contracts (for example `GNL-E-001`) are restated locally with
their business meaning at the point of use and are mapped to this module's own errors (for example
PYR-E-031 for a rejected posting period), so an implementer needs only this document.

| Data | This module owns | This module reads or snapshots |
|---|---|---|
| Pay groups, calendars, periods, pay elements | Yes | — |
| Employee pay data, tax profile, statutory identifiers | Yes | Employee identity, hire/termination dates, org assignment from HRS |
| Compensation changes | Yes, as payroll-effective data | Approved compensation changes from HRS |
| Time, leave and absence | Yes, as payroll inputs and balances | Approved time and leave from HRS |
| Tax tables, social-insurance schemes | Yes | Parameter sets from an optional statutory service |
| Payroll runs, run employees, payslips, YTD | Yes | — |
| Loans, garnishments, benefit enrollments | Yes | — |
| Payment instructions, bank files, payment results | Yes | Bank settlement and return results; employer bank account data |
| Payroll postings | Yes, as emitted journals and acceptance records | Account purposes, chart mapping, period status from GNL |
| Exchange rates | No | Approved rates from MCR |
| Ledger balances and financial statements | No | — |
| Employee master records | No | Employee view; manual import when HRS is absent |
| Asset register | No | — (labor capitalization advice only) |

Interfaces inventory:

| Interface | Direction | Dependency | Owner | Purpose |
|---|---|---|---|---|
| EXT-PYR-GNL-01 | PYR → GNL | Required | GNL | Post payroll journal |
| EXT-PYR-GNL-02 | GNL → PYR | Required | GNL | Period status and account-purpose validation |
| EXT-PYR-HRS-01 | HRS → PYR | Optional | PYR (consumer) | Employee, compensation, leave and time feed |
| EXT-PYR-CSB-01 | PYR → CSB | Optional | CSB | Net-pay payment execution |
| EXT-PYR-MCR-01 | PYR → MCR | Optional | MCR | Exchange-rate lookup |
| EXT-PYR-FAS-01 | PYR → FAS | Optional | FAS | Labor-capitalization advice |
| EXT-PYR-TAX-01 | Statutory service → PYR | Optional | PYR (consumer) | Statutory parameter sets |
| EXT-PYR-BNK-01 | PYR → Bank | Optional | External bank | Payment file and acknowledgement |

### 7.2 Required Inbound Interfaces

#### EXT-PYR-GNL-02 — Period status and account validation (v1.0.0)

- **Direction:** Inbound request and response (this module → GNL, GNL → this module).
- **Dependency:** Required.
- **Owner:** GNL module (holds periods and account mappings).
- **Purpose:** Confirm that a posting period accepts payroll journals and that every account purpose
  used by the payroll posting maps to a valid account with its required dimensions.
- **Trigger:** At run validation and again immediately before commit.
- **Request:**

```json
{
  "request_id": "uuid",
  "ledger_id": "uuid",
  "legal_entity_id": "uuid",
  "posting_date": "2026-06-30",
  "account_purposes": ["PAYROLL_EXPENSE", "PAYROLL_EMPLOYER_EXPENSE", "PAYROLL_PAYABLE",
                       "PAYROLL_TAX_PAYABLE", "SOCIAL_INSURANCE_PAYABLE", "BENEFIT_PAYABLE",
                       "GARNISHMENT_PAYABLE", "EMPLOYEE_LOAN_RECEIVABLE", "PAYROLL_CLEARING",
                       "ROUNDING"]
}
```

- **Response:**

```json
{
  "request_id": "uuid",
  "period_id": "uuid",
  "period_status": "Open",
  "adjustment_allowed": true,
  "mappings": [
    {"account_purpose": "PAYROLL_EXPENSE", "account_code": "610100",
     "required_dimensions": ["cost_center"], "valid": true}
  ],
  "valid_until": "2026-06-30T23:59:59+00:00"
}
```

- **Success result:** `period_status` is `Open`, or `SoftClosed` with `adjustment_allowed = true`, and
  every requested purpose is valid.
- **Business errors (GNL published catalogue):** GNL-E-009 period not found or does not accept the
  posting; GNL-E-005 account purpose not mapped; GNL-E-008 required dimension missing from the mapping.
- **Idempotency:** `request_id` is unique per caller; a replay returns the same response and changes
  nothing.
- **Timing:** Before commit; the response is valid only for the stated `valid_until`. A commit after
  expiry re-requests validation.
- **Standalone stub:** A local period and mapping table returns `Open` for any date inside a configured
  open range and maps every purpose to a deterministic test account. It returns `Closed` for dates
  before the configured lock date; the module must then block commit.
- **Data ownership:** The module stores only the response and the mapping snapshot used for the
  posting; it never writes GNL periods or accounts.
- **Conformance scenarios:**
  1. Open period, all purposes mapped → validation passes and commit is enabled.
  2. Closed period → response `Closed`; commit blocked with PYR-E-031 and no journal attempted.
  3. Unmapped purpose → response lists the invalid purpose; commit blocked before any journal is sent.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-PYR-HRS-01 — Employee, compensation, leave and time feed (v1.0.0)

- **Direction:** Inbound (HRS → this module).
- **Dependency:** Optional.
- **Owner:** HRS module; this module consumes and snapshots.
- **Purpose:** Supply employee identity and status, approved compensation changes, and approved time
  and leave without manual entry.
- **Trigger:** On hire, change, termination, leave approval, time approval, and a daily reconciliation
  feed.
- **Request (batch):**

```json
{
  "feed_batch_id": "uuid",
  "sequence": 1042,
  "sent_at": "2026-06-18T09:00:00+00:00",
  "records": [
    {"record_id": "uuid", "record_type": "EMPLOYEE",
     "employee": {"employee_id": "uuid", "legal_entity_id": "uuid", "hire_date": "2026-04-13",
                  "status": "Active", "department_id": "uuid", "pay_group_id": "uuid"}},
    {"record_id": "uuid", "record_type": "COMPENSATION",
     "compensation": {"employee_id": "uuid", "effective_date": "2026-04-01",
                      "base_amount": {"amount": "5200.00", "currency": "GBP"},
                      "frequency": "MONTHLY", "approval_reference": "HRS-2026-0117"}},
    {"record_id": "uuid", "record_type": "LEAVE",
     "leave": {"employee_id": "uuid", "leave_type": "ANNUAL", "start_date": "2026-06-15",
               "end_date": "2026-06-16", "quantity": "2.0", "unit": "DAYS", "paid": true,
               "approval_reference": "LV-2026-0441"}}
  ]
}
```

- **Response:**

```json
{"feed_batch_id": "uuid", "accepted": 2, "rejected": 1,
 "errors": [{"record_id": "uuid", "code": "PYR-E-014", "message": "Employee has no pay group."}]}
```

- **Success result:** Every record accepted, or partial acceptance with per-record errors; accepted
  records are available to the next calculation.
- **Business errors:** PYR-E-012 duplicate record; PYR-E-014 unknown or inactive employee; PYR-E-018
  invalid element reference; PYR-E-023 negative quantity without approval.
- **Idempotency:** `record_id` is unique; replaying a batch returns the original result and creates no
  duplicates. `sequence` increases monotonically; a lower sequence is rejected as stale.
- **Timing:** Records must arrive before the period input cut-off to affect that period; later records
  become arrears.
- **Standalone stub:** A file-import adapter accepts the same JSON and CSV shapes, records the batch,
  and returns the same response. No HRS module is required.
- **Data ownership:** The module stores its own snapshots and payroll records; it never writes HRS
  employee, compensation or leave data.
- **Conformance scenarios:**
  1. Valid batch → records accepted, employee appears in the next validation.
  2. Duplicate `record_id` replay → accepted count unchanged, no duplicate input.
  3. Employee terminated with a future date → employee remains payable to that date and a final-pay
     task is created.

#### EXT-PYR-TAX-01 — Statutory parameter feed (v1.0.0)

- **Direction:** Inbound (external statutory service → this module).
- **Dependency:** Optional.
- **Owner:** External statutory rule service; this module consumes and approves locally.
- **Purpose:** Deliver jurisdiction parameter sets (bands, rates, floors, caps, deadlines) as candidate
  `TaxTable` and `SocialInsuranceScheme` versions.
- **Trigger:** Publication by the service, at least 30 days before the effective date.
- **Request:** `parameter_set_code`, `jurisdiction_code`, `tax_year`, `effective_from`,
  `effective_to`, `payload` (bands, rates, floors, caps, deadlines), `source_reference`,
  `published_at`.
- **Response:** `accepted`, `created_draft_ids[]`, `validation_errors[]`.
- **Success result:** Draft tables are created locally and must be approved under §9.2 before use.
- **Business errors:** PYR-E-011 invalid or overlapping parameter set; PYR-E-009 malformed band.
- **Idempotency:** `parameter_set_code` + `tax_year` + `version` is unique; a replay returns the
  existing draft.
- **Timing:** Before the effective date; a parameter set received after the first affected run is
  applied prospectively under the correction procedure.
- **Standalone stub:** A manual parameter-entry facility accepts the same payload and creates the
  same drafts. Manual entry is a first-class mode, not a temporary workaround.
- **Data ownership:** The module owns the approved local copies; the service owns the publication.
- **Conformance scenarios:**
  1. Valid set → draft created, approval required, calculation blocked until approved.
  2. Overlapping effective dates → rejected; existing approved table unchanged.
  3. Replay of the same publication → no second draft, original reference returned.

### 7.3 Provided Outbound Interfaces

#### EXT-PYR-GNL-01 — Post payroll journal (v1.0.0)

- **Direction:** Outbound request (this module → GNL).
- **Dependency:** Required.
- **Owner:** GNL module (accepts and validates journals).
- **Purpose:** Record the accounting consequence of a committed run, a payment, a remittance, an
  accrual, a reversal, or a foreign-exchange settlement.
- **Trigger:** Run commit, payment settlement, remittance, accrual posting, reversal, or FX
  settlement.
- **Request:** `JournalEntry` per §7.6.1, with `source_module = "PYR"`, `source_event_id` unique per
  ledger and entry type, and lines carrying account purposes.
- **Success result:** Journal accepted with `journal_id` and status `Posted`; the module stores the ID
  on `PayrollPosting` and on the run.
- **Business errors (GNL published catalogue):** GNL-E-009 period does not accept the posting; GNL-E-001
  debits do not equal credits; GNL-E-005 account purpose unmapped; GNL-E-002 account invalid; GNL-E-004
  duplicate `source_event_id` with different content.
- **Idempotency:** `source_event_id` is unique per ledger; a replay returns the original journal and
  posts nothing new. A replay with different content is rejected as a conflict (GNL-E-004).
- **Timing:** Synchronously before the run is reported as committed. If the ledger rejects, the run
  remains `Approved`, the error is recorded, and the actor is informed with a business message.
- **Standalone stub:** Accepts any balanced journal whose purposes exist in a local stub chart, stores
  it, returns a deterministic journal ID, rejects duplicates and closed periods, and exposes the stored
  journal for reconciliation. The stub also enforces debit = credit.
- **Data ownership:** GNL owns journals; this module stores the journal ID, the request payload, the
  acceptance result, and never edits a posted journal.
- **Conformance scenarios:**
  1. Balanced journal, open period → accepted once; replay returns the same journal ID.
  2. Closed period → rejected with GNL-E-009; run remains Approved; no partial posting.
  3. Unbalanced journal → rejected with GNL-E-001; nothing is stored as posted.

#### EXT-PYR-CSB-01 — Net-pay payment execution (v1.0.0)

- **Direction:** Outbound request (this module → CSB).
- **Dependency:** Optional.
- **Owner:** CSB module (executes and confirms).
- **Purpose:** Ask for execution of net-pay payments by bank transfer and receive settlement, rejection
  and return results.
- **Trigger:** Payment instructions approved and a bank file is ready.
- **Request:**

```json
{
  "payment_batch_reference": "PYR-PAY-2026-06-001",
  "legal_entity_id": "uuid",
  "bank_account_ref": "uuid",
  "currency": "GBP",
  "value_date": "2026-06-25",
  "control_total": {"record_count": 25, "amount": "88871.25"},
  "payments": [
    {"payment_instruction_id": "uuid", "employee_id": "uuid", "amount": "3554.83",
     "payee_name": "A. Example", "bank_account_ref": "uuid", "reference": "SAL 2026-06"}
  ]
}
```

- **Response:** `payment_batch_reference`, `status` (`Accepted|Rejected|PartiallyAccepted`),
  `accepted_count`, `rejected[]` with `payment_instruction_id` and `reason_code`.
- **Success result:** Batch accepted; the module moves instructions to `SentToBank` and awaits results.
- **Business errors (CSB published catalogue):** CSB-E-001 bank account is not open; CSB-E-015 insufficient
  available balance; CSB-E-003 invalid payee account data; CSB-E-014 control total or instruction data
  inconsistent.
- **Idempotency:** `payment_batch_reference` is unique; a replay returns the original batch result.
- **Timing:** Before the value date, allowing the bank's cut-off.
- **Standalone stub:** Writes a payment file to a configured location, records a manual confirmation,
  and returns `Accepted`. Manual confirmation of settlement uses the same `PaymentResult` shape.
- **Data ownership:** CSB owns bank execution and bank statements; this module owns the instruction and
  the payee snapshot.
- **Conformance scenarios:**
  1. Accepted batch → instructions move to SentToBank; settlement result later sets Settled.
  2. Blocked bank account → whole batch rejected with CSB-E-001; instructions remain Approved.
  3. Replay of the same batch reference → no duplicate payment; original result returned.

#### EXT-PYR-MCR-01 — Exchange-rate lookup (v1.0.0)

- **Direction:** Outbound request (this module → MCR).
- **Dependency:** Optional.
- **Owner:** MCR module.
- **Purpose:** Obtain an approved rate to convert payroll amounts to the ledger functional currency.
- **Trigger:** Commit, payment and remittance when the payroll currency differs from the functional
  currency.
- **Request:** `from_currency`, `to_currency`, `rate_type` (`SPOT` default), `effective_date`,
  `legal_entity_id`.
- **Response:** `rate`, `rate_type`, `effective_date`, `source`, `status`, `rate_id`.
- **Success result:** An approved rate for the date; the module stores the rate on the posting.
- **Business errors (MCR published catalogue):** MCR-E-004 no eligible rate for the pair, type, and date;
  MCR-E-006 rate not approved or published; MCR-E-003 currency not active on the date.
- **Idempotency:** Read-only; repeated lookups for the same key return the same rate.
- **Timing:** At commit and at payment; a different rate at payment creates a realized difference.
- **Standalone stub:** Returns a configured fixed rate per currency pair and date range, or refuses
  with MCR-E-004 when no rate is configured. A manually approved rate may be entered and is marked
  `source = MANUAL`.
- **Data ownership:** MCR owns rates; this module stores the rate used as evidence.
- **Conformance scenarios:**
  1. Rate available → conversion applied and rate stored.
  2. No rate → commit blocked with PYR-E-046.
  3. Rate changed between commit and payment → realized FX difference posted under §7.6.

#### EXT-PYR-FAS-01 — Labor-capitalization advice (v1.0.0)

- **Direction:** Outbound request (this module → FAS).
- **Dependency:** Optional.
- **Owner:** FAS module.
- **Purpose:** Inform FAS of payroll labor cost that qualifies for capitalization on a constructed or
  internally developed asset.
- **Trigger:** Period close, for employees whose cost allocation includes an asset-related project
  flagged for capitalization.
- **Request:** `advice_id`, `legal_entity_id`, `asset_reference` or `project_id`, `period_id`,
  `currency`, `labor_cost_amount`, `employer_cost_amount`, `hours`, `dimensions`, `evidence_ref`.
- **Response:** `accepted`, `capitalization_reference`, `rejected_reason`.
- **Success result:** FAS records the advice; payroll keeps the cost in expense until FAS capitalizes.
- **Business errors (FAS published catalogue):** FAS-E-009 asset or book state does not permit
  capitalization; FAS-E-004 cost below the capitalization threshold without an approved override;
  FAS-E-010 target period does not accept the posting.
- **Idempotency:** `advice_id` is unique; a replay returns the original result.
- **Timing:** At period close, before the ledger period is closed.
- **Standalone stub:** Records the advice locally and returns `accepted` with a stub reference; the
  cost remains in payroll expense and the advice is exportable.
- **Data ownership:** FAS owns the asset and capitalization decision; this module owns the labor cost
  evidence.
- **Conformance scenarios:**
  1. Valid advice → accepted; no payroll journal change.
  2. Asset not capitalizable → rejected; cost stays in expense and the rejection is reported.
  3. Replay → no duplicate capitalization advice.

#### EXT-PYR-BNK-01 — Payment file exchange (v1.0.0)

- **Direction:** Outbound file and inbound acknowledgement (this module ↔ external bank, directly or
  through CSB).
- **Dependency:** Optional.
- **Owner:** External bank (format and acceptance); this module produces the file.
- **Purpose:** Deliver payment instructions in the bank's agreed format with control totals, and
  receive acceptance or rejection.
- **Trigger:** Bank file release.
- **Request:** File header (format code, creation date, bank account, currency, value date, record
  count, control total), detail records (payee, account, amount, reference), trailer (record count,
  control total, hash).
- **Response:** Acknowledgement with `file_reference`, `status`, `accepted_count`, `rejected_count`,
  `reason_code`.
- **Success result:** Bank accepts the file; instructions move to `SentToBank`.
- **Business errors:** PYR-E-042 control total mismatch; PYR-E-043 release by generator; bank rejection
  codes recorded on `PaymentResult`.
- **Idempotency:** `file_reference` is unique; the bank rejects a duplicate file reference.
- **Timing:** Before the bank cut-off on the value date minus the clearing lead time.
- **Standalone stub:** Writes the file to a local outbox and returns an acknowledgement after manual
  confirmation; the file remains releasable for manual upload.
- **Data ownership:** The bank owns execution; this module owns the instruction, the file and the
  control totals.
- **Conformance scenarios:**
  1. Accepted file → instructions SentToBank; control totals recorded.
  2. Rejected file → instructions return to Approved, reason recorded, no payment.
  3. Duplicate file reference → bank rejects; the module does not resend automatically.

### 7.4 Published Events

All events are business facts in the past tense, versioned, with a stable `event_id`. Consumers must
be idempotent by `event_id` and tolerate unknown optional fields. Ordering is per `key`. A duplicate
delivery is ignored; an out-of-order delivery is applied only if it does not contradict a later state.

#### evt.pyr.run.calculated — v1.0.0

```json
{
  "event": "evt.pyr.run.calculated",
  "version": "1.0.0",
  "trigger": "A payroll run reaches Calculated",
  "key": "legal_entity_id + payroll_run_id + calculation_version",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "pay_group_id": "uuid", "period_id": "uuid", "period_start": "2026-06-01",
    "period_end": "2026-06-30", "calculation_version": 1,
    "employee_count": 1, "gross_total": {"amount": "5000.00", "currency": "GBP"},
    "net_total": {"amount": "3554.83", "currency": "GBP"},
    "calculated_at": "2026-06-22T10:15:00+00:00"
  },
  "consumers": ["approval workflow", "reporting"]
}
```

#### evt.pyr.run.approved — v1.0.0

```json
{
  "event": "evt.pyr.run.approved",
  "version": "1.0.0",
  "trigger": "An authorized approver approves a calculated run",
  "key": "legal_entity_id + payroll_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "calculation_version": 1, "approved_by": "uuid", "approved_at": "2026-06-22T11:00:00+00:00"
  },
  "consumers": ["GNL (view)", "CSB (view)"]
}
```

#### evt.pyr.run.committed — v1.0.0

```json
{
  "event": "evt.pyr.run.committed",
  "version": "1.0.0",
  "trigger": "A run is committed and its journal accepted",
  "key": "legal_entity_id + payroll_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "journal_id": "uuid", "pay_date": "2026-06-25",
    "net_total": {"amount": "3554.83", "currency": "GBP"},
    "gross_total": {"amount": "5000.00", "currency": "GBP"},
    "employee_count": 1, "committed_at": "2026-06-22T12:00:00+00:00"
  },
  "consumers": ["GNL", "CSB", "MCR"]
}
```

#### evt.pyr.run.paid — v1.0.0

```json
{
  "event": "evt.pyr.run.paid",
  "version": "1.0.0",
  "trigger": "Every payment instruction of a run is Settled, or a manual payment is evidenced",
  "key": "legal_entity_id + payroll_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "payment_date": "2026-06-25",
    "payment_total": {"amount": "3554.83", "currency": "GBP"},
    "settled_count": 1, "returned_count": 0
  },
  "consumers": ["GNL", "CSB", "reporting"]
}
```

#### evt.pyr.run.reversed — v1.0.0

```json
{
  "event": "evt.pyr.run.reversed",
  "version": "1.0.0",
  "trigger": "A committed or paid run is reversed",
  "key": "legal_entity_id + payroll_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "reversal_journal_id": "uuid", "reversal_run_id": "uuid",
    "reason": "incorrect bonus amount", "reversed_at": "2026-07-02T09:00:00+00:00"
  },
  "consumers": ["GNL", "CSB", "reporting"]
}
```

#### evt.pyr.payslip.issued — v1.0.0

```json
{
  "event": "evt.pyr.payslip.issued",
  "version": "1.0.0",
  "trigger": "A payslip is issued for a committed run",
  "key": "legal_entity_id + employee_id + payslip_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payslip_id": "uuid", "payslip_number": "PS-2026-06-0001",
    "employee_id": "uuid", "payroll_run_id": "uuid", "legal_entity_id": "uuid",
    "period_end": "2026-06-30",
    "net_amount": {"amount": "3554.83", "currency": "GBP"},
    "issued_at": "2026-06-22T12:01:00+00:00"
  },
  "consumers": ["HRS (view)", "employee portal"]
}
```

#### evt.pyr.payment.returned — v1.0.0

```json
{
  "event": "evt.pyr.payment.returned",
  "version": "1.0.0",
  "trigger": "A bank returns a settled or attempted net-pay payment",
  "key": "legal_entity_id + payment_instruction_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid", "payment_instruction_id": "uuid", "payroll_run_id": "uuid",
    "employee_id": "uuid", "legal_entity_id": "uuid",
    "amount": {"amount": "3554.83", "currency": "GBP"},
    "return_date": "2026-06-27", "reason_code": "ACCOUNT_CLOSED"
  },
  "consumers": ["CSB", "GNL", "HRS (view)"]
}
```

### 7.5 Consumed Events

| Event | Trigger | Fields relied on | Ordering key | Idempotency key |
|---|---|---|---|---|
| `evt.hrs.employee.hired` | HRS records a hire | `employee_id`, `legal_entity_id`, `hire_date`, `pay_group_id`, `status` | `legal_entity_id` | `event_id` |
| `evt.hrs.employee.changed` | HRS changes an employee attribute | `employee_id`, `change_type`, `effective_date`, `changed_fields[]`, `change_sequence` | `legal_entity_id` | `event_id` |
| `evt.hrs.employee.terminated` | HRS records a termination | `employee_id`, `termination_date`, `reason`, `final_pay_required` | `legal_entity_id` | `event_id` |
| `evt.hrs.leave.approved` | HRS approves leave | `employee_id`, `leave_type`, `start_date`, `end_date`, `paid`, `approval_reference` | `legal_entity_id` | `event_id` |
| `evt.hrs.compensation.changed` | HRS approves a compensation change | `employee_id`, `effective_date`, `new_compensation`, `approval_reference` | `legal_entity_id` | `event_id` |
| `evt.mcr.rate.published` | MCR publishes a rate | `from_currency`, `to_currency`, `rate_type`, `effective_date`, `rate` | `from+to+type` | `event_id` |
| `evt.gnl.period.status_changed` | GNL changes a period status | `ledger_id`, `period_id`, `from_status`, `to_status`, `effective_at` | `ledger_id` | `event_id` |
| `evt.csb.payment.settled` | CSB settles a payment | `payment_reference`, `amount`, `value_date`, `status`, `bank_reference` | `bank_account_id` | `event_id` |

| Event | Version | Producer | Behavior on receipt | Duplicate | Out-of-order | Unknown |
|---|---|---|---|---|---|---|
| `evt.hrs.employee.hired` | 1.0.0 | HRS | Create or update the employee view; create a draft pay-data task; include from hire date. | Ignored by `event_id`. | Applied by `effective_date`; an older hire after a termination is reconciled manually. | Logged and ignored. |
| `evt.hrs.employee.changed` | 1.0.0 | HRS | Update the employee view fields listed in `changed_fields`; snapshot at next calculation. | Ignored by `event_id`. | Applied only if newer than the stored `change_sequence`. | Logged and ignored. |
| `evt.hrs.employee.terminated` | 1.0.0 | HRS | Set the termination date, create a final-pay task, and exclude the employee after the termination date. | Ignored by `event_id`. | A later termination date replaces an earlier one; an earlier date never rewrites a committed final pay. | Logged and ignored. |
| `evt.hrs.leave.approved` | 1.0.0 | HRS | Create or update a leave input if within the cut-off; otherwise queue as arrears. | Ignored by `event_id`; duplicate leave references rejected. | Applied by leave dates; a cancelled approval reverses the input if not yet applied. | Logged and ignored. |
| `evt.hrs.compensation.changed` | 1.0.0 | HRS | Create an effective-dated pay-data version; trigger retro evaluation when the effective date is in the past. | Ignored by `event_id`. | Applied by `effective_date`; the newest approval wins. | Logged and ignored. |
| `evt.mcr.rate.published` | 1.0.0 | MCR | Invalidate cached rates for the currency pair and date; use from the next posting. | Ignored by `event_id`. | Applied by `effective_date`; an older rate never replaces a newer one for the same date. | Logged and ignored. |
| `evt.gnl.period.status_changed` | 1.0.0 | GNL | Update the local period status; block or allow commits and remittances. | Ignored by `event_id`. | Applied by `effective_at`; the latest status wins, but a Closed period cannot be reopened by a stale event. | Logged and ignored. |
| `evt.csb.payment.settled` | 1.0.0 | CSB | Record a `PaymentResult` for the referenced instruction and update its status. | Ignored by `event_id` and by `payment_result` reference. | Applied by `value_date`; a settlement after a return is rejected as contradictory. | Logged and ignored. |

All consumed events carry the producer's `event_id`, `occurred_at`, and the business identifiers used
above. The module stores the last processed `event_id` per producer and per key. For
`evt.csb.payment.settled`, the fields relied on are `payment_reference` (carrying the
`payment_instruction_id`), `amount`, `value_date`, `status`, and `bank_reference`; a settlement for an
unknown instruction is rejected and reported, never matched by amount alone.

### 7.6 General Ledger Posting Contract

Payroll is the only module that posts payroll expense, payroll liabilities and payroll payment
entries. It posts no supplier, customer, asset or bank-statement entries. Every journal below is
complete: debits equal credits at the stated precision.

#### 7.6.1 Journal envelope

```json
{
  "journal_id": "assigned by GNL",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-06-30",
  "document_date": "2026-06-30",
  "period_id": "uuid",
  "source_module": "PYR",
  "source_document_type": "PAYROLL_RUN",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Payroll June 2026 — PG-UK-MONTHLY",
  "transaction_currency": "GBP",
  "lines": [
    {
      "line_no": 1,
      "account_code": "610100",
      "account_purpose": "PAYROLL_EXPENSE",
      "debit": "5000.00",
      "credit": "0.00",
      "currency": "GBP",
      "transaction_amount": "5000.00",
      "exchange_rate": "1.000000",
      "dimensions": {"cost_center": "CC-100", "project": null},
      "partner_id": null,
      "tax_code": null,
      "memo": "Basic pay — element BASIC"
    }
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

Rules for the envelope *(shared definition, locally restated)*:

1. Debits equal credits in the ledger functional currency, to the minor unit.
2. Each line carries exactly one `account_purpose` mapped by configuration to a valid account.
3. `source_event_id` is unique per ledger and entry type; a replay returns the original journal.
4. Only `Open` periods, or `SoftClosed` with adjustment authority, accept postings.
5. A posted journal is immutable; corrections are reversals or reclassification journals.
6. Dimension requirements are enforced per account; `cost_center` is mandatory for every expense line.
7. Transaction-currency amounts and rates are retained; functional amounts are rounded once per line.

#### 7.6.2 Account purposes

| Purpose | Normal side | Meaning | Required dimensions |
|---|---|---|---|
| `PAYROLL_EXPENSE` | Debit | Gross earnings expense by cost center, including leave pay, overtime, bonuses and notice pay. | cost_center |
| `PAYROLL_EMPLOYER_EXPENSE` | Debit | Employer social insurance, employer pension, levies and insurance. | cost_center |
| `PAYROLL_SEVERANCE_EXPENSE` | Debit | Severance, gratuity and end-of-service benefit cost. | cost_center |
| `PAYROLL_PAYABLE` | Credit | Net pay payable to employees. | none |
| `PAYROLL_TAX_PAYABLE` | Credit | Income tax withheld, payable to the authority. | none |
| `SOCIAL_INSURANCE_PAYABLE` | Credit | Employee and employer social-insurance contributions payable. | none |
| `BENEFIT_PAYABLE` | Credit | Pension, medical and other benefit contributions payable to providers. | none |
| `GARNISHMENT_PAYABLE` | Credit | Court and authority orders withheld, payable to the remittance target. | none |
| `EMPLOYEE_LOAN_RECEIVABLE` | Debit | Employee loans and advances receivable; credited on recovery. | none |
| `PAYROLL_CLEARING` | Debit/Credit | Net pay released but not yet confirmed by the bank; cleared on settlement. | none |
| `PAYROLL_ACCRUAL_LIABILITY` | Credit | Payroll cost accrued into the period before the pay date. | cost_center |
| `PAYROLL_UNCLAIMED_LIABILITY` | Credit | Pay not collected, held for the employee under the unclaimed rules. | none |
| `PAYROLL_ROUNDING` | Debit/Credit | Currency-conversion residual assigned by the rounding rule. | none |
| `FX_GAIN_REALIZED` | Credit | Realized gain on settlement of a foreign-currency payroll payable. | none |
| `FX_LOSS_REALIZED` | Debit | Realized loss on settlement of a foreign-currency payroll payable. | none |
| `BANK_MAIN` | Credit (payment) | Employer bank account when this module posts the bank leg (standalone or configured). | none |

`ROUNDING` may be used instead of `PAYROLL_ROUNDING` where the ledger's rounding policy is
ledger-wide; the module stores which purpose was used.

#### 7.6.3 Posting templates

| ID | Event | Debit | Credit | Amount basis | Dimensions | Timing |
|---|---|---|---|---|---|---|
| T1 | Run commit — gross expense | `PAYROLL_EXPENSE` | — | Each earning line, allocated by cost split | cost_center, project | Commit |
| T2 | Run commit — employer contributions | `PAYROLL_EMPLOYER_EXPENSE` | — | Each employer contribution line | cost_center | Commit |
| T3 | Run commit — employee deductions | — | `PAYROLL_TAX_PAYABLE`, `SOCIAL_INSURANCE_PAYABLE`, `BENEFIT_PAYABLE`, `GARNISHMENT_PAYABLE`, `EMPLOYEE_LOAN_RECEIVABLE` | Each deduction and recovery line | none | Commit |
| T4 | Run commit — net payable | — | `PAYROLL_PAYABLE` | Run net total | none | Commit |
| T5 | Payment release | `PAYROLL_PAYABLE` | `PAYROLL_CLEARING` (CSB mode) or `BANK_MAIN` (PYR mode) | Settled or released instruction amount | none | Release/settlement |
| T6 | Reversal | Mirror of T1–T4 | Mirror of T1–T4 | Original amounts | Original dimensions | Reversal date rule |
| T7 | Accrual | `PAYROLL_EXPENSE`, `PAYROLL_EMPLOYER_EXPENSE` | `PAYROLL_ACCRUAL_LIABILITY` | Gross plus employer contributions | cost_center | Period end before pay date |
| T7R | Accrual reversal | `PAYROLL_ACCRUAL_LIABILITY` | `PAYROLL_EXPENSE`, `PAYROLL_EMPLOYER_EXPENSE` | Accrual amount | cost_center | First day of next period |
| T8 | Foreign-currency settlement | `PAYROLL_PAYABLE` | `BANK_MAIN` plus `FX_GAIN_REALIZED` or `FX_LOSS_REALIZED` | Functional amount at settlement rate | none | Settlement |
| T9 | Termination settlement | `PAYROLL_SEVERANCE_EXPENSE`, `PAYROLL_EXPENSE` | `PAYROLL_PAYABLE`, `EMPLOYEE_LOAN_RECEIVABLE` | Settlement components | cost_center | Final run commit |
| T10 | Statutory/benefit remittance | Liability purpose | `BANK_MAIN` or `PAYROLL_CLEARING` | Remitted amount | none | Remittance |
| T11 | Unclaimed pay | `PAYROLL_PAYABLE` | `PAYROLL_UNCLAIMED_LIABILITY` | Unclaimed amount | none | Aging trigger |
| T12 | Rounding residual | `PAYROLL_ROUNDING` (debit residual) | `PAYROLL_ROUNDING` (credit residual) | Conversion residual | none | With the journal that creates it |

T12 is one line, posted on whichever side balances the journal; only the applicable column is used.

#### 7.6.4 Worked commit journal (T1–T4)

Facts: pay group `PG-UK-MONTHLY`, period June 2026, one employee, GBP, functional currency GBP.
Gross 5,000.00; pre-tax pension 250.00; income tax 852.67; employee social insurance 267.50; post-tax
medical 75.00; net 3,554.83; employer social insurance 687.45; employer pension 150.00; employer cost
5,837.45. Cost center `CC-100`.

| Line | Purpose | Debit | Credit | Memo |
|---|---|---|---|---|
| 1 | `PAYROLL_EXPENSE` | 5,000.00 | | Gross earnings |
| 2 | `PAYROLL_EMPLOYER_EXPENSE` | 687.45 | | Employer social insurance |
| 3 | `PAYROLL_EMPLOYER_EXPENSE` | 150.00 | | Employer pension |
| 4 | `PAYROLL_PAYABLE` | | 3,554.83 | Net pay |
| 5 | `PAYROLL_TAX_PAYABLE` | | 852.67 | Income tax withheld |
| 6 | `SOCIAL_INSURANCE_PAYABLE` | | 954.95 | Employee 267.50 + employer 687.45 |
| 7 | `BENEFIT_PAYABLE` | | 400.00 | Employee 250.00 + employer 150.00 pension |
| 8 | `BENEFIT_PAYABLE` | | 75.00 | Medical plan |
| | **Total** | **5,837.45** | **5,837.45** | |

If the employee's cost split were 60% to `CC-100` and 40% to `CC-200`, line 1 would become two lines of
3,000.00 and 2,000.00 with the same total, and the journal would still balance at 5,837.45.

#### 7.6.5 Payment, remittance and recovery postings

| Event | Debit | Credit | Amount |
|---|---|---|---|
| Net pay released (CSB mode) | `PAYROLL_PAYABLE` | `PAYROLL_CLEARING` | 3,554.83 |
| Net pay settled (PYR mode) | `PAYROLL_PAYABLE` | `BANK_MAIN` | 3,554.83 |
| CSB clears the clearing account | `PAYROLL_CLEARING` | `BANK_MAIN` | 3,554.83 |
| Tax remitted | `PAYROLL_TAX_PAYABLE` | `BANK_MAIN` | 852.67 |
| Social insurance remitted | `SOCIAL_INSURANCE_PAYABLE` | `BANK_MAIN` | 954.95 |
| Benefits remitted | `BENEFIT_PAYABLE` | `BANK_MAIN` | 475.00 |
| Loan disbursed | `EMPLOYEE_LOAN_RECEIVABLE` | `BANK_MAIN` | Principal |
| Loan recovered through payroll | — | `EMPLOYEE_LOAN_RECEIVABLE` | Installment, included in T3 |
| Garnishment remitted | `GARNISHMENT_PAYABLE` | `BANK_MAIN` | Withheld amount |
| Payment returned | `BANK_MAIN` | `PAYROLL_PAYABLE` | Returned amount (reinstates liability) |
| Unclaimed pay | `PAYROLL_PAYABLE` | `PAYROLL_UNCLAIMED_LIABILITY` | Unclaimed amount |

When Cash and Bank is present, PYR posts only the first leg of each cash movement (credit
`PAYROLL_CLEARING`) and CSB posts the bank leg (`PAYROLL_CLEARING` → `BANK_MAIN`); the bank leg is posted
exactly once. When CSB is absent, PYR posts `BANK_MAIN` directly under the documented degraded mode. The two net-pay
rows are alternatives selected by the configured bank-posting owner; exactly one is used for a given
payment.

Loan recovery example: gross 5,000.00, employer contributions 837.45, loan installment 500.00,
employee deductions otherwise unchanged. Debits 5,837.45; credits net payable 3,054.83 + tax 852.67 +
social insurance 954.95 + pension 400.00 + medical 75.00 + loan receivable 500.00 = 5,837.45. The
employee receives 3,054.83.

#### 7.6.6 Reversal posting (T6)

A reversal mirrors every line of the original journal, references `reverses_journal_id`, and uses the
configured reversal date rule (same period, next open period, or a specified date). For the worked
commit journal the reversal is:

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `PAYROLL_PAYABLE` | 3,554.83 | |
| 2 | `PAYROLL_TAX_PAYABLE` | 852.67 | |
| 3 | `SOCIAL_INSURANCE_PAYABLE` | 954.95 | |
| 4 | `BENEFIT_PAYABLE` | 400.00 | |
| 5 | `BENEFIT_PAYABLE` | 75.00 | |
| 6 | `PAYROLL_EXPENSE` | | 5,000.00 |
| 7 | `PAYROLL_EMPLOYER_EXPENSE` | | 687.45 |
| 8 | `PAYROLL_EMPLOYER_EXPENSE` | | 150.00 |
| | **Total** | **5,837.45** | **5,837.45** |

A reversal of a paid run also creates a recovery receivable for the net pay already paid; the recovery
is posted when the amount is received or deducted, not at reversal.

#### 7.6.7 Accrual and accrual reversal (T7, T7R)

When a period ends before the pay date, the cost is accrued so the expense falls in the period that
was worked. Accrual uses gross pay plus employer contributions; deductions are not accrued because the
liability to the authority arises on payment.

| Event | Debit | Credit | Amount |
|---|---|---|---|
| Accrual at period end | `PAYROLL_EXPENSE` 5,000.00; `PAYROLL_EMPLOYER_EXPENSE` 837.45 | `PAYROLL_ACCRUAL_LIABILITY` | 5,837.45 |
| Reversal next period day 1 | `PAYROLL_ACCRUAL_LIABILITY` 5,837.45 | `PAYROLL_EXPENSE` 5,000.00; `PAYROLL_EMPLOYER_EXPENSE` 837.45 | 5,837.45 |

The reversal is mandatory before the actual commit journal for the same cost, so the expense is
recognized once. If the pay date falls in the same period, no accrual is posted.

#### 7.6.8 Foreign-currency posting (T8)

Payroll in EUR, ledger functional currency GBP. Net payable EUR 3,554.83 committed at 0.8500 and paid
at 0.8420:

| Event | Debit (GBP) | Credit (GBP) | Amount basis |
|---|---|---|---|
| Commit payable | — | `PAYROLL_PAYABLE` 3,021.61 | 3,554.83 × 0.8500 = 3,021.6055 → 3,021.61 |
| Settle payable | `PAYROLL_PAYABLE` 3,021.61 | `BANK_MAIN` 2,993.17 | 3,554.83 × 0.8420 = 2,993.16686 → 2,993.17 |
| Realized gain | — | `FX_GAIN_REALIZED` 28.44 | 3,021.61 − 2,993.17 |

Debits 3,021.61; credits 2,993.17 + 28.44 = 3,021.61. No unrealized revaluation is posted by payroll;
open payroll liabilities in foreign currency are revalued by the currency process, not here.

Rounding residual example: two expense lines of EUR 1,000.00 each at 0.8123456 → 812.3456 each,
rounded to 812.35, total 1,624.70; the document total rounds to 1,624.69. The 0.01 difference is
credited to `PAYROLL_ROUNDING`: debits 1,624.70; credits 1,624.69 + 0.01.

#### 7.6.9 Termination settlement posting (T9)

Using the UAE settlement example, functional currency AED:

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `PAYROLL_SEVERANCE_EXPENSE` | 57,000.00 | |
| 2 | `PAYROLL_EXPENSE` (leave payout) | 7,200.00 | |
| 3 | `PAYROLL_EXPENSE` (notice pay) | 12,000.00 | |
| 4 | `PAYROLL_PAYABLE` | | 73,200.00 |
| 5 | `EMPLOYEE_LOAN_RECEIVABLE` | | 3,000.00 |
| | **Total** | **76,200.00** | **76,200.00** |

#### 7.6.10 Period, rounding, idempotency and rejection rules

1. **Posting date:** the run's period end, unless the configured policy uses the pay date; the policy
   is fixed per ledger and stated on the posting record.
2. **Period selection:** the period containing the posting date; `SoftClosed` requires adjustment
   authority; `Closed` and `PermanentlyClosed` are rejected.
3. **Reversal period:** configured rule — same period, next open period, or a specified date. The rule
   is stored with the reversal and applied consistently.
4. **Rounding:** each line is rounded to functional minor units; any document-level residual is posted
   to `PAYROLL_ROUNDING` (or included in the largest line where the ledger policy says so). Payroll
   never posts an unlabelled balancing figure.
5. **Idempotency:** `source_event_id` = run ID + entry type + occurrence; replay returns the original
   journal. A different payload with the same key is rejected with GNL-E-004.
6. **Rejection:** a rejected journal leaves the run `Approved` and the payment instructions uncreated;
   the rejection code and message are stored on `PayrollPosting` and shown to the actor. Retry is
   allowed after correction; no partial journal exists.
7. **Control-account equality:** `PAYROLL_PAYABLE`, `PAYROLL_TAX_PAYABLE`, `SOCIAL_INSURANCE_PAYABLE`,
   `BENEFIT_PAYABLE`, `GARNISHMENT_PAYABLE` and `EMPLOYEE_LOAN_RECEIVABLE` balances must equal the
   payroll liability subledger at every period close.
8. **Dimensions:** expense and accrual lines require `cost_center`; project is required when the
   employee's allocation specifies one; a missing required dimension is rejected before posting.

### 7.7 Standalone and Degraded Modes

The module is usable with no peer except the ledger stub. The baseline standalone configuration is:
manual employee import, GNL journal stub, single currency, HRS and CSB disabled, statutory parameters
entered and approved locally, and manual confirmation of payment.

| Peer absent | Capability lost | What still works | How the actor is informed | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| **GNL** (Required) | No ledger posting; no authoritative period status | All payroll processing, payslips, liabilities, payment files and reports against the journal stub; reconciliation uses the stub ledger | Every run is marked "posted to local journal stub — not posted to the ledger"; the posting record is flagged as stub-posted, not as a ledger posting | Journal payloads, stub IDs and acceptance results; a replay posts them once the real ledger is available | **No.** The stub exists for development and acceptance; production requires a ledger. |
| **HRS** (Optional) | No automatic employee, compensation, leave or time feed | Manual employee import, local pay data maintenance, manual leave/time inputs with approval, full calculation and reporting | Validation reports state that employee data is manually maintained and give the last import date | Import batches, manual records and their approvals; enabling the HRS feed reconciles by `employee_id` and never overwrites payroll history | **Yes**, with the manual import control in PYR-BR-012. |
| **CSB** (Optional) | No bank execution or bank confirmation; no employer bank account feed | Payment instruction generation, bank file creation with control totals, manual confirmation of settlement, remittance tracking | Payment records are marked "manual payment — confirm settlement"; bank files remain available for manual release | Payment files, instruction statuses and manual confirmations; CSB can later confirm the same instructions without duplicate payment | **Yes**, as a manual-payment operation with dual control. |
| **MCR** (Optional) | No rate lookup, no multi-currency payroll | Single-currency payroll in the pay group currency when it equals the ledger functional currency; all calculations and reports | A pay group needing conversion is marked "no rate service — commit blocked"; single-currency groups are unaffected | Payroll amounts and the currency; conversion can be completed later when rates are available | **Yes for single currency.** Multi-currency requires MCR or approved manual rates; production with manual rates is permitted only where the jurisdiction allows a documented manual rate. |
| **FAS** (Optional) | No labor-capitalization advice | Full payroll; qualifying labor cost remains in payroll expense | The close report lists capitalization candidates that could not be advised | The advice payload is stored and exportable; FAS can accept it later | **Yes**, with the cost remaining in expense until capitalization. |
| **Statutory service** (Optional) | No automatic parameter publication | Manual creation and approval of `TaxTable` and `SocialInsuranceScheme` with effective dates, full calculation | Configuration records state "manually maintained parameter set" with source reference and approver | Approved parameter sets and their source references; a later publication is compared and versioned | **Yes.** Manual parameters are a first-class mode. |
| **Bank** (External) | No electronic acceptance | Bank file generation, control totals, manual upload, manual status entry | File status is "awaiting bank acknowledgement" | File, hash and totals; the acknowledgement can be recorded later | **Yes**, with manual release and confirmation. |

Degraded-mode rules:

1. A degraded mode is visible on every affected run; it never silently changes amounts.
2. Switching a peer on does not rewrite committed payroll. New data is effective-dated and reconciled
   by business key (`employee_id`, `payment_instruction_id`, `journal source_event_id`).
3. Production use of a degraded mode requires the alternate control stated in the table: manual
   import approval, dual control on manual payments, manual-rate approval, or manual parameter
   approval.
4. The GNL stub is never permitted in production; it exists only so that the module can be built,
   demonstrated and accepted before a ledger exists.

### 7.8 Contract Test Scenarios

Each scenario is executable against the stubs in §7.7. Expected results are business-observable.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| PYR-CT-001 | EXT-PYR-GNL-01 | Commit a balanced journal into an open period | Journal accepted once; `journal_id` stored; run Committed |
| PYR-CT-002 | EXT-PYR-GNL-01 | Replay the same `source_event_id` | Original `journal_id` returned; one journal exists |
| PYR-CT-003 | EXT-PYR-GNL-01 | Journal rejected because the period is closed | Run remains Approved; PYR-E-031 recorded; no payslip, liability or payment created |
| PYR-CT-004 | EXT-PYR-GNL-01 | Unbalanced journal (forced by a test mapping) | Rejected; nothing posted; error surfaced to the actor |
| PYR-CT-005 | EXT-PYR-GNL-02 | Validate an open period with all purposes mapped | Validation passes; commit enabled |
| PYR-CT-006 | EXT-PYR-GNL-02 | Validate a closed period | Validation fails; commit blocked before any journal is sent |
| PYR-CT-007 | EXT-PYR-GNL-02 | Validate with an unmapped purpose | The purpose is listed as invalid; commit blocked; mapping can be corrected and revalidated |
| PYR-CT-008 | EXT-PYR-HRS-01 | Import an employee, compensation change and leave record | Records accepted; employee included in the next validation |
| PYR-CT-009 | EXT-PYR-HRS-01 | Replay a batch with the same `record_id` | No duplicates; accepted count unchanged |
| PYR-CT-010 | EXT-PYR-HRS-01 | Send a stale `sequence` | Batch rejected as stale; stored data unchanged |
| PYR-CT-011 | EXT-PYR-CSB-01 | Submit an accepted payment batch | Instructions move to SentToBank; settlement result can be recorded |
| PYR-CT-012 | EXT-PYR-CSB-01 | Bank account blocked | Whole batch rejected with CSB-E-001; instructions remain Approved |
| PYR-CT-013 | EXT-PYR-CSB-01 | Replay the same batch reference | Original result returned; no duplicate payment |
| PYR-CT-014 | EXT-PYR-MCR-01 | Look up an approved rate | Rate returned and stored on the posting |
| PYR-CT-015 | EXT-PYR-MCR-01 | No rate for the commit date | Commit blocked with PYR-E-046 |
| PYR-CT-016 | EXT-PYR-MCR-01 | Rate changes between commit and payment | Realized gain or loss posted; payable cleared exactly |
| PYR-CT-017 | EXT-PYR-FAS-01 | Send a labor-capitalization advice | Accepted; payroll journal unchanged |
| PYR-CT-018 | EXT-PYR-FAS-01 | Asset not capitalizable | Rejected; cost remains in expense; rejection reported |
| PYR-CT-019 | EXT-PYR-FAS-01 | Replay the same `advice_id` | No duplicate advice; original result returned |
| PYR-CT-020 | EXT-PYR-TAX-01 | Receive a valid parameter set | Draft created; calculation blocked until approval |
| PYR-CT-021 | EXT-PYR-TAX-01 | Receive an overlapping parameter set | Rejected; approved table unchanged |
| PYR-CT-022 | EXT-PYR-TAX-01 | Replay a publication | No second draft; original reference returned |
| PYR-CT-023 | EXT-PYR-BNK-01 | Generate and release a file with control totals | File accepted; instructions SentToBank |
| PYR-CT-024 | EXT-PYR-BNK-01 | Control total mismatch | Release blocked with PYR-E-042; file not transmitted |
| PYR-CT-025 | EXT-PYR-BNK-01 | Same actor generates and releases | Release blocked with PYR-E-043 |
| PYR-CT-026 | Events | Publish `evt.pyr.run.committed` twice | Consumer receives one business effect; duplicate ignored by `event_id` |
| PYR-CT-027 | Events | Deliver `evt.csb.payment.settled` before `evt.pyr.run.paid` | Settlement recorded; run payment state derived from instructions, not event order |
| PYR-CT-028 | Full standalone | Run a complete monthly payroll with HRS and CSB disabled | Run calculated, committed to the GNL stub, payslips issued, manual payment confirmed, period closed |

---

## 8. Reports and Inquiries

Reports state the business question, grain, parameters, business columns, totals, drill-down target,
typical recipients and reconciliation purpose. Layout is out of scope.

### 8.1 PYR-RPT-001 — Payroll register

- **Question:** What was paid to each employee in this run, and how was net pay derived?
- **Grain:** One row per employee per run, with one detail row per pay element.
- **Parameters:** pay group, period, run, run type, employee, element type, cost center.
- **Columns:** employee, department, cost center, gross, each earning, each pre-tax deduction, taxable
  pay, tax, employee social insurance, each post-tax deduction, net pay, employer contributions,
  employer cost, payment method, status.
- **Totals:** gross, deductions, net, employer contributions, employer cost, headcount.
- **Drill-down:** run employee, payslip, element definition, calculation version.
- **Recipients:** Payroll Manager, Finance Controller, auditor.
- **Reconciliation:** gross − deductions = net and total net = payment instruction total.

### 8.2 PYR-RPT-002 — Gross-to-net reconciliation

- **Question:** Does the run reconcile from gross pay to net pay and to employer cost?
- **Grain:** One row per run, with control totals and difference lines.
- **Parameters:** legal entity, pay group, period, run.
- **Columns:** gross, pre-tax deductions, taxable pay, tax, employee social insurance, post-tax
  deductions, net, employer social insurance, other employer contributions, employer cost, employee
  count, expected net from instructions, difference.
- **Totals:** every control total, with a zero-difference indicator.
- **Drill-down:** employee results with non-zero difference; journal lines.
- **Recipients:** Payroll Specialist, Finance Controller.
- **Reconciliation:** the primary control report for PYR-INV-001 to PYR-INV-005.

### 8.3 PYR-RPT-003 — Payroll liability reconciliation

- **Question:** Do payroll liabilities equal what was withheld, paid and remitted?
- **Grain:** One row per liability account per period, with movement detail.
- **Parameters:** legal entity, ledger, period range, liability type, currency.
- **Columns:** opening balance, withheld in period, remitted in period, adjustments, closing balance,
  due date, overdue days, remittance reference.
- **Totals:** closing liability by type and in total; overdue total.
- **Drill-down:** liability movements, remittance records, paying runs.
- **Recipients:** Finance Controller, Tax Accountant, Treasury.
- **Reconciliation:** closing liability equals the ledger control account and PYR-INV-010.

### 8.4 PYR-RPT-004 — Employee year-to-date statement

- **Question:** What are the employee's year-to-date earnings, tax, contributions and balances?
- **Grain:** One row per employee per tax year, with element detail.
- **Parameters:** legal entity, pay group, tax year, employee, jurisdiction.
- **Columns:** gross, taxable, tax, employee and employer social insurance, deductions by type, net,
  employer cost, leave balances, loan balance, garnishment withheld to date.
- **Totals:** population totals by jurisdiction.
- **Drill-down:** payslips, element lines, year-end statement.
- **Recipients:** employee, Payroll Specialist, Tax Accountant.
- **Reconciliation:** equals the sum of committed, non-reversed runs; feeds year-end statements.

### 8.5 PYR-RPT-005 — Payslip register and distribution status

- **Question:** Which payslips were issued, superseded or voided, and were they delivered on time?
- **Grain:** One row per payslip.
- **Parameters:** pay group, period, employee, status, issue date range.
- **Columns:** payslip number, employee, period, issue date, required date, delivery method, status,
  net pay, superseded by.
- **Totals:** count by status; late-issue count.
- **Drill-down:** payslip, run employee.
- **Recipients:** Payroll Manager, HRS Liaison.
- **Reconciliation:** one Issued payslip per committed run employee.

### 8.6 PYR-RPT-006 — Bank file control report

- **Question:** Does each bank file reconcile to the payments it contains and to the run's net pay?
- **Grain:** One row per bank file, with per-instruction detail available.
- **Parameters:** pay group, run, value date, bank account, file status.
- **Columns:** file reference, bank account, currency, value date, record count, control total,
  recomputed detail total, difference, hash, generated by, released by, status.
- **Totals:** record count and amount; difference must be zero.
- **Drill-down:** payment instructions, results, run.
- **Recipients:** Payroll Specialist, Treasury/Bank Liaison, Finance Controller.
- **Reconciliation:** control total = sum of instructions = run net payable included in the file.

### 8.7 PYR-RPT-007 — Payment status and returns

- **Question:** Which payments are outstanding, settled, returned or reissued?
- **Grain:** One row per payment instruction.
- **Parameters:** pay group, value date range, status, method, employee, bank account.
- **Columns:** instruction, employee, amount, method, value date, status, bank reference, return
  reason, reissue reference, unclaimed since.
- **Totals:** settled, outstanding, returned, unclaimed amounts.
- **Drill-down:** payment results, run, payslip.
- **Recipients:** Treasury, Payroll Specialist.
- **Reconciliation:** settled + outstanding + returned = net payable for the population.

### 8.8 PYR-RPT-008 — Statutory tax summary

- **Question:** What tax was withheld and what must be filed for the period?
- **Grain:** One row per jurisdiction, tax year, period and filing status.
- **Parameters:** jurisdiction, tax year, period, pay group, filing status.
- **Columns:** taxable pay, tax withheld, credits, adjustments, prior-period corrections, total
  payable, employee count, due date, filing status.
- **Totals:** tax payable by jurisdiction.
- **Drill-down:** employee YTD, payslips, filing record.
- **Recipients:** Tax Accountant, Finance Controller.
- **Reconciliation:** equals `PAYROLL_TAX_PAYABLE` movement and the statutory report totals.

### 8.9 PYR-RPT-009 — Social insurance contribution report

- **Question:** What employee and employer contributions are due, by scheme and category?
- **Grain:** One row per scheme, category and period.
- **Parameters:** jurisdiction, scheme, period, pay group, category.
- **Columns:** contributory earnings, employee rate and amount, employer rate and amount, cap
  adjustments, total, employee count, due date.
- **Totals:** employee and employer contributions by scheme.
- **Drill-down:** employee contribution lines, scheme version.
- **Recipients:** Tax Accountant, Payroll Manager.
- **Reconciliation:** equals `SOCIAL_INSURANCE_PAYABLE` movement.

### 8.10 PYR-RPT-010 — Garnishment and remittance register

- **Question:** Which orders are active, what was withheld, and what must be remitted?
- **Grain:** One row per order per period.
- **Parameters:** employee, order type, authority, status, period.
- **Columns:** order reference, authority, priority, basis, opening withheld, withheld this period,
  total withheld, remaining, protected earnings, remittance target, remittance date, status.
- **Totals:** withheld and outstanding by authority.
- **Drill-down:** deduction line, remittance record.
- **Recipients:** Payroll Specialist, compliance officer.
- **Reconciliation:** withheld total = `GARNISHMENT_PAYABLE` balance plus remittances.

### 8.11 PYR-RPT-011 — Loan and advance balance report

- **Question:** What is owed by employees, and what will be recovered next period?
- **Grain:** One row per loan.
- **Parameters:** employee, loan type, status, disbursement date range.
- **Columns:** principal, disbursed date, rate, installment, paid installments, outstanding, next
  installment, arrears, status.
- **Totals:** outstanding by loan type.
- **Drill-down:** loan schedule, recovery lines.
- **Recipients:** Payroll Specialist, Finance Controller.
- **Reconciliation:** outstanding = `EMPLOYEE_LOAN_RECEIVABLE` balance.

### 8.12 PYR-RPT-012 — Retro pay and arrears register

- **Question:** What retroactive and arrears amounts were calculated, approved and paid?
- **Grain:** One row per retro adjustment or arrears item.
- **Parameters:** employee, origin period, element, status, applied run.
- **Columns:** employee, element, origin period, old rate, new rate, quantity, difference, tax method,
  approval, applied run, paid date.
- **Totals:** retro and arrears by element and origin period.
- **Drill-down:** adjustment, applied payslip.
- **Recipients:** Payroll Manager, Finance Controller.
- **Reconciliation:** each adjustment applied once; YTD movement equals the paid total.

### 8.13 PYR-RPT-013 — Labor distribution and cost allocation

- **Question:** How is payroll cost distributed across cost centers, projects and legal entities?
- **Grain:** One row per cost center, project and element type per period.
- **Parameters:** legal entity, period, cost center, project, element type, currency.
- **Columns:** gross, employer contributions, employer cost, headcount, hours, allocated amount,
  allocation percentage.
- **Totals:** employer cost by dimension; allocated total equals posted expense.
- **Drill-down:** employee allocation, journal lines.
- **Recipients:** Finance Controller, cost center owners.
- **Reconciliation:** allocated totals equal journal expense lines (PYR-INV-015).

### 8.14 PYR-RPT-014 — Payroll variance analysis

- **Question:** Why did payroll cost change against the prior period or the approved budget?
- **Grain:** One row per pay group and cost center with variance drivers.
- **Parameters:** period, comparison period or budget, pay group, cost center, driver.
- **Columns:** current cost, comparison cost, variance amount, variance percent, driver (headcount,
  rate, overtime, bonus, retro, employer contributions), explanation.
- **Totals:** total variance explained and unexplained.
- **Drill-down:** employee variance, element variance.
- **Recipients:** Payroll Manager, Finance Controller.
- **Reconciliation:** sum of drivers equals total variance; explained plus unexplained equals total.

### 8.15 PYR-RPT-015 — Validation and exception report

- **Question:** Which employees or inputs block or affect the run?
- **Grain:** One row per exception.
- **Parameters:** run, severity, error code, employee, owner.
- **Columns:** employee, exception code, severity, message, affected amount, owner, status, resolution.
- **Totals:** blocking and advisory counts.
- **Drill-down:** employee pay data, input, element.
- **Recipients:** Payroll Specialist, HRS Liaison.
- **Reconciliation:** every blocking exception cleared before commit.

### 8.16 PYR-RPT-016 — Unclaimed pay and stop-payment report

- **Question:** Which payments are unclaimed or stopped, and what liability remains?
- **Grain:** One row per payment instruction.
- **Parameters:** pay group, age, method, status, employee.
- **Columns:** instruction, employee, amount, method, value date, age, stop date, unclaimed since,
  liability account, claim reference.
- **Totals:** unclaimed liability, stopped amount, aged buckets.
- **Drill-down:** payment result, employee, liability posting.
- **Recipients:** Treasury, Payroll Manager.
- **Reconciliation:** unclaimed total equals `PAYROLL_UNCLAIMED_LIABILITY` balance.

### 8.17 PYR-RPT-017 — Payroll audit trail report

- **Question:** Who changed what payroll data, when, and with what approval?
- **Grain:** One row per audit event.
- **Parameters:** date range, actor, object type, object, action, reason.
- **Columns:** timestamp, actor, role, action, object, before summary, after summary, reason, approval
  reference.
- **Totals:** counts by action and actor.
- **Drill-down:** affected object.
- **Recipients:** auditor, Payroll Manager.
- **Reconciliation:** every committed run, reversal, payment and parameter change has an audit event.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| # | Capability A | Capability B | Risk controlled |
|---|---|---|---|
| 1 | Maintain employee pay data and pay rates | Approve pay-rate changes | Unauthorized pay increase |
| 2 | Maintain employee bank details | Approve or release payments | Payment diversion |
| 3 | Create and calculate a payroll run | Approve the run | Unreviewed payroll |
| 4 | Approve a run | Release the bank file | Unreviewed payment |
| 5 | Generate a bank file | Release the bank file | File substitution |
| 6 | Maintain pay elements, tax tables and schemes | Approve those parameters | Manipulated calculation |
| 7 | Record a manual or cash payment | Approve the manual payment | Fictitious payment |
| 8 | Reverse a committed or paid run | Approve the reversal | Concealed error or fraud |
| 9 | Prepare a payroll reconciliation | Sign off the reconciliation | Unreconciled liability |
| 10 | Maintain loans and garnishments | Approve write-offs or order cancellations | Unrecovered receivable |
| 11 | Import employee data manually | Approve the import batch | Ghost employees |
| 12 | Maintain cost allocation | Approve the payroll cost posting | Misstated cost |

The same actor may not hold both capabilities of a pair for the same object and period. Where the
organization is too small to separate duties, the compensating control is a documented second review by
the Finance Controller before commit, recorded as approval evidence.

### 9.2 Approval Matrix

| Object | Threshold | Approver | Delegation | Dual control |
|---|---|---|---|---|
| Regular payroll run | Any amount | Payroll Manager | Delegation to Payroll Approver with recorded reason | Second approval (Finance Controller) at or above the configured run threshold |
| Off-cycle run | Any amount | Payroll Manager | Not delegable | Finance Controller above the configured threshold |
| Correction or reversal | Any amount | Payroll Manager | Not delegable | Finance Controller for paid runs |
| Manual or cash payment | Any amount | Payroll Approver | Delegation allowed with reason | Second approval above the configured threshold |
| Bank-detail change | Any change | Payroll Approver | Not delegable | Waiting period before first use |
| Pay-rate change | Above 10.0% (default) | Payroll Manager | Delegation allowed | Second approval above 25.0% |
| Retro adjustment | Above 2,000.00 (default) | Payroll Approver | Delegation allowed | Finance Controller above 10,000.00 |
| Tax table and social-insurance scheme | Any new version | Tax Accountant | Not delegable | Payroll Manager approval before use |
| Loan write-off | Any amount | Finance Controller | Not delegable | Payroll Manager review |
| Statutory report filing | Any amount | Tax Accountant | Not delegable | Payroll Manager review |
| Period reopen | Any period | Payroll Manager | Not delegable | Finance Controller approval and audit reason |

Thresholds are configuration (PYR-CFG-004, PYR-CFG-005, PYR-CFG-014) and are stated in the module's
currency per legal entity. Approval evidence records actor, role, timestamp, policy, decision and
reason.

### 9.3 Audit Trail

Immutable facts retained:

1. Every change to employee pay data, tax profile, bank details, element definition, tax table and
   social-insurance scheme, with before and after summaries, actor, role, timestamp and reason.
2. Every run state transition with actor, timestamp, calculation version, totals and journal ID.
3. Every calculation input applied to a run, including the element versions, tax table version, scheme
   version, rates and proration basis.
4. Every approval decision, including delegation and rejection.
5. Every payment instruction, bank file, release, result, return and reissue.
6. Every reversal, correction, write-off and balance adjustment with reason and authority.
7. Every reconciliation with breaks, owners and resolutions.
8. Every statutory report, filing reference and correction.

Evidence is append-only; corrections are new records. Payroll data is accessible only to the roles in
§1.5 on a need-to-know basis; payslips are confidential to the employee and to payroll and audit roles.
Auditors can view evidence but cannot change payroll data.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Gross − deductions = net per employee and per run | Each calculation and commit | Zero | Block commit; correct the calculation |
| Run net total = payment instruction total | Each commit and file generation | Zero | Regenerate instructions or file |
| Bank file control total = detail total | Each file generation and release | Zero | Block release (PYR-E-042) |
| Payroll liability balance = ledger control account | Each period close | Zero except a documented rounding line | Investigate, post adjustment with evidence, escalate |
| Withheld = remitted + outstanding | Each remittance and period close | Zero | Escalate overdue; correct remittance |
| Year-to-date = sum of committed runs | Each commit and reversal | Zero | Reverse and recalculate |
| Payslip count = committed employees | Each run | Zero | Reissue missing payslips |
| Statutory report total = year-to-date balance | Each filing | Zero | Investigate before filing (PYR-E-048) |

Period controls:

1. A payroll period opens when its predecessor closes or on a configured open date. Inputs are
   accepted only while the period is `Open` and before the cut-off.
2. Closing requires every run Closed or Reversed, liabilities remitted or scheduled and a signed-off
   reconciliation (PYR-BR-040).
3. Reopening requires Payroll Manager authority and Finance Controller approval, a recorded reason,
   and is reported in the audit trail. Reopened periods accept adjustment runs only.
4. A closed tax year accepts changes only through the prior-year procedure; year-to-date balances for
   that year are immutable.
5. The ledger's period status governs posting. A payroll period may be open while the ledger period is
   closed; in that case commit is blocked (PYR-E-031).

### 9.5 Compliance and Retention

1. **Statutory records.** Payroll records, statutory reports, filings, remittance evidence and
   year-end statements are retained per jurisdiction. The retention period is configuration with a
   jurisdiction and effective date; the Tax Accountant confirms it.
2. **Illustrative retention defaults (configuration, not legal advice):** 6 years after the end of the
   tax year for `GB`; 4 years after the due date of the return for `US` federal employment-tax
   records; 5 years after the end of the employment for `AE`. These defaults must be confirmed and may
   be extended by legal hold.
3. **Legal hold.** A hold suspends deletion for named employees, periods or matters until released by
   the compliance authority; the hold and release are audited.
4. **Confidentiality.** Payroll data is restricted to payroll, finance and audit roles. Employee-facing
   access is limited to the employee's own payslips and year-end statements.
5. **Correction obligations.** Statutory corrections are filed through the jurisdiction's correction
   procedure; the original filing is never overwritten (PYR-BR-046).
6. **Record completeness.** For each committed run the module retains the calculation inputs,
   parameter versions, approvals, journal, payslips, payment evidence and reconciliation for the
   retention period, sufficient to reproduce the result without recalculation.
7. **Data minimization.** Only payroll-relevant employee data is stored; statutory identifiers are
   stored in masked form where the jurisdiction permits and full values are restricted to authorized
   roles.

### 9.6 Control Evidence by Lifecycle Step

| Step | Evidence | Retained by |
|---|---|---|
| Input capture | Input record, source reference, approval | Payroll input |
| Calculation | Calculation version, element and parameter versions, results | Run employee |
| Approval | Approval decision, actor, role, timestamp | Run |
| Commit | Journal ID, posting record, payslip issue records | PayrollPosting, Payslip |
| Payment | Instruction, payee snapshot, bank file, control totals, results | PaymentInstruction, BankFile |
| Remittance | Remittance record, reference, amount, date | Liability record |
| Reconciliation | Prepared and signed-off reconciliation, break resolutions | PayrollReconciliation |
| Filing | Report, filing reference, date, correction link | StatutoryReport |

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| PYR-CFG-001 | Default pay frequency | enum | MONTHLY | WEEKLY, BIWEEKLY, SEMI_MONTHLY, MONTHLY, ANNUAL | Legal entity | Frequency proposed for new pay groups | Immediate |
| PYR-CFG-002 | Default proration basis | enum | WORKING_DAYS | WORKING_DAYS, CALENDAR_DAYS, FIXED_30_DAY, ACTUAL_HOURS | Pay group | How part-period pay and unpaid absence are calculated | Immediate for new runs |
| PYR-CFG-003 | Proration denominator source | enum | CALENDAR_PERIOD | CALENDAR_PERIOD, COMPANY_WORKING_CALENDAR | Pay group | Whether the denominator follows the period or the company calendar | Immediate |
| PYR-CFG-004 | Run approval threshold | money | 100,000.00 | 0..100,000,000 | Legal entity, currency | Runs at or above require a second approver | Immediate |
| PYR-CFG-005 | Retro approval threshold | money | 2,000.00 | 0..1,000,000 | Legal entity | Retro adjustments at or above require approval | Immediate |
| PYR-CFG-006 | Pay-rate change approval threshold | percent | 10.0 | 0..100 | Legal entity | Pay changes above the percentage require approval | Immediate |
| PYR-CFG-007 | Bank-detail waiting period | int days | 5 | 0..30 | Legal entity | Days before new bank details may receive pay | Immediate |
| PYR-CFG-008 | Tax rounding mode | enum | HALF_UP | HALF_UP, HALF_EVEN, DOWN, UP | Jurisdiction | Statutory rounding of tax | From effective date of table |
| PYR-CFG-009 | Tax calculation method | enum | Table default | CUMULATIVE, NON_CUMULATIVE, ANNUALISED_CURRENT | Jurisdiction | Whether tax is recalculated on year-to-date pay | From effective date |
| PYR-CFG-010 | Social-insurance cap period | enum | PER_PERIOD | PER_PERIOD, ANNUAL | Scheme | Whether the cap applies per period or cumulatively | From effective date of scheme |
| PYR-CFG-011 | Negative-net policy | enum | CARRY_FORWARD | REJECT, CARRY_FORWARD, REDUCE_VOLUNTARY | Legal entity | How deductions above pay are handled | Immediate |
| PYR-CFG-012 | Minimum-wage check severity | enum | ADVISORY | ADVISORY, BLOCKING, OFF | Jurisdiction | Whether a below-minimum rate blocks commit | Immediate |
| PYR-CFG-013 | Payslip lead days | int days | 2 | −30..30 | Pay group | Deadline for issuing payslips before pay date | Immediate |
| PYR-CFG-014 | Manual payment approval threshold | money | 0.00 | 0..1,000,000 | Legal entity | Manual payments at or above require a second approver | Immediate |
| PYR-CFG-015 | Protected-earnings rule set | string | Jurisdiction default | Configured rule codes | Jurisdiction | Formula used for garnishment floors and limits | From effective date |
| PYR-CFG-016 | Unclaimed-pay aging period | int days | 90 | 30..365 | Legal entity | Days before unpaid amounts move to unclaimed liability | Immediate |
| PYR-CFG-017 | Bank file format | string | Bank-specific | Configured format codes | Bank account | Layout and control-total rules of the payment file | Immediate |
| PYR-CFG-018 | Cost allocation rounding residual | enum | LARGEST_LINE | LARGEST_LINE, ROUNDING_ACCOUNT | Legal entity | Where the allocation residual is assigned | Immediate |
| PYR-CFG-019 | Retro tax method | enum | CURRENT_PERIOD | CURRENT_PERIOD, PRIOR_PERIOD_ADJUSTMENT | Legal entity | How retro pay is taxed and reported | Immediate |
| PYR-CFG-020 | Overtime thresholds and multipliers | object | Jurisdiction default | Daily hours, weekly hours, multipliers, premiums | Jurisdiction | When and how overtime is paid | From effective date |
| PYR-CFG-021 | Severance/EOSB rule set | object | Jurisdiction default | Qualifying service, days per band, cap, daily basis | Jurisdiction | Termination entitlement | From effective date |
| PYR-CFG-022 | Leave valuation rate | enum | BASE_SALARY | BASE_SALARY, TOTAL_REMUNERATION, LAST_DRAWN | Jurisdiction | Daily rate used for leave payout | Immediate |
| PYR-CFG-023 | YTD reset basis | enum | TAX_YEAR | TAX_YEAR, FISCAL_YEAR, CALENDAR_YEAR | Jurisdiction | When year-to-date balances restart | From effective date |
| PYR-CFG-024 | Shadow payroll enabled | bool | false | true, false | Legal entity | Whether a notional host-country payroll is maintained | Immediate |

Configuration changes are approved under §9.2, effective-dated where they affect calculation, and
recorded with actor, reason and effective date. A configuration change never alters a committed run.

---

## 11. Edge Cases and Error Handling

| # | Situation | Handling | Error or evidence |
|---|---|---|---|
| 1 | Employee hired on the last day of the period | Prorate to one day; if that day is non-working, pay per the configured basis and flag for review. | Run note; PYR-E-004 if the basis is undefined |
| 2 | Termination before the first pay date | Final settlement run; no regular run for the employee. | Final payslip; PYR-E-036 if data missing |
| 3 | Employee has zero pay because of full unpaid leave | Payslip issued with zero net; no payment instruction; benefits and loans continue to accrue per policy. | Zero-pay notice on payslip |
| 4 | Deductions exceed pay | Apply negative-net policy; carry forward, reduce voluntary deductions or reject the employee. | PYR-E-029, PYR-E-027 |
| 5 | Two runs for the same period | Only one regular run; the second must be off-cycle or correction. | PYR-E-047 |
| 6 | Employee appears twice in the run population | Deduplicate at validation; the second occurrence is excluded with a reason. | PYR-E-012 |
| 7 | Retro pay crosses the tax-year boundary | Use the prior-year correction procedure; do not reopen a closed year without authority. | PYR-E-034 |
| 8 | Tax table changes mid-year | Apply the version effective for each period; cumulative recalculation produces the difference. | Adjustment line on payslip |
| 9 | Social-insurance cap reached mid-year | Stop or reduce contributions once the annual cap is reached; no negative contribution. | Contribution report shows cap reached |
| 10 | Garnishment exceeds available headroom | Withhold the available amount, keep the order active, record the shortfall. | PYR-E-035; order register |
| 11 | Loan balance exceeds final settlement | Recover up to protected earnings; residual becomes a receivable. | Settlement statement; receivable record |
| 12 | Bank rejects the file or a payment | Reject the file, return instructions to Approved, record the reason, reissue after correction. | PYR-E-042; PaymentResult |
| 13 | Payment returned after settlement | Reinstate the liability, create a recovery item, do not auto-repay. | PYR-E-044; return event |
| 14 | Employee has no bank account | Block the employee's payment; pay by cheque or cash only with approval. | PYR-E-037 |
| 15 | Currency rate missing at commit | Block commit; allow a manually approved rate where policy permits. | PYR-E-046 |
| 16 | Ledger period closes between validation and commit | Re-validate at commit; if closed, block commit and keep the run Approved. | PYR-E-031 |
| 17 | Reversal after payment already spent | Reverse, create a recovery instruction, and recover under the negative-net policy in later runs. | Reversal evidence; recovery record |
| 18 | Death in service | Final settlement per the jurisdiction parameter set, including beneficiary payment and leave payout. | Settlement statement; compliance evidence |
| 19 | Employee changes legal entity mid-period | Split at the effective date; each entity pays its segment and posts its own journal. | Cost allocation evidence |
| 20 | Minimum wage breach detected | Advisory or blocking per configuration; record the rate, the applicable minimum and the reviewer. | PYR-E-019; exception report |
| 21 | Off-cycle run against a closed period | Reopen with authority or move the pay date; never back-post silently. | PYR-E-031, PYR-E-039 |
| 22 | Duplicate bank file released | Bank rejects the duplicate reference; the module does not resend automatically. | PYR-E-042; file register |
| 23 | Employee disputes net pay | Reproduce the calculation from retained inputs and parameter versions; correct by adjustment if wrong. | Calculation evidence |
| 24 | Statutory deadline missed | Record the late filing, notify the Tax Accountant, file with the correction procedure, and report the exposure. | Filing evidence; compliance note |

General error handling: a blocking error prevents the affected business step and leaves all prior
committed data unchanged; an advisory error is recorded with the reviewer's decision. Every error is
shown with its business code, a plain-language message and the permitted recovery. No error partially
applies a financial effect.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

| ID | Assumption |
|---|---|
| PYR-AS-001 | Each legal entity has at least one ledger in its functional currency; payroll may pay in another currency. |
| PYR-AS-002 | The employer bank account is owned by the Cash and Bank domain and is verified before first use. |
| PYR-AS-003 | Jurisdiction parameter sets are provided or approved by the client's tax authority or tax counsel; the module applies them, it does not interpret law. |
| PYR-AS-004 | Employee identifiers are stable across HRS, CSB and payroll; the manual import uses the same identifier space. |
| PYR-AS-005 | The fiscal year and the tax year may differ; year-to-date follows the tax year. |
| PYR-AS-006 | Payment file formats are agreed with the bank and configured; the module validates totals, not bank-specific syntax. |
| PYR-AS-007 | A payroll period may remain open while the ledger period is closed; the ledger's status governs posting. |
| PYR-AS-008 | Where the organization is too small for full segregation, a documented compensating review is acceptable under §9.1. |

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| PYR-OQ-001 | Should the default tax method for new jurisdictions be cumulative or non-cumulative? | Affects year-to-date true-up, payslip lines and correction behavior. | Decide per jurisdiction during parameter setup; default cumulative where the authority assesses annual liability, non-cumulative where withholding is final. |
| PYR-OQ-002 | Should negative net pay be rejected or carried forward by default? | Affects employee experience, recovery and legal risk in each jurisdiction. | Default to carry-forward; make rejection mandatory where jurisdiction law prohibits deduction without consent. |
| PYR-OQ-003 | Is shadow payroll in scope for the first release? | Affects expatriate compliance, data volume and interfaces. | Treat as optional (PYR-CFG-024) and defer unless the client has cross-border assignees. |
| PYR-OQ-004 | Who transmits statutory filings — payroll or an external filing agent? | Affects the boundary between report production and filing evidence. | Payroll produces the extract and records the reference; transmission remains external. Confirm with the client's filing agent. |
| PYR-OQ-005 | Should unclaimed pay escheat to the state after the aging period, and at what point? | Affects the unclaimed liability and compliance. | Configure the aging period; add escheatment as a jurisdiction-specific extension when required. |
| PYR-OQ-006 | Is the severance cap based on basic wage or total remuneration in each jurisdiction? | Changes termination cost materially. | Store the cap basis in the EOSB parameter set and have tax counsel confirm per country. |
| PYR-OQ-007 | Should pay-rate changes be approved in HRS or in payroll when HRS is present? | Affects SoD design and duplicate approval. | Approve once in HRS and re-verify in payroll for material changes; record which system approved. |
| PYR-OQ-008 | How long should reissued and superseded payslips remain visible to the employee? | Affects confidentiality and retention. | Retain for the statutory retention period; show the current statement and make history available on request. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All were opened on 2026-12-06. Sources inform terminology, common practice and the parameter shapes
used in examples; no source code, database schema or vendor internal design was used.

| # | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Income Tax rates and Personal Allowances (current rates, tax year 6 April 2026 to 5 April 2027) | GOV.UK / HM Revenue & Customs | https://www.gov.uk/income-tax-rates | Progressive bands, personal allowance, band boundaries used in PYR-CALC-003 and the worked example. |
| S2 | National Insurance rates and categories (6 April 2026 to 5 April 2027) | GOV.UK / HM Revenue & Customs | https://www.gov.uk/national-insurance-rates-letters | Employee and employer contribution rates, monthly floors and upper limit used in PYR-CALC-006. |
| S3 | 15 U.S. Code §1673 — Restriction on garnishment | Cornell Law School, Legal Information Institute | https://www.law.cornell.edu/uscode/text/15/1673 | The 25% limit, the 30-times-minimum-wage floor and the support-order percentages used in PYR-CALC-012. |
| S4 | Publication 15 (2026), Circular E, Employer's Tax Guide | Internal Revenue Service | https://www.irs.gov/publications/p15 | Existence and structure of supplemental-wage withholding rules and employer payroll obligations referenced in PYR-CALC-005. |
| S5 | IR-2019-88 — Backup withholding 24 percent, bonuses 22 percent | Internal Revenue Service | https://www.irs.gov/newsroom/for-small-business-week-backup-withholding-rate-now-24-percent-bonuses-22-percent-workers-urged-to-do-a-paycheck-checkup | The 22% flat supplemental-wage rate and the 37% rate above 1,000,000 used as the example parameter set in PYR-CALC-005. |

Source notes:

- S4 is a 2026 edition whose full text was partially truncated on retrieval; it is cited only for the
  existence and structure of the supplemental-wage rules, and the numeric example relies on S5.
- S5 is an archival 2019 news release; it is used only as the dated example parameter set (effective
  2018-01-01), not as a statement of current rates. Current rates must be loaded as configuration.
- The UAE end-of-service rules used in PYR-CALC-010 are stated as a parameterized rule set with
  jurisdiction and effective date; the official UAE Government page was not retrievable at authoring
  time (HTTP 404 on two attempts), so the example is marked derived (D) and must be confirmed against
  the current labour law by the client's adviser before use.

### 13.2 Derivation Notes

| Tag | Statement |
|---|---|
| S | The UK income-tax band structure, personal allowance and band boundaries in PYR-CALC-003 are sourced from S1 for tax year 2026/27. |
| S | The UK employee and employer National Insurance rates, the monthly floor of 1,048.00, the upper limit of 4,189.00 and the 2% rate above the limit in PYR-CALC-006 are sourced from S2 for 2026/27. |
| S | The 25% disposable-earnings limit and the 30-times-federal-minimum-wage floor in PYR-CALC-012 are sourced from S3; the monthly conversion is a derived scaling of the weekly rule. |
| S | The 22% flat supplemental-wage rate and the 37% rate above 1,000,000 in PYR-CALC-005 are sourced from S5, effective 2018-01-01. |
| D | The calculation order in PYR-CALC-001, the deduction sequencing and the treatment of pre-tax deductions as jurisdiction-dependent are the project's own business analysis of common payroll practice. |
| D | The element model (type, taxability, contributory flag, priority, formula, rounding, cost mapping) is derived from the need to make every payslip line reproducible and every posting traceable. |
| D | The run lifecycle and the all-or-nothing commit are derived from the requirement that payroll liabilities never exist without a journal and never partially commit. |
| D | The protected-earnings model as a configurable rule with a floor and a percentage limit generalizes the CCPA rule so other jurisdictions can be configured without code change. |
| D | The severance/EOSB parameterization (qualifying service, days per band, cap, daily basis) is derived from the need to support gratuity, statutory redundancy and contractual severance with one mechanism. |
| D | The bank-file control-total design, the dual release requirement and the three-way reconciliation (instructions, file, run net) are the project's analysis of payment control needs. |
| D | The degraded modes are derived from the independence requirement that payroll remain operable with manual employee input, a journal stub, single currency and no bank execution. |
| D | Numeric examples other than the sourced rates (proration, retro, loan amortization, FX, allocation residual) are constructed to exercise the stated rules and were recomputed for arithmetic consistency. |

No vendor source code, database schema, private interface or internal design document was consulted.

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| PYR-FR-001 | Define a pay group | Must | 3.1 |
| PYR-FR-002 | Generate and maintain the payroll calendar | Must | 3.1 |
| PYR-FR-003 | Determine the pay date and banking-day adjustment | Must | 3.1 |
| PYR-FR-004 | Request and approve an off-cycle run | Must | 3.1 |
| PYR-FR-005 | Define a pay element | Must | 3.2 |
| PYR-FR-006 | Version and effective-date element definitions | Must | 3.2 |
| PYR-FR-007 | Order elements by priority | Must | 3.2 |
| PYR-FR-008 | Maintain balance-bearing elements | Must | 3.2 |
| PYR-FR-009 | Handle arrears per element | Should | 3.2 |
| PYR-FR-010 | Maintain employee pay data | Must | 3.3 |
| PYR-FR-011 | Import employee data manually when HRS is absent | Must | 3.3 |
| PYR-FR-012 | Control pay-rate and bank-detail changes | Must | 3.3 |
| PYR-FR-013 | Configure tax profile and payment splits | Must | 3.3 |
| PYR-FR-014 | Capture time and attendance inputs | Must | 3.4 |
| PYR-FR-015 | Capture bonuses, commissions and one-time payments | Must | 3.4 |
| PYR-FR-016 | Validate inputs and enforce the cut-off | Must | 3.4 |
| PYR-FR-017 | Calculate gross pay | Must | 3.5 |
| PYR-FR-018 | Determine taxable and contributory bases | Must | 3.5 |
| PYR-FR-019 | Apply pre-tax and post-tax deductions in priority order | Must | 3.5 |
| PYR-FR-020 | Calculate net pay and employer cost | Must | 3.5 |
| PYR-FR-021 | Withhold income tax from effective-dated tables | Must | 3.6 |
| PYR-FR-022 | Apply supplemental wage rules | Must | 3.6 |
| PYR-FR-023 | Reconcile tax year to date | Must | 3.6 |
| PYR-FR-024 | Calculate social insurance with floor and cap | Must | 3.6 |
| PYR-FR-025 | Calculate overtime and premium pay | Must | 3.7 |
| PYR-FR-026 | Prorate part-period pay | Must | 3.7 |
| PYR-FR-027 | Process mid-period changes | Must | 3.7 |
| PYR-FR-028 | Calculate retroactive pay differences | Must | 3.8 |
| PYR-FR-029 | Apply retroactive tax and year-to-date treatment | Must | 3.8 |
| PYR-FR-030 | Process correction and reversal runs | Must | 3.8 |
| PYR-FR-031 | Calculate paid leave and statutory absence pay | Must | 3.9 |
| PYR-FR-032 | Calculate leave payout and severance on termination | Must | 3.9 |
| PYR-FR-033 | Produce the final settlement | Must | 3.9 |
| PYR-FR-034 | Administer loans and advances | Must | 3.10 |
| PYR-FR-035 | Administer garnishments and protected earnings | Must | 3.10 |
| PYR-FR-036 | Administer benefit deductions | Must | 3.10 |
| PYR-FR-037 | Validate a payroll run | Must | 3.11 |
| PYR-FR-038 | Simulate a payroll run | Must | 3.11 |
| PYR-FR-039 | Calculate and review a payroll run | Must | 3.11 |
| PYR-FR-040 | Approve and commit a payroll run | Must | 3.11 |
| PYR-FR-041 | Close and lock a payroll period | Must | 3.11 |
| PYR-FR-042 | Generate payment instructions and splits | Must | 3.12 |
| PYR-FR-043 | Produce bank files with control totals | Must | 3.12 |
| PYR-FR-044 | Record payment results, returns and reissues | Must | 3.12 |
| PYR-FR-045 | Handle stop payment, unclaimed pay and manual payments | Should | 3.12 |
| PYR-FR-046 | Remit withheld amounts | Must | 3.12 |
| PYR-FR-047 | Issue payslips | Must | 3.13 |
| PYR-FR-048 | Produce statutory reports and filing extracts | Must | 3.13 |
| PYR-FR-049 | Produce year-end statements | Must | 3.13 |
| PYR-FR-050 | Allocate payroll cost to dimensions | Must | 3.14 |
| PYR-FR-051 | Post payroll journals to the ledger | Must | 3.14 |
| PYR-FR-052 | Reconcile payroll to the ledger | Must | 3.14 |
| PYR-FR-053 | Run multi-country and multi-currency payroll | Should | 3.14 |

Priority summary: 50 Must, 3 Should, 0 Could, 0 Won't.

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Accrual (payroll)** | Recognition of payroll cost in the period worked when the pay date falls in a later period; reversed before the actual posting. |
| **Arrears** | Earned but unpaid amounts carried from an earlier period, including late inputs and underpayments. |
| **Bank file** | The outbound payment file for a bank, containing payment detail plus header and trailer control totals. |
| **Benefit enrollment** | The employee's elected benefit and the employee/employer contribution amounts used to generate deductions. |
| **Calculation version** | The sequential number of a run's calculation; a committed version is frozen. |
| **Commit** | The irreversible step that fixes a run's amounts, issues payslips, records liabilities, posts the journal and proposes payments. |
| **Contributory pay** | The pay base on which social insurance is calculated after the scheme's floor, cap and exclusions. |
| **Control total** | A total computed independently of the detail and used to prove completeness of a file or report. |
| **Cost allocation** | Split of payroll cost across cost centers, projects or other dimensions with a residual rule. |
| **Cumulative tax method** | A withholding method that recalculates tax on year-to-date pay each period and adjusts the current period. |
| **Deduction** | A pay element withheld from gross pay, whether statutory, court-ordered or voluntary. |
| **Disposable earnings** | Earnings remaining after statutory deductions; the base for garnishment limits. |
| **Earning** | A pay element that increases gross pay. |
| **Effective date** | The date from which a configuration, pay data or parameter change applies. |
| **Element priority** | The integer order in which elements calculate and deductions apply. |
| **Employer contribution** | A cost borne by the employer that is not deducted from the employee. |
| **Employer cost** | Gross pay plus employer contributions for a period. |
| **EOSB / gratuity** | End-of-service benefit payable on termination, computed from service and a defined wage base. |
| **Filing status** | The employee's declared tax category that selects a tax table. |
| **Garnishment** | A court or authority order requiring the employer to withhold and remit part of an employee's pay. |
| **Gross pay** | Sum of earning elements before deductions. |
| **Gross-to-net** | The ordered calculation from earnings through deductions to net pay and employer cost. |
| **Input cut-off** | The deadline after which variable inputs no longer affect the current period. |
| **Jurisdiction rule set** | The effective-dated collection of tax, social-insurance and termination rules for a country or region. |
| **Loan / advance** | A sum paid to an employee and recovered through future payroll deductions. |
| **Negative net** | The result when deductions exceed pay; handled by policy and never paid as a negative amount. |
| **Net pay** | Gross pay less employee deductions, floored at zero under policy. |
| **Off-cycle run** | A payroll run outside the regular calendar for corrections, terminations, bonuses or missed pay. |
| **Pay element** | A defined component of pay with type, taxability, priority, formula and cost mapping. |
| **Pay group** | A population paid on one calendar, frequency, currency and jurisdiction rule set. |
| **Pay period** | A dated interval with start, end, cut-off and pay date for which one regular run is calculated. |
| **Payslip** | The employee statement of earnings, deductions, net pay, employer contributions and balances. |
| **Post-tax deduction** | A deduction taken after income tax is calculated. |
| **Pre-tax deduction** | A deduction that reduces the income-tax base where the jurisdiction permits. |
| **Proration** | Reduction of a period amount for part-period employment or absence using a stated day basis. |
| **Protected earnings** | The part of pay that deduction orders may not reach. |
| **Retro pay** | Pay for a past period equal to the corrected entitlement less the amount already paid. |
| **Reversal** | A journal or run that exactly negates an earlier committed amount without editing it. |
| **Run** | One calculation of one pay group for one period. |
| **Severance** | A terminal payment for loss of employment, computed from service and wage base under the applicable rule. |
| **Shadow payroll** | A host-country payroll recording notional taxable pay for an employee paid by another country. |
| **Social insurance** | Statutory contributions by employee and employer on contributory pay, subject to floors and caps. |
| **Supplemental wage** | A payment outside regular wages that may attract a separate withholding method. |
| **Tax table** | An approved parameter set of bands, allowances, credits and rounding for a jurisdiction and period. |
| **Tax year** | The jurisdiction's annual assessment period, which may differ from the fiscal year. |
| **YTD** | Year-to-date accumulated amounts per employee and element for the tax year. |

---

## Appendix C. Standalone Build Checklist

A team building this module with no peers must be able to demonstrate each item.

### C.1 Data and configuration

- [ ] Create legal entity views, pay groups, calendars and periods with contiguity validation.
- [ ] Configure pay elements with type, taxability, contributory flag, priority, formula, rounding and cost mapping.
- [ ] Configure account purposes and a mapping table (stub chart) for payroll expense and liabilities.
- [ ] Configure tax tables and social-insurance schemes with effective dates, approval and immutability.
- [ ] Load employee pay data manually, including compensation, tax profile, cost split and payment split.
- [ ] Import an employee file with row validation, duplicate detection and an import batch record.
- [ ] Configure cost centers, projects and allocation percentages.

### C.2 Calculation

- [ ] Gross-to-net in the fixed order, with pre-tax and post-tax deductions in priority order.
- [ ] Progressive tax with allowance, bands, credits and rounding, including a cumulative true-up.
- [ ] Supplemental wage withholding by flat, aggregate and regular methods.
- [ ] Social insurance with employee and employer floors, cap and category overrides.
- [ ] Overtime, premiums and shift differentials with thresholds.
- [ ] Proration for hire, termination, unpaid absence and mid-period change.
- [ ] Retro pay differences with current-period and prior-period tax treatment.
- [ ] Leave payout and severance/EOSB with service bands, cap and daily basis.
- [ ] Loan schedule, installment recovery and final-installment clearing.
- [ ] Garnishment priority, protected earnings and multiple orders.
- [ ] Benefit deductions pre-tax and post-tax, including arrears.
- [ ] Net pay, negative-net policy and rounding residual handling.

### C.3 Lifecycle and posting

- [ ] Run validation with blocking and advisory exceptions.
- [ ] Simulation with no financial side effects.
- [ ] Calculation, recalculation and version comparison.
- [ ] Independent approval with segregation-of-duties enforcement.
- [ ] All-or-nothing commit: journal accepted before any payslip, liability or payment exists.
- [ ] Balanced journal for commit, payment, remittance, accrual, reversal, termination and FX.
- [ ] Reversal that negates amounts and year-to-date, followed by a replacement run.
- [ ] Period close requiring reconciliation sign-off and liability completion.

### C.4 Payments and reporting

- [ ] Payment instructions with splits and payee snapshots.
- [ ] Bank file with record count, control total and hash, dual release and duplicate rejection.
- [ ] Settlement, rejection, partial settlement, return and reissue handling.
- [ ] Stop payment, manual payment and unclaimed-pay aging.
- [ ] Payslip issue with year-to-date and leave balances, and supersession.
- [ ] Payroll register, gross-to-net reconciliation, liability reconciliation and variance analysis.
- [ ] Statutory report extracts and year-end statements tied to year-to-date balances.
- [ ] Cost allocation and labor distribution reconciling to journal expense.

### C.5 Controls and independent acceptance

- [ ] Segregation-of-duties pairs enforced in approval and release.
- [ ] Approval thresholds configurable per legal entity and object.
- [ ] Audit trail for every change, approval, reversal and parameter update.
- [ ] Reconciliation with break items, tolerance and independent sign-off.
- [ ] Retention and legal hold rules configurable per jurisdiction.
- [ ] Standalone acceptance run: manual employee input, GNL stub, single currency, HRS and CSB disabled,
      from pay group creation to closed period, with payslip and balanced journal.
- [ ] All §7.8 conformance scenarios pass against the stubs.
- [ ] No requirement in this specification needs another module's specification to be understood.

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

**Global data in this module:** tax tables, statutory rate libraries, and standard code lists may be global reference data; payroll runs, pay data, payslips, and liabilities are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| PayrollRun | `(tenant_id, legal_entity_id, pay_group_id, period_start, run_number)` |
| Payslip | `(tenant_id, payroll_run_id, employee_id)` |
| PayElement | `(tenant_id, code, effective_from)` |
| Loan | `(tenant_id, employee_id, agreement_number)` |
| Garnishment | `(tenant_id, employee_id, order_number)` |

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

