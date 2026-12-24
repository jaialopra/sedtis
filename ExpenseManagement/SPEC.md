---
module_id: EXP
module_name: Expense Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [HRS, GNL, ACP]
  optional: [VAT, MCR, PRJ, CRD, PYR]
provides_to: [GNL, ACP, PYR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Expense Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Expense Management module (EXP): categories and policy, expense claims and lines, receipt evidence, policy validation, mileage and per diem, currency and tax recovery, project and cost-center allocation, approval workflow, advances, reimbursement, corporate-card import, duplicate detection, audit, retention, and employee self-service. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Expense Management module (EXP) records money that employees spend on behalf of the
organization, decides how much of it is reimbursable under policy, collects the evidence that
justifies the spend, routes the claim through the required approvals, allocates the cost to the
dimensions the business uses, and hands the resulting payable and accounting distribution to the
modules that own payment and the ledger. It also manages employee advances, corporate-card
transactions, duplicate-expense detection, and the retention of expense evidence.

EXP is a **capture, policy, evidence, approval, and allocation** module. It does not own the
employee master, the chart of accounts, the accounting period, the bank account, or the payment
execution. It does not post journal entries and it does not calculate gross-to-net pay. EXP
produces a complete, auditable expense decision and an accounting distribution; the General Ledger
(GNL) posts that distribution, and Accounts Payable (ACP) pays the employee or settles the
corporate card.

The module is deliberately **policy-driven and evidence-driven**. A category, a limit, a receipt
threshold, a mileage rate, a per-diem rate, an approval threshold, and a tax-recovery rule are
effective-dated business policy, not hard-coded behavior. A claim that departs from policy is not
silently blocked: it becomes an explicit, justified, separately approved policy exception, so the
business can see the cost of its exceptions.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Employees are reimbursed correctly and on time | Every reimbursable claim has an approved amount, a payment batch, and a settlement date. |
| Spend follows policy | Every line is validated against the policy effective on its expense date; every departure has an approved exception. |
| Every material expense has evidence | Every line at or above the receipt threshold has a receipt whose amount, date, supplier, and currency reconcile to the line, or an approved evidence exception. |
| Tax is recovered only with evidence | Every recoverable tax amount has a valid tax document, a tax code, a recovery rate, and an evidence reference. |
| Cost lands where the business expects it | Every posted line has an allocation totalling 100% across project and cost center. |
| Advances do not become uncontrolled debt | Every advance has an outstanding balance, a settlement due date, and an owner. |
| Duplicate claims do not get paid | Suspected duplicates are detected before approval and blocked from reimbursement until resolved. |
| Corporate-card spend is complete | Every imported card transaction is matched to a claim line, excluded with a reason, or escalated. |
| The module works before its peers exist | Employee import, manual policy, manual tax code, and a payment-instruction export allow standalone acceptance. |

### 1.3 In Scope

1. **Expense categories.** Category hierarchy, default expense account purpose, tax-recovery
   eligibility, receipt requirement, and category lifecycle.
2. **Expense policy.** Effective-dated policy with receipt thresholds, per-category limits, limit
   periods, mileage rates, per-diem rates, and prohibited-expense rules.
3. **Expense claims.** Claim header, purpose, dates, currency, lines, totals, submission, return,
   withdrawal, cancellation, and version history.
4. **Expense lines.** Out-of-pocket, mileage, per-diem, and corporate-card lines with net, tax, and
   gross amounts.
5. **Receipts and evidence.** Receipt capture, content validation, amount matching, fingerprinting,
   versioning, retention, and retrieval.
6. **Policy validation.** Limit checks, receipt-threshold checks, prohibited-expense checks, and
   policy exceptions with justification and approval.
7. **Mileage.** Trip capture, odometer or approved distance, effective-dated rate, and rounding.
8. **Per diem.** Trip entitlement, full and partial days, destination, meals provided, and
   deduction.
9. **Currency.** Claim, reimbursement, and functional currency; rate selection; conversion for
   approval thresholds, accounting, and payment.
10. **Tax recovery.** Tax code, tax amount, recovery rate, recoverable and non-recoverable tax, and
    the evidence required for a VAT/GST recovery claim.
11. **Allocation.** Project, cost center, percentage, cost type, and allocation residual handling.
12. **Approval.** Approval route by amount and dimension owner, decision capture, rejection,
    return, delegation, and segregation of duties.
13. **Advances.** Request, approval, disbursement, settlement against claims, aging, recovery, and
    optional payroll deduction.
14. **Reimbursement.** Batch building, cut-off, payment-currency grouping, ACP handoff, settlement,
    hold, and reversal.
15. **Corporate cards.** Card transaction import, employee and card mapping, matching to claims,
    personal-amount classification, dispute, and reconciliation.
16. **Duplicate detection.** Receipt fingerprinting, fuzzy matching, candidate review, and
    reimbursement blocking.
17. **Controls and evidence.** Audit trail, segregation of duties, period controls, retention,
    legal hold, and reconstruction.
18. **Employee self-service.** The employee's own claims, evidence, advances, reimbursement status,
    and correction requests.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Employee master, reporting line, job, org unit, bank account, and termination | Owned by the Human Resources module (HRS). EXP keeps a local employee view and an immutable snapshot per claim. |
| Chart of accounts, journal entry, accounting period, and ledger balance | Owned by GNL. EXP supplies an accounting distribution; it posts nothing. |
| Payment execution, bank account selection, payment file, and bank reconciliation | Owned by ACP and Cash and Bank. EXP supplies a payment instruction. |
| Supplier invoice capture, purchase-order matching, and trade-payable settlement | Owned by ACP. EXP does not create a supplier invoice. |
| Gross-to-net pay, pay elements, statutory deductions, and payroll postings | Owned by Payroll. EXP may request an optional deduction for an unrecovered advance. |
| Corporate income tax, transfer pricing, and tax-return filing | Owned by the direct-tax and VAT modules. EXP supplies expense tax evidence only. |
| Project budgeting, project revenue recognition, and project billing | Owned by Project Costing. EXP consumes a project and cost-center view and allocates cost. |
| Travel booking, itinerary fulfilment, and travel-agency settlement | External travel providers. EXP records the resulting expense. |
| Fraud investigation, discipline, and legal proceedings | External to EXP. EXP preserves evidence for the investigation. |
| UI layout, navigation, database schema, API protocol, and infrastructure | Project-wide exclusion. EXP defines business decisions, data, and evidence. |
| Bank card issuance, credit limit, and card-provider contract | Owned by the card provider and Treasury. EXP consumes the transaction feed. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Employee** | Incurs the expense, captures the claim and evidence, submits it, and tracks reimbursement and advance balance. |
| **Line Manager** | Confirms the business purpose and approves claims within delegated authority. |
| **Expense Approver** | Approves or rejects a claim at the level required by amount and dimension ownership. |
| **Expense Administrator** | Maintains categories, policies, rates, receipt thresholds, and card mappings; resolves exceptions. |
| **Finance Controller** | Owns expense policy, approval thresholds, period cut-off, and the expense accrual review. |
| **Accounts Payable Specialist** | Receives the reimbursement and advance instructions, executes payment, and returns the settlement. |
| **Tax Reviewer** | Confirms tax codes, recovery rates, and the evidence required for a recovery claim. |
| **Payroll Specialist** | Executes an optional payroll deduction for an unrecovered advance after authorization. |
| **Corporate Card Administrator** | Maintains card-to-employee mapping, imports transactions, and resolves unmatched or disputed items. |
| **Internal Auditor** | Samples claims, evidence, approvals, exceptions, allocations, and duplicate decisions. |
| **Data Protection Officer** | Approves retention, access, masking, and deletion rules for employee expense records. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **EXP** | The Expense Management module. |
| **Expense claim** | An employee's request for reimbursement or cost recognition for one or more expenses. |
| **Expense line** | One expense within a claim, with category, date, net, tax, gross, evidence, and allocation. |
| **Out-of-pocket expense** | An expense the employee paid personally and expects to be reimbursed. |
| **Corporate-card expense** | An expense charged to a company card and matched to a claim line. |
| **Category** | A business classification of expense that carries policy, account purpose, and tax-recovery behavior. |
| **Policy** | An effective-dated set of limits, thresholds, and rates applied to a claim. |
| **Receipt threshold** | The amount at or above which a receipt is required. |
| **Policy limit** | The maximum reimbursable amount for a category over a stated period. |
| **Policy exception** | An approved, justified departure from a policy limit or evidence rule. |
| **Receipt evidence** | A document or record that proves the expense, its supplier, date, amount, and currency. |
| **Tax invoice** | A receipt that contains the supplier tax registration and tax amount required for recovery. |
| **Tax recovery** | The part of the tax amount the organization may claim as input tax. |
| **Non-recoverable tax** | Tax that becomes part of the expense cost because it cannot be recovered. |
| **Claim currency** | The currency in which the expense was incurred and the claim is stated. |
| **Reimbursement currency** | The currency in which the employee is paid. |
| **Functional currency** | The legal entity's accounting currency, used for approval thresholds and the ledger. |
| **Mileage** | A reimbursable distance travelled for business in a private vehicle at a configured rate. |
| **Per diem** | A fixed daily allowance for meals and incidentals while travelling, reduced for meals provided. |
| **Advance** | Money paid to an employee before the expense is incurred, to be settled against claims. |
| **Settlement** | The application of a claim amount against an advance, reducing both balances. |
| **Reimbursement** | The payment of the approved, posted claim amount not covered by an advance. |
| **Reimbursement batch** | A group of claims paid together in one currency and cycle. |
| **Duplicate candidate** | A suspected repeat of a receipt, claim line, or card transaction that requires review. |
| **Allocation** | The split of a claim line's cost across project and cost center. |
| **Audit record** | An append-only fact recording who changed what, when, why, and with what evidence. |
| **Legal hold** | A directive that prevents deletion or alteration of records regardless of retention expiry. |

---
## 2. Domain Model

### 2.1 Owned Entities

EXP owns expense categories, policies, claims, lines, receipt evidence, mileage and per-diem
details, allocations, policy exceptions, approval decisions, advances and settlements,
reimbursement batches, corporate-card transactions, duplicate candidates, and audit records. It
does not own the employee master, the chart of accounts, the accounting period, payment execution,
or the corporate card itself.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading
component of its primary key, every tenant-scoped natural unique key, every composite foreign key,
and every tenant-scoped index. Every monetary, rate, percentage, quantity, and distance value is an
exact decimal equivalent to Java `BigDecimal` and is stored as PostgreSQL `NUMERIC`; binary floating
point is never used. JSON payloads carry decimals as strings.

**Derived lifecycles.** Entities without an independent state machine follow their aggregate root:
`ReceiptEvidence`, `MileageLog`, `PerDiemEntitlement`, `ExpenseAllocation`, `PolicyException`, and
`ApprovalDecision` follow the claim (EXP-SM-001); `AdvanceSettlement` follows the advance
(EXP-SM-002); an `AuditRecord` is an append-only fact with no state. Policy versions use EXP-SM-005,
a category uses the status sequence in §2.4.5, and a duplicate candidate uses EXP-SM-006.

#### 2.1.1 ExpenseCategory

```json
{
  "name": "ExpenseCategory",
  "description": "A business classification of expense carrying account purpose, evidence, and tax-recovery behavior.",
  "identity": ["tenant_id", "category_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "category_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "category_code", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "parent_category_id", "type": "ref(ExpenseCategory)", "required": false},
    {"name": "default_account_purpose", "type": "enum(EXPENSE_DEFAULT|EXPENSE_TRAVEL|EXPENSE_MEALS|EXPENSE_MILEAGE)", "required": true},
    {"name": "tax_recovery_eligible", "type": "bool", "required": true},
    {"name": "default_recovery_rate", "type": "decimal(7,4)", "required": true},
    {"name": "receipt_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUSPENDED|RETIRED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true}
  ],
  "invariants": [
    "category_code is unique within the tenant",
    "default_recovery_rate is between 0.0000 and 100.0000",
    "a RETIRED category is not selectable on a new claim line",
    "a category with tax_recovery_eligible = false has default_recovery_rate = 0.0000"
  ]
}
```

#### 2.1.2 ExpensePolicy

```json
{
  "name": "ExpensePolicy",
  "description": "An effective-dated set of expense limits, thresholds, mileage rates, and per-diem rates.",
  "identity": ["tenant_id", "policy_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_code", "type": "string(40)", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "country_code", "type": "string(2)", "required": false},
    {"name": "category_id", "type": "ref(ExpenseCategory)", "required": false},
    {"name": "receipt_threshold", "type": "money", "required": true},
    {"name": "itemized_receipt_threshold", "type": "money", "required": true},
    {"name": "limit_amount", "type": "money", "required": false},
    {"name": "limit_period", "type": "enum(CLAIM|DAY|MONTH|YEAR)", "required": false},
    {"name": "mileage_rate", "type": "decimal(18,6)", "required": false},
    {"name": "mileage_unit", "type": "enum(MILE|KM)", "required": false},
    {"name": "full_day_per_diem", "type": "money", "required": false},
    {"name": "partial_day_percentage", "type": "decimal(7,4)", "required": false},
    {"name": "meal_deduction", "type": "money", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUPERSEDED|RETIRED)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "one ACTIVE policy exists per legal entity, country, category, and date",
    "effective_to is empty or later than effective_from",
    "an ACTIVE policy has a named approval",
    "a policy with a limit_amount has a limit_period",
    "a SUPERSEDED policy is never applied to a new claim line"
  ],
  "lifecycle": "EXP-SM-005"
}
```

#### 2.1.3 ExpenseClaim

```json
{
  "name": "ExpenseClaim",
  "description": "An employee's expense reimbursement or cost-recognition request with totals and lifecycle status.",
  "identity": ["tenant_id", "claim_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "claim_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "purpose", "type": "string(240)", "required": true},
    {"name": "claim_date", "type": "date", "required": true},
    {"name": "claim_currency", "type": "string(3)", "required": true},
    {"name": "reimbursement_currency", "type": "string(3)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "total_gross", "type": "money", "required": true},
    {"name": "total_recoverable_tax", "type": "money", "required": true},
    {"name": "total_non_recoverable_tax", "type": "money", "required": true},
    {"name": "functional_total", "type": "money", "required": true},
    {"name": "payment_rate", "type": "decimal(18,8)", "required": true},
    {"name": "payment_rate_date", "type": "date", "required": true},
    {"name": "payment_rate_source", "type": "string(40)", "required": true},
    {"name": "advance_offset", "type": "money", "required": true},
    {"name": "reimbursement_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|IN_APPROVAL|RETURNED|APPROVED|POSTED|REIMBURSEMENT_REQUESTED|REIMBURSED|CLOSED|REJECTED|CANCELLED|WITHDRAWN)", "required": true},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "posting_instruction_ref", "type": "string(80)", "required": false},
    {"name": "reimbursement_ref", "type": "string(80)", "required": false},
    {"name": "reimbursed_at", "type": "datetime", "required": false},
    {"name": "version", "type": "integer", "required": true},
    {"name": "lines", "type": "array(ExpenseLine)", "required": true, "min_items": 0}
  ],
  "invariants": [
    "total_gross.amount = SUM(lines.gross_amount.amount) with the same currency",
    "functional_total.amount = ROUND_HALF_UP(SUM(lines.gross_amount.amount * lines.exchange_rate), functional minor units)",
    "a claim in SUBMITTED or a later status has at least one line",
    "advance_offset is not negative and does not exceed total_gross",
    "reimbursement_amount.amount = ROUND_HALF_UP(functional_total.amount * payment_rate, reimbursement minor units) - CONVERT(advance_offset, claim_currency, reimbursement_currency)",
    "payment_rate is greater than zero and payment_rate_source is recorded",
    "a POSTED claim cites posting_instruction_ref and a REIMBURSED claim cites reimbursement_ref",
    "a CLOSED claim cites a settled payment or a written-off balance"
  ],
  "lifecycle": "EXP-SM-001"
}
```

#### 2.1.4 ExpenseLine

```json
{
  "name": "ExpenseLine",
  "description": "One expense within a claim with category, tax, evidence, policy result, and allocation.",
  "identity": ["tenant_id", "line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "claim_id", "type": "ref(ExpenseClaim)", "required": true},
    {"name": "line_number", "type": "integer", "required": true},
    {"name": "expense_type", "type": "enum(OUT_OF_POCKET|MILEAGE|PER_DIEM|CORPORATE_CARD)", "required": true},
    {"name": "category_id", "type": "ref(ExpenseCategory)", "required": true},
    {"name": "expense_date", "type": "date", "required": true},
    {"name": "merchant", "type": "string(160)", "required": false},
    {"name": "description", "type": "string(240)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "exchange_rate", "type": "decimal(18,8)", "required": true},
    {"name": "rate_date", "type": "date", "required": true},
    {"name": "rate_source", "type": "string(40)", "required": true},
    {"name": "tax_code", "type": "string(24)", "required": false},
    {"name": "recovery_rate", "type": "decimal(7,4)", "required": true},
    {"name": "recoverable_tax", "type": "money", "required": true},
    {"name": "non_recoverable_tax", "type": "money", "required": true},
    {"name": "policy_id", "type": "ref(ExpensePolicy)", "required": true},
    {"name": "policy_excess", "type": "money", "required": true},
    {"name": "receipt_id", "type": "ref(ReceiptEvidence)", "required": false},
    {"name": "cost_center_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(DRAFT|VALID|EXCEPTION|REJECTED|POSTED)", "required": true}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "recoverable_tax.amount + non_recoverable_tax.amount = tax_amount.amount",
    "tax_amount is not negative and is not greater than gross_amount",
    "a MILEAGE or PER_DIEM line has exactly one matching detail record",
    "a line at or above the receipt threshold cites an ACTIVE receipt unless an approved RECEIPT_MISSING exception exists",
    "a POSTED line has allocations summing to its cost amount"
  ],
  "lifecycle": "EXP-SM-001"
}
```

#### 2.1.5 ReceiptEvidence

```json
{
  "name": "ReceiptEvidence",
  "description": "A receipt, tax invoice, card slip, or trip record that proves an expense.",
  "identity": ["tenant_id", "receipt_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "claim_id", "type": "ref(ExpenseClaim)", "required": true},
    {"name": "line_id", "type": "ref(ExpenseLine)", "required": false},
    {"name": "document_type", "type": "enum(RECEIPT|TAX_INVOICE|CARD_SLIP|MILEAGE_LOG|PER_DIEM_CALC|OTHER)", "required": true},
    {"name": "supplier_name", "type": "string(160)", "required": false},
    {"name": "supplier_tax_id", "type": "string(40)", "required": false},
    {"name": "receipt_number", "type": "string(60)", "required": false},
    {"name": "receipt_date", "type": "date", "required": true},
    {"name": "receipt_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true},
    {"name": "fingerprint", "type": "string(64)", "required": true},
    {"name": "storage_ref", "type": "string(160)", "required": true},
    {"name": "legibility_result", "type": "enum(VERIFIED|UNVERIFIED|REJECTED)", "required": true},
    {"name": "captured_by", "type": "string(80)", "required": true},
    {"name": "captured_at", "type": "datetime", "required": true},
    {"name": "duplicate_of", "type": "ref(ReceiptEvidence)", "required": false},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED|REJECTED)", "required": true},
    {"name": "version", "type": "integer", "required": true}
  ],
  "invariants": [
    "content_hash and fingerprint are 64 hexadecimal characters",
    "a RECEIPT, TAX_INVOICE, or CARD_SLIP has a supplier_name",
    "a TAX_INVOICE has a supplier_tax_id, a tax_amount, and a receipt_number",
    "one ACTIVE receipt is linked to a given claim line",
    "a SUPERSEDED receipt keeps its prior version and reason",
    "a REJECTED receipt cannot satisfy a receipt requirement"
  ]
}
```

#### 2.1.6 MileageLog

```json
{
  "name": "MileageLog",
  "description": "A business trip in a private vehicle with distance, rate, route, and computed amount.",
  "identity": ["tenant_id", "mileage_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "mileage_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "line_id", "type": "ref(ExpenseLine)", "required": true},
    {"name": "trip_date", "type": "date", "required": true},
    {"name": "vehicle_type", "type": "enum(PRIVATE_CAR|RENTAL|MOTORCYCLE|BICYCLE)", "required": true},
    {"name": "origin", "type": "string(160)", "required": true},
    {"name": "destination", "type": "string(160)", "required": true},
    {"name": "distance", "type": "decimal(12,3)", "required": true},
    {"name": "distance_unit", "type": "enum(MILE|KM)", "required": true},
    {"name": "rate", "type": "decimal(18,6)", "required": true},
    {"name": "rate_effective_date", "type": "date", "required": true},
    {"name": "odometer_start", "type": "decimal(12,1)", "required": false},
    {"name": "odometer_end", "type": "decimal(12,1)", "required": false},
    {"name": "round_trip", "type": "bool", "required": true},
    {"name": "amount", "type": "money", "required": true}
  ],
  "invariants": [
    "distance is greater than zero",
    "amount.amount = ROUND_HALF_UP(distance converted to the rate unit * rate, currency minor units)",
    "odometer_end is empty or greater than or equal to odometer_start",
    "a RENTAL, MOTORCYCLE, or BICYCLE trip uses the rate configured for that vehicle type"
  ]
}
```

#### 2.1.7 PerDiemEntitlement

```json
{
  "name": "PerDiemEntitlement",
  "description": "A travel entitlement for a destination and date range, with full and partial days and meal deductions.",
  "identity": ["tenant_id", "per_diem_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "per_diem_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "line_id", "type": "ref(ExpenseLine)", "required": true},
    {"name": "trip_start", "type": "date", "required": true},
    {"name": "trip_end", "type": "date", "required": true},
    {"name": "destination_country", "type": "string(2)", "required": true},
    {"name": "destination_city", "type": "string(80)", "required": true},
    {"name": "full_days", "type": "integer", "required": true},
    {"name": "partial_days", "type": "integer", "required": true},
    {"name": "full_day_rate", "type": "money", "required": true},
    {"name": "partial_day_percentage", "type": "decimal(7,4)", "required": true},
    {"name": "meals_provided", "type": "integer", "required": true},
    {"name": "meal_deduction", "type": "money", "required": true},
    {"name": "amount", "type": "money", "required": true}
  ],
  "invariants": [
    "trip_end is greater than or equal to trip_start",
    "full_days + partial_days is at least 1 and does not exceed the trip date count",
    "meals_provided is between 0 and 3 × (full_days + partial_days)",
    "amount.amount = full_days * full_day_rate + partial_days * full_day_rate * partial_day_percentage / 100 - meals_provided * meal_deduction"
  ]
}
```

#### 2.1.8 ExpenseAllocation

```json
{
  "name": "ExpenseAllocation",
  "description": "The split of a claim line cost across project and cost center.",
  "identity": ["tenant_id", "allocation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "allocation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "line_id", "type": "ref(ExpenseLine)", "required": true},
    {"name": "project_id", "type": "uuid", "required": false},
    {"name": "cost_center_id", "type": "uuid", "required": true},
    {"name": "cost_type", "type": "enum(DIRECT|INDIRECT|BILLABLE)", "required": true},
    {"name": "allocation_percent", "type": "decimal(7,4)", "required": true},
    {"name": "allocated_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "ACTIVE allocation percentages for a line sum to 100.0000",
    "ACTIVE allocated amounts for a line sum to the line cost amount",
    "a project allocation has a project_id; a non-project allocation has none",
    "a SUPERSEDED allocation keeps its version for audit"
  ]
}
```

---
#### 2.1.9 PolicyException

```json
{
  "name": "PolicyException",
  "description": "A justified, separately approved departure from an expense policy limit or evidence rule.",
  "identity": ["tenant_id", "exception_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "exception_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "claim_id", "type": "ref(ExpenseClaim)", "required": true},
    {"name": "line_id", "type": "ref(ExpenseLine)", "required": false},
    {"name": "exception_type", "type": "enum(LIMIT_EXCEEDED|RECEIPT_MISSING|CATEGORY_RESTRICTED|LATE_SUBMISSION|OTHER)", "required": true},
    {"name": "limit_amount", "type": "money", "required": false},
    {"name": "claimed_amount", "type": "money", "required": true},
    {"name": "excess_amount", "type": "money", "required": true},
    {"name": "justification", "type": "string(400)", "required": true},
    {"name": "requested_by", "type": "string(80)", "required": true},
    {"name": "approved_by", "type": "string(80)", "required": false},
    {"name": "status", "type": "enum(OPEN|APPROVED|REJECTED)", "required": true},
    {"name": "decided_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "excess_amount.amount = claimed_amount.amount - limit_amount.amount when a limit applies",
    "an APPROVED exception has an approver and a justification",
    "the exception approver is not the claimant and not the first-level approver",
    "an exception never changes the policy limit itself"
  ]
}
```

#### 2.1.10 ApprovalDecision

```json
{
  "name": "ApprovalDecision",
  "description": "One approval, rejection, or return decision at a sequence step of the approval route.",
  "identity": ["tenant_id", "decision_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "decision_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "claim_id", "type": "ref(ExpenseClaim)", "required": true},
    {"name": "sequence", "type": "integer", "required": true},
    {"name": "approver_employee_id", "type": "uuid", "required": true},
    {"name": "approver_role", "type": "string(80)", "required": true},
    {"name": "decision", "type": "enum(APPROVED|REJECTED|RETURNED)", "required": true},
    {"name": "functional_claim_amount", "type": "money", "required": true},
    {"name": "authority_limit", "type": "money", "required": true},
    {"name": "decided_at", "type": "datetime", "required": true},
    {"name": "reason", "type": "string(400)", "required": false},
    {"name": "delegated_from", "type": "uuid", "required": false}
  ],
  "invariants": [
    "sequence is unique per claim",
    "an APPROVED decision has authority_limit at or above the functional claim amount",
    "a REJECTED or RETURNED decision has a reason",
    "a delegated decision names the delegating approver"
  ]
}
```

#### 2.1.11 ExpenseAdvance

```json
{
  "name": "ExpenseAdvance",
  "description": "Money paid to an employee before an expense, with outstanding balance and settlement due date.",
  "identity": ["tenant_id", "advance_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "advance_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "purpose", "type": "string(240)", "required": true},
    {"name": "request_date", "type": "date", "required": true},
    {"name": "trip_start", "type": "date", "required": false},
    {"name": "trip_end", "type": "date", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "exchange_rate", "type": "decimal(18,8)", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(REQUESTED|APPROVED|PAID|PARTIALLY_SETTLED|SETTLED|RECOVERY_DUE|WRITTEN_OFF|REJECTED|CANCELLED)", "required": true},
    {"name": "settlement_due_date", "type": "date", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "payment_reference", "type": "string(80)", "required": false}
  ],
  "invariants": [
    "outstanding_amount is not negative and does not exceed amount",
    "a PAID advance cites a payment_reference",
    "a SETTLED advance has outstanding_amount.amount = 0",
    "a RECOVERY_DUE advance has a settlement_due_date in the past"
  ],
  "lifecycle": "EXP-SM-002"
}
```

#### 2.1.12 AdvanceSettlement

```json
{
  "name": "AdvanceSettlement",
  "description": "The application of a claim amount against an advance.",
  "identity": ["tenant_id", "settlement_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "settlement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "advance_id", "type": "ref(ExpenseAdvance)", "required": true},
    {"name": "claim_id", "type": "ref(ExpenseClaim)", "required": true},
    {"name": "settled_amount", "type": "money", "required": true},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "exchange_rate", "type": "decimal(18,8)", "required": true},
    {"name": "settled_at", "type": "datetime", "required": true},
    {"name": "status", "type": "enum(APPLIED|REVERSED)", "required": true}
  ],
  "invariants": [
    "settled_amount.amount is greater than zero",
    "the sum of APPLIED settlements for an advance never exceeds the advance amount",
    "a settlement and its reversal preserve the original rate and amount"
  ]
}
```

#### 2.1.13 ReimbursementBatch

```json
{
  "name": "ReimbursementBatch",
  "description": "A group of approved claims paid together in one currency and cycle.",
  "identity": ["tenant_id", "batch_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "cycle_start", "type": "date", "required": true},
    {"name": "cycle_end", "type": "date", "required": true},
    {"name": "payment_currency", "type": "string(3)", "required": true},
    {"name": "claim_count", "type": "integer", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|ACCEPTED|PAID|PARTIALLY_PAID|REJECTED|CANCELLED)", "required": true},
    {"name": "payment_instruction_ref", "type": "string(80)", "required": false},
    {"name": "submitted_at", "type": "datetime", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "total_amount.amount = SUM of member claim reimbursement amounts in payment_currency",
    "every member claim is POSTED, or APPROVED with a recorded manual posting, when the batch is submitted",
    "every member claim shares the batch payment_currency",
    "a PAID batch cites a settlement for every member claim",
    "batch_number is unique within the tenant"
  ],
  "lifecycle": "EXP-SM-004"
}
```

#### 2.1.14 CorporateCardTransaction

```json
{
  "name": "CorporateCardTransaction",
  "description": "A transaction imported from a corporate-card feed, matched to an employee and a claim line.",
  "identity": ["tenant_id", "card_transaction_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "card_transaction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "external_reference", "type": "string(80)", "required": true, "immutable": true},
    {"name": "card_account_id", "type": "uuid", "required": true},
    {"name": "card_number_last4", "type": "string(4)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": false},
    {"name": "transaction_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "merchant", "type": "string(160)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "personal_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(IMPORTED|MATCHED|CLAIMED|RECONCILED|DISPUTED|EXCLUDED|PERSONAL|QUARANTINED)", "required": true},
    {"name": "matched_line_id", "type": "ref(ExpenseLine)", "required": false},
    {"name": "status_reason", "type": "string(240)", "required": false},
    {"name": "fingerprint", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "external_reference is unique per card account within the tenant",
    "a transaction with a mapped card has an employee_id; an unmapped card is QUARANTINED",
    "personal_amount.amount is between zero and amount.amount",
    "a MATCHED or CLAIMED transaction cites a matched_line_id",
    "a RECONCILED transaction has no outstanding personal_amount",
    "an EXCLUDED or QUARANTINED transaction has a reason and no claim line"
  ],
  "lifecycle": "EXP-SM-003"
}
```

#### 2.1.15 DuplicateCandidate

```json
{
  "name": "DuplicateCandidate",
  "description": "A suspected duplicate receipt, claim line, or card transaction awaiting review.",
  "identity": ["tenant_id", "candidate_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "candidate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_type", "type": "enum(RECEIPT|CLAIM_LINE|CARD_TRANSACTION)", "required": true},
    {"name": "source_id", "type": "uuid", "required": true},
    {"name": "matched_source_type", "type": "enum(RECEIPT|CLAIM_LINE|CARD_TRANSACTION)", "required": true},
    {"name": "matched_source_id", "type": "uuid", "required": true},
    {"name": "match_score", "type": "decimal(7,4)", "required": true},
    {"name": "match_basis", "type": "array(string(40))", "required": true},
    {"name": "status", "type": "enum(OPEN|CONFIRMED_DUPLICATE|NOT_DUPLICATE|MERGED)", "required": true},
    {"name": "reviewed_by", "type": "string(80)", "required": false},
    {"name": "reviewed_at", "type": "datetime", "required": false},
    {"name": "resolution", "type": "string(240)", "required": false}
  ],
  "invariants": [
    "source_id and matched_source_id are different records",
    "match_score is between 0.0000 and 100.0000",
    "a CONFIRMED_DUPLICATE or NOT_DUPLICATE candidate has a reviewer, a time, and a resolution",
    "an OPEN candidate blocks claim approval and reimbursement of the source"
  ],
  "lifecycle": "EXP-SM-006"
}
```

#### 2.1.16 AuditRecord

```json
{
  "name": "AuditRecord",
  "description": "An append-only record of a business change to an expense object.",
  "identity": ["tenant_id", "audit_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "audit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "string(60)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "action", "type": "string(60)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": true},
    {"name": "actor_role", "type": "string(80)", "required": true},
    {"name": "occurred_at", "type": "datetime", "required": true},
    {"name": "prior_state", "type": "string(120)", "required": false},
    {"name": "new_state", "type": "string(120)", "required": false},
    {"name": "reason", "type": "string(400)", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "audit records are append-only and are never updated or deleted",
    "evidence_hash is 64 hexadecimal characters",
    "every approval, rejection, exception, posting, settlement, and retention action has an audit record"
  ]
}
```

### 2.2 External Entity Views

These are local, minimal definitions of data owned by another business domain. EXP never writes them.

```json
{
  "name": "EmployeeView",
  "owner": "Human Resources (HRS)",
  "purpose": "Identify the claimant, the reporting line, the payment currency, and the employment status.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(160)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|ON_LEAVE|TERMINATED)", "required": true},
    {"name": "manager_id", "type": "uuid", "required": false},
    {"name": "department_id", "type": "uuid", "required": false},
    {"name": "default_cost_center_id", "type": "uuid", "required": false},
    {"name": "payment_currency", "type": "string(3)", "required": true},
    {"name": "bank_account_ref", "type": "string(80)", "required": false},
    {"name": "termination_date", "type": "date", "required": false}
  ],
  "freshness": "Read when a claim is created and when an approval route is resolved; the claim keeps an immutable employee snapshot.",
  "fallback": "If HRS is unavailable, claims already in progress continue; new claims are blocked until the employee view is restored."
}
```

```json
{
  "name": "TaxCodeView",
  "owner": "VAT determination (VAT)",
  "purpose": "Supply the tax code, rate, jurisdiction, recovery category, and evidence rule for an expense.",
  "fields": [
    {"name": "tax_code", "type": "string(24)", "required": true},
    {"name": "jurisdiction_code", "type": "string(2)", "required": true},
    {"name": "rate_percent", "type": "decimal(7,4)", "required": true},
    {"name": "recovery_category", "type": "string(40)", "required": true},
    {"name": "default_recovery_rate", "type": "decimal(7,4)", "required": true},
    {"name": "tax_invoice_required", "type": "bool", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true}
  ],
  "freshness": "Read at line validation and snapshotted onto the line with the effective date.",
  "fallback": "A manually maintained tax-code table with the same fields is permitted; the claim is marked as using manual tax data."
}
```

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency (MCR)",
  "purpose": "Supply the approved rate for a currency pair and rate date used in claim, functional, and payment conversion.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_date", "type": "date", "required": true},
    {"name": "rate", "type": "decimal(18,8)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|DAILY|CENTRAL_BANK|MANUAL)", "required": true},
    {"name": "source", "type": "string(60)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|RETIRED)", "required": true},
    {"name": "version", "type": "integer", "required": true}
  ],
  "freshness": "Read when a line is validated and when a claim total is converted; the rate and rate date are snapshotted on the claim and line.",
  "fallback": "A manual rate entered by the Finance Controller, with a source reference, is permitted; the claim is marked as using a manual rate."
}
```

```json
{
  "name": "ProjectCostView",
  "owner": "Project Costing (PRJ)",
  "purpose": "Validate the project, its cost center, its status, and whether the cost is billable.",
  "fields": [
    {"name": "project_id", "type": "uuid", "required": true},
    {"name": "project_code", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(OPEN|ON_HOLD|CLOSED)", "required": true},
    {"name": "cost_center_id", "type": "uuid", "required": true},
    {"name": "billable", "type": "bool", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false}
  ],
  "freshness": "Read when an allocation is added or changed.",
  "fallback": "A manually maintained project list is permitted; a closed project is rejected from new allocations."
}
```

```json
{
  "name": "PaymentSettlementView",
  "owner": "Accounts Payable (ACP)",
  "purpose": "Confirm that a reimbursement or advance instruction was paid, partially paid, rejected, or returned.",
  "fields": [
    {"name": "payment_id", "type": "uuid", "required": true},
    {"name": "instruction_reference", "type": "string(80)", "required": true},
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "paid_amount", "type": "money", "required": true},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(ACCEPTED|PAID|PARTIALLY_PAID|REJECTED|RETURNED)", "required": true},
    {"name": "rejection_reason", "type": "string(240)", "required": false}
  ],
  "freshness": "Received on payment settlement; EXP stores the settlement reference and never changes the payment.",
  "fallback": "A manual settlement register with the same fields is permitted; the reimbursement stays open until settled manually."
}
```

```json
{
  "name": "AccountingPeriodView",
  "owner": "General Ledger (GNL)",
  "purpose": "Confirm whether the accounting period for a posting instruction is open.",
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "status", "type": "enum(OPEN|CLOSED|LOCKED)", "required": true}
  ],
  "freshness": "Checked immediately before a posting instruction is sent.",
  "fallback": "If GNL is unavailable, the claim remains APPROVED and the instruction is queued with a visible status."
}
```

### 2.3 Entity Relationships

1. One `ExpenseCategory` may have child categories and many `ExpensePolicy` records; one policy may
   apply to a legal entity, a country, or a single category.
2. One `ExpenseClaim` has one or more `ExpenseLine` records and exactly one immutable employee
   snapshot. A claim belongs to one legal entity and one claim currency.
3. One `ExpenseLine` has zero or one active `ReceiptEvidence`; a `MILEAGE` line has exactly one
   `MileageLog`; a `PER_DIEM` line has exactly one `PerDiemEntitlement`.
4. One `ExpenseLine` has one or more `ExpenseAllocation` records that sum to its cost amount.
5. One `ExpenseClaim` has zero or more `PolicyException` records, zero or more `ApprovalDecision`
   records in sequence, and zero or more `DuplicateCandidate` records.
6. One `ExpenseAdvance` has zero or more `AdvanceSettlement` records; one settlement applies one
   claim to one advance.
7. One `ReimbursementBatch` contains one or more claims; a claim belongs to at most one open batch.
8. One `CorporateCardTransaction` matches zero or one `ExpenseLine`; one line may aggregate several
   card transactions only when each is individually identified.
9. One `AuditRecord` references any EXP object by type and identifier; it is never a child that
   cascades delete.

### 2.4 State Machines and Lifecycles

| ID | Lifecycle | Meaning |
|---|---|---|
| EXP-SM-001 | Expense claim | From draft capture to closure after reimbursement or full advance offset. |
| EXP-SM-002 | Employee advance | From request to settlement, recovery, or approved write-off. |
| EXP-SM-003 | Corporate-card transaction | From import to reconciliation, exclusion, or dispute resolution. |
| EXP-SM-004 | Reimbursement batch | From batch building to payment or rejection. |
| EXP-SM-005 | Policy version | From draft to active, superseded, or retired with effective dates. |
| EXP-SM-006 | Duplicate candidate | From open suspicion to a reviewed outcome. |

#### 2.4.1 Expense Claim Lifecycle (EXP-SM-001)

`POSTED` means that GNL accepted the expense accounting distribution. EXP creates no journal entry in
this or any other state; the posting is performed by GNL from the instruction defined in §7.6.

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| DRAFT | Submit | Header complete, at least one line, policy validated | SUBMITTED | Document number assigned; policy snapshot stored; duplicate scan requested. |
| SUBMITTED | Begin approval | Duplicate scan complete; approval route resolved | IN_APPROVAL | Approval requests issued; claim locked for editing. |
| IN_APPROVAL | Approve | Every required approval recorded; SoD satisfied; no open duplicate candidate | APPROVED | Approval evidence stored; posting instruction prepared. |
| IN_APPROVAL | Return | Approver requests correction with a reason | RETURNED | Claim editable; prior version retained. |
| IN_APPROVAL | Reject | Approver rejects with a reason | REJECTED | Terminal; no payment or posting. |
| RETURNED | Resubmit | Corrections complete; revalidation passes | SUBMITTED | Version incremented; prior approvals invalidated. |
| DRAFT, RETURNED | Withdraw | Employee withdraws | WITHDRAWN | Terminal; reserved number retired. |
| DRAFT | Cancel | Employee cancels before submission | CANCELLED | Terminal; no accounting effect. |
| APPROVED | Posting accepted | GNL accepts the distribution | POSTED | Posting instruction reference stored; ACP payable recognized by GNL. |
| POSTED | Request reimbursement | Reimbursement amount greater than zero; batch built | REIMBURSEMENT_REQUESTED | Claim added to a batch; payment instruction emitted. |
| REIMBURSEMENT_REQUESTED | Payment settled | ACP confirms payment | REIMBURSED | Settlement reference and paid amount stored. |
| REIMBURSED | Close | All amounts reconciled; no open dispute | CLOSED | Terminal. |
| POSTED | Close | Full advance offset; no reimbursement due | CLOSED | Terminal; advance settlement recorded. |

#### 2.4.2 Employee Advance Lifecycle (EXP-SM-002)

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| REQUESTED | Approve | Within employee and legal-entity limits; approved by authorized role | APPROVED | Approval evidence and settlement due date stored. |
| REQUESTED | Reject | Reason recorded | REJECTED | Terminal; employee notified. |
| REQUESTED, APPROVED | Cancel | No payment made | CANCELLED | Terminal. |
| APPROVED | Disburse | Payment instruction accepted and paid | PAID | Outstanding equals amount; payment reference stored. |
| PAID | Settle partially | 0 < settled < outstanding | PARTIALLY_SETTLED | Outstanding reduced; settlement record created. |
| PAID, PARTIALLY_SETTLED | Settle fully | Settled = outstanding | SETTLED | Terminal; outstanding zero. |
| PAID, PARTIALLY_SETTLED | Reach due date or termination | Due date passed or employee terminated with balance | RECOVERY_DUE | Recovery owner assigned; optional payroll instruction prepared. |
| SETTLED, PARTIALLY_SETTLED | Reverse settlement | An approved settlement reversal restores the balance | PAID, PARTIALLY_SETTLED | Outstanding restored; settlement marked REVERSED. |
| RECOVERY_DUE | Recover | Payment received or payroll deduction confirmed | SETTLED | Terminal; recovery reference stored. |
| RECOVERY_DUE | Write off | Approved write-off with reason | WRITTEN_OFF | Terminal; write-off evidence stored. |

#### 2.4.3 Corporate-Card Transaction Lifecycle (EXP-SM-003)

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| IMPORTED | Match | Amount, date, and merchant within tolerance | MATCHED | Line reference stored. |
| IMPORTED | Claim directly | A new claim line is created from the transaction | CLAIMED | Line reference stored; employee notified. |
| IMPORTED | Quarantine | Card is not mapped to an employee | QUARANTINED | Transaction retained; no claim line; card administrator notified. |
| QUARANTINED | Map card | Card is mapped to an active employee | IMPORTED | Employee link stored; matching attempted. |
| QUARANTINED | Exclude | Reason recorded; not a company expense | EXCLUDED | Terminal; no claim line. |
| MATCHED, CLAIMED | Reconcile | Underlying claim is POSTED or CLOSED | RECONCILED | Card clearing amount confirmed. |
| IMPORTED, MATCHED | Classify personal | Personal amount greater than zero and approved | PERSONAL | Employee receivable created; recovery due date set. |
| IMPORTED, MATCHED, CLAIMED | Dispute | Dispute reason recorded | DISPUTED | Card administrator reviews with the provider. |
| DISPUTED | Resolve | Provider outcome recorded | RECONCILED, EXCLUDED | Card balance adjusted or transaction excluded. |
| IMPORTED | Exclude | Reason recorded; not a company expense | EXCLUDED | Terminal; no claim line. |
| PERSONAL | Recover | Employee pays or payroll deduction confirmed | RECONCILED | Terminal; receivable cleared. |

#### 2.4.4 Reimbursement Batch Lifecycle (EXP-SM-004)

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| DRAFT | Submit | At least one eligible claim; one currency; totals reconcile | SUBMITTED | ACP payment instruction emitted. |
| SUBMITTED | Accept | ACP accepts the instruction | ACCEPTED | Instruction reference stored. |
| SUBMITTED | Reject | ACP rejects with a reason | REJECTED | Claims released for a new batch. |
| ACCEPTED | Pay all | Settlement received for every claim | PAID | Claims move to REIMBURSED. |
| ACCEPTED | Pay partially | Settlement received for some claims | PARTIALLY_PAID | Settled claims move to REIMBURSED; others stay. |
| PARTIALLY_PAID | Pay remainder | Remaining settlements received | PAID | Terminal. |
| DRAFT, SUBMITTED | Cancel | No payment made | CANCELLED | Claims released. |

#### 2.4.5 Policy Version Lifecycle (EXP-SM-005)

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| DRAFT | Activate | Effective date reached; approval recorded; no overlapping active version | ACTIVE | The version applies to lines dated within its range. |
| ACTIVE | Supersede | A later approved version becomes effective | SUPERSEDED | The prior version remains readable and applies only to earlier dates. |
| ACTIVE, SUPERSEDED | Retire | Effective end date reached; submitted claims keep their snapshot | RETIRED | No new line uses the version. |
| DRAFT | Cancel | Never activated | RETIRED | The draft is retained with a reason. |

A category is not versioned. Its status sequence is ACTIVE → SUSPENDED → ACTIVE, and ACTIVE or
SUSPENDED → RETIRED; every transition is audited. A policy version is never deleted. An active
version may not overlap another active version for the same scope and date. A submitted claim keeps
the version it snapshotted, even after the version is superseded or retired.

#### 2.4.6 Duplicate Candidate Lifecycle (EXP-SM-006)

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| OPEN | Confirm duplicate | Reviewer independent of the claimant; evidence reviewed | CONFIRMED_DUPLICATE | Source line blocked; recovery created if already paid. |
| OPEN | Reject suspicion | Reviewer records a reason | NOT_DUPLICATE | Source released; both records retained. |
| OPEN | Merge | Reviewer identifies one economic expense with two records | MERGED | One record remains active; the other is linked and voided. |
| CONFIRMED_DUPLICATE | Reopen | New evidence shows separate expenses | OPEN | The recovery is reversed or adjusted; the audit trail records the reason. |

### 2.5 Key Invariants

1. Every claim line's `gross_amount` equals its `net_amount` plus `tax_amount`, and the claim total
   equals the sum of its line gross amounts.
2. Every monetary value is an exact decimal; no comparison or total is computed in binary floating
   point.
3. A claim is editable only in `DRAFT` or `RETURNED`; from `SUBMITTED` onward every change creates a
   new version.
4. A `POSTED`, `REIMBURSED`, or `CLOSED` claim is immutable except for an append-only audit record.
5. Every line at or above the receipt threshold has an active receipt whose amount equals the line
   gross amount within the configured tolerance, unless an approved RECEIPT_MISSING exception exists
   for that line.
6. Recoverable tax plus non-recoverable tax equals the line tax amount, and recoverable tax never
   exceeds the tax amount.
7. Active allocations for a line sum to 100.0000% and to the line cost amount exactly.
8. A claim cannot be approved by its claimant, by the actor who captured it, or by an approver whose
   authority is below the functional claim amount.
9. An open duplicate candidate blocks approval and reimbursement of its source.
10. A claim's advance offset never exceeds the claim total and never exceeds the sum of eligible
    advance outstanding balances.
11. A reimbursement batch contains only claims of one legal entity and one payment currency, and
    its total equals the sum of member reimbursement amounts.
12. Every imported corporate-card transaction is eventually `RECONCILED` or `EXCLUDED`; none remains
    unmatched beyond the configured escalation window.
13. Every approval, exception, posting, settlement, write-off, and retention action has an audit
    record with an actor, a role, a time, and an evidence hash.
14. A record under legal hold cannot be deleted, purged, or amended even after its retention period.

---
## 3. Functional Requirements

Requirements are grouped by business capability. Priority uses MoSCoW. Every requirement is
acceptable using this specification and the contract stubs in §7.8.

### 3.1 Expense Categories and Policy

#### EXP-FR-001 — Maintain expense categories

- **Priority:** Must
- **Actors:** Expense Administrator
- **Statement:** The module shall maintain an effective-dated expense category with a unique code, a
  default account purpose, a tax-recovery eligibility flag, a default recovery rate, and a
  receipt-required flag, so that every claim line is classified and evaluated consistently.
- **Preconditions:** The category code is unused in the tenant and the default account purpose is
  one of the locally defined purposes in §7.6.
- **Trigger:** A new expense type is introduced or an existing category is changed or retired.
- **Outcome:** An `ExpenseCategory` exists in `ACTIVE`, `SUSPENDED`, or `RETIRED` status; new claim
  lines may select only `ACTIVE` categories.
- **Rules:** EXP-BR-001
- **Acceptance criteria:**
  1. Given an unused code, when a category is created with a valid account purpose and a recovery
     rate of 100.0000, then the category is ACTIVE and selectable on a new line.
  2. Given an existing code in the same tenant, when creation is attempted, then it is rejected with
     EXP-E-001 and the existing category is unchanged.
  3. Given a RETIRED category, when an employee adds a new line, then the category is not selectable
     and the claim remains unchanged.

#### EXP-FR-002 — Maintain an effective-dated expense policy

- **Priority:** Must
- **Actors:** Expense Administrator, Finance Controller
- **Statement:** The module shall maintain an effective-dated expense policy that defines receipt
  thresholds, optional category limits and limit periods, mileage rates, per-diem rates, and meal
  deductions for a legal entity, country, or category, and shall require approval before the policy
  becomes active.
- **Preconditions:** The legal entity exists in the local entity view and the approver is authorized
  for policy approval.
- **Trigger:** A policy is created, a rate or threshold changes, or a policy is retired.
- **Outcome:** A versioned `ExpensePolicy` exists; exactly one version is `ACTIVE` for its scope on a
  given date, and prior versions are `SUPERSEDED`.
- **Rules:** EXP-BR-002
- **Acceptance criteria:**
  1. Given no policy for legal entity LE-01 and country AE, when a policy version 1 with a receipt
     threshold of AED 100.00 is approved effective 2026-01-01, then it is ACTIVE from that date.
  2. Given an active policy for the same scope and date, when a second active policy is approved,
     then it is rejected with EXP-E-046 and the first policy remains active.
  3. Given a policy change effective 2027-01-01, when a line dated 2026-12-31 is validated, then the
     2026 policy version applies.

#### EXP-FR-003 — Resolve the policy for a claim line

- **Priority:** Must
- **Actors:** System, Expense Administrator
- **Statement:** The module shall resolve and snapshot the policy version effective on the line's
  expense date at the moment the line is validated, and shall not re-price a submitted line when a
  later policy version is activated.
- **Preconditions:** The line has a category, an expense date, a legal entity, and a country.
- **Trigger:** Line validation, claim submission, or claim resubmission.
- **Outcome:** The line stores `policy_id`, the resolved thresholds and rates, and a policy snapshot
  reference; the snapshot is immutable after submission.
- **Rules:** EXP-BR-003
- **Acceptance criteria:**
  1. Given a meals line dated 2026-06-15 and a policy effective 2026-06-01 with a daily limit of
     USD 60.00, when the line is validated, then the limit is USD 60.00 and the policy version is
     recorded on the line.
  2. Given a submitted claim snapshotting policy version 3, when policy version 4 becomes active,
     then revalidation of the claim still uses version 3.
  3. Given a line date before the earliest policy effective date, when validation runs, then the
     line is rejected with EXP-E-046 and no policy snapshot is stored.

#### EXP-FR-004 — Configure receipt and evidence requirements

- **Priority:** Must
- **Actors:** Expense Administrator, Tax Reviewer
- **Statement:** The module shall require a receipt for a line when the category requires one or
  when the line gross amount is at or above the applicable receipt threshold, shall require an
  itemized receipt at or above the itemized receipt threshold, and shall require an itemized tax
  invoice when recoverable tax is claimed.
- **Preconditions:** An active policy and category exist for the line's date and scope.
- **Trigger:** Line validation or claim submission.
- **Outcome:** The line is marked evidence-complete or evidence-deficient; a deficient line cannot be
  submitted or approved.
- **Rules:** EXP-BR-004, EXP-BR-010, EXP-BR-011
- **Acceptance criteria:**
  1. Given a receipt threshold of USD 25.00 and a taxi line of USD 18.00 in a category that does not
     require a receipt, when the claim is submitted, then the line is accepted without a receipt.
  2. Given the same threshold and a hotel line of USD 240.00, when the claim is submitted without a
     receipt, then submission is rejected with EXP-E-008 and the claim stays DRAFT.
  3. Given a line claiming USD 12.50 of recoverable tax without a tax invoice, when the claim is
     submitted, then it is rejected with EXP-E-019.

### 3.2 Expense Claim Capture and Lifecycle

#### EXP-FR-005 — Create an expense claim

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall create an expense claim for an active employee with a legal entity,
  a business purpose, a claim date, a claim currency, a reimbursement currency, a functional
  currency, and a unique document number before any line is added.
- **Preconditions:** The employee is ACTIVE or ON_LEAVE in the local employee view and a document
  sequence exists for the legal entity.
- **Trigger:** The employee starts a new expense claim.
- **Outcome:** An `ExpenseClaim` exists in status `DRAFT` with a unique `document_number`, an
  immutable employee snapshot, and `version` 1.
- **Rules:** EXP-BR-005
- **Acceptance criteria:**
  1. Given an active employee and an open sequence, when a claim is created with purpose "Client
     visit — Doha" and claim currency QAR, then a DRAFT claim exists with a unique number and no
     accounting effect.
  2. Given a terminated employee, when a claim is created, then it is rejected with EXP-E-040 and no
     claim is stored.
  3. Given two claims created in the same tenant and legal entity, when both are saved, then their
     document numbers differ and neither is reused.

#### EXP-FR-006 — Add and price an expense line

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall add an expense line with a category, expense date, description,
  net amount, tax amount, gross amount, and cost center, and shall verify that net plus tax equals
  gross and that the gross amount is positive.
- **Preconditions:** The claim is `DRAFT` or `RETURNED`; the category is ACTIVE for the expense date.
- **Trigger:** The employee adds or edits a line.
- **Outcome:** An `ExpenseLine` exists with calculated `gross_amount`, `recoverable_tax`,
  `non_recoverable_tax`, and a status of `DRAFT` or `VALID`.
- **Rules:** EXP-BR-006, EXP-CALC-001, EXP-CALC-008
- **Acceptance criteria:**
  1. Given net USD 250.00 and tax USD 12.50, when the line is saved, then gross is USD 262.50,
     recoverable tax is USD 12.50 at a 100% recovery rate, and non-recoverable tax is USD 0.00.
  2. Given net USD 100.00 and tax USD 15.00 but gross entered as USD 120.00, when the line is saved,
     then it is rejected with EXP-E-005 and no line is added.
  3. Given a tax amount of USD 30.00 on a gross of USD 20.00, when the line is saved, then it is
     rejected with EXP-E-017.

#### EXP-FR-007 — Submit an expense claim

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall submit a claim only when the header is complete, at least one line
  exists, every line passes policy and evidence validation, allocations are complete, the claim is
  within the submission window, and no open duplicate candidate exists.
- **Preconditions:** The claim is `DRAFT` or `RETURNED`; the employee is the claimant.
- **Trigger:** The employee submits the claim.
- **Outcome:** The claim moves to `SUBMITTED`, receives a submission timestamp and a policy snapshot,
  and becomes non-editable except through return or withdrawal.
- **Rules:** EXP-BR-007, EXP-BR-008, EXP-CALC-002
- **Acceptance criteria:**
  1. Given a complete claim with two valid lines, complete allocations, and no duplicate candidate,
     when it is submitted, then it moves to SUBMITTED and the approval route is requested.
  2. Given a claim with no lines, when submission is attempted, then it is rejected with EXP-E-004.
  3. Given a claim whose expense date is 120 days before submission and a 90-day window, when
     submission is attempted without an approved late-submission exception, then it is rejected with
     EXP-E-042.

#### EXP-FR-008 — Amend, withdraw, or cancel a claim

- **Priority:** Must
- **Actors:** Employee, Expense Approver
- **Statement:** The module shall allow a claimant to amend a `RETURNED` claim, to withdraw a
  `DRAFT` or `RETURNED` claim, and to cancel an unsubmitted `DRAFT` claim, and shall create a new
  version and audit record for every such action without deleting the prior version.
- **Preconditions:** The actor is the claimant or an administrator acting with a recorded reason.
- **Trigger:** The employee corrects a returned claim, withdraws it, or cancels it.
- **Outcome:** A new claim version exists in `SUBMITTED`, `WITHDRAWN`, or `CANCELLED` status; prior
  versions and approvals remain readable.
- **Rules:** EXP-BR-007, EXP-BR-009
- **Acceptance criteria:**
  1. Given a RETURNED claim with two approval decisions, when the employee corrects the amount and
     resubmits, then version 2 is SUBMITTED, version 1 remains readable, and the prior approvals are
     invalidated.
  2. Given a SUBMITTED claim, when the employee attempts to amend a line, then the change is
     rejected with EXP-E-003.
  3. Given a DRAFT claim, when the employee cancels it, then the status is CANCELLED, the reserved
     document number is retired, and no reimbursement or posting occurs.

### 3.3 Receipts and Evidence

#### EXP-FR-009 — Attach receipt evidence

- **Priority:** Must
- **Actors:** Employee, Corporate Card Administrator
- **Statement:** The module shall attach receipt evidence to a claim or line with a document type, a
  supplier, a receipt date, a receipt amount, a currency, and a content hash, and shall keep every
  version of the evidence.
- **Preconditions:** The claim is `DRAFT` or `RETURNED`; the attachment is readable and not empty.
- **Trigger:** The employee or card administrator attaches a receipt.
- **Outcome:** A `ReceiptEvidence` record exists in `ACTIVE` status with a fingerprint and a storage
  reference; the prior active receipt, if any, becomes `SUPERSEDED`.
- **Rules:** EXP-BR-010, EXP-BR-011
- **Acceptance criteria:**
  1. Given a readable receipt for USD 262.50 dated 2026-03-04, when it is attached to a line, then an
     ACTIVE receipt exists with a 64-character fingerprint and the line cites it.
  2. Given an empty or unreadable attachment, when it is attached, then it is rejected with EXP-E-011
     and the line remains evidence-deficient.
  3. Given an existing active receipt, when a replacement is attached with a reason, then the prior
     receipt becomes SUPERSEDED and both versions remain retrievable.

#### EXP-FR-010 — Validate receipt content

- **Priority:** Must
- **Actors:** Expense Administrator, Tax Reviewer
- **Statement:** The module shall validate that a receipt shows the supplier, receipt date, receipt
  amount, currency, and receipt number, and that a tax invoice additionally shows the supplier tax
  registration and the tax amount before the receipt can satisfy an evidence requirement.
- **Preconditions:** Receipt evidence exists and is linked to a claim.
- **Trigger:** Receipt attachment or claim submission.
- **Outcome:** The receipt is `VERIFIED` or `REJECTED`; only a `VERIFIED` receipt satisfies the
  requirement, and the validation result and evidence hash are retained.
- **Rules:** EXP-BR-011
- **Acceptance criteria:**
  1. Given a receipt showing supplier "Gulf Hotel", date 2026-02-11, amount AED 1,050.00, currency
     AED, and receipt number 88421, when validated, then it is VERIFIED.
  2. Given a tax invoice missing the supplier tax registration while the line claims recoverable tax,
     when validated, then it is REJECTED with EXP-E-009 and recoverable tax cannot be claimed on that
     line until the evidence is corrected or the recovery rate is set to 0.0000.
  3. Given a verified receipt, when the same receipt content is validated again, then the content hash
     is unchanged and no duplicate verification record is created.

#### EXP-FR-011 — Match a receipt to its line

- **Priority:** Must
- **Actors:** Employee, Expense Administrator
- **Statement:** The module shall require the receipt amount to equal the line gross amount within the
  configured receipt tolerance, and shall support one receipt covering several lines only when the
  receipt total equals the sum of those lines.
- **Preconditions:** A verified receipt and at least one line exist.
- **Trigger:** Line validation or claim submission.
- **Outcome:** The line is marked evidence-matched; a mismatch blocks submission until corrected or an
  approved receipt exception exists.
- **Rules:** EXP-BR-012, EXP-CALC-001
- **Acceptance criteria:**
  1. Given a line of USD 262.50 and a receipt of USD 262.50, when matched, then the line is
     evidence-matched.
  2. Given a line of USD 262.50 and a receipt of USD 260.00 with a tolerance of USD 0.00, when
     matched, then it is rejected with EXP-E-010.
  3. Given one receipt of USD 500.00 covering lines of USD 300.00 and USD 200.00, when both lines are
     matched to it, then the combined match succeeds and the receipt remains linked to both.

### 3.4 Policy Validation and Exceptions

#### EXP-FR-012 — Validate a claim against policy

- **Priority:** Must
- **Actors:** System, Expense Approver
- **Statement:** The module shall validate every line against the policy snapshot for its category,
  date, and scope, calculate any policy excess, and present the claim as within policy, within policy
  with an exception, or outside policy.
- **Preconditions:** The policy is resolved and the line amounts are calculated.
- **Trigger:** Claim submission or resubmission.
- **Outcome:** Each line has a policy result and a `policy_excess` amount; the claim can proceed only
  when every excess has an approved exception.
- **Rules:** EXP-BR-013, EXP-CALC-002
- **Acceptance criteria:**
  1. Given a daily meals limit of USD 60.00 and a line of USD 50.00, when validated, then the policy
     excess is USD 0.00 and the line is within policy.
  2. Given the same limit and a line of USD 75.50, when validated, then the policy excess is USD
     15.50 and submission requires an approved exception.
  3. Given a line of USD 75.50 with an approved exception for USD 15.50, when the claim is submitted,
     then the claim is accepted and the exception is cited on the line.

#### EXP-FR-013 — Record a policy exception

- **Priority:** Must
- **Actors:** Employee, Expense Approver, Finance Controller
- **Statement:** The module shall record a policy exception with a type, the claimed and limit
  amounts, the excess, a written justification, and a separate approval by an approver above the
  first-level approver, and shall never change the underlying policy limit.
- **Preconditions:** A policy validation has produced an excess or an evidence deficiency.
- **Trigger:** The employee requests an exception or an approver decides one.
- **Outcome:** A `PolicyException` exists in `OPEN`, `APPROVED`, or `REJECTED` status; an approved
  exception cites the approver, the time, and the justification.
- **Rules:** EXP-BR-014
- **Acceptance criteria:**
  1. Given a USD 15.50 excess, when an authorized approver approves an exception with justification
     "Client entertainment approved by sales director", then the exception is APPROVED and the line
     can proceed.
  2. Given an exception request without justification, when it is saved, then it is rejected with
     EXP-E-013.
  3. Given an exception requested by the claimant and approved by the same person, when approval is
     attempted, then it is rejected with EXP-E-027.

#### EXP-FR-014 — Block prohibited expenses

- **Priority:** Must
- **Actors:** Expense Administrator, Expense Approver
- **Statement:** The module shall block a claim line whose category is prohibited for the legal
  entity, whose participant is the claimant alone where the policy requires a business guest, or
  whose purpose is a personal or non-business expense, and shall not allow a policy exception for a
  prohibited item.
- **Preconditions:** The category policy defines prohibited categories and participant rules.
- **Trigger:** Line validation or claim submission.
- **Outcome:** The line is `REJECTED` with a business error; the claim cannot be submitted while the
  line remains on it.
- **Rules:** EXP-BR-015
- **Acceptance criteria:**
  1. Given a legal entity that prohibits alcohol, when a line in the alcohol category is added, then
     it is rejected with EXP-E-015.
  2. Given a meals policy requiring a named business guest for amounts above USD 100.00, when a
     USD 140.00 line names no guest, then it is rejected with EXP-E-015.
  3. Given a prohibited line with a requested exception, when the exception is submitted, then it is
     rejected with EXP-E-015 regardless of the approver.

---
### 3.5 Mileage and Per Diem

#### EXP-FR-015 — Capture a mileage expense

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall capture a mileage expense with a trip date, origin, destination,
  vehicle type, distance, distance unit, and either odometer readings or an approved route distance,
  and shall reject a trip whose distance is zero or negative or whose odometer end is below its
  start.
- **Preconditions:** The claim is editable and a mileage policy exists for the trip date.
- **Trigger:** The employee records a business trip in a private vehicle.
- **Outcome:** A `MileageLog` exists and is linked to exactly one `MILEAGE` expense line.
- **Rules:** EXP-BR-016, EXP-BR-017
- **Acceptance criteria:**
  1. Given a trip of 142.500 miles with odometer start 18,240.0 and end 18,382.5, when the mileage
     line is saved, then the distance is 142.500 miles and the line is valid.
  2. Given a trip where odometer end is below odometer start, when the line is saved, then it is
     rejected with EXP-E-022.
  3. Given a company-car trip submitted with vehicle type COMPANY_CAR, when a mileage line is
     created, then it is rejected with EXP-E-023 and no mileage line is stored.

#### EXP-FR-016 — Calculate the mileage amount

- **Priority:** Must
- **Actors:** System
- **Statement:** The module shall calculate the mileage amount as the distance multiplied by the
  mileage rate effective on the trip date, convert the distance when the trip unit differs from the
  policy unit, and round the result half-up to the currency minor units.
- **Preconditions:** The trip distance, unit, and trip-date rate are present and positive.
- **Trigger:** Mileage line validation or recalculation.
- **Outcome:** The line net and gross amounts equal the calculated mileage amount, and the rate and
  effective date are retained on the line.
- **Rules:** EXP-BR-016, EXP-CALC-003
- **Acceptance criteria:**
  1. Given 142.500 miles at USD 0.670000 per mile, when calculated, then the amount is USD 95.48
     (142.500 × 0.670000 = 95.475, rounded half-up).
  2. Given 100.000 km at a policy rate of USD 0.400000 per km, when calculated, then the amount is
     USD 40.00.
  3. Given 10.000 miles at a policy rate of USD 0.670000 per km, when calculated, then the distance
     is converted at 1 mile = 1.609344 km and the amount is USD 10.78
     (10.000 × 1.609344 × 0.670000 = 10.7826, rounded half-up).

#### EXP-FR-017 — Capture a per-diem entitlement

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall capture a per-diem entitlement with a trip start and end date, a
  destination country and city, the number of full and partial days, the meals provided, and the
  policy rate, and shall reject overlapping entitlements for the same employee and date.
- **Preconditions:** The claim is editable and a per-diem policy exists for the destination and dates.
- **Trigger:** The employee claims a travel allowance.
- **Outcome:** A `PerDiemEntitlement` exists and is linked to exactly one `PER_DIEM` expense line.
- **Rules:** EXP-BR-018
- **Acceptance criteria:**
  1. Given a trip from 2026-04-06 to 2026-04-08 to Doha with no meals provided, when captured, then
     the entitlement is valid with three full days and no overlap.
  2. Given an existing entitlement for 2026-04-06 to 2026-04-08, when a second entitlement for
     2026-04-08 to 2026-04-09 is captured, then it is rejected with EXP-E-024.
  3. Given a trip end date earlier than the start date, when captured, then it is rejected with
     EXP-E-025.

#### EXP-FR-018 — Calculate the per-diem amount

- **Priority:** Must
- **Actors:** System
- **Statement:** The module shall calculate the per-diem amount as full days at the full-day rate plus
  partial days at the configured partial-day percentage, less the configured deduction for each meal
  provided, and round half-up to the currency minor units.
- **Preconditions:** The entitlement days, rates, and meal counts are present and valid.
- **Trigger:** Per-diem line validation or recalculation.
- **Outcome:** The per-diem line net and gross amounts equal the calculated entitlement, and the rate,
  percentage, and deductions are retained.
- **Rules:** EXP-BR-018, EXP-CALC-004
- **Acceptance criteria:**
  1. Given 3 full days at USD 75.00, 1 partial day at 50%, and 2 meals provided at USD 15.00 each,
     when calculated, then the amount is USD 232.50
     (225.00 + 37.50 − 30.00).
  2. Given 2 full days at AED 250.00 and no meals provided, when calculated, then the amount is
     AED 500.00.
  3. Given 1 full day at USD 75.00 and 4 meals provided at USD 15.00, when calculated, then the amount
     is USD 15.00 and the calculation is flagged for review because the deduction exceeds the meal
     portion of the rate.

### 3.6 Currency and Tax

#### EXP-FR-019 — Capture a foreign-currency expense

- **Priority:** Must
- **Actors:** Employee, System
- **Statement:** The module shall record the claim currency, the reimbursement currency, the
  functional currency, and the exchange rate used, and shall convert each line to the functional
  currency at the rate effective on the expense date unless the policy names a different rate date.
- **Preconditions:** The currency codes are valid ISO 4217 codes and a rate exists for the required
  date and currency pair.
- **Trigger:** A line is saved in a currency different from the functional currency.
- **Outcome:** The line stores the rate, rate date, and rate source; the claim stores the functional
  total calculated from the line amounts and rates.
- **Rules:** EXP-BR-019, EXP-CALC-005
- **Acceptance criteria:**
  1. Given a EUR 120.00 line on a claim whose functional currency is USD and a EUR→USD rate of
     1.085000, when saved, then the functional amount is USD 130.20.
  2. Given a currency pair with no rate for the expense date, when the line is saved, then it is
     rejected with EXP-E-016.
  3. Given a claim currency equal to the functional currency, when the line is saved, then the rate
     is 1.000000 and no conversion difference is recorded.

#### EXP-FR-020 — Determine tax and tax recovery

- **Priority:** Must
- **Actors:** Tax Reviewer, System
- **Statement:** The module shall determine each line's tax code, tax amount, recovery rate,
  recoverable tax, and non-recoverable tax, and shall add non-recoverable tax to the expense cost
  rather than to the recoverable tax balance.
- **Preconditions:** A valid tax code exists for the jurisdiction and expense date, and the category
  is eligible for recovery.
- **Trigger:** Line validation or tax review.
- **Outcome:** Recoverable tax and non-recoverable tax are calculated and stored on the line; the
  recoverable amount is included in the tax-recovery evidence.
- **Rules:** EXP-BR-020, EXP-BR-021, EXP-CALC-008
- **Acceptance criteria:**
  1. Given net AED 1,000.00 and VAT 5.00%, when the line is validated at a 100% recovery rate, then
     tax is AED 50.00, recoverable tax is AED 50.00, and expense cost is AED 1,000.00.
  2. Given net AED 1,000.00 and VAT 5.00% in a category with 0% recovery, when validated, then
     recoverable tax is AED 0.00 and expense cost is AED 1,050.00.
  3. Given a tax amount that exceeds the line gross, when validated, then it is rejected with EXP-E-017.

#### EXP-FR-021 — Provide VAT recovery evidence

- **Priority:** Must
- **Actors:** Tax Reviewer, Finance Controller
- **Statement:** The module shall record, for every recoverable tax amount, the tax code, the tax
  invoice reference, the supplier tax registration, the recovery rate, the recoverable amount, and
  the period in which recovery is claimed, and shall report the evidence to the tax process.
- **Preconditions:** The line claims recoverable tax; a verified tax invoice is required before the
  amount can be approved for recovery.
- **Trigger:** Claim approval or the tax-recovery reporting cycle.
- **Outcome:** A recoverable tax record exists with complete evidence; the VAT recovery report ties
  each amount to a claim line and a tax document.
- **Rules:** EXP-BR-020, EXP-BR-021
- **Acceptance criteria:**
  1. Given a verified tax invoice with supplier tax registration 100123456700003 and VAT AED 50.00,
     when the claim is approved, then the recovery record cites the invoice and the AED 50.00.
  2. Given a line with recoverable tax but no verified tax invoice, when approval is attempted, then
     it is rejected with EXP-E-019; the line can proceed only with a valid tax invoice or with the
     recovery rate set to 0.0000, making the tax non-recoverable.
  3. Given a recovery rate change effective after the expense date, when the report is produced, then
     the rate effective on the expense date is used and the rate is shown.

#### EXP-FR-022 — Convert claim totals for approval and payment

- **Priority:** Must
- **Actors:** System, Expense Approver
- **Statement:** The module shall convert each line to the functional currency using its rate snapshot
  and convert the claim functional total to the reimbursement currency for payment using the claim
  payment rate, and shall round each converted total half-up to the target currency minor units.
- **Preconditions:** The claim has lines, a rate for each line, a payment rate, and a reimbursement
  currency.
- **Trigger:** Claim submission, approval, or reimbursement batch building.
- **Outcome:** The claim stores `functional_total` and `reimbursement_amount` with the rates used, and
  approval decisions compare against the functional total.
- **Rules:** EXP-BR-022, EXP-CALC-005
- **Acceptance criteria:**
  1. Given a claim total of EUR 500.00, a EUR→USD functional rate of 1.085000, and a USD→AED payment
     rate of 3.672500, when totals are calculated, then functional total is USD 542.50 and payment
     amount is AED 1,992.33 (542.50 × 3.6725 = 1,992.33125).
  2. Given a EUR 100.00 claim and a 1,000.00 USD approval threshold, when the functional total is
     USD 1,085.00, then the claim requires the level-1 approval.
  3. Given a claim already converted and approved, when the rate source publishes a later rate, then
     the approved functional total does not change.

### 3.7 Project and Cost-Center Allocation

#### EXP-FR-023 — Allocate an expense line

- **Priority:** Must
- **Actors:** Employee, Expense Administrator
- **Statement:** The module shall allocate an expense line's cost amount, being net plus
  non-recoverable tax, across one or more project and cost-center combinations by percentage, and
  shall calculate each allocated amount with the residual assigned to the largest allocation.
- **Preconditions:** The project and cost center are valid for the legal entity and expense date; the
  line is editable.
- **Trigger:** The employee adds or changes an allocation.
- **Outcome:** One or more `ExpenseAllocation` records exist in `ACTIVE` status with allocated amounts
  summing to the line cost amount.
- **Rules:** EXP-BR-042, EXP-CALC-007
- **Acceptance criteria:**
  1. Given a line cost of USD 100.00 split equally across three cost centers, when allocations are
     calculated, then the amounts are USD 33.34, USD 33.33, and USD 33.33 and the total is USD 100.00.
  2. Given a project that is CLOSED on the expense date, when an allocation is added, then it is
     rejected with EXP-E-021.
  3. Given a line with one allocation of 100.0000%, when a second allocation of 50.0000% is added,
     then the total becomes 150.0000% and the claim fails allocation validation with EXP-E-020.

#### EXP-FR-024 — Enforce allocation completeness

- **Priority:** Must
- **Actors:** System
- **Statement:** The module shall require every claim line to have active allocations whose
  percentages sum to exactly 100.0000 and whose amounts sum to the line cost amount before the claim
  can be submitted, posted, or reimbursed.
- **Preconditions:** The claim has at least one line and each line has a cost amount.
- **Trigger:** Claim submission, posting instruction, or reimbursement batch building.
- **Outcome:** Allocation validation passes or the claim is blocked with a business error naming the
  deficient line.
- **Rules:** EXP-BR-042, EXP-CALC-007
- **Acceptance criteria:**
  1. Given two allocations of 60.0000% and 40.0000% on a USD 250.00 cost, when validated, then the
     percentages total 100.0000% and amounts total USD 250.00.
  2. Given allocations totalling 99.9900%, when the claim is submitted, then it is rejected with
     EXP-E-020.
  3. Given a line with no allocation, when a posting instruction is requested, then the instruction is
     blocked with EXP-E-020 and no GNL instruction is emitted.

#### EXP-FR-025 — Reallocate a posted claim

- **Priority:** Should
- **Actors:** Expense Administrator, Finance Controller
- **Statement:** The module shall reallocate a posted claim by superseding the prior allocation,
  creating a new allocation version, and emitting a correction instruction to GNL that reverses the
  original distribution and posts the corrected one, provided the accounting period is open.
- **Preconditions:** The claim is `POSTED`, `REIMBURSED`, or `CLOSED`; the correction period is open;
  the actor has reallocation authority.
- **Trigger:** A cost-center or project correction is requested after posting.
- **Outcome:** New `ACTIVE` allocations exist, prior allocations are `SUPERSEDED`, an audit record
  cites the reason, and a correction instruction is sent to GNL.
- **Rules:** EXP-BR-042, EXP-BR-039
- **Acceptance criteria:**
  1. Given a POSTED claim allocated 100% to CC-100, when it is reallocated to CC-200 with a reason,
     then the new allocation is ACTIVE, the old is SUPERSEDED, and a correction instruction is
     emitted.
  2. Given a closed accounting period, when reallocation is attempted, then it is rejected with
     EXP-E-039 and the original allocation remains active.
  3. Given a reallocation whose amounts do not sum to the line cost, when submitted, then it is
     rejected with EXP-E-020 and no correction instruction is emitted.

### 3.8 Approval Workflow

#### EXP-FR-026 — Determine the approval route

- **Priority:** Must
- **Actors:** System
- **Statement:** The module shall determine the approval route from the functional claim amount, the
  cost-center owner, the project owner, and the presence of a policy exception, and shall require the
  highest applicable level plus one level for an approved exception.
- **Preconditions:** The claim is `SUBMITTED`, the functional total is calculated, and the employee's
  reporting line and dimension owners are known.
- **Trigger:** Claim submission.
- **Outcome:** An ordered approval route exists with one or more steps, each naming a role, an
  authority limit, and an approver; an unresolved route blocks the claim with EXP-E-044.
- **Rules:** EXP-BR-023, EXP-BR-022
- **Acceptance criteria:**
  1. Given a functional claim of USD 800.00, a level-1 threshold of USD 1,000.00, and no exception,
     when the route is resolved, then one line-manager approval is required.
  2. Given a functional claim of USD 7,500.00 and thresholds of USD 1,000.00 and USD 5,000.00, when
     resolved, then line-manager, level-1, and level-2 approvals are required in sequence.
  3. Given a claim with an approved policy exception, when the route is resolved, then one additional
     approval level above the amount-based level is required.

#### EXP-FR-027 — Record an approval, rejection, or return

- **Priority:** Must
- **Actors:** Line Manager, Expense Approver, Finance Controller
- **Statement:** The module shall record each approval decision with the claim, sequence, approver,
  role, authority limit, functional claim amount, decision, time, and reason, and shall reject or
  return a claim only with a written reason.
- **Preconditions:** The claim is `IN_APPROVAL` and the actor is the current step approver.
- **Trigger:** The approver approves, rejects, or returns the claim.
- **Outcome:** An `ApprovalDecision` exists; the claim moves to `APPROVED`, `REJECTED`, or `RETURNED`
  according to the decision and the remaining route.
- **Rules:** EXP-BR-024, EXP-BR-025
- **Acceptance criteria:**
  1. Given a claim requiring two approvals, when the first approver approves at sequence 1, then the
     decision is recorded and the claim remains IN_APPROVAL for sequence 2.
  2. Given the final required approval, when the approver approves, then the claim becomes APPROVED
     and the approval time is recorded.
  3. Given a rejection without a reason, when submitted, then it is rejected with EXP-E-028 and the
     claim remains IN_APPROVAL.

#### EXP-FR-028 — Enforce approval segregation of duties

- **Priority:** Must
- **Actors:** System, Internal Auditor
- **Statement:** The module shall prevent the claimant from approving their own claim, prevent the
  actor who captured or altered a claim from approving it, and prevent an approver from approving an
  amount above their recorded authority or outside an active delegation.
- **Preconditions:** The approval route and the actor's role, authority, and delegation are known.
- **Trigger:** An approval decision is attempted.
- **Outcome:** The decision is accepted only when the segregation-of-duties and authority checks pass;
  otherwise it is rejected with a business error and the claim state is unchanged.
- **Rules:** EXP-BR-024
- **Acceptance criteria:**
  1. Given a claim captured and submitted by employee E-100, when E-100 is also the line manager and
     attempts approval, then it is rejected with EXP-E-027.
  2. Given an approver with a USD 1,000.00 authority limit and a USD 1,500.00 functional claim, when
     approval is attempted, then it is rejected with EXP-E-026.
  3. Given an approver acting under an active delegation for a named delegator, when the decision is
     recorded, then the decision cites the delegator and the audit record shows both actors.

#### EXP-FR-029 — Delegate approval authority

- **Priority:** Should
- **Actors:** Line Manager, Expense Approver, Finance Controller
- **Statement:** The module shall allow an approver to delegate approval authority for a date range
  and amount limit to another active employee, shall reject self-delegation, and shall expire the
  delegation automatically at the end of the range.
- **Preconditions:** The delegator holds the authority being delegated and the delegate is an active
  employee.
- **Trigger:** An approver is absent and delegates authority.
- **Outcome:** An effective-dated delegation exists with a delegator, delegate, amount limit, start
  date, and end date; the delegation is cited on every decision made under it.
- **Rules:** EXP-BR-026
- **Acceptance criteria:**
  1. Given an approver with USD 5,000.00 authority, when they delegate USD 2,000.00 for 2026-05-01 to
     2026-05-14, then the delegation is ACTIVE and a USD 1,800.00 claim can be approved by the
     delegate.
  2. Given a delegation from an approver to themselves, when saved, then it is rejected with
     EXP-E-027.
  3. Given an expired delegation, when the delegate attempts approval, then it is rejected with
     EXP-E-026.

### 3.9 Employee Advances

#### EXP-FR-030 — Request an employee advance

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall record an advance request with an employee, legal entity, purpose,
  trip dates where applicable, amount, currency, and functional amount, and shall reject a request
  that exceeds the configured per-advance limit or the employee's maximum outstanding advance.
- **Preconditions:** The employee is active, has no recovery-due balance, and the legal entity permits
  advances.
- **Trigger:** The employee requests money before incurring an expense.
- **Outcome:** An `ExpenseAdvance` exists in `REQUESTED` status with an outstanding amount equal to
  the requested amount and no accounting effect.
- **Rules:** EXP-BR-027
- **Acceptance criteria:**
  1. Given a per-advance limit of USD 3,000.00, when an employee requests USD 2,500.00 for a
     conference, then the advance is REQUESTED.
  2. Given the same limit, when USD 3,500.00 is requested, then it is rejected with EXP-E-029.
  3. Given an employee with an existing outstanding advance of USD 4,500.00 and a maximum of
     USD 5,000.00, when a new USD 1,000.00 advance is requested, then it is rejected with EXP-E-029.

#### EXP-FR-031 — Approve and disburse an advance

- **Priority:** Must
- **Actors:** Line Manager, Finance Controller, Accounts Payable Specialist
- **Statement:** The module shall approve an advance only by an authorized approver and shall disburse
  it only through an Accounts Payable payment instruction, recording the payment reference and
  reducing no balance until the payment is confirmed.
- **Preconditions:** The advance is `REQUESTED` and the approver has authority for the functional
  amount.
- **Trigger:** Approval or payment confirmation.
- **Outcome:** The advance moves to `APPROVED`, then `PAID` with `outstanding_amount` equal to the
  advance amount and a settlement due date.
- **Rules:** EXP-BR-027
- **Acceptance criteria:**
  1. Given a USD 2,500.00 advance within the approver's authority, when approved, then it is APPROVED
     and a settlement due date 14 days after the trip end is set.
  2. Given an approved advance, when ACP confirms payment, then it is PAID with USD 2,500.00
     outstanding and a payment reference.
  3. Given a payment rejection, when the settlement is returned, then the advance remains APPROVED and
     the rejection reason is recorded.

#### EXP-FR-032 — Settle an advance against a claim

- **Priority:** Must
- **Actors:** System, Expense Administrator
- **Statement:** The module shall settle eligible advances against an approved claim, oldest advance
  first, for an amount not exceeding either the advance outstanding balance or the claim reimbursable
  amount, and shall record each settlement separately.
- **Preconditions:** The claim is `APPROVED` or `POSTED`; the advance belongs to the same employee and
  legal entity; the advance is `PAID` or `PARTIALLY_SETTLED`.
- **Trigger:** Claim approval, posting, or settlement review.
- **Outcome:** One or more `AdvanceSettlement` records exist in `APPLIED` status; the advance
  outstanding and the claim `advance_offset` are reduced; the claim reimbursement amount is the
  remainder.
- **Rules:** EXP-BR-028, EXP-CALC-006
- **Acceptance criteria:**
  1. Given an advance of USD 1,000.00 and an approved claim of USD 850.00, when settled, then USD
     850.00 is applied, the advance remains USD 150.00 outstanding, and reimbursement is USD 0.00.
  2. Given an advance of USD 400.00 and a claim of USD 1,000.00, when settled, then USD 400.00 is
     applied and USD 600.00 is reimbursable.
  3. Given two advances of USD 300.00 and USD 500.00, when a USD 600.00 claim is settled, then the
     older advance is fully applied and USD 300.00 of the newer advance is applied.

#### EXP-FR-033 — Recover an unsettled advance

- **Priority:** Must
- **Actors:** Finance Controller, Payroll Specialist, Expense Administrator
- **Statement:** The module shall move an advance with an outstanding balance past its settlement due
  date, or belonging to a terminated employee, to `RECOVERY_DUE`, assign a recovery owner, and
  support recovery by employee payment, optional payroll deduction, or approved write-off.
- **Preconditions:** The advance is `PAID` or `PARTIALLY_SETTLED` and has a positive outstanding
  balance.
- **Trigger:** The settlement due date passes, the employee terminates, or recovery is initiated.
- **Outcome:** The advance is `RECOVERY_DUE`, `SETTLED`, or `WRITTEN_OFF`; every recovery action stores
  an evidence reference and an audit record.
- **Rules:** EXP-BR-029
- **Acceptance criteria:**
  1. Given a USD 150.00 outstanding advance and a due date of 2026-06-30, when the due date passes,
     then the advance becomes RECOVERY_DUE with an owner and the outstanding remains USD 150.00.
  2. Given a terminated employee with USD 600.00 outstanding, when a payroll deduction is authorized,
     then a deduction request for USD 600.00 is emitted and the advance stays RECOVERY_DUE until the
     deduction is confirmed.
  3. Given a USD 150.00 balance approved for write-off with a reason, when the write-off is recorded,
     then the advance becomes WRITTEN_OFF and no further recovery is attempted.

---
### 3.10 Reimbursement

#### EXP-FR-034 — Build a reimbursement batch

- **Priority:** Must
- **Actors:** Expense Administrator, Finance Controller
- **Statement:** The module shall build a reimbursement batch from approved and posted claims that
  share one legal entity and one payment currency, exclude claims covered by an advance, respect the
  cut-off date, and calculate the batch total as the sum of member reimbursement amounts.
- **Preconditions:** The claims are `POSTED`, or `APPROVED` with a recorded manual posting, have no
  open duplicate candidate, no unresolved card match, and have a positive reimbursement amount.
- **Trigger:** A reimbursement cycle reaches its cut-off.
- **Outcome:** A `ReimbursementBatch` exists in `DRAFT` with a unique number, a claim count, and a
  total equal to the sum of member amounts.
- **Rules:** EXP-BR-030, EXP-BR-031
- **Acceptance criteria:**
  1. Given three approved claims in AED with reimbursement amounts of 1,000.00, 250.00, and 500.00,
     when the batch is built, then the total is AED 1,750.00 and the claim count is 3.
  2. Given an approved claim fully offset by an advance, when the batch is built, then that claim is
     excluded and its status is unchanged.
  3. Given claims in AED and USD in the same run, when a single batch is requested, then it is
     rejected with EXP-E-045 and two currency batches are proposed instead.

#### EXP-FR-035 — Hand a reimbursement batch to Accounts Payable

- **Priority:** Must
- **Actors:** Expense Administrator, Accounts Payable Specialist
- **Statement:** The module shall send a submitted reimbursement batch to Accounts Payable as a
  payment instruction containing the batch, legal entity, currency, total, and one line per employee
  with the amount and payment details, and shall record the instruction reference.
- **Preconditions:** The batch is `DRAFT`, totals reconcile, and every member claim is eligible.
- **Trigger:** The batch is submitted for payment.
- **Outcome:** The batch is `SUBMITTED` with a payment instruction reference; ACP accepts or rejects
  the instruction, and a rejection releases the claims for a new batch.
- **Rules:** EXP-BR-030, EXP-BR-032
- **Acceptance criteria:**
  1. Given a balanced AED 1,750.00 batch with three employees, when submitted, then one instruction
     with three lines is emitted and the batch is SUBMITTED.
  2. Given an ACP rejection for an invalid bank account, when the rejection is received, then the
     batch is REJECTED, the affected claim returns to a re-batchable status, and the reason is stored.
  3. Given the same batch submission replayed with the same idempotency key, when ACP receives it,
     then no second payment instruction is created and the original reference is returned.

#### EXP-FR-036 — Record reimbursement settlement

- **Priority:** Must
- **Actors:** Accounts Payable Specialist, System
- **Statement:** The module shall record the payment settlement for each claim in a batch, update the
  claim to `REIMBURSED` when fully paid, keep it open when partially paid, and close it only when the
  paid amount and the advance offset reconcile to the approved amount.
- **Preconditions:** The batch is `ACCEPTED` or `PARTIALLY_PAID` and a settlement is received.
- **Trigger:** ACP confirms payment, partial payment, or payment return.
- **Outcome:** The claim stores the paid amount and settlement reference; a fully settled claim becomes
  `REIMBURSED` and may become `CLOSED`; a returned payment reopens the receivable.
- **Rules:** EXP-BR-030, EXP-BR-032
- **Acceptance criteria:**
  1. Given an accepted claim of AED 1,000.00, when ACP confirms payment of AED 1,000.00, then the claim
     is REIMBURSED with the payment reference.
  2. Given a batch of two claims where only one is paid, when settlement is recorded, then the batch is
     PARTIALLY_PAID and the unpaid claim remains REIMBURSEMENT_REQUESTED.
  3. Given a payment returned by the bank, when the return is recorded, then the claim returns to
     REIMBURSEMENT_REQUESTED, the batch is PARTIALLY_PAID, and the reason is retained.

#### EXP-FR-037 — Hold or reverse a reimbursement

- **Priority:** Should
- **Actors:** Finance Controller, Internal Auditor
- **Statement:** The module shall place a claim or batch on payment hold when an audit, duplicate, or
  compliance issue arises before payment, and shall reverse a reimbursement when a paid claim is later
  found invalid, by creating a recovery receivable and a GNL reversal instruction rather than
  deleting the payment.
- **Preconditions:** The claim is `POSTED`, `REIMBURSEMENT_REQUESTED`, or `REIMBURSED`; the actor has
  hold or reversal authority.
- **Trigger:** An audit finding, confirmed duplicate, policy breach, or payment error.
- **Outcome:** The claim or batch is held or the reimbursement is reversed with a recovery receivable,
  a reason, an audit record, and a GNL correction instruction where accounting was affected.
- **Rules:** EXP-BR-032, EXP-BR-039
- **Acceptance criteria:**
  1. Given a POSTED claim not yet paid, when a hold is placed with reason "Duplicate investigation",
     then the claim cannot enter a batch until the hold is released.
  2. Given a REIMBURSED claim of USD 500.00 later confirmed as a duplicate, when the reversal is
     recorded, then a USD 500.00 recovery receivable exists and a reversal instruction is emitted.
  3. Given a reversed claim, when the audit trail is reviewed, then the original payment, the reversal,
     the reason, and the actor are all visible and the payment record is not deleted.

### 3.11 Corporate Card

#### EXP-FR-038 — Import corporate-card transactions

- **Priority:** Must
- **Actors:** Corporate Card Administrator
- **Statement:** The module shall import a corporate-card transaction feed with the external
  reference, card account, card last four digits, employee, transaction and posting dates, merchant,
  amount, currency, and tax amount, and shall reject or quarantine a transaction whose external
  reference already exists for that card account.
- **Preconditions:** The card account is mapped to a legal entity and an employee; the feed is
  complete and balanced to its control total.
- **Trigger:** A card feed is received or a file is imported.
- **Outcome:** `CorporateCardTransaction` records exist in `IMPORTED` or `QUARANTINED` status;
  duplicates are rejected with EXP-E-034 and the affected transactions are listed for review.
- **Rules:** EXP-BR-033
- **Acceptance criteria:**
  1. Given a feed of 25 transactions for card account CA-01, when imported, then 25 IMPORTED
     transactions exist and their total equals the feed control total.
  2. Given a feed containing an external reference already imported for the same card account, when
     imported, then the duplicate is rejected with EXP-E-034 and the original is unchanged.
  3. Given a transaction whose card is not mapped to an employee, when imported, then it is stored as
     QUARANTINED with EXP-E-035 and no claim line is created.

#### EXP-FR-039 — Match a card transaction to a claim line

- **Priority:** Must
- **Actors:** Corporate Card Administrator, Employee
- **Statement:** The module shall match an imported card transaction to a claim line when the amount
  is within tolerance, the transaction date is within the configured window, and the merchant matches,
  and shall escalate a transaction that remains unmatched beyond the configured window.
- **Preconditions:** The card transaction is `IMPORTED` or `MATCHED` and a candidate claim line exists.
- **Trigger:** Claim submission, card import, or a matching review.
- **Outcome:** The transaction becomes `MATCHED` or `CLAIMED` with a line reference; an unmatched
  transaction is escalated to the card administrator and appears in the unmatched report.
- **Rules:** EXP-BR-034
- **Acceptance criteria:**
  1. Given a card transaction of USD 240.00 dated 2026-05-10 at "Gulf Hotel" and a claim line of USD
     240.00 dated 2026-05-10, when matched, then the transaction is MATCHED and the line cites it.
  2. Given a transaction of USD 240.00 and a line of USD 230.00 with a USD 5.00 tolerance, when matching
     is attempted, then it is not matched and remains IMPORTED.
  3. Given an unmatched transaction older than the 5-day escalation window, when the daily review runs,
     then it is escalated with EXP-E-035 and listed for the card administrator.

#### EXP-FR-040 — Classify a personal card amount

- **Priority:** Must
- **Actors:** Corporate Card Administrator, Employee
- **Statement:** The module shall classify a personal amount within a corporate-card transaction as an
  employee receivable, shall exclude it from the reimbursable expense, and shall require recovery
  within the configured recovery period.
- **Preconditions:** The card transaction exists and the personal amount is greater than zero and not
  greater than the transaction amount.
- **Trigger:** The employee or card administrator identifies a personal charge.
- **Outcome:** The transaction becomes `PERSONAL` or keeps a personal amount with a recovery due date;
  a receivable is recorded; only the business portion may enter a claim.
- **Rules:** EXP-BR-035
- **Acceptance criteria:**
  1. Given a card transaction of USD 120.00 of which USD 20.00 is personal, when classified, then the
     business amount is USD 100.00, the personal amount is USD 20.00, and a recovery due date is set.
  2. Given a personal amount of USD 20.00 with a recovery period of 30 days, when the period expires
     without payment, then the transaction remains PERSONAL with EXP-E-036 and is included in the
     recovery report.
  3. Given a personal amount equal to the transaction amount, when classified, then no expense line is
     allowed and the full amount is an employee receivable.

#### EXP-FR-041 — Dispute a card transaction

- **Priority:** Should
- **Actors:** Corporate Card Administrator, Finance Controller
- **Statement:** The module shall record a card transaction dispute with a reason, the disputed amount,
  the card provider reference, and the expected resolution date, and shall reconcile or exclude the
  transaction when the provider outcome is received.
- **Preconditions:** The transaction is `IMPORTED`, `MATCHED`, or `CLAIMED` and the dispute is raised
  within the card provider's dispute window.
- **Trigger:** The merchant charge is incorrect, duplicated, or not recognized.
- **Outcome:** The transaction becomes `DISPUTED`; on resolution it becomes `RECONCILED` with an
  adjusted amount or `EXCLUDED` with a reason.
- **Rules:** EXP-BR-034
- **Acceptance criteria:**
  1. Given a USD 240.00 charge disputed as duplicated, when recorded, then the transaction is DISPUTED
     with the provider reference and remains out of the reimbursement batch.
  2. Given a provider outcome crediting USD 240.00, when recorded, then the transaction is RECONCILED
     with zero company cost and the linked claim line is rejected or corrected.
  3. Given a provider outcome rejecting the dispute, when recorded, then the transaction returns to
     CLAIMED and remains payable by the company.

### 3.12 Duplicate Detection

#### EXP-FR-042 — Detect duplicate receipts and claim lines

- **Priority:** Must
- **Actors:** System, Expense Administrator
- **Statement:** The module shall detect a duplicate receipt by its fingerprint and detect a suspected
  duplicate claim line by employee, amount within tolerance, expense date within the configured
  window, merchant similarity, and category, and shall create a `DuplicateCandidate` with a match
  score and the matching basis.
- **Preconditions:** A receipt or line is created or submitted and the duplicate policy is active.
- **Trigger:** Receipt attachment, claim submission, or card import.
- **Outcome:** A duplicate candidate exists in `OPEN` status or no candidate is created; an exact
  fingerprint match is a 100.0000% candidate.
- **Rules:** EXP-BR-036
- **Acceptance criteria:**
  1. Given an existing receipt with fingerprint F and a new receipt with the same fingerprint, when
     the new receipt is attached, then an OPEN candidate with score 100.0000 is created and the claim
     is blocked.
  2. Given a prior line of USD 240.00 dated 2026-05-10 at "Gulf Hotel" and a new line of USD 240.00
     dated 2026-05-12 at "Gulf Hotel", when the new line is submitted within the 90-day window, then a
     candidate is created with the basis amount, date window, and merchant.
  3. Given a new line of USD 240.00 dated 2026-05-10 at "Gulf Hotel" and a prior line of USD 80.00 at
     the same merchant, when detection runs, then no amount-based candidate is created.

#### EXP-FR-043 — Review a duplicate candidate

- **Priority:** Must
- **Actors:** Expense Administrator, Internal Auditor
- **Statement:** The module shall require a reviewer to confirm a duplicate, reject the suspicion as
  not a duplicate, or merge the records, and shall record the reviewer, time, and resolution; a
  confirmed duplicate is rejected and a not-duplicate decision releases the claim.
- **Preconditions:** A duplicate candidate is `OPEN` and the reviewer is independent of the claimant.
- **Trigger:** Duplicate review.
- **Outcome:** The candidate becomes `CONFIRMED_DUPLICATE`, `NOT_DUPLICATE`, or `MERGED`; the source
  claim is blocked, released, or corrected accordingly.
- **Rules:** EXP-BR-037
- **Acceptance criteria:**
  1. Given an OPEN 100.0000% candidate, when the reviewer confirms it, then the duplicate line is
     rejected with EXP-E-032 and the claim cannot proceed while the line remains.
  2. Given an OPEN candidate, when the reviewer records NOT_DUPLICATE with reason "Two separate
     clients, same hotel", then the claim can proceed and both records remain.
  3. Given a confirmed duplicate with a paid duplicate claim, when the resolution is recorded, then a
     recovery receivable and a reversal instruction are created.

#### EXP-FR-044 — Prevent duplicate reimbursement

- **Priority:** Must
- **Actors:** System, Finance Controller
- **Statement:** The module shall block a claim from entering a reimbursement batch when the claim or
  any line has an open or confirmed duplicate candidate, when the same receipt fingerprint has already
  been reimbursed, or when the same card transaction has already been paid, and shall report the block.
- **Preconditions:** A batch is being built or a claim is being submitted for payment.
- **Trigger:** Batch building or payment instruction creation.
- **Outcome:** The claim is excluded with a business error and a duplicate report entry; no payment
  instruction includes the claim.
- **Rules:** EXP-BR-038
- **Acceptance criteria:**
  1. Given a claim with an OPEN duplicate candidate, when the batch is built, then the claim is
     excluded with EXP-E-043.
  2. Given a receipt fingerprint already reimbursed on another claim, when a new claim with the same
     fingerprint is submitted, then it is blocked with EXP-E-032.
  3. Given a card transaction already matched and reimbursed, when it is matched again to a new line,
     then the match is rejected with EXP-E-034.

### 3.13 Self-Service, Audit, and Retention

#### EXP-FR-045 — Provide employee self-service inquiry

- **Priority:** Must
- **Actors:** Employee
- **Statement:** The module shall allow an employee to view only their own claims, lines, receipts,
  advances, settlements, reimbursement status, and policy explanations, and to raise a correction
  request that an authorized administrator resolves with an audit record.
- **Preconditions:** The employee is authenticated in the tenant and is the claimant or the advance
  holder.
- **Trigger:** The employee opens their expense summary or raises a correction request.
- **Outcome:** The employee sees the current status, amount, approval step, and payment date of their
  own records; another employee's records are not visible; a correction request is queued.
- **Rules:** EXP-BR-039
- **Acceptance criteria:**
  1. Given employee E-100 with two claims and one advance, when E-100 opens self-service, then only
     E-100's two claims and one advance are visible with their current statuses.
  2. Given an employee attempting to view E-200's claim, when access is attempted, then the claim is
     not returned and the attempt is audited.
  3. Given a REIMBURSED claim, when the employee raises a correction request for a receipt, then the
     request is queued, the claim stays REIMBURSED, and an administrator decision is required.

#### EXP-FR-046 — Maintain the expense audit trail

- **Priority:** Must
- **Actors:** Internal Auditor, System
- **Statement:** The module shall record an append-only audit record for every creation, change,
  approval, rejection, exception, posting instruction, settlement, hold, reversal, reallocation,
  retention action, and access to another employee's record, including actor, role, time, prior and
  new state, reason, and evidence hash.
- **Preconditions:** Any auditable business action occurs.
- **Trigger:** The action is committed.
- **Outcome:** An `AuditRecord` exists; no audit record is updated or deleted; posted, reimbursed, and
  closed records are immutable except for appended audit facts.
- **Rules:** EXP-BR-039
- **Acceptance criteria:**
  1. Given an approval decision, when it is committed, then an audit record shows the prior status
     IN_APPROVAL, the new status APPROVED, the approver, the time, and the evidence hash.
  2. Given a posted claim, when an edit is attempted, then it is rejected with EXP-E-003 and an audit
     record records the attempted change.
  3. Given an audit export for a claim, when it is produced, then records are in time order and no
     record can be modified or removed by any actor.

#### EXP-FR-047 — Retain and hold expense records

- **Priority:** Must
- **Actors:** Data Protection Officer, Finance Controller, Internal Auditor
- **Statement:** The module shall retain claims, lines, receipts, approvals, exceptions, allocations,
  advances, settlements, card transactions, duplicate decisions, and audit records for the configured
  retention period, prevent deletion while a legal hold applies, and require dual approval before any
  permitted purge.
- **Preconditions:** A record reaches its retention end or a legal hold is applied or released.
- **Trigger:** Retention review, legal hold, or a purge request.
- **Outcome:** Records are retained, held, released, or purged with an audit record; a held record is
  never deleted; a purged record leaves a reconstruction index and a certificate.
- **Rules:** EXP-BR-040
- **Acceptance criteria:**
  1. Given a claim whose retention end is 2036-12-31, when a purge is requested in 2030, then it is
     rejected with EXP-E-041 and the record is unchanged.
  2. Given a legal hold applied to a claim under audit, when the retention end passes, then the record
     remains and the hold is shown.
  3. Given a permitted purge approved by two authorized actors, when it executes, then the business
     records are removed, a purge certificate is retained, and the audit trail remains.

#### EXP-FR-048 — Publish expense events

- **Priority:** Should
- **Actors:** System
- **Statement:** The module shall publish the events in §7.4 with a unique event identifier, version,
  tenant, business key, occurred time, and payload, and shall make publication idempotent so that a
  replay does not create a second business effect.
- **Preconditions:** The triggering business transaction is committed.
- **Trigger:** Claim submission, approval, rejection, reimbursement, advance settlement, card import,
  duplicate flag, or policy activation.
- **Outcome:** One event per business fact is available to consumers; a replay returns the same event
  identifier and payload.
- **Rules:** EXP-BR-041
- **Acceptance criteria:**
  1. Given an approved claim, when the approval transaction commits, then `evt.exp.claim.approved` is
     published once with the claim key and the approved amount.
  2. Given a replay of the same approval event, when the consumer receives it, then the consumer sees
     the same event identifier and does not apply a second effect.
  3. Given a rejected claim, when the rejection commits, then `evt.exp.claim.rejected` is published and
     no approval event is published for that decision.

---
## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Enforcement | Error |
|---|---|---|---|---|
| EXP-BR-001 | A category code is unique within the tenant and a retired category is not selectable. | Categories | Save | EXP-E-001, EXP-E-006 |
| EXP-BR-002 | One policy version is active per legal entity, country, category, and date; activation requires approval. | Policy | Activation | EXP-E-046 |
| EXP-BR-003 | The policy effective on the expense date applies and is snapshotted at validation; a later version never re-prices a submitted line. | Policy | Validation | EXP-E-046 |
| EXP-BR-004 | A receipt is required when the category requires one, when the line gross is at or above the receipt threshold, or when it is at or above the itemized receipt threshold. | Evidence | Validation | EXP-E-008 |
| EXP-BR-005 | A claim requires an active employee, a legal entity, a purpose, a claim currency, and at least one line. | Claims | Save, submit | EXP-E-004, EXP-E-040 |
| EXP-BR-006 | Net plus tax equals gross and the gross amount is positive. | Lines | Save | EXP-E-005 |
| EXP-BR-007 | A claim is editable only in DRAFT or RETURNED; from SUBMITTED onward each change creates a version. | Claims | Save | EXP-E-003 |
| EXP-BR-008 | Submission requires complete evidence, passing policy validation, complete allocations, a resolved route, and no open duplicate. | Claims | Submit | EXP-E-004, EXP-E-008, EXP-E-020, EXP-E-032, EXP-E-044 |
| EXP-BR-009 | A returned or amended claim keeps its prior version and invalidates prior approvals. | Claims | Resubmit | EXP-E-003 |
| EXP-BR-010 | A line at or above the receipt threshold cites an ACTIVE, VERIFIED receipt unless an approved RECEIPT_MISSING exception exists. | Evidence | Validation, approval | EXP-E-008, EXP-E-011 |
| EXP-BR-011 | A receipt shows supplier, date, amount, currency, and receipt number; a tax invoice also shows the supplier tax registration and tax amount. | Evidence | Validation | EXP-E-009 |
| EXP-BR-012 | The receipt amount equals the line gross within the configured tolerance; a split receipt equals the sum of its lines. | Evidence | Matching | EXP-E-010 |
| EXP-BR-013 | A policy limit applies over its period and creates an excess, not an automatic rejection. | Policy | Validation | EXP-E-012 |
| EXP-BR-014 | An exception requires a written justification and approval by an approver above the first level; it never changes the limit. | Exceptions | Approval | EXP-E-013, EXP-E-014 |
| EXP-BR-015 | A prohibited category, a restricted participant, or a personal purpose is blocked and cannot be excepted. | Policy | Validation | EXP-E-015 |
| EXP-BR-016 | Mileage uses the trip-date rate and a positive distance from odometer readings or an approved route. | Mileage | Validation | EXP-E-022, EXP-E-023 |
| EXP-BR-017 | A company car is not reimbursed at a private-vehicle mileage rate. | Mileage | Validation | EXP-E-023 |
| EXP-BR-018 | One per-diem entitlement exists per employee and date; provided meals reduce the entitlement. | Per diem | Validation | EXP-E-024, EXP-E-025 |
| EXP-BR-019 | A foreign-currency line uses the rate on the expense date unless the policy names another date. | Currency | Validation | EXP-E-016 |
| EXP-BR-020 | Tax recovery requires an eligible category, a valid tax code, a tax invoice, and a recovery rate. | Tax | Approval | EXP-E-018, EXP-E-019 |
| EXP-BR-021 | Non-recoverable tax is added to expense cost and is never added to recoverable tax. | Tax | Calculation | EXP-E-017 |
| EXP-BR-022 | Approval thresholds are applied in the functional currency at the claim rate. | Approval | Routing | EXP-E-016 |
| EXP-BR-023 | The approval route is the highest required level by amount and dimension owner, plus one level for an exception. | Approval | Routing | EXP-E-044 |
| EXP-BR-024 | An approver may not approve their own claim, a claim they captured, or an amount above their authority or active delegation. | Approval | Decision | EXP-E-026, EXP-E-027 |
| EXP-BR-025 | A rejection or return requires a written reason and preserves history. | Approval | Decision | EXP-E-028 |
| EXP-BR-026 | A delegation is effective-dated, limited to the delegator's authority, and cannot be to oneself. | Approval | Delegation | EXP-E-026, EXP-E-027 |
| EXP-BR-027 | An advance is limited by employee and legal entity and is paid only after approval. | Advances | Request, pay | EXP-E-029 |
| EXP-BR-028 | Advance settlement is oldest-first and never exceeds the advance outstanding or the claim reimbursable. | Advances | Settlement | EXP-E-030, EXP-E-031 |
| EXP-BR-029 | An advance unpaid after its due date or after termination moves to recovery, with payroll deduction only when authorized. | Advances | Recovery | EXP-E-040 |
| EXP-BR-030 | Reimbursement covers only a claim that is POSTED or has an accepted or manually recorded posting, with no hold, and excludes the advance offset. | Reimbursement | Batch | EXP-E-037, EXP-E-043 |
| EXP-BR-031 | One batch contains one legal entity and one payment currency, and its total equals the sum of members. | Reimbursement | Batch | EXP-E-045 |
| EXP-BR-032 | A payment instruction is idempotent; a rejection releases the claims and never deletes the instruction. | Reimbursement | Payment | EXP-E-038 |
| EXP-BR-033 | A card external reference is unique per card account; a repeated reference is rejected or quarantined. | Card | Import | EXP-E-034 |
| EXP-BR-034 | Card matching uses amount, date, and merchant tolerance; unmatched items escalate after the window. | Card | Matching | EXP-E-035 |
| EXP-BR-035 | A personal card amount is an employee receivable and is never reimbursed as a business expense. | Card | Classification | EXP-E-036 |
| EXP-BR-036 | Duplicate detection uses fingerprint, window, amount tolerance, and merchant similarity. | Duplicates | Detection | EXP-E-032, EXP-E-033 |
| EXP-BR-037 | A confirmed duplicate is rejected; a not-duplicate decision is reasoned and audited. | Duplicates | Review | EXP-E-032 |
| EXP-BR-038 | A claim with an open or confirmed duplicate, or an unresolved card match, cannot be reimbursed. | Duplicates | Batch | EXP-E-043 |
| EXP-BR-039 | The audit trail is append-only; posted, reimbursed, and closed records are immutable except for appended audit facts. | Audit | Continuous | EXP-E-003 |
| EXP-BR-040 | Records are retained for the configured period and a legal hold prevents deletion regardless of expiry. | Retention | Retention | EXP-E-041 |
| EXP-BR-041 | Published events are idempotent and carry the tenant, business key, version, and occurred time. | Events | Publish | — |
| EXP-BR-042 | Active allocations sum to 100.0000% and to the line cost amount; rounding residual goes to the largest allocation. | Allocation | Validation | EXP-E-020 |

### 4.2 Calculation Rules

#### EXP-CALC-001 — Line net, tax, and gross

**Formula:**

```text
gross_amount = net_amount + tax_amount
recoverable_tax = ROUND_HALF_UP(tax_amount × recovery_rate / 100, currency_scale)
non_recoverable_tax = tax_amount − recoverable_tax
line_cost = net_amount + non_recoverable_tax
```

**Rounding:** Tax and gross to the currency minor units; recovery rate to four decimals.

**Example:** Net USD 250.00, tax USD 12.50 at a 100% recovery rate → gross USD 262.50,
recoverable USD 12.50, non-recoverable USD 0.00, line cost USD 250.00.

**Edge cases:** A tax-exempt line has tax 0.00 and recovery 0.00. When a gross amount is captured
tax-inclusive, net is derived as gross minus tax. A tax amount greater than gross is rejected.

#### EXP-CALC-002 — Policy limit and excess

**Formula:**

```text
period_total = SUM(eligible lines in the same category and limit period) + current_line_gross
excess = MAX(0, period_total − limit_amount)
```

**Rounding:** Currency scale after conversion to the functional currency.

**Example:** Daily meals limit USD 60.00; a submitted line of USD 20.00 and a new line of USD 55.50
→ period total USD 75.50 → excess USD 15.50.

**Edge cases:** An eligible line belongs to a SUBMITTED or later claim that is not rejected or
cancelled; a draft line does not count toward a period total. A limit period of CLAIM compares within
one claim; DAY compares all lines on the expense date; MONTH and YEAR use the calendar period. Lines
in another currency are converted to the functional currency before comparison. A missing limit means
no excess.

#### EXP-CALC-003 — Mileage amount

**Formula:**

```text
IF trip_unit <> policy_unit THEN
  distance_in_policy_unit = distance × 1.609344 when converting MILE to KM
  distance_in_policy_unit = distance ÷ 1.609344 when converting KM to MILE
amount = ROUND_HALF_UP(distance_in_policy_unit × rate, currency_scale)
```

**Rounding:** Distance to three decimals before multiplication; amount half-up to currency minor
units.

**Example:** 142.500 miles at USD 0.670000 per mile → USD 95.48. 10.000 miles at a per-km rate of
USD 0.670000 → 16.09344 km × 0.670000 = USD 10.78.

**Edge cases:** A round trip doubles the one-way distance only when the employee marks it as a round
trip. A rate change applies by trip date, not by claim date. A zero or negative distance is rejected.

#### EXP-CALC-004 — Per-diem amount

**Formula:**

```text
meal_allowance = full_days × full_day_rate
partial_allowance = partial_days × full_day_rate × partial_day_percentage / 100
meal_deduction_total = meals_provided × meal_deduction
amount = ROUND_HALF_UP(MAX(0, meal_allowance + partial_allowance − meal_deduction_total), currency_scale)
```

**Rounding:** Currency minor units, half-up.

**Example:** 3 full days at USD 75.00, 1 partial day at 50%, 2 meals provided at USD 15.00 →
USD 232.50.

**Edge cases:** A deduction that exceeds the allowance produces zero, not a negative amount, and is
flagged for review. An overnight trip has at least one day. A same-day trip has a partial day only
when the policy permits it.

#### EXP-CALC-005 — Currency conversion

**Formula:**

```text
functional_exact = SUM(line_gross × line_exchange_rate) for all claim lines
functional_amount = ROUND_HALF_UP(functional_exact, functional_scale)
payment_amount = ROUND_HALF_UP(functional_exact × functional_to_payment_rate, payment_scale)
```

**Rounding:** The stored functional total is rounded at the functional currency scale because it is
the approval and ledger amount. The payment amount is calculated from the unrounded functional value
and rounded once at the payment currency scale; an intermediate rounding is permitted only when a
statutory rule requires it, and the rule is recorded.

**Example:** EUR 500.00 × 1.085000 = USD 542.50; the unrounded USD 542.50 × 3.672500 = AED
1,992.33125, rounded to AED 1,992.33.

**Edge cases:** A claim whose lines share one rate may be calculated from the claim total; the
sum-of-lines result is authoritative when rates differ. A same-currency conversion uses rate
1.000000. A missing rate is an error, never a silent zero. An inverse rate is inverted to 12 decimals
and the inversion is recorded. A rate change after approval does not alter the approved totals. When
the stored functional total and the payment calculation differ by one minor unit because of rounding,
the payment amount records its own calculation basis.

#### EXP-CALC-006 — Advance settlement

**Formula:**

```text
ORDER eligible advances BY paid_at, advance_id
FOR EACH advance:
  applied = MIN(advance.outstanding, remaining_claim)
  remaining_claim = remaining_claim − applied
reimbursement = claim_reimbursable − SUM(applied)
```

**Rounding:** Currency scale; all amounts converted to the claim currency at the claim rate before
comparison.

**Example:** Advance USD 400.00 and claim USD 1,000.00 → applied USD 400.00, reimbursement USD 600.00.
Two advances of USD 300.00 and USD 500.00 against a USD 600.00 claim → USD 300.00 and USD 300.00
applied, USD 200.00 remains on the second advance.

**Edge cases:** A fully offset claim has reimbursement zero and may close after posting. An advance
in another currency is converted at the claim rate and the converted amount is recorded. An applied
amount of zero is not stored as a settlement.

#### EXP-CALC-007 — Allocation residual

**Formula:**

```text
raw_i = line_cost × allocation_percent_i / 100
rounded_i = ROUND_HALF_UP(raw_i, currency_scale)
residual = line_cost − SUM(rounded_i)
largest_i = allocation with the largest rounded amount; tie broken by the lowest allocation_id
allocated_i = rounded_i + residual for largest_i; otherwise rounded_i
```

**Rounding:** Currency minor units on each allocation, then residual to the largest.

**Example:** USD 100.00 split equally across three cost centers → 33.33, 33.33, 33.33, residual
0.01 → 33.34, 33.33, 33.33.

**Edge cases:** A single 100% allocation receives the entire amount. A zero-percent allocation is not
stored. Negative amounts are not permitted. The residual never creates a negative allocation.

#### EXP-CALC-008 — Tax recovery

**Formula:**

```text
recoverable_tax = ROUND_HALF_UP(tax_amount × recovery_rate / 100, currency_scale)
non_recoverable_tax = tax_amount − recoverable_tax
expense_cost = net_amount + non_recoverable_tax
```

**Rounding:** Currency minor units.

**Example:** Net AED 1,000.00, VAT AED 50.00, recovery 50% → recoverable AED 25.00, non-recoverable
AED 25.00, expense cost AED 1,025.00.

**Edge cases:** A recovery rate above 100% is rejected. A category that is not eligible has a 0%
rate. A tax invoice that fails verification sets recovery to zero and records the reason.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| EXP-VR-001 | Claim total equals the sum of line gross amounts. | EXP-E-005 |
| EXP-VR-002 | Net plus tax equals gross and gross is positive. | EXP-E-005 |
| EXP-VR-003 | Every line at or above the receipt threshold has a verified receipt. | EXP-E-008, EXP-E-011 |
| EXP-VR-004 | Receipt amount equals line gross within tolerance. | EXP-E-010 |
| EXP-VR-005 | Active allocations total 100.0000% and the line cost amount. | EXP-E-020 |
| EXP-VR-006 | A conversion rate exists for every foreign-currency line. | EXP-E-016 |
| EXP-VR-007 | Tax amount is not negative and not greater than gross. | EXP-E-017 |
| EXP-VR-008 | Advance offset does not exceed the claim or the eligible outstanding. | EXP-E-030 |
| EXP-VR-009 | The approver's authority covers the functional claim amount. | EXP-E-026 |
| EXP-VR-010 | Claimant, capturer, and approver satisfy segregation of duties. | EXP-E-027 |
| EXP-VR-011 | Per-diem dates do not overlap another entitlement for the same employee. | EXP-E-024 |
| EXP-VR-012 | Mileage distance is positive and the rate is present for the trip date. | EXP-E-022, EXP-E-023 |
| EXP-VR-013 | Batch members share one legal entity and one payment currency. | EXP-E-045 |
| EXP-VR-014 | No open or confirmed duplicate exists for a claim entering approval or payment. | EXP-E-032, EXP-E-043 |
| EXP-VR-015 | No legal hold applies to a record proposed for deletion. | EXP-E-041 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| EXP-E-001 | Expense category code already exists in the tenant. | "This category code is already in use." | Use a new code or edit the existing category. |
| EXP-E-002 | Claim document number already exists. | "This claim number is already in use." | Use the next number from the sequence. |
| EXP-E-003 | Claim is not editable in its current status. | "This claim can no longer be changed in its current status." | Return the claim to the employee or create a new version. |
| EXP-E-004 | Claim has no expense lines. | "Add at least one expense line before submitting." | Add a line. |
| EXP-E-005 | Line amounts are inconsistent or non-positive. | "The line net, tax, and gross amounts do not reconcile." | Correct the amounts. |
| EXP-E-006 | Category is suspended or retired. | "This expense category is not available." | Select an active category. |
| EXP-E-007 | Category is not permitted for the employee or legal entity. | "This category is not permitted for this employee or company." | Select a permitted category or request a policy change. |
| EXP-E-008 | Receipt is missing above the receipt threshold. | "A receipt is required for this expense." | Attach a verified receipt. |
| EXP-E-009 | Receipt content is incomplete. | "The receipt is missing supplier, date, amount, currency, or tax details." | Attach a complete receipt or tax invoice. |
| EXP-E-010 | Receipt amount does not match the line. | "The receipt amount does not match the claimed amount." | Correct the amount or attach the correct receipt. |
| EXP-E-011 | Receipt is not readable or not verified. | "The receipt could not be verified." | Attach a legible copy or request manual verification. |
| EXP-E-012 | Policy limit exceeded without an approved exception. | "This expense exceeds the policy limit by the stated amount." | Reduce the claim or request an exception. |
| EXP-E-013 | Exception has no written justification. | "A justification is required for a policy exception." | Add the business justification. |
| EXP-E-014 | Exception is not approved by the required level. | "The policy exception has not been approved at the required level." | Obtain the additional approval. |
| EXP-E-015 | Expense or participant is prohibited. | "This expense is prohibited by policy." | Remove the line; no exception is allowed. |
| EXP-E-016 | Exchange rate is missing for the currency pair and date. | "No exchange rate is available for this currency and date." | Supply an approved rate or correct the date. |
| EXP-E-017 | Tax amount is invalid. | "The tax amount is negative or greater than the gross amount." | Correct the tax amount. |
| EXP-E-018 | Tax code is not valid for the jurisdiction and date. | "The tax code is not valid for this expense date." | Select a valid tax code. |
| EXP-E-019 | Tax recovery evidence is insufficient. | "Recoverable tax requires a verified tax invoice with the supplier tax registration." | Attach a valid tax invoice or set recovery to zero. |
| EXP-E-020 | Allocation totals do not match 100% or the line cost. | "The allocations do not total the full line cost." | Correct the percentages or amounts. |
| EXP-E-021 | Project or cost center is invalid or closed. | "The selected project or cost center is not open for this date." | Select a valid dimension. |
| EXP-E-022 | Mileage distance is zero, negative, or inconsistent with the odometer. | "The mileage distance is invalid." | Correct the distance or odometer readings. |
| EXP-E-023 | Mileage rate is missing or the vehicle type is not eligible. | "A valid mileage rate or eligible vehicle is required." | Correct the vehicle or policy rate. |
| EXP-E-024 | Per-diem dates overlap another entitlement. | "A per-diem already exists for these dates." | Correct the dates or merge the entitlements. |
| EXP-E-025 | Per-diem destination or dates are missing. | "The per-diem destination and dates are required." | Complete the entitlement. |
| EXP-E-026 | Approver authority is insufficient or the delegation expired. | "Your approval authority does not cover this amount." | Route to an approver with sufficient authority. |
| EXP-E-027 | Self-approval or self-delegation is prohibited. | "You cannot approve or delegate your own claim." | Route to an independent approver. |
| EXP-E-028 | Claim is not approvable or the reason is missing. | "The claim is not in an approvable state or the reason is missing." | Correct the state or add a reason. |
| EXP-E-029 | Advance exceeds the per-advance or outstanding limit. | "The advance exceeds the permitted limit." | Reduce the advance or settle the existing balance. |
| EXP-E-030 | Advance settlement exceeds the outstanding or the claim. | "The settlement exceeds the advance balance or the claim amount." | Reduce the settlement. |
| EXP-E-031 | Advance is not eligible for settlement. | "This advance cannot be settled against this claim." | Select an eligible advance. |
| EXP-E-032 | Duplicate receipt detected. | "This receipt has already been used." | Confirm the duplicate or attach a different receipt. |
| EXP-E-033 | Suspected duplicate claim line. | "A similar expense already exists." | Review the duplicate candidate. |
| EXP-E-034 | Duplicate corporate-card transaction. | "This card transaction has already been imported." | Use the existing transaction. |
| EXP-E-035 | Card transaction is unmatched or unmapped. | "The card transaction is not matched to an employee or claim." | Map the card or match the transaction. |
| EXP-E-036 | Personal card amount is still outstanding. | "A personal card amount is due from the employee." | Recover the amount or escalate. |
| EXP-E-037 | Claim is not eligible for reimbursement. | "The claim is not approved, posted, or free of holds." | Complete the missing step or release the hold. |
| EXP-E-038 | Payment instruction was rejected or returned. | "The payment instruction was rejected by Accounts Payable." | Correct the payment details and resubmit. |
| EXP-E-039 | Accounting period is closed. | "The accounting period is closed for this correction." | Post in the open period with approval. |
| EXP-E-040 | Employee is terminated with an open claim or advance. | "The employee is terminated and the balance must be recovered." | Route to recovery or final settlement. |
| EXP-E-041 | Legal hold prevents deletion or purge. | "This record is under legal hold and cannot be deleted." | Release the hold through the authorized process. |
| EXP-E-042 | Claim is outside the submission window without an exception. | "The claim is outside the submission window." | Obtain a late-submission exception. |
| EXP-E-043 | Duplicate reimbursement detected. | "This claim or receipt has already been reimbursed." | Reverse the duplicate or remove the claim. |
| EXP-E-044 | Approval route could not be resolved. | "No approval route could be determined for this claim." | Configure the missing approver or dimension owner. |
| EXP-E-045 | Batch mixes legal entities or currencies. | "A reimbursement batch must use one company and one currency." | Split the batch. |
| EXP-E-046 | Policy is missing, overlapping, or not approved. | "No approved policy applies to this expense date and scope." | Correct the policy effective dates or approval. |

---
## 5. Algorithms

### 5.1 EXP-ALG-001 — Validate a claim against policy

**Inputs:** Claim header, lines, resolved policy versions, receipts, tax codes, allocations, prior
period lines, and the duplicate-scan result.

**Outputs:** A claim-level validation result, a result per line, the policy excess per line, the
exceptions required, and the blocking errors.

**Preconditions:** The claim is `DRAFT` or `RETURNED`; the policy and tax data are available.

**Postconditions:** Every line has a policy snapshot, an evidence result, a recovery result, and an
allocation result; the claim result is `PASS`, `PASS_WITH_EXCEPTIONS`, or `BLOCKED`.

```text
STEPS:
  1. LET result := {status: PASS, lines: [], exceptions: [], errors: []}
  2. FOR EACH line IN claim.lines ORDER BY line_number:
  3.   LET policy := RESOLVE_POLICY(line.legal_entity, line.category, line.expense_date)
  4.   IF policy IS NULL THEN APPEND EXP-E-046 TO result.errors; CONTINUE
  5.   IF line.category.status <> ACTIVE OR NOT PERMITTED(line.employee, line.category)
         THEN APPEND EXP-E-006 OR EXP-E-007 TO result.errors; CONTINUE
  6.   IF line.net + line.tax <> line.gross OR line.gross <= 0
         THEN APPEND EXP-E-005 TO result.errors; CONTINUE
  7.   LET requires_receipt := line.category.receipt_required
                            OR line.gross >= policy.receipt_threshold
                            OR line.gross >= policy.itemized_receipt_threshold
  8.   LET exception := APPROVED_EXCEPTION_FOR(line)
  9.   IF requires_receipt THEN
 10.     LET receipt := ACTIVE_VERIFIED_RECEIPT(line)
 11.     IF receipt IS NULL AND (exception IS NULL OR exception.type <> RECEIPT_MISSING)
            THEN APPEND EXP-E-008 TO result.errors
 12.     ELSE IF receipt EXISTS
              AND ABS(receipt.amount − line.gross) > config.receipt_amount_tolerance
            THEN APPEND EXP-E-010 TO result.errors
 13.   LET period_total := SUM_ELIGIBLE_LINES(line.category, policy.limit_period, line.expense_date)
 14.                     + line.gross
 15.   LET excess := MAX(0, period_total − policy.limit_amount) when policy.limit_amount EXISTS
 16.   IF excess > 0 AND (exception IS NULL OR exception.type <> LIMIT_EXCEEDED)
         THEN APPEND EXP-E-012 TO result.errors AND APPEND exception_requirement TO result.exceptions
 17.   LET recovery := CALCULATE_RECOVERY(line, policy, tax_code)
 18.   IF recovery.recoverable > 0 AND NOT VALID_TAX_INVOICE(line)
         THEN APPEND EXP-E-019 TO result.errors AND SET recovery.recoverable := 0
 19.   IF NOT ALLOCATIONS_COMPLETE(line) THEN APPEND EXP-E-020 TO result.errors
 20.   APPEND line_result TO result.lines
 21. IF result.errors IS NOT EMPTY THEN SET result.status := BLOCKED
 22. ELSE IF result.exceptions IS NOT EMPTY THEN SET result.status := PASS_WITH_EXCEPTIONS
 23. RETURN result
```

**Errors:** EXP-E-005, EXP-E-006, EXP-E-007, EXP-E-008, EXP-E-010, EXP-E-012, EXP-E-019, EXP-E-020,
EXP-E-046.

**Example:** Meals line USD 75.50 against a daily limit of USD 60.00 produces an excess of USD 15.50
and a required exception; a hotel line of USD 240.00 with a verified receipt passes. The claim result
is `PASS_WITH_EXCEPTIONS` and cannot be submitted until the exception is approved.

### 5.2 EXP-ALG-002 — Calculate mileage

**Inputs:** Trip date, vehicle type, distance, distance unit, odometer readings, and the policy
mileage rate and unit effective on the trip date.

**Outputs:** The distance in the policy unit, the applied rate, the mileage amount, and the rate
effective date.

**Preconditions:** The distance is positive and the vehicle type is eligible for mileage.

**Postconditions:** The calculated amount equals the rounded distance times rate, and the rate and
effective date are retained.

```text
STEPS:
  1. IF trip.distance <= 0 THEN RAISE EXP-E-022
  2. IF trip.odometer_start AND trip.odometer_end AND trip.odometer_end < trip.odometer_start
       THEN RAISE EXP-E-022
  3. IF trip.vehicle_type NOT IN (PRIVATE_CAR, RENTAL, MOTORCYCLE, BICYCLE) THEN RAISE EXP-E-023
  4. LET policy := RESOLVE_POLICY(trip.legal_entity, MILEAGE, trip.trip_date)
  5. IF policy.mileage_rate IS NULL OR policy.mileage_rate <= 0 THEN RAISE EXP-E-023
  6. LET distance := trip.distance
  7. IF trip.distance_unit <> policy.mileage_unit THEN
  8.   IF trip.distance_unit = MILE AND policy.mileage_unit = KM
         THEN SET distance := distance * 1.609344
  9.   ELSE IF trip.distance_unit = KM AND policy.mileage_unit = MILE
         THEN SET distance := distance / 1.609344
 10. LET amount := ROUND_HALF_UP(distance * policy.mileage_rate, MINOR_UNITS(currency))
 11. RETURN {distance, policy.mileage_unit, policy.mileage_rate, amount, trip.trip_date}
```

**Errors:** EXP-E-022, EXP-E-023.

**Example:** 142.500 miles at USD 0.670000 per mile → 95.475 → USD 95.48. A 10.000-mile trip at a
per-km rate of USD 0.670000 converts to 16.09344 km → 10.7826048 → USD 10.78.

### 5.3 EXP-ALG-003 — Calculate per diem

**Inputs:** Trip start and end, destination, full and partial days, meals provided, full-day rate,
partial-day percentage, and meal deduction.

**Outputs:** The calculated per-diem amount, the meal deduction total, and a review flag when the
deduction exceeds the allowance.

**Preconditions:** The dates are valid, the destination is known, and the entitlement does not
overlap another entitlement for the same employee.

**Postconditions:** The amount is not negative and the calculation components are retained.

```text
STEPS:
  1. IF trip.end < trip.start OR destination IS NULL THEN RAISE EXP-E-025
  2. IF OVERLAPS_EXISTING_ENTITLEMENT(employee, trip.start, trip.end) THEN RAISE EXP-E-024
  3. LET trip_days := DAYS_BETWEEN(trip.start, trip.end) + 1
  4. IF full_days + partial_days < 1 OR full_days + partial_days > trip_days
       THEN RAISE EXP-E-025
  5. LET allowance := full_days * full_day_rate
  6. LET partial := partial_days * full_day_rate * partial_day_percentage / 100
  7. LET deduction := meals_provided * meal_deduction
  8. LET gross_entitlement := allowance + partial
  9. LET amount := ROUND_HALF_UP(MAX(0, gross_entitlement − deduction), MINOR_UNITS(currency))
 10. LET review_flag := (deduction > gross_entitlement)
 11. RETURN {amount, deduction, review_flag}
```

**Errors:** EXP-E-024, EXP-E-025.

**Example:** 3 full days at USD 75.00 plus 1 partial day at 50%, less 2 meals at USD 15.00 →
225.00 + 37.50 − 30.00 = USD 232.50, no review flag.

### 5.4 EXP-ALG-004 — Convert claim totals

**Inputs:** Claim currency, functional currency, reimbursement currency, expense dates, rate table,
and line amounts.

**Outputs:** The claim functional total, the reimbursement total, the per-line rates and rate dates,
and the rate snapshot.

**Preconditions:** Every currency pair has an approved rate on the required date.

**Postconditions:** The claim stores the functional total and the payment amount with the rates and
rate dates used; later rate changes do not alter them.

```text
STEPS:
  1. LET functional_exact := 0
  2. FOR EACH line IN claim.lines:
  3.   LET rate_date := config.rate_date_rule = EXPENSE_DATE ? line.expense_date : claim.claim_date
  4.   LET rate := GET_RATE(line.currency, functional_currency, rate_date)
  5.   IF rate IS NULL THEN RAISE EXP-E-016
  6.   SET functional_exact := functional_exact + line.gross_amount * rate
  7. LET functional_total := ROUND_HALF_UP(functional_exact, MINOR_UNITS(functional_currency))
  8. LET payment_rate := GET_RATE(functional_currency, reimbursement_currency, claim.claim_date)
  9. IF payment_rate IS NULL THEN RAISE EXP-E-016
 10. LET payment_total := ROUND_HALF_UP(functional_exact * payment_rate,
                                        MINOR_UNITS(reimbursement_currency))
 11. RETURN {functional_total, payment_total, rates: [rate, payment_rate], rate_dates}
```

**Errors:** EXP-E-016.

**Example:** EUR 500.00 at EUR→USD 1.085000 → USD 542.50 functional; at USD→AED 3.672500 →
AED 1,992.33 payment.

### 5.5 EXP-ALG-005 — Detect duplicate receipts and claim lines

**Inputs:** A new or submitted receipt or line, the prior expense history for the tenant, the
duplicate window, the amount tolerance, and the merchant similarity threshold.

**Outputs:** Zero or more duplicate candidates with a score and a matching basis.

**Preconditions:** The new record has an employee, an amount, a date, a merchant, and a category.

**Postconditions:** An exact fingerprint match produces a 100.0000% candidate; a fuzzy match at or
above the threshold produces a candidate with the matching basis recorded.

```text
STEPS:
  1. IF source IS RECEIPT THEN
  2.   LET exact := FIND_RECEIPT_BY_FINGERPRINT(source.fingerprint)
  3.   IF exact EXISTS AND exact.id <> source.id THEN
  4.     RETURN candidate(source, exact, 100.0000, [FINGERPRINT])
  5. LET candidates := []
  6. FOR EACH prior IN HISTORY(employee, window = config.duplicate_window_days):
  7.   IF prior.id = source.id THEN CONTINUE
  8.   LET amount_match := 1 IF ABS(prior.amount − source.amount) <= config.amount_tolerance ELSE 0
  9.   LET days := ABS(DAYS_BETWEEN(prior.date, source.date))
 10.   LET date_match := MAX(0, 1 − days / config.duplicate_window_days)
 11.   LET merchant_similarity := SIMILARITY(prior.merchant, source.merchant)
 12.   LET category_match := 1 IF prior.category = source.category ELSE 0
 13.   LET score := 40 * amount_match + 20 * date_match
 14.                + 30 * merchant_similarity + 10 * category_match
 15.   IF score >= config.duplicate_score_threshold THEN
 16.     APPEND candidate(source, prior, score, [AMOUNT, DATE, MERCHANT, CATEGORY]) TO candidates
 17. RETURN candidates
```

**Errors:** None; the algorithm produces candidates and never deletes a record.

**Example:** A prior line of USD 240.00 at "Gulf Hotel" on 2026-05-10 and a new line of USD 240.00
at "Gulf Hotel" on 2026-05-12 with a 90-day window: amount 40, date 20 × (1 − 2/90) = 19.5556,
merchant 30, category 10 → 99.5556%, which exceeds the 85.0000% threshold and creates a candidate.

### 5.6 EXP-ALG-006 — Settle advances

**Inputs:** An approved or posted claim, the employee's paid or partially settled advances, the
claim exchange rate, and the settlement due date.

**Outputs:** Applied settlements, the claim advance offset, the reimbursement amount, and the
remaining advance balances.

**Preconditions:** The claim is approved or posted; the advances belong to the same employee and
legal entity.

**Postconditions:** The sum of applied amounts does not exceed the claim reimbursable or any advance
outstanding; the claim offset equals the sum of applied amounts. Each settlement stores the applied
amount in the advance currency, the functional amount, and the rate used, while the claim offset is
held in the claim currency.

```text
STEPS:
  1. LET eligible := advances WHERE employee = claim.employee
                                AND status IN (PAID, PARTIALLY_SETTLED)
                                AND outstanding > 0
  2. ORDER eligible BY paid_at, advance_id
  3. LET remaining_claim := claim.reimbursable_before_advance
  4. LET applied_total := 0
  5. FOR EACH advance IN eligible:
  6.   IF remaining_claim = 0 THEN BREAK
  7.   LET available := CONVERT(advance.outstanding, advance.currency, claim.currency, claim.rate)
  8.   LET amount := MIN(available, remaining_claim)
  9.   IF amount <= 0 THEN CONTINUE
 10.   APPEND settlement(advance, claim, amount) TO applied
 11.   SET remaining_claim := remaining_claim − amount
 12.   SET applied_total := applied_total + amount
 13. SET claim.advance_offset := applied_total
 14. SET claim.reimbursement := claim.reimbursable_before_advance − applied_total
 15. RETURN {applied, advance_offset: applied_total, reimbursement: claim.reimbursement}
```

**Errors:** EXP-E-030, EXP-E-031.

**Example:** Advances of USD 300.00 (older) and USD 500.00 (newer) against a USD 600.00 claim →
USD 300.00 applied to the first, USD 300.00 to the second, reimbursement USD 0.00, and USD 200.00
remains outstanding on the second advance.

### 5.7 EXP-ALG-007 — Build a reimbursement batch

**Inputs:** Eligible claims for a cut-off, the batch currency, the legal entity, holds, duplicate
results, and card-match results.

**Outputs:** A batch with member claims, a claim count, a total, and the list of excluded claims with
reasons.

**Preconditions:** At least one eligible claim exists and the cut-off date is not in the future.

**Postconditions:** Every member claim is approved or posted, has a positive reimbursement amount, is
free of holds and duplicate blocks, and shares the batch legal entity and currency.

```text
STEPS:
  1. LET eligible := []
  2. FOR EACH claim IN CLAIMS_TO_PAY(legal_entity, cut_off):
  3.   IF claim.status NOT IN (APPROVED, POSTED) THEN CONTINUE WITH REASON EXP-E-037
  4.   IF claim.reimbursement_amount <= 0 THEN CONTINUE WITH REASON FULLY_OFFSET
  5.   IF claim.hold IS ACTIVE THEN CONTINUE WITH REASON HOLD
  6.   IF OPEN_OR_CONFIRMED_DUPLICATE(claim) THEN CONTINUE WITH REASON EXP-E-043
  7.   IF claim.payment_currency <> batch_currency THEN CONTINUE WITH REASON EXP-E-045
  8.   APPEND claim TO eligible
  9. LET total := SUM(claim.reimbursement_amount FOR claim IN eligible)
 10. LET batch := CREATE_BATCH(legal_entity, batch_currency, cut_off, eligible, total)
 11. FOR EACH claim IN eligible: SET claim.batch_id := batch.id
 12. RETURN {batch, total, excluded: CLAIMS_TO_PAY(...) MINUS eligible}
```

**Errors:** EXP-E-037, EXP-E-043, EXP-E-045.

**Example:** Claims of AED 1,000.00, AED 250.00, and AED 500.00 are eligible; a fourth claim is fully
offset by an advance. The batch total is AED 1,750.00 with a claim count of 3.

### 5.8 EXP-ALG-008 — Import and match corporate-card transactions

**Inputs:** A card feed with a control total, the card-to-employee mapping, existing transaction
references, candidate claims, and matching tolerances.

**Outputs:** Imported transactions, matched or claimed transactions, quarantined transactions, and
escalations.

**Preconditions:** The feed is complete and its control total is known; the card mapping is
available.

**Postconditions:** No external reference is imported twice for a card account; every imported
transaction is `IMPORTED`, `MATCHED`, `CLAIMED`, `PERSONAL`, or `EXCLUDED`.

```text
STEPS:
  1. IF SUM(feed.amounts) <> feed.control_total THEN REJECT THE FEED
  2. FOR EACH row IN feed.rows:
  3.   IF EXISTS_TRANSACTION(row.card_account, row.external_reference) THEN
  4.     APPEND row TO rejected_duplicates; CONTINUE
  5.   LET mapping := CARD_EMPLOYEE_MAP(row.card_account, row.card_number_last4)
  6.   IF mapping IS NULL THEN
  7.     STORE row AS QUARANTINED WITH EXP-E-035; CONTINUE
  8.   LET transaction := STORE_TRANSACTION(row, mapping.employee, status = IMPORTED)
  9.   LET line := FIND_CANDIDATE_LINE(mapping.employee, row.amount, row.transaction_date,
                                       row.merchant, tolerances)
 10.   IF line EXISTS THEN SET transaction.status := MATCHED; SET transaction.line_id := line.id
 11.   ELSE IF row.age > config.card_match_window_days THEN
 12.     ESCALATE transaction WITH EXP-E-035
 13. RETURN {imported, matched, quarantined, rejected_duplicates, escalations}
```

**Errors:** EXP-E-034, EXP-E-035.

**Example:** A 25-row feed with a control total of AED 12,500.00 imports 23 rows, rejects one repeated
external reference as EXP-E-034, quarantines one unmapped card as EXP-E-035, and matches 18 rows to
claim lines.

---
## 6. End-to-End Processes

### 6.1 EXP-PROC-001 — Claim to reimbursement

**Purpose:** Move a valid employee expense from capture to payment and ledger recognition with
complete evidence and approvals.

**Trigger:** An employee incurs a business expense.

**Actors:** Employee, Line Manager, Expense Approver, Expense Administrator, Accounts Payable
Specialist, GNL.

**Steps:**

1. The employee creates a claim, chooses the claim and reimbursement currencies, and records the
   business purpose.
2. The employee adds lines and attaches receipts; the module validates amounts, evidence, tax, and
   policy.
3. The employee allocates each line to project and cost center; the module enforces 100% and the line
   cost total.
4. The employee submits; the module validates the claim, runs the duplicate scan, resolves the policy
   snapshot, and calculates the functional total.
5. The module resolves the approval route; approvers approve, return, or reject with reasons.
6. On final approval, the module prepares the posting instruction and sends it to GNL; GNL accepts or
   rejects.
7. On acceptance, the claim becomes `POSTED`; the module calculates the advance offset and the
   reimbursement amount.
8. The reimbursement cycle builds a batch; ACP pays and returns the settlement.
9. The module records the settlement and closes the claim.

**Business outcome:** The employee is paid the approved amount, the cost is allocated, the tax
recovery evidence is available, and every step is auditable.

**Controls and evidence:** Policy snapshot, verified receipts, approval decisions, duplicate result,
allocation, GNL instruction reference, ACP payment reference, and settlement.

### 6.2 EXP-PROC-002 — Advance request and settlement

**Purpose:** Provide travel money before the trip and settle it against actual expenses.

**Trigger:** An employee requests an advance for an approved trip or business purpose.

**Actors:** Employee, Line Manager, Finance Controller, Accounts Payable Specialist, Payroll
Specialist.

**Steps:**

1. The employee requests an advance with purpose, dates, amount, and currency.
2. The module checks the per-advance limit and the employee's outstanding balance.
3. The line manager and finance approver approve within their authority.
4. The module sends a disbursement instruction to ACP; ACP pays and returns the payment reference.
5. The advance becomes `PAID` with a settlement due date and an outstanding balance.
6. The employee submits the related claim; the module settles the oldest advance first against the
   approved claim.
7. The claim reimbursement is the remainder; the advance balance is reduced by the settlement.
8. If a balance remains after the due date or on termination, the module moves it to `RECOVERY_DUE`
   and routes it to recovery or approved write-off.

**Business outcome:** Advance money is accounted for, the employee is neither overpaid nor left with
an unexplained debt, and the receivable is cleared.

**Controls and evidence:** Advance approval, payment reference, settlement records, due date, recovery
owner, and write-off approval.

### 6.3 EXP-PROC-003 — Corporate-card month-end close

**Purpose:** Reconcile the corporate-card statement to claims, personal recoveries, and the ledger
clearing balance.

**Trigger:** The card provider statement or feed for the period is received.

**Actors:** Corporate Card Administrator, Employee, Finance Controller, Accounts Payable Specialist.

**Steps:**

1. The card administrator imports the feed; the module checks the control total and rejects duplicate
   external references.
2. The module maps each card to an employee and attempts to match each transaction to a claim line.
3. The employee completes evidence for matched transactions and classifies any personal amount.
4. The card administrator resolves unmatched transactions, disputes, and excluded items.
5. The module produces the unmatched, personal, and disputed reports and the card clearing
   reconciliation.
6. Approved business amounts are posted through the expense posting instruction; personal amounts
   become employee receivables.
7. The finance controller reviews the clearing balance and signs off the period.

**Business outcome:** Every card transaction is matched, excluded, or disputed; the card clearing
balance reconciles to the statement and the ledger.

**Controls and evidence:** Feed control total, import log, match result, personal recovery, dispute
outcome, and reconciliation sign-off.

### 6.4 EXP-PROC-004 — Policy exception and escalation

**Purpose:** Allow a justified business expense above policy while keeping the exception visible and
separately approved.

**Trigger:** Policy validation produces an excess or an evidence deficiency that the business wants to
accept.

**Actors:** Employee, Line Manager, Expense Approver, Finance Controller.

**Steps:**

1. The module identifies the excess, the limit, and the required exception type.
2. The employee writes the business justification and submits the exception with the claim.
3. The first-level approver reviews the business purpose but cannot approve the exception alone.
4. The exception routes to the next approval level above the amount-based route.
5. The exception approver approves or rejects with a reason; approval records the amount, approver,
   and time.
6. On approval, the claim continues; the exception remains linked to the line and appears in the
   exception report.
7. On rejection, the employee reduces the claim, removes the line, or withdraws the claim.

**Business outcome:** Policy departures are deliberate, visible, separately approved, and reported;
the policy itself is not weakened.

**Controls and evidence:** Exception type, limit, claimed amount, excess, justification, independent
approval, and exception report.

### 6.5 EXP-PROC-005 — Duplicate investigation

**Purpose:** Resolve a suspected duplicate before approval or payment.

**Trigger:** Duplicate detection creates an `OPEN` candidate, or an auditor identifies a possible
duplicate.

**Actors:** Expense Administrator, Internal Auditor, Finance Controller.

**Steps:**

1. The module records the source, the matched record, the score, and the matching basis.
2. The administrator reviews the receipts, dates, merchants, and claim history.
3. The administrator confirms the duplicate, rejects the suspicion, or merges the records.
4. A confirmed duplicate line is rejected and the claim is returned or rejected.
5. If a duplicate has already been paid, the module creates a recovery receivable and a GNL reversal
   instruction.
6. The decision, reviewer, time, and reason are recorded and reported.

**Business outcome:** Duplicate payments are prevented or recovered, and legitimate repeat expenses
are not blocked without review.

**Controls and evidence:** Candidate score and basis, reviewer independence, resolution, recovery
receivable, reversal instruction, and audit trail.

### 6.6 EXP-PROC-006 — Employee separation recovery

**Purpose:** Close expense balances when an employee leaves.

**Trigger:** HRS publishes an employee termination.

**Actors:** Expense Administrator, Finance Controller, Payroll Specialist, Accounts Payable
Specialist.

**Steps:**

1. The module lists the employee's open claims, unpaid reimbursements, outstanding advances, and
   personal card amounts.
2. The module blocks new claims and advances for the terminated employee.
3. Approved unpaid claims are paid through the normal batch or offset against the balance.
4. Outstanding advances become `RECOVERY_DUE`; the module proposes an optional payroll deduction or
   an employee receivable.
5. The final settlement or write-off is approved; every balance is cleared or escalated.
6. The module produces the separation expense statement for the employee and the auditor.

**Business outcome:** The leaving employee's expense position is settled, and no balance is left
unowned.

**Controls and evidence:** Termination event, balance statement, deduction authorization, write-off
approval, and final reconciliation.

---
## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: Human Resources (HRS), General Ledger (GNL), and Accounts Payable
(ACP); their contracts are defined in §7.2 and §7.3. Optional peers: VAT determination (VAT), currency
rates (MCR), Project Costing (PRJ), the corporate-card feed (CRD), and Payroll (PYR); their contracts
are defined in §7.2 and §7.3 and their degraded modes are defined in §7.7. Every external entity used normatively has a
local view in §2.2. Every status, error, event, account purpose, and convention used normatively is
defined in this file.

EXP owns categories, policies, claims, lines, receipts, mileage and per-diem details, allocations,
exceptions, approval decisions, advances, settlements, reimbursement batches, card transactions,
duplicate candidates, and audit records. It does not own the employee master, the chart of accounts,
the accounting period, payment execution, the corporate card, or payroll.

| Data | Owner | EXP access | EXP write behavior |
|---|---|---|---|
| Category, policy, claim, line, receipt, mileage, per diem, allocation, exception, approval, advance, settlement, batch, card transaction, duplicate candidate, audit record | EXP | Read and write | EXP is the sole writer. |
| Employee, manager, department, payment currency, bank account reference, termination | HRS | Read-only view | Never written by EXP. |
| Tax code, rate, recovery category, tax-invoice rule | VAT | Read-only view | Never written by EXP; snapshotted per line. |
| Exchange rate, rate date, rate type, rate source | MCR | Read-only view | Never written by EXP; snapshotted on the claim and line. |
| Project, project status, project cost center, billable flag | PRJ | Read-only view | Never written by EXP. |
| Accounting period and journal | GNL | Period read-only; journal reference read-only | EXP posts nothing; it sends a distribution instruction. |
| Payment execution and settlement | ACP | Read-only settlement view | EXP sends a payment instruction; ACP owns the payment. |
| Corporate-card transaction feed | CRD / card provider | Read-only feed | EXP imports a copy and owns its expense classification. |
| Payroll deduction | PYR | None | EXP sends a deduction request; PYR owns the payroll result. |

### 7.2 Required Inbound Interfaces

This subsection defines the required employee interface and the four optional inbound contracts. An
optional inbound contract is included so the module is complete when the peer is present; its
degraded behavior is defined in §7.7.

#### EXT-EXP-HRS-01 — Read employee and manager data (v1.0.0)

- **Direction:** Inbound response (HRS → EXP).
- **Dependency:** Required.
- **Owner:** Human Resources.
- **Consumer:** EXP.
- **Purpose:** Supply the employee identity, employment status, reporting line, department, default
  cost center, payment currency, bank account reference, and termination date used to create a claim,
  resolve an approval route, and detect separation.
- **Trigger:** Claim creation, approval route resolution, advance request, or termination handling.
- **Request:** `{"employee_id": "uuid", "as_of_date": "2026-12-09"}`
- **Response:**

```json
{
  "employee_id": "uuid",
  "legal_name": "string(160)",
  "status": "ACTIVE",
  "manager_id": "uuid",
  "department_id": "uuid",
  "default_cost_center_id": "uuid",
  "payment_currency": "AED",
  "bank_account_ref": "string(80)",
  "termination_date": null,
  "version": 7
}
```

- **Success result:** The employee is returned with a version and the data is snapshotted onto the
  claim or advance.
- **Business errors:** EXP-E-040 employee terminated; EXP-E-044 manager missing so the route cannot be
  resolved.
- **Idempotency:** The key is `employee_id + as_of_date`; a replay returns the same employee version
  and does not create a second snapshot.
- **Timing:** Before claim creation and before route resolution; a termination is consumed as soon as
  it is received.
- **Standalone stub:** A manually loaded employee file with the same fields, including a manager and
  a payment currency for every test employee.
- **Data ownership:** HRS owns the employee record; EXP stores an immutable snapshot per claim and
  advance and never writes HRS data.
- **Conformance scenarios:**
  1. An active employee with a manager and AED payment currency returns the record; a claim snapshot
     cites version 7.
  2. A terminated employee returns status TERMINATED and a new claim is rejected with EXP-E-040.
  3. An active employee with no manager cannot resolve a route and returns EXP-E-044.

#### EXT-EXP-VAT-01 — Resolve a tax code and recovery rule (v1.0.0)

- **Direction:** Inbound response (VAT → EXP).
- **Dependency:** Optional; a manually maintained tax table is the fallback.
- **Owner:** VAT determination.
- **Consumer:** EXP.
- **Purpose:** Supply the tax code, rate, jurisdiction, recovery category, default recovery rate, and
  tax-invoice requirement for an expense category and date.
- **Trigger:** Line validation or tax review.
- **Request:** `{"jurisdiction_code": "AE", "expense_date": "2026-11-15", "category_code": "MEALS"}`
- **Response:**

```json
{
  "tax_code": "AE-VAT-5",
  "jurisdiction_code": "AE",
  "rate_percent": "5.0000",
  "recovery_category": "STANDARD",
  "default_recovery_rate": "100.0000",
  "tax_invoice_required": true,
  "valid_from": "2026-01-01",
  "valid_to": null,
  "version": 3
}
```

- **Success result:** The tax rule is resolved for the date and snapshotted onto the line.
- **Business errors:** EXP-E-018 tax code invalid for the date; EXP-E-019 recovery evidence
  insufficient.
- **Idempotency:** The key is `jurisdiction_code + tax_code + expense_date`; a replay returns the same
  version.
- **Timing:** At line validation, before recovery is calculated.
- **Standalone stub:** A manual tax table with the same fields and an effective date; the claim is
  marked as using manual tax data.
- **Data ownership:** VAT owns the rule; EXP stores the code, rate, recovery rate, and version on the
  line and never changes the tax rule.
- **Conformance scenarios:**
  1. A UAE meals line dated 2026-11-15 resolves a 5.0000% code with 100.0000% recovery and a tax
     invoice requirement.
  2. An expense date before the code's valid-from date returns EXP-E-018.
  3. A replayed request for the same date returns version 3 and no duplicate snapshot.

#### EXT-EXP-MCR-01 — Resolve an exchange rate (v1.0.0)

- **Direction:** Inbound response (MCR → EXP).
- **Dependency:** Optional; a manual rate with a source reference is the fallback.
- **Owner:** MultiCurrency.
- **Consumer:** EXP.
- **Purpose:** Supply the approved rate for a currency pair and rate date used to convert a line to
  the functional currency and a claim to the reimbursement currency.
- **Trigger:** Line validation, claim submission, or payment conversion.
- **Request:** `{"from_currency": "EUR", "to_currency": "USD", "rate_date": "2026-12-09", "rate_type": "SPOT"}`
- **Response:** `{"from_currency": "EUR", "to_currency": "USD", "rate": "1.08500000", "rate_date": "2026-12-09", "rate_type": "SPOT", "source": "central-bank", "version": 12}`
- **Success result:** The rate is returned with its date, type, source, and version and is snapshotted
  on the line or claim.
- **Business errors:** EXP-E-016 no rate for the currency pair and date.
- **Idempotency:** The key is `from_currency + to_currency + rate_date + rate_type`; a replay returns
  the same rate and version.
- **Timing:** At line validation and at claim conversion; a later rate never re-prices a submitted
  claim.
- **Standalone stub:** A manual rate table with the same fields, an effective date, and a source
  reference; the claim is marked as using a manual rate.
- **Data ownership:** MCR owns the rate; EXP stores the rate, rate date, rate type, and source on the
  line or claim and never changes the rate record.
- **Conformance scenarios:**
  1. EUR→USD on 2026-12-09 returns 1.08500000, version 12, and the line snapshots it.
  2. A pair with no rate for the date returns EXP-E-016.
  3. A replay for the same pair, date, and type returns version 12 and creates no second snapshot.

#### EXT-EXP-PRJ-01 — Validate a project and cost center (v1.0.0)

- **Direction:** Inbound response (PRJ → EXP).
- **Dependency:** Optional; a manual project list is the fallback.
- **Owner:** Project Costing.
- **Consumer:** EXP.
- **Purpose:** Confirm that a project is open on the expense date, return its cost center and billable
  flag, and reject a closed or invalid project.
- **Trigger:** Allocation creation or change.
- **Request:** `{"project_id": "uuid", "expense_date": "2026-10-20", "legal_entity_id": "uuid"}`
- **Response:** `{"project_id": "uuid", "status": "OPEN", "cost_center_id": "uuid", "billable": true, "valid_from": "2026-01-01", "valid_to": null, "version": 4}`
- **Success result:** The project and cost center are valid for the date and the allocation is
  accepted.
- **Business errors:** EXP-E-021 project or cost center invalid or closed.
- **Idempotency:** The key is `project_id + expense_date`; a replay returns the same project version.
- **Timing:** When an allocation is added or changed; before the claim is submitted.
- **Standalone stub:** A manual project list with the same fields and an open/closed status.
- **Data ownership:** PRJ owns the project; EXP stores the project and cost-center identifiers and the
  version used for the allocation.
- **Conformance scenarios:**
  1. An open project with cost center CC-200 accepts a 60% allocation.
  2. A project closed before the expense date returns EXP-E-021.
  3. A replayed validation returns the same version and does not create a second allocation.

#### EXT-EXP-CRD-01 — Receive a corporate-card transaction feed (v1.0.0)

- **Direction:** Inbound request (CRD / card provider → EXP).
- **Dependency:** Optional; a manual transaction file is the fallback.
- **Owner:** Corporate-card provider or card administration.
- **Consumer:** EXP.
- **Purpose:** Supply a complete card statement with a control total and one row per transaction for
  import and matching.
- **Trigger:** A statement period closes or a card feed is delivered.
- **Request:**

```json
{
  "card_account_id": "uuid",
  "statement_period": "2026-11",
  "control_total": "12500.00",
  "currency": "AED",
  "transactions": [
    {
      "external_reference": "string(80)",
      "card_number_last4": "4821",
      "transaction_date": "2026-11-14",
      "posting_date": "2026-11-15",
      "merchant": "Gulf Hotel",
      "amount": "240.00",
      "tax_amount": "12.00",
      "currency": "AED"
    }
  ]
}
```

- **Response:** `{"status": "ACCEPTED", "imported_count": 23, "rejected_count": 1, "quarantined_count": 1, "control_total": "12500.00", "hash": "hex64"}`
- **Success result:** The feed is accepted, the control total is verified, and each row is stored as a
  card transaction or quarantined.
- **Business errors:** EXP-E-034 duplicate external reference; EXP-E-035 card not mapped or
  transaction unmatched.
- **Idempotency:** The key is `card_account_id + external_reference`; a replay of the same row returns
  the original transaction and imports nothing twice.
- **Timing:** At statement close, before the card clearing reconciliation.
- **Standalone stub:** A manual transaction file with the same fields and a control total.
- **Data ownership:** The provider owns the transaction; EXP owns the import copy, the match, the
  personal classification, and the expense evidence.
- **Conformance scenarios:**
  1. A balanced 25-row feed imports and matches eligible rows.
  2. A feed whose row total differs from the control total is rejected in full.
  3. A repeated external reference is rejected with EXP-E-034 and the original transaction is
     unchanged.

### 7.3 Provided Outbound Interfaces

#### EXT-EXP-GNL-01 — Send an expense posting instruction (v1.0.0)

- **Direction:** Outbound request (EXP → GNL).
- **Dependency:** Required.
- **Owner:** EXP.
- **Consumer:** GNL.
- **Purpose:** Instruct GNL to record the expense, the recoverable input tax, the non-recoverable tax
  cost, the employee payable, the advance receivable reduction, or the corporate-card clearing
  balance.
- **Trigger:** Claim reaches `APPROVED`, a posted claim is reallocated, or a reimbursement is reversed.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "tenant_id": "uuid",
  "legal_entity_id": "uuid",
  "source_type": "EXPENSE_CLAIM",
  "source_id": "uuid",
  "source_version": 2,
  "currency": "AED",
  "idempotency_key": "claim:uuid:2",
  "lines": [
    {
      "account_purpose": "EXPENSE_MEALS",
      "debit": "1000.00",
      "credit": "0.00",
      "dimensions": {"cost_center_id": "uuid", "project_id": "uuid"},
      "tax_code": "AE-VAT-5",
      "evidence_ref": "claim:uuid:line:1"
    },
    {
      "account_purpose": "INPUT_TAX_RECOVERABLE",
      "debit": "50.00",
      "credit": "0.00",
      "tax_code": "AE-VAT-5",
      "evidence_ref": "receipt:uuid"
    },
    {
      "account_purpose": "EMPLOYEE_PAYABLE",
      "debit": "0.00",
      "credit": "1050.00",
      "dimensions": {"employee_id": "uuid"}
    }
  ]
}
```

- **Response:** `{"status": "POSTED", "journal_id": "uuid", "journal_reference": "JE-2026-00421", "posted_at": "2026-12-09T15:00:00+04:00"}`
- **Success result:** GNL accepts a balanced instruction and returns a journal reference and a
  posting time.
- **Business errors:** EXP-E-039 accounting period closed; EXP-E-038 instruction rejected or
  returned.
- **Idempotency:** The key is `source_type + source_id + source_version`; a replay returns the
  original journal reference and posts nothing twice.
- **Timing:** Immediately after final approval and before the claim is reported as `POSTED`; if GNL
  rejects, the claim remains `APPROVED`.
- **Standalone stub:** A posting-instruction ledger that accepts a balanced instruction, validates the
  locally listed account purposes and dimensions, stores it, and returns a deterministic journal ID;
  it rejects a duplicate key and a closed period.
- **Data ownership:** GNL owns the journal and the period; EXP stores the instruction, the journal
  reference, and the posting result and never writes the ledger.
- **Conformance scenarios:**
  1. A balanced instruction of AED 1,050.00 with AED 50.00 recoverable tax is accepted once and
     returns a journal reference.
  2. A closed period returns EXP-E-039 and the claim remains APPROVED.
  3. A replay of the same instruction key returns the original journal reference and creates no
     second journal.

#### EXT-EXP-ACP-01 — Send a reimbursement payment instruction (v1.0.0)

- **Direction:** Outbound request (EXP → ACP).
- **Dependency:** Required.
- **Owner:** EXP.
- **Consumer:** ACP.
- **Purpose:** Instruct ACP to pay each employee the approved reimbursement amount in a batch.
- **Trigger:** A reimbursement batch is submitted.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "batch_id": "uuid",
  "batch_number": "RB-2026-0042",
  "legal_entity_id": "uuid",
  "payment_currency": "AED",
  "total_amount": "1750.00",
  "idempotency_key": "batch:uuid:1",
  "payments": [
    {"employee_id": "uuid", "amount": "1000.00", "bank_account_ref": "string(80)", "claim_ids": ["uuid"]}
  ]
}
```

- **Response:** `{"status": "ACCEPTED", "instruction_reference": "PAY-2026-0042", "accepted_at": "2026-12-09T16:00:00+04:00"}`
- **Success result:** ACP accepts the instruction, returns an instruction reference, and later a
  settlement per employee.
- **Business errors:** EXP-E-038 payment instruction rejected; EXP-E-037 claim not eligible.
- **Idempotency:** The key is `batch_id + batch_version`; a replay returns the original instruction
  reference and pays nothing twice.
- **Timing:** At the reimbursement cut-off; payment may occur after the instruction is accepted.
- **Standalone stub:** A payment-instruction file and a settlement register with the same fields;
  accept a balanced batch, reject a duplicate key, and return a deterministic payment reference.
- **Data ownership:** ACP owns the payment and bank data; EXP stores the instruction reference, the
  settlement reference, and the paid amount.
- **Conformance scenarios:**
  1. A three-employee AED 1,750.00 batch is accepted with an instruction reference.
  2. A duplicate batch submission returns the original reference and no second payment.
  3. An invalid bank account is rejected with EXP-E-038 and the batch is REJECTED.

#### EXT-EXP-ACP-02 — Send an advance disbursement instruction (v1.0.0)

- **Direction:** Outbound request (EXP → ACP).
- **Dependency:** Required for advance payment; a manual payment record is the fallback only in
  standalone acceptance.
- **Owner:** EXP.
- **Consumer:** ACP.
- **Purpose:** Instruct ACP to pay an approved employee advance before the trip.
- **Trigger:** An advance reaches `APPROVED`.
- **Request:**

```json
{
  "instruction_id": "uuid",
  "advance_id": "uuid",
  "advance_number": "ADV-2026-0018",
  "employee_id": "uuid",
  "legal_entity_id": "uuid",
  "amount": "2500.00",
  "currency": "AED",
  "purpose": "Client conference — Doha",
  "idempotency_key": "advance:uuid:1"
}
```

- **Response:** `{"status": "ACCEPTED", "instruction_reference": "ADV-PAY-2026-0018", "accepted_at": "2026-12-09T16:10:00+04:00"}`
- **Success result:** ACP accepts the instruction, returns an instruction reference, and later a
  payment reference.
- **Business errors:** EXP-E-038 payment rejected; EXP-E-040 employee terminated before payment.
- **Idempotency:** The key is `advance_id + advance_version`; a replay returns the original reference.
- **Timing:** After advance approval and before the trip start.
- **Standalone stub:** A payment-instruction file and a settlement register; accept a valid advance,
  reject a duplicate key, and return a deterministic payment reference.
- **Data ownership:** ACP owns the payment; EXP stores the instruction and payment references and the
  advance outstanding balance.
- **Conformance scenarios:**
  1. An approved AED 2,500.00 advance is accepted and later settled with a payment reference.
  2. A replay returns the original reference and creates no second payment.
  3. A payment rejection returns EXP-E-038 and the advance remains APPROVED.

#### EXT-EXP-PYR-01 — Request a payroll deduction (v1.0.0)

- **Direction:** Outbound request (EXP → PYR).
- **Dependency:** Optional; a manual employee receivable is the fallback.
- **Owner:** EXP.
- **Consumer:** PYR.
- **Purpose:** Request the recovery of an unrecovered advance or personal card amount through payroll
  after the employee has authorized the deduction.
- **Trigger:** An advance or personal card balance is `RECOVERY_DUE` and payroll deduction is
  authorized.
- **Request:** `{"employee_id": "uuid", "amount": "600.00", "currency": "AED", "reference": "advance:uuid", "payroll_period": "2026-07", "authorization_ref": "string(80)", "idempotency_key": "deduction:uuid:2026-07"}`
- **Response:** `{"status": "ACCEPTED", "deduction_reference": "DED-2026-07-0042", "payroll_period": "2026-07"}`
- **Success result:** PYR accepts the deduction request and returns a deduction reference; EXP keeps
  the balance open until the deduction is confirmed.
- **Business errors:** EXP-E-040 employee terminated with an open balance; EXP-E-038 request rejected.
- **Idempotency:** The key is `reference + payroll_period`; a replay returns the original deduction
  reference.
- **Timing:** Before the payroll cut-off for the period.
- **Standalone stub:** A deduction-request file with a confirmation register; accept one request per
  reference and period.
- **Data ownership:** PYR owns the payroll result and the deduction; EXP stores the authorization, the
  request reference, and the confirmed amount.
- **Conformance scenarios:**
  1. An authorized AED 600.00 deduction is accepted and later confirmed, settling the advance.
  2. A replay for the same period returns the original deduction reference.
  3. A request without employee authorization is rejected and the balance remains RECOVERY_DUE.

---
### 7.4 Published Events

| Event | Version | Trigger | Ordering key | Idempotency key | Consumers |
|---|---|---|---|---|---|
| `evt.exp.claim.submitted` | 1.0.0 | A claim is committed as SUBMITTED. | tenant + legal entity + claim | claim_id + version | Approvals, audit, reporting |
| `evt.exp.claim.approved` | 1.0.0 | Final approval makes a claim APPROVED. | tenant + legal entity + claim | claim_id + version | GNL, audit, reporting |
| `evt.exp.claim.rejected` | 1.0.0 | A claim is committed as REJECTED. | tenant + legal entity + claim | claim_id + version | Audit, reporting |
| `evt.exp.claim.reimbursed` | 1.0.0 | A claim is settled as REIMBURSED. | tenant + legal entity + claim | claim_id + settlement_id | Audit, reporting, cost analysis |
| `evt.exp.advance.settled` | 1.0.0 | An advance settlement is applied. | tenant + employee + advance | settlement_id | GNL, audit, recovery |
| `evt.exp.card.imported` | 1.0.0 | A card statement is imported. | tenant + card account + period | card_account_id + statement_period | Audit, card reconciliation |
| `evt.exp.receipt.duplicate_flagged` | 1.0.0 | A duplicate receipt or line is flagged. | tenant + employee + claim | candidate_id | Audit, fraud review |
| `evt.exp.policy.activated` | 1.0.0 | A policy version becomes ACTIVE. | tenant + policy scope + date | policy_id + version | Expense administration, audit |

**Payloads.**

```json
{
  "event": "evt.exp.claim.submitted",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "claim_id": "uuid",
  "employee_id": "uuid",
  "legal_entity_id": "uuid",
  "claim_currency": "EUR",
  "total_gross": "500.00",
  "functional_total": "542.50",
  "submitted_at": "2026-12-09T10:15:00+04:00"
}
```

```json
{
  "event": "evt.exp.claim.approved",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "claim_id": "uuid",
  "employee_id": "uuid",
  "functional_total": "542.50",
  "reimbursement_amount": "542.50",
  "approval_level": 2,
  "approved_at": "2026-12-09T14:20:00+04:00"
}
```

```json
{
  "event": "evt.exp.claim.rejected",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "claim_id": "uuid",
  "employee_id": "uuid",
  "reason": "string(400)",
  "rejected_at": "2026-12-09T14:25:00+04:00"
}
```

```json
{
  "event": "evt.exp.claim.reimbursed",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "claim_id": "uuid",
  "batch_id": "uuid",
  "paid_amount": "1000.00",
  "currency": "AED",
  "paid_at": "2026-12-10T09:00:00+04:00"
}
```

```json
{
  "event": "evt.exp.advance.settled",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "advance_id": "uuid",
  "claim_id": "uuid",
  "settled_amount": "400.00",
  "currency": "USD",
  "outstanding_after": "0.00",
  "settled_at": "2026-12-09T16:00:00+04:00"
}
```

```json
{
  "event": "evt.exp.card.imported",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "card_account_id": "uuid",
  "statement_period": "2026-11",
  "currency": "AED",
  "control_total": "12500.00",
  "imported_count": 23,
  "imported_at": "2026-12-01T08:00:00+04:00"
}
```

```json
{
  "event": "evt.exp.receipt.duplicate_flagged",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "candidate_id": "uuid",
  "claim_id": "uuid",
  "source_type": "RECEIPT",
  "match_score": "100.0000",
  "flagged_at": "2026-12-09T11:00:00+04:00"
}
```

```json
{
  "event": "evt.exp.policy.activated",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "policy_id": "uuid",
  "policy_code": "AE-EXP-2027",
  "policy_version": 4,
  "scope": "AE + MEALS",
  "effective_from": "2027-01-01",
  "activated_at": "2026-12-09T17:00:00+04:00"
}
```

### 7.5 Consumed Events

| Event | Source | Reaction | Duplicate, out-of-order, and unknown behavior |
|---|---|---|---|
| `evt.hrs.employee.updated` | HRS | Refresh the local employee view; existing claims keep their snapshot. | A duplicate is ignored by employee version; an older version is ignored; an unknown employee is quarantined for review. |
| `evt.hrs.employee.terminated` | HRS | Block new claims and advances; move open balances to recovery. | A duplicate does not repeat the block; an out-of-order termination before hire is quarantined; an unknown employee is logged. |
| `evt.vat.code.changed` | VAT | Invalidate the tax-code cache; new lines use the new version, submitted lines keep their snapshot. | A duplicate is ignored by tax-code version; an older version does not replace a newer one; an unknown code is quarantined. |
| `evt.prj.project.closed` | PRJ | Block new allocations to the project; existing allocations remain. | A duplicate is ignored by project version; an out-of-order closure before the expense date is quarantined; an unknown project is logged. |
| `evt.acp.payment.settled` | ACP | Mark the claim REIMBURSED and record the paid amount. | A duplicate is ignored by payment ID; a settlement before the instruction is quarantined; an unknown batch is logged. |
| `evt.acp.payment.rejected` | ACP | Return the batch or claim to a re-batchable status with the reason. | A duplicate is ignored by payment ID; a rejection after settlement is quarantined; an unknown claim is logged. |
| `evt.gnl.period.closed` | GNL | Prevent new posting instructions for the closed period and route corrections to the open period. | A duplicate is ignored by period ID; an out-of-order close before open is rejected; an unknown period is logged. |
| `evt.pyr.deduction.confirmed` | PYR | Reduce the advance or personal balance by the confirmed deduction. | A duplicate is ignored by deduction ID; a confirmation before the request is quarantined; an unknown reference is logged. |
| `evt.crd.transaction.posted` | CRD | Trigger a match attempt for the new card transaction. | A duplicate is ignored by external reference; an out-of-order posting uses the transaction date; an unknown card is quarantined. |

Duplicate handling uses the event identifier and the business key, not only the event name. An
out-of-order event is either applied with its business-effective date or quarantined with a visible
status; it is never silently applied to the wrong period. An unknown event or an event from an
unexpected source is retained in a review queue and has no business effect.

### 7.6 General Ledger Posting Contract

**EXP posts no journal entries.** It owns no ledger account, no journal sequence, no accounting
period, and no trial balance. EXP produces an `ExpensePostingInstruction` and sends it to GNL through
`EXT-EXP-GNL-01`; GNL validates the accounts, dimensions, and period and posts the journal. If a
consumer asks EXP for a journal, the answer is that EXP has none. No entry is created, reversed, or
revalued by EXP.

The accounting distribution uses only the following locally defined account purposes. A tenant maps
each purpose to its own chart of accounts.

| Account purpose | Meaning | Typical use |
|---|---|---|
| `EXPENSE_DEFAULT` | General expense | Default category expense. |
| `EXPENSE_TRAVEL` | Travel expense | Air, rail, and ground travel. |
| `EXPENSE_MEALS` | Meals and entertainment | Meals and client entertainment. |
| `EXPENSE_MILEAGE` | Mileage expense | Private-vehicle business mileage. |
| `INPUT_TAX_RECOVERABLE` | Recoverable input tax | Tax supported by a verified tax invoice. |
| `INPUT_TAX_NON_RECOVERABLE` | Non-recoverable tax cost | Tax added to the expense because it is not recoverable. |
| `EMPLOYEE_PAYABLE` | Employee reimbursement liability | Amount owed to the employee. |
| `EMPLOYEE_ADVANCE_RECEIVABLE` | Employee advance receivable | Money paid before the expense. |
| `EMPLOYEE_RECEIVABLE_PERSONAL` | Personal card receivable | Personal amount due from the employee. |
| `CORPORATE_CARD_CLEARING` | Corporate-card clearing liability | Amount owed to the card provider. |
| `ADVANCE_WRITE_OFF_EXPENSE` | Advance write-off expense | Approved write-off of an unrecoverable advance. |

**Posting templates.**

| Business event | Debit purpose | Credit purpose | Amount basis | Dimensions | Timing |
|---|---|---|---|---|---|
| Out-of-pocket claim posted | `EXPENSE_*` for net plus non-recoverable tax; `INPUT_TAX_RECOVERABLE` for recoverable tax | `EMPLOYEE_PAYABLE` | Line cost and recoverable tax; credit equals gross reimbursable | Cost center, project, employee | On claim approval, before reimbursement |
| Advance disbursed | `EMPLOYEE_ADVANCE_RECEIVABLE` | `EMPLOYEE_PAYABLE` | Advance amount | Employee, legal entity | On advance approval |
| Advance settled | `EMPLOYEE_PAYABLE` | `EMPLOYEE_ADVANCE_RECEIVABLE` | Applied settlement amount | Employee, advance, claim | On settlement |
| Corporate-card claim posted | `EXPENSE_*`; `INPUT_TAX_RECOVERABLE` | `CORPORATE_CARD_CLEARING` | Business amount and recoverable tax | Cost center, project, employee, card account | On claim approval |
| Personal card amount | `EMPLOYEE_RECEIVABLE_PERSONAL` | `CORPORATE_CARD_CLEARING` | Personal amount | Employee, card account | On personal classification |
| Claim reversal | `EMPLOYEE_PAYABLE` or `EMPLOYEE_RECEIVABLE_PERSONAL` | `EXPENSE_*` and `INPUT_TAX_RECOVERABLE` | Reversed amount | Original dimensions | On approved reversal |
| Advance write-off | `ADVANCE_WRITE_OFF_EXPENSE` | `EMPLOYEE_ADVANCE_RECEIVABLE` | Outstanding amount | Employee, legal entity | On approved write-off |

Every template is balanced: total debits equal total credits in the instruction currency. The
instruction carries the claim or advance source, its version, the legal entity, the currency, the
dimensions, the tax code, and the evidence reference. Non-recoverable tax is included in the expense
debit and never in `INPUT_TAX_RECOVERABLE`.

**Period and reversal rules.** A posting instruction is sent only when the GNL period for the
instruction date is open. If the period is closed, GNL returns EXP-E-039 and the claim remains
`APPROVED`; EXP records the failure and does not post a partial distribution. A correction to a posted
claim is sent as a new instruction that reverses the original distribution and posts the corrected
one; the original instruction is never edited. A reversal references the original instruction and
carries a reason.

**Rounding and residual.** Each instruction line is rounded to the currency minor units. Any residual
between the claim total and the sum of expense and tax lines is assigned to the largest expense
allocation, following EXP-CALC-007. The instruction remains balanced after the residual assignment.

**Idempotency and rejection.** The idempotency key is `source_type + source_id + source_version`. A
replay returns the original journal reference. If GNL rejects an instruction, EXP leaves the claim in
`APPROVED`, stores the rejection reason, and exposes it to the actor; no reimbursement batch may
include the claim until the instruction is accepted. EXP stores the journal reference and posting
time as evidence but never writes or reverses the journal itself.

**ACP and GNL handoff.** GNL recognizes `EMPLOYEE_PAYABLE` when it accepts the claim distribution. ACP
pays that payable through `EXT-EXP-ACP-01` or `EXT-EXP-ACP-02` and returns the settlement. EXP never
pays an employee, never holds a bank balance, and never records a cash movement. The handoff is
complete when GNL has accepted the distribution and ACP has accepted the payment instruction. The
claim is `POSTED` after the first, `REIMBURSEMENT_REQUESTED` after the second, and `REIMBURSED` only
after the payment settlement is confirmed.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor message | Retained data | Production permission |
|---|---|---|---|---|---|
| HRS (Required) | New employee validation and automatic route resolution | Existing claims, approvals, and settlements; manual employee import | "Employee data is unavailable; existing claims continue and new claims wait for the import." | Employee snapshot and version | Development and acceptance only; production requires HRS. |
| GNL (Required) | Journal posting and period validation | Claim approval, evidence, allocation, and a queued instruction | "The accounting period cannot be confirmed; the claim remains approved and the instruction is queued." | Instruction, reason, and retry status | Allowed with manual posting, visibly flagged per claim. |
| ACP (Required) | Payment execution and settlement | Batch building and a payment-instruction file | "Payment is not connected; the batch is ready for manual payment." | Instruction, batch, and manual settlement | Allowed with a manual payment register, visibly flagged. |
| VAT (Optional) | Automatic tax-code and recovery resolution | Manual tax code and recovery rate on the line | "Manual tax data is in use for this claim." | Tax code, rate, and manual flag | Allowed; the tax reviewer approves the manual code. |
| MCR (Optional) | Automatic exchange-rate resolution | Manual rate entry with a source reference | "A manual exchange rate is in use for this claim." | Rate, rate date, rate source, and version | Allowed; the Finance Controller approves the manual rate. |
| PRJ (Optional) | Automatic project status validation | Manual project list and allocation | "Project validation is manual; confirm the project is open." | Project and cost-center identifiers | Allowed; the project owner confirms the dimension. |
| CRD (Optional) | Automatic card feed | Manual card transaction file import | "The card feed is manual; the statement control total is required." | Imported transactions and control total | Allowed; the card administrator imports the file. |
| PYR (Optional) | Payroll deduction of an employee balance | Manual employee receivable and direct recovery | "Payroll deduction is unavailable; recover the balance directly or write it off." | Authorization and receivable | Allowed; recovery is recorded manually. |

A degraded mode is visible on the affected claim, advance, batch, or card record and is shown in the
reports. A record created in a degraded mode is not silently treated as fully integrated; the
integration gap remains part of the audit evidence.

### 7.8 Contract Test Scenarios

1. **Standard claim:** net USD 250.00 + tax USD 12.50 = gross USD 262.50; at 100% recovery the
   recoverable tax is USD 12.50, the expense cost is USD 250.00, and the claim is within policy.
2. **Policy exception:** a daily meals limit of USD 60.00 and a line of USD 75.50 produce an excess of
   USD 15.50; submission is blocked until an exception is approved, then the claim is accepted.
3. **Mileage:** 142.500 miles at USD 0.670000 per mile = USD 95.48; 100.000 km at USD 0.400000 per km
   = USD 40.00.
4. **Per diem:** 3 full days at USD 75.00, 1 partial day at 50%, and 2 meals at USD 15.00 =
   USD 232.50.
5. **Currency:** EUR 500.00 at EUR→USD 1.085000 = USD 542.50; at USD→AED 3.672500 = AED 1,992.33.
6. **Advance offset:** an advance of USD 400.00 against a USD 1,000.00 claim leaves USD 600.00
   reimbursable and zero outstanding on the advance.
7. **Multiple advances:** USD 300.00 and USD 500.00 against a USD 600.00 claim apply USD 300.00 and
   USD 300.00; USD 200.00 remains outstanding on the second advance.
8. **Allocation:** USD 100.00 split equally across three cost centers yields USD 33.34, USD 33.33,
   and USD 33.33.
9. **Tax recovery:** VAT AED 50.00 at 50% recovery yields AED 25.00 recoverable, AED 25.00
   non-recoverable, and an expense cost of AED 1,025.00 on a net of AED 1,000.00.
10. **Duplicate:** a prior USD 240.00 line at "Gulf Hotel" on 2026-05-10 and a new line with the same
    amount and merchant on 2026-05-12 score 99.5556% with a 90-day window and create a candidate.
11. **Batch:** reimbursement claims of AED 1,000.00, AED 250.00, and AED 500.00 produce a batch total
    of AED 1,750.00; a fully offset claim is excluded.
12. **Card import:** a 25-row feed with a control total of AED 12,500.00 rejects one duplicate
    reference, quarantines one unmapped card, and imports 23 rows.
13. **Approval:** a functional claim of USD 7,500.00 with thresholds of USD 1,000.00 and USD 5,000.00
    requires line-manager, level-1, and level-2 approvals in sequence.
14. **Reversal:** a reimbursed USD 500.00 claim later confirmed as a duplicate creates a USD 500.00
    recovery receivable and a reversal instruction; the original payment remains visible.

---
## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Drill-down and recipients | Reconciliation purpose |
|---|---|---|---|---|---|---|
| EXP-RPT-001 | Expense claim register | One row per claim | Legal entity, date range, status, employee, currency | Claim number, employee, purpose, claim date, currency, gross, recoverable tax, reimbursable, status | Claim; Expense Administrator, Finance Controller | Reconciles claims to batches and postings. |
| EXP-RPT-002 | Expense by category | One row per category and period | Legal entity, period, category, currency | Category, line count, net, tax, recoverable tax, gross, policy excess | Category; Finance Controller, department heads | Explains spend by category and the cost of exceptions. |
| EXP-RPT-003 | Expense by project and cost center | One row per project, cost center, and period | Legal entity, period, project, cost center | Project, cost center, cost type, allocated amount, claim count | Allocation; project owners, Finance Controller | Reconciles allocated cost to the ledger. |
| EXP-RPT-004 | Policy exceptions and overrides | One row per exception | Legal entity, period, category, approver | Claim, line, exception type, limit, claimed, excess, justification, approver, status | Exception; Finance Controller, Internal Auditor | Shows every departure from policy and its approval. |
| EXP-RPT-005 | Receipt evidence completeness | One row per claim line above threshold | Legal entity, period, category | Line, amount, receipt status, receipt amount, tax invoice flag, mismatch | Line; Expense Administrator, Tax Reviewer | Proves that reimbursed lines have evidence. |
| EXP-RPT-006 | Duplicate candidates and outcomes | One row per candidate | Legal entity, period, status, score | Source, matched source, score, basis, reviewer, resolution, recovery amount | Candidate; Internal Auditor, Finance Controller | Proves duplicates were reviewed and recovered. |
| EXP-RPT-007 | Advance register and aging | One row per advance | Legal entity, employee, status, due date | Advance number, employee, amount, paid date, settled, outstanding, due date, age, recovery owner | Advance; Finance Controller, Payroll Specialist | Reconciles advances paid to advances settled and recovered. |
| EXP-RPT-008 | Reimbursement batch status | One row per batch | Legal entity, period, currency, status | Batch number, cycle, claim count, total, instruction reference, paid amount, status | Batch; Accounts Payable Specialist, Finance Controller | Reconciles batch totals to ACP settlements. |
| EXP-RPT-009 | Corporate-card unmatched and personal | One row per card transaction | Card account, period, status | Transaction reference, employee, merchant, amount, match status, personal amount, age, dispute | Card transaction; Corporate Card Administrator, Finance Controller | Reconciles the card statement to matching and personal recovery. |
| EXP-RPT-010 | VAT recovery evidence | One row per recoverable tax line | Legal entity, tax period, jurisdiction | Claim, line, supplier tax registration, tax invoice, net, tax, recovery rate, recoverable, non-recoverable | Line; Tax Reviewer, Finance Controller | Reconciles the recovery claim to tax invoices. |
| EXP-RPT-011 | Mileage and per-diem | One row per mileage or per-diem line | Legal entity, period, employee | Trip date, vehicle or destination, distance or days, rate, meals, amount | Line; Expense Administrator, Finance Controller | Verifies travel allowances and rates. |
| EXP-RPT-012 | Approval and segregation-of-duties audit | One row per approval decision | Legal entity, period, claim | Claim, sequence, approver, role, authority, decision, delegated from, time, reason | Claim; Internal Auditor | Proves the route and independence of approvals. |
| EXP-RPT-013 | Open claim aging | One row per open claim | Legal entity, status, age bucket | Claim, employee, submitted date, age, current step, amount, blocker | Claim; Expense Administrator, Finance Controller | Prevents stale claims and unclaimed liabilities. |
| EXP-RPT-014 | Expense reconciliation to ACP and GNL | One row per legal entity and period | Legal entity, period, currency | Claim total, posted total, payable, paid, advance offset, reversal, difference | Instruction or batch; Finance Controller, Internal Auditor | Reconciles expense, payable, payment, and ledger distribution. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the legal entity, period, currency, and the
   policy and tax-rule versions used.
2. A report total reconciles to its source claims, batches, or instructions; a difference above the
   configured tolerance is an error, not a rounding note.
3. A historical report uses the policy, tax rate, exchange rate, and allocation version effective on
   the transaction date, not the current version.
4. A report shows the claim or advance version and the current status, including held or degraded
   records.
5. Bank account references and personal identifiers are masked according to the configured access
   role; only the roles that need them see them in full.
6. A report never changes a business record; exporting or drilling down is read-only.
7. Every report states whether it includes reimbursed, closed, cancelled, or rejected records.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute or pay | May audit |
|---|---|---|---|---|
| Expense claim | Employee | Line Manager and Expense Approver | Accounts Payable Specialist | Internal Auditor |
| Policy and rate change | Expense Administrator | Finance Controller | Expense Administrator | Internal Auditor |
| Policy exception | Employee or Expense Administrator | Approver above the first level | No separate execution | Internal Auditor |
| Advance | Employee | Line Manager and Finance Controller | Accounts Payable Specialist | Internal Auditor |
| Reimbursement batch | Expense Administrator | Finance Controller | Accounts Payable Specialist | Internal Auditor |
| Corporate-card personal amount | Corporate Card Administrator | Finance Controller | Payroll Specialist or Accounts Payable Specialist | Internal Auditor |
| Advance write-off | Expense Administrator | Finance Controller and Chief Financial Officer | No separate execution | Internal Auditor |
| Duplicate resolution | Expense Administrator | Finance Controller | Accounts Payable Specialist | Internal Auditor |

No actor may prepare and approve the same claim, exception, advance, batch, write-off, or
reallocation. A claimant may never approve their own claim. An approver may never execute the payment
for a claim they approved. The Internal Auditor may view every record and may not prepare, approve, or
pay any of them.

### 9.2 Approval Matrix

| Item | Line Manager | Department Head | Finance Controller | Chief Financial Officer |
|---|---|---|---|---|
| Claim below 1,000 functional units | Required | Not required | Not required | Not required |
| Claim 1,000 to 4,999.99 | Required | Required | Not required | Not required |
| Claim 5,000 to 24,999.99 | Required | Required | Required | Not required |
| Claim 25,000 and above | Required | Required | Required | Required |
| Claim with an approved exception | Amount level plus one level | Amount level plus one level | Amount level plus one level | Amount level plus one level |
| Advance below 1,000 | Required | Not required | Not required | Not required |
| Advance 1,000 and above | Required | Not required | Required | Not required |
| Advance 10,000 and above | Required | Required | Required | Required |
| Policy change | Not required | Not required | Required | Required |
| Advance write-off | Not required | Not required | Required | Required |
| Duplicate recovery | Not required | Not required | Required | Not required |

Thresholds are configuration in the functional currency and are applied to the claim functional total,
not to the claim currency amount. A delegation is valid only when it is effective on the decision
date, is limited to the delegator's authority, names a delegate other than the delegator, and lasts no
longer than the configured maximum. The matrix is a minimum; a tenant may add a level but may not
remove one.

### 9.3 Audit Trail

Every category, policy, claim, line, receipt, mileage log, per-diem entitlement, allocation,
exception, approval decision, advance, settlement, batch, card transaction, duplicate decision,
posting instruction, reallocation, hold, reversal, write-off, and retention action records the actor,
role, tenant, object, action, prior and new state, time, reason, and evidence hash. Audit records are
append-only and are never updated or deleted, including by an administrator.

Access to another employee's claim, receipt, bank reference, or advance is itself an auditable event.
The trail supports reconstruction of a claim at any point in its history, including the policy
version, tax rule, exchange rate, approvals, duplicate result, and posting reference that applied. A
posted, reimbursed, closed, written-off, or purged record remains traceable through its audit record
and reconstruction index.

### 9.4 Reconciliation and Period Controls

1. **Claim to lines:** claim gross equals the sum of line gross amounts; a difference above zero is an
   error.
2. **Batch to claims:** batch total equals the sum of member reimbursement amounts; the claim count
   matches the member list.
3. **Batch to ACP:** the accepted instruction equals the batch total, and the settled amount equals the
   paid amount per employee.
4. **Claim to GNL:** the accepted posting instruction equals the claim expense plus recoverable tax,
   and the credit equals the employee payable or card clearing amount.
5. **Card clearing:** the card statement control total equals imported transactions plus excluded
   items, and the clearing balance equals unpaid card transactions.
6. **Advance:** advance paid minus applied settlements equals outstanding; the sum of settlements
   never exceeds the advance.
7. **VAT recovery:** the recoverable tax in the claim equals the amount reported for recovery, and
   every amount has a verified tax invoice.
8. **Duplicate:** a confirmed duplicate is either excluded before payment or recovered after payment,
   with no case left open beyond the configured review period.

Period controls use the reimbursement cut-off and the GNL period. A claim approved after the cut-off
waits for the next batch. A correction to a posted claim in a closed period is routed to the open
period with approval; EXP records the exception and posts nothing itself. The cut-off, period status,
and correction approval are visible on the batch and the claim.

### 9.5 Compliance and Retention

| Record | Minimum retention | Legal hold | Notes |
|---|---|---|---|
| Claim, line, approval, exception | Configured retention period, default 10 years | Yes | Supports reimbursement, tax, and audit reconstruction. |
| Receipt and tax invoice evidence | Configured period, default 7 years | Yes | The tax period may require a longer period; configuration wins when longer. |
| Advance and settlement | Configured period, default 10 years | Yes | Includes recovery and write-off evidence. |
| Reimbursement batch and payment reference | Configured period, default 10 years | Yes | Reconciles to ACP and bank records. |
| Corporate-card transaction and match | Configured period, default 7 years | Yes | Includes personal recovery and dispute outcome. |
| Duplicate candidate and decision | Configured period, default 10 years | Yes | Proves fraud prevention and recovery. |
| VAT recovery evidence | Jurisdiction tax period plus the configured period | Yes | Jurisdiction-specific; set by the tax reviewer. |
| Audit record and reconstruction index | Life of the record plus the configured period | Yes | Retained even after the business record is purged. |
| Policy and rate version | Life of the policy plus the configured period | Yes | Proves the rule applied on the expense date. |

Retention is configuration, not a universal legal statement. A jurisdiction may require a longer
period; the tenant sets the longer value. A legal hold overrides the retention end. Purge requires two
authorized actors, a written reason, and a retained purge certificate; a record under hold is never
purged. Personal data is retained only as long as the expense, tax, audit, or legal obligation
requires, and access is limited to the roles that need it.

---
## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values or range | Scope | Business effect |
|---|---|---|---|---|---|---|
| EXP-CFG-001 | Receipt required threshold | money | USD 25.00 | 0.00 to 10,000.00 | Legal entity | Lines at or above the amount need a receipt. |
| EXP-CFG-002 | Itemized receipt threshold | money | USD 100.00 | 0.00 to 50,000.00 | Legal entity | Lines at or above the amount need an itemized receipt. |
| EXP-CFG-003 | Claim submission window | integer days | 60 | 0 to 365 | Legal entity | A claim older than the window is blocked. |
| EXP-CFG-004 | Late claim justification threshold | integer days | 90 | 0 to 730 | Legal entity | A claim older than this needs a late-submission exception. |
| EXP-CFG-005 | Department-head approval threshold | money | USD 1,000.00 | 0.00 to 100,000.00 | Legal entity | Claims at or above the amount add department-head approval to the line-manager approval. |
| EXP-CFG-006 | Finance-controller approval threshold | money | USD 5,000.00 | 0.00 to 1,000,000.00 | Legal entity | Claims at or above the amount add finance-controller approval. |
| EXP-CFG-007 | Chief-financial-officer approval threshold | money | USD 25,000.00 | 0.00 to 10,000,000.00 | Legal entity | Claims at or above the amount add chief-financial-officer approval. |
| EXP-CFG-008 | Default cost center required | bool | true | true, false | Legal entity | When true, a line without a cost center uses the employee default; when false, the line is blocked. |
| EXP-CFG-009 | Mileage rate | decimal | 0.670000 | 0.000001 to 100.000000 | Legal entity and country | Amount per mile or kilometre. |
| EXP-CFG-010 | Mileage unit | enum | MILE | MILE, KM | Legal entity and country | Unit in which the rate is quoted. |
| EXP-CFG-011 | Full-day per diem | money | USD 75.00 | 0.00 to 5,000.00 | Country and city | Full-day meal and incidental allowance. |
| EXP-CFG-012 | Partial-day percentage | percentage | 50.0000 | 0.0000 to 100.0000 | Country and city | Portion of the full-day rate for a partial day. |
| EXP-CFG-013 | Meal deduction | money | USD 15.00 | 0.00 to 1,000.00 | Country and city | Amount deducted for each meal provided. |
| EXP-CFG-014 | Lodging included in per diem | bool | false | true, false | Country and city | Whether the per diem covers lodging. |
| EXP-CFG-015 | Duplicate detection window | integer days | 90 | 1 to 365 | Tenant | How far back duplicate matching looks. |
| EXP-CFG-016 | Duplicate amount tolerance | money | USD 0.00 | 0.00 to 100.00 | Tenant | Absolute amount difference treated as an amount match. |
| EXP-CFG-017 | Duplicate score threshold | percentage | 85.0000 | 50.0000 to 100.0000 | Tenant | Minimum score that creates a duplicate candidate. |
| EXP-CFG-018 | Advance settlement due days | integer days | 14 | 0 to 180 | Legal entity | Days after trip end before an advance becomes due. |
| EXP-CFG-019 | Advance per-request limit | money | USD 3,000.00 | 0.00 to 100,000.00 | Legal entity | Maximum single advance. |
| EXP-CFG-020 | Maximum outstanding advance | money | USD 5,000.00 | 0.00 to 500,000.00 | Legal entity | Maximum total outstanding per employee. |
| EXP-CFG-021 | Reimbursement cycle | enum | WEEKLY | WEEKLY, BIWEEKLY, MONTHLY | Legal entity | How often reimbursement batches are built. |
| EXP-CFG-022 | Reimbursement cut-off weekday | enum | WEDNESDAY | MONDAY to SUNDAY | Legal entity | Last day a claim enters the current cycle. |
| EXP-CFG-023 | Card match window | integer days | 5 | 1 to 60 | Legal entity | Days before an unmatched card transaction escalates. |
| EXP-CFG-024 | Personal card recovery days | integer days | 30 | 0 to 365 | Legal entity | Days to recover a personal card amount. |
| EXP-CFG-025 | Tax recovery enabled | bool | true | true, false | Legal entity | Whether recoverable tax is calculated at all. |
| EXP-CFG-026 | Default recovery rate | percentage | 100.0000 | 0.0000 to 100.0000 | Legal entity and category | Recovery rate used when the tax rule does not override it. |
| EXP-CFG-027 | Exchange rate date rule | enum | EXPENSE_DATE | EXPENSE_DATE, CLAIM_DATE, PERIOD_END | Legal entity | Date on which the conversion rate is selected. |
| EXP-CFG-028 | Receipt amount tolerance | money | USD 0.00 | 0.00 to 10.00 | Legal entity | Allowed difference between receipt and line amount. |
| EXP-CFG-029 | Evidence retention period | integer years | 10 | 1 to 50 | Tenant | Minimum retention for claims and approvals. |
| EXP-CFG-030 | Receipt retention period | integer years | 7 | 1 to 50 | Tenant | Minimum retention for receipts and tax invoices. |
| EXP-CFG-031 | Delegation maximum days | integer days | 30 | 1 to 365 | Tenant | Maximum duration of an approval delegation. |
| EXP-CFG-032 | Rounding mode | enum | HALF_UP | HALF_UP, HALF_EVEN | Tenant | Rounding mode for monetary results when the currency does not require another mode. |

A policy field overrides the corresponding configuration parameter for its scope; the configuration
value applies when the policy leaves the field empty. Configuration is business policy with an
effective date and an approver. A change applies to
transactions dated on or after its effective date and never re-prices a submitted claim. A parameter
change is audited with its prior and new value. Tenant-level parameters may not be weakened below a
legal-entity minimum where the legal entity sets a stricter value.

---

## 11. Edge Cases and Error Handling

1. **One receipt covers several lines.** The receipt remains linked to each line and the combined
   line gross equals the receipt amount within tolerance; a partial allocation of the receipt is not
   permitted unless the receipt is split with a reason.
2. **A claim mixes two currencies.** Each line carries its own currency and rate; the claim reports
   the claim currency total and the functional total, and approval compares the functional total.
3. **An employee terminates while a claim is in approval.** The claim continues through approval but
   payment is routed to the final settlement; new claims and advances are blocked.
4. **An advance exceeds the claim.** The claim is fully offset, reimbursement is zero, the remaining
   advance stays outstanding, and the advance becomes due on its settlement date.
5. **A card transaction is imported twice.** The second import is rejected by external reference and
   the original is unchanged; if the duplicate was already claimed, a duplicate candidate is created.
6. **The exchange rate is missing at approval.** The claim remains approved only with a recorded rate;
   a missing rate blocks submission and posting, never a silent zero.
7. **The policy changes while a claim is in approval.** The submitted claim keeps its policy snapshot;
   a new line added after the change uses the new policy, so the claim must be returned and
   resubmitted as a new version.
8. **A backdated claim arrives after the accounting period closes.** The claim is captured and
   approved, and the posting instruction is routed to the open period with an explicit period
   exception.
9. **Meals provided exceed the per-diem allowance.** The amount is zero, not negative, and the
   entitlement is flagged for review; the employee cannot claim a negative per diem.
10. **A duplicate is discovered after reimbursement.** The claim is reversed, a recovery receivable is
    created, and the original payment remains visible; no record is deleted.
11. **The bank rejects a reimbursement.** The batch is partially paid, the affected claim returns to
    `REIMBURSEMENT_REQUESTED`, and the reason is shown to the employee and ACP.
12. **The employee changes bank details after approval.** The payment uses the bank reference
    snapshotted at batch submission; a change requires a new batch and is audited.
13. **A legal hold is applied during a purge.** The purge stops, the hold is recorded, and no record is
    removed; the purge must be re-approved after the hold is released.
14. **A card dispute is resolved in the employee's favour.** The transaction is excluded or reduced,
    the linked claim line is corrected, and any personal amount is recalculated.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The legal entity, employee, project, cost center, and tax code identifiers are stable and available
   from the owning domain or from the local stub.
2. The tenant configures expense policy, tax recovery, and approval thresholds to its jurisdiction;
   this specification does not assert a statutory rate, limit, or retention period.
3. Receipts and tax invoices are captured in a readable form and their content can be verified by an
   authorized actor.
4. The chart of accounts contains a mapping for every account purpose in §7.6 before the first
   posting instruction.
5. Accounts Payable and the bank execute payments; EXP never holds or moves cash.
6. Payroll deduction is optional and requires the employee's authorization and the payroll owner's
   acceptance.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| EXP-OQ-001 | Should per-diem rates follow a statutory table, a negotiated company rate, or both by destination? | Allowance amount and tax treatment. | Support both with a priority rule; default to the company rate and record the basis. |
| EXP-OQ-002 | How should a mileage rate change mid-month be applied to trips already claimed? | Reimbursement amount. | Apply the trip-date rate and never re-price a submitted line. |
| EXP-OQ-003 | Which expense categories are non-recoverable for VAT/GST in each jurisdiction? | Recoverable tax and cost. | Configure by jurisdiction and category; require tax-reviewer approval. |
| EXP-OQ-004 | Is a digital receipt or e-invoice sufficient evidence without a paper original? | Evidence acceptance. | Accept a verified digital document with a content hash and audit trail. |
| EXP-OQ-005 | Is the corporate card a company liability or an employee liability with company guarantee? | Payable and recovery accounting. | Model the card as a company clearing liability and personal amounts as employee receivables. |
| EXP-OQ-006 | Is payroll deduction for an unrecovered advance lawful in every operating jurisdiction? | Recovery route. | Require written employee authorization and legal confirmation per jurisdiction. |
| EXP-OQ-007 | What duplicate score and tolerance balance fraud prevention against false positives? | Review workload. | Start at 85.0000% and zero tolerance, then tune from measured false positives. |
| EXP-OQ-008 | How long may an approval delegation last, and must it be re-approved? | Control strength. | Cap at 30 days by default; require re-approval for a longer period. |
| EXP-OQ-009 | Which exchange rate date applies to an advance settled in a different currency from the claim? | Settlement amount. | Use the claim rate and record the advance rate for evidence. |
| EXP-OQ-010 | Who may approve the write-off of an unrecovered advance, and at what amount? | Loss recognition. | Require Finance Controller and CFO approval; configure a lower threshold for small balances. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Expenses documentation (Odoo 17) | Odoo | https://www.odoo.com/documentation/17.0/applications/finance/expenses.html | Expense capture, receipt attachment, expense reports, and approval concepts | 2026-12-09 |
| S2 | Expense Claim | Frappe HRS Documentation | https://docs.frappe.io/hr/expense-claim | Expense types, claim approval, advance deduction, and unclaimed-claim reporting | 2026-12-09 |
| S3 | Standard mileage rates | Internal Revenue Service | https://www.irs.gov/tax-professionals/standard-mileage-rates | Mileage-rate concept and the need for an effective-dated rate | 2026-12-09 |
| S4 | Per diem rates | U.S. General Services Administration | https://www.gsa.gov/travel/plan-book/per-diem-rates | Per-diem allowance concept and destination-based rates | 2026-12-09 |
| S5 | VAT refunds: claiming online | European Commission, Your Europe | https://europa.eu/youreurope/business/finance-and-tax/vat/vat-refunds/index_en.htm | VAT recovery concept and the evidence-based refund process | 2026-12-09 |
| S6 | Claim tax relief for your job expenses | GOV.UK | https://www.gov.uk/tax-relief-for-employees | Employee expense evidence and the distinction between reimbursed and unreimbursed expenses | 2026-12-09 |

### 13.2 Derivation Notes

1. **(D) Policy as an effective-dated rule pack.** The category, threshold, limit, mileage, per-diem,
   and approval rules are derived from common expense-policy practice and modelled as versioned
   business policy so a rate change never rewrites history.
2. **(S) Receipt capture and claim reporting.** The public Odoo documentation describes attaching
   receipts and grouping expenses into a report; the Frappe HRS documentation describes expense types,
   claim approval, and advance deduction. This specification paraphrases those concepts and adds the
   local evidence, fingerprint, and duplicate model.
3. **(S) Advance deduction from a claim.** The Frappe HRS expense-claim documentation describes
   deducting a paid employee advance from a claim and paying the remainder. This specification adds
   oldest-first settlement, currency conversion, and a due-date recovery path.
4. **(S) Mileage and per-diem rates.** The IRS mileage page and the GSA per-diem page show that rates
   are effective-dated and destination- or period-specific. EXP treats every rate as configuration,
   not as a universal statutory value.
5. **(S) VAT recovery evidence.** The European Commission guidance describes VAT refunds as an
   evidence-based claim. EXP models recovery as a gated amount requiring an eligible category, a tax
   code, a verified tax invoice, and a recovery rate.
6. **(D) Duplicate detection.** The fingerprint, window, amount tolerance, merchant similarity, and
   review workflow are derived from expense-control practice; they are not copied from a vendor
   implementation.
7. **(D) No journal postings.** EXP owns the expense decision and distribution, not the ledger. The
   separation of EXP, GNL, and ACP is the project's own business boundary.
8. **(D) No vendor source code or internal design was used.** Only public user documentation,
   government guidance, and first-principles business analysis informed this specification. No
   repository, database schema, private API, or proprietary implementation detail was consulted.

---
## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| EXP-FR-001 | Maintain expense categories | Must | 3.1 |
| EXP-FR-002 | Maintain an effective-dated expense policy | Must | 3.1 |
| EXP-FR-003 | Resolve the policy for a claim line | Must | 3.1 |
| EXP-FR-004 | Configure receipt and evidence requirements | Must | 3.1 |
| EXP-FR-005 | Create an expense claim | Must | 3.2 |
| EXP-FR-006 | Add and price an expense line | Must | 3.2 |
| EXP-FR-007 | Submit an expense claim | Must | 3.2 |
| EXP-FR-008 | Amend, withdraw, or cancel a claim | Must | 3.2 |
| EXP-FR-009 | Attach receipt evidence | Must | 3.3 |
| EXP-FR-010 | Validate receipt content | Must | 3.3 |
| EXP-FR-011 | Match a receipt to its line | Must | 3.3 |
| EXP-FR-012 | Validate a claim against policy | Must | 3.4 |
| EXP-FR-013 | Record a policy exception | Must | 3.4 |
| EXP-FR-014 | Block prohibited expenses | Must | 3.4 |
| EXP-FR-015 | Capture a mileage expense | Must | 3.5 |
| EXP-FR-016 | Calculate the mileage amount | Must | 3.5 |
| EXP-FR-017 | Capture a per-diem entitlement | Must | 3.5 |
| EXP-FR-018 | Calculate the per-diem amount | Must | 3.5 |
| EXP-FR-019 | Capture a foreign-currency expense | Must | 3.6 |
| EXP-FR-020 | Determine tax and tax recovery | Must | 3.6 |
| EXP-FR-021 | Provide VAT recovery evidence | Must | 3.6 |
| EXP-FR-022 | Convert claim totals for approval and payment | Must | 3.6 |
| EXP-FR-023 | Allocate an expense line | Must | 3.7 |
| EXP-FR-024 | Enforce allocation completeness | Must | 3.7 |
| EXP-FR-025 | Reallocate a posted claim | Should | 3.7 |
| EXP-FR-026 | Determine the approval route | Must | 3.8 |
| EXP-FR-027 | Record an approval, rejection, or return | Must | 3.8 |
| EXP-FR-028 | Enforce approval segregation of duties | Must | 3.8 |
| EXP-FR-029 | Delegate approval authority | Should | 3.8 |
| EXP-FR-030 | Request an employee advance | Must | 3.9 |
| EXP-FR-031 | Approve and disburse an advance | Must | 3.9 |
| EXP-FR-032 | Settle an advance against a claim | Must | 3.9 |
| EXP-FR-033 | Recover an unsettled advance | Must | 3.9 |
| EXP-FR-034 | Build a reimbursement batch | Must | 3.10 |
| EXP-FR-035 | Hand a reimbursement batch to Accounts Payable | Must | 3.10 |
| EXP-FR-036 | Record reimbursement settlement | Must | 3.10 |
| EXP-FR-037 | Hold or reverse a reimbursement | Should | 3.10 |
| EXP-FR-038 | Import corporate-card transactions | Must | 3.11 |
| EXP-FR-039 | Match a card transaction to a claim line | Must | 3.11 |
| EXP-FR-040 | Classify a personal card amount | Must | 3.11 |
| EXP-FR-041 | Dispute a card transaction | Should | 3.11 |
| EXP-FR-042 | Detect duplicate receipts and claim lines | Must | 3.12 |
| EXP-FR-043 | Review a duplicate candidate | Must | 3.12 |
| EXP-FR-044 | Prevent duplicate reimbursement | Must | 3.12 |
| EXP-FR-045 | Provide employee self-service inquiry | Must | 3.13 |
| EXP-FR-046 | Maintain the expense audit trail | Must | 3.13 |
| EXP-FR-047 | Retain and hold expense records | Must | 3.13 |
| EXP-FR-048 | Publish expense events | Should | 3.13 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Account purpose** | A locally defined business role for an account, mapped by the tenant to its chart of accounts. |
| **Advance** | Money paid to an employee before an expense, settled against later claims. |
| **Advance settlement** | The application of a claim amount to reduce an advance balance. |
| **Allocation** | The split of a claim line cost across project and cost center. |
| **Audit record** | An append-only fact describing who changed what, when, why, and with what evidence. |
| **Category** | A business classification of expense with account, evidence, and recovery behavior. |
| **Claim** | An employee's request for reimbursement or cost recognition. |
| **Claim currency** | The currency in which the expense was incurred. |
| **Claim version** | An increment of a claim after submission, preserving every earlier state. |
| **Corporate card** | A company payment card whose transactions are imported and matched to claims. |
| **Corporate-card clearing** | The liability recorded for card transactions until the card provider is settled. |
| **Cut-off** | The last date or time at which a claim enters the current reimbursement cycle. |
| **Cost center** | An organizational dimension to which expense cost is allocated. |
| **Duplicate candidate** | A suspected repeat of a receipt, claim line, or card transaction. |
| **Evidence hash** | A 64-character digest proving that evidence content has not changed. |
| **Exception** | An approved, justified departure from a policy limit or evidence rule. |
| **Expense line** | One expense within a claim with category, amount, tax, evidence, and allocation. |
| **Fingerprint** | A deterministic identifier built from receipt or transaction fields for duplicate matching. |
| **Functional currency** | The legal entity's accounting currency. |
| **Legal hold** | A directive that prevents deletion or alteration regardless of retention expiry. |
| **Mileage** | A reimbursable business distance travelled in a private vehicle at a configured rate. |
| **Open item** | A claim, advance, or card amount that is not yet settled or closed. |
| **Payment instruction** | The business instruction to Accounts Payable to pay an employee or advance. |
| **Per diem** | A fixed daily allowance for meals and incidentals while travelling. |
| **Policy** | An effective-dated set of expense limits, thresholds, and rates. |
| **Policy excess** | The amount by which a claim exceeds a policy limit. |
| **Policy snapshot** | The policy version and values copied onto a claim line when it is validated. |
| **Posting instruction** | The accounting distribution sent to GNL before a claim becomes POSTED. |
| **Receipt** | A document proving an expense, its supplier, date, amount, and currency. |
| **Recovery** | The collection of an advance or personal card balance from an employee. |
| **Reimbursement** | The payment of an approved, posted claim amount not covered by an advance. |
| **Reimbursement batch** | A group of claims paid together in one currency and cycle. |
| **Reimbursement cycle** | The recurring cut-off and payment rhythm for reimbursement batches. |
| **Reversal** | A new accounting instruction that offsets a prior posting without deleting it. |
| **Segregation of duties** | The separation of prepare, approve, pay, and audit capabilities. |
| **Tax code** | An effective-dated rule identifying the tax rate, treatment, and evidence requirement. |
| **Tax invoice** | A receipt containing the supplier tax registration and tax amount needed for recovery. |
| **Tenant** | The isolated business customer whose records share an immutable `tenant_id`. |
| **Write-off** | An approved recognition that an advance or receivable will not be recovered. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create categories, effective-dated policies, receipt thresholds, mileage rates, per-diem rates,
      and approval thresholds.
- [ ] Create claims, lines, evidence, mileage logs, per-diem entitlements, and allocations.
- [ ] Implement policy validation, tax recovery, currency conversion, and allocation residual.
- [ ] Implement receipt validation, fingerprinting, and duplicate detection.
- [ ] Implement the approval route, decisions, delegation, and segregation of duties.
- [ ] Implement advances, settlement, recovery, and the optional payroll deduction request.
- [ ] Implement reimbursement batches, the ACP instruction, and settlement recording.
- [ ] Implement the corporate-card import, matching, personal classification, and dispute.
- [ ] Implement the account-purpose mapping and the GNL posting instruction.
- [ ] Implement the reports in §8, the controls in §9, and the configuration in §10.
- [ ] Implement the degraded modes in §7.7 and the stubs in §7.2 and §7.3.
- [ ] Recompute every worked example in §4, §5, and §7.8.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.
- [ ] Verify that every record carries `tenant_id`, every decimal is exact, and no binary floating
      point appears in any calculation.
- [ ] Verify that no EXP action creates, updates, or deletes a journal entry.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** Every EXP money, tax, rate, percentage, distance, and quantity value is
   stored in `NUMERIC`. The `money`, `real`, `double precision`, `float4`, and `float8` types are not
   used for a business numeric. JSON payloads carry decimals as strings.
2. **Exact decimals equivalent to Java `BigDecimal`.** Line amounts, tax, recovery, mileage, per-diem,
   allocation, advance settlement, and reimbursement totals use exact decimal arithmetic. Binary
   floating point is not used at any step, including intermediate calculations and report totals.
   Rounding uses half-up by default and HALF_EVEN only when the currency or configuration requires it.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, every natural unique key, every composite foreign key, and every
   tenant-scoped index. The representative unique keys are `(tenant_id, category_code)`,
   `(tenant_id, document_number)` for claims and advances, `(tenant_id, batch_number)`,
   `(tenant_id, card_account_id, external_reference)`, and `(tenant_id, claim_id, version)`.
4. **Immutability.** Submitted, posted, reimbursed, closed, written-off, and held records are immutable
   except for appended audit records. A correction creates a new version, a reversal, or a recovery
   receivable; no business record is overwritten.
5. **Dates and time.** Business dates are ISO 8601 Gregorian dates; timestamps carry the tenant
   offset. Expense dates, trip dates, receipt dates, effective dates, and due dates are calendar dates,
   not timestamps.
6. **Currency.** Claim, reimbursement, and functional currencies are recorded separately with the
   rates and rate dates used. A rate is always quoted as one unit of the source currency equals the
   stated units of the target currency, and inversion is recorded.
7. **Hashes and evidence.** Receipt content hashes, fingerprints, and evidence hashes use the
   configured digest method and are 64 hexadecimal characters. A hash is evidence of content, not a
   substitute for the content.
8. **Configuration and conformance checks.** A build is accepted when it passes the structural check,
   the contract scenarios in §7.8, the report reconciliation in §9.4, the exact-decimal checks, and the
   tenant-key checks. A build that posts a journal from EXP, or that stores a monetary value as a
   binary float, is not conformant regardless of other results.

