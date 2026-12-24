# ERP Shared Dictionary and Consistency Guide

**Version:** 2.2.0  
**Status:** Normative for specification authors; **not** an implementation dependency  
**Last updated:** 2026-12-09

> **How to use this document.** This is the project's canonical vocabulary and consistency guide.
> Module specifications **restate locally** every definition they need (Standard §3, SC-7). An
> implementation team building one module must not be required to read this file. Reviewers use it
> to confirm that independently written specifications agree on shared names, values, posting
> semantics, and events. Where a module deliberately differs, the difference is recorded as an open
> question in that module's specification and resolved here.

---

## 1. Canonical Conventions

### 1.1 Money

```json
{"amount": "1234.56", "currency": "USD"}
```

- `amount` is an exact decimal string. It is implemented as Java `BigDecimal` (or an equivalent
  arbitrary-precision decimal) and PostgreSQL `NUMERIC`; binary floating point is never used.
- Currency scale follows ISO 4217 minor units (USD 2, JPY 0, KWD 3) unless a statutory rule states
  otherwise. Each module restates the currencies/scales it uses.
- Arithmetic precision: at least 6 decimal places internally; final postings round to the target
  currency's minor units.
- Default rounding: half-up (ties away from zero). Statutory alternatives (for example, payroll tax
  rounding) are named in the owning module specification and are configuration.
- Amounts in different currencies are never added or compared without conversion. Comparisons use
  the ledger's functional currency.
- Debit/credit values are non-negative; exactly one of `debit` or `credit` is greater than zero per
  journal line.

### 1.2 Dates and Periods

- Calendar date: `YYYY-MM-DD`. Timestamp: ISO 8601 with UTC offset.
- `document_date`: the business date of the underlying document (invoice date, receipt date).
- `posting_date`: the accounting date used to select the period.
- `due_date`: the date payment is required.
- Periods are defined by a fiscal calendar per ledger; a period is `Future`, `Open`, `SoftClosed`,
  `Closed`, or `PermanentlyClosed`. Only `Open` accepts normal postings; `SoftClosed` accepts
  adjustments only from authorized roles; `Closed` and `PermanentlyClosed` accept none.
- Day-count and due-date conventions are stated explicitly by the module that calculates them.

### 1.3 Rates

- A rate is quoted as **1 unit of `from_currency` = `rate` units of `to_currency`**, with rate type
  and effective date.
- Rate types: `SPOT`, `BUYING`, `SELLING`, `AVERAGE`, `HISTORICAL`, `BUDGET`, `CONTRACT`.
- Rate precision: at least 12 significant digits. Inversion is rounded to 12 decimal places before
  use.
- Direct conversion rounds once, at the target currency minor units. Triangulation through the
  functional currency rounds only at the final step unless statute requires otherwise.
- Realized exchange differences are recognized by the transaction-owning module on settlement.
  Unrealized revaluation of open monetary items is owned by MultiCurrency. Translation of financial
  statements is owned by MultiCurrency. Each module restates only the part it performs.

### 1.4 Tenancy and Exact Decimals

- **Tenant model.** Shared PostgreSQL database and shared schemas with a row-level tenant
  discriminator. Every tenant-scoped record has an immutable `tenant_id` (UUID).
- **Tenant-leading keys.** `tenant_id` is the first column of every primary key
  (`(tenant_id, id)`), every natural unique key, every composite foreign key, and every
  tenant-scoped index. No cross-tenant reference is permitted.
- **Global reference data.** ISO currencies, ISO countries/subdivisions, and standard code lists
  may be global; tenant-specific rates, rules, overrides, and activations still carry `tenant_id`.
- **Exact decimals.** Monetary, rate, quantity, percentage, tax, and hours values are exact
  base-10 decimals: Java `BigDecimal` equivalent, PostgreSQL `NUMERIC(p,s)`, JSON decimal strings.
  No `float`, `double`, `real`, or `double precision` anywhere in the numeric path.
- Full rules: `_meta/implementation-profile.md`, restated locally in each module's Appendix D.

### 1.5 Identifiers and Document Numbers

- Every business object has an internal immutable `id` (UUID) and, where the business needs it, a
  human-readable `document_number` from a configured sequence.
- Business numbers are unique within the stated scope (usually legal entity + document type +
  fiscal year). They are never reused.
- External references (supplier invoice number, customer PO number) are stored as data, not used as
  the internal identity.
- Events and interfaces use the internal `id`; reports may show both.

### 1.6 Snapshots

A transaction snapshots the master data that later business decisions or audit evidence depend on.
The snapshot point and fields are stated by each module. Canonical snapshot points:

| Transaction | Snapshot at | Typical fields |
|---|---|---|
| Supplier/customer invoice | Capture | Legal name, tax registration, address, payment terms, tax rates, currency |
| Payment/receipt | Execution | Bank details, payee name, amount, currency, value date |
| Payroll run | Calculation | Employee identity, compensation, tax elections, bank details, statutory parameters |
| Asset capitalization | Capitalization | Cost, in-service date, useful life, method, salvage value |
| Period close | Close | Account balances, open-item counts, reconciliation evidence |

A snapshot is business evidence; later master-data changes do not rewrite it.

### 1.7 Canonical Status Vocabulary

Modules may add states but should reuse these names and meanings.

| Set | Values |
|---|---|
| Document | `Draft`, `Submitted`, `Approved`, `Posted`, `PartiallySettled`, `Settled`, `Reversed`, `Cancelled`, `Closed` |
| Open item | `Open`, `PartiallySettled`, `Settled`, `Disputed`, `WrittenOff`, `Closed` |
| Payment | `Proposed`, `Approved`, `SentToBank`, `Settled`, `PartiallySettled`, `Failed`, `Returned`, `Reversed`, `Cancelled` |
| Reconciliation | `NotStarted`, `InProgress`, `Reconciled`, `SignedOff`, `Reopened` |
| Post-dated cheque | `Registered`, `Held`, `Endorsed`, `Deposited`, `Cleared`, `Bounced`, `Replaced`, `Discounted`, `Cancelled`, `Returned` |
| Payroll run | `Draft`, `Calculated`, `Approved`, `Committed`, `Paid`, `Reversed`, `Closed` |
| Asset | `Planned`, `CIP`, `Active`, `Impaired`, `HeldForSale`, `Disposed`, `Retired` |
| Employee | `Active`, `OnLeave`, `Suspended`, `Terminated` |
| Period | `Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed` |

---

## 2. Shared Entity Catalog

The catalog defines canonical names and the minimum business fields. Each consuming module defines
a **local external entity view** with only the fields it uses, plus owner, freshness, and fallback.

All tenant-scoped entities in this catalog carry an implicit immutable `tenant_id` (UUID) as the
leading component of their keys. Global reference entities (for example ISO `Currency`) are marked
`GLOBAL` and have no `tenant_id`.

| Entity | Owner | Purpose | Canonical key fields |
|---|---|---|---|
| `LegalEntity` | Organization master | Legal reporting unit | `legal_entity_id`, `legal_name`, `registration_country`, `functional_currency`, `fiscal_calendar_id`, `parent_id`, `status` |
| `Ledger` | General Ledger | Accounting book | `ledger_id`, `legal_entity_id`, `ledger_type` (`PRIMARY`, `SECONDARY`, `TAX`, `STATUTORY`, `MANAGEMENT`), `functional_currency`, `chart_of_accounts_id`, `status` |
| `FiscalCalendar` | General Ledger | Period structure | `calendar_id`, `fiscal_year_variant`, `periods[]` |
| `AccountingPeriod` | General Ledger | Posting window | `period_id`, `ledger_id`, `fiscal_year`, `period_number`, `start_date`, `end_date`, `status`, `adjustment_allowed` |
| `Currency` | MultiCurrency | ISO currency | `code`, `name`, `minor_units`, `rounding_mode`, `active` |
| `ExchangeRate` | MultiCurrency | Conversion evidence | `rate_id`, `from_currency`, `to_currency`, `rate_type`, `effective_date`, `rate`, `source`, `status`, `approved_by` |
| `BusinessPartner` | Business partner master | Customer/supplier identity | `partner_id`, `partner_type`, `legal_name`, `display_name`, `tax_registrations[]`, `addresses[]`, `default_currency`, `payment_term_id`, `bank_account_ids[]`, `status` |
| `Customer` | Accounts Receivable (extension) | Credit and collection policy | `partner_id`, `credit_limit`, `credit_hold`, `dunning_profile_id`, `statement_cycle` |
| `Supplier` | Accounts Payable (extension) | Payment and tax policy | `partner_id`, `tax_reporting_profile`, `withholding_tax_profile`, `default_payment_method`, `post_dated_cheque_allowed` |
| `PaymentTerm` | Business partner master | Due-date and discount policy | `payment_term_id`, `name`, `due_date_basis`, `net_days`, `discount_days`, `discount_percent`, `installments[]`, `cutoff_day` |
| `TaxCode` | Tax configuration | Tax treatment | `tax_code_id`, `name`, `jurisdiction`, `tax_type`, `rate`, `recoverable_percent`, `reverse_charge`, `effective_from`, `effective_to` |
| `WithholdingTaxCode` | Tax configuration | Withholding treatment | `withholding_code_id`, `name`, `jurisdiction`, `basis`, `rate`, `threshold`, `certificate_required` |
| `Bank` | Cash and Bank | Financial institution | `bank_id`, `name`, `country`, `swift_bic`, `national_clearing_code` |
| `BankAccount` | Cash and Bank | Cash/bank account | `bank_account_id`, `bank_id`, `legal_entity_id`, `account_name`, `masked_number`, `iban`, `currency`, `account_type`, `gl_account_purpose`, `status`, `signatories[]` |
| `Dimension` | General Ledger | Analytical axis | `dimension_id`, `name`, `values[]`, `required_for_account_types[]` |
| `CostCenter` | General Ledger dimension | Responsibility center | `cost_center_id`, `name`, `legal_entity_id`, `parent_id`, `status` |
| `ProfitCenter` | General Ledger dimension | Profit responsibility | `profit_center_id`, `name`, `legal_entity_id`, `status` |
| `Project` | Project dimension | Project attribution | `project_id`, `name`, `legal_entity_id`, `status` |
| `DocumentSequence` | General Ledger / platform policy | Numbering | `sequence_id`, `document_type`, `scope`, `pattern`, `next_value`, `reset_policy` |
| `ApprovalPolicy` | Governance | Approval rules | `policy_id`, `object_type`, `threshold_min`, `threshold_max`, `steps[]`, `delegation_allowed`, `dual_control` |
| `ApprovalRequest` | Governance | Approval evidence | `request_id`, `object_ref`, `policy_id`, `status`, `steps[]`, `decisions[]` |
| `Attachment` | Document management | Evidence | `attachment_id`, `object_ref`, `file_name`, `content_type`, `size`, `hash`, `uploaded_by`, `uploaded_at`, `classification` |
| `AuditEvent` | Platform audit (business view) | Audit evidence | `audit_id`, `occurred_at`, `actor_id`, `actor_role`, `action`, `object_type`, `object_id`, `before_summary`, `after_summary`, `reason`, `source` |
| `JournalEntry` | General Ledger | Accounting consequence | See §4 |
| `JournalLine` | General Ledger | Debit/credit line | See §4 |
| `OpenItem` | ACP / ACR / PDC / PYR (each owns its own) | Settlement tracking | `open_item_id`, `owner_module`, `legal_entity_id`, `partner_id`, `document_type`, `document_id`, `document_number`, `currency`, `original_amount`, `settled_amount`, `outstanding_amount`, `due_date`, `status`, `control_account_purpose`, `dimensions`, `initial_rate`, `last_revaluation_rate` |
| `EmployeeView` | Human Resources | Workforce identity | `employee_id`, `legal_entity_id`, `display_name`, `hire_date`, `termination_date`, `status`, `job_id`, `position_id`, `department_id`, `pay_group_id`, `compensation[]`, `bank_account_ids[]` |
| `AssetView` | Fixed Assets | Capitalized item | `asset_id`, `legal_entity_id`, `description`, `asset_class_id`, `status`, `in_service_date`, `cost`, `currency`, `useful_life_months`, `depreciation_method` |
| `PostDatedChequeView` | PostDatedCheques | Cheque instrument | `cheque_id`, `direction`, `party_id`, `cheque_number`, `bank_id`, `amount`, `currency`, `cheque_date`, `status`, `maturity_date` |
| `PayrollRunView` | Payroll | Payroll batch | `payroll_run_id`, `legal_entity_id`, `pay_group_id`, `period_start`, `period_end`, `pay_date`, `status`, `totals` |

---

## 3. Master-Data Ownership Matrix

| Data | Owner | May be written by | Read/snapshotted by |
|---|---|---|---|
| Legal entities, ledgers, calendar, periods | GNL | GNL only | All modules |
| Chart of accounts, account purposes, dimensions | GNL | GNL only | All financial modules |
| Currency master, rates, rate types | MultiCurrency | MultiCurrency only | All modules |
| Business partner core identity | Partner master (external) | Partner master only | ACP, ACR, CSB, PDC, FAS, PYR |
| Customer credit/dunning extension | ACR | ACR only | CSB (view), GNL (reporting) |
| Supplier payment/tax extension | ACP | ACP only | CSB, PDC, PYR |
| Payment terms, tax codes | Shared configuration (external) | Configuration owner only | ACP, ACR, CSB, PYR, PDC |
| Bank accounts, bank master | CSB | CSB only | ACP, ACR, PYR, PDC, FAS |
| Employees, jobs, positions, org structure | HRS | HRS only | PYR, GNL (labor allocation), FAS (custodian), CSB (payee view) |
| Assets, depreciation policy | FAS | FAS only | GNL (postings), ACP (capitalization references) |
| PDC cheque register | PDC | PDC only | ACR, ACP, CSB, GNL (postings) |
| Payroll runs, payslips, pay elements | PYR | PYR only | GNL, CSB, HRS (view) |
| Supplier/customer invoices, receipts, payments | ACP / ACR | Owning module only | GNL, CSB, PDC, MCR (views) |
| Bank statements, reconciliations, cash counts | CSB | CSB only | GNL, ACP, ACR |
| Open items | Owning subledger | Owning module only | MCR (revaluation view), GNL (reconciliation) |

No module writes another module's owned data directly. Cross-module changes occur only through the
interfaces and events defined in each module's §7.

---

## 4. Canonical Journal Posting Contract

Each module that posts to the ledger restates this contract locally in §7.6, including only the
parts it emits, plus its own account purposes and posting templates.

### 4.1 Journal Entry

```json
{
  "tenant_id": "uuid",
  "journal_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-12-06",
  "document_date": "2026-12-01",
  "period_id": "uuid",
  "source_module": "ACP",
  "source_document_type": "SUPPLIER_INVOICE",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Supplier invoice SI-2026-00421",
  "transaction_currency": "EUR",
  "lines": [
    {
      "line_no": 1,
      "account_code": "610100",
      "account_purpose": "AP_EXPENSE",
      "debit": "1000.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "920.00",
      "exchange_rate": "1.0869565",
      "dimensions": {"cost_center": "CC-100", "project": "PRJ-7"},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Office supplies"
    }
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

### 4.2 Acceptance Rules

1. Debits equal credits in the ledger's functional currency, to the minor unit.
2. Every line carries an `account_purpose` mapped by configuration to a valid account in the
   ledger's chart.
3. `source_event_id` is unique per ledger. Replaying the same source event returns the original
   journal and posts nothing new.
4. The posting period must be `Open`, or `SoftClosed` with adjustment authority. Otherwise the
   journal is rejected.
5. A posted journal is immutable. Corrections are reversals or reclassification journals.
6. Reversal mirrors every line, references `reverses_journal_id`, and follows the configured
   reversal-date rule (same period, next open period, or specified date).
7. Transaction-currency amounts and rates are retained when the document is in a foreign currency.
   Functional amounts are derived and rounded once per line; any residual is assigned to the
   configured rounding line so the journal balances.
8. Dimension requirements are enforced per account (for example, cost center mandatory for expense
   accounts).
9. Control-account postings must equal the subledger movement for the same source event.
10. A journal rejected by the ledger leaves the originating document unposted; the module stores the
    error and allows correction and retry.
11. **Bank-leg ownership.** The module that owns the settlement posts the bank leg. ACP posts the bank
    leg of a non-PDC supplier payment; ACR posts the bank leg of a non-PDC customer receipt; PDC owns
    the bank leg of cheque clearing. When PDC is present, ACR/ACP post only the party and PDC clearing
    sides and never `BANK_MAIN` for the cheque. CSB posts only its own charges, interest, transfers, and
    return legs; it does not re-post a peer's bank leg.

### 4.3 Account Purpose Catalog

Modules map these purposes to actual accounts by configuration. Names are canonical.

| Domain | Purposes |
|---|---|
| General | `RETAINED_EARNINGS`, `CURRENT_YEAR_RESULT`, `SUSPENSE`, `ROUNDING`, `INTERCOMPANY_RECEIVABLE`, `INTERCOMPANY_PAYABLE`, `INTERCOMPANY_ELIMINATION` |
| Foreign exchange | `FX_GAIN_REALIZED`, `FX_LOSS_REALIZED`, `FX_GAIN_UNREALIZED`, `FX_LOSS_UNREALIZED`, `TRANSLATION_RESERVE` |
| ACP | `AP_TRADE`, `AP_ADVANCE`, `AP_GR_IR`, `AP_WITHHOLDING_PAYABLE`, `AP_DISCOUNT_RECEIVED`, `AP_WRITE_OFF`, `AP_RETURN`, `AP_PREPAYMENT`, `AP_EXPENSE`, `AP_INVENTORY`, `AP_INPUT_TAX`, `AP_ASSET_CLEARING` |
| ACR | `AR_TRADE`, `AR_UNAPPLIED_CASH`, `AR_ADVANCE`, `AR_WRITE_OFF`, `AR_BAD_DEBT_EXPENSE`, `AR_DISCOUNT_ALLOWED`, `AR_INTEREST_INCOME`, `AR_DEPOSIT`, `AR_REVENUE`, `AR_OUTPUT_TAX` |
| CSB | `BANK_MAIN`, `CASH_MAIN`, `PETTY_CASH`, `BANK_TRANSIT`, `BANK_CHARGES`, `BANK_INTEREST_INCOME`, `BANK_INTEREST_EXPENSE`, `BANK_UNRECONCILED` |
| FAS | `ASSET_COST`, `ACCUMULATED_DEPRECIATION`, `DEPRECIATION_EXPENSE`, `ASSET_DISPOSAL_GAIN`, `ASSET_DISPOSAL_LOSS`, `IMPAIRMENT_LOSS`, `ACCUMULATED_IMPAIRMENT`, `REVALUATION_SURPLUS`, `CIP` |
| PYR | `PAYROLL_EXPENSE`, `PAYROLL_EMPLOYER_EXPENSE`, `PAYROLL_PAYABLE`, `PAYROLL_TAX_PAYABLE`, `SOCIAL_INSURANCE_PAYABLE`, `BENEFIT_PAYABLE`, `GARNISHMENT_PAYABLE`, `EMPLOYEE_LOAN_RECEIVABLE`, `PAYROLL_CLEARING`, `PAYROLL_ACCRUAL` |
| PDC | `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`, `PDC_DISHONOURED`, `PDC_DISCOUNTING_LIABILITY`, `PDC_CHEQUE_IN_HAND`, `PDC_ENDORSEMENT_CLEARING`, `PDC_FEE_INCOME`, `PDC_LOCAL_RECEIVABLE`, `PDC_LOCAL_PAYABLE` |

### 4.4 Canonical Posting Patterns

Each module restates and specializes these. Account purposes appear in brackets.

| Business event | Debit | Credit | Amount basis |
|---|---|---|---|
| Supplier invoice posted | Expense/inventory [AP_EXPENSE/AP_INVENTORY], input tax [AP_INPUT_TAX] | Trade payable [AP_TRADE] | Net, tax, gross |
| Supplier payment settled | Trade payable [AP_TRADE] | Bank [BANK_MAIN] | Payment amount |
| Customer invoice posted | Trade receivable [AR_TRADE] | Revenue [AR_REVENUE], output tax [AR_OUTPUT_TAX] | Gross |
| Customer receipt applied | Bank/cash [BANK_MAIN/CASH_MAIN] | Trade receivable [AR_TRADE] | Applied amount |
| Received PDC cleared | Bank [BANK_MAIN] | PDC clearing [PDC_RECEIVED_CLEARING] | Cleared amount; PDC posts the bank leg, ACR posts Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE |
| Issued PDC cleared | PDC clearing [PDC_ISSUED_CLEARING] | Bank [BANK_MAIN] | Cleared amount; PDC posts the bank leg, ACP posts Dr AP_TRADE / Cr PDC_ISSUED_CLEARING at issuance |
| Depreciation run | Depreciation expense [DEPRECIATION_EXPENSE] | Accumulated depreciation [ACCUMULATED_DEPRECIATION] | Period depreciation |
| Payroll committed | Payroll expense [PAYROLL_EXPENSE] | Payables and deductions [PAYROLL_PAYABLE, PAYROLL_TAX_PAYABLE, ...] | Gross-to-net |

### 4.5 Rounding and Residuals

- Line functional amounts are rounded to the functional currency minor units.
- The sum of rounded lines may differ from the rounded document total; the difference is posted to
  `ROUNDING` or included in the largest line according to the module's stated policy.
- The journal must balance exactly in functional currency. No implicit rounding line is allowed
  unless the module names it.
- Tax amounts are calculated per tax line and rounded according to the tax rule; the module states
  whether tax is rounded per line or per document.

---

## 5. Canonical Event Catalog

Events are business facts in the past tense. Every event envelope carries `tenant_id`; payloads shown
are minimum content and each module restates the full local schema. Consumers must tolerate unknown optional fields and must be
idempotent by `event_id`. Ordering is per `key`. Events are versioned.

| Event | Producer | Primary consumers | Key payload | Ordering key |
|---|---|---|---|---|
| `evt.gnl.journal.posted` | GNL | Reporting, MCR, FAS | `journal_id`, `ledger_id`, `source_module`, `source_document_id`, `entry_type`, `posting_date`, `lines_summary` | `ledger_id` |
| `evt.gnl.journal.reversed` | GNL | Reporting, MCR | `journal_id`, `reversal_journal_id`, `reason` | `ledger_id` |
| `evt.gnl.period.status_changed` | GNL | All posters | `ledger_id`, `period_id`, `from_status`, `to_status`, `effective_at` | `ledger_id` |
| `evt.gnl.year.closed` | GNL | Reporting, MCR, FAS | `ledger_id`, `fiscal_year`, `retained_earnings_journal_id` | `ledger_id` |
| `evt.mcr.rate.published` | MCR | ACP, ACR, CSB, FAS, PYR, PDC, GNL | `rate_id`, `from_currency`, `to_currency`, `rate_type`, `effective_date`, `rate` | `from+to+type` |
| `evt.mcr.revaluation.completed` | MCR | GNL, ACP, ACR, CSB | `run_id`, `ledger_id`, `as_of_date`, `journal_ids[]`, `total_gain`, `total_loss` | `ledger_id` |
| `evt.mcr.translation.completed` | MCR | GNL, reporting | `run_id`, `ledger_id`, `target_currency`, `as_of_date` | `ledger_id` |
| `evt.acp.invoice.submitted` | ACP | Approval, GNL (view) | `invoice_id`, `supplier_id`, `gross_amount`, `submitted_by` | `legal_entity_id` |
| `evt.acp.invoice.approved` | ACP | ACP payment, GNL (view) | `invoice_id`, `approved_by`, `approved_at` | `legal_entity_id` |
| `evt.acp.invoice.posted` | ACP | GNL, MCR, CSB, PDC | `invoice_id`, `supplier_id`, `gross_amount`, `due_date`, `journal_id` | `legal_entity_id` |
| `evt.acp.invoice.reversed` | ACP | GNL, MCR, PDC | `invoice_id`, `reversal_journal_id`, `reason` | `legal_entity_id` |
| `evt.acp.credit_note.posted` | ACP | GNL, MCR | `credit_note_id`, `supplier_id`, `amount`, `journal_id` | `legal_entity_id` |
| `evt.acp.payment.proposed` | ACP | CSB, PDC | `payment_run_id`, `payment_ids[]`, `total_amount`, `value_date` | `legal_entity_id` |
| `evt.acp.payment.executed` | ACP | GNL, CSB, PDC, MCR | `payment_id`, `supplier_id`, `amount`, `bank_account_id`, `journal_id` | `legal_entity_id` |
| `evt.acp.payment.reversed` | ACP | GNL, CSB | `payment_id`, `reversal_journal_id`, `reason` | `legal_entity_id` |
| `evt.acp.invoice.settled` | ACP | GNL, MCR | `invoice_id`, `settled_amount`, `settlement_date`, `fx_difference` | `legal_entity_id` |
| `evt.acr.invoice.posted` | ACR | GNL, MCR, CSB, PDC | `invoice_id`, `customer_id`, `gross_amount`, `due_date`, `journal_id` | `legal_entity_id` |
| `evt.acr.invoice.reversed` | ACR | GNL, MCR, PDC | `invoice_id`, `reversal_journal_id`, `reason` | `legal_entity_id` |
| `evt.acr.credit_note.posted` | ACR | GNL, MCR | `credit_note_id`, `customer_id`, `amount`, `journal_id` | `legal_entity_id` |
| `evt.acr.receipt.posted` | ACR | GNL, CSB, MCR | `receipt_id`, `customer_id`, `amount`, `bank_account_id`, `journal_id` | `legal_entity_id` |
| `evt.acr.receipt.applied` | ACR | GNL, MCR | `receipt_id`, `invoice_ids[]`, `allocated_amount`, `unapplied_amount` | `legal_entity_id` |
| `evt.acr.receipt.reversed` | ACR | GNL, CSB | `receipt_id`, `reversal_journal_id`, `reason` | `legal_entity_id` |
| `evt.acr.invoice.written_off` | ACR | GNL | `invoice_id`, `amount`, `reason`, `journal_id` | `legal_entity_id` |
| `evt.acr.dunning.issued` | ACR | Collections | `dunning_id`, `customer_id`, `invoice_ids[]`, `level`, `issued_at` | `legal_entity_id` |
| `evt.csb.statement.imported` | CSB | Reconciliation | `statement_id`, `bank_account_id`, `period_start`, `period_end`, `line_count` | `bank_account_id` |
| `evt.csb.reconciliation.completed` | CSB | GNL, ACP, ACR | `reconciliation_id`, `bank_account_id`, `period_end`, `statement_balance`, `ledger_balance`, `difference` | `bank_account_id` |
| `evt.csb.payment.settled` | CSB | ACP, GNL | `bank_account_id`, `payment_reference`, `value_date`, `amount` | `bank_account_id` |
| `evt.csb.cash_count.posted` | CSB | GNL | `count_id`, `cash_account_id`, `counted_amount`, `variance`, `journal_id` | `legal_entity_id` |
| `evt.fas.asset.capitalized` | FAS | GNL, MCR | `asset_id`, `cost`, `in_service_date`, `journal_id` | `legal_entity_id` |
| `evt.fas.depreciation.posted` | FAS | GNL, MCR | `run_id`, `period_id`, `total_depreciation`, `journal_id` | `ledger_id` |
| `evt.fas.asset.disposed` | FAS | GNL, ACP, MCR | `asset_id`, `disposal_date`, `proceeds`, `gain_loss`, `journal_id` | `legal_entity_id` |
| `evt.fas.asset.transferred` | FAS | GNL | `asset_id`, `from_dimensions`, `to_dimensions`, `effective_date` | `legal_entity_id` |
| `evt.fas.asset.impaired` | FAS | GNL | `asset_id`, `impairment_amount`, `journal_id` | `legal_entity_id` |
| `evt.hrs.employee.hired` | HRS | PYR, GNL, CSB | `employee_id`, `legal_entity_id`, `hire_date`, `pay_group_id` | `legal_entity_id` |
| `evt.hrs.employee.changed` | HRS | PYR, GNL | `employee_id`, `change_type`, `effective_date`, `changed_fields[]` | `legal_entity_id` |
| `evt.hrs.employee.terminated` | HRS | PYR, GNL, CSB | `employee_id`, `termination_date`, `reason`, `final_pay_required` | `legal_entity_id` |
| `evt.hrs.leave.approved` | HRS | PYR | `employee_id`, `leave_type`, `start_date`, `end_date`, `paid` | `legal_entity_id` |
| `evt.hrs.compensation.changed` | HRS | PYR | `employee_id`, `effective_date`, `new_compensation` | `legal_entity_id` |
| `evt.pyr.run.calculated` | PYR | Approval, GNL (view) | `payroll_run_id`, `pay_group_id`, `period_start`, `period_end`, `gross_total`, `net_total` | `legal_entity_id` |
| `evt.pyr.run.approved` | PYR | GNL, CSB | `payroll_run_id`, `approved_by`, `approved_at` | `legal_entity_id` |
| `evt.pyr.run.committed` | PYR | GNL, CSB, MCR | `payroll_run_id`, `journal_id`, `pay_date`, `net_total` | `legal_entity_id` |
| `evt.pyr.run.paid` | PYR | GNL, CSB | `payroll_run_id`, `payment_date`, `payment_total` | `legal_entity_id` |
| `evt.pyr.run.reversed` | PYR | GNL, CSB | `payroll_run_id`, `reversal_journal_id`, `reason` | `legal_entity_id` |
| `evt.pyr.payslip.issued` | PYR | HRS, employee | `payslip_id`, `employee_id`, `payroll_run_id`, `net_amount` | `legal_entity_id` |
| `evt.pdc.cheque.registered` | PDC | ACR, ACP, GNL, CSB | `cheque_id`, `direction`, `party_id`, `amount`, `cheque_date`, `maturity_date` | `legal_entity_id` |
| `evt.pdc.cheque.endorsed` | PDC | ACP, ACR, GNL | `cheque_id`, `endorsed_to`, `effective_date` | `legal_entity_id` |
| `evt.pdc.cheque.deposited` | PDC | CSB, GNL | `cheque_id`, `bank_account_id`, `deposit_date`, `journal_id` | `legal_entity_id` |
| `evt.pdc.cheque.cleared` | PDC | ACR, ACP, CSB, GNL | `cheque_id`, `clearing_date`, `bank_reference` | `legal_entity_id` |
| `evt.pdc.cheque.bounced` | PDC | ACR, ACP, CSB, GNL | `cheque_id`, `bounce_date`, `reason`, `bank_charge` | `legal_entity_id` |
| `evt.pdc.cheque.replaced` | PDC | ACR, ACP, CSB | `old_cheque_id`, `new_cheque_id`, `reason` | `legal_entity_id` |
| `evt.pdc.cheque.cancelled` | PDC | ACR, ACP, GNL | `cheque_id`, `cancelled_at`, `reason` | `legal_entity_id` |
| `evt.pdc.cheque.discounted` | PDC | GNL, CSB | `cheque_id`, `bank_account_id`, `discount_amount`, `net_proceeds` | `legal_entity_id` |

Payload field names follow the entity names in §2. Modules may add fields; additions are
backward-compatible within a major version.

---

## 6. Canonical Interface Names

| Interface | Direction | Owner | Typical content |
|---|---|---|---|
| `EXT-<MOD>-GNL-01` | Module → GNL | GNL | Journal posting |
| `EXT-<MOD>-GNL-02` | Module ← GNL | Module (consumer) | Period/account validation or inquiry |
| `EXT-<MOD>-MCR-01` | Module → MCR | MCR | Exchange-rate lookup |
| `EXT-<MOD>-MCR-02` | Module → MCR | MCR | Open-item exposure for revaluation |
| `EXT-<MOD>-CSB-01` | Module → CSB | CSB | Payment/receipt execution or bank confirmation |
| `EXT-<MOD>-PDC-01` | Module → PDC | PDC | Cheque registration/lifecycle instruction |
| `EXT-<MOD>-ACR-01` | ACP/PDC → ACR | ACR | Customer open-item lookup or receipt linkage |
| `EXT-<MOD>-ACP-01` | ACR/PDC → ACP | ACP | Supplier open-item lookup or payment linkage |
| `EXT-<MOD>-FAS-01` | ACP → FAS | FAS | Asset capitalization candidate |
| `EXT-<MOD>-HRS-01` | PYR → HRS | HRS | Employee and compensation data |
| `EXT-<MOD>-PYR-01` | HRS/CSB → PYR | PYR | Payroll input or payment confirmation |

Each module's specification defines its actual interfaces with full local contracts. The catalog
only keeps identifiers consistent.

---

## 7. Default Dependency Classification

Each module states its own classification and may deviate with justification. "Required" means the
module's full production behavior needs the peer; development always uses the local stub.

| Module | Required peers | Optional peers (with degraded mode) |
|---|---|---|
| GNL | None | MCR (multi-currency), all subledgers (posting sources) |
| MCR | None | GNL (revaluation postings), ACP/ACR/CSB (open-item exposure), rate source (manual entry fallback) |
| ACP | GNL | MCR (manual rates/single currency), CSB (payment file/manual confirmation), PDC (disable PDC payments), FAS (manual capitalization), tax service (manual tax) |
| ACR | GNL | MCR (manual rates/single currency), CSB (deposit/manual confirmation), PDC (disable PDC receipts), tax service (manual tax) |
| CSB | GNL | MCR (single currency), ACP/ACR (manual settlement), PDC (manual cheque clearing), bank feeds (manual statement entry) |
| FAS | GNL | MCR (single currency), ACP (manual acquisition), HRS (manual custodian) |
| HRS | None | PYR (payroll interface), GNL (labor allocation), CSB (payee data) |
| PYR | GNL | HRS (manual employee import), CSB (payment file/manual confirmation), MCR (single currency), FAS (manual asset link) |
| PDC | GNL | ACR/ACP (standalone cheque register with external document references), CSB (manual clearing), MCR (single currency) |

---

## 8. Period-End Sequence and Reconciliation Expectations

### 8.1 Default Close Sequence

Each module defines its own close tasks and dependencies; this is the project-level default:

1. HRS: finalize time, leave, and compensation changes for the period.
2. PYR: calculate, approve, commit, and pay the payroll; reconcile liabilities.
3. ACP: cut off invoice capture, complete matching and approvals, run payment proposals, reconcile
   supplier statements and ACP control account.
4. ACR: cut off invoicing and receipts, complete application and dunning, reconcile ACR control
   account.
5. CSB: import final statements, reconcile all bank and cash accounts, investigate outstanding items.
6. FAS: complete capitalizations, transfers, disposals; run depreciation; reconcile asset registers.
7. PDC: reconcile cheque register and clearing accounts; deposit or clear maturing cheques.
8. MCR: revalue open monetary items and translate reporting balances.
9. GNL: post allocations, accruals, and adjustments; reconcile subledgers; close the period.
10. GNL: year-end close and retained-earnings roll-forward.

Dependencies are business dependencies. A module may close its own subledger after its upstream
dependencies are satisfied even if downstream modules are still open.

### 8.2 Reconciliation Expectations

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| ACP control account vs open supplier items | Period close and on demand | Zero, except documented rounding | Investigate, post adjustment, record evidence |
| ACR control account vs open customer items | Period close and on demand | Zero, except documented rounding | Investigate, post adjustment, record evidence |
| Bank ledger vs bank statement | Per statement cycle | Zero at sign-off; unresolved items aged | Carry reconciling items; escalate aging |
| Asset register vs GNL cost and accumulated depreciation | Period close | Zero | Correct via transfer/adjustment journal |
| PDC clearing vs cheques held/deposited | Period close and on demand | Zero | Investigate cheque status; correct register |
| Payroll liability vs payments and filings | Each payroll run | Zero | Hold or correct next run; investigate |
| FX revaluation adjustment vs MCR run | Each revaluation | Zero | Re-run or post correcting journal |
| Subledger journal count vs GNL source events | Period close | Zero | Replay missing events; investigate duplicates |

---

## 9. Business Error Classes

Each module defines `MOD-E-nnn` errors and classifies them with one of these classes. The class
determines the expected business recovery pattern, not a technical mechanism.

| Class | Meaning | Typical recovery |
|---|---|---|
| `VALIDATION` | Input is incomplete or violates a data rule | Correct input |
| `POLICY` | Business policy prohibits the action | Override with authority or change policy |
| `DUPLICATE` | A business document already exists | Open existing or correct reference |
| `PERIOD` | Accounting period does not accept the posting | Change date, reopen with authority, or post to adjustment period |
| `APPROVAL` | Required approval is missing or invalid | Obtain approval or correct segregation |
| `CREDIT` | Credit limit or exposure rule blocks the action | Release with authority, obtain security, or collect |
| `MATCH` | Document matching failed within tolerance | Resolve quantity/price variance or force with authority |
| `FUNDS` | Payment cannot be executed for insufficient funds | Fund account, change method, or reschedule |
| `RATE` | Required exchange rate is missing or stale | Publish rate or use approved fallback |
| `RECONCILIATION` | Balances do not reconcile | Investigate and adjust with evidence |
| `IMMUTABLE` | The record is posted/closed and cannot be changed | Reverse and re-enter |
| `DEPENDENCY` | A required peer interface is unavailable | Retry, queue, or use approved manual procedure |
| `COMPLIANCE` | Statutory or control rule blocks the action | Escalate to compliance authority |

---

## 10. Cross-Module Consistency Rules

1. **Same fact, same name.** If ACP calls it `gross_amount`, ACR does too. If GNL calls it
   `posting_date`, every poster does.
2. **Same purpose, same account purpose.** A module maps to the canonical account purpose; it does
   not invent a synonym.
3. **Same event, same canonical name.** Local payloads may be richer, but the event name and
   meaning are fixed.
4. **No double ownership.** Only one module posts a given business event to the ledger.
5. **No silent divergence.** A module that needs a different definition records an OQ and states the
   local definition explicitly.
6. **Snapshots are evidence.** A module never retroactively changes a snapshot because master data
   changed.
7. **Interfaces are versioned.** Adding optional fields is a minor version; changing meaning or
   required fields is a major version.
8. **Standalone first.** If a definition or contract cannot be understood from the module
   specification alone, the specification is defective regardless of this dictionary.

---

## 11. Governance

- Changes to this dictionary require a version increment and review by the project lead.
- Each module specification declares `shared_dictionary_version` in its front matter.
- Drift is detected by the consistency checks in `_meta/consistency-checks.md` and resolved either
  by correcting the module specification or by versioning this dictionary.
- This document is not shipped as a runtime dependency and must not be cited as the normative source
  of a module requirement.

---

## 12. Regulatory and Payroll Extension Modules

These modules extend the core domains without changing the canonical posting contract. Their
detailed briefs and sources are in `_meta/regulatory-briefs.md` and
`_meta/regulatory-source-pack.md`.

| Module | ID | Owns | Posts to GNL? |
|---|---|---|---|
| Payroll Scripting | PSC | Calculation scripts, versions, tests, approvals, execution results | No |
| Payroll Plugin | PPL | Plugin registry, manifests, compatibility, certification, activation | No |
| UAE Payroll Regulatory Compliance | UPR | WPS obligations/files, EOSB, GPSSA, ILOE, Emiratisation evidence | No; PYR posts |
| UAE E-Invoicing Compliance | UEI | PINT AE e-invoice register, ASP/FTA status, retention evidence | No |
| Saudi ZATCA | ZAT | Fatoora e-invoice register, UBL/QR/hash, clearance/reporting, CSID evidence | No |
| Saudi Regulatory Compliance | SRC | GOSI, WPS/Mudad, EOSB, Qiwa, Nitaqat evidence | No; PYR posts |
| GCC VAT | VAT | Jurisdiction rule packs, tax determinations, VAT returns, reconciliation | No; ACR/ACP post tax |
| GCC Employee Documents | GED | Employee/dependent document register, copies, expiry, renewals | No |
| Regulatory Internationalization | RIN | Variation points, effective-dated bindings, localization profiles, statutory layouts, authority profiles, local extensions, pack manifests, conformance | No |
| Regulatory Localization | RLN | Country-pack catalog, change intake, impact, legal and translation review, certification, release, deployment, monitoring, retirement | No |
| Qatar Payroll Regulatory Compliance | QPR | GRSIA, WPS, EOSB, Qatarisation, minimum wage, contract authentication, final settlement evidence | No; PYR posts |
| GCC Direct Tax | GDT | CIT, Zakat, WHT, TP, DMTT, tax provision, returns, assessments, payments | No; GNL posts |
| GCC Excise and Customs | GEC | Excise, customs declarations, tariff, valuation, duty, import-VAT handoff, drawback, landed cost | No; ACP/ACR/GNL/FAS post |
| Time and Attendance | TNA | Biometric devices/enrollment, punches, shifts/rosters, attendance, overtime, timesheets, payroll input | No; PYR posts |
| Master Data Management | MDM | Customer/supplier/item/contact/address/UoM/price-list headers, duplicate detection, merge, data quality | No |
| Sales and Order Management | SAL | Quotations, sales orders, pricing/discounts, delivery, returns, sales agreements | No; ACR posts |
| Procurement | PUR | Requisitions, RFQ, supplier quotations, purchase orders, receipts, returns, supplier scorecards | No; ACP posts |
| Inventory and Warehouse | INV | Items in stock, warehouses, stock moves, lots/serials, counts, valuation, replenishment | No; valuation handoff to GNL |
| Expense Management | EXP | Expense claims, receipts, policy limits, advances, reimbursement, card import | No; ACP posts |
| Customer Relationship Management | CRM | Leads, opportunities, pipeline, activities, campaigns, customer 360, conversion to SAL | No |
| Projects and Timesheets | PRJ | Projects, tasks, timesheets, budgets, billing, job costing, resources | No; ACR/GNL post |
| Helpdesk and Support | HLP | Tickets, queues, SLAs, escalation, knowledge, entitlement | No |
| Subscription and Recurring Billing | SUB | Plans, subscriptions, recurring invoices, usage, proration, renewals, revenue handoff | No; ACR/GNL post |
| Document Management | DOC | General documents, versions, metadata, retention, legal hold, e-signature evidence | No |

### 12.1 Canonical Entities

| Entity | Owner | Purpose |
|---|---|---|
| `PayrollScript` / `ScriptVersion` | PSC | Governed calculation rule and its effective-dated versions |
| `PayrollPlugin` / `PluginVersion` | PPL | Localization/extension pack and its installed version |
| `EmployeeDocument` / `DocumentVersion` | GED | Statutory employee or dependent document and its copies |
| `EInvoice` | UEI / ZAT | Structured electronic invoice or credit note |
| `TaxDetermination` / `TaxLine` | VAT | Country-specific VAT treatment and calculated tax |
| `VatReturn` | VAT | Periodic VAT return and its boxes |
| `StatutoryContribution` | UPR / SRC | WPS/EOSB/GPSSA/GOSI/ILOE contribution or entitlement |
| `ComplianceSnapshot` | UPR / SRC / GED | Point-in-time compliance evidence |
| `RegulatoryVariationPoint` / `VariationBinding` | RIN | Declared jurisdiction variation and its effective-dated content binding |
| `JurisdictionPackManifest` / `ConformanceRun` | RIN | Pack fit manifest and the evidence that a module and pack version conform |
| `CountryPack` / `RegulatoryChange` | RLN | Localization product unit and the regulatory change that drives it |
| `PackRelease` / `PackCertification` / `PackDeployment` | RLN | Released pack, its certification, and its tenant activation |
| `GrsiaContribution` / `WpsObligation` / `EosbEntitlement` | QPR | Qatar social-insurance, wage-protection, and end-of-service records |
| `TaxableIncomeComputation` / `ZakatBase` / `WhtTransaction` | GDT | Direct-tax computation, Zakat, and withholding records |
| `CustomsDeclaration` / `ExciseTransaction` / `DutyPayment` | GEC | Customs, excise, and duty records |
| `PunchEvent` / `AttendanceDay` / `Timesheet` | TNA | Biometric punch, attendance result, and approved time record |
| `Customer` / `Supplier` / `Item` / `Contact` | MDM | Golden-record party and item master data |
| `Quotation` / `SalesOrder` / `Delivery` | SAL | Sales demand, order, and fulfillment record |
| `PurchaseRequisition` / `PurchaseOrder` / `GoodsReceipt` | PUR | Procurement demand and order record |
| `StockMove` / `StockLedger` / `Warehouse` | INV | Stock movement, valuation, and location record |
| `ExpenseClaim` / `ExpenseLine` | EXP | Employee expense claim and its auditable lines |
| `Lead` / `Opportunity` / `SalesActivity` | CRM | Relationship pipeline and activity record |
| `Project` / `ProjectTask` / `ProjectTimesheet` | PRJ | Project, task, and approved time record |
| `Ticket` / `SlaClock` / `KnowledgeArticle` | HLP | Support request, service target, and knowledge record |
| `Subscription` / `BillingSchedule` / `UsageRecord` | SUB | Recurring plan, billing schedule, and usage record |
| `Document` / `DocumentVersion` / `RetentionHold` | DOC | General document, version, and retention evidence |

### 12.2 Event Naming

New modules use the same convention `evt.<module>.<object>.<action>`. Canonical prefixes:

`evt.ps.*`, `evt.ppl.*`, `evt.upr.*`, `evt.uei.*`, `evt.zat.*`, `evt.src.*`, `evt.vat.*`,
`evt.ged.*`, `evt.rin.*`, `evt.rln.*`, `evt.qpr.*`, `evt.gdt.*`, `evt.gec.*`, `evt.tna.*`,
`evt.mdm.*`, `evt.sal.*`, `evt.pur.*`, `evt.inv.*`, `evt.exp.*`, `evt.crm.*`, `evt.prj.*`,
`evt.hlp.*`, `evt.sub.*`, `evt.doc.*`.

Each module defines its own payloads, ordering keys, and idempotency keys locally. Events are
business facts (past tense) and never carry secrets, full document images, or unmasked identifiers.

### 12.3 Regulatory Rules

1. **Effective dating.** Every rate, threshold, deadline, document requirement, and filing rule has a
   jurisdiction, source, effective-from date, and review date. No regulatory constant is timeless.
2. **No uniformity assumption.** GCC VAT, payroll, residency, and document rules differ by country.
   Qatar and Kuwait have no VAT as of the 2026 baseline; this must be configuration, not a hard-coded
   assumption.
3. **No legal advice.** Specifications state business rules and evidence requirements; they do not
   provide legal or tax advice. Ambiguities become open questions for legal/tax review.
4. **No double posting.** UPR/SRC calculate payroll liabilities and files; PYR posts them. UEI/ZAT
   validate and transmit invoices; ACR/ACP post the underlying tax and receivable/payable. VAT
   determines tax; ACR/ACP post it. GED and PSC/PPL never post.
5. **Snapshot evidence.** Submitted files, clearance/reporting responses, certificates, and document
   copies are immutable evidence; later rule or master-data changes do not rewrite them.
6. **Privacy.** Employee documents, payroll data, and taxpayer credentials are restricted data.
   Specifications state business access rules, masking, retention, and audit, not technical
   encryption mechanisms.
7. **Framework and factory boundary.** RI18n owns the regulatory extensibility model (variation
   points, bindings, profiles, layouts, manifests, conformance). RL10n owns the localization
   lifecycle (country-pack catalog, change intake, impact, review, certification, release,
   deployment, monitoring, retirement). JUR owns geography and pack resolution. Domain modules own
   calculation, filing, and posting. No layer may absorb another's ownership.
8. **UAE/Qatar/Saudi scope.** QPR owns Qatar payroll compliance; GDT owns direct tax for the UAE,
   Qatar, and Saudi Arabia; GEC owns excise and customs for the same three states. TNA owns time and
   attendance with biometric capture. Oman, Bahrain, and Kuwait are deferred and must be added as
   country packs, not hard-coded branches.

## 12A. Configuration Stack

| Module | ID | Owns | Posts? |
|---|---|---|---|
| Regulatory Jurisdiction | JUR | Jurisdiction hierarchy/aliases, assignments, effective-dated rule-pack registry and resolution | No |
| Customization Scripting | CSL | Business-rule language, script registry, jurisdiction-scoped versions, execution | No |
| Flexible Depreciation | DEP | Depreciation method definitions/versions, conventions, schedules/calculation | No; FAS posts |

Canonical event prefixes: `evt.jur.*`, `evt.csl.*`, `evt.dep.*`.

Rules:

1. **Jurisdiction codes.** Use ISO 3166-1 alpha-2 for countries and ISO 3166-2 for subdivisions where
   available (for example `AE-AJ` for Ajman, `AE-DU` for Dubai); allow aliases such as `UAE_AJM` and
   custom free-zone codes. The canonical code and all aliases are defined locally.
2. **Resolution order.** Explicit assignment → most specific jurisdiction → parent inheritance →
   global fallback. Mandatory federal/country rules cannot be silently overridden by a child
   jurisdiction; an override requires justification, source, approval, and effective dates.
3. **Effective dating.** Rule packs, scripts, methods, and assignments are effective-dated; one active
   version per scope and date; historical results retain the version used.
4. **Scripting boundary.** Scripts have declared inputs/outputs and no external I/O, file, network,
   random, or clock side effects. Execution is deterministic and version-recorded.
5. **Depreciation boundary.** DEP defines and calculates methods; FAS owns the asset register,
   depreciation run, and postings. DEP does not write assets or post journals.
6. **No duplication of PSC.** PayrollScripting remains payroll-specific; CSL is the general
   customization language. Either may be used by the other only through a locally defined optional
   contract.

## 13. Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; no business behavior change. |
| 2.1.0 | 2026-12-09 | ERP Functional Specs project | Added MDM, SAL, PUR, INV, and EXP entities, event prefixes, and posting boundaries. |
| 2.2.0 | 2026-12-09 | ERP Functional Specs project | Added CRM, PRJ, HLP, SUB, and DOC entities, event prefixes, and posting boundaries. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial canonical dictionary and consistency guide. |
| 1.1.0 | 2026-12-08 | ERP Functional Specs project | Added RI18n/RL10n to the extension-module catalog, canonical entities, event prefixes, and the framework/factory boundary rule. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added tenancy, exact-decimal/BigDecimal, and PostgreSQL platform rules; module catalogs now include the regulatory/configuration stack. |
