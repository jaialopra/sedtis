---
module_id: ACP
module_name: Accounts Payable
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [MCR, CSB, PDC, FAS, ACR, TAX]
provides_to: [GNL, CSB, PDC, FAS, ACR, MCR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Accounts Payable — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial Accounts Payable specification; GNL error codes aligned to the ledger catalogue. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Accounts Payable (ACP) module. ACP owns the
supplier liability subledger: it records what the organisation owes its suppliers, controls whether and
when that liability may be paid, executes or instructs payment, settles the liability, and reconciles
the subledger to the general ledger. It is written so that an implementation team can build and accept
the module using only this document and the interface test doubles it defines.

The module serves four business purposes:

1. **Liability integrity** — every supplier liability is recorded once, at the correct amount, with
   evidence of what was ordered, received, and invoiced.
2. **Payment control** — payment happens only when matching, approval, tax, bank-detail, and
   period controls are satisfied, and only for valid liabilities.
3. **Settlement accuracy** — payments, credits, advances, discounts, withholding, and exchange
   differences are allocated so that the sum of open items always explains the control account.
4. **Auditability** — every change to a liability, bank detail, payment, or approval leaves immutable
   evidence, and statutory supplier reporting can be produced from that evidence.

### 1.2 Business Outcomes

- Supplier invoices and notes are captured completely and once; duplicates and near-duplicates are
  detected before approval or payment.
- Purchase-order, receipt, inspection, and service-entry evidence is matched to invoices with explicit,
  configurable tolerances; every exception has a recorded disposition and an accountable actor.
- Approval follows amount, responsibility, and segregation-of-duties policy, with evidence.
- Payment terms, installments, cut-off rules, and discount periods produce reproducible due dates and
  amounts that are unchanged by later master-data edits.
- Payment proposals pay the right liabilities on the right date through the right method, net of
  credits, advances, discounts, and withholding, without paying twice.
- Payments are traceable from proposal through approval, instruction, bank outcome, settlement,
  failure, return, stop, and reversal.
- The ACP control account reconciles to the open-item subledger at every period close, with documented
  rounding only.
- Withholding and input tax are calculated on stated bases, evidenced by certificates, and reported.
- Supplier statements, disputes, and blocks are managed so that valid liabilities are paid and invalid
  claims are not.
- Aging and cash forecasts are reliable enough to fund the payment run.

### 1.3 In Scope

- Supplier invoice capture, credit notes, debit notes, distributions, tax lines, withholding lines,
  attachments metadata, and document numbering.
- Invoice types and accounting treatment: expense, inventory, fixed-asset candidate, project, service,
  prepayment, intercompany, freight, customs, retainage, and recurring invoices.
- Purchase-order matching: two-way, three-way, four-way, and service-entry-sheet matching; partial
  receipts; over- and under-delivery; quantity, price, line-amount, percentage, and total tolerances;
  exception disposition; forced match with authority; GR/IR clearing.
- Approval policy, delegation, escalation, dual approval, invoice holds, and segregation of duties.
- Payment terms: net days, end-of-month, cut-off day, installments, discount periods, and non-working-day
  adjustment.
- Early-payment discount calculation, take-or-forgo decision, partial discount, lost discount, and
  accounting.
- Payment proposals and runs: selection, grouping, netting, offset, withholding, partial payment,
  priority, review, approval, locking, and duplicate-payment prevention.
- Payment methods: bank transfer, cheque, manual payment, post-dated cheque, intercompany/supplier
  netting, and offset against receivable balances.
- Payment lifecycle: scheduled, approved, sent, settled, failed, returned, stopped, reversed, cancelled.
- Settlement and allocation: full and partial settlement, one payment to many invoices, many payments
  to one invoice, on-account, prepayment, advance application, credit offset, overpayment, refund, and
  write-off.
- Withholding tax at invoice or at payment, certificates, liability, remittance, and reporting.
- Input tax, reverse charge, exemption, recoverable percentage, tax rounding, and tax-code snapshots.
- Supplier advances and prepayments, including approval, payment, application, and aging.
- Returns, debit notes, credit balances, and refunds receivable.
- GR/IR accrual, deferral, reversal, aging, and reconciliation.
- Supplier statement reconciliation, disputes, escalation, and resolution.
- Aging, cash forecasting, discount forecasting, and payment calendars.
- Supplier holds and blocks, release authority, and effect on proposals.
- Multi-currency invoices and payments, rate selection, realized exchange differences on full and
  partial settlement, and open-item exposure for revaluation by the currency function.
- PDC issuance requests and clearing effects; fixed-asset capitalization candidates.
- Statutory supplier reporting (parameterized, including United States 1099-style reporting), duplicate
  detection, bank-detail change control, audit trail, retention, and legal hold.
- The ACP side of the general ledger posting contract and the ACP subledger reconciliation.

### 1.4 Out of Scope

- General ledger chart of accounts, journal acceptance mechanics, period close, and financial
  statements. ACP emits journals; the ledger accepts them.
- Bank account master data, bank statement import, bank reconciliation, bank charges, bank interest, and
  transfers between bank accounts. These belong to the cash and bank function; ACP receives settlement
  confirmation.
- Post-dated cheque custody, deposit, clearing, dishonour, replacement, endorsement, and discounting.
  ACP requests an issued cheque and receives lifecycle notifications; the cheque register owns the
  instrument.
- Fixed-asset register, depreciation, and disposal. ACP only proposes a capitalization candidate.
- Customer invoicing, collections, and credit control remain outside ACP; ACP participates only through the
  defined same-partner netting contract.
- Payroll and expense claim processing; employee reimbursement is an optional extension not specified
  here.
- Purchase requisition, purchase order, goods receipt, and inspection document ownership. ACP reads
  procurement and receiving evidence through external entity views.
- Tax return preparation and statutory filing mechanics. ACP produces reportable data and certificates.
- Payment file formats, bank connectivity, and message protocols. ACP defines business content.
- Security implementation, authentication, encryption, and infrastructure.
- User-interface layout, navigation, screen design, and visual design.

### 1.5 Actors and Roles

| Role | Business responsibility |
|---|---|
| ACP Specialist | Captures invoices and notes, completes matching data, requests approvals, prepares payment proposals, and maintains supplier statement reconciliations within authority. |
| ACP Supervisor | Reviews captured documents, resolves or forces match exceptions within authority, releases invoice holds, approves write-offs within limit, and monitors aging and duplicates. |
| Procurement Buyer | Confirms purchase-order price, quantity, and delivery evidence, negotiates resolution of price and quantity variances, and authorizes return-to-supplier actions. |
| Receiving Clerk | Provides and confirms goods-receipt and inspection evidence used in matching. |
| Approver (Manager) | Approves invoices according to amount, cost-centre, and account responsibility within delegated authority. |
| Treasurer / Payment Approver | Approves payment proposals and payment runs, confirms funding and payment date, and authorizes emergency payments. |
| Tax Accountant | Maintains tax and withholding codes, validates tax treatment, monitors certificates and remittances, and signs off statutory supplier reporting. |
| Master Data Steward | Maintains supplier master data and processes supplier bank-detail changes under verification control. |
| Financial Controller | Owns period-end ACP close, control-account reconciliation sign-off, write-off policy, and retention decisions. |
| Internal Auditor | Examines approval evidence, changes, duplicate handling, and reconciliation records; may place records on legal hold. |
| Compliance Officer | Applies and releases compliance blocks, approves emergency exceptions, and owns statutory reporting sign-off with the Tax Accountant. |
| Cash and Bank Operator | Executes bank instructions, records settlement outcomes, and owns bank account master data and statement reconciliation. |
| PDC Administrator | Maintains the cheque register, custody, presentation, clearing, and dishonour records for issued cheques. |
| Supplier (external party) | Submits invoices and statements, responds to disputes, provides tax certificates and bank-detail evidence, and receives remittance advice. |

### 1.6 Definitions Used in This Specification

The following definitions are normative in this document. Conventions marked *(shared definition,
locally restated)* repeat the project-wide conventions inside this document so that it can be implemented
alone; where a local definition differs from a wider convention, the local definition governs.

**Money.** A monetary value is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts
are exact decimal strings; binary floating point is never used. The default scale is the ISO 4217 minor
unit for the currency (USD 2, JPY 0, KWD 3). Internal calculation precision is at least six decimal
places; final monetary results are rounded to the target currency's minor units. Default rounding is
half-up, ties away from zero. Amounts in different currencies are never added or compared without
conversion *(shared definition, locally restated)*.

**Dates and periods.** A date is `YYYY-MM-DD`; a timestamp is ISO 8601 with offset. `document_date` is
the business date of the document, `posting_date` the accounting date, and `due_date` the date payment
is required. A period is `Future`, `Open`, `SoftClosed`, `Closed`, or `PermanentlyClosed`; only `Open`
accepts normal postings and `SoftClosed` accepts adjustments from authorized roles *(shared definition,
locally restated)*.

**Rates.** A rate is quoted as **1 unit of `from_currency` = rate units of `to_currency`**, with a rate
type (`SPOT`, `BUYING`, `SELLING`, `AVERAGE`, `HISTORICAL`, `CONTRACT`) and an effective date. Inversion
is rounded to 12 decimal places before use; direct conversion rounds once, at the target minor units
*(shared definition, locally restated)*.

**Supplier invoice.** A supplier's claim for payment, with a header, one or more lines, distributions,
tax lines, and optional withholding lines.

**Credit note.** A supplier document that reduces a payable, typically for a return, overbilling, or
rebate. A credit note is a negative liability, not a negative invoice.

**Debit note.** An organisation-issued document that reduces the amount owed to a supplier when the
supplier has not issued a credit note. It is recorded in ACP and communicated to the supplier.

**Distribution.** The accounting allocation of an invoice line to an expense, inventory, asset,
prepayment, or project account, with dimensions.

**Open item.** The settlement-tracking record for a liability or credit. Every posted invoice, credit
note, debit note, prepayment, and advance creates one open item.

**Match.** The comparison of invoice values with purchase-order, receipt, inspection, or service-entry
values, evaluated against tolerances. Two-way compares invoice and purchase order; three-way adds
receipt quantity; four-way adds inspection or service acceptance.

**Tolerance.** A configured allowance for a variance, expressed as a percentage, an absolute amount, or
both, per legal entity and optionally per supplier, item, or document type.

**GR/IR.** Goods received not invoiced, and the converse invoiced not received. A credit balance in the
GR/IR clearing account represents received goods awaiting an invoice; a debit balance represents an
invoice awaiting receipt.

**Payment proposal.** A reviewed, selectable set of proposed payments and offsets produced from open
items for a payment date, legal entity, currency, and method.

**Payment.** The ACP record of a disbursement to a supplier. It owns the payment amount, method, bank
account reference, allocations, and status, and it causes the settlement journal.

**Settlement.** The application of value (payment, credit note, advance, prepayment, discount,
withholding, write-off) against an open item, reducing its outstanding amount.

**Prepayment.** A payment made before a supplier invoice exists, recorded as an asset and applied to
one or more later invoices.

**Supplier advance.** A payment made under an advance agreement, often against a purchase order, before
receipt or invoicing; economically similar to a prepayment but governed by advance approval and limits.

**Withholding tax.** Tax that the organisation is legally required to deduct from a supplier payment and
remit to a tax authority on the supplier's behalf.

**Input tax.** Tax charged by a supplier on a purchase, recoverable in whole or in part, depending on
the tax code and jurisdiction.

**Reverse charge.** A tax treatment in which the organisation accounts for both the input and output
side of tax on a purchase, typically for cross-border services; ACP records the input side and the
related payable to the tax authority as configured.

**Post-dated cheque (PDC).** A cheque issued with a future cheque date. ACP requests issuance; the
cheque register owns the instrument, custody, presentation, and clearing.

**Early-payment discount.** A reduction in the amount payable if settlement occurs by a discount date
defined in the payment terms.

**Supplier hold.** A document-level restriction that prevents approval or payment until released.

**Supplier block.** A supplier-level or supplier-site-level restriction that prevents new payments,
typically for compliance, quality, or statement-dispute reasons.

**Netting.** Offsetting a supplier payable against a receivable from the same business partner, or
against another payable, so that only the net amount is disbursed.

**Realized exchange difference.** The functional-currency difference between the rate at which a
foreign-currency liability was recognized and the rate at which it was settled.

**Aging.** The classification of open items by time past due as of a stated date, in configured
buckets.

**Statutory supplier reporting.** Jurisdiction-specific reporting of payments to suppliers, such as
United States Forms 1099-MISC and 1099-NEC, parameterized by jurisdiction, category, threshold, and
effective date.

**Legal hold.** A directive that suspends normal retention disposition for records relevant to an
investigation or legal matter.

**Retention period.** The minimum period for which a business record must be kept before disposition,
set by jurisdiction and record class.

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


ACP owns the records below. Each record is a logical business object, not a database table.
Identifiers are immutable. Documents that have reached `Posted` are immutable except through reversal.

#### 2.1.1 SupplierInvoice

```json
{
  "name": "SupplierInvoice",
  "kind": "aggregate_root",
  "description": "A supplier's claim for payment before settlement.",
  "identity": ["invoice_id"],
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "ACP document number from the invoice sequence, unique per legal entity and fiscal year."},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true, "immutable": true},
    {"name": "supplier_invoice_number", "type": "string(64)", "required": true, "immutable": true},
    {"name": "invoice_type", "type": "enum(STANDARD|PURCHASE_ORDER|SERVICE|RECURRING|PREPAYMENT|INTERCOMPANY|FREIGHT|CUSTOMS|RETAINAGE|EMPLOYEE_REIMBURSEMENT)", "required": true},
    {"name": "invoice_date", "type": "date", "required": true, "immutable": true},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "terms_date", "type": "date", "required": true,
     "description": "Date from which payment terms are calculated, derived from the configured terms-date basis."},
    {"name": "posting_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "exchange_rate", "type": "rate", "required": false,
     "description": "1 unit of invoice currency = exchange_rate units of ledger functional currency; snapshotted at posting."},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "payment_term_snapshot", "type": "ref(PaymentTermSnapshot)", "required": true},
    {"name": "match_required", "type": "enum(NONE|TWO_WAY|THREE_WAY|FOUR_WAY)", "required": true},
    {"name": "match_status", "type": "enum(NOT_REQUIRED|PENDING|MATCHED|EXCEPTION|FORCED)", "required": true},
    {"name": "approval_status", "type": "enum(NOT_REQUIRED|PENDING|APPROVED|REJECTED)", "required": true},
    {"name": "status", "type": "enum(Draft|PendingMatch|Submitted|Approved|Posted|PartiallySettled|Settled|Reversed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(InvoiceLine)", "required": true, "min_items": 1},
    {"name": "distributions", "type": "array(Distribution)", "required": true, "min_items": 1},
    {"name": "tax_lines", "type": "array(TaxLine)", "required": true},
    {"name": "withholding_lines", "type": "array(WithholdingLine)", "required": true},
    {"name": "duplicate_assessment", "type": "object", "required": false,
     "description": "{score: decimal(5,4), decision: enum(NONE|REVIEW|BLOCKED|CONFIRMED_UNIQUE|CONFIRMED_DUPLICATE), reviewed_by: uuid, reviewed_at: datetime}"},
    {"name": "supplier_snapshot", "type": "object", "required": true,
     "description": "Legal name, tax registration numbers, remit-to bank account reference, default currency, and tax reporting profile at capture."},
    {"name": "intercompany_counterparty_id", "type": "ref(LegalEntityView)", "required": false},
    {"name": "recurring_profile_id", "type": "uuid", "required": false},
    {"name": "evidence", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Each: attachment_id, file_name, content_hash, uploaded_by, uploaded_at, classification."},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reversal_journal_id", "type": "uuid", "required": false},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "posted_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "net_amount.amount = SUM(lines[*].net_amount.amount)",
    "tax_amount.amount = SUM(tax_lines[*].tax_amount.amount WHERE reverse_charge = false)",
    "gross_amount.currency = net_amount.currency = tax_amount.currency = currency",
    "status IN (Posted, PartiallySettled, Settled, Reversed) implies journal_id IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-001"
}
```

#### 2.1.2 InvoiceLine

```json
{
  "name": "InvoiceLine",
  "kind": "entity",
  "description": "A quantity-and-price line of a supplier invoice before accounting distribution.",
  "identity": ["invoice_line_id"],
  "fields": [
    {"name": "invoice_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(SupplierInvoice)", "required": true, "immutable": true},
    {"name": "line_no", "type": "int", "required": true, "immutable": true},
    {"name": "line_category", "type": "enum(EXPENSE|INVENTORY|FIXED_ASSET|PROJECT|SERVICE|PREPAYMENT|FREIGHT|CUSTOMS|RETAINAGE|DISCOUNT)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_of_measure", "type": "string(10)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "purchase_order_line_id", "type": "uuid", "required": false},
    {"name": "receipt_line_ids", "type": "array(uuid)", "required": false},
    {"name": "tax_code_id", "type": "ref(TaxCodeView)", "required": false},
    {"name": "tax_amount", "type": "money", "required": false},
    {"name": "cost_center_id", "type": "ref(DimensionView)", "required": false},
    {"name": "project_id", "type": "ref(DimensionView)", "required": false},
    {"name": "asset_candidate", "type": "bool", "required": true, "default": false},
    {"name": "retainage_percent", "type": "decimal(5,2)", "required": false}
  ],
  "invariants": [
    "net_amount.amount = ROUND_HALF_UP(quantity * unit_price.amount, MINOR_UNITS(net_amount.currency))",
    "line_category = FIXED_ASSET implies asset_candidate = true"
  ],
  "lifecycle": "Inherits ACP-SM-001 from SupplierInvoice"
}
```

#### 2.1.3 Distribution

```json
{
  "name": "Distribution",
  "kind": "entity",
  "description": "Accounting allocation of an invoice line to an account purpose, account, and dimensions.",
  "identity": ["distribution_id"],
  "fields": [
    {"name": "distribution_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_line_id", "type": "ref(InvoiceLine)", "required": true, "immutable": true},
    {"name": "account_purpose", "type": "string(40)", "required": true},
    {"name": "account_code", "type": "string(32)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "non_recoverable_tax_amount", "type": "money", "required": false,
     "description": "Portion of the distribution amount attributable to non-recoverable input tax."},
    {"name": "dimensions", "type": "object", "required": false,
     "description": "cost_center_id, profit_center_id, project_id, department_id, location_id as configured."},
    {"name": "sequence", "type": "int", "required": true}
  ],
  "invariants": [
    "SUM(distributions.amount for a line) = line.net_amount + SUM(non_recoverable_tax_amount for a line)"
  ],
  "lifecycle": "Created with the invoice; immutable after posting"
}
```

#### 2.1.4 TaxLine

```json
{
  "name": "TaxLine",
  "kind": "entity",
  "description": "A calculated input-tax amount with jurisdiction and recoverability.",
  "identity": ["tax_line_id"],
  "fields": [
    {"name": "tax_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(SupplierInvoice)", "required": true, "immutable": true},
    {"name": "invoice_line_id", "type": "ref(InvoiceLine)", "required": false},
    {"name": "tax_code_id", "type": "ref(TaxCodeView)", "required": true},
    {"name": "jurisdiction", "type": "string(20)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "taxable_base", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "recoverable_percent", "type": "decimal(5,2)", "required": true},
    {"name": "recoverable_amount", "type": "money", "required": true},
    {"name": "non_recoverable_amount", "type": "money", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "rounding_basis", "type": "enum(LINE|DOCUMENT)", "required": true},
    {"name": "tax_code_snapshot", "type": "object", "required": true,
     "description": "Code name, rate, recoverable percentage, reverse-charge flag, and effective dates at posting."}
  ],
  "invariants": [
    "tax_amount.amount = ROUND_HALF_UP(taxable_base.amount * rate / 100, MINOR_UNITS(tax_amount.currency))",
    "recoverable_amount.amount + non_recoverable_amount.amount = tax_amount.amount"
  ],
  "lifecycle": "Created with the invoice; immutable after posting"
}
```

#### 2.1.5 WithholdingLine

```json
{
  "name": "WithholdingLine",
  "kind": "entity",
  "description": "A withholding-tax deduction, its basis, threshold treatment, and certificate status.",
  "identity": ["withholding_line_id"],
  "fields": [
    {"name": "withholding_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(SupplierInvoice)", "required": false},
    {"name": "payment_id", "type": "ref(Payment)", "required": false},
    {"name": "withholding_code_id", "type": "ref(WithholdingTaxCodeView)", "required": true},
    {"name": "jurisdiction", "type": "string(20)", "required": true},
    {"name": "basis", "type": "enum(NET|GROSS|TAXABLE)", "required": true},
    {"name": "base_amount", "type": "money", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "threshold_applied", "type": "money", "required": false},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "timing", "type": "enum(AT_INVOICE|AT_PAYMENT)", "required": true},
    {"name": "certificate_id", "type": "uuid", "required": false},
    {"name": "remittance_status", "type": "enum(PENDING|REMITTED|CERTIFIED)", "required": true},
    {"name": "remittance_date", "type": "date", "required": false}
  ],
  "invariants": [
    "withholding_amount.amount >= 0",
    "timing = AT_INVOICE implies invoice_id IS NOT NULL",
    "timing = AT_PAYMENT implies payment_id IS NOT NULL"
  ],
  "lifecycle": "Created with the invoice or payment; remittance status advances independently"
}
```

#### 2.1.6 CreditNote

```json
{
  "name": "CreditNote",
  "kind": "aggregate_root",
  "description": "A supplier document that reduces a payable, applied to one or more open items.",
  "identity": ["credit_note_id"],
  "fields": [
    {"name": "credit_note_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true, "immutable": true},
    {"name": "supplier_credit_number", "type": "string(64)", "required": true},
    {"name": "original_invoice_id", "type": "ref(SupplierInvoice)", "required": false},
    {"name": "note_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "reason", "type": "enum(RETURN|OVERBILLING|REBATE|PRICE_CORRECTION|OTHER)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|PartiallyApplied|Applied|Reversed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(InvoiceLine)", "required": true, "min_items": 1},
    {"name": "tax_lines", "type": "array(TaxLine)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "status IN (Applied, PartiallyApplied) implies journal_id IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-001 shared with invoices and debit notes"
}
```

#### 2.1.7 DebitNote

```json
{
  "name": "DebitNote",
  "kind": "aggregate_root",
  "description": "An organisation-issued note that reduces the amount owed to a supplier when no credit note exists.",
  "identity": ["debit_note_id"],
  "fields": [
    {"name": "debit_note_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true, "immutable": true},
    {"name": "original_invoice_id", "type": "ref(SupplierInvoice)", "required": false},
    {"name": "note_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "reason", "type": "enum(RETURN|SHORTAGE|DAMAGE|PRICE_CORRECTION|PENALTY|OTHER)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|PartiallyApplied|Applied|Reversed|Cancelled)", "required": true},
    {"name": "supplier_acknowledged_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "status = Posted implies journal_id IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-001 shared with invoices and credit notes"
}
```

#### 2.1.8 SupplierOpenItem

```json
{
  "name": "SupplierOpenItem",
  "kind": "entity",
  "description": "Settlement-tracking record for a posted liability or credit.",
  "identity": ["open_item_id"],
  "fields": [
    {"name": "open_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "document_type", "type": "enum(INVOICE|CREDIT_NOTE|DEBIT_NOTE|PREPAYMENT|ADVANCE)", "required": true},
    {"name": "direction", "type": "enum(PAYABLE|CREDIT)", "required": true,
     "description": "PAYABLE for invoices, debit notes, prepayments, and advances; CREDIT for credit notes and unapplied credits."},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "document_number", "type": "string(32)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "original_amount", "type": "money", "required": true},
    {"name": "settled_amount", "type": "money", "required": true},
    {"name": "written_off_amount", "type": "money", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "discount_date", "type": "date", "required": false},
    {"name": "discount_amount_available", "type": "money", "required": false},
    {"name": "status", "type": "enum(Open|PartiallySettled|Settled|Disputed|WrittenOff|Closed)", "required": true},
    {"name": "control_account_purpose", "type": "string(40)", "required": true},
    {"name": "dimensions", "type": "object", "required": false},
    {"name": "initial_rate", "type": "rate", "required": false},
    {"name": "last_revaluation_rate", "type": "rate", "required": false},
    {"name": "dispute_flag", "type": "bool", "required": true, "default": false}
  ],
  "invariants": [
    "original_amount.amount = settled_amount.amount + written_off_amount.amount + outstanding_amount.amount",
    "outstanding_amount.amount >= 0",
    "status = Settled implies outstanding_amount.amount = 0",
    "status = WrittenOff implies outstanding_amount.amount = 0",
    "direction = CREDIT implies the item is presented as a reduction of the ACP control balance"
  ],
  "lifecycle": "ACP-SM-002"
}
```

#### 2.1.9 MatchResult

```json
{
  "name": "MatchResult",
  "kind": "entity",
  "description": "Evidence of a matching evaluation, line variances, tolerance outcome, and disposition.",
  "identity": ["match_id"],
  "fields": [
    {"name": "match_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(SupplierInvoice)", "required": true},
    {"name": "match_type", "type": "enum(TWO_WAY|THREE_WAY|FOUR_WAY)", "required": true},
    {"name": "evaluated_at", "type": "datetime", "required": true},
    {"name": "tolerance_profile_id", "type": "uuid", "required": true},
    {"name": "lines", "type": "array(object)", "required": true,
     "description": "Per line: purchase_order_line_id, ordered_qty, received_qty, accepted_qty, invoiced_qty, quantity_variance_pct, po_unit_price, invoice_unit_price, price_variance_pct, expected_net, invoice_net, amount_variance, quantity_result, price_result, amount_result."},
    {"name": "header_result", "type": "enum(PASS|FAIL)", "required": true},
    {"name": "exception_count", "type": "int", "required": true},
    {"name": "status", "type": "enum(MATCHED|EXCEPTION|FORCED|NOT_REQUIRED)", "required": true},
    {"name": "disposition", "type": "enum(NONE|RESOLVED|FORCED|RETURNED_TO_SUPPLIER|CANCELLED)", "required": true},
    {"name": "forced_by", "type": "uuid", "required": false},
    {"name": "forced_reason", "type": "string(500)", "required": false},
    {"name": "forced_authority_ref", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "status = FORCED implies forced_by IS NOT NULL AND forced_reason IS NOT NULL",
    "exception_count = COUNT(lines WHERE quantity_result = FAIL OR price_result = FAIL OR amount_result = FAIL)"
  ],
  "lifecycle": "Created per evaluation; retained as evidence"
}
```

#### 2.1.10 PaymentTermSnapshot

```json
{
  "name": "PaymentTermSnapshot",
  "kind": "entity",
  "description": "Immutable copy of payment-term rules used to schedule a document.",
  "identity": ["snapshot_id"],
  "fields": [
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_term_id", "type": "uuid", "required": true},
    {"name": "term_name", "type": "string(100)", "required": true},
    {"name": "due_date_basis", "type": "enum(INVOICE_DATE|RECEIPT_DATE|GOODS_RECEIPT_DATE|STATEMENT_DATE)", "required": true},
    {"name": "net_days", "type": "int", "required": true},
    {"name": "end_of_month", "type": "bool", "required": true},
    {"name": "cutoff_day", "type": "int", "required": false},
    {"name": "installments", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Each: sequence, percent (decimal(9,4)) or fixed_amount, days, months, discount_days, discount_percent."},
    {"name": "non_working_adjustment", "type": "enum(NONE|NEXT_BUSINESS_DAY|PREVIOUS_BUSINESS_DAY)", "required": true},
    {"name": "captured_at", "type": "datetime", "required": true},
    {"name": "source_version", "type": "string(20)", "required": true}
  ],
  "invariants": [
    "SUM(installments[*].percent) = 100.0000 when installment amounts are percentage-based",
    "cutoff_day IS NULL OR cutoff_day BETWEEN 1 AND 31"
  ],
  "lifecycle": "Created at capture; never changed"
}
```

#### 2.1.11 PaymentProposal

```json
{
  "name": "PaymentProposal",
  "kind": "aggregate_root",
  "description": "A reviewable set of proposed payments and offsets for a run.",
  "identity": ["proposal_id"],
  "fields": [
    {"name": "proposal_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "proposal_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "payment_date", "type": "date", "required": true},
    {"name": "pay_through_date", "type": "date", "required": true},
    {"name": "payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|MANUAL|PDC|NETTING|OFFSET_RECEIVABLE|MIXED)", "required": true},
    {"name": "strategy", "type": "enum(DUE_DATE|DISCOUNT_DATE|OLDEST_FIRST|MANUAL)", "required": true},
    {"name": "status", "type": "enum(Draft|UnderReview|Approved|Locked|Executing|Executed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(ProposalLine)", "required": true},
    {"name": "excluded_items", "type": "array(object)", "required": true,
     "description": "Each: open_item_id, supplier_id, reason_code, reason_text."},
    {"name": "totals", "type": "object", "required": true,
     "description": "gross_amount, discount_amount, withholding_amount, credits_applied, advances_applied, net_payment_amount, payment_count."},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "locked_at", "type": "datetime", "required": false},
    {"name": "executed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "totals.net_payment_amount.amount = SUM(lines[*].net_payment.amount)",
    "totals.payment_count = COUNT(lines[*].payment_id)",
    "status IN (Locked, Executing, Executed) implies approved_by IS NOT NULL AND locked_at IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-003"
}
```

#### 2.1.12 ProposalLine

```json
{
  "name": "ProposalLine",
  "kind": "entity",
  "description": "One proposed supplier payment with its deductions and offsets.",
  "identity": ["proposal_line_id"],
  "fields": [
    {"name": "proposal_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "proposal_id", "type": "ref(PaymentProposal)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "open_item_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "discount_taken", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "credits_applied", "type": "money", "required": true},
    {"name": "advances_applied", "type": "money", "required": true},
    {"name": "net_payment", "type": "money", "required": true},
    {"name": "payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|MANUAL|PDC|NETTING|OFFSET_RECEIVABLE)", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccountView)", "required": false},
    {"name": "payment_id", "type": "uuid", "required": false},
    {"name": "exclusion_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "net_payment.amount = gross_amount.amount - discount_taken.amount - withholding_amount.amount - credits_applied.amount - advances_applied.amount",
    "net_payment.amount >= 0"
  ],
  "lifecycle": "Created with the proposal; frozen when the proposal is locked"
}
```

#### 2.1.13 Payment

```json
{
  "name": "Payment",
  "kind": "aggregate_root",
  "description": "A supplier disbursement record owning amount, method, allocations, and lifecycle.",
  "identity": ["payment_id"],
  "fields": [
    {"name": "payment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "method", "type": "enum(BANK_TRANSFER|CHEQUE|MANUAL|PDC|NETTING|OFFSET_RECEIVABLE)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "payment_date", "type": "date", "required": true},
    {"name": "value_date", "type": "date", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccountView)", "required": false},
    {"name": "status", "type": "enum(Draft|Proposed|Approved|Scheduled|SentToBank|Settled|Failed|Returned|Stopped|Reversed|Cancelled)", "required": true},
    {"name": "proposal_id", "type": "ref(PaymentProposal)", "required": false},
    {"name": "allocations", "type": "array(PaymentAllocation)", "required": true},
    {"name": "unapplied_amount", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "discount_taken", "type": "money", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reversal_journal_id", "type": "uuid", "required": false},
    {"name": "pdc_request_id", "type": "uuid", "required": false},
    {"name": "netting_confirmation_id", "type": "uuid", "required": false},
    {"name": "failure_reason", "type": "string(200)", "required": false},
    {"name": "remittance", "type": "object", "required": false,
     "description": "advice_number, issued_at, recipient, delivery_method, and lines of invoice number, amount, discount, withholding, and net paid."}
  ],
  "invariants": [
    "amount.amount + discount_taken.amount + withholding_amount.amount = SUM(allocations[*].amount) + unapplied_amount.amount",
    "status IN (Settled, SentToBank) implies journal_id IS NOT NULL",
    "method = PDC implies pdc_request_id IS NOT NULL",
    "method IN (NETTING, OFFSET_RECEIVABLE) implies netting_confirmation_id IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-004"
}
```

#### 2.1.14 PaymentLine

```json
{
  "name": "PaymentLine",
  "kind": "entity",
  "description": "The settlement content of a payment against one open item, in transaction currency.",
  "identity": ["payment_line_id"],
  "fields": [
    {"name": "payment_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_id", "type": "ref(Payment)", "required": true},
    {"name": "open_item_id", "type": "ref(SupplierOpenItem)", "required": true},
    {"name": "settled_amount", "type": "money", "required": true,
     "description": "Gross settlement amount applied to the open item, including discount and withholding."},
    {"name": "discount_taken", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "functional_amount_at_initial_rate", "type": "money", "required": true},
    {"name": "functional_amount_at_settlement_rate", "type": "money", "required": true},
    {"name": "realized_fx_difference", "type": "money", "required": true}
  ],
  "invariants": [
    "settled_amount.amount <= open_item.outstanding_amount at allocation time",
    "realized_fx_difference.amount = functional_amount_at_initial_rate.amount - functional_amount_at_settlement_rate.amount"
  ],
  "lifecycle": "Created with the payment; reversed with it"
}
```

#### 2.1.15 PaymentAllocation

```json
{
  "name": "PaymentAllocation",
  "kind": "entity",
  "description": "A settlement action that applies value from a source to an open item.",
  "identity": ["allocation_id"],
  "fields": [
    {"name": "allocation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "open_item_id", "type": "ref(SupplierOpenItem)", "required": true},
    {"name": "source_type", "type": "enum(PAYMENT|CREDIT_NOTE|DEBIT_NOTE|PREPAYMENT|ADVANCE|WRITE_OFF|NETTING)", "required": true},
    {"name": "source_id", "type": "uuid", "required": true},
    {"name": "amount", "type": "money", "required": true,
     "description": "Gross settlement amount applied to the open item, including any discount and withholding; the cash portion is recorded on the payment or source."},
    {"name": "discount_taken", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true},
    {"name": "realized_fx_difference", "type": "money", "required": true},
    {"name": "allocated_at", "type": "datetime", "required": true},
    {"name": "reversed_at", "type": "datetime", "required": false},
    {"name": "reversal_reason", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "amount.amount > 0",
    "SUM(active allocations for an open item) <= open_item.original_amount"
  ],
  "lifecycle": "Created at settlement; reversed by a new allocation record, never edited"
}
```

#### 2.1.16 Prepayment

```json
{
  "name": "Prepayment",
  "kind": "aggregate_root",
  "description": "A payment made before an invoice, held as an asset and applied later.",
  "identity": ["prepayment_id"],
  "fields": [
    {"name": "prepayment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "prepayment_type", "type": "enum(PREPAYMENT|ADVANCE)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "purchase_order_id", "type": "uuid", "required": false},
    {"name": "approval_reference", "type": "string(64)", "required": false},
    {"name": "amount", "type": "money", "required": true},
    {"name": "paid_date", "type": "date", "required": false},
    {"name": "payment_id", "type": "uuid", "required": false},
    {"name": "applied_amount", "type": "money", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Paid|PartiallyApplied|Applied|Cancelled)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount = applied_amount.amount + outstanding_amount.amount",
    "status = Applied implies outstanding_amount.amount = 0",
    "prepayment_type = ADVANCE implies purchase_order_id IS NOT NULL OR approval_reference IS NOT NULL"
  ],
  "lifecycle": "Draft, Approved, Paid, PartiallyApplied, Applied, Cancelled"
}
```

#### 2.1.17 SupplierStatement

```json
{
  "name": "SupplierStatement",
  "kind": "aggregate_root",
  "description": "A supplier's statement of account and ACP's reconciliation to it.",
  "identity": ["statement_id"],
  "fields": [
    {"name": "statement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "statement_date", "type": "date", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "closing_balance_supplier", "type": "money", "required": true},
    {"name": "closing_balance_ap", "type": "money", "required": true},
    {"name": "difference", "type": "money", "required": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Reconciled|SignedOff|Reopened)", "required": true},
    {"name": "lines", "type": "array(StatementLine)", "required": true},
    {"name": "reconciled_by", "type": "uuid", "required": false},
    {"name": "signed_off_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "difference.amount = closing_balance_supplier.amount - closing_balance_ap.amount",
    "status = SignedOff implies difference.amount = 0 OR every difference line has an open dispute"
  ],
  "lifecycle": "ACP-SM-005"
}
```

#### 2.1.18 StatementLine

```json
{
  "name": "StatementLine",
  "kind": "entity",
  "description": "One supplier statement line and its match outcome against ACP records.",
  "identity": ["statement_line_id"],
  "fields": [
    {"name": "statement_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "statement_id", "type": "ref(SupplierStatement)", "required": true},
    {"name": "supplier_reference", "type": "string(64)", "required": false},
    {"name": "line_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "matched_document_id", "type": "uuid", "required": false},
    {"name": "match_status", "type": "enum(MATCHED|MISSING_IN_AP|MISSING_IN_STATEMENT|AMOUNT_DIFFERENCE|DUPLICATE)", "required": true},
    {"name": "dispute_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "match_status = MATCHED implies matched_document_id IS NOT NULL"
  ],
  "lifecycle": "Created with the statement; match status changes during reconciliation"
}
```

#### 2.1.19 Dispute

```json
{
  "name": "Dispute",
  "kind": "aggregate_root",
  "description": "A contested invoice, note, or statement line and its resolution.",
  "identity": ["dispute_id"],
  "fields": [
    {"name": "dispute_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "document_id", "type": "uuid", "required": false},
    {"name": "statement_line_id", "type": "uuid", "required": false},
    {"name": "reason_code", "type": "enum(PRICE|QUANTITY|QUALITY|DUPLICATE|TAX|DELIVERY|DOCUMENT|OTHER)", "required": true},
    {"name": "disputed_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|UnderReview|AwaitingSupplier|Accepted|Rejected|Resolved|Closed)", "required": true},
    {"name": "owner_id", "type": "uuid", "required": true},
    {"name": "opened_at", "type": "datetime", "required": true},
    {"name": "sla_due_date", "type": "date", "required": true},
    {"name": "resolution", "type": "enum(NONE|CREDIT_RECEIVED|INVOICE_CORRECTED|PAID|WRITTEN_OFF|REJECTED)", "required": true},
    {"name": "resolution_note", "type": "string(1000)", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "disputed_amount.amount > 0",
    "status = Closed implies resolution <> NONE"
  ],
  "lifecycle": "ACP-SM-006"
}
```

#### 2.1.20 InvoiceHold

```json
{
  "name": "InvoiceHold",
  "kind": "entity",
  "description": "A document-level restriction that blocks approval or payment until released.",
  "identity": ["hold_id"],
  "fields": [
    {"name": "hold_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "hold_type", "type": "enum(MATCH|APPROVAL|COMPLIANCE|DUPLICATE|BANK_DETAIL|MANUAL)", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "status", "type": "enum(Active|Released)", "required": true},
    {"name": "applied_by", "type": "uuid", "required": true},
    {"name": "applied_at", "type": "datetime", "required": true},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "release_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "status = Released implies released_by IS NOT NULL AND release_reason IS NOT NULL",
    "an invoice with an Active hold cannot be approved or selected for payment"
  ],
  "lifecycle": "Active, Released"
}
```

#### 2.1.21 SupplierBlock

```json
{
  "name": "SupplierBlock",
  "kind": "entity",
  "description": "A supplier-level or supplier-site-level payment or compliance block.",
  "identity": ["block_id"],
  "fields": [
    {"name": "block_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": false},
    {"name": "block_type", "type": "enum(PAYMENT|QUALITY|COMPLIANCE|STATEMENT_DISPUTE|TAX)", "required": true},
    {"name": "scope", "type": "enum(SUPPLIER|SUPPLIER_SITE)", "required": true},
    {"name": "status", "type": "enum(Active|Released)", "required": true},
    {"name": "authority_ref", "type": "string(64)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "reason", "type": "string(500)", "required": true}
  ],
  "invariants": [
    "status = Active implies effective_to IS NULL OR effective_to >= effective_from",
    "an active PAYMENT block excludes the supplier's items from payment proposals"
  ],
  "lifecycle": "Active, Released"
}
```

#### 2.1.22 GRIRItem

```json
{
  "name": "GRIRItem",
  "kind": "entity",
  "description": "A goods-received-not-invoiced or invoiced-not-received clearing item.",
  "identity": ["grir_id"],
  "fields": [
    {"name": "grir_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "ref(LegalEntityView)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "purchase_order_line_id", "type": "uuid", "required": true},
    {"name": "receipt_line_id", "type": "uuid", "required": false},
    {"name": "direction", "type": "enum(RECEIVED_NOT_INVOICED|INVOICED_NOT_RECEIVED)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "received_qty", "type": "decimal(18,6)", "required": true},
    {"name": "invoiced_qty", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "accrued_amount", "type": "money", "required": true},
    {"name": "cleared_amount", "type": "money", "required": true},
    {"name": "open_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|PartiallyCleared|Cleared)", "required": true},
    {"name": "accrual_journal_id", "type": "uuid", "required": false},
    {"name": "reversal_journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "accrued_amount.amount = cleared_amount.amount + open_amount.amount",
    "open_amount.amount >= 0",
    "direction = RECEIVED_NOT_INVOICED implies received_qty > invoiced_qty"
  ],
  "lifecycle": "Open, PartiallyCleared, Cleared"
}
```

#### 2.1.23 PDCRequest

```json
{
  "name": "PDCRequest",
  "kind": "entity",
  "description": "ACP's request to the cheque register to issue a post-dated cheque.",
  "identity": ["pdc_request_id"],
  "fields": [
    {"name": "pdc_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "payment_id", "type": "ref(Payment)", "required": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccountView)", "required": true},
    {"name": "status", "type": "enum(Draft|Requested|Registered|Cleared|Bounced|Cancelled|Rejected)", "required": true},
    {"name": "pdc_cheque_id", "type": "uuid", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false},
    {"name": "registered_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "maturity_date >= cheque_date",
    "status IN (Registered, Cleared, Bounced) implies pdc_cheque_id IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-007"
}
```

#### 2.1.24 AssetCapitalizationRequest

```json
{
  "name": "AssetCapitalizationRequest",
  "kind": "entity",
  "description": "An invoice line proposed for capitalization by the fixed-asset function.",
  "identity": ["capitalization_request_id"],
  "fields": [
    {"name": "capitalization_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_line_id", "type": "ref(InvoiceLine)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "cost", "type": "money", "required": true},
    {"name": "asset_class_id", "type": "uuid", "required": true},
    {"name": "in_service_date", "type": "date", "required": true},
    {"name": "useful_life_months", "type": "int", "required": false},
    {"name": "dimensions", "type": "object", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Accepted|Capitalized|Rejected)", "required": true},
    {"name": "fa_asset_id", "type": "uuid", "required": false},
    {"name": "rejection_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "cost.amount > 0",
    "status = Capitalized implies fa_asset_id IS NOT NULL"
  ],
  "lifecycle": "Draft, Submitted, Accepted, Capitalized, Rejected"
}
```

#### 2.1.25 BankDetailChangeRequest

```json
{
  "name": "BankDetailChangeRequest",
  "kind": "entity",
  "description": "A controlled change to a supplier's remittance bank details.",
  "identity": ["bank_change_request_id"],
  "fields": [
    {"name": "bank_change_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "ref(SupplierView)", "required": true},
    {"name": "current_bank_account_ref", "type": "string(64)", "required": false},
    {"name": "proposed_bank_name", "type": "string(200)", "required": true},
    {"name": "proposed_account_number", "type": "string(64)", "required": true},
    {"name": "proposed_iban", "type": "string(34)", "required": false},
    {"name": "proposed_swift_bic", "type": "string(11)", "required": false},
    {"name": "status", "type": "enum(Requested|Verified|Approved|Active|Rejected|Cancelled)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "verified_by", "type": "uuid", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "effective_from", "type": "date", "required": false},
    {"name": "cooling_off_end", "type": "date", "required": false},
    {"name": "evidence", "type": "array(object)", "required": true,
     "description": "Each: attachment_id, file_name, content_hash, uploaded_by, uploaded_at, classification."}
  ],
  "invariants": [
    "requested_by <> verified_by <> approved_by",
    "status = Active implies effective_from IS NOT NULL AND cooling_off_end IS NOT NULL"
  ],
  "lifecycle": "ACP-SM-008"
}
```

#### 2.1.26 ApprovalRecord

```json
{
  "name": "ApprovalRecord",
  "kind": "aggregate_root",
  "description": "ACP-owned evidence of the required approval steps and decisions for a document.",
  "identity": ["approval_id"],
  "fields": [
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type", "type": "enum(SUPPLIER_INVOICE|CREDIT_NOTE|DEBIT_NOTE)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "policy_version", "type": "string(20)", "required": true},
    {"name": "status", "type": "enum(Pending|Approved|Rejected|Cancelled)", "required": true},
    {"name": "steps", "type": "array(object)", "required": true,
     "description": "Each: sequence, required_role, actor_id, decision (Pending|Approved|Rejected|Delegated), decided_at, authority_limit, delegated_from."},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "completed_at", "type": "datetime", "required": false},
    {"name": "sod_check_passed", "type": "bool", "required": true}
  ],
  "invariants": [
    "status = Approved implies every step has decision = Approved",
    "status = Rejected implies at least one step has decision = Rejected",
    "sod_check_passed = true implies no actor appears in two required steps"
  ],
  "lifecycle": "Pending, Approved, Rejected, Cancelled"
}
```

### 2.2 External Entity Views

Each view below is a local, minimal definition of data owned outside ACP. ACP never writes these records.
Where a view is marked **Required**, absence blocks the stated capability and the local stub in §7.8
applies. Where it is **Optional**, the degraded mode in §7.7 applies.

#### 2.2.1 LegalEntityView (Required)

```json
{
  "name": "LegalEntityView",
  "owner": "Organisation master data (external to ACP)",
  "purpose": "Identify the reporting entity that owns the liability and its functional currency.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at document capture and posting; the document stores legal_entity_id and functional currency.",
  "fallback": "If unavailable, capture is blocked; existing documents remain readable."
}
```

#### 2.2.2 SupplierView (Required)

```json
{
  "name": "SupplierView",
  "owner": "Business partner master data (external to ACP)",
  "purpose": "Minimum supplier data required to capture, approve, pay, and report.",
  "fields": [
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "tax_registration_numbers", "type": "array(string(40))", "required": false},
    {"name": "country", "type": "string(2)", "required": true},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "payment_term_id", "type": "uuid", "required": false},
    {"name": "default_payment_method", "type": "enum(BANK_TRANSFER|CHEQUE|MANUAL|PDC)", "required": false},
    {"name": "bank_account_ids", "type": "array(uuid)", "required": false},
    {"name": "tax_reporting_profile", "type": "object", "required": false,
     "description": "Reportable category, tax identification number, backup-withholding flag, and reporting jurisdiction."},
    {"name": "withholding_profile", "type": "object", "required": false,
     "description": "Default withholding code, certificate reference, and reduced-rate flag."},
    {"name": "pdc_allowed", "type": "bool", "required": true, "default": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at capture and again at approval; the document snapshots legal name and tax registrations.",
  "fallback": "If unavailable, new capture is blocked; payment of already-approved invoices continues from the snapshot, except bank-detail verification which always requires a current read."
}
```

#### 2.2.3 PaymentTermView (Required)

```json
{
  "name": "PaymentTermView",
  "owner": "Shared payment-term configuration (external to ACP)",
  "purpose": "Rules used to schedule due dates, installments, and discounts.",
  "fields": [
    {"name": "payment_term_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(100)", "required": true},
    {"name": "due_date_basis", "type": "enum(INVOICE_DATE|RECEIPT_DATE|GOODS_RECEIPT_DATE|STATEMENT_DATE)", "required": true},
    {"name": "net_days", "type": "int", "required": true},
    {"name": "end_of_month", "type": "bool", "required": true},
    {"name": "cutoff_day", "type": "int", "required": false},
    {"name": "installments", "type": "array(object)", "required": true,
     "description": "sequence, percent or fixed_amount, days, months, discount_days, discount_percent."},
    {"name": "non_working_adjustment", "type": "enum(NONE|NEXT_BUSINESS_DAY|PREVIOUS_BUSINESS_DAY)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at capture; an immutable snapshot is stored on the document.",
  "fallback": "If unavailable, capture may use a manually selected term from a local list approved by the ACP Supervisor; the term is flagged as unverified."
}
```

#### 2.2.4 TaxCodeView (Required)

```json
{
  "name": "TaxCodeView",
  "owner": "Tax configuration (external to ACP)",
  "purpose": "Input-tax rate, recoverability, and treatment.",
  "fields": [
    {"name": "tax_code_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(100)", "required": true},
    {"name": "jurisdiction", "type": "string(20)", "required": true},
    {"name": "tax_type", "type": "enum(INPUT|REVERSE_CHARGE|EXEMPT|ZERO_RATED|OUT_OF_SCOPE)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "recoverable_percent", "type": "decimal(5,2)", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "rounding_basis", "type": "enum(LINE|DOCUMENT)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at capture and posting; the tax line stores a code snapshot.",
  "fallback": "If unavailable, the tax code may be entered manually with Tax Accountant validation before posting."
}
```

#### 2.2.5 WithholdingTaxCodeView (Required)

```json
{
  "name": "WithholdingTaxCodeView",
  "owner": "Tax configuration (external to ACP)",
  "purpose": "Withholding basis, rate, threshold, and certificate requirement.",
  "fields": [
    {"name": "withholding_code_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(100)", "required": true},
    {"name": "jurisdiction", "type": "string(20)", "required": true},
    {"name": "basis", "type": "enum(NET|GROSS|TAXABLE)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "threshold", "type": "decimal(18,2)", "required": false},
    {"name": "threshold_basis", "type": "enum(PER_INVOICE|CUMULATIVE_YTD)", "required": true},
    {"name": "excess_only_above_threshold", "type": "bool", "required": true},
    {"name": "timing", "type": "enum(AT_INVOICE|AT_PAYMENT)", "required": true},
    {"name": "certificate_required", "type": "bool", "required": true},
    {"name": "reduced_rate", "type": "decimal(9,6)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at invoice approval and payment; the withholding line stores the applied rate.",
  "fallback": "If unavailable, withholding may be computed from a locally maintained rate table approved by the Tax Accountant."
}
```

#### 2.2.6 LedgerPeriodView (Required)

```json
{
  "name": "LedgerPeriodView",
  "owner": "General ledger (external to ACP)",
  "purpose": "Functional currency, chart of accounts, and period status for posting.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read before every posting and before locking a payment proposal.",
  "fallback": "If unavailable, posting and proposal locking are blocked; captured documents are retained."
}
```

#### 2.2.7 CurrencyView (Required)

```json
{
  "name": "CurrencyView",
  "owner": "Currency configuration (external to ACP)",
  "purpose": "ISO currency scale and rounding mode.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read at document capture and at each rounding point.",
  "fallback": "ACP uses the ISO 4217 minor units and half-up rounding stated in §1.6."
}
```

#### 2.2.8 ExchangeRateView (Optional)

```json
{
  "name": "ExchangeRateView",
  "owner": "Currency and rate management (external to ACP)",
  "purpose": "Rate used to convert invoice and payment currencies to functional currency.",
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Published)", "required": true}
  ],
  "freshness": "Read at posting (invoice) and at settlement (payment); the applied rate is stored on the journal and payment line.",
  "fallback": "Manual rate entry with ACP Supervisor approval; the rate source is marked MANUAL."
}
```

#### 2.2.9 BankAccountView (Optional)

```json
{
  "name": "BankAccountView",
  "owner": "Cash and bank (external to ACP)",
  "purpose": "Bank account used for payment and the account purpose for the bank leg.",
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "account_name", "type": "string(200)", "required": true},
    {"name": "masked_number", "type": "string(32)", "required": true},
    {"name": "iban", "type": "string(34)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "account_type", "type": "enum(BANK|CASH)", "required": true},
    {"name": "gl_account_purpose", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Closed)", "required": true},
    {"name": "signatories", "type": "array(uuid)", "required": false}
  ],
  "freshness": "Read when a payment proposal is built and again before instruction.",
  "fallback": "ACP uses a locally maintained bank-account reference with the same fields, marked UNVERIFIED, and requires manual settlement confirmation."
}
```

#### 2.2.10 PurchaseOrderView (Required for purchase-order invoices)

```json
{
  "name": "PurchaseOrderView",
  "owner": "Procurement (external to ACP)",
  "purpose": "Ordered quantity, price, and terms used in matching.",
  "fields": [
    {"name": "purchase_order_id", "type": "uuid", "required": true},
    {"name": "purchase_order_number", "type": "string(32)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Open|Closed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true,
     "description": "purchase_order_line_id, line_no, item_description, ordered_qty, unit_price, unit_of_measure, tax_code_id, cost_center_id, project_id, received_qty, invoiced_qty."}
  ],
  "freshness": "Read at matching and re-read at approval; the match result stores the compared values.",
  "fallback": "PO invoices cannot be matched; they may be captured as non-PO with ACP Supervisor approval and a recorded reason."
}
```

#### 2.2.11 GoodsReceiptView (Required for three-way and four-way matching)

```json
{
  "name": "GoodsReceiptView",
  "owner": "Receiving and inspection (external to ACP)",
  "purpose": "Received and accepted quantity evidence for three-way and four-way matching.",
  "fields": [
    {"name": "receipt_id", "type": "uuid", "required": true},
    {"name": "purchase_order_line_id", "type": "uuid", "required": true},
    {"name": "receipt_date", "type": "date", "required": true},
    {"name": "received_qty", "type": "decimal(18,6)", "required": true},
    {"name": "accepted_qty", "type": "decimal(18,6)", "required": false},
    {"name": "rejected_qty", "type": "decimal(18,6)", "required": false},
    {"name": "inspection_status", "type": "enum(NOT_REQUIRED|PENDING|PASSED|FAILED|PARTIAL)", "required": false},
    {"name": "service_entry_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Posted|Reversed)", "required": true}
  ],
  "freshness": "Read at matching; the match result stores receipt quantities and dates.",
  "fallback": "Three-way and four-way matching are unavailable; two-way or non-PO capture with Supervisor approval applies."
}
```

#### 2.2.12 PDCChequeView (Optional)

```json
{
  "name": "PDCChequeView",
  "owner": "Post-dated cheque register (external to ACP)",
  "purpose": "Status of an issued cheque requested by ACP.",
  "fields": [
    {"name": "cheque_id", "type": "uuid", "required": true},
    {"name": "direction", "type": "enum(RECEIVED|ISSUED)", "required": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "cheque_number", "type": "string(20)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Registered|Held|Deposited|Cleared|Bounced|Replaced|Cancelled|Returned)", "required": true}
  ],
  "freshness": "Read on registration and on every lifecycle notification.",
  "fallback": "PDC payment method is disabled; existing requests remain visible and must be settled manually."
}
```

#### 2.2.13 CustomerOpenItemView (Optional)

```json
{
  "name": "CustomerOpenItemView",
  "owner": "Accounts receivable (external to ACP)",
  "purpose": "Receivable balances available for same-partner netting.",
  "fields": [
    {"name": "open_item_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Open|PartiallySettled|Disputed|Closed)", "required": true}
  ],
  "freshness": "Read when a netting proposal is built; the confirmation stores the applied amount.",
  "fallback": "Netting and offset-against-receivable payment methods are disabled."
}
```

#### 2.2.14 TaxCalculationView (Optional)

```json
{
  "name": "TaxCalculationView",
  "owner": "External tax calculation service (optional)",
  "purpose": "Tax amount, jurisdiction, and recoverability returned for an invoice line.",
  "fields": [
    {"name": "calculation_id", "type": "uuid", "required": true},
    {"name": "tax_code_id", "type": "uuid", "required": true},
    {"name": "jurisdiction", "type": "string(20)", "required": true},
    {"name": "taxable_base", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "recoverable_percent", "type": "decimal(5,2)", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "effective_rate", "type": "decimal(9,6)", "required": true}
  ],
  "freshness": "Requested per invoice at capture or recalculation; the result is snapshotted on the tax line.",
  "fallback": "Tax is calculated locally from TaxCodeView and entered manually where the code is absent."
}
```

#### 2.2.15 DocumentSequenceView (Required)

```json
{
  "name": "DocumentSequenceView",
  "owner": "Platform numbering policy (external to ACP)",
  "purpose": "Allocate the next business document number for ACP document types.",
  "fields": [
    {"name": "sequence_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(SUPPLIER_INVOICE|CREDIT_NOTE|DEBIT_NOTE|PAYMENT|PREPAYMENT|PROPOSAL|DISPUTE)", "required": true},
    {"name": "scope", "type": "string(100)", "required": true},
    {"name": "next_value", "type": "int", "required": true},
    {"name": "reset_policy", "type": "enum(NEVER|FISCAL_YEAR|CALENDAR_YEAR)", "required": true}
  ],
  "freshness": "Read at document creation; a number is never reused.",
  "fallback": "ACP allocates from a local sequence table with the same reset policy and records the sequence source."
}
```

#### 2.2.16 DimensionView (Required)

```json
{
  "name": "DimensionView",
  "owner": "General ledger dimension configuration (external to ACP)",
  "purpose": "Cost centre, profit centre, project, department, or location used on distributions and for approval responsibility.",
  "fields": [
    {"name": "dimension_id", "type": "uuid", "required": true},
    {"name": "dimension_type", "type": "enum(COST_CENTER|PROFIT_CENTER|PROJECT|DEPARTMENT|LOCATION)", "required": true},
    {"name": "code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(200)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "parent_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "required_for_account_types", "type": "array(string(40))", "required": false}
  ],
  "freshness": "Read at capture, account determination, approval, and posting; distributions store the dimension values.",
  "fallback": "A local dimension register with the same fields, marked LOCAL_DIMENSION."
}
```

### 2.3 Entity Relationships

```text
SupplierInvoice 1 --- n InvoiceLine 1 --- n Distribution
       | 1                    | 1
       | n                    +--- n TaxLine (per line or per invoice)
       +--- n WithholdingLine
       |
       +--- 1 PaymentTermSnapshot
       +--- 0..1 MatchResult
       +--- 0..1 ApprovalRecord
       +--- n InvoiceHold
       +--- 0..n AssetCapitalizationRequest (via InvoiceLine)
       |
       +--- 1 SupplierOpenItem (invoice side)
       +--- 1..n CreditNote / DebitNote (adjustments)
                    |
                    +--- 1 SupplierOpenItem (credit side)

PaymentProposal 1 --- n ProposalLine 1 --- 0..1 Payment
Payment 1 --- n PaymentLine 1 --- 1 SupplierOpenItem
Payment 1 --- n PaymentAllocation n --- 1 SupplierOpenItem
Payment 0..1 --- 1 PDCRequest
Payment 1 --- 0..1 remittance advice content (value object)
Prepayment 1 --- 0..1 Payment
Prepayment 1 --- n PaymentAllocation (applied to invoices)

Supplier 1 --- n SupplierOpenItem
Supplier 1 --- n SupplierStatement 1 --- n StatementLine 1 --- 0..1 Dispute
Supplier 1 --- n SupplierBlock
Supplier 1 --- n BankDetailChangeRequest

PurchaseOrderView 1 --- n GoodsReceiptView 1 --- n GRIRItem n --- 1 SupplierInvoice (matched)
```

Relationships are business relationships. A single invoice may be settled by many payments; a single
payment may settle many invoices. Every settlement is stored as a `PaymentAllocation`; the
`PaymentLine` is the payment-currency view of the same economic fact and must agree with its
allocations.

### 2.4 State Machines and Lifecycles

| ID | Lifecycle |
|---|---|
| ACP-SM-001 | Supplier invoice, credit note, and debit note |
| ACP-SM-002 | Supplier open item |
| ACP-SM-003 | Payment proposal |
| ACP-SM-004 | Payment |
| ACP-SM-005 | Supplier statement reconciliation |
| ACP-SM-006 | Dispute |
| ACP-SM-007 | PDC request |
| ACP-SM-008 | Supplier bank-detail change request |

Status vocabularies below are locally restated from the canonical project status set *(shared definition,
locally restated)*. ACP adds, among others, the document state `PendingMatch`, the payment states
`Scheduled` and `Stopped`, and the proposal states `UnderReview`, `Locked`, `Executing`, and `Executed`.

#### ACP-SM-001 SupplierInvoice, CreditNote, and DebitNote lifecycle

| State | Meaning |
|---|---|
| Draft | Captured, editable, not yet submitted. |
| PendingMatch | Submitted for matching; matching evidence incomplete or under review. |
| Submitted | Complete and awaiting approval. |
| Approved | Approved and ready to post. |
| Posted | Journal emitted and open item created. |
| PartiallySettled | Some value has been applied; a balance remains. |
| Settled | Fully settled by payments, credits, advances, discounts, withholding, or write-off. |
| Reversed | Reversed by an authorised correcting document; accounting reversed. |
| Cancelled | Abandoned before posting; no accounting effect. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit, matching not required | Required fields complete; distributions balance; evidence present; duplicate check resolved | Submitted | Approval request raised if required; duplicate assessment stored |
| Draft | Submit, matching required | Required fields complete; duplicate check resolved; purchase-order or receipt evidence linked | PendingMatch | Match evaluation scheduled; duplicate assessment stored |
| PendingMatch | Match completes | Tolerance profile evaluated; no open exception | Submitted | MatchResult stored; approval request raised; hold released or applied |
| Submitted | Approve | Approval policy satisfied; SoD satisfied; no active hold | Approved | Approval evidence stored; `evt.acp.invoice.approved` |
| Approved | Reject | Authorised approver rejects | Draft | Rejection reason stored; approval request closed |
| Approved | Post | Period open; accounts determined; tax valid; GNL accepts journal | Posted | Journal emitted; open item created; `evt.acp.invoice.posted` |
| Posted | Apply partial value | Allocation valid; 0 < amount < outstanding | PartiallySettled | Open item updated; settlement journal where applicable |
| Posted | Apply full value | Allocation valid; amount = outstanding | Settled | Open item updated; settlement journal; `evt.acp.invoice.settled` |
| Posted | Reverse | Period open; authority; reason; no settlement or settlement reversed first | Reversed | Reversal journal; open item closed; `evt.acp.invoice.reversed` |
| Draft, PendingMatch, Submitted, Approved | Cancel | Not posted; authority | Cancelled | Hold released; approval request cancelled; no accounting effect |
| Reversed | Reopen as new document | Authority | (new Draft) | New document references the reversed one; identifiers are never reused |

For credit and debit notes, the settlement states `PartiallySettled` and `Settled` are recorded as
`PartiallyApplied` and `Applied` on the note record; the transitions and guards are otherwise identical.

Terminal states: `Cancelled` and `Reversed`. A reversed document is superseded by a new document and is
never edited.

#### ACP-SM-002 SupplierOpenItem lifecycle

| State | Meaning |
|---|---|
| Open | No value applied; full amount outstanding. |
| PartiallySettled | Value applied; balance outstanding. |
| Settled | Outstanding amount is zero through settlement. |
| Disputed | A dispute prevents automatic payment; value may still be applied with authority. |
| WrittenOff | Outstanding balance removed by an authorised write-off. |
| Closed | No further settlement permitted; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Partial allocation | Allocation ≤ outstanding | PartiallySettled | settled_amount increases; outstanding decreases |
| Open, PartiallySettled | Full allocation | Allocation = outstanding | Settled | `evt.acp.invoice.settled`; item available for reconciliation only |
| Open, PartiallySettled | Dispute raised | Dispute amount ≤ outstanding | Disputed | Item excluded from proposals unless released |
| Disputed | Dispute resolved without settlement | Resolution recorded; no value applied | Open | Payment eligibility restored |
| Disputed | Dispute resolved with partial settlement | Resolution recorded; value applied | PartiallySettled | Payment eligibility restored for the remaining balance |
| Open, PartiallySettled, Disputed | Write-off | Authority and limit satisfied | WrittenOff | Written-off amount posted; item closed for settlement |
| Settled, WrittenOff | Close | Period closed and reconciled | Closed | Terminal |

Terminal state: `Closed`. `WrittenOff` is an end state for settlement but remains open for reporting until
closed.

#### ACP-SM-003 PaymentProposal lifecycle

| State | Meaning |
|---|---|
| Draft | Proposal calculated and editable. |
| UnderReview | Submitted for review; lines may still be excluded. |
| Approved | Approved by the payment approver. |
| Locked | Frozen; payments created; documents reserved. |
| Executing | Payments are being instructed. |
| Executed | All payments have left ACP; run closed for new lines. |
| Cancelled | Abandoned before execution; reservations released. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for review | At least one line; totals reconcile | UnderReview | Review evidence stored |
| UnderReview | Approve | Approver authority; SoD; funding confirmed | Approved | `approved_by` stored |
| Approved | Lock and create payments | Period open; no item already reserved by another locked run | Locked | Payments created in `Proposed`; open items reserved; `evt.acp.payment.proposed` |
| Locked | Execute | All payments approved and instructed or scheduled | Executing | Payment statuses advance; instruction sent |
| Executing | Complete | Every payment reached a terminal or in-flight state | Executed | Run totals frozen; exceptions reported |
| Draft, UnderReview, Approved | Cancel | Not locked | Cancelled | Reservations released; no accounting effect |

Terminal states: `Executed` and `Cancelled`.

#### ACP-SM-004 Payment lifecycle

| State | Meaning |
|---|---|
| Draft | Payment created but not proposed. |
| Proposed | Included in an approved proposal, awaiting payment approval. |
| Approved | Payment approved for instruction. |
| Scheduled | Value date confirmed and funds reserved; not yet sent. |
| SentToBank | Instruction sent to the bank, cheque registered, or PDC registered. |
| Settled | Bank confirms settlement or the instrument clears. |
| Failed | Bank rejects or cannot execute the instruction. |
| Returned | Funds returned after settlement. |
| Stopped | Payment stopped before settlement at the organisation's request. |
| Reversed | Accounting and settlement reversed. |
| Cancelled | Abandoned before instruction. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Propose | Included in a locked proposal | Proposed | `evt.acp.payment.proposed` |
| Proposed | Approve | Payment approver authority; SoD; supplier bank detail verified | Approved | Approval evidence stored |
| Approved | Schedule | Value date and bank account valid; period open | Scheduled | Funds reservation recorded |
| Scheduled | Send | Instruction accepted by the channel or instrument registered | SentToBank | Settlement journal emitted; `evt.acp.payment.executed` |
| SentToBank | Settle | Bank confirmation, cheque clearing, or PDC clearing | Settled | Open items settled; `evt.acp.payment.executed` if not already emitted |
| SentToBank | Fail | Bank rejection or validation failure | Failed | Journal reversed if posted; invoice reopened; `evt.acp.payment.failed` |
| SentToBank | Stop | Stop accepted before clearing | Stopped | Journal reversed if already posted; instrument cancelled; invoice reopened |
| Settled | Return | Return notification received | Returned | Settlement reversed; invoice reopened; bank charge handled by CSB |
| Failed, Returned, Stopped | Reverse | Authority; period open | Reversed | Reversal journal confirmed; `evt.acp.payment.reversed` |
| Draft, Proposed, Approved, Scheduled | Cancel | Not sent | Cancelled | Reservation released; no accounting effect |

Terminal states: `Settled`, `Reversed`, and `Cancelled`. A `Returned` payment is closed by reissue or
reversal; it is not left open indefinitely.

A payment that is `Settled` may carry an unapplied amount; the payment status remains `Settled` and the
unapplied balance is tracked on the payment and applied later.

#### ACP-SM-005 SupplierStatement reconciliation

| State | Meaning |
|---|---|
| NotStarted | Statement received or created; no work begun. |
| InProgress | Lines are being matched and differences investigated. |
| Reconciled | All lines matched or explained; difference is zero or fully disputed. |
| SignedOff | Reconciled and approved by the Financial Controller. |
| Reopened | Signed-off statement reopened because of a later difference. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| NotStarted | Start | Statement lines present | InProgress | Owner assigned |
| InProgress | Complete | Every line matched or linked to a dispute | Reconciled | Difference stored |
| Reconciled | Sign off | Difference zero or all differences disputed; SoD satisfied | SignedOff | Sign-off evidence |
| SignedOff | Reopen | Authority; reason | Reopened | Prior sign-off retained in history |

`SignedOff` is the normal end state; `Reopened` restarts reconciliation. No irreversible terminal state
applies while the record is within retention.

#### ACP-SM-006 Dispute lifecycle

| State | Meaning |
|---|---|
| Open | Dispute recorded; not yet triaged. |
| UnderReview | Assigned and being investigated. |
| AwaitingSupplier | Waiting for supplier evidence or credit note. |
| Accepted | Supplier claim accepted in whole or part; correction or payment to follow. |
| Rejected | Supplier claim rejected; normal payment resumes. |
| Resolved | Correction, credit, payment, or write-off completed. |
| Closed | Terminal; evidence retained. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Assign | Owner named | UnderReview | SLA clock starts |
| UnderReview | Request evidence | Supplier contact recorded | AwaitingSupplier | Follow-up date set |
| UnderReview, AwaitingSupplier | Accept | Authority | Accepted | Correcting document or payment planned |
| UnderReview, AwaitingSupplier | Reject | Reason recorded | Rejected | Invoice released for payment |
| Accepted, Rejected | Resolve | Resolution document posted | Resolved | Resolution linked |
| Resolved | Close | Evidence complete | Closed | Terminal |

Terminal state: `Closed`.

#### ACP-SM-007 PDCRequest lifecycle

| State | Meaning |
|---|---|
| Draft | Request prepared but not sent. |
| Requested | Sent to the cheque register. |
| Registered | Cheque registered and issued; ACP settlement journal posted. |
| Cleared | Cheque cleared; PDC clearing notification received. |
| Bounced | Cheque dishonoured; liability reopened. |
| Cancelled | Request cancelled before registration. |
| Rejected | Cheque register rejected the request; liability remains open. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Request | Supplier allows PDC; bank account valid; authority | Requested | Interface request sent |
| Requested | Register | PDC confirms registration with cheque ID | Registered | ACP posts Dr AP_TRADE / Cr PDC_ISSUED_CLEARING; payment `SentToBank` |
| Requested | Reject | PDC rejects | Rejected | Payment remains approved; invoice open; error recorded |
| Registered | Clear | PDC clearing notification | Cleared | Payment `Settled` |
| Registered | Bounce | PDC dishonour notification | Bounced | ACP reverses settlement and reopens invoice |
| Registered | Cancel | Cheque cancelled before clearing; authority | Cancelled | ACP posts reinstatement, reopens invoice, payment `Stopped` or `Cancelled` |
| Draft, Requested | Cancel | Not registered | Cancelled | Payment cancelled; no accounting effect |

Terminal states: `Cleared`, `Bounced`, `Cancelled`, and `Rejected`. A bounced request may be replaced by a
new request.

#### ACP-SM-008 BankDetailChangeRequest lifecycle

| State | Meaning |
|---|---|
| Requested | Change submitted with evidence. |
| Verified | Callback verification completed by a second actor. |
| Approved | Approved by the Master Data Steward's authority. |
| Active | New details effective; old details retired after the cooling-off period. |
| Rejected | Request refused; old details remain. |
| Cancelled | Request withdrawn before approval. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Verify | Independent callback evidence; different actor | Verified | Verification evidence stored |
| Verified | Approve | Authority; different actor; cooling-off configured | Approved | Effective date computed |
| Approved | Activate | Cooling-off elapsed or emergency dual authority | Active | Supplier bank reference updated; old reference retained inactive |
| Requested, Verified | Reject | Reason recorded | Rejected | No change |
| Requested, Verified | Cancel | Requester or authority | Cancelled | No change |

Terminal states: `Active`, `Rejected`, and `Cancelled`. A new change request is required to alter active
details.

### 2.5 Key Invariants

Invariants are checked at the stated point: **entry** (capture or approval), **posting**, **settlement**,
or **continuously** (every committed transaction).

1. **Balance sheet identity.** For every posted document, `gross = net + tax`, and the journal debits
   equal credits in functional currency to the minor unit. *(posting)*
2. **Line integrity.** `SUM(invoice lines net) = invoice net`, and the sum of supplier-charged tax lines
   equals invoice tax; reverse-charge tax lines are recorded for self-assessment and are not part of the
   supplier payable. *(entry and posting)*
3. **Distribution integrity.** For each line, the distributed amount equals the line net plus the
   non-recoverable tax it includes. *(entry and posting)*
4. **Document identity.** A supplier invoice number is unique for the supplier and fiscal year after
   normalisation; a confirmed duplicate is never posted twice. *(entry)*
5. **Settlement conservation.** For every open item,
   `original = settled + written_off + outstanding`. *(settlement and continuously)*
6. **Allocation conservation.** For every payment,
   `amount + discount_taken + withholding_amount = SUM(allocations) + unapplied`; the allocation amount is
   the gross settlement applied to open items, while `amount` is the cash disbursed. *(settlement)*
7. **Proposal conservation.** For every proposal line,
   `net_payment = gross − discount − withholding − credits − advances ≥ 0`. *(proposal)*
8. **Control-account equality.** At period close, the sum of payable open-item outstanding amounts minus
   the sum of credit open-item outstanding amounts equals the ACP control-account balance in the ledger;
   the only permitted difference is a documented rounding residual posted to the `ROUNDING` purpose.
   *(close)*
9. **Approval evidence.** Every approval records actor, role, timestamp, policy, and decision; the same
   actor cannot satisfy two steps where segregation is mandated. *(approval)*
10. **Snapshot stability.** Supplier identity, tax registrations, payment terms, tax rates, and bank
    reference used by a document do not change when master data changes. *(continuously)*
11. **Immutability.** A posted document, journal reference, or allocation is never edited; corrections
    are reversals or new documents. *(continuously)*
12. **Payment uniqueness.** A single open item cannot be fully paid twice; the sum of active allocations
    never exceeds the original amount. *(proposal and settlement)*
13. **Hold precedence.** An active invoice hold or supplier payment block always prevents payment
    selection, regardless of due date or discount opportunity. *(proposal)*
14. **FX symmetry.** For a settled item, the sum of realized differences plus the difference implied by
    the final unapplied balance equals the total functional-currency difference between initial
    recognition and settlement. *(settlement and close)*
15. **Currency integrity.** No document mixes currencies within its lines, tax, withholding, or
    allocations; cross-currency comparison uses the functional currency. *(continuously)*
16. **Bank-detail integrity.** No payment is instructed to a bank account that is not verified, active,
    and past its cooling-off date or covered by an emergency dual authorization. *(payment)*
17. **Event idempotency.** Replaying an event or interface request never creates a second business
    effect. *(continuously)*

---

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Priorities use
MoSCoW. A requirement marked **Must** is required for go-live.

### 3.1 Supplier Invoice and Note Capture

#### ACP-FR-001 — Capture a supplier invoice

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall record a supplier invoice with supplier, supplier invoice number,
  invoice date, receipt date, invoice type, currency, net amount, tax amount, gross amount, payment
  terms, one or more lines, and at least one supporting-evidence reference before the invoice can be
  submitted for matching or approval.
- **Preconditions:** The supplier is active; the legal entity is active; the intended posting period is not
  `PermanentlyClosed`. A `Closed` period allows capture but blocks posting until the date or period
  authority changes.
- **Trigger:** Receipt of a supplier invoice.
- **Inputs:** Invoice header, lines, payment-term selection, evidence metadata, optional purchase-order
  reference.
- **Outcome:** A `SupplierInvoice` exists in status `Draft` with a unique internal identifier, a
  document number from the configured sequence, and no journal entry.
- **Rules:** ACP-BR-001, ACP-BR-002, ACP-BR-003, ACP-BR-004
- **Interfaces:** EXT-ACP-SUP-01, EXT-ACP-TERM-01, EXT-ACP-GNL-02
- **Acceptance criteria:**
  1. Given an active supplier and an open period, when an invoice is captured with net 4,000.00 USD,
     tax 200.00 USD, and gross 4,200.00 USD, then a `Draft` invoice exists, the document number is
     unique, and no journal has been emitted.
  2. Given the same supplier, supplier invoice number, and fiscal year as an existing non-cancelled
     invoice, when capture is attempted, then the module rejects it with ACP-E-003 and preserves the
     existing invoice.
  3. Given net 4,000.00 and tax 200.00 but a stated gross of 4,215.00, when capture is attempted, then
     the module rejects it with ACP-E-004 because the 15.00 difference exceeds the 0.05 rounding
     tolerance.
  4. Given an inactive supplier, when capture is attempted, then the module rejects it with ACP-E-001.

#### ACP-FR-002 — Capture a supplier credit note

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall record a supplier credit note as a document with its own number,
  supplier, currency, reason, lines, tax, and optional reference to the invoice it corrects, and shall
  create a credit open item on posting rather than reducing the original invoice directly.
- **Preconditions:** The supplier is active; the original invoice, if referenced, belongs to the same
  supplier and currency.
- **Trigger:** Receipt of a supplier credit note or approval of a return to supplier.
- **Inputs:** Credit note header, lines, reason, original invoice reference, evidence.
- **Outcome:** A `CreditNote` exists; on posting, a credit `SupplierOpenItem` exists with a negative
  settlement capacity and a journal that debits the payable control.
- **Rules:** ACP-BR-003, ACP-BR-005, ACP-BR-035
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an original invoice of 1,050.00 USD outstanding, when a credit note of net 1,000.00 and tax
     50.00 is posted, then the credit open item is 1,050.00 USD and the supplier's net open balance is
     reduced by 1,050.00.
  2. Given a credit note in EUR for an invoice in USD, when capture is attempted against that invoice,
     then the module rejects the reference with ACP-E-017 while allowing the credit note to be saved
     without the reference.
  3. Given a credit note that exceeds the original invoice value, when posted, then the excess is held
     as an on-account credit and is available for offset against other invoices of the same supplier.

#### ACP-FR-003 — Capture a supplier debit note

- **Priority:** Should
- **Actors:** ACP Specialist, ACP Supervisor
- **Statement:** The module shall record an organisation-issued debit note that reduces the amount owed
  to a supplier, with reason, evidence, and supplier notification status, and shall post it only after
  approval.
- **Preconditions:** The supplier is active; a reason from the configured list is selected; evidence is
  attached; the original invoice, if any, belongs to the same supplier.
- **Trigger:** Return, shortage, damage, price correction, penalty, or supplier failure to issue a credit
  note.
- **Inputs:** Debit note header, lines, reason, original invoice reference, evidence.
- **Outcome:** A `DebitNote` exists in status `Draft`; on approval and posting, a debit open item exists
  and a journal reduces the payable.
- **Rules:** ACP-BR-003, ACP-BR-006
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an approved debit note of net 500.00 and tax 25.00 for a posted invoice, when posted, then
     the payable is reduced by 525.00 and the supplier notification status is `Pending`.
  2. Given a debit note without evidence, when approval is requested, then the module rejects it with
     ACP-E-005.
  3. Given a debit note posted and later disputed by the supplier, when the dispute is accepted, then a
     reversing debit note is required; the original is never edited.

#### ACP-FR-004 — Record distributions, tax lines, and withholding lines

- **Priority:** Must
- **Actors:** ACP Specialist, Tax Accountant
- **Statement:** The module shall require every invoice line to carry one or more distributions whose
  amounts equal the line net plus the non-recoverable tax included, and shall record tax lines and withholding lines
  with the base, rate, jurisdiction, and recoverability used.
- **Preconditions:** Tax codes and withholding codes are effective on the document date.
- **Trigger:** Invoice capture or correction before submission.
- **Inputs:** Line category, account purpose, account, dimensions, tax code, withholding code.
- **Outcome:** Distributions, tax lines, and withholding lines are stored; the invoice can pass
  arithmetic validation.
- **Rules:** ACP-BR-004, ACP-BR-040, ACP-CALC-008
- **Interfaces:** EXT-ACP-TERM-01, EXT-ACP-TAX-01
- **Acceptance criteria:**
  1. Given a line of net 10,000.00 with 5% input tax fully recoverable, when distributions are entered as
     one expense distribution of 10,000.00, then the invoice validates with tax 500.00 and gross
     10,500.00.
  2. Given the same line with 80% recoverability, when distributions are entered, then 400.00 is
     recoverable tax, 100.00 is added to the expense distribution, and the expense distribution is
     10,100.00.
  3. Given distributions totalling 9,900.00 for a 10,000.00 line, when submission is attempted, then the
     module rejects it with ACP-E-005 and identifies the unbalanced line.

#### ACP-FR-005 — Detect duplicate and near-duplicate invoices

- **Priority:** Must
- **Actors:** ACP Specialist, ACP Supervisor
- **Statement:** The module shall normalise supplier invoice numbers, test for an exact duplicate within
  the supplier and fiscal year, compute a similarity score against recent invoices, and block or route to
  review according to the configured thresholds before submission.
- **Preconditions:** Supplier and invoice number are present; duplicate configuration is effective.
- **Trigger:** Invoice capture, submission, and payment proposal selection.
- **Inputs:** Supplier, normalised invoice number, amount, date, currency, purchase-order reference,
  description, prior invoice history.
- **Outcome:** A duplicate assessment is stored; an exact duplicate is blocked; a score at or above the
  block threshold creates an `InvoiceHold` of type `DUPLICATE`; a score in the review band requires
  documented disposition.
- **Rules:** ACP-BR-002, ACP-BR-056, ACP-CALC-010, ACP-ALG-001
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an existing invoice "INV-0045" and a new invoice "INV45" for the same supplier and fiscal
     year, when capture is attempted, then both normalise to "INV45" and the module rejects with
     ACP-E-003.
  2. Given a new invoice with similarity score 0.95 and a block threshold of 0.90, when submitted, then
     the invoice is held with an active `DUPLICATE` hold and cannot be approved until reviewed.
  3. Given a recurring monthly rent invoice with identical supplier, amount, and description but a
     different invoice number and a 30-day interval, when scored, then the score is 0.63, below the
     0.75 review threshold, and no hold is applied.

### 3.2 Invoice Types and Account Determination

#### ACP-FR-006 — Determine accounts from line category and dimensions

- **Priority:** Must
- **Actors:** ACP Specialist, Financial Controller
- **Statement:** The module shall determine the debit account and dimensions for each invoice line from
  the configured precedence of line category, item or service type, purchase-order line, project, and
  legal entity, and shall record the determination basis on the distribution.
- **Preconditions:** The account-purpose mapping for the legal entity is effective; mandatory dimensions
  for the account are known.
- **Trigger:** Line entry, matching, or approval.
- **Inputs:** Line category, item category, purchase-order line, project, cost centre, account-purpose
  mapping.
- **Outcome:** Each distribution has an account purpose, account code, and complete dimensions; a missing
  mandatory dimension blocks submission.
- **Rules:** ACP-BR-007, ACP-BR-008, ACP-BR-004
- **Interfaces:** EXT-ACP-GNL-02
- **Acceptance criteria:**
  1. Given a line of category `INVENTORY` linked to a purchase-order line for a stocked item, when the
     invoice is validated, then the distribution uses the inventory account purpose rather than the
     default expense purpose.
  2. Given a line of category `PROJECT` with a project that requires a cost centre, when the cost centre
     is missing, then the module rejects submission with ACP-E-005.
  3. Given a recurring invoice profile with a fixed distribution set, when the profile is applied, then
     a `Draft` invoice is created with the profile's distributions and no posting occurs until normal
     approval and posting.

#### ACP-FR-007 — Identify intercompany supplier invoices

- **Priority:** Could
- **Actors:** ACP Specialist, Financial Controller
- **Statement:** The module shall identify a supplier invoice whose supplier is an affiliate legal
  entity, record the counterparty legal entity and intercompany reference, and mark its open item for
  intercompany reconciliation without changing the default ACP control-account treatment; where the legal
  entity configures a separate intercompany payable purpose, that mapping is recorded on the distribution.
- **Preconditions:** The supplier is linked to a legal entity in the organisation; intercompany
  configuration is enabled.
- **Trigger:** Invoice capture with an affiliate supplier.
- **Inputs:** Supplier, counterparty legal entity, intercompany agreement reference, invoice reference.
- **Outcome:** The invoice carries `intercompany_counterparty_id` and the open item is tagged for
  intercompany reporting.
- **Rules:** ACP-BR-009
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an affiliate supplier, when an invoice is captured, then the counterparty legal entity is
     mandatory and the open item is tagged `INTERCOMPANY`.
  2. Given an affiliate supplier with no counterparty legal entity, when submission is attempted, then
     the module rejects it with ACP-E-001.
  3. Given an intercompany invoice settled by netting, when the netting confirmation is received, then
     the open item is settled and the intercompany tag remains for reporting.

### 3.3 Matching and Exception Disposition

#### ACP-FR-008 — Perform two-way match

- **Priority:** Must
- **Actors:** ACP Specialist, Procurement Buyer
- **Statement:** The module shall match each purchase-order invoice line to its purchase-order line on
  unit price, ordered quantity, and line amount, and shall record a pass or an exception per check using
  the effective tolerance profile.
- **Preconditions:** The invoice references an open purchase order; the purchase-order line belongs to
  the same supplier and currency; the tolerance profile is effective.
- **Trigger:** Invoice submission or manual re-match.
- **Inputs:** Invoice lines, purchase-order lines, tolerance profile.
- **Outcome:** A `MatchResult` with `match_type = TWO_WAY` and line-level results; the invoice moves to
  `Submitted` only when no exception remains.
- **Rules:** ACP-BR-010, ACP-BR-011, ACP-CALC-004, ACP-ALG-002
- **Interfaces:** EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given a PO line of 100 units at 10.00 and an invoice line of 100 units at 10.10 with a price
     tolerance of 2%, when matched, then the price variance is 1.00% and the line passes.
  2. Given the same PO line and an invoice at 10.30, when matched, then the price variance is 3.00%, the
     line fails, and the invoice enters `PendingMatch` with ACP-E-008.
  3. Given an invoice line with no purchase-order reference on a PO-required invoice, when matched, then
     the module rejects it with ACP-E-009.

#### ACP-FR-009 — Perform three-way match

- **Priority:** Must
- **Actors:** ACP Specialist, Receiving Clerk
- **Statement:** The module shall compare invoiced quantity with the cumulative accepted receipt
  quantity for the purchase-order line, in addition to the two-way checks, and shall not count receipts
  that are reversed or rejected.
- **Preconditions:** Receipt evidence exists for the purchase-order line; receipt quantities are not
  reversed.
- **Trigger:** Invoice submission or receipt update before approval.
- **Inputs:** Invoice quantity, cumulative receipt quantity, receipt date, inspection status where
  applicable.
- **Outcome:** A `MatchResult` with `match_type = THREE_WAY`; quantity variances beyond tolerance become
  exceptions.
- **Rules:** ACP-BR-010, ACP-BR-011, ACP-CALC-004
- **Interfaces:** EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given a receipt of 98 units and an invoice for 98 units with a quantity tolerance of 2%, when
     matched, then the quantity variance is 0.00% and the line passes.
  2. Given a receipt of 98 units and an invoice for 100 units with a 2% tolerance, when matched, then
     the quantity variance is 2.0408%, the line fails, and the module raises ACP-E-008.
  3. Given two receipts of 60 and 38 units and an invoice for 98 units, when matched, then the
     cumulative receipt of 98 units is used and the line passes.

#### ACP-FR-010 — Perform four-way and service-entry match

- **Priority:** Should
- **Actors:** ACP Specialist, Receiving Clerk, Procurement Buyer
- **Statement:** The module shall compare invoiced quantity with inspection-accepted quantity or with
  approved service-entry quantity for goods and services that require acceptance, and shall treat
  rejected or unaccepted quantity as an exception.
- **Preconditions:** Inspection or service-entry evidence exists; the item or service is configured for
  four-way matching.
- **Trigger:** Invoice submission after inspection or service acceptance.
- **Inputs:** Invoice quantity, accepted quantity, rejected quantity, service-entry approved quantity.
- **Outcome:** A `MatchResult` with `match_type = FOUR_WAY`; accepted quantity is the matching basis.
- **Rules:** ACP-BR-010, ACP-BR-011, ACP-CALC-004
- **Interfaces:** EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given 98 units received and 96 units accepted by inspection, when an invoice for 96 units is
     matched, then the line passes.
  2. Given 98 units received, 96 accepted, and an invoice for 98 units, when matched, then the 2-unit
     difference fails the quantity check and requires disposition.
  3. Given an approved service entry for 40 hours and an invoice for 40 hours, when matched, then the
     service line passes with zero variance.

#### ACP-FR-011 — Evaluate match tolerances

- **Priority:** Must
- **Actors:** ACP Specialist, ACP Supervisor, Financial Controller
- **Statement:** The module shall evaluate quantity, price, line-amount, and invoice-total tolerances
  independently and shall pass a check only when the variance is within the configured percentage or the
  configured absolute amount, according to the stated combination rule.
- **Preconditions:** A tolerance profile is effective for the legal entity, supplier, item, and document
  type; the match basis is known.
- **Trigger:** Match evaluation.
- **Inputs:** Variances, tolerance percentages, absolute tolerance amounts, combination mode.
- **Outcome:** Per-check results and an overall match result; any failed check creates an exception.
- **Rules:** ACP-BR-011, ACP-CALC-004
- **Interfaces:** EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given a PO line of 98 units at 10.00 (expected 980.00), an invoice of 98 units at 10.20
     (999.60), a price tolerance of 2%, and a line-amount tolerance of the greater of 5.00 or 1% of
     expected, when evaluated, then the price variance of 2.00% passes, but the amount variance of 19.60
     fails because the tolerance is 9.80.
  2. Given the same PO line and an invoice of 98 units at 10.10 (989.80), when evaluated, then the
     amount variance is 9.80, equal to the tolerance, and the check passes.
  3. Given a total tolerance of 1% or 10.00 and an invoice total exceeding the expected total by 11.00
     on an expected total of 1,000.00, when evaluated, then the total check fails because 11.00 exceeds
     the greater of 10.00 and 10.00.

#### ACP-FR-012 — Dispose of match exceptions

- **Priority:** Must
- **Actors:** ACP Supervisor, Procurement Buyer, ACP Specialist
- **Statement:** The module shall require every match exception to reach a recorded disposition —
  resolved by correction, forced with authority and reason, returned to the supplier, or cancelled —
  before the invoice can be approved.
- **Preconditions:** At least one failed match check; the actor holds the disposition authority for the
  amount.
- **Trigger:** Match exception review.
- **Inputs:** Exception lines, proposed disposition, reason, authority reference, supporting evidence.
- **Outcome:** `MatchResult.disposition` and invoice `match_status` are set; forced matches record the
  actor, reason, and authority; the invoice can proceed or is cancelled.
- **Rules:** ACP-BR-012, ACP-BR-013, ACP-BR-014
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a price exception of 19.60 on a 999.60 invoice, when the supplier issues a corrected invoice
     at 10.00 per unit, then the re-match passes and the exception is closed as `RESOLVED`.
  2. Given the same exception, when an ACP Supervisor with a 5,000.00 force-match limit forces the match
     with a reason, then the invoice proceeds with `match_status = FORCED` and the forced evidence is
     stored.
  3. Given an exception on a 12,000.00 invoice and a supervisor whose force-match limit is 5,000.00,
     when forcing is attempted, then the module rejects it with ACP-E-011 and requires a higher authority.

### 3.4 Approval and Segregation of Duties

#### ACP-FR-013 — Determine approval requirements

- **Priority:** Must
- **Actors:** Approver (Manager), ACP Supervisor, Financial Controller
- **Statement:** The module shall determine the required approval steps from the legal entity, gross
  amount in functional currency, cost-centre or account responsibility, supplier risk class, and
  document type, and shall raise an approval request with the required sequence and dual-control rules.
- **Preconditions:** An approval policy is effective; the invoice is complete and has no unresolved match
  exception.
- **Trigger:** Invoice submission.
- **Inputs:** Gross amount, functional currency, dimensions, supplier risk class, approval policy.
- **Outcome:** An `ApprovalRecord` with one or more steps; the invoice remains `Submitted` until all
  required steps are approved.
- **Rules:** ACP-BR-014, ACP-BR-015
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an invoice of 8,000.00 USD and a policy requiring one approval below 10,000.00, when
     submitted, then one approval step is raised.
  2. Given an invoice of 12,000.00 USD and a policy requiring two approvals at or above 10,000.00, when
     submitted, then two sequential steps are raised and the invoice is not approved after only one.
  3. Given a policy requiring cost-centre responsibility and an approver who does not own the cost
     centre, when approval is attempted, then the module rejects it with ACP-E-011.

#### ACP-FR-014 — Enforce segregation of duties

- **Priority:** Must
- **Actors:** ACP Specialist, Approver (Manager), Treasurer / Payment Approver, Master Data Steward
- **Statement:** The module shall prevent the same actor from capturing and approving the same invoice,
  from approving and releasing payment for the same payment, and from changing supplier bank details and
  approving the resulting payment.
- **Preconditions:** Actor identities and roles are known; the SoD policy is effective.
- **Trigger:** Approval, payment approval, hold release, bank-detail activation.
- **Inputs:** Actor identity, role, document history, payment history.
- **Outcome:** Conflicting actions are rejected with ACP-E-010; permitted actions record actor and role.
- **Rules:** ACP-BR-015
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an invoice captured by actor A, when actor A attempts approval, then the module rejects it
     with ACP-E-010.
  2. Given an invoice captured by actor A and approved by actor B, when actor B attempts to approve the
     payment for that invoice, then the module rejects it with ACP-E-010 where the policy prohibits it.
  3. Given a bank-detail change requested by actor C, when actor C attempts verification, then the
     module rejects it with ACP-E-010.

#### ACP-FR-015 — Apply and release invoice holds

- **Priority:** Must
- **Actors:** ACP Supervisor, Tax Accountant, Master Data Steward
- **Statement:** The module shall apply holds for match failure, duplicate suspicion, compliance, bank
  detail, or manual review, block approval and payment while a hold is active, and require an authorised
  release with a reason.
- **Preconditions:** A hold reason and type are selected; the releasing actor holds the release
  authority.
- **Trigger:** Match exception, duplicate score, compliance flag, unverified bank detail, or manual
  action.
- **Inputs:** Hold type, reason, evidence, release reason.
- **Outcome:** An `InvoiceHold` in `Active` or `Released` state; payment selection excludes held
  invoices.
- **Rules:** ACP-BR-016, ACP-BR-017
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an invoice with an active duplicate hold, when approval is attempted, then the module rejects
     it with ACP-E-013.
  2. Given the same invoice, when an ACP Supervisor releases the hold with the reason "confirmed unique —
     supplier reissued with corrected number" and evidence, then approval can proceed.
  3. Given a released hold, when a payment proposal is built, then the invoice is eligible if all other
     conditions are met.

### 3.5 Payment Terms and Due Dates

#### ACP-FR-016 — Calculate due dates from payment terms

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall calculate the due date from the configured terms-date basis, net days,
  end-of-month rule, and cut-off day, and shall store the result on each open item as an immutable
  schedule derived from the payment-term snapshot.
- **Preconditions:** A payment-term snapshot exists on the document; the business calendar is available.
- **Trigger:** Invoice approval or posting.
- **Inputs:** Terms-date basis, invoice date, receipt date, goods-receipt date, net days, end-of-month
  flag, cut-off day.
- **Outcome:** One or more due dates and discount dates stored on open items; the calculation basis is
  recorded.
- **Rules:** ACP-BR-018, ACP-BR-019, ACP-CALC-001
- **Interfaces:** EXT-ACP-TERM-01
- **Acceptance criteria:**
  1. Given an invoice dated 2026-11-18 with terms "2/10 net 30, end of month, cut-off 25" and basis
     invoice date, when scheduled, then the due date is 2026-12-30 and the discount date is 2026-12-10.
  2. Given an invoice dated 2026-11-28 with the same terms, when scheduled, then the cut-off moves the
     basis to December, the due date is 2027-02-01, and the discount date is 2027-01-11.
  3. Given an invoice dated 2028-01-31 with net 30 and no end-of-month rule, when scheduled, then the
     due date is 2028-03-01 in a leap year.

#### ACP-FR-017 — Generate installments

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall split an invoice into the installments defined by the payment-term
  snapshot, calculate each installment amount and due date, assign any rounding residual to the last
  installment, and create one open item per installment.
- **Preconditions:** The payment term defines more than one installment; the invoice is approved.
- **Trigger:** Posting.
- **Inputs:** Invoice gross, installment percentages or fixed amounts, day or month offsets.
- **Outcome:** One open item per installment; the sum of installment amounts equals the invoice gross.
- **Rules:** ACP-BR-020, ACP-CALC-002
- **Interfaces:** EXT-ACP-TERM-01
- **Acceptance criteria:**
  1. Given a 1,000.00 USD invoice with three equal installments at 30, 60, and 90 days from 2026-12-05,
     when posted, then the installments are 333.33, 333.33, and 333.34 USD with due dates 2027-01-04,
     2027-02-03, and 2027-03-05.
  2. Given installment percentages of 50% and 50% on 1,000.00, when posted, then two open items of
     500.00 each exist.
  3. Given a term whose installment percentages sum to 99.99%, when capture is attempted, then the
     module rejects the term with ACP-E-005.

#### ACP-FR-018 — Adjust for cut-off and non-working days

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall apply the configured cut-off day before the due-date calculation and
  shall move a calculated due or discount date that falls on a non-working day according to the
  configured adjustment rule.
- **Preconditions:** A business calendar is configured for the legal entity; the adjustment rule is
  effective.
- **Trigger:** Due-date and discount-date calculation.
- **Inputs:** Cut-off day, calculated date, business calendar, adjustment rule.
- **Outcome:** Adjusted due and discount dates recorded with the adjustment applied.
- **Rules:** ACP-BR-019, ACP-CALC-001
- **Interfaces:** EXT-ACP-TERM-01
- **Acceptance criteria:**
  1. Given a calculated due date of Saturday 2027-01-02 and a `NEXT_BUSINESS_DAY` rule, when scheduled,
     then the due date becomes Monday 2027-01-04.
  2. Given a calculated discount date of Sunday 2026-12-13 and a `PREVIOUS_BUSINESS_DAY` rule, when
     scheduled, then the discount date becomes Friday 2026-12-11.
  3. Given a `NONE` rule, when the calculated date is a public holiday, then the date is unchanged and
     the holiday is recorded on the schedule.

### 3.6 Early-Payment Discounts

#### ACP-FR-019 — Calculate discount date and discount amount

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall calculate the discount date and discount amount from the payment-term
  snapshot, the configured discount base, and the amount being settled, including partial payments.
- **Preconditions:** The payment term includes a discount; the invoice is posted and open.
- **Trigger:** Invoice posting, payment proposal, or manual settlement.
- **Inputs:** Discount days, discount percent, discount base, settlement amount, payment date.
- **Outcome:** Discount date and available discount stored on the open item; discount taken recorded on
  the payment line when the payment date is on or before the discount date.
- **Rules:** ACP-BR-021, ACP-CALC-003
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given net 4,000.00, tax 200.00, gross 4,200.00, terms 2/10 net 30, and a 2% discount on net, when
     paid on the discount date, then the discount is 80.00 and the payment is 4,120.00.
  2. Given the same invoice and a partial payment of 50% of gross on the discount date, when settled,
     then the discount is 40.00 and the payment is 2,060.00.
  3. Given payment one day after the discount date, when settled, then the discount is 0.00, the
     discount is recorded as lost, and the payment is 4,200.00.

#### ACP-FR-020 — Record the discount decision

- **Priority:** Must
- **Actors:** Treasurer / Payment Approver, ACP Supervisor
- **Statement:** The module shall record, for each invoice with an available discount, whether the
  organisation will take or forgo the discount, using the configured default policy, and shall make the
  decision visible to the payment proposal.
- **Preconditions:** A discount is available; the decision date is before the discount date.
- **Trigger:** Payment proposal generation or manual decision.
- **Inputs:** Discount amount, annualised cost of forgoing, supplier default, funding position, actor.
- **Outcome:** A recorded decision (`TAKE`, `FORGO`, or `AUTO`) with actor, timestamp, and reason; the
  proposal applies the decision.
- **Rules:** ACP-BR-021, ACP-BR-022, ACP-CALC-003
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a 2/10 net 30 discount and a policy to take all discounts, when the proposal is built, then
     the discount is taken and the decision is recorded as `AUTO`.
  2. Given the same discount and a Treasurer decision to forgo because the annualised cost of 37.24% is
     below the funding cost, when recorded, then the proposal pays 4,200.00 and the 80.00 discount is
     reported as forgone.
  3. Given a decision to take recorded after the discount date, when the proposal is built, then the
     decision is rejected with ACP-E-021 and the discount is treated as lost.

### 3.7 Payment Proposals and Runs

#### ACP-FR-021 — Build a payment proposal

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall select eligible open items for a legal entity, currency, payment
  method, payment date, and pay-through date, calculate discounts, withholding, credits, and advances,
  and produce a proposal with totals and an explicit exclusion reason for every unselected item.
- **Preconditions:** The payment date is in an open period; supplier bank details are verified; no active
  supplier block; proposal parameters are valid.
- **Trigger:** Payment run preparation.
- **Inputs:** Legal entity, currency, payment date, pay-through date, method, strategy, supplier scope,
  minimum payment amount, discount policy.
- **Outcome:** A `PaymentProposal` in `Draft` with proposal lines, excluded items, and reconciled totals.
- **Rules:** ACP-BR-023, ACP-BR-024, ACP-BR-025, ACP-CALC-003, ACP-CALC-005, ACP-ALG-003
- **Interfaces:** EXT-ACP-MCR-01, EXT-ACP-CSB-01
- **Acceptance criteria:**
  1. Given open invoices of 1,200.00 due 2026-12-10 and 800.00 due 2026-12-20, a run date of
     2026-12-06, and a pay-through date of 2026-12-20, when the proposal is built, then both invoices are
     selected and the proposal total is 2,000.00 before deductions.
  2. Given an invoice due 2027-01-15 and a pay-through date of 2026-12-20, when the proposal is built,
     then the invoice is excluded with reason `BEYOND_PAY_THROUGH`.
  3. Given an invoice with an active supplier payment block, when the proposal is built, then the
     invoice is excluded with reason `SUPPLIER_BLOCK` and ACP-E-012 is recorded for the run.

#### ACP-FR-022 — Apply grouping, netting, and offset

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall group proposal lines by supplier, currency, payment method, and bank
  account, apply credit notes and prepayments before disbursement, and apply same-partner netting only
  when the offset is confirmed by the receivables function and both sides are in the same currency.
- **Preconditions:** Credits, prepayments, and netting candidates belong to the same supplier and
  currency; the netting confirmation is valid.
- **Trigger:** Proposal generation or manual netting selection.
- **Inputs:** Credit open items, prepayment balances, receivable open items, netting confirmation.
- **Outcome:** Proposal lines net of applied credits, advances, and confirmed offsets; each offset
  recorded as an allocation and, for netting, a settlement journal.
- **Rules:** ACP-BR-024, ACP-BR-034, ACP-BR-035, ACP-ALG-004
- **Interfaces:** EXT-ACP-ACR-01
- **Acceptance criteria:**
  1. Given invoices of 1,200.00 and 800.00 and a credit note of 300.00, when the proposal is built with
     netting enabled, then the credit is applied and the proposal total is 1,700.00 before discount.
  2. Given a supplier with a payable of 1,500.00 and a confirmed receivable of 1,500.00, when netting is
     applied, then the net payment is 0.00, the payable is settled, and a netting settlement journal is
     posted.
  3. Given a receivable in EUR and a payable in USD, when netting is attempted, then the module rejects
     it with ACP-E-017.

#### ACP-FR-023 — Apply partial payment and payment priority

- **Priority:** Should
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall support partial payment of an open item when the configuration allows
  it, respect the configured minimum payment amount, and order proposal lines by the selected strategy.
- **Preconditions:** Partial payment is enabled for the legal entity or supplier; the remaining balance
  after payment is either zero or at least the minimum payment amount.
- **Trigger:** Proposal generation or manual proposal adjustment.
- **Inputs:** Available cash, priority strategy, minimum payment amount, requested partial amount.
- **Outcome:** Proposal lines may pay less than the outstanding amount; the open item remains
  `PartiallySettled`; lines ordered according to strategy.
- **Rules:** ACP-BR-025
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an outstanding invoice of 1,000.00, a partial payment limit of 600.00, and a minimum remaining
     balance of 100.00, when a partial payment is proposed, then 600.00 is paid and 400.00 remains open.
  2. Given a proposed partial payment that would leave 50.00 outstanding and a minimum remaining balance
     of 100.00, when proposed, then the module either pays the full 1,000.00 or rejects the partial
     payment with ACP-E-015.
  3. Given three invoices with due dates 2027-01-10, 2027-01-05, and 2027-01-20 and a `DUE_DATE`
     strategy, when proposed, then the order is 2027-01-05, 2027-01-10, 2027-01-20.

#### ACP-FR-024 — Review, approve, and lock a payment run

- **Priority:** Must
- **Actors:** Treasurer / Payment Approver, ACP Supervisor
- **Statement:** The module shall require review and approval of a payment proposal by an actor other
  than its preparer, verify that the payment date is in an open period, lock the proposal, create the
  payments, and reserve the selected open items against a second run.
- **Preconditions:** The proposal is balanced and in `UnderReview`; the approver has authority; the
  period is open.
- **Trigger:** Payment run approval.
- **Inputs:** Proposal, approver decision, funding confirmation.
- **Outcome:** Proposal status `Locked`; payments created in `Proposed`; reserved open items cannot be
  selected by another run; `evt.acp.payment.proposed` published.
- **Rules:** ACP-BR-015, ACP-BR-026
- **Interfaces:** EXT-ACP-GNL-02, EXT-ACP-CSB-01
- **Acceptance criteria:**
  1. Given a proposal prepared by actor A, when actor A attempts approval, then the module rejects it
     with ACP-E-010.
  2. Given an approved proposal of 1,676.00 USD, when locked, then one payment per proposal line is
     created, each selected open item shows a reservation, and a second proposal cannot select it.
  3. Given a payment date whose period is `Closed`, when approval is attempted, then the module rejects
     it with ACP-E-002 and leaves the proposal in `UnderReview`.

#### ACP-FR-025 — Prevent duplicate and excess payment

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall prevent a payment that duplicates an existing non-cancelled payment for
  the same open item, exceeds the outstanding amount, or repeats a supplier payment reference, and shall
  report any potential duplicate found after settlement.
- **Preconditions:** A payment is being proposed or instructed; allocation amounts are known.
- **Trigger:** Proposal line creation, payment approval, instruction, and post-settlement review.
- **Inputs:** Open item history, existing payments, payment reference, amount.
- **Outcome:** Duplicate or excess payments are rejected with ACP-E-014 or ACP-E-015; potential duplicates
  after settlement appear in a review report.
- **Rules:** ACP-BR-027, ACP-ALG-003
- **Interfaces:** EXT-ACP-CSB-01
- **Acceptance criteria:**
  1. Given an open item already settled by payment P-1001, when a new proposal selects it, then the
     module rejects the line with ACP-E-014.
  2. Given an outstanding amount of 800.00, when a proposal requests 850.00, then the module rejects it
     with ACP-E-015.
  3. Given a payment with reference "S-2026-118" already settled to the same supplier, when a new
     payment with the same reference and amount is instructed within 30 days, then the module flags it
     for review and requires approval with a reason.

### 3.8 Payment Methods and Lifecycle

#### ACP-FR-026 — Instruct bank transfer payments

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall prepare and instruct bank-transfer payments to a verified supplier bank
  account from an active organisation bank account in the payment currency, recording the payment
  reference, value date, and remittance content.
- **Preconditions:** Supplier bank details are verified and past cooling-off; the organisation bank
  account is active in the payment currency; the payment is approved.
- **Trigger:** Payment instruction.
- **Inputs:** Payment, supplier bank account, organisation bank account, value date, reference, remittance
  data.
- **Outcome:** A payment instruction with business content; the payment moves to `SentToBank` when
  accepted and `Settled` on confirmation.
- **Rules:** ACP-BR-028, ACP-BR-030, ACP-BR-032
- **Interfaces:** EXT-ACP-CSB-01, EXT-ACP-SUP-01
- **Acceptance criteria:**
  1. Given an approved payment of 1,676.00 USD to a supplier with verified details, when instructed,
     then the instruction carries the supplier name, account reference, amount, currency, value date, and
     payment reference.
  2. Given a supplier whose bank details are within the cooling-off period, when instructed, then the
     module rejects it with ACP-E-028 unless an emergency dual authorization is recorded.
  3. Given an organisation bank account closed before instruction, when instructed, then the module
     rejects it with ACP-E-031 and the payment remains `Approved`.

#### ACP-FR-027 — Execute cheque and manual payments

- **Priority:** Should
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall support cheque and manual payment methods, record the cheque number or
  manual settlement reference, and require the recorded evidence of disbursement before the payment can
  be `Settled`.
- **Preconditions:** The supplier or payment configuration allows the method; cheque stock or manual
  authority is available.
- **Trigger:** Payment instruction or manual disbursement.
- **Inputs:** Method, cheque number, cheque date, manual reference, disbursement evidence, value date.
- **Outcome:** A payment in `SentToBank` for cheque or manual, with evidence; settlement on clearance or
  manual confirmation.
- **Rules:** ACP-BR-029, ACP-BR-030, ACP-BR-032
- **Interfaces:** EXT-ACP-CSB-01
- **Acceptance criteria:**
  1. Given a cheque payment of 3,000.00 with cheque number 004512, when issued, then the payment records
     the cheque number and date, and remains `SentToBank` until clearance.
  2. Given a manual payment of 500.00 with a signed receipt reference, when confirmed by a second actor,
     then the payment becomes `Settled`.
  3. Given a cheque payment with no cheque number, when instructed, then the module rejects it with
     ACP-E-005.

#### ACP-FR-028 — Instruct Cash and Bank and receive confirmation

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall send payment instructions to the cash and bank function, accept
  settlement, failure, return, and stop confirmations, and, when the function is absent, support manual
  confirmation with a recorded reference and second-actor verification.
- **Preconditions:** The payment is approved; the interface or the manual confirmation process is
  available.
- **Trigger:** Payment execution or bank outcome.
- **Inputs:** Payment instruction, bank confirmation, failure reason, manual confirmation evidence.
- **Outcome:** Payment status advanced or reversed; settlement journal emitted or reversed; confirmation
  reference stored.
- **Rules:** ACP-BR-030, ACP-BR-031, ACP-BR-032
- **Interfaces:** EXT-ACP-CSB-01, EXT-ACP-CSB-02
- **Acceptance criteria:**
  1. Given an instruction accepted by the bank, when the settlement confirmation is received, then the
     payment becomes `Settled` and the invoice open items are reduced exactly once.
  2. Given the same confirmation delivered twice, when processed, then the second delivery is ignored and
     no second settlement occurs.
  3. Given a return confirmation with reason "account closed", when processed, then the payment becomes
     `Returned`, the settlement journal is reversed, and the invoice is reopened.
  4. Given no cash and bank function, when a manual confirmation with reference "BANK-REF-7781" is
     recorded by actor A and verified by actor B, then the payment becomes `Settled` and the mode is
     marked `MANUAL_CONFIRMATION`.
  5. Given a settled bank transfer, when settlement is confirmed, then a remittance advice is produced
     with invoice numbers, gross paid, discount, withholding, and net amount.

#### ACP-FR-029 — Maintain payment lifecycle states

- **Priority:** Must
- **Actors:** ACP Specialist, Treasurer / Payment Approver, ACP Supervisor
- **Statement:** The module shall permit only the transitions defined for the payment lifecycle, record
  the actor, timestamp, and reason for every transition, and reverse settlement and restore open items
  when a payment fails, is stopped, or is returned.
- **Preconditions:** The payment exists in a state that permits the requested transition.
- **Trigger:** Approval, scheduling, instruction, settlement, failure, stop, return, reversal, or
  cancellation.
- **Inputs:** Transition event, reason, evidence, actor.
- **Outcome:** Payment status changed with audit evidence; accounting and open items consistent with the
  new state.
- **Rules:** ACP-BR-031, ACP-ALG-010
- **Interfaces:** EXT-ACP-GNL-01, EXT-ACP-CSB-02
- **Acceptance criteria:**
  1. Given a payment in `SentToBank`, when a stop is accepted before clearing, then the payment becomes
     `Stopped`, the settlement journal is reversed, and the invoice outstanding is restored.
  2. Given a payment in `Settled`, when a return is notified, then the payment becomes `Returned`, the
     return is posted as a reversal, and the invoice is reopened.
  3. Given a payment in `Cancelled`, when settlement is attempted, then the module rejects it with
     ACP-E-015.
  4. Given a returned payment reissued, when the new payment is settled, then the original return and the
     new settlement are both visible in the payment history.

### 3.9 Settlement, Allocation, and Write-Off

#### ACP-FR-030 — Allocate a payment to open items

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall allocate a payment across one or more open items of the same supplier
  and currency, support partial allocation, and hold any unallocated amount as on-account for later
  application.
- **Preconditions:** The payment is settled or in a state that permits allocation; the open items belong
  to the same supplier and currency.
- **Trigger:** Payment settlement, manual allocation, or automatic allocation at proposal.
- **Inputs:** Payment amount, candidate open items, allocation strategy, manual amounts.
- **Outcome:** Payment allocations recorded; open item balances updated; unapplied amount stored on the
  payment.
- **Rules:** ACP-BR-033, ACP-ALG-005
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a payment of 2,000.00 and open items of 900.00, 1,200.00, and 700.00, when allocated oldest
     first, then 900.00 and 1,100.00 are applied, the second item retains 100.00 outstanding, and the
     unapplied amount is 0.00.
  2. Given a payment of 1,000.00 and a single invoice of 400.00, when allocated, then 400.00 is applied
     and 600.00 remains unapplied on the payment.
  3. Given a payment in USD and an open item in EUR, when allocation is attempted, then the module
     rejects it with ACP-E-017.

#### ACP-FR-031 — Apply on-account and prepayment balances

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall apply unapplied payment amounts, prepayments, and advances to open
  items of the same supplier and currency, oldest due date first unless a specific application is
  recorded, and shall reduce the prepayment or advance balance by the applied amount.
- **Preconditions:** An unapplied balance exists; the target open item is not settled or written off;
  the supplier and currency match.
- **Trigger:** New invoice posting or manual application.
- **Inputs:** Available balance, target open items, application amounts.
- **Outcome:** Allocation records of type `PAYMENT`, `PREPAYMENT`, or `ADVANCE`; balances reduced;
  prepayment status advanced.
- **Rules:** ACP-BR-034, ACP-BR-043, ACP-ALG-007
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an advance of 2,000.00 and a new invoice of 5,250.00, when the advance is applied, then
     2,000.00 is applied, the invoice outstanding is 3,250.00, and the advance outstanding is 0.00.
  2. Given an advance of 2,000.00 and invoices of 1,500.00 due 2027-01-10 and 1,000.00 due 2027-01-05,
     when applied automatically, then 1,000.00 is applied to the earlier invoice and 1,000.00 to the
     later one.
  3. Given an advance in EUR and an invoice in USD, when application is attempted, then the module
     rejects it with ACP-E-017.

#### ACP-FR-032 — Offset credit notes against invoices

- **Priority:** Must
- **Actors:** ACP Specialist
- **Statement:** The module shall apply credit notes and debit notes to open invoices of the same
  supplier and currency, allow a credit note to be applied to multiple invoices, and present an unapplied
  credit balance when the credit exceeds available invoices.
- **Preconditions:** The credit or debit note is posted; supplier and currency match; the target invoice
  is open.
- **Trigger:** Invoice posting, payment proposal, or manual offset.
- **Inputs:** Credit open item, target invoices, application amounts.
- **Outcome:** Credit and invoice balances reduced; unapplied credit held as an on-account balance;
  settlement journals only where the original documents were posted in different periods or currencies as
  required by §7.6.
- **Rules:** ACP-BR-035
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a credit note of 300.00 and invoices of 1,200.00 and 800.00, when the credit is offset, then
     the 800.00 invoice is reduced to 500.00 and the credit balance is 0.00.
  2. Given a credit note of 1,000.00 and a single invoice of 600.00, when offset, then 600.00 is applied
     and 400.00 remains as an unapplied credit.
  3. Given a credit note dated in a later period than the invoice, when offset, then the offset is
     recorded in the later period and the prior period is not reopened.

#### ACP-FR-033 — Handle overpayment and refund

- **Priority:** Should
- **Actors:** ACP Specialist, ACP Supervisor, Treasurer / Payment Approver
- **Statement:** The module shall record a supplier overpayment as an on-account credit balance, and
  shall process a refund only with approval, evidence of the supplier repayment, and a matching bank
  confirmation.
- **Preconditions:** A credit balance exists for the supplier; refund authority is held; bank details
  are verified.
- **Trigger:** Supplier refund request or identification of an overpayment.
- **Inputs:** Credit balance, refund amount, approval, bank confirmation reference.
- **Outcome:** A refund record reduces the on-account balance; the bank movement is confirmed; the
  balance is reconciled.
- **Rules:** ACP-BR-036
- **Interfaces:** EXT-ACP-CSB-02, EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given a supplier overpayment of 400.00, when recorded, then the balance is held as on-account and
     available for future invoices.
  2. Given the same balance and an approved refund of 400.00, when the bank confirms receipt, then the
     on-account balance becomes 0.00 and the refund is posted.
  3. Given a refund request exceeding the on-account balance, when submitted, then the module rejects it
     with ACP-E-024.

#### ACP-FR-034 — Write off small and irrecoverable balances

- **Priority:** Should
- **Actors:** ACP Supervisor, Financial Controller
- **Statement:** The module shall write off an open-item balance only within the configured amount limit
  and reason list, with approval by an actor holding write-off authority, and shall retain the written-off
  amount and evidence on the open item.
- **Preconditions:** The balance is open or disputed; the reason is permitted; the actor's limit covers
  the amount.
- **Trigger:** Small-balance review, dispute resolution, or irrecoverable balance decision.
- **Inputs:** Open item, write-off amount, reason, approval, evidence.
- **Outcome:** Written-off amount recorded; open item status `WrittenOff`; write-off journal posted.
- **Rules:** ACP-BR-037
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an open balance of 25.00 and a write-off limit of 100.00, when approved, then the balance is
     written off and the invoice status becomes `Settled` with write-off evidence.
  2. Given an open balance of 2,500.00 and a supervisor limit of 1,000.00, when the supervisor attempts
     write-off, then the module rejects it with ACP-E-025 and requires the Financial Controller.
  3. Given a disputed invoice with a 300.00 balance, when the dispute is resolved as a write-off, then
     the dispute closes and the write-off references the dispute.

### 3.10 Withholding and Input Tax

#### ACP-FR-035 — Calculate withholding tax

- **Priority:** Must
- **Actors:** Tax Accountant, ACP Specialist
- **Statement:** The module shall calculate withholding tax on the configured basis at the configured
  timing, apply the threshold and any valid reduced rate or certificate, round to the payment currency
  minor units, and record one withholding line per code and jurisdiction.
- **Preconditions:** The supplier has an effective withholding profile or code; the document date falls
  within the code's effective period; the certificate, if required, is valid.
- **Trigger:** Invoice approval for `AT_INVOICE` timing; payment approval for `AT_PAYMENT` timing.
- **Inputs:** Withholding code, basis, rate, threshold, cumulative year-to-date base, certificate,
  payment amount.
- **Outcome:** Withholding amount stored; supplier payment reduced; withholding liability recorded on
  posting or payment.
- **Rules:** ACP-BR-038, ACP-BR-039, ACP-CALC-005
- **Interfaces:** EXT-ACP-TERM-01
- **Acceptance criteria:**
  1. Given an invoice of net 8,000.00, tax 400.00, gross 8,400.00, a 2% withholding rate on net, and a
     threshold of 1,000.00, when calculated at payment, then the withholding is 160.00 and the supplier
     receives 8,240.00.
  2. Given a net amount of 900.00 below the 1,000.00 per-invoice threshold, when calculated, then the
     withholding is 0.00 and the reason is recorded.
  3. Given a cumulative year-to-date base of 9,600.00, a new net invoice of 600.00, a 10,000.00
     cumulative threshold, excess-only treatment, and a 2% rate, when calculated, then the withholding
     base is 200.00 and the withholding is 4.00.
  4. Given a valid reduced-rate certificate of 1%, when calculated, then the withholding is 80.00 on the
     8,000.00 base and the certificate reference is stored.

#### ACP-FR-036 — Track withholding certificates and remittance

- **Priority:** Must
- **Actors:** Tax Accountant
- **Statement:** The module shall track withholding liabilities by jurisdiction and remittance period,
  record certificate issue and remittance dates, and clear the withholding liability only when
  remittance or certificate evidence is recorded.
- **Preconditions:** Withholding lines exist in `PENDING` status; the remittance period is defined.
- **Trigger:** Certificate issue, remittance payment, or period-end tax review.
- **Inputs:** Withholding lines, jurisdiction, remittance reference, certificate number, payment
  evidence.
- **Outcome:** Withholding lines progress to `REMITTED` and `CERTIFIED`; a remittance journal clears the
  liability; overdue liabilities are reported.
- **Rules:** ACP-BR-039, ACP-CALC-005
- **Interfaces:** EXT-ACP-GNL-01, EXT-ACP-TERM-01
- **Acceptance criteria:**
  1. Given withholding of 160.00 with a remittance reference, when remitted, then the liability is
     cleared and the lines are `REMITTED`.
  2. Given withholding of 160.00 with no certificate and a code that requires one, when the supplier is
     paid, then the payment proceeds but the certificate status remains `PENDING` and the item appears in
     the certificate exception report.
  3. Given a remittance of 150.00 against a liability of 160.00, when recorded, then the module rejects
     it with ACP-E-020 and leaves the liability open.

#### ACP-FR-037 — Determine input tax and reverse charge

- **Priority:** Must
- **Actors:** Tax Accountant, ACP Specialist
- **Statement:** The module shall determine input tax from the effective tax code, split it into
  recoverable and non-recoverable portions, add the non-recoverable portion to the expense distribution,
  and record reverse-charge tax as both recoverable input tax and a tax liability when configured.
- **Preconditions:** The tax code is effective and applicable to the supplier country and line category;
  the recoverable percentage is known.
- **Trigger:** Invoice capture, tax recalculation, or posting.
- **Inputs:** Taxable base, tax code, recoverable percentage, reverse-charge flag.
- **Outcome:** Tax line with recoverable and non-recoverable amounts; distribution includes
  non-recoverable tax; reverse-charge liability recorded.
- **Rules:** ACP-BR-040, ACP-BR-041, ACP-CALC-008
- **Interfaces:** EXT-ACP-TAX-01
- **Acceptance criteria:**
  1. Given a taxable base of 10,000.00, a 5% tax rate, and 100% recoverability, when posted, then input
     tax is 500.00 and the expense is 10,000.00.
  2. Given the same base, a 5% rate, and 80% recoverability, when posted, then recoverable tax is
     400.00, non-recoverable tax is 100.00, and the expense distribution is 10,100.00.
  3. Given a reverse-charge service of 1,000.00 with a 20% rate, when posted, then input tax of 200.00 is
     recoverable and a reverse-charge tax liability of 200.00 is recorded.
  4. Given an expired tax code, when capture is attempted, then the module rejects it with ACP-E-022.

### 3.11 Advances, GR/IR, and Period-End Accruals

#### ACP-FR-038 — Request and pay a supplier advance

- **Priority:** Should
- **Actors:** ACP Specialist, ACP Supervisor, Treasurer / Payment Approver
- **Statement:** The module shall record a supplier advance with a purchase-order or contract reference,
  require approval within the configured advance limit, pay it through the normal payment process, and
  hold it as an asset until applied.
- **Preconditions:** The supplier is active; an advance limit exists; the purchase order or contract
  reference is valid; approval authority covers the amount.
- **Trigger:** Supplier advance request or purchase-order advance term.
- **Inputs:** Supplier, purchase order or contract, amount, currency, expiry date, approval.
- **Outcome:** A `Prepayment` of type `ADVANCE` in `Approved` then `Paid`; an advance open item; an
  advance payment journal.
- **Rules:** ACP-BR-042
- **Interfaces:** EXT-ACP-GNL-01, EXT-ACP-CSB-01
- **Acceptance criteria:**
  1. Given an approved advance of 2,000.00 against a purchase order with a 5,000.00 limit, when paid,
     then the advance open item is 2,000.00 and the payment reduces the bank account.
  2. Given an advance of 6,000.00 against a 5,000.00 limit, when submitted, then the module rejects it
     with ACP-E-023.
  3. Given an advance with no purchase-order or contract reference, when submitted, then the module
     rejects it with ACP-E-005.

#### ACP-FR-039 — Apply an advance to invoices

- **Priority:** Should
- **Actors:** ACP Specialist
- **Statement:** The module shall apply an advance or prepayment to invoices of the same supplier and
  currency, oldest due date first unless a specific application is chosen, and shall prevent application
  beyond the available advance balance or the invoice outstanding amount.
- **Preconditions:** The advance is paid and has an outstanding balance; the target invoice is posted and
  open.
- **Trigger:** Invoice posting or manual application.
- **Inputs:** Advance balance, target invoices, application amount.
- **Outcome:** Allocation records, reduced advance balance, reduced invoice outstanding, and a
  reclassification journal from the advance account to the trade payable.
- **Rules:** ACP-BR-043, ACP-ALG-007
- **Interfaces:** EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given an advance of 2,000.00 and an invoice of 5,250.00, when applied, then 2,000.00 is applied,
     the invoice outstanding is 3,250.00, and the advance balance is 0.00.
  2. Given an advance of 2,000.00 and two invoices of 1,500.00 each, when automatically applied oldest
     first, then the first invoice is fully settled and 500.00 is applied to the second.
  3. Given an advance balance of 500.00 and a requested application of 600.00, when applied, then the
     module rejects it with ACP-E-015.

#### ACP-FR-040 — Accrue and reverse GR/IR balances

- **Priority:** Must
- **Actors:** ACP Specialist, Financial Controller
- **Statement:** The module shall calculate a period-end accrual for goods and services received but not
  invoiced, using receipt quantity and purchase-order or receipt value, post the accrual, and reverse it
  in the configured reversal period.
- **Preconditions:** Receipt evidence exists; no invoice is matched for the receipt quantity; the
  accrual period is open for adjustments.
- **Trigger:** Period-end close.
- **Inputs:** Open receipts, purchase-order prices, receipt values, accrual method, reversal rule.
- **Outcome:** `GRIRItem` records in `RECEIVED_NOT_INVOICED`; accrual journal and scheduled reversal;
  accrual aging available.
- **Rules:** ACP-BR-044, ACP-CALC-009, ACP-ALG-008
- **Interfaces:** EXT-ACP-GNL-01, EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given a receipt of 500 units at a purchase-order price of 12.00 with no invoice at period end, when
     the accrual runs, then 6,000.00 is debited to inventory and credited to GR/IR.
  2. Given the same accrual, when the next period opens, then the reversal is posted for 6,000.00 and the
     GR/IR balance returns to zero before the invoice is recorded.
  3. Given a receipt already fully invoiced, when the accrual runs, then no accrual is created for that
     receipt.

#### ACP-FR-041 — Clear and age GR/IR items

- **Priority:** Must
- **Actors:** ACP Specialist, ACP Supervisor
- **Statement:** The module shall clear GR/IR items when a matching invoice is posted according to the
  configured accrual mode, record any price or quantity difference to the configured variance purpose, and
  report GR/IR items by age and direction for investigation.
- **Preconditions:** A GR/IR item is open; an invoice matched to the same purchase-order line is posted.
- **Trigger:** Invoice posting or GR/IR review.
- **Inputs:** GR/IR item, invoice quantity and price, tolerance outcome.
- **Outcome:** Cleared or partially cleared GR/IR item; variance posted; aged items reported.
- **Rules:** ACP-BR-044, ACP-BR-045, ACP-ALG-008
- **Interfaces:** EXT-ACP-GNL-01, EXT-ACP-PROC-01
- **Acceptance criteria:**
  1. Given an accrued receipt of 6,000.00 and an invoice of 6,200.00 net for the same quantity, in
     clearing mode, when posted, then 6,000.00 clears the GR/IR item and 200.00 is posted to price
     variance.
  2. Given an accrued receipt of 6,000.00 and an invoice for 400 of the 500 units, in clearing mode, when
     posted, then 4,800.00 clears the GR/IR item and 1,200.00 remains open.
  3. Given a GR/IR item open for 120 days with no invoice, when the aging report runs, then the item
     appears in the over-90-day bucket with its purchase-order and receipt references.

### 3.12 Supplier Statements, Disputes, and Blocks

#### ACP-FR-042 — Reconcile a supplier statement

- **Priority:** Should
- **Actors:** ACP Specialist, ACP Supervisor, Financial Controller
- **Statement:** The module shall record or import a supplier statement, match its lines to ACP documents,
  classify differences as missing in ACP, missing in the statement, amount difference, or duplicate,
  compute the reconciled difference, and require sign-off when the difference is zero or fully disputed.
- **Preconditions:** The supplier is active; the statement currency matches the supplier's ACP balances;
  the statement period is identified.
- **Trigger:** Receipt of a supplier statement.
- **Inputs:** Statement header, statement lines, ACP open items and payments for the period.
- **Outcome:** A `SupplierStatement` with matched and unmatched lines, a difference amount, and a status
  of `Reconciled` or `SignedOff`.
- **Rules:** ACP-BR-046, ACP-ALG-009
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a supplier statement closing balance of 10,000.00 and ACP open items of 10,000.00, when all
     lines match, then the difference is 0.00 and the statement can be signed off.
  2. Given a statement line of 1,500.00 with no ACP document, when reconciled, then the line is classified
     `MISSING_IN_AP`, a dispute may be opened, and the difference remains 1,500.00.
  3. Given a signed-off statement, when a later credit note is posted, then the statement can be reopened
     with a reason and the prior sign-off is retained in history.

#### ACP-FR-043 — Manage supplier disputes

- **Priority:** Should
- **Actors:** ACP Specialist, ACP Supervisor, Procurement Buyer
- **Statement:** The module shall record a dispute against an invoice, note, or statement line with a
  reason, amount, owner, and due date, prevent payment of the disputed amount, and require a resolution
  that links to a correcting document, payment, rejection, or write-off.
- **Preconditions:** A document or statement line exists; the disputed amount does not exceed the open
  balance; an owner is assigned.
- **Trigger:** Supplier challenge or internal quality, price, or delivery issue.
- **Inputs:** Document, reason, disputed amount, evidence, owner, due date.
- **Outcome:** A `Dispute` in `Open` or `UnderReview`; the open item is flagged `Disputed`; payment
  proposals exclude the disputed amount.
- **Rules:** ACP-BR-046, ACP-BR-047
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an invoice of 5,000.00 with a disputed quantity worth 1,000.00, when the dispute is raised,
     then only 4,000.00 is eligible for payment and the disputed 1,000.00 remains open.
  2. Given a dispute resolved by a supplier credit note of 1,000.00, when the credit is posted, then the
     dispute becomes `Resolved` and payment eligibility is restored for the remaining balance.
  3. Given a dispute open beyond its due date by 10 days, when the dispute report runs, then it appears
     in the overdue dispute list with the owner and escalation level.

#### ACP-FR-044 — Apply supplier payment blocks

- **Priority:** Must
- **Actors:** ACP Supervisor, Financial Controller, Compliance Officer
- **Statement:** The module shall apply a supplier-level or supplier-site-level block for payment,
  quality, compliance, statement dispute, or tax reasons, exclude blocked suppliers from payment
  proposals, and require authorised release with a reason.
- **Preconditions:** A block reason and scope are selected; the blocking actor holds the authority.
- **Trigger:** Compliance instruction, quality hold, unresolved statement dispute, or tax issue.
- **Inputs:** Supplier, legal entity or site scope, block type, reason, effective dates, authority.
- **Outcome:** A `SupplierBlock` in `Active` or `Released` state; proposals exclude blocked suppliers;
  release records authority and reason.
- **Rules:** ACP-BR-048
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an active payment block, when a proposal selects the supplier's invoices, then all are
     excluded with reason `SUPPLIER_BLOCK`.
  2. Given the same block, when an authorised actor releases it with reason "compliance clearance
     reference C-2026-44", then the supplier becomes eligible at the next proposal.
  3. Given a block scoped to one legal entity, when a proposal runs for another legal entity, then the
     supplier is not excluded there.

### 3.13 Aging and Cash Forecasting

#### ACP-FR-045 — Produce supplier aging

- **Priority:** Must
- **Actors:** ACP Specialist, ACP Supervisor, Financial Controller
- **Statement:** The module shall classify open supplier items into configured aging buckets as of a
  stated date, show gross and net balances, and allocate unapplied credits and prepayments to the oldest
  buckets first or present them separately according to configuration.
- **Preconditions:** Open items exist; aging bucket configuration is effective.
- **Trigger:** On-demand inquiry or period-end close.
- **Inputs:** Open items, due dates, as-of date, credits, prepayments, bucket boundaries.
- **Outcome:** An aging result by supplier, currency, legal entity, and bucket with reconciled totals.
- **Rules:** ACP-BR-049, ACP-CALC-007, ACP-ALG-011
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given invoices of 1,200.00 due 2026-12-20, 800.00 due 2026-11-15, 2,500.00 due 2026-09-30,
     450.00 due 2026-12-31, and 300.00 due 2027-01-15, as of 2026-12-31, when aged, then the buckets are
     current 750.00, 1–30 days 1,200.00, 31–60 days 800.00, 61–90 days 0.00, 91–120 days 2,500.00.
  2. Given a credit note of 500.00 and a prepayment of 250.00 in the same currency, when net aging is
     selected, then the 91–120 bucket becomes 2,000.00 and the 31–60 bucket becomes 550.00.
  3. Given an invoice due on the as-of date, when aged, then it is classified as current, not overdue.

#### ACP-FR-046 — Forecast cash requirements

- **Priority:** Should
- **Actors:** Treasurer / Payment Approver, Financial Controller
- **Statement:** The module shall forecast cash required by payment date, currency, and legal entity,
  using due dates, expected discount dates, confirmed payment proposals, and known holds, and shall show
  the forecast separately from the accounting open-item balance.
- **Preconditions:** Open items and proposals exist; forecast horizon and calendar are configured.
- **Trigger:** Treasury review or payment planning.
- **Inputs:** Open items, discounts, proposals, holds, supplier payment behaviour, forecast horizon.
- **Outcome:** A cash requirement by date and currency with forecast assumptions stated.
- **Rules:** ACP-BR-050, ACP-CALC-012
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given invoices of 1,200.00 due 2026-12-10, 800.00 due 2026-12-20, and 500.00 due 2027-01-15, when
     forecast for the next 45 days from 2026-12-06, then the requirement is 2,000.00 in December and
     500.00 in January.
  2. Given a discount of 24.00 available on the 1,200.00 invoice, when the forecast assumes discounts
     are taken, then the December requirement is 1,976.00.
  3. Given an invoice on supplier block, when the forecast runs, then the invoice is excluded from the
     expected payment date but shown as blocked exposure.

### 3.14 Multi-Currency and Realized FX

#### ACP-FR-047 — Select and snapshot exchange rates

- **Priority:** Must
- **Actors:** ACP Specialist, Tax Accountant
- **Statement:** The module shall select the exchange rate by configured rate type and date basis, record
  the rate and its source on the document and journal, and require approval for a manually entered rate.
- **Preconditions:** The document currency differs from the functional currency; a published rate exists
  or manual entry is permitted.
- **Trigger:** Invoice posting and payment settlement.
- **Inputs:** From currency, to currency, rate type, rate date, published rate or manual rate.
- **Outcome:** A rate snapshot on the invoice and payment; functional amounts calculated once per line;
  manual rates carry approver evidence.
- **Rules:** ACP-BR-051, ACP-CALC-006
- **Interfaces:** EXT-ACP-MCR-01
- **Acceptance criteria:**
  1. Given a EUR invoice of 1,000.00 and a published SPOT rate of 1.1000 on the posting date, when
     posted, then the functional liability is 1,100.00 USD.
  2. Given no published rate and a manual rate of 1.0950 approved by the Tax Accountant, when posted,
     then the liability is 1,095.00 USD and the rate source is `MANUAL_APPROVED`.
  3. Given a rate with an effective date after the posting date, when selected, then the module rejects
     it with ACP-E-018 unless a stale-rate policy is configured and approved.

#### ACP-FR-048 — Recognize realized exchange differences

- **Priority:** Must
- **Actors:** ACP Specialist, Financial Controller
- **Statement:** The module shall recognize a realized exchange gain or loss when a foreign-currency
  open item is settled, including partial settlement, by comparing the functional amount at the initial
  rate for the settled portion with the functional amount at the settlement rate.
- **Preconditions:** The open item carries an initial rate; the payment has a settlement rate; the
  settled amount is known.
- **Trigger:** Payment settlement or credit application in a foreign currency.
- **Inputs:** Settled amount in transaction currency, initial rate, settlement rate, functional amounts.
- **Outcome:** Realized FX difference stored on the payment line and allocation; gain or loss posted to
  the configured purpose; remaining open item retains its original rate.
- **Rules:** ACP-BR-052, ACP-CALC-006, ACP-ALG-006
- **Interfaces:** EXT-ACP-MCR-01, EXT-ACP-GNL-01
- **Acceptance criteria:**
  1. Given a EUR 1,000.00 invoice at 1.1000 (1,100.00 USD), when EUR 400.00 is paid at 1.1500
     (460.00 USD), then the realized loss is 20.00 USD and the remaining EUR 600.00 stays at 660.00 USD
     carrying value.
  2. Given the remaining EUR 600.00, when paid at 1.0800 (648.00 USD), then the realized gain is
     12.00 USD.
  3. Given the two settlements, when summarized, then the net realized loss is 8.00 USD and total cash
     paid is 1,108.00 USD against an initial liability of 1,100.00 USD.
  4. Given a settlement where the initial and settlement rates are equal, when posted, then no FX line is
     created.

### 3.15 Post-Dated Cheques and Capitalization

#### ACP-FR-049 — Request issuance of a post-dated cheque

- **Priority:** Should
- **Actors:** ACP Specialist, Treasurer / Payment Approver
- **Statement:** The module shall request an issued post-dated cheque from the cheque register for an
  approved payment, record the cheque date, maturity date, and bank account, settle the supplier
  liability on registration, and reopen it if the cheque bounces or is cancelled.
- **Preconditions:** The supplier allows post-dated cheques; the payment is approved; the cheque date is
  not before the payment date; a valid bank account is selected.
- **Trigger:** Payment method `PDC` selected and approved.
- **Inputs:** Payment, supplier, amount, cheque date, maturity date, bank account.
- **Outcome:** A `PDCRequest` in `Requested`; on registration, status `Registered`, payment
  `SentToBank`, and a settlement journal debiting trade payable and crediting the PDC issued clearing
  purpose.
- **Rules:** ACP-BR-053, ACP-BR-054
- **Interfaces:** EXT-ACP-PDC-01, EXT-ACP-PDC-02
- **Acceptance criteria:**
  1. Given an approved payment of 3,000.00 with cheque date 2027-02-15, when the cheque is registered,
     then the PDC request is `Registered`, the payment is `SentToBank`, and the invoice is settled.
  2. Given a cheque date earlier than the payment date, when the request is prepared, then the module
     rejects it with ACP-E-005.
  3. Given a registered cheque that bounces, when the notification is processed, then the invoice is
     reopened, the payment becomes `Returned`, and the PDC request becomes `Bounced`.
  4. Given a supplier not configured for post-dated cheques, when the method is selected, then the
     module rejects it with ACP-E-027.

#### ACP-FR-050 — Propose fixed-asset capitalization

- **Priority:** Could
- **Actors:** ACP Specialist, Financial Controller
- **Statement:** The module shall create a capitalization candidate for an invoice line flagged as a
  fixed asset, capture asset class, cost, in-service date, and useful life, and send it to the fixed-asset
  function without posting depreciation.
- **Preconditions:** The line category is `FIXED_ASSET` or the line is flagged as an asset candidate; the
  asset class is valid; the invoice is posted.
- **Trigger:** Invoice posting.
- **Inputs:** Invoice line, asset class, cost, in-service date, useful life, dimensions.
- **Outcome:** An `AssetCapitalizationRequest` in `Submitted`; FAS acceptance updates it to `Accepted` or
  `Capitalized` with an asset identifier.
- **Rules:** ACP-BR-055
- **Interfaces:** EXT-ACP-FAS-01
- **Acceptance criteria:**
  1. Given a posted invoice line of 12,000.00 flagged as a fixed asset with a five-year life, when
     proposed, then a capitalization request exists with cost 12,000.00 and status `Submitted`.
  2. Given FAS acceptance with asset ID A-00981, when the response is processed, then the request becomes
     `Capitalized` and stores the asset ID.
  3. Given an asset candidate with no asset class, when proposed, then the module rejects it with
     ACP-E-005.

### 3.16 Statutory Reporting, Bank-Detail Control, and Audit

#### ACP-FR-051 — Accumulate statutory supplier reporting

- **Priority:** Should
- **Actors:** Tax Accountant, Financial Controller
- **Statement:** The module shall accumulate reportable supplier payments by jurisdiction, category, and
  calendar year, apply the configured threshold and exclusions, and produce the statutory supplier
  report with supplier tax identification and reportable amounts.
- **Preconditions:** The supplier has a reporting profile; the jurisdiction and threshold are configured
  with effective dates; payments are settled.
- **Trigger:** Year-end reporting or on-demand review.
- **Inputs:** Settled payments, credit notes, supplier profile, reportable category, threshold, tax year.
- **Outcome:** Reportable amounts by supplier and category; excluded payments with reason; a report
  suitable for form preparation.
- **Rules:** ACP-BR-057, ACP-CALC-011
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given US reportable service payments of 1,500.00 and rent of 700.00 to one supplier in 2026, when
     the report runs with a 2,000.00 threshold, then the supplier is reportable at 2,200.00.
  2. Given only 1,500.00 of reportable service payments, when the report runs, then the supplier is below
     the threshold and excluded with reason `BELOW_THRESHOLD`.
  3. Given a payment made by credit card, when the report runs, then the payment is excluded with reason
     `CARD_PAYMENT` because it is reportable by the card processor.

#### ACP-FR-052 — Control supplier bank-detail changes

- **Priority:** Must
- **Actors:** Master Data Steward, ACP Supervisor, Treasurer / Payment Approver
- **Statement:** The module shall require an independent verification and a separate approval for any
  change to a supplier's remittance bank details, apply a configured cooling-off period before the new
  details can receive payments, and retain both old and new details.
- **Preconditions:** A bank-detail change request exists with evidence; the verification and approval
  actors are different from the requester.
- **Trigger:** Supplier bank-detail change request.
- **Inputs:** Supplier, current details, proposed details, evidence, verification record, approval.
- **Outcome:** A `BankDetailChangeRequest` in `Active` only after verification, approval, and cooling-off;
  payments to the old details stop when the new details become active.
- **Rules:** ACP-BR-058, ACP-BR-059
- **Interfaces:** EXT-ACP-SUP-01
- **Acceptance criteria:**
  1. Given a request verified by actor B and approved by actor C, with a five-business-day cooling-off
     starting 2026-12-07, when the cooling-off ends on 2026-12-11, then the new details are active from
     2026-12-12 and payments are released.
  2. Given a request where the requester also verifies, when verification is attempted, then the module
     rejects it with ACP-E-010.
  3. Given an urgent payment during cooling-off with dual authorisation by the Treasurer and Financial
     Controller, when instructed, then the payment proceeds to the new details with an emergency
     override recorded.
  4. Given a payment instruction to a supplier whose details are not verified, when instructed, then the
     module rejects it with ACP-E-028.

#### ACP-FR-053 — Maintain audit trail

- **Priority:** Must
- **Actors:** Internal Auditor, Financial Controller
- **Statement:** The module shall record an immutable audit entry for every creation, change, approval,
  release, allocation, reversal, and status transition, including actor, role, timestamp, before and
  after summary, and reason where required.
- **Preconditions:** Any auditable action occurs.
- **Trigger:** Business action.
- **Inputs:** Actor, role, action, object, before and after values, reason, source.
- **Outcome:** Audit entries retrievable by document, supplier, actor, and date; posted documents remain
  immutable.
- **Rules:** ACP-BR-060
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given an invoice approval, when the audit trail is queried, then it shows capture, submission,
     approval, and posting with actor and timestamp for each.
  2. Given an attempt to edit a posted invoice amount, when the change is submitted, then the module
     rejects it with ACP-E-015 and the attempt is recorded.
  3. Given a payment reversal, when the audit trail is queried, then it shows the reversal reason, actor,
     and the original and reversal journal references.

#### ACP-FR-054 — Apply retention and legal hold

- **Priority:** Should
- **Actors:** Financial Controller, Internal Auditor, Compliance Officer
- **Statement:** The module shall retain ACP documents and audit evidence for the configured retention
  period by jurisdiction and record class, block deletion while a legal hold is active, and permit
  disposition only after both the retention period and any hold have ended.
- **Preconditions:** A retention policy is effective; a legal hold may be placed or released by an
  authorised actor.
- **Trigger:** Retention expiry review, legal hold notice, or audit request.
- **Inputs:** Record class, jurisdiction, creation date, retention period, hold reference, authority.
- **Outcome:** Records marked `RETAINED`, `ON_HOLD`, or `ELIGIBLE_FOR_DISPOSITION`; deletion blocked while
  on hold; disposition evidence recorded.
- **Rules:** ACP-BR-061
- **Interfaces:** None
- **Acceptance criteria:**
  1. Given a jurisdiction retention period of seven years and a 2019 invoice, when the 2026 review runs,
     then the invoice remains `RETAINED` until its 2026 disposal date, which is calculated from the end
     of the 2019 fiscal year.
  2. Given an active legal hold on a supplier, when disposition is attempted for any of its invoices,
     then the module rejects it with ACP-E-029.
  3. Given a hold released and the retention period expired, when disposition is approved, then the
     records become `ELIGIBLE_FOR_DISPOSITION` and the approval is retained as evidence.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are normative. Scope abbreviations: `ALL` = all documents, `INV` = supplier invoices and notes,
`PAY` = payments, `MAT` = matching, `TAX` = tax, `CLS` = period close.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACP-BR-001 | A document may be captured only for an active supplier and an active legal entity. | ALL | Entry | ACP-E-001 |
| ACP-BR-002 | A supplier invoice number is unique for the supplier and fiscal year after normalisation (uppercase, non-alphanumeric removed, leading zeros removed). | INV | Entry | ACP-E-003 |
| ACP-BR-003 | Gross amount must equal net plus tax within the configured rounding tolerance, default 0.05 in document currency. | INV | Entry, posting | ACP-E-004 |
| ACP-BR-004 | Every invoice has at least one line and at least one distribution; the distributed amount must equal the line net plus the non-recoverable tax it includes. | INV | Entry, posting | ACP-E-005 |
| ACP-BR-005 | A credit note may reference only an invoice of the same supplier and currency; an incompatible reference is rejected but the note may be saved without it. | INV | Entry | ACP-E-017 |
| ACP-BR-006 | A debit note requires a permitted reason, supporting evidence, and approval before posting. | INV | Approval | ACP-E-005 |
| ACP-BR-007 | Account determination follows the precedence: purchase-order line item, project, supplier default, line category, legal-entity default; the first match wins and the basis is recorded. | ALL | Entry | ACP-E-005 |
| ACP-BR-008 | A recurring or template profile may create only a `Draft` document; it never approves, posts, or pays automatically. | INV | Entry | ACP-E-005 |
| ACP-BR-009 | An intercompany invoice requires a counterparty legal entity and an intercompany reference. | INV | Entry | ACP-E-001 |
| ACP-BR-010 | Match requirement is determined by invoice type, purchase-order reference, legal-entity policy, supplier, and amount; a policy may require matching even when a purchase order is absent only if configured. | MAT | Submission | ACP-E-007 |
| ACP-BR-011 | Tolerance checks use transaction currency for line and invoice-total comparisons, while amount-based approval thresholds use functional currency; a check passes when the absolute variance is less than or equal to the applicable tolerance. | MAT | Match | ACP-E-008 |
| ACP-BR-012 | No invoice may be approved while a match exception lacks a disposition. | MAT | Approval | ACP-E-007 |
| ACP-BR-013 | A forced match requires authority that covers the invoice gross amount and a recorded reason; the forced flag never removes the exception from reporting. | MAT | Approval | ACP-E-011 |
| ACP-BR-014 | Approval thresholds are evaluated on the gross amount converted to functional currency at the document rate; thresholds are versioned and effective-dated. | ALL | Approval | ACP-E-011 |
| ACP-BR-015 | Segregation of duties prohibits the same actor from capturing and approving, approving and releasing the payment, and requesting and verifying a bank-detail change. | ALL | Approval, payment | ACP-E-010 |
| ACP-BR-016 | An active invoice hold blocks approval and payment selection. | INV | Approval, payment | ACP-E-013 |
| ACP-BR-017 | A hold may be released only by an actor with release authority for the hold type, with a recorded reason and evidence where the hold type requires it. | INV | Release | ACP-E-011 |
| ACP-BR-018 | The terms date basis is taken from configuration at capture and snapshotted; later changes to the supplier or configuration do not reschedule an existing document. | INV | Capture | ACP-E-005 |
| ACP-BR-019 | Due dates are calculated in calendar days; month-based offsets clamp to the last day of the target month. | INV | Scheduling | ACP-E-005 |
| ACP-BR-020 | Installment percentages must sum to 100.0000%; if fixed amounts are used, their sum must equal the document gross; the last installment absorbs the rounding residual. | INV | Posting | ACP-E-005 |
| ACP-BR-021 | A discount may be taken only when the settlement date is on or before the discount date and the discount decision is `TAKE` or `AUTO` under a take policy. | PAY | Settlement | ACP-E-021 |
| ACP-BR-022 | A discount decision recorded after the discount date is invalid; the discount is reported as lost. | PAY | Settlement | ACP-E-021 |
| ACP-BR-023 | Proposal eligibility requires an open item within the pay-through or discount horizon, no active hold or supplier block, verified bank details for the method, and a supported currency. | PAY | Proposal | ACP-E-013 |
| ACP-BR-024 | Same-partner netting requires the same business partner, the same currency, a confirmed receivable reference, and a netting confirmation identifier. | PAY | Proposal | ACP-E-017 |
| ACP-BR-025 | Partial payment is permitted only when enabled and only if the remaining balance is zero or at least the configured minimum remaining amount. | PAY | Proposal | ACP-E-015 |
| ACP-BR-026 | A locked proposal reserves its open items; no other proposal may select them until the run is executed, cancelled, or reversed. | PAY | Proposal | ACP-E-030 |
| ACP-BR-027 | A payment may not duplicate an existing non-cancelled payment for the same open item, exceed the outstanding amount, or reuse a supplier payment reference within the configured duplicate window. | PAY | Proposal, instruction | ACP-E-014 |
| ACP-BR-028 | Bank transfers require an active organisation bank account in the payment currency and supplier bank details that are verified and past cooling-off. | PAY | Instruction | ACP-E-028 |
| ACP-BR-029 | Cheque and manual payments require cheque number or manual reference plus disbursement evidence before settlement. | PAY | Settlement | ACP-E-005 |
| ACP-BR-030 | A payment becomes `Settled` only on a cash-and-bank settlement confirmation, instrument clearing, or a verified manual confirmation. | PAY | Settlement | ACP-E-015 |
| ACP-BR-031 | Only the transitions in ACP-SM-004 are permitted; every other transition is rejected and recorded. | PAY | Any | ACP-E-015 |
| ACP-BR-032 | A remittance advice is produced for every settled bank-transfer and cheque payment; manual payments require a remittance reference. | PAY | Settlement | ACP-E-005 |
| ACP-BR-033 | Allocations are applied oldest due date first unless the actor selects a specific order; each allocation must be positive and must not exceed the open item outstanding. | PAY | Settlement | ACP-E-015 |
| ACP-BR-034 | Credits, prepayments, and advances apply before new disbursement and only to open items of the same supplier and currency. | PAY | Proposal, settlement | ACP-E-017 |
| ACP-BR-035 | A credit note is applied to invoices of the same supplier and currency; any excess remains an unapplied credit and is not refunded automatically. | PAY | Settlement | ACP-E-017 |
| ACP-BR-036 | An overpayment is held as an on-account credit; a refund requires approval, evidence of supplier repayment, and a bank confirmation, and may not exceed the on-account balance. | PAY | Refund | ACP-E-024 |
| ACP-BR-037 | A write-off requires a permitted reason, authority that covers the amount, and a limit check; the written-off amount remains visible on the open item. | PAY | Write-off | ACP-E-025 |
| ACP-BR-038 | Withholding tax is computed on the configured basis at the configured timing; the rate, threshold treatment, and certificate are recorded on the withholding line. | TAX | Invoice or payment | ACP-E-020 |
| ACP-BR-039 | A withholding liability is cleared only by remittance evidence and a certificate where the code requires one; partial remittance is rejected. | TAX | Remittance | ACP-E-020 |
| ACP-BR-040 | Input tax is computed from the effective tax code; the recoverable and non-recoverable portions must sum to the tax amount, and non-recoverable tax is added to the expense distribution. | TAX | Posting | ACP-E-022 |
| ACP-BR-041 | A reverse-charge tax code records recoverable input tax and an equal tax liability; the tax liability is cleared through the tax remittance process. | TAX | Posting | ACP-E-022 |
| ACP-BR-042 | A supplier advance requires approval within the configured advance limit and a purchase-order or contract reference. | PAY | Approval | ACP-E-023 |
| ACP-BR-043 | An advance or prepayment may be applied only up to its outstanding balance and the invoice outstanding amount, to the same supplier and currency. | PAY | Settlement | ACP-E-015 |
| ACP-BR-044 | A GR/IR accrual is posted at period end for received quantity not yet invoiced, valued at the configured basis, and reversed in the configured reversal period. | CLS | Close | ACP-E-002 |
| ACP-BR-045 | A GR/IR item is cleared by a matching invoice; price and quantity differences are posted to the configured variance purpose rather than to GR/IR. | CLS | Posting | ACP-E-007 |
| ACP-BR-046 | A supplier statement is reconciled when every line is matched or linked to a dispute; sign-off requires a zero difference or full dispute coverage. | CLS | Reconciliation | ACP-E-026 |
| ACP-BR-047 | The disputed amount of a document is excluded from payment proposals while the dispute is open. | PAY | Proposal | ACP-E-013 |
| ACP-BR-048 | A supplier block excludes the supplier, or the supplier site within the stated legal entity, from payment proposals until released. | PAY | Proposal | ACP-E-012 |
| ACP-BR-049 | Aging uses the configured bucket boundaries and classifies an item as current when the as-of date is on or before the due date. | CLS | Reporting | ACP-E-005 |
| ACP-BR-050 | Cash forecasting distinguishes expected payment dates from accounting due dates and states every assumption used. | CLS | Reporting | ACP-E-005 |
| ACP-BR-051 | Exchange rates are selected by configured rate type and date basis; a manual rate requires approval and is marked as such. | ALL | Posting, settlement | ACP-E-018 |
| ACP-BR-052 | Realized exchange differences are computed on the settled portion at the initial rate versus the settlement rate; the remaining open item keeps its original rate. | PAY | Settlement | ACP-E-018 |
| ACP-BR-053 | PDC issuance requires supplier eligibility, an approved payment, a cheque date not before the payment date, and a valid bank account. | PAY | Request | ACP-E-027 |
| ACP-BR-054 | PDC registration settles the supplier liability; a bounce or cancellation before clearing reopens it with a reversing journal. | PAY | Registration, bounce | ACP-E-027 |
| ACP-BR-055 | A capitalization candidate requires a fixed-asset line or flag, a valid asset class, a positive cost, and an in-service date. | INV | Posting | ACP-E-005 |
| ACP-BR-056 | Duplicate detection normalises invoice numbers and compares within the configured lookback; exact duplicates are blocked and near-duplicates are reviewed or blocked by score. | INV | Entry, proposal | ACP-E-003 |
| ACP-BR-057 | Statutory supplier reporting applies only to reportable categories and jurisdiction, excludes card payments and non-reportable amounts, and uses the threshold effective for the tax year. | TAX | Reporting | ACP-E-005 |
| ACP-BR-058 | A supplier bank-detail change requires an independent verification and a separate approval before activation. | ALL | Change | ACP-E-010 |
| ACP-BR-059 | New bank details are subject to the configured cooling-off period; an emergency payment before expiry requires dual authorisation by the Treasurer and Financial Controller. | PAY | Instruction | ACP-E-028 |
| ACP-BR-060 | Posted documents, audit entries, and allocation records are immutable; corrections are reversals or new records that reference the original. | ALL | Any | ACP-E-016 |
| ACP-BR-061 | Records are retained for the configured period by jurisdiction and record class; an active legal hold blocks disposition regardless of retention expiry. | ALL | Disposition | ACP-E-029 |

### 4.2 Calculation Rules

Every calculation states inputs, formula, rounding point and mode, sign convention, edge cases, and a
worked example. Rounding is half-up to the currency minor units unless stated otherwise. All amounts are
decimal strings. A **tolerance profile** is the effective combination of ACP-CFG-003 to ACP-CFG-006 for the
legal entity, supplier, item category, and document type; its version identifier is stored on the
`MatchResult` and referenced by the tolerance evaluation.

#### ACP-CALC-001 — Due dates from payment terms

**Inputs.** Term snapshot (basis, net days, end-of-month flag, cut-off day, non-working adjustment),
invoice date, receipt date, goods-receipt date, business calendar.

**Formula.**

```text
basis_date := date selected by due_date_basis
IF cutoff_day IS NOT NULL AND day(basis_date) > cutoff_day THEN
    basis_date := clamp_to_month(basis_date + 1 month)
IF end_of_month THEN
    basis_date := last_day_of_month(basis_date)
raw_due := basis_date + net_days
due_date := ADJUST_NON_WORKING(raw_due, non_working_adjustment, business_calendar)
discount_date := ADJUST_NON_WORKING(basis_date + discount_days, non_working_adjustment, calendar)
```

`ADJUST_NON_WORKING` moves forward to the next business day for `NEXT_BUSINESS_DAY`, backward to the
previous business day for `PREVIOUS_BUSINESS_DAY`, and returns the date unchanged for `NONE`.
`clamp_to_month` keeps the day-of-month but reduces it to the last day when the target month is shorter.

**Rounding.** None; dates are whole days. **Sign.** Not applicable.

**Worked example.** Invoice 2026-11-18, terms 2/10 net 30, end of month, cut-off 25, basis invoice date,
next-business-day adjustment, calendar with Saturday and Sunday non-working.
- Day 18 ≤ 25, so the basis month is November.
- End of month: basis date 2026-11-30.
- Due: 2026-11-30 + 30 = 2026-12-30, a Wednesday, unchanged.
- Discount: 2026-11-30 + 10 = 2026-12-10, a Thursday, unchanged.

**Edge cases.**
- Invoice on the 28th with cut-off 25: basis moves to December, end of month gives 2026-12-31, due
  2027-01-30 (Saturday) becomes 2027-02-01, discount 2027-01-10 (Sunday) becomes 2027-01-11.
- Leap year: invoice 2028-01-31 with net 30 and no end-of-month gives 2028-03-01 (February has 29 days).
- Missing calendar: the calculation is blocked; no silent fallback to calendar days.
- Cut-off day 31 effectively disables the cut-off for months with fewer than 31 days only when the
  invoice day cannot exceed the month length.

#### ACP-CALC-002 — Installment amounts and dates

**Inputs.** Gross amount, installment list (percent or fixed amount, days, months), basis date, currency
minor units.

**Formula.**

```text
FOR EACH installment i IN sequence:
    IF percent IS NOT NULL THEN raw_i := gross * percent_i / 100
    ELSE raw_i := fixed_amount_i
    amount_i := ROUND_HALF_UP(raw_i, MINOR_UNITS(currency))
amount_last := gross - SUM(amount_1 .. amount_n-1)
due_i := basis_date + days_i + months_i, with month arithmetic clamped to month end
```

**Rounding.** Each installment is rounded to minor units; the last installment absorbs the residual so
that `SUM(amount_i) = gross` exactly. **Sign.** Positive for invoices.

**Worked example.** Gross 1,000.00 USD, three equal installments at 30, 60, and 90 days from 2026-12-05.
- Raw each = 333.333...; first two round to 333.33; last = 1,000.00 − 666.66 = 333.34.
- Due dates: 2027-01-04, 2027-02-03, 2027-03-05.
- Sum 333.33 + 333.33 + 333.34 = 1,000.00.

**Edge cases.**
- Fixed amounts that sum to less than gross: the last installment absorbs the difference; if the last
  would become negative, the term is rejected.
- Month offset from 2026-01-31 plus one month gives 2026-02-28; from 2028-01-31 it gives 2028-02-29.
- Zero or negative installment: rejected with ACP-E-005.
- Single-installment term: one open item equal to gross.

#### ACP-CALC-003 — Early-payment discount

**Inputs.** Discount percent `d`, discount base (NET, NET_PLUS_RECOVERABLE_TAX, or GROSS), document gross,
settlement gross amount, discount date, settlement date. Function form used by algorithms:
`DISCOUNT(open_item, settlement_gross, settlement_date)`.

**Formula.**

```text
IF settlement_date > discount_date THEN discount := 0
ELSE
    fraction := settlement_gross / document_gross
    discount_base := selected basis amount
    discount := ROUND_HALF_UP(discount_base * d / 100 * fraction, MINOR_UNITS)
    discount := MIN(discount, discount_base * fraction)
payment := settlement_gross - discount
annualised_cost := (d / (100 - d)) * (365 / (net_days - discount_days))
```

**Rounding.** Discount rounded once, at the payment currency minor units, after applying the fraction.
**Sign.** Discount is a positive reduction of the payment.

**Worked example.** Net 4,000.00, tax 200.00, gross 4,200.00, terms 2/10 net 30, base NET, paid on the
discount date in full.
- Discount = 4,000.00 × 2% = 80.00; payment = 4,200.00 − 80.00 = 4,120.00.
- Partial payment of 2,100.00 gross (50%): fraction 0.5; discount = 4,000.00 × 2% × 0.5 = 40.00;
  payment = 2,100.00 − 40.00 = 2,060.00.
- Paid one day late: discount = 0; payment = 4,200.00; lost discount reported 80.00.
- Annualised cost of forgoing = (2 / 98) × (365 / 20) = 0.020408 × 18.25 = 37.24%.

**Edge cases.**
- Leap day in the discount period: calendar days are counted as elapsed days.
- Discount percent zero or absent: no discount, no discount date.
- Discount base including non-recoverable tax: configured basis `GROSS` applies the percentage to gross.
- Settlement amount greater than outstanding: rejected with ACP-E-015 before discount calculation.

#### ACP-CALC-004 — Match variance and tolerance evaluation

**Inputs.** Ordered quantity, cumulative received quantity, accepted quantity, invoiced quantity,
purchase-order unit price, invoice unit price, expected line net, invoice line net, expected invoice
total, invoice total, tolerance profile (quantity percent, price percent, amount percent and absolute,
total percent and absolute, negative-variance policy).

**Formula.**

```text
qty_var_pct    := (invoiced_qty - matched_qty) / matched_qty * 100
price_var_pct  := (invoice_unit_price - po_unit_price) / po_unit_price * 100
expected_net   := matched_qty * po_unit_price
amount_var     := invoice_line_net - expected_net
amount_tol     := MAX(line_amount_absolute, expected_net * line_amount_percent / 100)
total_var      := invoice_total - expected_total
total_tol      := MAX(total_absolute, expected_total * total_percent / 100)
qty_pass       := ABS(qty_var_pct) <= qty_tolerance_pct
price_pass     := ABS(price_var_pct) <= price_tolerance_pct
amount_pass    := ABS(amount_var) <= amount_tol
total_pass     := ABS(total_var) <= total_tol
line_pass      := qty_pass AND price_pass AND amount_pass
```

`matched_qty` is received quantity for three-way and accepted quantity for four-way. A negative variance
is evaluated symmetrically unless the tolerance profile sets `negative_variance_allowed` to false, in
which case any negative variance beyond zero fails.

**Rounding.** Variances are computed at full precision and compared unrounded; reported percentages are
rounded to four decimals. **Sign.** Positive variance means invoice exceeds the comparison basis.

**Worked example.** PO line: 100 units at 10.00 = 1,000.00. Receipt: 98 units. Invoice: 98 units at
10.20 = 999.60. Tolerances: quantity 2%, price 2%, line amount the greater of 5.00 or 1% of expected.
- `matched_qty` = 98; quantity variance = 0.00% → pass.
- Price variance = (10.20 − 10.00) / 10.00 = 2.00% → pass (equal to tolerance).
- Expected net = 98 × 10.00 = 980.00; amount variance = 999.60 − 980.00 = 19.60; tolerance
  = MAX(5.00, 9.80) = 9.80; 19.60 > 9.80 → fail.
- Overall line result = fail; disposition required.

Corrected invoice at 98 × 10.10 = 989.80: price variance 1.00% pass; amount variance 9.80, equal to the
9.80 tolerance → pass. Overall line result = pass.

**Edge cases.**
- Zero received quantity with a positive invoice quantity: quantity variance is undefined and treated as
  a failure (`FAIL_NO_RECEIPT`), not as infinity.
- Zero purchase-order price: price percentage cannot be computed; the absolute amount tolerance is used
  and the case is reported.
- Four-way match: accepted quantity 96, invoice 98 gives (98 − 96) / 96 = 2.0833%, which fails a 2%
  tolerance.
- Invoice total comparison is performed in transaction currency, like line comparisons; approval thresholds
  are evaluated separately in functional currency.

#### ACP-CALC-005 — Withholding tax

**Inputs.** Withholding code (basis, rate, threshold, threshold basis, excess-only flag, reduced rate,
certificate), document net, gross, and taxable base, cumulative year-to-date base, payment amount. Function
form used by algorithms: `WITHHOLDING(open_item, payment_date)`.

**Formula.**

```text
base := NET ? net_amount : (GROSS ? gross_amount : taxable_base)
IF threshold_basis = PER_INVOICE THEN
    IF base < threshold THEN taxable := 0 ELSE taxable := base
ELSE
    cumulative := ytd_base + base
    IF cumulative <= threshold THEN taxable := 0
    ELSE IF excess_only THEN taxable := MIN(base, cumulative - threshold)
    ELSE taxable := base
rate_applied := certificate_valid AND reduced_rate IS NOT NULL ? reduced_rate : rate
wht := ROUND_HALF_UP(taxable * rate_applied / 100, MINOR_UNITS(payment_currency))
```

**Rounding.** Once, at the payment currency minor units. **Sign.** Positive deduction from the supplier
payment and positive liability.

**Worked example.** Invoice net 8,000.00, tax 400.00, gross 8,400.00, code basis NET, rate 2%, threshold
1,000.00 per invoice, withholding at payment.
- Base 8,000.00 ≥ 1,000.00; withholding = 8,000.00 × 2% = 160.00; supplier receives
  8,400.00 − 160.00 = 8,240.00.
- Reduced rate 1% with a valid certificate: withholding = 80.00; supplier receives 8,320.00.
- Net 900.00 below threshold: withholding 0.00.
- Cumulative: prior YTD 9,600.00, new base 600.00, threshold 10,000.00, excess-only: taxable
  = 10,200.00 − 10,000.00 = 200.00; withholding = 4.00.

**Edge cases.**
- Withholding at invoice reduces the payable at posting; withholding at payment reduces the cash payment.
- If withholding was already recorded at invoice, the payment calculation returns zero for that document
  and does not deduct it a second time.
- A partial payment with withholding at payment uses the settled gross portion as its base; cumulative
  thresholds still use the document base once, not once per partial payment.
- Rate change mid-year: the rate effective on the withholding date applies; prior lines are not restated.
- Rounding of 8,333.33 × 2% = 166.6666 becomes 166.67.
- Certificate expired: the standard rate applies and the exception is reported.

#### ACP-CALC-006 — Realized exchange difference on settlement

**Inputs.** Transaction-currency settled amount, initial rate (functional per transaction unit),
settlement rate, functional currency minor units, original functional carrying amount.

**Formula.**

```text
initial_functional_settled := ROUND_HALF_UP(settled_txn * initial_rate, MINOR_UNITS(functional))
settlement_functional      := ROUND_HALF_UP(settled_txn * settlement_rate, MINOR_UNITS(functional))
fx := initial_functional_settled - settlement_functional
remaining_carrying := original_functional - initial_functional_settled
```

Positive `fx` is a gain (the liability cost less than carrying); negative is a loss. The gain is credited
to `FX_GAIN_REALIZED`; the loss is debited to `FX_LOSS_REALIZED`.

**Rounding.** Each functional amount is rounded to functional minor units once; the difference is the
difference of the rounded amounts, so the journal balances exactly. **Sign.** Positive = gain.

**Worked example.** Invoice EUR 1,000.00, functional USD, initial rate 1.1000 → USD 1,100.00.
- Payment 1: EUR 400.00 at 1.1500. Initial functional 400 × 1.1000 = 440.00; settlement 400 × 1.1500 =
  460.00; FX = 440.00 − 460.00 = −20.00 (loss). Remaining carrying = 1,100.00 − 440.00 = 660.00.
- Payment 2: EUR 600.00 at 1.0800. Initial functional 600 × 1.1000 = 660.00; settlement 600 × 1.0800 =
  648.00; FX = 660.00 − 648.00 = +12.00 (gain).
- Net FX = −20.00 + 12.00 = −8.00; total cash 1,108.00 against initial 1,100.00 → loss 8.00. The two
  independent calculations agree.

**Edge cases.**
- Settlement at the initial rate: FX = 0 and no FX journal line.
- Partial settlement: only the settled portion is re-measured; the remaining open item keeps the initial
  rate.
- Discount taken in a foreign currency: the discount reduces the transaction amount settled first, then
  FX is computed on the net amount.
- Rate inversion: if the published rate is functional-to-transaction, invert to 12 decimals, record the
  inversion, and then apply the formula.

#### ACP-CALC-007 — Aging buckets and net aging

**Inputs.** Open items (original, outstanding, due date, currency), as-of date, bucket boundaries,
unapplied credits and prepayments, net-aging policy.

**Formula.**

```text
days_overdue := as_of_date - due_date
IF days_overdue <= 0 THEN bucket := CURRENT
ELSE bucket := first bucket whose upper bound >= days_overdue
gross_bucket_total := SUM(outstanding for items in bucket)
IF net_aging THEN
    FOR EACH credit in ascending document date:
        apply credit to the oldest overdue bucket with remaining gross first
    net_bucket_total := gross_bucket_total - credits_applied_to_bucket
```

**Rounding.** Currency minor units; bucket totals sum exactly to the open-item total. **Sign.** Positive
balances are payables; credits reduce them.

**Worked example.** As of 2026-12-31, USD items: A 1,200.00 due 2026-12-20; B 800.00 due 2026-11-15;
C 2,500.00 due 2026-09-30; D 450.00 due 2026-12-31; E 300.00 due 2027-01-15. Credit note 500.00 and
prepayment 250.00.
- Days overdue: A 11, B 46, C 92, D 0, E −15.
- Gross buckets: current 750.00 (D 450 + E 300); 1–30 1,200.00; 31–60 800.00; 61–90 0.00;
  91–120 2,500.00; over 120 0.00. Total 5,250.00.
- Net aging applies 500.00 to C (oldest overdue) and 250.00 to B: C 2,000.00, B 550.00.
- Net buckets: current 750.00; 1–30 1,200.00; 31–60 550.00; 61–90 0.00; 91–120 2,000.00; over 120 0.00.
  Total 4,500.00, equal to 5,250.00 − 750.00 credits.

**Edge cases.**
- Due date equal to the as-of date: current, not overdue.
- Future-dated invoice: current.
- Credit larger than all overdue buckets: the excess reduces the current bucket; if still excess, it is
  shown as an unapplied credit, never as a negative payable.
- Multiple currencies: buckets are produced per currency and never combined without conversion.

#### ACP-CALC-008 — Input tax and recoverable amount

**Inputs.** Taxable base, tax rate, recoverable percent, rounding basis (line or document), reverse-charge
flag.

**Formula.**

```text
IF rounding_basis = LINE THEN
    tax_i := ROUND_HALF_UP(base_i * rate_i / 100, MINOR_UNITS)
    tax := SUM(tax_i)
ELSE
    tax := ROUND_HALF_UP(SUM(base_i * rate_i / 100), MINOR_UNITS)
recoverable := ROUND_HALF_UP(tax * recoverable_percent / 100, MINOR_UNITS)
non_recoverable := tax - recoverable
IF reverse_charge THEN
    input_tax_recoverable := recoverable
    reverse_charge_liability := tax
```

**Rounding.** Per line or per document according to the tax code; recoverable rounded once and the
non-recoverable portion takes the residual. **Sign.** Positive tax and positive liability. For a
reverse-charge line the supplier payable is unchanged: the tax is self-assessed, recorded as recoverable
input tax and an equal tax liability, and is not added to the invoice gross.

**Worked example.** Base 10,000.00, rate 5%, recoverable 80%.
- Tax = 500.00; recoverable = 400.00; non-recoverable = 100.00.
- Expense distribution = 10,000.00 + 100.00 = 10,100.00; input tax = 400.00; payable = 10,500.00.

**Edge cases.**
- Recoverable 100%: non-recoverable 0.00.
- Recoverable 0%: all tax added to expense; no input-tax line.
- Multiple tax lines in different jurisdictions: each is calculated and rounded separately.
- Reverse charge on 1,000.00 at 20%: input tax 200.00 and reverse-charge liability 200.00.
- Tax amount that rounds to zero on a small base: recorded as 0.00 with the tax code retained.

#### ACP-CALC-009 — GR/IR accrual

**Inputs.** Purchase-order line, cumulative received quantity, cumulative invoiced quantity, already
accrued quantity, valuation basis (`PO_PRICE` or `RECEIPT_VALUE`), currency.

**Formula.**

```text
open_qty := received_qty - invoiced_qty - accrued_qty
IF open_qty <= 0 THEN accrual := 0
ELSE accrual := ROUND_HALF_UP(open_qty * unit_value, MINOR_UNITS)
```

`unit_value` is the purchase-order unit price for `PO_PRICE`, or the receipt line value divided by
received quantity for `RECEIPT_VALUE`.

**Rounding.** Once, at document currency minor units. **Sign.** Positive accrual debits expense or
inventory and credits GR/IR.

**Worked example.** Receipt of 500 units at 12.00 with no invoice: open quantity 500; accrual
= 500 × 12.00 = 6,000.00. If 400 units are invoiced before close, open quantity = 100 and accrual
= 1,200.00.

**Edge cases.**
- Received quantity less than invoiced: no accrual; the difference is an invoiced-not-received item.
- Receipt reversed before close: excluded.
- Zero-value receipt: no accrual, but the quantity remains visible for matching.
- Foreign-currency purchase order: accrual converted at the close rate and disclosed.

#### ACP-CALC-010 — Duplicate similarity score

**Inputs.** Candidate invoice and prior invoices within the configured lookback: supplier, normalised
invoice number, amount, document date, currency, purchase-order reference, description, line items.

**Formula.**

```text
score := 0
score += 0.25 IF supplier_id matches
score += 0.20 IF amount matches exactly
       ELSE 0.15 IF ABS(amount diff) / prior amount <= 0.01
       ELSE 0.08 IF ABS(amount diff) / prior amount <= 0.05
score += 0.15 IF ABS(date diff) <= 7 days
       ELSE 0.08 IF ABS(date diff) <= 30 days
score += 0.20 IF normalised_number_similarity >= 0.90
       ELSE 0.10 IF normalised_number_similarity >= 0.70
score += 0.10 IF purchase_order_reference matches
score += 0.05 IF currency matches
score += 0.05 IF description similarity >= 0.80
normalised_number_similarity := 1 - edit_distance(a, b) / MAX(length(a), length(b))
```

**Rounding.** Score rounded to four decimals for reporting; the unrounded value is used for threshold
comparison. **Sign.** Not applicable.

**Worked example.**
- Candidate "INV-0045" for 4,999.50 on 2026-12-05 against prior "INV45" for 5,000.00 on 2026-12-02,
  same supplier, same PO, same currency, similar description: 0.25 + 0.15 + 0.15 + 0.20 + 0.10 + 0.05
  + 0.05 = 0.95 → above a 0.90 block threshold.
- Recurring rent: same supplier (0.25), exact amount (0.20), 30 days apart (0.08), different number (0),
  no PO (0), same currency (0.05), similar description (0.05) = 0.63 → below a 0.75 review threshold.
- Different amount by 10%, 40 days apart, different number: 0.25 + 0 + 0 + 0 + 0 + 0.05 + 0 = 0.30.

**Edge cases.**
- Empty normalized number: similarity is 0 for both; no block on number alone.
- Supplier duplicated in master data: supplier match is by identifier, so a duplicate master record
  lowers the score; the report flags such cases.
- Credit note and replacement invoice in a short window: the credit is scored against the invoice to
  avoid a false duplicate.
- Lookback shorter than the recurrence cycle: recurring invoices are not blocked by amount alone.

#### ACP-CALC-011 — Statutory supplier reporting accumulation

**Inputs.** Settled payments, credit notes, supplier reporting profile, reportable category mapping,
exclusions, threshold and effective date, tax year.

**Formula.**

```text
reportable := 0
FOR EACH settled payment IN tax_year WHERE supplier matches:
    IF category is reportable AND payment_method NOT IN (CARD, THIRD_PARTY_NETWORK) THEN
        reportable := reportable + payment_amount
FOR EACH credit note IN tax_year WHERE supplier matches:
    reportable := reportable - credit_note_amount
IF reportable >= threshold_effective_for_tax_year THEN supplier is reportable
```

**Rounding.** Currency minor units; totals by supplier and category. **Sign.** Positive reportable amount.

**Worked example.** US supplier, 2026: reportable services 1,500.00 and rent 700.00; threshold 2,000.00
for tax years beginning after 2025. Reportable = 2,200.00 → report. If only services 1,500.00 →
below threshold, excluded. A 1,000.00 card payment is excluded because the card processor reports it.

**Edge cases.**
- Threshold changes by tax year: the effective threshold for the year is used; prior years are not
  restated.
- Refunded payments: a supplier refund reduces the reportable amount in the year of the refund.
- Joint payees: the configured allocation rule determines each payee's share.
- Foreign supplier with no US tax identifier: reported in the exception list, not silently omitted.

#### ACP-CALC-012 — Cash requirement forecast

**Inputs.** Open items, due dates, discount dates and amounts, confirmed proposals, holds and blocks,
supplier payment behaviour, forecast horizon, payment calendar.

**Formula.**

```text
FOR EACH open item with expected_payment_date IN horizon:
    expected := outstanding
    IF discount will be taken AND expected_payment_date <= discount_date THEN
        expected := expected - discount_amount
    expected := expected - confirmed_proposal_amount_already_scheduled
    forecast[date, currency, legal_entity] += expected
```

**Rounding.** Currency minor units; forecast totals reconcile to the open-item total less excluded
blocked items. **Sign.** Positive cash outflow.

**Worked example.** As of 2026-12-06, USD: invoice 1,200.00 due 2026-12-10 with a 24.00 discount if paid
by 2026-12-08; invoice 800.00 due 2026-12-20; invoice 500.00 due 2027-01-15. Forecast for 30 days with
discounts taken: December = (1,200.00 − 24.00) + 800.00 = 1,976.00; January = 500.00.

**Edge cases.**
- Proposal already scheduled: not counted twice.
- Supplier block: excluded from expected outflow but shown as blocked exposure.
- Discount date before forecast start: discount is no longer available.
- Multiple currencies: forecast per currency; no conversion without a stated rate.

### 4.3 Validation Rules

| Validation | Condition | Error |
|---|---|---|
| Supplier state | Supplier status must be `Active`; a `Blocked` supplier may be captured only with ACP Supervisor approval and is immediately payment-blocked. | ACP-E-001 |
| Legal entity state | Legal entity must be active and have an open or soft-closed period for the posting date. | ACP-E-001, ACP-E-002 |
| Document number | Supplier invoice number is mandatory and at least one alphanumeric character after normalisation. | ACP-E-003 |
| Arithmetic | `ABS(gross − (net + tax)) <= tolerance`; tax lines sum to tax; lines sum to net. | ACP-E-004 |
| Lines and distributions | At least one line; each line has at least one distribution; distribution total equals line net plus non-recoverable tax. | ACP-E-005 |
| Dimensions | Every account that requires a dimension has a value effective on the posting date. | ACP-E-005 |
| Evidence | At least one evidence reference for capture; debit notes and bank-detail changes require specific evidence. | ACP-E-005 |
| Credit reference | Referenced invoice must exist, be posted, and have the same supplier and currency. | ACP-E-017 |
| Match completeness | No approval while a match exception lacks disposition. | ACP-E-007 |
| Tolerance | Every failed check must be within the forced-match authority or resolved. | ACP-E-008, ACP-E-011 |
| Approval | Required steps complete in sequence; approver authorised for amount and dimension. | ACP-E-011 |
| Segregation | Actor must not hold conflicting capabilities for the action. | ACP-E-010 |
| Holds and blocks | No active invoice hold or supplier payment block for payment selection. | ACP-E-012, ACP-E-013 |
| Currency | Document, payment, allocation, and offset currencies must agree unless a defined conversion step applies. | ACP-E-017 |
| Rate | Rate present, effective on the rate date, and approved when manual. | ACP-E-018 |
| Amount limits | Allocation ≤ outstanding; payment ≤ approved proposal; refund ≤ credit balance; write-off ≤ authority. | ACP-E-015, ACP-E-024, ACP-E-025 |
| Tax codes | Tax and withholding codes effective on the document date and applicable to the jurisdiction. | ACP-E-020, ACP-E-022 |
| Bank details | Supplier bank details verified, active, and past cooling-off; organisation bank account active. | ACP-E-028, ACP-E-031 |
| Period | Posting and payment dates in an open or authorised soft-closed period. | ACP-E-002 |
| Immutability | Posted documents and allocations are not editable; transitions must follow the state machine. | ACP-E-016 |

### 4.4 Error Catalog

Errors are business outcomes with a business message and a recovery path. They are grouped by capability.
Each error belongs to one canonical class: capture and matching errors are `VALIDATION`, `DUPLICATE`,
`MATCH`, or `POLICY`; payment errors are `POLICY`, `APPROVAL`, `FUNDS`, or `DEPENDENCY`; tax and close
errors are `PERIOD`, `COMPLIANCE`, or `RECONCILIATION`. The class determines the expected recovery
pattern, not a technical mechanism.

#### Capture and matching

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| ACP-E-001 | Supplier, counterparty, or legal entity is inactive, blocked, or missing | "The supplier or legal entity is not available for this document." | Select an active supplier or obtain master-data correction. |
| ACP-E-003 | Supplier invoice number already exists for the supplier and fiscal year after normalisation | "This invoice number already exists for this supplier and year." | Open the existing invoice or correct the number and evidence. |
| ACP-E-004 | Gross does not equal net plus tax within tolerance | "Invoice totals do not agree; net plus tax differs from gross by more than the allowed rounding." | Correct the invoice amounts or record the supplier rounding difference. |
| ACP-E-005 | Mandatory data missing or unbalanced: lines, distributions, dimensions, evidence, installment percentages, cheque date, asset class | "Required invoice information is missing or does not balance." | Complete the missing data; the message names the failing element. |
| ACP-E-006 | Near-duplicate score requires review and no disposition is recorded | "A similar invoice exists and must be reviewed before this one proceeds." | Review the candidate, record unique or duplicate disposition. |
| ACP-E-007 | Match exception unresolved | "The invoice cannot proceed while a matching difference is unresolved." | Resolve, force with authority, return to supplier, or cancel. |
| ACP-E-008 | Variance exceeds the effective tolerance | "The variance exceeds the allowed tolerance for this supplier or item." | Correct the invoice, obtain a credit, or force with higher authority. |
| ACP-E-009 | Purchase order or receipt evidence is missing for a matching-required invoice | "The purchase order or receipt needed for matching is not available." | Link the correct document or use the approved non-PO procedure. |
| ACP-E-010 | Segregation-of-duties conflict | "You cannot perform this action on a document you captured, approved, or requested." | Assign the action to another authorised actor. |
| ACP-E-011 | Approval authority, limit, sequence, or release authority is invalid | "The approval does not satisfy the policy for this amount or responsibility." | Route to the correct approver or raise the authority. |
| ACP-E-012 | Supplier payment block is active | "The supplier is blocked for payment." | Resolve the block or obtain authorised release. |
| ACP-E-013 | Invoice hold or open dispute prevents payment | "This invoice is on hold or disputed and cannot be selected for payment." | Release the hold or resolve the dispute. |

#### Payment

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| ACP-E-014 | Duplicate payment detected for the same open item or payment reference | "A payment for this item already exists; a duplicate is not allowed." | Open the existing payment or record an approved override with evidence. |
| ACP-E-015 | Allocation or payment exceeds outstanding, is negative, or the transition is not permitted | "The amount or status change is not valid for this document." | Correct the amount or follow the permitted lifecycle. |
| ACP-E-016 | Document, payment, or allocation is posted, settled, or otherwise immutable | "This record is final and cannot be changed." | Reverse and re-enter with a new document. |
| ACP-E-017 | Currency mismatch between document, payment, credit, advance, or offset | "The currencies of the documents do not match." | Use a document in the same currency or a defined conversion step. |
| ACP-E-018 | Exchange rate missing, stale, or unapproved | "No valid exchange rate is available for this date and currency." | Publish a rate or enter and approve a manual rate. |
| ACP-E-020 | Withholding certificate invalid or remittance does not match the liability | "The withholding certificate or remittance does not match the recorded liability." | Correct the certificate or remit the full liability. |
| ACP-E-021 | Discount decision invalid or recorded after the discount date | "The discount date has passed or the decision is not permitted." | Record the discount as lost and pay the full amount. |
| ACP-E-023 | Advance not permitted, missing reference, or above the approved limit | "The advance exceeds the approved limit or lacks a valid reference." | Reduce the advance, obtain approval, or add the reference. |
| ACP-E-024 | Overpayment or refund exceeds the on-account balance or is not approved | "The refund exceeds the available credit or is not authorised." | Reduce the refund or obtain approval. |
| ACP-E-025 | Write-off exceeds authority, limit, or permitted reason | "The write-off is outside your authority or the permitted reasons." | Route to a higher authority or choose a permitted reason. |
| ACP-E-026 | Statement cannot be reconciled or is already signed off | "The statement still has unexplained differences or is closed." | Resolve differences or reopen with authority. |
| ACP-E-027 | Post-dated cheque not allowed or cheque date invalid | "A post-dated cheque is not permitted for this supplier or date." | Choose another payment method or correct the cheque date. |
| ACP-E-028 | Supplier bank details unverified, inactive, or within cooling-off | "Payments to this bank account are not yet authorised." | Complete verification and cooling-off or use emergency dual authorisation. |
| ACP-E-029 | Legal hold or retention period blocks disposition | "These records are on legal hold or must be retained." | Release the hold or wait for retention expiry. |
| ACP-E-030 | Proposal or open item is locked or reserved by another run | "This item is already part of another payment run." | Use the existing run or cancel it first. |
| ACP-E-031 | Organisation bank account inactive, closed, or not in the payment currency | "The selected bank account cannot be used for this payment." | Select another active account in the same currency. |

#### Tax, close, and audit

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| ACP-E-002 | Period is closed or not open for the posting or payment date | "The accounting period does not accept this posting." | Change the date or obtain period authority. |
| ACP-E-022 | Tax code missing, expired, or not applicable | "The tax code is not valid for this document date or jurisdiction." | Select an effective tax code or obtain tax review. |

---

## 5. Algorithms

Algorithms are written in neutral pseudocode. Keywords are uppercase. `ROUND_HALF_UP(x, c)` rounds to
`c` decimal places, ties away from zero. `MINOR_UNITS(currency)` is the ISO 4217 scale. Money values
carry their currency; adding different currencies is an error. Every algorithm states its rounding
points and error behaviour. Where an algorithm computes a monetary amount directly, it rounds once at the
target currency minor units with half-up; where it invokes a calculation rule, that rule's rounding point
applies. Comparisons of variances and thresholds use unrounded values unless a step states otherwise.

### 5.1 ACP-ALG-001 — Evaluate duplicate and near-duplicate candidates

```text
ALGORITHM ACP-ALG-001 — Evaluate duplicate and near-duplicate candidates

INPUT:
  candidate: SupplierInvoice
  history: list<SupplierInvoice>          // non-cancelled, within lookback_days
  config: {review_threshold, block_threshold, lookback_days, weights}
OUTPUT:
  assessment: {exact_duplicate: bool, best_match_id: uuid, score: decimal(5,4),
               decision: enum(NONE|REVIEW|BLOCKED)}
PRECONDITIONS:
  - candidate.supplier_id IS NOT NULL
  - candidate.supplier_invoice_number is not empty
POSTCONDITIONS:
  - exact_duplicate = true implies decision = BLOCKED
  - decision = REVIEW implies review_threshold <= score < block_threshold
  - decision = BLOCKED implies score >= block_threshold OR exact_duplicate
NOTES:
  - FISCAL_YEAR(date) returns the fiscal year from the legal entity's fiscal calendar.
  - PO_REFERENCE(invoice) returns the set of purchase-order references carried by the invoice lines.

STEPS:
  1. LET key := NORMALISE(candidate.supplier_invoice_number)
     // uppercase, remove non-alphanumeric, remove leading zeros
  2. FOR EACH prior IN history WHERE prior.supplier_id = candidate.supplier_id:
       LET prior_key := NORMALISE(prior.supplier_invoice_number)
       IF prior_key = key AND FISCAL_YEAR(prior.invoice_date) = FISCAL_YEAR(candidate.invoice_date) THEN
           RETURN {exact_duplicate: true, best_match_id: prior.invoice_id,
                   score: 1.0000, decision: BLOCKED}
  3. LET best := 0
     LET best_id := NULL
  4. FOR EACH prior IN history WHERE prior.supplier_id = candidate.supplier_id:
       LET s := 0
       s := s + 0.25
       LET amount_diff := ABS(candidate.gross_amount.amount - prior.gross_amount.amount)
       IF amount_diff = 0 THEN s := s + 0.20
       ELSE IF amount_diff / prior.gross_amount.amount <= 0.01 THEN s := s + 0.15
       ELSE IF amount_diff / prior.gross_amount.amount <= 0.05 THEN s := s + 0.08
       LET day_diff := ABS(candidate.invoice_date - prior.invoice_date)
       IF day_diff <= 7 THEN s := s + 0.15
       ELSE IF day_diff <= 30 THEN s := s + 0.08
       LET number_sim := 1 - EDIT_DISTANCE(key, prior_key) / MAX(LENGTH(key), LENGTH(prior_key))
       IF number_sim >= 0.90 THEN s := s + 0.20
       ELSE IF number_sim >= 0.70 THEN s := s + 0.10
       IF PO_REFERENCE(candidate) = PO_REFERENCE(prior)
          AND PO_REFERENCE(candidate) IS NOT NULL THEN s := s + 0.10
       IF candidate.currency = prior.currency THEN s := s + 0.05
       IF DESCRIPTION_SIMILARITY(candidate, prior) >= 0.80 THEN s := s + 0.05
       IF s > best THEN best := s; best_id := prior.invoice_id
  5. LET decision := NONE
     IF best >= config.block_threshold THEN decision := BLOCKED
     ELSE IF best >= config.review_threshold THEN decision := REVIEW
  6. RETURN {exact_duplicate: false, best_match_id: best_id,
             score: ROUND_HALF_UP(best, 4), decision: decision}

ERRORS:
  - ACP-E-003 if the exact key already exists (raised by the calling capture step)
  - ACP-E-006 if decision = REVIEW and no disposition is recorded before submission
```

**Worked example.** Candidate "INV-0045" for 4,999.50 on 2026-12-05, same supplier and PO as prior
"INV45" for 5,000.00 on 2026-12-02, same currency, similar description. Normalised keys are both "INV45"
but the numbers differ in raw form; the exact key check compares normalised values, so if the prior
invoice is in the same fiscal year the algorithm returns `BLOCKED` at step 2. If the prior invoice is in a
different fiscal year, scoring applies: 0.25 supplier + 0.15 amount within 1% + 0.15 date within 7 days
+ 0.20 number similarity 1.00 + 0.10 same PO + 0.05 same currency + 0.05 description = 0.95, which is at
or above a 0.90 block threshold.

### 5.2 ACP-ALG-002 — Match an invoice and evaluate exceptions

```text
ALGORITHM ACP-ALG-002 — Match an invoice and evaluate exceptions

INPUT:
  invoice: SupplierInvoice
  purchase_order: PurchaseOrderView
  receipts: list<GoodsReceiptView>
  match_type: enum(TWO_WAY|THREE_WAY|FOUR_WAY)
  tolerances: ToleranceProfile
OUTPUT:
  match: MatchResult
PRECONDITIONS:
  - invoice.match_required <> NONE
  - purchase_order.supplier_id = invoice.supplier_id
  - purchase_order.currency = invoice.currency
POSTCONDITIONS:
  - every invoice line has one line result
  - match.status = MATCHED iff exception_count = 0
  - match.status = EXCEPTION iff exception_count > 0

STEPS:
  1. LET lines := []
     LET exceptions := 0
  2. FOR EACH invoice_line IN invoice.lines ORDER BY line_no:
       LET po_line := FIND purchase_order.lines WHERE id = invoice_line.purchase_order_line_id
       IF po_line IS NULL THEN RAISE ACP-E-009
       LET matched_qty :=
           IF match_type = THREE_WAY THEN SUM(receipts.received_qty for po_line, not reversed)
           ELSE IF match_type = FOUR_WAY THEN SUM(receipts.accepted_qty for po_line, not reversed)
           ELSE po_line.ordered_qty
       LET qty_var := (invoice_line.quantity - matched_qty) / matched_qty * 100
       LET price_var := (invoice_line.unit_price.amount - po_line.unit_price.amount)
                        / po_line.unit_price.amount * 100
       LET expected_net := matched_qty * po_line.unit_price.amount
       LET amount_var := invoice_line.net_amount.amount - expected_net
       LET amount_tol := MAX(tolerances.line_amount_absolute,
                             expected_net * tolerances.line_amount_percent / 100)
       LET qty_result := PASS IF ABS(qty_var) <= tolerances.quantity_percent ELSE FAIL
       LET price_result := PASS IF ABS(price_var) <= tolerances.price_percent ELSE FAIL
       LET amount_result := PASS IF ABS(amount_var) <= amount_tol ELSE FAIL
       IF tolerances.negative_variance_allowed = false AND
          (qty_var < 0 OR price_var < 0 OR amount_var < 0) THEN
           mark the corresponding result FAIL
       APPEND {po_line, matched_qty, qty_var, price_var, expected_net, amount_var,
               qty_result, price_result, amount_result} TO lines
       IF qty_result = FAIL OR price_result = FAIL OR amount_result = FAIL THEN
           exceptions := exceptions + 1
  3. LET expected_total := SUM(lines.expected_net) + SUM(EXPECTED_TAX(lines))
     // EXPECTED_TAX uses the purchase-order tax code and the invoice tax basis
     LET total_var := invoice.gross_amount.amount - expected_total
     LET total_tol := MAX(tolerances.total_absolute,
                          expected_total * tolerances.total_percent / 100)
     IF ABS(total_var) > total_tol THEN exceptions := exceptions + 1
  4. LET status := IF exceptions = 0 THEN MATCHED ELSE EXCEPTION
  5. RETURN MatchResult{lines, exception_count: exceptions, status: status,
                        disposition: NONE, tolerance_profile_id: tolerances.id}

ERRORS:
  - ACP-E-009 if a purchase-order or receipt line cannot be found
  - ACP-E-008 if the caller attempts to approve with status = EXCEPTION
  - ACP-E-007 if the invoice is submitted without a completed match result
```

**Worked example.** PO line 100 units at 10.00; receipt 98; invoice 98 at 10.20; tolerances quantity 2%,
price 2%, line amount greater of 5.00 or 1%. Quantity variance 0.00% passes; price variance 2.00% passes;
expected net 980.00; amount variance 19.60; tolerance 9.80; amount fails. Exception count 1; status
`EXCEPTION`. A corrected invoice at 98 × 10.10 = 989.80 gives price variance 1.00% and amount variance
9.80, exactly at tolerance; status `MATCHED`.

### 5.3 ACP-ALG-003 — Build a payment proposal

```text
ALGORITHM ACP-ALG-003 — Build a payment proposal

INPUT:
  legal_entity_id, currency, payment_date, pay_through_date, payment_method
  strategy: enum(DUE_DATE|DISCOUNT_DATE|OLDEST_FIRST|MANUAL)
  scope: list<supplier_id> or ALL
  config: {min_payment, min_remaining, partial_allowed, take_discounts, duplicate_window}
  open_items: list<SupplierOpenItem>
  credits: list<SupplierOpenItem>          // credit notes and unapplied credits
  prepayments: list<Prepayment>            // paid and outstanding
  netting_confirmations: list<object>      // confirmed offsets: {supplier_id, currency, confirmed_amount}
  proposals_in_flight: list<PaymentProposal>
OUTPUT:
  proposal: PaymentProposal
PRECONDITIONS:
  - payment_date period is Open
  - at least one eligible supplier has verified bank details for the method
POSTCONDITIONS:
  - SUM(proposal lines net_payment) = proposal.totals.net_payment_amount
  - every unselected item has an exclusion reason
  - no item reserved by a locked proposal is selected

STEPS:
  1. LET eligible := []
     FOR EACH item IN open_items:
       IF item.status NOT IN (Open, PartiallySettled) THEN EXCLUDE "NOT_OPEN"
       ELSE IF item.currency <> currency THEN EXCLUDE "CURRENCY"
       ELSE IF item.supplier_id NOT IN scope THEN EXCLUDE "SCOPE"
       ELSE IF HAS_ACTIVE_HOLD(item) THEN EXCLUDE "INVOICE_HOLD"
       ELSE IF HAS_ACTIVE_SUPPLIER_BLOCK(item.supplier_id) THEN EXCLUDE "SUPPLIER_BLOCK"
       ELSE IF IS_DISPUTED(item) THEN EXCLUDE "DISPUTED"
       ELSE IF IS_RESERVED(item, proposals_in_flight) THEN EXCLUDE "RESERVED"
       ELSE IF item.due_date > pay_through_date
               AND (item.discount_date IS NULL OR item.discount_date > pay_through_date)
       THEN EXCLUDE "BEYOND_PAY_THROUGH"
       ELSE IF NOT BANK_DETAILS_VERIFIED(item.supplier_id, payment_method) THEN
            EXCLUDE "BANK_DETAIL_UNVERIFIED"
       ELSE APPEND item TO eligible
  2. GROUP eligible BY supplier_id, payment_method, bank_account_id
  3. LET proposal := new PaymentProposal{status: Draft, totals: zero}
  4. FOR EACH group IN deterministic order BY supplier_id:
       LET line := new ProposalLine{supplier_id, method, bank_account_id}
       LET ordered := ORDER group BY
            strategy = DUE_DATE ? due_date
          : strategy = DISCOUNT_DATE ? discount_date
          : strategy = OLDEST_FIRST ? document_date
          : manual_order
       FOR EACH item IN ordered:
           LET gross := item.outstanding_amount
           LET discount := 0
           IF item.discount_date IS NOT NULL AND payment_date <= item.discount_date
              AND config.take_discounts THEN
                discount := ACP-CALC-003(gross, item)
           LET credit_applied := 0
           LET advance_applied := 0
           // credits and advances are applied by ACP-ALG-004 before disbursement
           LET withholding := ACP-CALC-005(item, payment_date)
           LET net := gross - discount - withholding - credit_applied - advance_applied
           IF net < 0 THEN RAISE ACP-E-015
           IF net = 0 THEN CONTINUE          // fully offset; no disbursement line
           IF net < config.min_payment AND item.outstanding_amount >= config.min_payment THEN
                EXCLUDE item WITH "BELOW_MIN_PAYMENT"
           ELSE IF net < item.outstanding_amount
                   AND NOT config.partial_allowed THEN
                LET net := item.outstanding_amount
           ELSE IF net < item.outstanding_amount
                   AND (item.outstanding_amount - net) < config.min_remaining THEN
                LET net := item.outstanding_amount
           line.gross_amount += gross
           line.discount_taken += discount
           line.withholding_amount += withholding
           line.credits_applied += credit_applied
           line.advances_applied += advance_applied
           line.net_payment += net
           APPEND item TO line.open_item_ids
       IF line.net_payment = 0 THEN CONTINUE
       APPEND line TO proposal.lines
  4b. LET allocations := ACP-ALG-004(proposal.lines, credits, prepayments, netting_confirmations)
      FOR EACH line IN proposal.lines:
          line.net_payment := line.gross_amount - line.discount_taken
                              - line.withholding_amount - line.credits_applied
                              - line.advances_applied
      REMOVE lines WHERE net_payment = 0
  5. LET proposal.totals.gross_amount := SUM(lines.gross_amount)
     proposal.totals.discount_amount := SUM(lines.discount_taken)
     proposal.totals.withholding_amount := SUM(lines.withholding_amount)
     proposal.totals.credits_applied := SUM(lines.credits_applied)
     proposal.totals.advances_applied := SUM(lines.advances_applied)
     proposal.totals.payment_count := COUNT(lines)
  6. CHECK proposal.totals.net_payment_amount =
            gross - discount - withholding - credits - advances
  7. RETURN proposal

ERRORS:
  - ACP-E-002 if the payment period is closed
  - ACP-E-030 if an item is reserved by a locked run
  - ACP-E-017 if a credit or advance currency differs
  - ACP-E-015 if a net payment would be negative
```

**Worked example.** Run date 2026-12-06, pay-through 2026-12-20, USD, take discounts. Invoices: 1,200.00
due 2026-12-10 with 2% discount by 2026-12-08; 800.00 due 2026-12-20; credit note 300.00 open. Proposal:
discount on the first = 24.00; credit 300.00 applied to the 800.00 invoice, leaving 500.00; lines 1,176.00
and 500.00; total 1,676.00. Check: gross 2,000.00 − discount 24.00 − credits 300.00 = 1,676.00.

### 5.4 ACP-ALG-004 — Apply credits, advances, and netting within a proposal

```text
ALGORITHM ACP-ALG-004 — Apply credits, advances, and netting within a proposal

INPUT:
  proposal_lines: list<ProposalLine>
  credits: list<SupplierOpenItem>          // credit notes and unapplied credits
  prepayments: list<Prepayment>            // paid and outstanding
  netting_confirmations: list<object>      // {netting_confirmation_id, supplier_id, currency, confirmed_amount}
OUTPUT:
  allocations: list<PaymentAllocation>
  updated_lines: list<ProposalLine>
PRECONDITIONS:
  - every source and target has the same supplier_id and currency
POSTCONDITIONS:
  - SUM(allocations.amount per line) <= line.gross_amount
  - every applied amount reduces the source balance and the target outstanding

STEPS:
  1. ORDER proposal_lines BY target due_date ASC
  2. ORDER credits BY document_date ASC
  3. ORDER prepayments BY paid_date ASC
  4. FOR EACH line IN proposal_lines:
       LET remaining := line.gross_amount
       FOR EACH credit IN credits WHERE supplier_id = line.supplier_id
                                AND credit.outstanding > 0:
           IF remaining = 0 THEN BREAK
           LET amount := MIN(credit.outstanding, remaining)
           APPEND PaymentAllocation{target: line, source: credit, amount}
           credit.outstanding -= amount
           line.credits_applied += amount
           remaining -= amount
       FOR EACH prepayment IN prepayments WHERE supplier_id = line.supplier_id
                                        AND outstanding > 0:
           IF remaining = 0 THEN BREAK
           LET amount := MIN(prepayment.outstanding, remaining)
           APPEND PaymentAllocation{target: line, source: prepayment, amount}
           prepayment.outstanding -= amount
           line.advances_applied += amount
           remaining -= amount
       FOR EACH confirmation IN netting_confirmations WHERE supplier_id = line.supplier_id:
           IF remaining = 0 THEN BREAK
           LET amount := MIN(confirmation.confirmed_amount, remaining)
           APPEND PaymentAllocation{target: line, source: confirmation, amount, type: NETTING}
           line.credits_applied += amount   // includes confirmed netting offsets
           remaining -= amount
       line.net_payment := remaining - line.discount_taken - line.withholding_amount
  5. RETURN allocations, updated_lines

ERRORS:
  - ACP-E-017 if a source currency differs from the target
  - ACP-E-015 if an applied amount exceeds the source or target balance
```

**Worked example.** Invoices 1,200.00 due 2027-01-10 and 800.00 due 2027-01-05; credit 300.00;
prepayment 250.00. Order lines by due date: 800.00 first, 1,200.00 second. Credit 300.00 applies to
800.00, leaving 500.00. Prepayment 250.00 applies to the same line, leaving 250.00. Net disbursement
= 250.00 + 1,200.00 = 1,450.00. Check: 2,000.00 − 300.00 − 250.00 = 1,450.00.

### 5.5 ACP-ALG-005 — Allocate a payment to open items

```text
ALGORITHM ACP-ALG-005 — Allocate a payment to open items

INPUT:
  payment: Payment
  open_items: list<SupplierOpenItem>
  strategy: enum(OLDEST_FIRST|DUE_DATE|MANUAL)
  manual_allocations: list<{open_item_id, amount}>
OUTPUT:
  allocations: list<PaymentAllocation>
  unapplied: money
PRECONDITIONS:
  - payment.amount > 0
  - every open_item.supplier_id = payment.supplier_id
  - every open_item.currency = payment.currency
POSTCONDITIONS:
  - SUM(allocations.amount) + unapplied = payment.amount
  - each allocation: 0 < amount <= open_item.outstanding

STEPS:
  1. LET candidates := open_items WHERE status IN (Open, PartiallySettled)
     LET allocations := []
  2. LET remaining := payment.amount
     IF strategy = MANUAL THEN
         FOR EACH manual IN manual_allocations:
             LET item := FIND candidates WHERE open_item_id = manual.open_item_id
             IF item IS NULL OR manual.amount <= 0
                OR manual.amount > item.outstanding_amount THEN RAISE ACP-E-015
             APPEND PaymentAllocation{open_item_id: item.id, amount: manual.amount,
                                      source_type: PAYMENT, source_id: payment.id}
             item.settled_amount += manual.amount
             item.outstanding_amount -= manual.amount
             item.status := IF outstanding = 0 THEN Settled ELSE PartiallySettled
             remaining -= manual.amount
         IF remaining < 0 THEN RAISE ACP-E-015
         LET unapplied := remaining
         payment.unapplied_amount := unapplied
         RETURN allocations, unapplied
     ELSE
         ORDER candidates BY
              strategy = OLDEST_FIRST ? document_date, document_number
            : due_date, document_date
  3. FOR EACH item IN candidates:
       IF remaining = 0 THEN BREAK
       LET amount := MIN(remaining, item.outstanding_amount)
       APPEND PaymentAllocation{open_item_id: item.id, amount: amount,
                                source_type: PAYMENT, source_id: payment.id}
       item.settled_amount += amount
       item.outstanding_amount -= amount
       item.status := IF outstanding = 0 THEN Settled ELSE PartiallySettled
       remaining -= amount
  4. LET unapplied := remaining
  5. payment.unapplied_amount := unapplied
  6. RETURN allocations, unapplied

ERRORS:
  - ACP-E-017 if a candidate currency differs
  - ACP-E-015 if an allocation exceeds outstanding or is not positive
  - ACP-E-016 if the payment is already reversed
  - ACP-E-013 if a disputed item is selected without explicit release authority
```

**Worked example.** Payment 2,000.00; items 900.00 due 2027-01-10, 1,200.00 due 2027-01-20, 700.00 due
2027-02-01. Oldest first: 900.00, then 1,100.00 of the 1,200.00; unapplied 0.00; the second item remains
100.00 outstanding; the third is untouched. Sum 900.00 + 1,100.00 = 2,000.00.

### 5.6 ACP-ALG-006 — Settle a payment with discount, withholding, and FX

```text
ALGORITHM ACP-ALG-006 — Settle with discount, withholding, and FX

INPUT:
  open_item: SupplierOpenItem
  settlement: {cash_txn_amount, settlement_date, settlement_rate}
  functional_currency: string(3)
  discount_decision: enum(TAKE|FORGO|AUTO)
  withholding: WithholdingLine or NULL
OUTPUT:
  allocation: PaymentAllocation
  journal_lines: list<JournalLine>
PRECONDITIONS:
  - settlement.cash_txn_amount > 0
  - open_item.status IN (Open, PartiallySettled)
POSTCONDITIONS:
  - allocation.amount = gross_settled + discount + withholding_amount
  - allocation.amount <= open_item.outstanding_amount
  - journal debits = journal credits in functional currency
  - open_item.outstanding decreases by allocation.amount

STEPS:
  1. LET gross_settled := settlement.cash_txn_amount
  2. LET discount := 0
     IF discount_decision IN (TAKE, AUTO) AND settlement_date <= open_item.discount_date THEN
         discount := ACP-CALC-003(open_item, gross_settled, settlement_date)
  3. LET withholding_amount := withholding.withholding_amount or 0
     LET initial_rate := open_item.initial_rate or 1
  4. LET allocation_amount := gross_settled + discount + withholding_amount
     IF allocation_amount > open_item.outstanding_amount THEN
         LET allocation_amount := open_item.outstanding_amount
         LET gross_settled := allocation_amount - discount - withholding_amount
         IF gross_settled < 0 THEN RAISE ACP-E-015
  5. LET allocation := new PaymentAllocation{open_item_id: open_item.id,
           amount: allocation_amount, discount_taken: discount,
           withholding_amount: withholding_amount, source_type: PAYMENT}
     LET initial_functional := ROUND_HALF_UP(
           allocation_amount * initial_rate, MINOR_UNITS(functional_currency))
     LET settlement_functional := ROUND_HALF_UP(
           gross_settled * settlement.settlement_rate, MINOR_UNITS(functional_currency))
     LET discount_functional := ROUND_HALF_UP(
           discount * settlement.settlement_rate, MINOR_UNITS(functional_currency))
     LET withholding_functional := ROUND_HALF_UP(
           withholding_amount * settlement.settlement_rate, MINOR_UNITS(functional_currency))
     LET fx := initial_functional - settlement_functional
              - discount_functional - withholding_functional
  6. APPEND JournalLine{account_purpose: AP_TRADE, debit: initial_functional}
     IF discount > 0 THEN APPEND JournalLine{AP_DISCOUNT_RECEIVED, credit: discount_functional}
     IF withholding_amount > 0 THEN APPEND JournalLine{AP_WITHHOLDING_PAYABLE,
         credit: withholding_functional}
     IF fx < 0 THEN APPEND JournalLine{FX_LOSS_REALIZED, debit: ABS(fx)}
     IF fx > 0 THEN APPEND JournalLine{FX_GAIN_REALIZED, credit: fx}
     APPEND JournalLine{BANK_MAIN, credit: settlement_functional}
  7. CHECK SUM(debits) = SUM(credits)
  8. open_item.settled_amount += allocation_amount
     open_item.outstanding_amount -= allocation_amount
     open_item.status := IF outstanding = 0 THEN Settled ELSE PartiallySettled
  9. RETURN allocation, journal_lines

ERRORS:
  - ACP-E-015 if allocation exceeds outstanding
  - ACP-E-018 if the rate is missing
  - ACP-E-021 if a discount is claimed after the discount date
```

**Worked example (FX).** EUR 1,000.00 invoice at 1.1000 = USD 1,100.00. Settle EUR 400.00 at 1.1500:
allocation 400.00, initial functional 440.00, settlement functional 460.00, FX −20.00. Journal: debit
AP_TRADE 440.00, debit FX_LOSS 20.00, credit bank 460.00. Remaining carrying 660.00. Settle EUR 600.00
at 1.0800: initial 660.00, settlement 648.00, FX +12.00. Journal: debit AP_TRADE 660.00, credit
FX_GAIN 12.00, credit bank 648.00. Total FX −8.00.

**Worked example (discount and withholding).** Invoice net 4,000.00, tax 200.00, gross 4,200.00, 2%
discount on net, WHT 2% on net. Take discount: 80.00. WHT: 80.00. Cash = 4,200.00 − 80.00 − 80.00 =
4,040.00. Allocation = 4,200.00 (gross settled), discount 80.00, WHT 80.00, cash 4,040.00. Journal:
debit AP_TRADE 4,200.00; credit discount 80.00; credit WHT payable 80.00; credit bank 4,040.00.

### 5.7 ACP-ALG-007 — Apply a prepayment or advance

```text
ALGORITHM ACP-ALG-007 — Apply a prepayment or advance

INPUT:
  prepayment: Prepayment
  invoices: list<SupplierInvoice>          // posted, open, same supplier and currency
  strategy: enum(OLDEST_DUE|MANUAL)
OUTPUT:
  applications: list<PaymentAllocation>
  remaining_prepayment: money
PRECONDITIONS:
  - prepayment.status IN (Paid, PartiallyApplied)
  - prepayment.outstanding_amount > 0
POSTCONDITIONS:
  - SUM(applications.amount) <= prepayment.outstanding_amount
  - each invoice outstanding reduced by the applied amount

STEPS:
  1. ORDER invoices BY due_date ASC, document_number ASC
  2. LET remaining := prepayment.outstanding_amount
  3. FOR EACH invoice IN invoices:
       IF remaining = 0 THEN BREAK
       FOR EACH open_item IN invoice.open_items WHERE status IN (Open, PartiallySettled):
           IF remaining = 0 THEN BREAK
           LET amount := MIN(remaining, open_item.outstanding_amount)
           APPEND PaymentAllocation{source_type: PREPAYMENT, source_id: prepayment.id,
                                    open_item_id: open_item.id, amount}
           open_item.outstanding_amount -= amount
           open_item.settled_amount += amount
           open_item.status := IF outstanding = 0 THEN Settled ELSE PartiallySettled
           remaining -= amount
  4. prepayment.applied_amount += (prepayment.outstanding_amount - remaining)
     prepayment.outstanding_amount := remaining
     prepayment.status := IF remaining = 0 THEN Applied ELSE PartiallyApplied
  5. RETURN applications, remaining

ERRORS:
  - ACP-E-017 if a currency differs
  - ACP-E-015 if an application exceeds the prepayment or invoice balance
```

**Worked example.** Advance 2,000.00; invoices 1,500.00 due 2027-01-10 and 1,000.00 due 2027-01-05.
Order: 1,000.00 first, apply 1,000.00; then 1,500.00, apply 1,000.00; advance remaining 0.00; second
invoice remains 500.00 outstanding. Sum 2,000.00.

### 5.8 ACP-ALG-008 — Accrue and clear GR/IR

```text
ALGORITHM ACP-ALG-008 — Accrue and clear GR/IR

INPUT:
  receipts: list<GoodsReceiptView>
  invoices: list<SupplierInvoice>
  config: {valuation_basis, reversal_mode: AUTO_REVERSE|CLEARING, accrual_account_purpose}
OUTPUT:
  grir_items: list<GRIRItem>
  accrual_journals: list<JournalEntry>
  clearing_journals: list<JournalEntry>
PRECONDITIONS:
  - receipts are posted and not reversed
  - period is open for adjustments at close
POSTCONDITIONS:
  - for each GRIRItem: accrued = cleared + open
  - GR/IR balance equals SUM(open amounts) by direction

STEPS:
  1. FOR EACH receipt_line IN receipts WHERE status = Posted:
       LET invoiced_qty := SUM(invoice lines matched to receipt_line, posted)
       LET open_qty := receipt_line.received_qty - invoiced_qty - already_accrued_qty
       IF open_qty > 0 THEN
           LET amount := ACP-CALC-009(receipt_line, open_qty, config.valuation_basis)
           CREATE GRIRItem{direction: RECEIVED_NOT_INVOICED, accrued_amount: amount,
                           open_amount: amount, status: Open}
           APPEND JournalEntry{Dr expense/inventory, Cr AP_GR_IR, amount} TO accrual_journals
  2. IF config.reversal_mode = AUTO_REVERSE THEN
         FOR EACH accrual journal:
             CREATE reversal journal in the next open period
             SET GRIRItem.reversal_journal_id
  3. ON invoice posting:
       FOR EACH invoice_line matched to a receipt_line:
           IF an open GRIRItem exists for the receipt_line THEN
               LET cleared := MIN(GRIRItem.open_amount, invoice_line.net_amount)
               IF config.reversal_mode = CLEARING THEN
                   APPEND JournalEntry{Dr AP_GR_IR cleared, Cr AP_TRADE ...}
                   LET price_diff := invoice_line.net_amount - cleared
                   IF price_diff <> 0 THEN
                       APPEND JournalEntry line {AP_PRICE_VARIANCE, debit or credit, ABS(price_diff)}
               ELSE
                   // the accrual was already reversed; the invoice posts to expense or inventory
                   APPEND JournalEntry{Dr expense/inventory invoice_line.net_amount, Cr AP_TRADE ...}
               GRIRItem.cleared_amount += cleared
               GRIRItem.open_amount -= cleared
               GRIRItem.status := IF open_amount = 0 THEN Cleared ELSE PartiallyCleared
  4. RETURN grir_items, accrual_journals, clearing_journals

ERRORS:
  - ACP-E-002 if the accrual period is closed
  - ACP-E-007 if the invoice cannot be matched to the receipt
  - ACP-E-004 if the variance cannot be balanced
```

**Worked example (auto-reverse).** Receipt 500 units at 12.00 = 6,000.00 on 2026-12-29; no invoice at
close. Accrual: debit inventory 6,000.00, credit GR/IR 6,000.00. Reversal on 2027-01-01: debit GR/IR
6,000.00, credit inventory 6,000.00. Invoice on 2027-01-10: 500 units at 12.40 = 6,200.00 plus tax 310.00;
journal debit inventory 6,200.00, debit input tax 310.00, credit ACP 6,510.00. The GR/IR account nets to
zero; the 200.00 price difference lands in January.

**Worked example (clearing mode).** Same receipt accrues 6,000.00. Invoice clears: debit GR/IR 6,000.00,
debit price variance 200.00, debit input tax 310.00, credit ACP 6,510.00. No reversal; GR/IR is zero after
the invoice.

### 5.9 ACP-ALG-009 — Reconcile a supplier statement

```text
ALGORITHM ACP-ALG-009 — Reconcile a supplier statement

INPUT:
  statement: SupplierStatement
  ap_documents: list<{document_id, reference, date, amount, currency, type}>
  tolerance: money (default 0.00)
OUTPUT:
  matched_lines, unmatched_lines, difference
PRECONDITIONS:
  - statement.currency = ACP balance currency for the supplier and legal entity
POSTCONDITIONS:
  - difference = statement.closing_balance_supplier - statement.closing_balance_ap
  - every statement line has a match status

STEPS:
  1. FOR EACH line IN statement.lines:
       LET candidate := FIND ap_documents WHERE
             reference = line.supplier_reference AND ABS(amount - line.amount) <= tolerance
       IF candidate IS NOT NULL THEN
           line.match_status := MATCHED; line.matched_document_id := candidate.document_id
       ELSE
           LET near := FIND ap_documents WHERE
                 ABS(date diff) <= 5 AND ABS(amount - line.amount) <= tolerance
           IF near IS NOT NULL THEN
               line.match_status := AMOUNT_DIFFERENCE
               line.matched_document_id := near.document_id
           ELSE IF line.amount > 0 AND NOT EXISTS(any ACP document) THEN
               line.match_status := MISSING_IN_AP
           ELSE
               line.match_status := MISSING_IN_STATEMENT
  2. LET ap_total := SUM(open items and unapplied payments for the period)
     statement.closing_balance_ap := ap_total
     statement.difference := statement.closing_balance_supplier - ap_total
  3. IF ABS(difference) <= tolerance AND every line is MATCHED THEN
         statement.status := Reconciled
     ELSE
         statement.status := InProgress
  4. RETURN matched_lines, unmatched_lines, difference

ERRORS:
  - ACP-E-026 if sign-off is attempted with unexplained differences
  - ACP-E-017 if the statement currency differs
```

**Worked example.** Statement lines: invoice 5,000.00, invoice 3,000.00, invoice 1,500.00, credit 500.00;
closing balance 9,000.00. ACP has the 5,000.00 and 3,000.00 invoices and the 500.00 credit; ACP balance
7,500.00. The 1,500.00 line is `MISSING_IN_AP`; difference 1,500.00. A dispute is opened for 1,500.00;
the statement can be signed off only when the dispute covers the difference or the missing invoice is
recorded.

### 5.10 ACP-ALG-010 — Reverse or return a payment

```text
ALGORITHM ACP-ALG-010 — Reverse or return a payment

INPUT:
  payment: Payment
  reason: enum(FAILED|RETURNED|STOPPED|REVERSED)
  effective_date: date
OUTPUT:
  reversal_journal: JournalEntry
  reopened_items: list<SupplierOpenItem>
PRECONDITIONS:
  - payment.status IN (SentToBank, Settled)
  - period for effective_date is open
POSTCONDITIONS:
  - every allocation of the payment is reversed
  - each affected open item outstanding increases by the reversed allocation amount
  - reversal_journal debits = credits and references the original journal
NOTES:
  - MIRROR(original, date, reason) swaps every debit and credit, copies dimensions, partner, and tax code,
    and sets reverses_journal_id to the original.

STEPS:
  1. FOR EACH allocation IN payment.allocations WHERE reversed_at IS NULL:
       allocation.reversed_at := now
       allocation.reversal_reason := reason
       LET item := allocation.open_item
       item.settled_amount -= allocation.amount
       item.outstanding_amount += allocation.amount
       item.status := IF item.outstanding = item.original THEN Open
                      ELSE IF item.outstanding > 0 THEN PartiallySettled
                      ELSE Settled
       APPEND item TO reopened_items
  2. LET original := GET journal WHERE journal_id = payment.journal_id
     LET reversal := MIRROR(original, effective_date, reason)
     reversal.reverses_journal_id := original.journal_id
     POST reversal
  3. payment.reversal_journal_id := reversal.journal_id
     payment.status := reason            // FAILED, RETURNED, STOPPED, or REVERSED
  4. IF reason = RETURNED THEN
         record the bank return reference; bank charges are handled by the cash and bank function
  5. RETURN reversal_journal, reopened_items

ERRORS:
  - ACP-E-016 if the payment is already reversed or cancelled
  - ACP-E-002 if the reversal period is closed
  - ACP-E-015 if an allocation was already reversed by another process
```

**Worked example.** Payment 1,676.00 settled against invoices of 1,176.00 and 500.00. Bank returns it.
Both allocations are reversed: first invoice outstanding 1,176.00, second 500.00. Reversal journal debits
bank 1,676.00 and credits AP_TRADE 1,676.00 (mirror of the settlement). Payment status `Returned`. A new
payment of 1,676.00 is proposed for the next run; the original return remains in history.

### 5.11 ACP-ALG-011 — Compute aging and net aging

```text
ALGORITHM ACP-ALG-011 — Compute aging and net aging

INPUT:
  open_items: list<SupplierOpenItem>
  credits: list<SupplierOpenItem>          // credit notes and unapplied credits
  as_of_date: date
  buckets: list<{label, upper_bound_days}> // ascending, last may be open-ended
  net_aging: bool
OUTPUT:
  rows: list<{bucket, gross, credits_applied, net}>
  totals: {gross, credits, net}
PRECONDITIONS:
  - every open_item.currency = the reporting currency
  - bucket boundaries are ascending and positive
POSTCONDITIONS:
  - SUM(rows.gross) = SUM(open_items.outstanding)
  - SUM(rows.net) = gross total - credits applied
  - no net bucket is negative

STEPS:
  1. LET rows := empty map keyed by bucket label
  2. FOR EACH item IN open_items WHERE status IN (Open, PartiallySettled, Disputed):
       LET days := as_of_date - item.due_date
       LET bucket := CURRENT IF days <= 0
                     ELSE first bucket WHERE days <= upper_bound_days
       rows[bucket].gross += item.outstanding_amount
  3. IF net_aging THEN
         LET remaining := SUM(credits.outstanding_amount)
         FOR EACH bucket IN rows ORDER BY upper_bound_days DESC:
             IF remaining = 0 THEN BREAK
             LET applied := MIN(remaining, rows[bucket].gross)
             rows[bucket].credits_applied := applied
             rows[bucket].net := rows[bucket].gross - applied
             remaining := remaining - applied
         IF remaining > 0 THEN
             rows[CURRENT].credits_applied += remaining
             rows[CURRENT].net := rows[CURRENT].gross - remaining
     ELSE
         FOR EACH bucket: rows[bucket].net := rows[bucket].gross
  4. RETURN rows, totals

ERRORS:
  - ACP-E-005 if a bucket boundary is invalid or descending
  - ACP-E-017 if an item currency differs from the reporting currency
```

**Worked example.** As of 2026-12-31: A 1,200.00 due 2026-12-20 (11 days), B 800.00 due 2026-11-15
(46 days), C 2,500.00 due 2026-09-30 (92 days), D 450.00 due 2026-12-31 (0 days), E 300.00 due
2027-01-15 (−15 days); credits 500.00 and 250.00. Gross: current 750.00, 1–30 1,200.00, 31–60 800.00,
61–90 0.00, 91–120 2,500.00. Net aging applies 500.00 to the oldest (91–120) and 250.00 to the next
oldest (31–60): net current 750.00, 1–30 1,200.00, 31–60 550.00, 91–120 2,000.00; total 4,500.00.
The credits total 750.00, so 5,250.00 − 750.00 = 4,500.00, and every bucket remains non-negative.

---

## 6. End-to-End Processes

Each process names its trigger, actors, steps, outputs, controls, and the exceptions that change the
flow. Steps reference requirements and algorithms rather than repeating their rules.

### 6.1 ACP-PROC-001 — Purchase-order invoice to payment

**Trigger.** A supplier invoice arrives for goods or services already ordered and received.

**Actors.** ACP Specialist, Receiving Clerk, Procurement Buyer, Approver, Treasurer, Cash and Bank Operator.

**Steps.**

1. The ACP Specialist captures the invoice with the supplier invoice number, date, currency, lines,
   purchase-order references, and evidence (ACP-FR-001, ACP-FR-004).
2. The module normalises the invoice number and evaluates duplicates (ACP-FR-005, ACP-ALG-001). An exact
   duplicate stops the process; a near-duplicate goes to review.
3. The module performs three-way matching against purchase-order price and receipt quantity
   (ACP-FR-009, ACP-ALG-002) and evaluates tolerances (ACP-FR-011).
4. On a match exception, the ACP Specialist requests a corrected invoice, the Procurement Buyer confirms
   the price, or the ACP Supervisor forces the match within authority (ACP-FR-012). No approval is possible
   while the exception is open.
5. The module determines the required approval steps and raises the request (ACP-FR-013). The approver
   approves within authority; segregation rules are enforced (ACP-FR-014).
6. On approval, the module selects the posting period, determines accounts, and posts the invoice journal
   through EXT-ACP-GNL-01 (ACP-FR-006, §7.6). Open items and due dates are created (ACP-FR-016, ACP-FR-017).
7. At the payment run, open items are selected, discounts and withholding applied, and a proposal is
   produced (ACP-FR-021 to ACP-FR-023). The Treasurer approves and locks the run (ACP-FR-024).
8. Payments are instructed through the cash and bank function or the manual procedure (ACP-FR-026 to
   ACP-FR-028). Settlement confirms, and allocations settle the open items (ACP-FR-030).
9. If the payment fails, is stopped, or is returned, the payment is reversed, the invoice reopened, and
   the item is re-proposed (ACP-FR-029, ACP-ALG-010).
10. At period end, the ACP control account is reconciled to open items and GR/IR is reviewed
    (ACP-PROC-005).

**Outputs.** Posted invoice, approval evidence, payment, settlement, remittance advice, reconciliation
evidence.

**Controls.** Duplicate check, three-way match, tolerance and forced-match authority, approval matrix,
SoD, bank-detail verification, payment approval, control-account reconciliation.

**Exceptions.** Price variance, short receipt, duplicate invoice, supplier block, bank-detail change,
payment return.

### 6.2 ACP-PROC-002 — Non-purchase-order expense invoice

**Trigger.** An invoice arrives for an expense with no purchase order, such as utilities, professional
fees, or rent.

**Actors.** ACP Specialist, Approver, Tax Accountant, Treasurer.

**Steps.**

1. Capture the invoice with a non-PO invoice type, line category `EXPENSE` or `SERVICE`, distributions,
   tax lines, and evidence (ACP-FR-001, ACP-FR-004).
2. Apply the non-PO policy: the module requires the configured non-PO reason, cost-centre responsibility,
   and, above the configured amount, a second approval (ACP-FR-013).
3. Validate the duplicate score (ACP-FR-005) and any supplier block (ACP-FR-044).
4. Determine accounts from the line category and dimensions (ACP-FR-006), post on approval, and schedule
   the due date.
5. Include the invoice in the next payment proposal when due (ACP-FR-021), subject to holds and blocks.
6. If the invoice is for a fixed asset, create a capitalization candidate (ACP-FR-050).

**Outputs.** Posted expense invoice, approval evidence, payment, capitalization candidate where relevant.

**Controls.** Non-PO reason and approval, duplicate check, account and dimension validation, tax review.

**Exceptions.** Missing evidence, invalid account, tax code expired, duplicate suspicion.

### 6.3 ACP-PROC-003 — Credit note, return, and debit note

**Trigger.** Goods are returned, the supplier overbills, or a price correction is agreed.

**Actors.** ACP Specialist, Procurement Buyer, ACP Supervisor, Supplier.

**Steps.**

1. The Procurement Buyer authorizes the return; the ACP Specialist records the credit note with the
   original invoice reference and reason (ACP-FR-002).
2. If the supplier will not issue a credit note, the ACP Specialist records a debit note with evidence and
   approval (ACP-FR-003).
3. The module posts the credit or debit note and creates a credit or debit open item (ACP-FR-032).
4. The credit is offset against the original invoice or another open invoice of the same supplier and
   currency (ACP-FR-032). Any excess remains an unapplied credit.
5. If the original invoice is already paid, the credit balance is held on account or refunded under
   approval (ACP-FR-033).
6. The supplier statement reconciliation reflects the credit (ACP-FR-042).

**Outputs.** Posted credit or debit note, offset allocation, refund or on-account balance, updated
statement.

**Controls.** Reason and evidence, approval, same-supplier and same-currency validation, credit-limit-like
exposure review on large credits.

**Exceptions.** Credit exceeds invoice, currency mismatch, supplier disputes the debit note.

### 6.4 ACP-PROC-004 — Payment run and exception handling

**Trigger.** Scheduled payment run or urgent payment request.

**Actors.** ACP Specialist, Treasurer / Payment Approver, Cash and Bank Operator, ACP Supervisor.

**Steps.**

1. The ACP Specialist sets the legal entity, currency, payment date, pay-through date, method, and scope,
   and builds the proposal (ACP-FR-021, ACP-ALG-003).
2. The module applies credits, advances, discounts, withholding, netting, and partial-payment rules
   (ACP-FR-022, ACP-FR-023, ACP-ALG-004).
3. The ACP Specialist reviews excluded items and their reasons; the Treasurer reviews the funding and
   approves the run (ACP-FR-024).
4. The module locks the proposal, creates payments, and reserves the open items (ACP-FR-024,
   ACP-FR-025).
5. Payments are instructed through EXT-ACP-CSB-01 or the manual procedure. The module records the
   instruction reference and status (ACP-FR-026 to ACP-FR-028).
6. Settlement confirmations are applied; allocations settle open items and any unapplied amount is held
   on account (ACP-FR-030).
7. Failures, stops, and returns are processed as exceptions: the payment is reversed, the item reopened,
   and the reason recorded (ACP-FR-029, ACP-ALG-010). The item is eligible for the next run unless a hold
   or block applies.
8. The run is closed; payment register, remittance advice, and exception report are produced
   (ACP-RPT-005, ACP-RPT-006).

**Outputs.** Approved run, payment instructions, settled payments, remittances, exception report.

**Controls.** Proposal review, payment approval, SoD, duplicate and excess payment prevention, reservation
and locking, bank-detail verification, funding confirmation.

**Exceptions.** Bank rejection, insufficient funds, stopped cheque, returned funds, supplier block applied
after approval.

### 6.5 ACP-PROC-005 — Period-end ACP close

**Trigger.** Fiscal period end.

**Actors.** ACP Specialist, ACP Supervisor, Tax Accountant, Financial Controller.

**Steps.**

1. Cut off invoice capture for the period; ensure all received invoices and notes are captured and
   submitted (ACP-FR-001 to ACP-FR-004).
2. Complete matching and resolve or force exceptions (ACP-FR-008 to ACP-FR-012).
3. Complete approvals and release or escalate holds (ACP-FR-013 to ACP-FR-015).
4. Post all approved documents in the open or soft-closed period (ACP-FR-006, §7.6).
5. Calculate and post the GR/IR accrual for received-not-invoiced items; schedule the reversal
   (ACP-FR-040, ACP-ALG-008).
6. Post deferrals for invoiced-not-received items where the policy requires them.
7. Reconcile withholding liabilities and certificates (ACP-FR-036), and input tax (ACP-FR-037).
8. Reconcile supplier statements and resolve or dispute differences (ACP-FR-042, ACP-FR-043).
9. Run aging and cash forecast for the next period (ACP-FR-045, ACP-FR-046).
10. Reconcile the ACP control account to open items; investigate any difference; sign off
    (ACP-RPT-014, §9.4).
11. Produce the ACP subledger close evidence and release the subledger for ledger close.

**Outputs.** Accrual and reversal journals, reconciliation sign-off, aging, forecast, close evidence.

**Controls.** Cut-off, accrual review, control-account reconciliation, tax sign-off, retention of close
evidence.

**Exceptions.** Late invoice after cut-off, unmatched receipt, unreconciled control account, missing
withholding certificate.

### 6.6 ACP-PROC-006 — Supplier statement and dispute

**Trigger.** Supplier statement received or supplier challenges an invoice.

**Actors.** ACP Specialist, ACP Supervisor, Procurement Buyer, Supplier, Financial Controller.

**Steps.**

1. Record or import the statement with its closing balance and lines (ACP-FR-042).
2. Match lines to ACP documents and classify differences (ACP-ALG-009).
3. For missing or disputed items, open a dispute with reason, amount, owner, and due date (ACP-FR-043).
4. Exclude the disputed amount from payment proposals while the dispute is open; pay the undisputed
   balance (ACP-FR-043, ACP-FR-032).
5. Resolve the dispute by credit note, invoice correction, payment, rejection, or write-off; link the
   resolution (ACP-FR-043).
6. Sign off the statement when the difference is zero or fully disputed (ACP-FR-042).
7. Escalate disputes beyond their due date and report aging (ACP-RPT-013).

**Outputs.** Reconciled statement, dispute record, resolution evidence, sign-off.

**Controls.** Statement sign-off by the Financial Controller, dispute ownership and SLA, payment exclusion
of disputed amounts, write-off authority.

**Exceptions.** Supplier statement in a different currency, missing invoice, duplicate statement line,
supplier refuses credit note.

### 6.7 ACP-PROC-007 — Post-dated cheque issuance and clearing

**Trigger.** Supplier agrees to a post-dated cheque for an approved payment.

**Actors.** ACP Specialist, Treasurer / Payment Approver, PDC Administrator, Cash and Bank Operator.

**Steps.**

1. The ACP Specialist selects method `PDC`, cheque date, maturity date, and bank account; the module
   validates supplier eligibility and dates (ACP-FR-049).
2. The payment is approved and the PDC request is sent to the cheque register (EXT-ACP-PDC-01).
3. On registration, the module records the cheque identifier, posts the settlement journal (debit trade
   payable, credit PDC issued clearing), and moves the payment to `SentToBank` (ACP-FR-049, §7.6).
4. On clearing, the payment becomes `Settled`; the cheque register and cash and bank handle the bank leg.
5. On bounce or cancellation before clearing, the module reverses the settlement, reopens the invoice,
   and sets the payment to `Returned` or `Cancelled` (ACP-FR-049, ACP-ALG-010).
6. The supplier statement and aging reflect the reopened balance.

**Outputs.** Registered cheque, settlement journal, clearing or bounce evidence, reopened invoice where
needed.

**Controls.** Supplier eligibility, cheque date validation, payment approval, dual custody in the cheque
register, clearing reconciliation.

**Exceptions.** Cheque register rejects the request, cheque bounces, cheque is stopped, supplier
requests replacement.

### 6.8 ACP-PROC-008 — Supplier advance lifecycle

**Trigger.** Purchase order requires an advance, or the supplier requests prepayment.

**Actors.** ACP Specialist, ACP Supervisor, Treasurer, Supplier.

**Steps.**

1. Record the advance with the purchase-order or contract reference, amount, currency, and expiry
   (ACP-FR-038).
2. Approve within the configured advance limit; above the limit, escalate (ACP-FR-038).
3. Pay the advance through the normal proposal and payment process; post the advance asset
   (ACP-FR-038, §7.6).
4. When invoices arrive, apply the advance oldest due first or per instruction (ACP-FR-039,
   ACP-ALG-007).
5. Monitor unapplied advances and expiry; recover or write off under authority when the advance cannot be
   applied (ACP-FR-034, ACP-FR-045).
6. Reconcile the advance balance in the ACP control account and supplier statement (ACP-FR-042).

**Outputs.** Advance payment, asset balance, application allocations, aging of unapplied advances.

**Controls.** Advance limit and approval, purchase-order or contract reference, application limit,
expiry monitoring.

**Exceptions.** Advance exceeds limit, no reference, supplier fails to deliver, advance expires.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peer: **GNL**; its contract is defined locally in §7.2 and §7.3. Optional peers:
**MCR, CSB, PDC, FAS, ACR**, and an external **tax service**; degraded modes are defined in §7.7. Supplier,
payment-term, tax-code, procurement, and numbering masters are required external data sources, each with
a local external entity view in §2.2 and a local stub in §7.8. No normative statement in this document
depends on another specification.

#### 7.1.1 What ACP owns, reads, and never writes

| Data | ACP owns | ACP reads or snapshots | ACP never writes |
|---|---|---|---|
| Supplier invoices, credit notes, debit notes | Yes | — | — |
| Invoice lines, distributions, tax lines, withholding lines | Yes | Tax codes, accounts, dimensions | Chart of accounts |
| Match results and tolerance evidence | Yes | Purchase orders, receipts, inspection | Procurement documents |
| Approval records for ACP documents | Yes | Approval policy and actor roles | Approval policy master |
| Payment terms snapshots | Yes | Payment-term configuration | Payment-term master |
| Payment proposals, proposal lines | Yes | Open items, rates, bank accounts | — |
| Payments, payment lines, allocations | Yes | Bank accounts, rates | Bank account master |
| Supplier open items | Yes | — | GNL balances |
| Prepayments and advances | Yes | — | — |
| Supplier statements, statement lines, disputes | Yes | ACP documents, payments | Supplier master |
| Invoice holds, supplier blocks | Yes | Supplier status | Supplier master |
| GR/IR items | Yes | Receipts, purchase orders | Inventory records |
| PDC requests | Yes | PDC cheque status | Cheque register |
| Asset capitalization requests | Yes | Invoice lines | Asset register |
| Bank-detail change requests | Yes | Supplier record | Supplier master bank data |
| Audit entries for ACP objects | Yes | — | Platform audit store is append-only |
| Journals | ACP owns the ACP-originated journal content | GNL accepts and stores | GNL balances, periods, chart |

#### 7.1.2 Boundary with the general ledger

ACP determines the accounting consequence of its documents and emits a complete journal to the ledger
through EXT-ACP-GNL-01. The ledger owns the chart of accounts, journals, periods, balances, and financial
statements. ACP does not write ledger balances directly, does not open or close periods, and does not post
another module's entries. The ledger's acceptance contract is restated in §7.6.3, so ACP can be built and
tested against the local journal stub before the ledger exists. A journal rejected by the ledger leaves
the ACP document in `Approved`; no partial posting is visible.

#### 7.1.3 Boundary with cash and bank

ACP owns the supplier liability, the payment record, the settlement, and the supplier-payment journal. CSB
owns the bank and cash account master, payment execution channels, bank statements, bank reconciliation,
and all bank-initiated entries such as charges, interest, transfers, and corrections. ACP posts the payment
journal including the credit to the configured bank or cash account purpose, because ACP owns the
settlement; CSB reconciles that account and posts its own bank-initiated entries. CSB confirms execution and
settlement through EXT-ACP-CSB-02. ACP never changes a bank account master, never marks a bank statement
line as reconciled, and never posts bank charges as its own expense. When CSB is absent, ACP supports a
manual confirmation procedure with a recorded bank reference and second-actor verification, defined in
§7.7.

#### 7.1.4 Boundary with post-dated cheques

ACP owns the liability, the payment record, and the decision to settle by post-dated cheque. ACP requests an
issued cheque through EXT-ACP-PDC-01 and records the resulting settlement. PDC owns the cheque instrument,
cheque register, custody, presentation, clearing, dishonour, replacement, endorsement, and discounting,
and posts its own cheque-clearing and dishonour entries. ACP listens to PDC lifecycle notifications
(EXT-ACP-PDC-02) and, on registration, posts the reclassification from trade payable to the PDC issued
clearing purpose; on bounce or cancellation before clearing, ACP posts the reinstatement of the trade
payable. ACP does not hold cheque stock, does not choose the cheque number, and does not decide clearing.

#### 7.1.5 Boundary with currency and rate management

ACP owns the selection and snapshot of the rate used for its documents, the calculation of realized
exchange differences on settlement, and the resulting gain or loss journal. MCR owns currencies, rate
types, published rates, revaluation of open monetary items, and translation. ACP provides open-item
exposure through EXT-ACP-MCR-02 for MCR's revaluation run and does not post unrealized revaluation itself.
When MCR is absent, ACP operates in a single currency or with approved manual rates, and revaluation is out
of scope.

#### 7.1.6 Boundary with fixed assets

ACP owns the invoice line, the capitalization flag, and the capitalization candidate. FAS owns the asset
register, asset class policy, capitalization decision, depreciation, and disposal. ACP sends a candidate
through EXT-ACP-FAS-01 and records the returned asset identifier; ACP does not post asset cost or
depreciation. When FAS is absent, ACP retains the candidate locally and exports it for later capitalization.

#### 7.1.7 Boundary with accounts receivable

ACR owns customer invoices, receipts, customer open items, credit control, and the receivable side of any
netting. ACP owns the supplier payable and the payable side of netting. ACP requests a netting confirmation
through EXT-ACP-ACR-01, applies the confirmed amount to the supplier open item, and posts the payable side
to the netting clearing purpose. ACR posts the receivable side. ACP never writes a customer open item and
never applies a customer receipt. When ACR is absent, netting and offset-against-receivable methods are
disabled.

#### 7.1.8 Boundary with the external tax service

ACP owns the tax line, the tax code snapshot, the recoverable split, the withholding line, and the
posting. An external tax service may calculate tax or validate a treatment through EXT-ACP-TAX-01; ACP
retains the result and remains accountable for the recorded amount. ACP does not file tax returns, does not
remit tax except through its own withholding-remittance payment, and does not own tax authority
registration. When the service is absent, ACP calculates locally from TaxCodeView or accepts manual tax
amounts with Tax Accountant validation.

### 7.2 Required Inbound Interfaces

Required inbound interfaces supply data ACP cannot create itself. Each has a local stub in §7.8 so ACP can
be developed and accepted independently.

#### EXT-ACP-SUP-01 — Read supplier master data (v1.0.0)

- **Direction:** Inbound request/response (ACP → business partner master; response to ACP).
- **Dependency:** Required external data source (not a peer module).
- **Owner:** Business partner master data.
- **Purpose:** Obtain the supplier identity, tax registrations, currency, payment term, bank references,
  reporting profile, and status needed for capture, payment, and reporting.
- **Trigger:** Invoice capture, approval, payment proposal, bank-detail change, statutory report.
- **Request:** `{"operation": "GET_SUPPLIER", "supplier_id": "uuid", "as_of_date": "date"}`.
- **Response:** `SupplierView` per §2.2.2 plus `version` and `last_changed_at`.
- **Business errors:** `SUPPLIER_NOT_FOUND`, `SUPPLIER_INACTIVE`, `SUPPLIER_AMBIGUOUS`.
- **Idempotency:** Read-only; repeating the request returns the same version for the same `as_of_date`.
- **Timing:** Before capture is committed and before a payment is instructed. The invoice stores a
  snapshot; payment always re-reads the bank reference and status.
- **Standalone stub:** A local supplier register with the same fields, seeded from a file; it supports
  create, update, deactivate, and version history. All stub records are marked `STUB`.
- **Data ownership:** ACP may store the snapshot and the supplier identifier; it may not change supplier
  master data except through the bank-detail change contract, which the master data owner applies.
- **Conformance scenarios:**
  1. Active supplier returned with default currency and term → capture proceeds and snapshots the data.
  2. Inactive supplier returned → capture rejected with ACP-E-001.
  3. Supplier service unavailable → capture blocked, existing documents readable, no partial invoice saved.

#### EXT-ACP-TERM-01 — Read payment terms and tax configuration (v1.0.0)

- **Direction:** Inbound request/response (ACP → shared configuration; response to ACP).
- **Dependency:** Required external data source.
- **Owner:** Shared payment-term and tax configuration.
- **Purpose:** Obtain the payment term, tax code, and withholding code effective on a date.
- **Trigger:** Invoice capture, approval, posting, payment proposal, withholding calculation.
- **Request:** `{"operation": "GET_TERM"|"GET_TAX_CODE"|"GET_WITHHOLDING_CODE", "id": "uuid", "as_of_date": "date"}`.
- **Response:** `PaymentTermView`, `TaxCodeView`, or `WithholdingTaxCodeView` per §2.2, with `version`.
- **Business errors:** `TERM_NOT_FOUND`, `TERM_NOT_EFFECTIVE`, `TAX_CODE_NOT_EFFECTIVE`, `CODE_AMBIGUOUS`.
- **Idempotency:** Read-only; same request and date returns the same version.
- **Timing:** At capture for terms and tax; at payment for withholding timing and rate.
- **Standalone stub:** Local tables for terms, tax codes, and withholding codes, with effective dates and
  version history; ACP can create and expire records for testing.
- **Data ownership:** ACP stores the snapshot and applied rate; it does not change configuration.
- **Conformance scenarios:**
  1. Effective term returned → schedule uses the snapshot, later changes do not reschedule.
  2. Expired tax code returned → capture rejected with ACP-E-022.
  3. Configuration unavailable → capture may use an approved manual term or tax entry flagged
     `UNVERIFIED`; posting requires Tax Accountant validation.

#### EXT-ACP-PROC-01 — Read purchase order, receipt, and inspection evidence (v1.0.0)

- **Direction:** Inbound request/response (ACP → procurement and receiving; response to ACP).
- **Dependency:** Required for purchase-order and three-way or four-way matching; optional for non-PO
  invoices.
- **Owner:** Procurement and receiving functions.
- **Purpose:** Obtain ordered quantity, price, currency, received quantity, accepted quantity, inspection
  status, and service-entry evidence for matching.
- **Trigger:** Invoice submission, re-match, GR/IR accrual, GR/IR clearing.
- **Request:** `{"operation": "GET_PO"|"GET_RECEIPTS"|"GET_INSPECTION", "purchase_order_id": "uuid", "purchase_order_line_id": "uuid", "as_of_date": "date"}`.
- **Response:** `PurchaseOrderView`, `GoodsReceiptView`, or a list of accepted quantities with dates and
  status.
- **Business errors:** `PO_NOT_FOUND`, `PO_LINE_NOT_FOUND`, `PO_CLOSED`, `RECEIPT_NOT_FOUND`,
  `RECEIPT_REVERSED`.
- **Idempotency:** Read-only; repeated calls return the same document versions for the same date.
- **Timing:** Before a match result is final and before an invoice is approved.
- **Standalone stub:** Local purchase-order and receipt registers with lines, quantities, prices,
  inspection status, and reversal; seeded from a file and editable for test scenarios.
- **Data ownership:** ACP stores match results and GR/IR items; it does not change purchase orders,
  receipts, or inspection results.
- **Conformance scenarios:**
  1. PO and receipt returned with 98 received units → three-way match uses 98.
  2. PO closed after partial receipt → matching uses the received quantity and flags the closed line.
  3. Procurement service unavailable → PO invoices remain `PendingMatch`; non-PO invoices may proceed
     with Supervisor approval.

#### EXT-ACP-GNL-02 — Validate period and account (v1.0.0)

- **Direction:** Inbound request/response (ACP → GNL; response to ACP).
- **Dependency:** Required.
- **Owner:** GNL module.
- **Purpose:** Confirm that a posting date maps to an open period and that accounts and dimensions are
  valid before ACP emits a journal.
- **Trigger:** Invoice posting, payment posting, accrual posting, reversal, proposal locking.
- **Request:** `{"ledger_id": "uuid", "posting_date": "date", "account_codes": ["string"], "dimensions": ["string"], "operation": "VALIDATE_POSTING"}`.
- **Response:** `{"period_id": "uuid", "period_status": "Open|SoftClosed|Closed", "adjustment_allowed": "bool", "valid_accounts": ["string"], "invalid_accounts": ["string"], "valid": "bool"}`.
- **Business errors:** `GNL-E-009` period does not accept posting; `GNL-E-002` invalid ledger or account configuration; `GNL-E-003` blocked account; `GNL-E-008` required dimension missing.
- **Idempotency:** Read-only; repeated validation returns the same result while the period status and
  chart are unchanged.
- **Timing:** Immediately before journal emission; a validation success does not guarantee acceptance if
  the period closes between validation and posting.
- **Standalone stub:** A local period table with open, soft-closed, and closed dates and a local chart of
  accounts with account purposes; accepts validation for any account in the stub chart.
- **Data ownership:** ACP stores the period identifier and validation result; it does not change period
  status or accounts.
- **Conformance scenarios:**
  1. Open period and valid accounts → validation succeeds and posting proceeds.
  2. Closed period → validation fails with ACP-E-002; the document stays `Approved`.
  3. Account missing a mandatory dimension → validation fails with ACP-E-005 and identifies the account.

#### 7.2.1 Optional Inbound Interfaces

#### EXT-ACP-CSB-02 — Receive payment outcome confirmation (v1.0.0)

- **Direction:** Inbound event/notification (CSB → ACP).
- **Dependency:** Optional; manual confirmation substitutes in §7.7.
- **Owner:** Cash and bank module.
- **Purpose:** Confirm settlement, failure, return, or stop of a payment instruction.
- **Trigger:** Bank outcome or manual confirmation recorded in CSB.
- **Request:** `{"payment_reference": "string", "payment_id": "uuid", "bank_account_id": "uuid", "outcome": "SETTLED|FAILED|RETURNED|STOPPED", "value_date": "date", "amount": "money", "bank_reference": "string", "reason": "string", "confirmed_at": "datetime", "confirmation_id": "uuid"}`.
- **Response:** Acknowledgement with ACP processing status.
- **Business errors:** `PAYMENT_NOT_FOUND`, `AMOUNT_MISMATCH`, `ALREADY_SETTLED`, `CURRENCY_MISMATCH`.
- **Idempotency:** `confirmation_id` is unique; duplicate delivery returns the original acknowledgement and
  does not settle twice.
- **Timing:** After instruction, before ACP reports the payment as settled.
- **Standalone stub:** A manual confirmation register where a second actor records the bank reference and
  outcome; the same validation and idempotency apply.
- **Data ownership:** ACP stores the confirmation reference and outcome; CSB owns the bank transaction.
- **Conformance scenarios:**
  1. `SETTLED` confirmation → payment `Settled`, allocations applied once.
  2. Duplicate `SETTLED` confirmation → ignored with the original result.
  3. `RETURNED` after settlement → payment `Returned`, settlement reversed, invoice reopened.

#### EXT-ACP-PDC-02 — Receive cheque lifecycle notification (v1.0.0)

- **Direction:** Inbound event/notification (PDC → ACP).
- **Dependency:** Optional; without it PDC payment method is disabled.
- **Owner:** Post-dated cheque register.
- **Purpose:** Notify ACP that a requested cheque was registered, cleared, bounced, replaced, or cancelled.
- **Trigger:** PDC lifecycle event.
- **Request:** `{"pdc_request_id": "uuid", "cheque_id": "uuid", "status": "Registered|Cleared|Bounced|Replaced|Cancelled", "cheque_number": "string", "cheque_date": "date", "clearing_date": "date", "reason": "string", "event_id": "uuid"}`.
- **Response:** Acknowledgement.
- **Business errors:** `REQUEST_NOT_FOUND`, `CHEQUE_AMOUNT_MISMATCH`, `INVALID_TRANSITION`.
- **Idempotency:** `event_id` unique per cheque; duplicates ignored.
- **Notification behaviour:** `Registered` posts the PDC settlement; `Cleared` marks the payment
  `Settled`; `Bounced` reopens the invoice and reverses the settlement; `Replaced` closes the old request
  and records the replacement cheque without changing the liability; `Cancelled` reverses an unsettled
  request or reinstates a settled one.
- **Timing:** Registration before ACP marks the payment `SentToBank`; clearing before `Settled`; bounce
  before reopening.
- **Standalone stub:** A local cheque register that simulates registration, clearing, and bounce with
  the same identifiers and statuses.
- **Data ownership:** ACP stores the cheque identifier and status history; PDC owns the instrument.
- **Conformance scenarios:**
  1. `Registered` → ACP posts the PDC settlement journal and sets the payment `SentToBank`.
  2. `Cleared` → payment `Settled`; invoice stays settled.
  3. `Bounced` → payment `Returned`, invoice reopened, reinstatement journal posted.

### 7.3 Provided Outbound Interfaces

#### EXT-ACP-GNL-01 — Post journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request (ACP → GNL).
- **Dependency:** Required.
- **Owner:** GNL module (accepts and validates journals).
- **Purpose:** Record the accounting consequence of ACP documents and events.
- **Trigger:** Invoice, credit note, debit note, payment, discount, withholding, write-off, FX, prepayment,
  GR/IR, PDC, and netting events reaching their posting point.
- **Request:** `JournalEntry` per §7.6.1.
- **Success result:** Journal accepted with `journal_id` and status `Posted`.
- **Business errors:** `GNL-E-009` period does not accept posting; `GNL-E-001` unbalanced or incomplete journal; `GNL-E-002` invalid ledger or account configuration; `GNL-E-003` blocked account; `GNL-E-004` duplicate conflicting source event; `GNL-E-005` account purpose not mapped; `GNL-E-006` control movement mismatch; `GNL-E-008` required dimension missing; `GNL-E-012` rate missing.
- **Idempotency:** `source_event_id` is unique per ledger; a replay returns the original journal and posts
  nothing new.
- **Timing:** Before the ACP document reports the posting as complete. If the ledger rejects, the document
  remains in its pre-posting state and the error is shown to the actor.
- **Standalone stub:** Accept any balanced journal whose accounts exist in the stub chart and whose period
  is open; store it; return a deterministic `journal_id` derived from `source_event_id`; reject duplicates,
  unbalanced journals, closed periods, and invalid accounts.
- **Data ownership:** GNL stores the journal and owns balances; it may not alter ACP source amounts. ACP stores
  the journal identifier as a reference only.
- **Conformance scenarios:**
  1. Balanced invoice journal with open period → accepted once; replay returns the same journal ID.
  2. Closed period → rejected with `GNL-E-009`; invoice remains `Approved`; no open item created.
  3. Unbalanced journal → rejected with `GNL-E-001`; no partial posting and the document remains
     `Approved`.

#### EXT-ACP-MCR-01 — Look up an exchange rate (v1.0.0)

- **Direction:** Outbound request/response (ACP → MCR).
- **Dependency:** Optional; manual rate entry substitutes.
- **Owner:** MultiCurrency module.
- **Purpose:** Obtain the rate for a currency pair, rate type, and date.
- **Trigger:** Invoice posting, payment settlement, credit application.
- **Request:** `{"from_currency": "string(3)", "to_currency": "string(3)", "rate_type": "SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|CONTRACT", "effective_date": "date"}`.
- **Response:** `{"rate_id": "uuid", "rate": "rate", "effective_date": "date", "source": "string", "status": "Published"}`.
- **Business errors:** `RATE_NOT_FOUND`, `RATE_NOT_PUBLISHED`, `CURRENCY_NOT_SUPPORTED`.
- **Idempotency:** Read-only; same request returns the same published rate.
- **Timing:** At posting and settlement; the chosen rate is snapshotted.
- **Standalone stub:** A local rate table with currency pairs, rate types, dates, and published status;
  supports manual insertion and approval.
- **Data ownership:** ACP stores the applied rate and its source; MCR owns the rate record.
- **Conformance scenarios:**
  1. Published SPOT rate found → posting uses it and records `source = MCR`.
  2. No rate for the date → ACP-E-018; posting blocked unless a manual rate is approved.
  3. Rate returned in inverse direction → ACP inverts to 12 decimals, records the inversion, and applies
     the direct conversion rule.

#### EXT-ACP-MCR-02 — Provide open-item exposure for revaluation (v1.0.0)

- **Direction:** Outbound response to an MCR request (ACP → MCR), or an ACP-provided extract.
- **Dependency:** Optional; without MCR no revaluation occurs.
- **Owner:** ACP provides; MCR consumes.
- **Purpose:** Supply foreign-currency open items and their carrying amounts for unrealized revaluation.
- **Trigger:** MCR revaluation run at period end.
- **Request:** `{"ledger_id": "uuid", "as_of_date": "date", "currency": "string(3)"}`.
- **Response:** `{"items": [{"open_item_id": "uuid", "supplier_id": "uuid", "currency": "string(3)", "outstanding_amount": "money", "initial_rate": "rate", "carrying_functional_amount": "money", "due_date": "date"}], "total_carrying": "money"}`.
- **Business errors:** `LEDGER_NOT_FOUND`, `CURRENCY_NOT_SUPPORTED`.
- **Idempotency:** Read-only snapshot by `as_of_date`; re-running for the same date returns the same
  carrying amounts unless a settlement occurred.
- **Timing:** After ACP close cut-off and before MCR revaluation.
- **Standalone stub:** ACP can export the same extract to a file for testing; no MCR required.
- **Data ownership:** MCR may store the exposure snapshot; it may not change ACP open items.
- **Conformance scenarios:**
  1. Open EUR item with carrying 1,100.00 USD → returned once with the same amount.
  2. Item settled before the as-of date → excluded.
  3. MCR requests after ACP close → ACP returns the frozen close snapshot, not later settlements.

#### EXT-ACP-CSB-01 — Instruct a payment (v1.0.0)

- **Direction:** Outbound request (ACP → CSB).
- **Dependency:** Optional; manual execution and confirmation substitute.
- **Owner:** Cash and bank module.
- **Purpose:** Ask CSB to execute a bank transfer, cheque, or manual payment and confirm the outcome.
- **Trigger:** Approved payment reaching its value date.
- **Request:** `{"payment_id": "uuid", "payment_reference": "string", "legal_entity_id": "uuid", "supplier_id": "uuid", "supplier_name": "string", "amount": "money", "value_date": "date", "method": "BANK_TRANSFER|CHEQUE|MANUAL", "bank_account_id": "uuid", "payee_bank": {"account_name": "string", "account_number": "string", "iban": "string", "swift_bic": "string"}, "remittance": {"invoice_numbers": ["string"], "discount_taken": "money", "withholding": "money"}, "instruction_id": "uuid"}`.
- **Response:** `{"instruction_id": "uuid", "status": "ACCEPTED|REJECTED", "bank_reference": "string", "rejection_reason": "string"}`.
- **Business errors:** `BANK_ACCOUNT_INVALID`, `BANK_ACCOUNT_CLOSED`, `PAYEE_DETAILS_INVALID`,
  `INSUFFICIENT_FUNDS`, `DUPLICATE_INSTRUCTION`.
- **Idempotency:** `instruction_id` is unique; replay returns the original response and does not execute
  twice.
- **Timing:** On the payment date; settlement confirmation arrives separately through EXT-ACP-CSB-02.
- **Standalone stub:** A payment instruction file writer plus a manual confirmation register; the file
  contains the same business content, and the register records acceptance and settlement.
- **Data ownership:** CSB owns the bank transaction and execution record; ACP owns the payment record and
  settlement.
- **Conformance scenarios:**
  1. Accepted instruction → payment `SentToBank`; confirmation later settles it.
  2. Rejected instruction with `PAYEE_DETAILS_INVALID` → payment `Failed`; invoice reopened.
  3. Duplicate `instruction_id` → original response returned, no second execution.

#### EXT-ACP-PDC-01 — Request issuance of a post-dated cheque (v1.0.0)

- **Direction:** Outbound request (ACP → PDC).
- **Dependency:** Optional; PDC method disabled without it.
- **Owner:** Post-dated cheque register.
- **Purpose:** Ask PDC to register and issue a cheque for an approved payment.
- **Trigger:** Payment approved with method `PDC`.
- **Request:** `{"pdc_request_id": "uuid", "payment_id": "uuid", "supplier_id": "uuid", "amount": "money", "cheque_date": "date", "maturity_date": "date", "bank_account_id": "uuid", "payee_name": "string", "reference": "string"}`.
- **Response:** `{"pdc_request_id": "uuid", "status": "REGISTERED|REJECTED", "cheque_id": "uuid", "cheque_number": "string", "rejection_reason": "string"}`.
- **Business errors:** `CHEQUE_STOCK_UNAVAILABLE`, `BANK_ACCOUNT_INVALID`, `CHEQUE_DATE_INVALID`,
  `SUPPLIER_NOT_ELIGIBLE`, `DUPLICATE_REQUEST`.
- **Idempotency:** `pdc_request_id` unique; replay returns the same registration.
- **Timing:** Before ACP posts the PDC settlement journal.
- **Standalone stub:** A local cheque register that accepts requests and returns deterministic cheque
  identifiers and numbers.
- **Data ownership:** PDC owns the cheque instrument; ACP stores the cheque identifier and status.
- **Conformance scenarios:**
  1. Accepted request → `Registered` with cheque ID; ACP posts settlement.
  2. Rejected request with `CHEQUE_DATE_INVALID` → PDC request `Rejected`; payment remains `Approved`.
  3. Duplicate request → original registration returned, no second cheque.

#### EXT-ACP-FAS-01 — Send a fixed-asset capitalization candidate (v1.0.0)

- **Direction:** Outbound request (ACP → FAS).
- **Dependency:** Optional; local retention and export substitute.
- **Owner:** Fixed Assets module.
- **Purpose:** Ask FAS to create or link an asset for a capitalized invoice line.
- **Trigger:** Invoice posting with an asset candidate line.
- **Request:** `{"capitalization_request_id": "uuid", "invoice_id": "uuid", "invoice_line_id": "uuid", "description": "string", "cost": "money", "asset_class_id": "uuid", "in_service_date": "date", "useful_life_months": "int", "supplier_id": "uuid", "dimensions": "object"}`.
- **Response:** `{"capitalization_request_id": "uuid", "status": "ACCEPTED|REJECTED", "asset_id": "uuid", "rejection_reason": "string"}`.
- **Business errors:** `ASSET_CLASS_INVALID`, `COST_INVALID`, `IN_SERVICE_DATE_INVALID`,
  `DUPLICATE_CANDIDATE`.
- **Idempotency:** `capitalization_request_id` unique; replay returns the same asset identifier.
- **Timing:** After invoice posting; does not block the invoice journal.
- **Standalone stub:** A local candidate register with export; returns a deterministic asset identifier.
- **Data ownership:** FAS owns the asset; ACP stores the candidate and returned asset identifier.
- **Conformance scenarios:**
  1. Accepted candidate → request `Capitalized` and asset ID stored.
  2. Rejected candidate with `ASSET_CLASS_INVALID` → request remains `Submitted` with the reason.
  3. Duplicate candidate → same asset returned, no second asset.

#### EXT-ACP-ACR-01 — Request a netting confirmation (v1.0.0)

- **Direction:** Outbound request/response (ACP → ACR).
- **Dependency:** Optional; netting methods disabled without it.
- **Owner:** Accounts Receivable module.
- **Purpose:** Confirm a same-partner receivable available to offset a supplier payable.
- **Trigger:** Payment proposal with method `NETTING` or `OFFSET_RECEIVABLE`.
- **Request:** `{"supplier_id": "uuid", "partner_id": "uuid", "legal_entity_id": "uuid", "currency": "string(3)", "proposed_offset": "money", "netting_date": "date"}`.
- **Response:** `{"netting_confirmation_id": "uuid", "confirmed_amount": "money", "customer_open_item_ids": ["uuid"], "status": "CONFIRMED|REJECTED", "rejection_reason": "string"}`.
- **Business errors:** `NO_ELIGIBLE_RECEIVABLE`, `CURRENCY_MISMATCH`, `PARTNER_NOT_MATCHED`,
  `EXCEEDS_RECEIVABLE`.
- **Idempotency:** Confirmation ID unique; the same request returns the same confirmation.
- **Timing:** Before the proposal is locked; the confirmation is valid for the stated netting date only.
- **Standalone stub:** A local receivable register with test balances and confirmations.
- **Data ownership:** ACR owns the customer open items; ACP stores the confirmation and applies the payable
  side only.
- **Conformance scenarios:**
  1. Confirmed 1,500.00 offset → ACP settles the payable and posts the netting journal.
  2. Rejected with `NO_ELIGIBLE_RECEIVABLE` → netting line excluded with that reason.
  3. Confirmation for a different currency → rejected with ACP-E-017.

#### EXT-ACP-TAX-01 — Request external tax calculation (v1.0.0)

- **Direction:** Outbound request/response (ACP → external tax service).
- **Dependency:** Optional; local calculation from TaxCodeView substitutes.
- **Owner:** External tax service.
- **Purpose:** Calculate tax or validate a tax treatment for an invoice line.
- **Trigger:** Capture or recalculation when the legal entity uses the external service.
- **Request:** `{"supplier_country": "string(2)", "legal_entity_country": "string(2)", "tax_code_id": "uuid", "taxable_base": "money", "line_category": "string", "document_date": "date", "reverse_charge": "bool"}`.
- **Response:** `TaxCalculationView` per §2.2.14 plus `calculation_id`.
- **Business errors:** `TAX_CODE_UNKNOWN`, `JURISDICTION_UNSUPPORTED`, `SERVICE_UNAVAILABLE`,
  `BASE_INVALID`.
- **Idempotency:** `calculation_id` unique per request; repeating with the same inputs returns the same
  result.
- **Timing:** Before the tax line is committed; the result is snapshotted.
- **Standalone stub:** A local calculator that applies the TaxCodeView rate, recoverability, and
  reverse-charge flag with the same rounding.
- **Data ownership:** ACP stores the tax result and source; the service stores its calculation record.
- **Conformance scenarios:**
  1. Service returns 5% on 10,000.00 → tax line 500.00 and recoverable 500.00.
  2. Service unavailable → ACP uses the local tax code and marks the source `LOCAL_FALLBACK`.
  3. Service returns a rate that conflicts with the effective tax code → ACP holds the invoice for Tax
     Accountant review with ACP-E-022.

### 7.4 Published Events

Event names follow the canonical `evt.<module>.<object>.<action>` convention *(shared definition, locally
restated)*. All events in this section are version `1.0.0`; the envelope's `version` field carries the
event version.
All events use the envelope below. `event_id` is the idempotency key; consumers must ignore a duplicate
`event_id` and must tolerate unknown optional fields. Ordering is per the stated key. Payload field names
follow the entity names in §2.1. Three events extend the canonical ACP event set additively and are
versioned with it: `evt.acp.debit_note.posted`, `evt.acp.payment.failed`, and
`evt.acp.invoice.hold_changed`.

```json
{
  "event_id": "uuid",
  "event": "evt.acp.invoice.posted",
  "version": "1.0.0",
  "occurred_at": "2026-12-06T10:15:00+04:00",
  "producer": "ACP",
  "key": "legal_entity_id + invoice_id",
  "payload": {}
}
```

#### 7.4.1 evt.acp.invoice.submitted

- **Trigger:** Invoice or note moves from `Draft` or `PendingMatch` to `Submitted`.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** Approval service, ACP reporting.
- **Duplicate behavior:** Ignored by `event_id`; a repeated submission of the same document version is
  ignored.

```json
{"invoice_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "invoice_type": "string",
 "gross_amount": "money", "submitted_by": "uuid", "submitted_at": "datetime"}
```

#### 7.4.2 evt.acp.invoice.approved

- **Trigger:** All required approval steps complete.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** ACP payment planning, GNL view, reporting.
- **Duplicate behavior:** Ignored by `event_id`; approval is idempotent per document version.

```json
{"invoice_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "gross_amount": "money",
 "approved_by": "uuid", "approved_at": "datetime", "approval_policy_id": "uuid"}
```

#### 7.4.3 evt.acp.invoice.posted

- **Trigger:** Invoice journal accepted by the ledger and open item created.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** GNL, MCR, CSB, PDC, reporting.
- **Duplicate behavior:** Ignored by `event_id`; `journal_id` is the authoritative posting reference.

```json
{"invoice_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "gross_amount": "money",
 "due_date": "date", "journal_id": "uuid", "posted_at": "datetime"}
```

#### 7.4.4 evt.acp.invoice.reversed

- **Trigger:** Posted invoice reversed.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** GNL, MCR, PDC, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a second reversal of the same journal is rejected.

```json
{"invoice_id": "uuid", "legal_entity_id": "uuid", "reversal_journal_id": "uuid", "reason": "string",
 "reversed_at": "datetime"}
```

#### 7.4.5 evt.acp.credit_note.posted

- **Trigger:** Credit note posted and credit open item created.
- **Ordering key:** `legal_entity_id + credit_note_id`.
- **Consumers:** GNL, MCR, reporting.
- **Duplicate behavior:** Ignored by `event_id`; `journal_id` prevents a second posting.

```json
{"credit_note_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "amount": "money",
 "journal_id": "uuid", "posted_at": "datetime"}
```

#### 7.4.6 evt.acp.debit_note.posted

- **Trigger:** Debit note posted and debit open item created.
- **Ordering key:** `legal_entity_id + debit_note_id`.
- **Consumers:** GNL, reporting.
- **Duplicate behavior:** Ignored by `event_id`; `journal_id` prevents a second posting.

```json
{"debit_note_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "amount": "money",
 "journal_id": "uuid", "posted_at": "datetime"}
```

#### 7.4.7 evt.acp.payment.proposed

- **Trigger:** Payment proposal locked and payments created.
- **Ordering key:** `legal_entity_id + payment_run_id`.
- **Consumers:** CSB, PDC, treasury reporting.
- **Duplicate behavior:** Ignored by `event_id`; the run's locked lines are authoritative.

```json
{"payment_run_id": "uuid", "legal_entity_id": "uuid", "payment_ids": ["uuid"],
 "total_amount": "money", "value_date": "date", "payment_method": "string"}
```

#### 7.4.8 evt.acp.payment.executed

- **Trigger:** Payment instructed and settlement journal accepted, or instrument registered.
- **Ordering key:** `legal_entity_id + payment_id`.
- **Consumers:** GNL, CSB, PDC, MCR, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a replay does not re-apply settlement.

```json
{"payment_id": "uuid", "legal_entity_id": "uuid", "supplier_id": "uuid", "amount": "money",
 "bank_account_id": "uuid", "journal_id": "uuid", "method": "string", "executed_at": "datetime"}
```

#### 7.4.9 evt.acp.payment.failed

- **Trigger:** Payment fails, is stopped, or is returned.
- **Ordering key:** `legal_entity_id + payment_id`.
- **Consumers:** GNL, CSB, PDC, treasury reporting.
- **Duplicate behavior:** Ignored by `event_id`; the payment status is authoritative.

```json
{"payment_id": "uuid", "legal_entity_id": "uuid", "outcome": "FAILED|RETURNED|STOPPED",
 "reason": "string", "failed_at": "datetime", "reversal_journal_id": "uuid"}
```

#### 7.4.10 evt.acp.payment.reversed

- **Trigger:** Payment accounting and settlement reversed.
- **Ordering key:** `legal_entity_id + payment_id`.
- **Consumers:** GNL, CSB, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a second reversal of the same payment is rejected.

```json
{"payment_id": "uuid", "legal_entity_id": "uuid", "reversal_journal_id": "uuid", "reason": "string",
 "reversed_at": "datetime"}
```

#### 7.4.11 evt.acp.invoice.settled

- **Trigger:** Open item outstanding becomes zero through payment, credit, advance, discount, withholding,
  write-off, or a combination.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** GNL, MCR, reporting.
- **Duplicate behavior:** Ignored by `event_id`; emitted once per open item.

```json
{"invoice_id": "uuid", "open_item_id": "uuid", "legal_entity_id": "uuid", "settled_amount": "money",
 "settlement_date": "date", "fx_difference": "money", "settlement_type": "string"}
```

#### 7.4.12 evt.acp.invoice.hold_changed

- **Trigger:** A hold is applied to or released from a document.
- **Ordering key:** `legal_entity_id + invoice_id`.
- **Consumers:** Payment planning, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the hold record is authoritative.

```json
{"invoice_id": "uuid", "legal_entity_id": "uuid", "hold_id": "uuid",
 "hold_type": "string", "status": "Active|Released", "reason": "string", "changed_at": "datetime"}
```

### 7.5 Consumed Events

ACP consumes the events below at version `1.0.0`. A consumer accepts the same major version, ignores
unknown event types after logging, and tolerates unknown optional fields. For every event, a duplicate
`event_id` is ignored; an out-of-order event for an object that has already advanced is applied only if the
handler's state table permits it, otherwise it is stored as an exception for reconciliation.

| Event | Producer | ACP behavior | Duplicate / out-of-order |
|---|---|---|---|
| `evt.gnl.journal.posted` | GNL | Records the accepted journal reference against the ACP document. | Duplicate ignored; a later event for an older document version is ignored. |
| `evt.gnl.journal.reversed` | GNL | Flags the ACP document for reconciliation; ACP does not change its own status automatically. | Duplicate ignored; out-of-order reversal before posting is held as an exception. |
| `evt.gnl.period.status_changed` | GNL | Refreshes the period cache; blocks new postings to a closed period. | Last event by `effective_at` wins; stale events ignored. |
| `evt.csb.payment.settled` | CSB | Processes settlement exactly as EXT-ACP-CSB-02; resolves the payment by `payment_id` when present, otherwise by `payment_reference` plus bank account and amount. | Idempotent by `confirmation_id`; a return after settlement is handled by EXT-ACP-CSB-02. |
| `evt.csb.reconciliation.completed` | CSB | Provides bank reconciliation evidence for ACP control reconciliation. | Duplicate ignored; stored as evidence. |
| `evt.pdc.cheque.cleared` | PDC | Marks the PDC payment `Settled`. | Duplicate ignored; a bounce after clearing is handled by a separate event. |
| `evt.pdc.cheque.bounced` | PDC | Reopens the invoice and reverses the PDC settlement. | Duplicate ignored; a bounce for an already reopened invoice is recorded only. |
| `evt.pdc.cheque.cancelled` | PDC | Cancels the PDC request and reopens the invoice if it was settled. | Duplicate ignored; cancellation after clearing is rejected as an exception. |
| `evt.mcr.rate.published` | MCR | Refreshes the local rate cache for subsequent documents; existing snapshots are unchanged. | Last published rate by `effective_date` wins. |
| `evt.fas.asset.capitalized` | FAS | Updates the capitalization request to `Capitalized` with the asset identifier. | Duplicate ignored; a second asset for one request is an exception. |

### 7.6 General Ledger Posting Contract

ACP is the only module that posts supplier-invoice, supplier-payment, supplier-withholding, and
supplier-write-off entries. This section defines exactly what ACP emits, so the ledger contract can be
implemented and tested from this document alone.

#### 7.6.1 Journal entry schema

```json
{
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
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_code": "610100",
      "account_purpose": "AP_EXPENSE",
      "debit": "4000.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "4000.00",
      "exchange_rate": "1.0000000",
      "dimensions": {"cost_center": "CC-100", "project": "PRJ-7"},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Office supplies"
    },
    {
      "line_no": 2,
      "account_code": "145100",
      "account_purpose": "AP_INPUT_TAX",
      "debit": "200.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "200.00",
      "exchange_rate": "1.0000000",
      "dimensions": {"cost_center": "CC-100"},
      "partner_id": "uuid",
      "tax_code": "US-TX-5",
      "memo": "Input tax"
    },
    {
      "line_no": 3,
      "account_code": "211000",
      "account_purpose": "AP_TRADE",
      "debit": "0.00",
      "credit": "4200.00",
      "currency": "USD",
      "transaction_amount": "4200.00",
      "exchange_rate": "1.0000000",
      "dimensions": {"supplier": "SUP-0041"},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Trade payable"
    }
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

For a foreign-currency journal, `transaction_currency` is the document currency, each line carries
`transaction_amount` and `exchange_rate` (1 unit of document currency = rate units of functional currency),
and `debit`/`credit` are the functional-currency amounts rounded once per line. The sum of functional debits
must equal the sum of functional credits to the functional minor unit.

#### 7.6.2 Account purpose mapping

Purposes are mapped per legal entity and ledger by configuration. The names follow the canonical account
purpose catalog *(shared definition, locally restated)*; ACP adds `AP_EXPENSE`, `AP_INVENTORY`,
`AP_INPUT_TAX`, `AP_PRICE_VARIANCE`, `AP_NETTING_CLEARING`, and `TAX_REVERSE_CHARGE_PAYABLE`. The mapping
table is maintained by the Financial Controller and is effective-dated; a missing mapping blocks posting
with ACP-E-005.

| Purpose | Normal balance | Used by ACP for | Required dimensions |
|---|---|---|---|
| `AP_TRADE` | Credit | Supplier trade payable control | Supplier, legal entity |
| `AP_EXPENSE` | Debit | Expense and service lines | Cost centre or project as configured |
| `AP_INVENTORY` | Debit | Inventory and goods lines | Inventory organization or project |
| `AP_INPUT_TAX` | Debit | Recoverable input tax | Tax jurisdiction |
| `AP_PRICE_VARIANCE` | Debit or credit | Price difference on matched receipts | Cost centre or project |
| `AP_GR_IR` | Debit or credit | Goods received not invoiced and invoiced not received | Purchase-order line or supplier |
| `AP_ADVANCE` | Debit | Supplier advances paid | Supplier, purchase order |
| `AP_PREPAYMENT` | Debit | Prepayments before invoice | Supplier, purchase order |
| `AP_WITHHOLDING_PAYABLE` | Credit | Withholding tax liability | Jurisdiction |
| `AP_DISCOUNT_RECEIVED` | Credit | Early-payment discount taken | Supplier, cost centre |
| `AP_WRITE_OFF` | Debit | Small or irrecoverable balance write-off | Cost centre, reason |
| `AP_RETURN` | Credit or debit | Return-to-supplier adjustment | Supplier, reason |
| `AP_NETTING_CLEARING` | Credit | Payable side of same-partner netting | Partner, netting confirmation |
| `TAX_REVERSE_CHARGE_PAYABLE` | Credit | Reverse-charge tax liability | Jurisdiction |
| `PDC_ISSUED_CLEARING` | Credit | Issued post-dated cheque payable | Supplier, cheque reference |
| `FX_GAIN_REALIZED` | Credit | Realized exchange gain | Currency pair |
| `FX_LOSS_REALIZED` | Debit | Realized exchange loss | Currency pair |
| `ROUNDING` | Debit or credit | Document rounding residual | Legal entity |
| `BANK_MAIN` | Credit | Bank account used for payment | Bank account |
| `CASH_MAIN` | Credit | Cash account used for payment | Cash account |
| `INTERCOMPANY_PAYABLE` | Credit | Affiliate payable, where the legal entity configures it instead of AP_TRADE | Counterparty legal entity |

#### 7.6.3 Journal acceptance rules restated

1. Debits equal credits in functional currency to the minor unit.
2. Every line carries an `account_purpose` mapped to a valid account in the ledger chart.
3. `source_event_id` is unique per ledger; a replay returns the original journal and posts nothing.
4. The posting period is `Open`, or `SoftClosed` with adjustment authority; otherwise the journal is
   rejected with `GNL-E-009`.
5. A posted journal is immutable; corrections are reversals or reclassification journals.
6. A reversal mirrors every line, references `reverses_journal_id`, and uses the configured reversal date
   rule.
7. Transaction-currency amounts and rates are retained; functional amounts are rounded once per line and
   any residual is assigned to `ROUNDING` so the journal balances.
8. Dimension requirements are enforced per account.
9. Control-account postings equal the subledger movement for the same source event.
10. A rejected journal leaves the ACP document unposted; ACP stores the error and allows correction and
    retry.

**GNL error mapping used by ACP.** ACP treats the following GNL codes as a local contract; they determine the
ACP recovery action and are stored on the posting attempt. This mapping is ACP's own restatement and does
not require the GNL specification to interpret.

| GNL code | Meaning | ACP recovery action |
|---|---|---|
| `GNL-E-009` | Period does not accept posting | Keep the document pre-posting; retry after the date changes or period authority is granted. |
| `GNL-E-001` | Unbalanced or incomplete journal | Treat as a defect; block the document and correct the journal content before retrying. |
| `GNL-E-002` | Invalid ledger or account configuration | Block posting; route to the Financial Controller for configuration correction. |
| `GNL-E-003` | Blocked account | Block posting; select another account or obtain release authority. |
| `GNL-E-004` | Duplicate conflicting source event | Return the original journal for an identical replay; a corrected attempt uses a new `source_event_id`. |
| `GNL-E-005` | Account purpose not mapped | Block posting; correct the purpose-to-account mapping. |
| `GNL-E-006` | Control movement mismatch | Hold the posting; reconcile the subledger movement to the control account before retrying. |
| `GNL-E-008` | Required dimension missing | Block posting; complete the mandatory dimensions. |
| `GNL-E-012` | Rate missing | Block posting; publish or approve the required rate. |

#### 7.6.4 Posting templates

Every template balances. Amounts are in the document or functional currency as stated, and the totals row
proves debits equal credits.

**T-01 — Supplier invoice, expense, fully recoverable input tax, no withholding.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_EXPENSE` | 4,000.00 | |
| 2 | `AP_INPUT_TAX` | 200.00 | |
| 3 | `AP_TRADE` | | 4,200.00 |
| **Total** | | **4,200.00** | **4,200.00** |

**T-02 — Supplier invoice matched to a receipt in clearing mode, with price variance.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_GR_IR` | 6,000.00 | |
| 2 | `AP_PRICE_VARIANCE` | 200.00 | |
| 3 | `AP_INPUT_TAX` | 310.00 | |
| 4 | `AP_TRADE` | | 6,510.00 |
| **Total** | | **6,510.00** | **6,510.00** |

**T-03 — Supplier invoice with withholding tax at invoice.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_EXPENSE` | 4,000.00 | |
| 2 | `AP_INPUT_TAX` | 200.00 | |
| 3 | `AP_TRADE` | | 4,120.00 |
| 4 | `AP_WITHHOLDING_PAYABLE` | | 80.00 |
| **Total** | | **4,200.00** | **4,200.00** |

The later payment uses the T-07 pattern for 4,120.00; the withholding liability is cleared by T-10.

**T-04 — Supplier credit note.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 1,050.00 | |
| 2 | `AP_EXPENSE` | | 1,000.00 |
| 3 | `AP_INPUT_TAX` | | 50.00 |
| **Total** | | **1,050.00** | **1,050.00** |

**T-05 — Supplier debit note.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_EXPENSE` | 500.00 | |
| 2 | `AP_INPUT_TAX` | 25.00 | |
| 3 | `AP_TRADE` | | 525.00 |
| **Total** | | **525.00** | **525.00** |

**T-06 — Supplier payment with discount and withholding at payment.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 4,200.00 | |
| 2 | `AP_DISCOUNT_RECEIVED` | | 80.00 |
| 3 | `AP_WITHHOLDING_PAYABLE` | | 80.00 |
| 4 | `BANK_MAIN` | | 4,040.00 |
| **Total** | | **4,200.00** | **4,200.00** |

Discount-only variant of T-06 (no withholding): debit `AP_TRADE` 4,200.00; credit
`AP_DISCOUNT_RECEIVED` 80.00; credit `BANK_MAIN` 4,120.00; total 4,200.00 on both sides.

**T-07 — Supplier payment, no deductions.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 4,120.00 | |
| 2 | `BANK_MAIN` | | 4,120.00 |
| **Total** | | **4,120.00** | **4,120.00** |

**T-08 — Partial settlement with realized exchange loss.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 440.00 | |
| 2 | `FX_LOSS_REALIZED` | 20.00 | |
| 3 | `BANK_MAIN` | | 460.00 |
| **Total** | | **460.00** | **460.00** |

**T-09 — Partial settlement with realized exchange gain.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 660.00 | |
| 2 | `FX_GAIN_REALIZED` | | 12.00 |
| 3 | `BANK_MAIN` | | 648.00 |
| **Total** | | **660.00** | **660.00** |

**T-10 — Withholding tax remittance.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_WITHHOLDING_PAYABLE` | 80.00 | |
| 2 | `BANK_MAIN` | | 80.00 |
| **Total** | | **80.00** | **80.00** |

**T-11 — Write-off of a small balance.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_WRITE_OFF` | 25.00 | |
| 2 | `AP_TRADE` | | 25.00 |
| **Total** | | **25.00** | **25.00** |

**T-12 — Supplier advance or prepayment paid, then applied.**

Advance variant:

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_ADVANCE` | 2,000.00 | |
| 2 | `BANK_MAIN` | | 2,000.00 |
| **Total** | | **2,000.00** | **2,000.00** |

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 2,000.00 | |
| 2 | `AP_ADVANCE` | | 2,000.00 |
| **Total** | | **2,000.00** | **2,000.00** |

Prepayment variant:

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_PREPAYMENT` | 2,000.00 | |
| 2 | `BANK_MAIN` | | 2,000.00 |
| **Total** | | **2,000.00** | **2,000.00** |

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 2,000.00 | |
| 2 | `AP_PREPAYMENT` | | 2,000.00 |
| **Total** | | **2,000.00** | **2,000.00** |

**T-13 — GR/IR accrual and reversal (auto-reverse mode).**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_INVENTORY` | 6,000.00 | |
| 2 | `AP_GR_IR` | | 6,000.00 |
| **Total** | | **6,000.00** | **6,000.00** |

Reversal on the first day of the next period: debit `AP_GR_IR` 6,000.00, credit `AP_INVENTORY` 6,000.00.

**T-14 — Invoice received not goods deferral and reversal.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_GR_IR` | 4,000.00 | |
| 2 | `AP_EXPENSE` | | 4,000.00 |
| **Total** | | **4,000.00** | **4,000.00** |

Reversal when the goods are received: debit `AP_EXPENSE` 4,000.00, credit `AP_GR_IR` 4,000.00.

**T-15 — PDC issuance and reinstatement.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 3,000.00 | |
| 2 | `PDC_ISSUED_CLEARING` | | 3,000.00 |
| **Total** | | **3,000.00** | **3,000.00** |

On bounce or cancellation before clearing: debit `PDC_ISSUED_CLEARING` 3,000.00, credit `AP_TRADE`
3,000.00. PDC's own clearing leg (not posted by ACP) is shown in §7.6.8.

**T-16 — Same-partner netting, payable side.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_TRADE` | 1,500.00 | |
| 2 | `AP_NETTING_CLEARING` | | 1,500.00 |
| **Total** | | **1,500.00** | **1,500.00** |

**T-17 — Reverse-charge tax.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_EXPENSE` | 1,000.00 | |
| 2 | `AP_INPUT_TAX` | 200.00 | |
| 3 | `AP_TRADE` | | 1,000.00 |
| 4 | `TAX_REVERSE_CHARGE_PAYABLE` | | 200.00 |
| **Total** | | **1,200.00** | **1,200.00** |

**T-18 — Document rounding residual.**

| Line | Purpose | Debit | Credit |
|---|---|---|---|
| 1 | `AP_EXPENSE` | 10.00 | |
| 2 | `AP_INPUT_TAX` | 0.70 | |
| 3 | `ROUNDING` | 0.01 | |
| 4 | `AP_TRADE` | | 10.71 |
| **Total** | | **10.71** | **10.71** |

Template variants: a cash payment credits `CASH_MAIN` instead of `BANK_MAIN`; a credit note for a physical
return may credit `AP_RETURN` instead of `AP_EXPENSE` when the return is valued separately; an
intercompany payable may map `AP_TRADE` to `INTERCOMPANY_PAYABLE` where the legal entity configures it. The
discount line in T-06 is the discount template; without withholding, omit line 3 and credit `BANK_MAIN`
4,120.00 instead of 4,040.00.

#### 7.6.5 Period and reversal rules

- Invoices post to the period containing `posting_date`, which defaults to the invoice date but may be
  changed within the open period by an authorised actor.
- Payments post to the period containing the value date, not the proposal date.
- Accruals and deferrals post to the period being closed; their reversals post to the first open period
  of the next fiscal period, or to the configured reversal date.
- A reversal of a posted invoice must occur in an open period; if the original period is closed, the
  reversal posts to the current open period with a reference to the original.
- A payment reversal posts to the period of the return or failure date.
- Reclassification between `AP_TRADE` and `PDC_ISSUED_CLEARING` follows the same period rules.
- No ACP journal posts to a `Closed` or `PermanentlyClosed` period. `SoftClosed` requires adjustment
  authority recorded on the journal.

#### 7.6.6 Rounding and residual rules

- Line functional amounts are rounded to the functional currency minor units once.
- Tax is rounded per line or per document according to the tax code. When rounded per line, the document
  tax amount is the sum of the rounded tax lines; when rounded per document, the document tax is rounded
  once from the total taxable base.
- The invoice gross is the supplier's stated gross. If `ABS(gross − net − tax) <= 0.05`, the difference is
  posted to `ROUNDING` as a debit when gross exceeds net plus tax and as a credit when it is lower (T-18);
  otherwise the invoice is rejected with ACP-E-004.
- Discounts, withholding, and FX differences are calculated from rounded functional amounts, so the
  settlement journal balances exactly.
- A journal may not contain an implicit balancing line. The only permitted residual purpose is `ROUNDING`,
  and it must be named.
- Installment residuals are assigned to the last open item at creation, not at payment.

#### 7.6.7 Idempotency and rejection behaviour

- `source_event_id` is generated once per business event and reused on every retry. The ledger returns the
  original `journal_id` for a replay.
- ACP stores the journal outcome: `Pending`, `Accepted`, or `Rejected`, with the ledger error code.
- On rejection, the ACP document stays in its pre-posting state (`Approved` for invoices, `Approved` for
  payments), the open item is not created or not settled, and the actor sees the business message.
- ACP retries only after correction; a retry with the same `source_event_id` and corrected content is
  rejected by the ledger as a duplicate, so ACP generates a new `source_event_id` for a corrected attempt
  and records the superseded attempt.
- If the ledger is unavailable, ACP queues the journal with a `Pending` outcome and does not report the
  document as posted. The queue is visible in the posting-exception report.

#### 7.6.8 PDC issuance and clearing chain

| Step | Posted by | Debit | Credit | Amount |
|---|---|---|---|---|
| Cheque registered | ACP | `AP_TRADE` | | 3,000.00 |
| | ACP | | `PDC_ISSUED_CLEARING` | 3,000.00 |
| Cheque cleared | PDC | `PDC_ISSUED_CLEARING` | | 3,000.00 |
| | PDC | | `BANK_MAIN` | 3,000.00 |
| Cheque bounced before clearing | ACP | `PDC_ISSUED_CLEARING` | | 3,000.00 |
| | ACP | | `AP_TRADE` | 3,000.00 |
| Cheque returned after clearing | PDC | `BANK_MAIN` | | 3,000.00 |
| | PDC | | `PDC_ISSUED_CLEARING` | 3,000.00 |
| Liability reinstated after return | ACP | `PDC_ISSUED_CLEARING` | | 3,000.00 |
| | ACP | | `AP_TRADE` | 3,000.00 |

ACP emits only the rows marked ACP. PDC's rows are part of PDC's own contract and are shown to prove the
clearing account nets to zero. If PDC posts the bank leg, ACP must not also post it.

#### 7.6.9 Events with no accounting consequence

The following events deliberately produce no journal: invoice submission, invoice approval, hold
application and release, proposal creation, proposal approval and locking before payment, dispute
creation and closure without a financial adjustment, supplier statement reconciliation, bank-detail
change, duplicate assessment, and capitalization candidate creation. Fixed-asset capitalization,
depreciation, bank charges, bank interest, and unrealized revaluation are posted by the owning modules, not
by ACP. Where an event has a financial effect, the effect is posted by the template named above, not by the
event itself.

### 7.7 Standalone and Degraded Modes

ACP must be usable with only the GNL stub, manual payment confirmation, a single currency, and PDC, FAS, and CSB
disabled. The following modes are supported; each records its mode on the document or payment so that
reports can show how the business fact was produced.

#### 7.7.1 Minimum standalone configuration

| Setting | Value in minimum standalone mode |
|---|---|
| Ledger | GNL journal stub, single ledger, single functional currency |
| Currencies | One functional currency only; all documents in that currency |
| Supplier master | Local supplier register stub |
| Payment terms and tax codes | Local configuration tables |
| Procurement | Local purchase-order and receipt registers, or non-PO invoice types |
| Payment execution | Manual confirmation with bank reference and second-actor verification |
| PDC | Disabled |
| Fixed assets | Disabled; capitalization candidates retained and exported |
| Receivables netting | Disabled |
| External tax service | Disabled; local tax calculation |
| Approval and SoD | Fully enabled; not degraded |

#### 7.7.2 Degraded mode matrix

| Peer absent | Capability lost | Still works | Actor message (business terms) | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| GNL (implementation absent) | Real ledger posting, period control by GNL, trial balance | Capture, matching, approval, settlement, reporting; journals go to the stub | "Posting is recorded in the acceptance ledger; the journal will be replayed to the live ledger." | Journal payload with `source_event_id`, period, accounts, and status `Pending` | No for real accounting; yes for development and acceptance only |
| MCR | Published rates, rate types, revaluation input, multi-currency automation | Single currency; manual rates with approval; realized FX still calculated | "A manual exchange rate is required and must be approved before posting." | Rate, source `MANUAL`, approver, and rate date on the document | Yes, single currency; multi-currency only with approved manual rates |
| CSB | Bank execution, bank statement, bank reconciliation, bank-initiated charges | Proposals, instruction file, payment records, manual settlement confirmation | "Payment will be executed outside ACP; record the bank reference and obtain second verification." | Instruction content, confirmation reference, value date, confirmer | Yes, with dual-control manual confirmation |
| PDC | Post-dated cheque issuance, custody, clearing, dishonour handling | All other payment methods; existing PDC requests remain visible | "Post-dated cheques are not available; choose another method." | PDC request records and any registered cheque reference | Yes, with PDC method disabled |
| FAS | Asset creation, capitalization, depreciation | Invoice posting, candidate creation, export | "The asset will be capitalized separately; the candidate has been recorded." | Capitalization candidate with cost, class, in-service date | Yes; capitalization is manual outside ACP |
| ACR | Same-partner netting and offset against receivable | All other payment methods; normal settlement | "Netting is not available; pay the payable in full or use another method." | Netting request and any confirmation for later replay | Yes, with netting methods disabled |
| Tax service | External tax determination and validation | Local tax codes, manual tax with Tax Accountant validation | "Tax is calculated locally; the Tax Accountant must validate manual entries." | Tax lines with source `LOCAL` or `MANUAL`, validator | Yes, with Tax Accountant sign-off |
| Supplier master | Authoritative supplier identity and status | Local supplier register with version history and dual-control bank details | "Supplier data is maintained locally; bank-detail changes need independent verification." | Supplier records and snapshots marked `LOCAL_MASTER` | Yes, where the local register is designated as the master for the ACP scope |
| Payment-term and tax configuration | Central policy maintenance | Local effective-dated terms, tax codes, and withholding codes | "Term and tax policy is maintained locally and must be reviewed by the Tax Accountant." | Configuration records with version and effective dates | Yes, with Tax Accountant and Financial Controller ownership |
| Procurement evidence | PO matching, three-way and four-way match, GR/IR accrual from receipts | Non-PO invoice types, two-way match only if a local PO exists, manual accrual | "Purchase-order evidence is unavailable; this invoice follows the non-PO approval path." | Invoice type, reason, Supervisor approval, manual accrual evidence | Yes, only where no PO process exists; otherwise not allowed |

#### 7.7.3 Rules common to all degraded modes

- A degraded mode never relaxes approval, segregation of duties, duplicate detection, or bank-detail
  verification.
- Every document created in a degraded mode carries `interface_mode` (`STUB`, `MANUAL`, `DISABLED`) and
  the reason, visible in reports and audit.
- When the missing peer becomes available, ACP replays pending journals, confirmations, and netting
  requests through the same idempotent interface; it does not recreate documents.
- Every outbound request is retried with the same idempotency key until it succeeds, is rejected on
  business grounds, or is cancelled by an authorised actor. A request that cannot be completed is stored
  as pending with its business content, shown in the posting or payment exception report, and never
  silently dropped.
- A production deployment must record, in its configuration evidence, which degraded modes are active and
  who approved them.
- The manual payment confirmation procedure requires two actors: one records the bank reference and
  outcome, another verifies it. Both are stored on the payment.
- A manual exchange rate requires approval by the Tax Accountant or Financial Controller and is marked
  `MANUAL_APPROVED`.
- PDC disabled does not permit ACP to treat the cheque as cleared; existing requests remain `Requested` or
  `Registered` and are resolved through the cheque register when it becomes available.

### 7.8 Contract Test Scenarios

The stub kit is the set of local doubles described in §7.2 and §7.3. It must be able to produce every
state needed by the scenarios below. Scenario IDs are stable and are used in acceptance evidence.

#### 7.8.1 Stub kit requirements

| Stub | Minimum behaviour |
|---|---|
| Supplier stub | Create, update, deactivate suppliers; version history; bank references; tax and withholding profiles; deliberate unavailable mode |
| Term and tax stub | Effective-dated terms, tax codes, withholding codes; reject expired or missing codes |
| Procurement stub | Purchase orders with lines, partial receipts, inspection status, reversed receipts, closed POs |
| GNL journal stub | Accept balanced journals only; enforce open periods, valid accounts, dimensions, and `source_event_id` uniqueness; return deterministic journal IDs |
| GNL validation stub | Return period status and account validity; support a closed-period mode |
| Rate stub | Published and unpublished rates by date and type; inverse-direction entries; missing-rate mode |
| Exposure stub | Produce open-item exposure by as-of date and currency; freeze the close snapshot |
| Bank stub | Accept or reject instructions; record bank references; produce settled, failed, returned, and duplicate confirmations |
| PDC stub | Register, clear, bounce, replace, cancel cheques; preserve cheque identifiers |
| FAS stub | Accept or reject capitalization candidates; return an asset ID |
| ACR stub | Hold test receivable balances; confirm or reject netting |
| Tax service stub | Return a configured tax result or an unavailable error |

#### 7.8.2 Scenario matrix

| ID | Interface | Given | When | Then |
|---|---|---|---|---|
| CTS-01 | EXT-ACP-SUP-01 | Active supplier with USD and net-30 term | Invoice capture reads the supplier | Supplier view returned; snapshot stored; capture proceeds |
| CTS-02 | EXT-ACP-SUP-01 | Supplier status `Inactive` | Invoice capture reads the supplier | ACP-E-001; no invoice persisted |
| CTS-03 | EXT-ACP-SUP-01 | Supplier stub set to unavailable | Invoice capture reads the supplier | Capture blocked with a dependency message; existing invoices readable |
| CTS-04 | EXT-ACP-TERM-01 | Term "2/10 net 30 EOM" effective on the invoice date | Invoice is captured and posted | Term snapshot stored; later term change does not alter the schedule |
| CTS-05 | EXT-ACP-TERM-01 | Tax code expired before the invoice date | Invoice capture reads the tax code | ACP-E-022; invoice not posted |
| CTS-06 | EXT-ACP-PROC-01 | PO 100 units at 10.00; receipt 98; invoice 98 at 10.20 | Three-way match runs | Quantity passes, price passes at 2.00%, amount fails at 19.60 vs 9.80; exception raised |
| CTS-07 | EXT-ACP-PROC-01 | PO closed after partial receipt; one receipt reversed | Three-way match runs | Only non-reversed received quantity counts; closed line flagged; result is explicit |
| CTS-08 | EXT-ACP-PROC-01 | Procurement stub unavailable | PO invoice is submitted | Invoice remains `PendingMatch`; non-PO path remains available with Supervisor approval |
| CTS-09 | EXT-ACP-GNL-02 | Open period, valid accounts and dimensions | Invoice is submitted for posting | Validation succeeds and the journal is emitted |
| CTS-10 | EXT-ACP-GNL-02 | Period `Closed` | Invoice is submitted for posting | ACP-E-002; invoice remains `Approved`; no open item created |
| CTS-11 | EXT-ACP-GNL-01 | Balanced invoice journal, open period | Journal is posted | Accepted with `journal_id`; open item created |
| CTS-12 | EXT-ACP-GNL-01 | Same journal replayed with the same `source_event_id` | Replay is posted | Original `journal_id` returned; no second journal or open item |
| CTS-13 | EXT-ACP-GNL-01 | Journal debits 4,200.00 and credits 4,199.99 | Journal is posted | `GNL-E-001`; no partial posting; invoice remains `Approved` |
| CTS-14 | EXT-ACP-MCR-01 | Published SPOT rate 1.1000 for EUR to USD on the posting date | EUR invoice is posted | Functional liability 1,100.00; rate source recorded |
| CTS-15 | EXT-ACP-MCR-01 | No rate for the date, manual rate 1.0950 approved | EUR invoice is posted | Functional liability 1,095.00; source `MANUAL_APPROVED`; approver stored |
| CTS-16 | EXT-ACP-CSB-01 | Approved payment of 1,676.00 USD with verified details | Instruction is sent | Accepted with bank reference; payment `SentToBank` |
| CTS-17 | EXT-ACP-CSB-02 | Payment already `Settled` | The same settlement confirmation is delivered twice | Second delivery ignored; allocations applied once |
| CTS-18 | EXT-ACP-CSB-02 | Payment `Settled` | Return confirmation with reason "account closed" is processed | Payment `Returned`; settlement reversed; invoice reopened |
| CTS-19 | EXT-ACP-PDC-01 | Approved PDC payment of 3,000.00, cheque date 2027-02-15 | Request is sent | `Registered` with cheque ID; ACP posts T-15; payment `SentToBank` |
| CTS-20 | EXT-ACP-PDC-02 | Registered cheque | Bounce notification is processed | Payment `Returned`; T-15 reinstatement posted; invoice reopened |
| CTS-21 | EXT-ACP-FAS-01 | Posted asset candidate of 12,000.00 | Candidate is sent | FAS returns asset ID; request `Capitalized` |
| CTS-22 | EXT-ACP-ACR-01 | Supplier payable 1,500.00 and confirmed receivable 1,500.00 | Netting request is sent | Confirmation returned; ACP posts T-16; payable settled |
| CTS-23 | EXT-ACP-TAX-01 | External service returns 5% on 10,000.00 | Tax line is requested | Tax 500.00; recoverable 500.00; source recorded |
| CTS-24 | All stubs | Minimum standalone configuration | Full cycle: capture, match, approve, post to stub, propose, manual confirmation, settle, age, accrue, reconcile | Cycle completes with no live peer, all journals balanced, control total equals open items |

#### 7.8.3 Standalone acceptance sequence

1. Create a supplier, term, tax code, purchase order, receipt, bank account, and chart of accounts in the
   stubs.
2. Capture an invoice of 4,200.00 with 4,000.00 net and 200.00 tax; verify duplicate and arithmetic checks.
3. Match three ways against 98 received units; create an exception and resolve it with a corrected invoice.
4. Approve with a different actor; verify SoD rejection when the capturer tries to approve.
5. Post to the journal stub; verify one balanced journal and one open item per installment.
6. Build a proposal with a discount and a credit note; approve and lock it; verify reservations.
7. Confirm payment manually with two actors; verify settlement, allocation, and remittance advice.
8. Return the payment; verify reopening and a new payment for the same item.
9. Run aging, cash forecast, GR/IR accrual, and control reconciliation; verify totals.
10. Replay the invoice journal and the payment confirmation; verify no duplicate effects.

---

## 8. Reports and Inquiries

Reports are defined by business question, grain, parameters, columns, totals, drill-down, recipients, and
reconciliation purpose. No layout or visual design is specified.

### ACP-RPT-001 — Supplier invoice register

- **Business question:** What invoices and notes were captured, approved, and posted in a period?
- **Grain:** One row per document version.
- **Parameters:** Legal entity, date range (invoice, received, or posting date), supplier, invoice type,
  status, currency, match status, approval status.
- **Columns:** Document number, supplier invoice number, supplier, invoice date, received date, posting
  date, currency, net, tax, gross, withholding, status, match status, approval status, journal reference.
- **Totals:** Count and net, tax, gross by currency and status.
- **Drill-down:** `SupplierInvoice`, `MatchResult`, approval evidence, journal.
- **Recipients:** ACP Supervisor, Financial Controller, Internal Auditor.
- **Reconciliation purpose:** Cut-off evidence and completeness of the invoice population.

### ACP-RPT-002 — Approval and hold status

- **Business question:** Which documents are waiting for approval, and which are held?
- **Grain:** One row per document awaiting action.
- **Parameters:** Legal entity, approver, age, hold type, amount range, due date.
- **Columns:** Document number, supplier, gross, functional amount, current step, approver, days waiting,
  hold types, hold reason, escalation level.
- **Totals:** Count and amount by age bucket and approver.
- **Drill-down:** Approval request, hold record, invoice.
- **Recipients:** ACP Supervisor, approvers, Financial Controller.
- **Reconciliation purpose:** Approval backlog and hold exposure.

### ACP-RPT-003 — Match exception report

- **Business question:** Which invoices have quantity, price, amount, or total variances beyond tolerance,
  and how were they dispositioned?
- **Grain:** One row per invoice line and check.
- **Parameters:** Legal entity, date range, supplier, buyer, match type, disposition, tolerance profile.
- **Columns:** Invoice, line, PO line, ordered, received, accepted, invoiced, unit prices, variances,
  tolerance, result, disposition, forced by, reason, age.
- **Totals:** Count and value of exceptions by type and disposition.
- **Drill-down:** Match result, purchase order, receipt, invoice.
- **Recipients:** Procurement Buyer, ACP Supervisor, Financial Controller.
- **Reconciliation purpose:** Match control effectiveness and forced-match review.

### ACP-RPT-004 — Payment proposal preview

- **Business question:** What will be paid in the next run, what is deducted, and what is excluded?
- **Grain:** One row per proposal line and one row per excluded item.
- **Parameters:** Legal entity, currency, payment date, proposal, supplier, method.
- **Columns:** Supplier, invoice, due date, gross, discount, withholding, credits, advances, net payment,
  method, bank account, exclusion reason.
- **Totals:** Gross, discount, withholding, credits, advances, net payment, count by currency and method.
- **Drill-down:** Proposal line, open item, supplier.
- **Recipients:** ACP Specialist, Treasurer / Payment Approver.
- **Reconciliation purpose:** Funding and completeness of the run before approval.

### ACP-RPT-005 — Payment register

- **Business question:** What payments were approved, instructed, settled, or reversed in a period?
- **Grain:** One row per payment.
- **Parameters:** Legal entity, date range (payment or value date), supplier, method, status, currency,
  bank account.
- **Columns:** Payment number, supplier, method, amount, currency, payment date, value date, bank account,
  status, bank reference, journal, allocations, withholding, discount, FX difference.
- **Totals:** Count and amount by status, method, currency, and legal entity.
- **Drill-down:** Payment, allocations, journal, remittance.
- **Recipients:** Treasury, ACP Supervisor, Internal Auditor.
- **Reconciliation purpose:** Payment population, control-account movement, and bank reconciliation support.

### ACP-RPT-006 — Payment status and exception report

- **Business question:** Which payments failed, were returned, stopped, or remain unsettled beyond the
  expected date?
- **Grain:** One row per payment exception.
- **Parameters:** Legal entity, date range, status, method, supplier, ageing of exception.
- **Columns:** Payment, supplier, amount, method, status, failure reason, bank reference, value date, days
  outstanding, reversal journal, reissue payment.
- **Totals:** Count and amount by status and reason.
- **Drill-down:** Payment, reversal, invoice.
- **Recipients:** ACP Specialist, Treasury, ACP Supervisor.
- **Reconciliation purpose:** Unresolved disbursement exposure and duplicate-risk review.

### ACP-RPT-007 — Supplier aging

- **Business question:** How much do we owe, how overdue is it, and to which suppliers?
- **Grain:** One row per supplier, currency, legal entity, and aging bucket.
- **Parameters:** As-of date, legal entity, supplier, currency, bucket definition, gross or net, include
  credits separately.
- **Columns:** Supplier, currency, current, 1–30, 31–60, 61–90, 91–120, over 120, total, unapplied credits,
  net total.
- **Totals:** Bucket and grand totals by currency and legal entity.
- **Drill-down:** Open items in the bucket.
- **Recipients:** ACP Supervisor, Financial Controller, Treasury.
- **Reconciliation purpose:** Control-account coverage and cash planning.

### ACP-RPT-008 — Cash requirement forecast

- **Business question:** How much cash is required by date, currency, and legal entity?
- **Grain:** One row per expected payment date, currency, and legal entity.
- **Parameters:** Horizon start and end, legal entity, currency, include confirmed proposals, discount
  assumption, include blocked exposure.
- **Columns:** Date, currency, legal entity, open-item amount, expected discount, confirmed proposals,
  expected net outflow, blocked exposure, cumulative outflow.
- **Totals:** Period and horizon totals per currency.
- **Drill-down:** Open items and proposals behind each date.
- **Recipients:** Treasury, Financial Controller.
- **Reconciliation purpose:** Funding plan versus open-item ledger.

### ACP-RPT-009 — Discount opportunity and lost discount

- **Business question:** Which discounts are available, taken, or lost, and what is their value?
- **Grain:** One row per open item with a discount date in the period.
- **Parameters:** Date range, legal entity, supplier, currency, decision.
- **Columns:** Invoice, supplier, gross, discount base, discount percent, discount amount, discount date,
  decision, decision actor, taken or lost, annualised cost, payment reference.
- **Totals:** Available, taken, lost by currency; annualised cost.
- **Drill-down:** Invoice, payment, decision record.
- **Recipients:** Treasury, ACP Supervisor.
- **Reconciliation purpose:** Discount benefit realised versus policy.

### ACP-RPT-010 — Withholding tax register

- **Business question:** What withholding was deducted, remitted, and certificated by jurisdiction?
- **Grain:** One row per withholding line.
- **Parameters:** Jurisdiction, tax period, supplier, withholding code, status.
- **Columns:** Supplier, invoice or payment, jurisdiction, code, basis, base, rate, withholding, certificate
  number, remittance date, remittance reference, status.
- **Totals:** Withholding by jurisdiction and status.
- **Drill-down:** Withholding line, payment, remittance journal.
- **Recipients:** Tax Accountant, Financial Controller.
- **Reconciliation purpose:** Withholding liability versus remittance and certificates.

### ACP-RPT-011 — Input tax and reverse charge

- **Business question:** What input tax is recoverable, non-recoverable, or reverse-charged?
- **Grain:** One row per tax line.
- **Parameters:** Legal entity, tax period, jurisdiction, tax code, supplier, reverse-charge flag.
- **Columns:** Document, supplier, tax code, jurisdiction, base, rate, tax, recoverable percent,
  recoverable, non-recoverable, reverse charge, posting date.
- **Totals:** Tax, recoverable, non-recoverable by jurisdiction and code.
- **Drill-down:** Tax line, invoice, journal.
- **Recipients:** Tax Accountant, Financial Controller.
- **Reconciliation purpose:** Input-tax accounts and tax return support.

### ACP-RPT-012 — GR/IR aging and accrual report

- **Business question:** What was received but not invoiced, or invoiced but not received, and for how long?
- **Grain:** One row per GR/IR item.
- **Parameters:** As-of date, legal entity, supplier, direction, age bucket, purchase order.
- **Columns:** Purchase order line, receipt, supplier, direction, received quantity, invoiced quantity,
  unit value, accrued, cleared, open, age, accrual and reversal journals.
- **Totals:** Open amount by direction and age bucket.
- **Drill-down:** GR/IR item, receipt, invoice, journal.
- **Recipients:** ACP Supervisor, Financial Controller, Procurement Buyer.
- **Reconciliation purpose:** GR/IR control account and accrual completeness.

### ACP-RPT-013 — Supplier statement reconciliation report

- **Business question:** Which supplier statements are reconciled, and what differences remain?
- **Grain:** One row per statement line difference.
- **Parameters:** Supplier, legal entity, statement date, status, difference type.
- **Columns:** Supplier, statement date, supplier closing balance, ACP balance, difference, line reference,
  amount, classification, dispute, owner, age, sign-off.
- **Totals:** Difference by type and supplier.
- **Drill-down:** Statement line, ACP document, dispute.
- **Recipients:** ACP Specialist, ACP Supervisor, Financial Controller.
- **Reconciliation purpose:** Supplier balance agreement and dispute visibility.

### ACP-RPT-014 — ACP control account reconciliation

- **Business question:** Does the ACP subledger agree with the general ledger control account?
- **Grain:** One row per legal entity, ledger, and currency.
- **Parameters:** Period, legal entity, ledger, currency, include unposted and pending journals.
- **Columns:** Opening control balance, invoice postings, credit note postings, payment postings, write-offs,
  FX, reclassifications, closing control balance, open-item total, difference, explanation.
- **Totals:** Control movement and open-item total.
- **Drill-down:** Journal, open item, reconciliation evidence.
- **Recipients:** Financial Controller, Internal Auditor.
- **Reconciliation purpose:** Mandatory period-close reconciliation with zero tolerance except documented
  rounding.

### ACP-RPT-015 — Duplicate invoice and payment review

- **Business question:** Which invoices or payments look duplicated, and what was decided?
- **Grain:** One row per duplicate candidate or detected duplicate.
- **Parameters:** Date range, legal entity, supplier, score band, decision, payment status.
- **Columns:** Candidate document, matched document, supplier, amount, date difference, score, decision,
  reviewer, hold, payment reference, recovery status.
- **Totals:** Count and value by decision and recovery status.
- **Drill-down:** Both documents, hold, payment.
- **Recipients:** ACP Supervisor, Internal Auditor.
- **Reconciliation purpose:** Duplicate-payment recovery and control evidence.

### ACP-RPT-016 — Statutory supplier reporting

- **Business question:** Which suppliers are reportable, in which category, and for what amount?
- **Grain:** One row per supplier, jurisdiction, category, and tax year.
- **Parameters:** Tax year, jurisdiction, legal entity, threshold, include excluded with reason.
- **Columns:** Supplier legal name, tax identifier, country, category, reportable amount, threshold,
  reportable flag, exclusion reason, form reference.
- **Totals:** Reportable amount by category and jurisdiction.
- **Drill-down:** Payments and credit notes included.
- **Recipients:** Tax Accountant, Financial Controller.
- **Reconciliation purpose:** Statutory filing population and threshold evidence.

### ACP-RPT-017 — Supplier balance and activity inquiry

- **Business question:** What is the balance and activity for one supplier?
- **Grain:** One row per document or settlement event, chronological.
- **Parameters:** Supplier, legal entity, currency, date range, include settled.
- **Columns:** Date, document type, number, debit, credit, balance, due date, status, settlement reference,
  dispute, hold.
- **Totals:** Opening balance, movement, closing balance.
- **Drill-down:** Document, payment, dispute.
- **Recipients:** ACP Specialist, ACP Supervisor, Supplier (through a controlled statement).
- **Reconciliation purpose:** Supplier-level agreement and statement preparation.

### ACP-RPT-018 — PDC issuance and maturity report

- **Business question:** Which post-dated cheques are outstanding, maturing, cleared, or bounced?
- **Grain:** One row per PDC request or cheque.
- **Parameters:** Legal entity, bank account, maturity date range, status, supplier.
- **Columns:** Request, payment, supplier, amount, cheque date, maturity date, cheque number, status,
  clearing date, bounce reason, replacement cheque.
- **Totals:** Outstanding and matured amounts by status and month.
- **Drill-down:** PDC request, payment, cheque.
- **Recipients:** Treasury, ACP Supervisor, PDC Administrator.
- **Reconciliation purpose:** PDC clearing account and maturity funding.

### ACP-RPT-019 — Audit and retention register

- **Business question:** Which records are retained, on hold, or eligible for disposition?
- **Grain:** One row per record class, jurisdiction, and retention period.
- **Parameters:** Jurisdiction, record class, creation year, hold status, disposition eligibility.
- **Columns:** Record class, jurisdiction, retention period, count, earliest and latest record date,
  legal hold reference, eligibility date, disposition status.
- **Totals:** Count by class and status.
- **Drill-down:** Document or audit entry list.
- **Recipients:** Financial Controller, Internal Auditor, Compliance Officer.
- **Reconciliation purpose:** Retention compliance and legal-hold evidence.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The module enforces the following incompatible capability pairs. A single actor may hold one side, not
both, for the same document or supplier.

| Capability A | Capability B | Control objective |
|---|---|---|
| Capture or edit an invoice | Approve the same invoice | Prevent self-approved liabilities |
| Approve an invoice | Prepare or approve its payment | Prevent approval and disbursement by one actor |
| Capture an invoice | Prepare the payment for it | Reduce fraud and error concentration |
| Prepare a payment proposal | Approve the payment run | Independent payment review |
| Release an invoice hold | Approve the invoice that was held | Prevent self-release of blocking controls |
| Request a supplier bank-detail change | Verify or approve the same change | Prevent diversion of funds |
| Approve a bank-detail change | Approve a payment using the new details | Independent activation control |
| Request a write-off | Approve the same write-off | Asset-protection control |
| Maintain the supplier master | Approve a payment to that supplier | Master-data and payment separation |
| Reconcile the ACP control account | Post adjusting entries to that account | Independent reconciliation |
| Issue a PDC request | Register or clear the cheque | Instrument custody separation |
| Record a manual payment outcome | Verify the manual payment outcome | Dual control over manual settlement |

Delegation does not remove the segregation requirement: a delegate who captured a document cannot approve
it. Emergency access does not merge capabilities; it only routes the action to another qualified actor.

### 9.2 Approval Matrix

Default thresholds are configuration, effective-dated and scoped by legal entity. They are expressed in
functional currency and applied to the invoice gross.

| Condition | Required approval |
|---|---|
| Gross < 1,000.00 | One approval by the cost-centre or account owner |
| 1,000.00 ≤ gross < 10,000.00 | One approval by the cost-centre owner; the ACP Supervisor is notified |
| 10,000.00 ≤ gross < 100,000.00 | Two approvals: cost-centre owner and Financial Controller |
| Gross ≥ 100,000.00 | Three approvals: cost-centre owner, Financial Controller, and Treasurer |
| Any amount, supplier risk class `HIGH` | Additional independent approval by the ACP Supervisor |
| Forced match | Forcing actor's limit must cover the gross; above limit, Financial Controller |
| Write-off ≤ 100.00 | ACP Supervisor |
| 100.00 < write-off ≤ 5,000.00 | Financial Controller |
| Write-off > 5,000.00 | Financial Controller and Treasurer |
| Emergency payment | Treasurer and Financial Controller jointly |

Dual control means two distinct actors. Delegation requires a recorded delegate, a validity period, and a
limit no higher than the delegator's. Escalation occurs when an approval is not completed within the
configured waiting period; escalation does not change the required number of steps.

### 9.3 Audit Trail

- **Immutable facts:** posted documents, journal references, allocations, approval decisions, hold
  application and release, bank-detail changes, payment status transitions, and audit entries themselves.
- **Evidence retained:** actor, role, timestamp, object, action, before and after summary, reason, source,
  and correlation identifier; approval evidence includes the policy and step; payment evidence includes
  the bank reference and confirmation; bank-detail evidence includes verification and approval.
- **Who may view:** Internal Auditor and Financial Controller view all; ACP Supervisor views own legal
  entity; ACP Specialist views own documents; the supplier sees only its own statement and remittance.
- **Correction:** an error in a posted document is corrected by reversal and re-entry, never by editing the
  audit trail or the original document.
- **Attempted violations:** rejected SoD actions, rejected duplicate payments, and rejected edits to posted
  documents are recorded as audit events even though they have no business effect.
- **Retention of audit entries:** the audit trail follows the retention policy of the record it describes
  and may not be disposed of before that record.

### 9.4 Reconciliation and Period Controls

#### 9.4.1 Reconciliations

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| ACP control account versus open items | Every period close and on demand | Zero; documented rounding only, posted to `ROUNDING` | Identify unposted journals, duplicate postings, currency errors; post adjustment with evidence; escalate to Financial Controller |
| GR/IR clearing versus open GR/IR items | Every period close | Zero | Investigate unmatched receipts, missing invoices, wrong purchase orders; accrue or clear with evidence |
| Withholding liability versus remittance and certificates | Every tax period | Zero | Correct the remittance or certificate; do not close the tax period with an unexplained balance |
| Input tax versus tax return support | Every tax period | Zero | Correct the tax line or posting; Tax Accountant sign-off |
| Supplier statement versus ACP balance | Per statement cycle | Zero or fully disputed | Open disputes for differences; do not sign off with unexplained items |
| PDC issued clearing versus registered cheques | Every period close | Zero | Investigate unregistered, cleared, or bounced cheques; reconcile with PDC |
| Payment register versus bank statement (supporting CSB) | Per bank statement cycle | Zero at sign-off | Provide payment references; CSB investigates bank-side breaks |
| Proposal reservations versus payments | Every run | Zero | Release stale reservations; investigate cancelled runs |

#### 9.4.2 Period controls

- ACP has its own subledger close task; it may close after its upstream dependencies are satisfied even if
  downstream modules remain open.
- Invoice capture is cut off at the period close time; late invoices are posted to the next open period
  with a disclosed accrual in the closed period.
- The ACP Specialist prepares the close, the ACP Supervisor reviews accruals and exceptions, the Tax
  Accountant signs off tax, and the Financial Controller signs off the control reconciliation.
- Reopening a reconciled period requires Financial Controller authority, a reason, and re-performance of
  the control reconciliation.
- A `SoftClosed` period accepts adjustments only with adjustment authority; `Closed` and
  `PermanentlyClosed` accept none.
- The module blocks locking a payment proposal whose payment date falls in a closed period.

### 9.5 Compliance and Retention

- **Statutory supplier reporting (United States).** Forms 1099-MISC and 1099-NEC reporting is
  parameterized by tax year, category, threshold, and exclusion. For tax years beginning after 2025, the
  reporting threshold for certain information returns is 2,000 USD, and Form 1099-NEC is due by January 31.
  The module treats these as configuration with effective dates, not universal constants; other
  jurisdictions use their own categories and thresholds. *(Jurisdiction: United States; effective for tax
  years beginning after 2025, subject to annual configuration review.)*
- **Withholding tax.** Jurisdiction-specific rates, bases, thresholds, certificate rules, and remittance
  deadlines are configuration. The module records the certificate and remittance evidence but does not
  provide legal advice on withholding.
- **Input tax.** Recoverability and reverse-charge treatment are configuration per jurisdiction and
  effective date. The module retains the tax code snapshot used at posting.
- **Cheque law and PDC.** Cheque date, maturity, stop-payment, and dishonour rules are jurisdiction- and
  bank-specific; PDC owns the instrument lifecycle, and ACP records the resulting liability effect.
- **Retention.** Default retention is seven years after the end of the fiscal year of the record, or the
  longer of the jurisdiction requirement and the record-class requirement. Legal hold suspends
  disposition. Retention and hold evidence are themselves retained.
- **Data privacy.** Supplier contact and bank data are retained only as long as needed for payment,
  statutory reporting, and dispute resolution; access is limited by role.
- **Audit cooperation.** Internal and external auditors may obtain the audit trail, reconciliation
  evidence, approval evidence, and duplicate review records without changing them.
- **Emergency payment.** An emergency payment before bank-detail cooling-off requires joint Treasurer and
  Financial Controller authorization, a recorded reason, and retrospective review within five business
  days.

---

## 10. Configuration Parameters

Configuration is business policy. Parameters are effective-dated, scoped as stated, and changed only with
the authority named in §9.2. A change never rewrites an existing document snapshot.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| ACP-CFG-001 | Invoice approval thresholds | table of money ranges | 1,000 / 10,000 / 100,000 USD | Ascending ranges; no overlap | Legal entity | Determines the number and role of approval steps and dual control | From the effective date; documents already approved are not re-approved |
| ACP-CFG-002 | Matching policy | enum per invoice type and amount | `THREE_WAY` for PO invoices, `NONE` for non-PO | `NONE`, `TWO_WAY`, `THREE_WAY`, `FOUR_WAY` | Legal entity, supplier, item, document type | Determines which evidence is required before approval | From the effective date; existing documents keep their captured policy |
| ACP-CFG-003 | Quantity tolerance | percent | 2.00% | 0.00–100.00% | Legal entity, supplier, item | Maximum invoiced-versus-received quantity variance that passes | Immediate for new matches |
| ACP-CFG-004 | Price tolerance | percent | 2.00% | 0.00–100.00% | Legal entity, supplier, item | Maximum invoice-versus-PO unit-price variance that passes | Immediate for new matches |
| ACP-CFG-005 | Line amount tolerance | percent plus money | 1.00% or 5.00 USD, whichever greater | Percent 0–100; amount ≥ 0 | Legal entity, supplier | Maximum line net variance; the greater of percent and absolute applies | Immediate for new matches |
| ACP-CFG-006 | Invoice total tolerance | percent plus money | 1.00% or 10.00 USD, whichever greater | Percent 0–100; amount ≥ 0 | Legal entity | Maximum invoice gross variance against expected gross | Immediate for new matches |
| ACP-CFG-007 | Duplicate detection settings | object | Lookback 365 days; review 0.75; block 0.90 | Lookback 30–1,095 days; thresholds 0.50–1.00 | Legal entity | Normalisation lookback, review band, and automatic block band | Immediate for new captures |
| ACP-CFG-008 | Discount decision policy | object | `TAKE_ALL`; base `NET` | `TAKE_ALL`, `FORGO_ALL`, `BY_ANNUALISED_COST`; base `NET`, `NET_PLUS_RECOVERABLE_TAX`, `GROSS` | Legal entity, supplier | Default take-or-forgo decision, threshold for the cost-based policy, and the discount base | Immediate for new proposals |
| ACP-CFG-009 | Proposal horizon and strategy | object | 30 days; `DUE_DATE` | Horizon 1–365 days; `DUE_DATE`, `DISCOUNT_DATE`, `OLDEST_FIRST`, `MANUAL` | Legal entity, payment method | Which open items enter a standard proposal and in what order | Immediate for new proposals |
| ACP-CFG-010 | Partial payment and minimums | object | Partial disabled; minimum payment 100.00; minimum remaining 100.00 | Boolean; amounts ≥ 0 | Legal entity, supplier | Whether partial payment is allowed and the smallest payment or remainder | Immediate for new proposals |
| ACP-CFG-011 | Payment-term defaults and calendar | object | Default term; `NEXT_BUSINESS_DAY`; Saturday and Sunday non-working | Any active term; `NONE`, `NEXT_BUSINESS_DAY`, `PREVIOUS_BUSINESS_DAY`; calendar | Legal entity | Default scheduling and non-working-day adjustment | Immediate for newly captured documents |
| ACP-CFG-012 | Withholding defaults | object | Rounding half-up; basis from code | Rounding `HALF_UP`, `HALF_EVEN`, `DOWN`; basis from code | Legal entity, jurisdiction | Default rounding for withholding when the code does not specify | Immediate for new calculations |
| ACP-CFG-013 | Input tax rounding | enum | From tax code; fallback `LINE` | `LINE`, `DOCUMENT` | Legal entity, jurisdiction | Whether tax is rounded per line or per document | Immediate for new postings |
| ACP-CFG-014 | Write-off limits | table of money ranges | 100.00 supervisor; 5,000.00 controller; above joint | Ascending limits by role | Legal entity | Maximum write-off per actor and required joint approval | Immediate for new decisions |
| ACP-CFG-015 | Aging buckets | list of day boundaries | 30, 60, 90, 120 | Ascending positive integers | Legal entity | Bucket classification in aging and reports | Immediate; historical reports may be re-run with current buckets or a saved set |
| ACP-CFG-016 | GR/IR accrual method and reversal | object | `PO_PRICE`; `AUTO_REVERSE` | `PO_PRICE`, `RECEIPT_VALUE`; `AUTO_REVERSE`, `CLEARING` | Legal entity | Accrual valuation and whether the invoice clears or follows a reversing accrual | From the effective date; open accruals keep their original method |
| ACP-CFG-017 | Bank-detail change control | object | Callback verification; 5 business days cooling-off; dual approval | Verification methods; 0–30 business days; dual approval on or off | Legal entity | How supplier bank details are verified and when they become payable | Immediate for new requests; active requests keep their original rule |
| ACP-CFG-018 | Statutory reporting threshold and categories | object per jurisdiction | US 2,000 USD for tax years beginning after 2025 | Threshold ≥ 0; category list; exclusions | Jurisdiction, legal entity | Who is reportable and for which categories | Per tax year, with effective date |
| ACP-CFG-019 | Retention periods | table by record class and jurisdiction | 7 years after fiscal year end | 1–25 years or statutory maximum | Jurisdiction, record class | When records become eligible for disposition | From the record's creation; changes apply to future disposition reviews |
| ACP-CFG-020 | PDC limits and eligibility | object | Maximum 50,000.00 per cheque; cheque date within 180 days; supplier eligibility required | Amount ≥ 0; 1–365 days; eligibility flag | Legal entity, supplier | Whether and how much can be paid by post-dated cheque | Immediate for new requests |

---

## 11. Edge Cases and Error Handling

| Case | Detection | Handling |
|---|---|---|
| Zero-amount invoice | Gross = 0.00 | Rejected with ACP-E-004; a zero-value document has no payable and is not captured as an invoice. |
| Negative gross amount | Gross < 0.00 | Rejected with ACP-E-004; use a credit note or debit note instead. |
| Invoice dated in a closed period | Period status `Closed` | Capture is allowed with a warning; posting is blocked with ACP-E-002 until the date changes or an adjustment period is authorised. |
| Late invoice after ACP cut-off | Received after close | Accrued in the closed period if evidence exists; posted in the next open period; disclosed in close evidence. |
| Duplicate supplier records | Same legal name or tax identifier under two supplier IDs | Duplicate report flags the pair; capture continues under the correct record; master-data correction is requested. |
| Partial receipt and over-delivery | Received < ordered, or received > ordered | Three-way match uses received quantity; over-delivery beyond tolerance fails; the Procurement Buyer resolves or the excess is rejected at receipt. |
| Receipt reversed after invoice posted | Receipt status `Reversed` | Match result is invalidated; invoice is held; ACP reverses the invoice if the goods were returned. |
| PO price is zero | Zero unit price | Price percentage cannot be computed; absolute amount tolerance applies; the case is reported to the buyer. |
| Payment returned after period close | Return date in a new period | Reversal posts in the new period; the original period is not reopened; the invoice reopens for the next run. |
| PDC bounce after statement sign-off | Bounce after reconciliation | Statement is reopened with a reason; invoice reopens; prior sign-off remains in history. |
| Bank details changed during a locked run | Change after proposal lock | Locked payments continue to the verified old details unless they are stopped and re-proposed; the new details apply after cooling-off. |
| Discount date on a non-working day | Calendar check | Adjusted by the configured rule; the discount is available when the payment date is on or before the adjusted discount date. |
| Leap-day due date | Month arithmetic | Clamped to the last day of February; the schedule records the adjustment. |
| Inverted rate | Rate direction mismatch | Inverted to 12 decimals, inversion recorded, direct conversion applied. |
| Withholding certificate arrives after payment | Certificate record after settlement | Liability remains `PENDING`; certificate is linked retrospectively; no retroactive payment change unless a credit note is issued. |
| Credit note in a different currency | Currency mismatch | Reference to the invoice is rejected with ACP-E-017; the credit note may be saved without the reference and applied in its own currency. |
| Duplicate payment identified after settlement | Post-settlement review | Recovery is requested from the supplier; a refund or credit note is recorded; the payment remains in history; Internal Auditor is notified. |
| Invoice cancelled after payment | Cancellation attempt on a settled document | Rejected with ACP-E-016; the payment must be reversed first. |
| Supplier blocked after proposal approval | Block applied before instruction | Payments are held; the locked proposal is cancelled or its payments are stopped; the block reason is recorded. |
| Rounding difference above 0.05 | Arithmetic check | Rejected with ACP-E-004; the supplier must correct the invoice or the difference must be explained and approved. |
| GNL unavailable at posting | Interface timeout or error | Journal is queued as `Pending`; document is not reported as posted; retry uses the same `source_event_id`. |
| Manual confirmation by the same actor | Actor check | Rejected with ACP-E-010; a second actor must verify. |
| Advance never invoiced | Expiry passed | Remains an advance asset; ACP Supervisor reviews and either recovers, applies to another invoice, or writes off under authority. |
| Statutory threshold changes mid-year | Effective date check | The threshold effective for the tax year applies; the change is disclosed in the report; prior years are not restated. |
| Debit note disputed by supplier | Dispute on a debit note | Debit note remains posted; the dispute is recorded; a reversing debit note is required if the supplier prevails. |

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

- **A-01** Each legal entity has one primary ledger with one functional currency for ACP purposes; secondary
  ledgers and translation are outside ACP.
- **A-02** Supplier, payment-term, tax-code, and procurement records are available through the interfaces
  in §7.2, or through the local stubs in §7.8 for standalone operation.
- **A-03** The business calendar used for non-working-day adjustment is maintained by the organisation and
  is available to ACP.
- **A-04** ACP owns and posts the bank or cash leg of a supplier payment; CSB reconciles the bank account and
  posts bank-initiated entries. This is stated explicitly because practice differs between implementations.
- **A-05** ACP settles a supplier liability when a post-dated cheque is registered, creating a cheque payable;
  if the cheque bounces, ACP reinstates the trade payable.
- **A-06** Bank charges on returned or failed payments are posted by CSB; ACP reverses only the principal.
- **A-07** Matching evidence is read at the time of matching and stored in the match result; later receipt
  changes do not silently change a posted match.
- **A-08** Approval policy, delegation, and bank-detail verification are organization-wide policies available
  to ACP as configuration; ACP enforces them but does not maintain the organization's approval hierarchy.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| ACP-OQ-001 | Should the early-payment discount base include recoverable tax in all jurisdictions, or vary by jurisdiction? | Discount amount, payment proposal, and tax reporting | Default to net for jurisdictions that tax the discount; allow a jurisdiction-level basis configuration and record the choice. |
| ACP-OQ-002 | Should PDC issuance settle the invoice immediately, or only when the cheque clears? | Open-item aging, control-account balance, bounce handling | Current specification settles at registration and reinstates on bounce; confirm with the Treasury and audit policy. |
| ACP-OQ-003 | Which GNL account should the ACR side of netting use, and must it be the same account as `AP_NETTING_CLEARING`? | Netting journal balance and control reconciliation | Agree a shared clearing account purpose with the receivables function; if not shared, require a matching confirmation before posting. |
| ACP-OQ-004 | Should withholding thresholds be applied per invoice or cumulatively per supplier per year by default? | Withholding amount and supplier payment | Default per invoice; enable cumulative where the jurisdiction requires it and record the basis in the code. |
| ACP-OQ-005 | Is the 2,000 USD statutory reporting threshold stable for future tax years, and what state or local equivalents apply? | Statutory report population and filing | Review annually; keep the threshold and categories effective-dated and jurisdiction-specific. |
| ACP-OQ-006 | Should the default retention period be seven years for all record classes, or should tax and cheque records use longer periods? | Disposition eligibility and legal hold | Set jurisdiction-specific periods in configuration; default seven years only where no longer period applies. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources were opened and read on 2026-12-06. No source code, repository, database schema, private API,
or vendor internal design document was used.

| # | Source | Publisher | URL | What it informed |
|---|---|---|---|---|
| S1 | Set up Accounts payable invoice matching validation | Microsoft Learn (Dynamics 365 Finance documentation) | https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/tasks/set-up-accounts-payable-invoice-matching-validation | Two-way and three-way matching compared price and receipt quantity; line-level versus invoice-totals matching; price and quantity tolerance configuration; vendor and item tolerance overrides. Informed ACP-FR-008 to ACP-FR-011 and ACP-CALC-004. |
| S2 | Instructions for Forms 1099-MISC and 1099-NEC (12/2026) | Internal Revenue Service (United States) | https://www.irs.gov/instructions/i1099mec | Reporting threshold increase to 2,000 USD for tax years beginning after 2025; 1099-NEC filing by January 31; card and third-party network payments reported on Form 1099-K rather than 1099-MISC/NEC. Informed ACP-FR-051, ACP-CALC-011, and §9.5. |
| S3 | Duplicate invoice detection: Why exact matching misses most duplicates | AppZen | https://www.appzen.com/learn/duplicate-invoice-detection-why-exact-matching-misses-most-duplicates | Invoice-number normalization, longer lookback windows, fuzzy scoring across supplier, amount, date, and number, recurring-charge false positives, and the cost difference between pre-payment and post-payment detection. Informed ACP-FR-005, ACP-CALC-010, and ACP-ALG-001. |
| S4 | How do I accrue for goods received but not yet invoiced at month-end? | Loopfour | https://loopfour.ai/articles/how-do-i-accrue-for-goods-received-but-not-yet-invoiced-at-month-end | The meaning of a GR/IR clearing balance in both directions, valuation from purchase-order or receipt value, and the reversing-entry mechanism that avoids double-counting expense. Informed ACP-FR-040, ACP-FR-041, ACP-CALC-009, and ACP-ALG-008. |
| S5 | Oracle Payables Implementation Guide (Payables Setup) | Oracle | https://docs.oracle.com/cd/E26401_01/doc.122/e48761/T434884T434887.htm | Payment-term setup, terms-date basis, pay-date basis, discount and prepayment accounting examples, and the treatment of discount taken and foreign-currency exchange differences at payment. Informed ACP-FR-016, ACP-FR-019, ACP-FR-038, and the posting templates in §7.6. |

Source limitations: vendor documentation describes one product's configuration model; this specification
abstracts the business behaviour and does not reproduce vendor-specific fields, screens, or terminology
verbatim. The IRS threshold and filing date are jurisdiction-specific and effective-dated, and are
configuration rather than universal constants.

### 13.2 Derivation Notes

Statements marked **S** are informed by a source above. Statements marked **D** are the project's own
business analysis and carry no third-party claim.

| Area | Derivation | Note |
|---|---|---|
| Two-way, three-way, four-way matching taxonomy | S1 + D | The document comparison order is sourced; the four-way inspection variant and the service-entry variant are derived business analysis. |
| Tolerance combination rule (percent or absolute, greater applies) | D | The sources describe separate percent and amount tolerances; the combination rule, negative-variance policy, and forced-match authority are this specification's design. |
| Duplicate scoring weights and thresholds | D, informed by S3 | S3 describes normalization, lookback, and fuzzy scoring; the 0.25/0.20/0.15/0.20/0.10/0.05/0.05 weights and 0.75/0.90 bands are derived. |
| Payment-term due-date algorithm, EOM and cut-off | S5 + D | Terms-date basis and payment-term lines are sourced; the exact cut-off, end-of-month, and non-working-day formula is derived. |
| Discount base and partial-discount formula | D, informed by S5 | S5 shows discount taken at payment; the partial-payment fraction and annualised-cost calculation are derived. |
| Withholding basis, threshold, and timing | D | Jurisdiction-specific; the parameterized basis, threshold basis, and timing model are derived. |
| GR/IR two-direction model and reversing accrual | S4 + D | The credit/debit meaning and reversing entry are sourced; the auto-reverse versus clearing modes and the price-variance treatment are derived. |
| Statutory supplier reporting threshold and exclusions | S2 + D | The 2,000 USD threshold, January 31 deadline, and card-payment exclusion are sourced; the parameterization, category mapping, and state/local extension are derived. |
| PDC issuance settling at registration | D | A policy choice recorded as ACP-OQ-002; it aligns the cheque payable with the instrument register. |
| Approval matrix, SoD pairs, and bank-detail cooling-off | D | Internal-control design based on common ACP practice and the control objectives in §9; no single source is claimed. |
| Aging buckets, net aging, and cash forecast | D | Derived from open-item due dates and unapplied credits. |
| Posting templates and account purposes | D | Derived from the module's accounting events and the canonical debit/credit conventions; no vendor posting rule was copied. |
| Realized FX on partial settlement | D, informed by S5 | S5 confirms exchange differences at payment; the partial-settlement formula and remaining-carrying rule are derived. |
| Retention and legal hold | D | Jurisdiction-specific periods are configuration; the hold model is derived from audit practice. |

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| ACP-FR-001 | Capture a supplier invoice | Must | 3.1 |
| ACP-FR-002 | Capture a supplier credit note | Must | 3.1 |
| ACP-FR-003 | Capture a supplier debit note | Should | 3.1 |
| ACP-FR-004 | Record distributions, tax lines, and withholding lines | Must | 3.1 |
| ACP-FR-005 | Detect duplicate and near-duplicate invoices | Must | 3.1 |
| ACP-FR-006 | Determine accounts from line category and dimensions | Must | 3.2 |
| ACP-FR-007 | Identify intercompany supplier invoices | Could | 3.2 |
| ACP-FR-008 | Perform two-way match | Must | 3.3 |
| ACP-FR-009 | Perform three-way match | Must | 3.3 |
| ACP-FR-010 | Perform four-way and service-entry match | Should | 3.3 |
| ACP-FR-011 | Evaluate match tolerances | Must | 3.3 |
| ACP-FR-012 | Dispose of match exceptions | Must | 3.3 |
| ACP-FR-013 | Determine approval requirements | Must | 3.4 |
| ACP-FR-014 | Enforce segregation of duties | Must | 3.4 |
| ACP-FR-015 | Apply and release invoice holds | Must | 3.4 |
| ACP-FR-016 | Calculate due dates from payment terms | Must | 3.5 |
| ACP-FR-017 | Generate installments | Must | 3.5 |
| ACP-FR-018 | Adjust for cut-off and non-working days | Must | 3.5 |
| ACP-FR-019 | Calculate discount date and discount amount | Must | 3.6 |
| ACP-FR-020 | Record the discount decision | Must | 3.6 |
| ACP-FR-021 | Build a payment proposal | Must | 3.7 |
| ACP-FR-022 | Apply grouping, netting, and offset | Must | 3.7 |
| ACP-FR-023 | Apply partial payment and payment priority | Should | 3.7 |
| ACP-FR-024 | Review, approve, and lock a payment run | Must | 3.7 |
| ACP-FR-025 | Prevent duplicate and excess payment | Must | 3.7 |
| ACP-FR-026 | Instruct bank transfer payments | Must | 3.8 |
| ACP-FR-027 | Execute cheque and manual payments | Should | 3.8 |
| ACP-FR-028 | Instruct Cash and Bank and receive confirmation | Must | 3.8 |
| ACP-FR-029 | Maintain payment lifecycle states | Must | 3.8 |
| ACP-FR-030 | Allocate a payment to open items | Must | 3.9 |
| ACP-FR-031 | Apply on-account and prepayment balances | Must | 3.9 |
| ACP-FR-032 | Offset credit notes against invoices | Must | 3.9 |
| ACP-FR-033 | Handle overpayment and refund | Should | 3.9 |
| ACP-FR-034 | Write off small and irrecoverable balances | Should | 3.9 |
| ACP-FR-035 | Calculate withholding tax | Must | 3.10 |
| ACP-FR-036 | Track withholding certificates and remittance | Must | 3.10 |
| ACP-FR-037 | Determine input tax and reverse charge | Must | 3.10 |
| ACP-FR-038 | Request and pay a supplier advance | Should | 3.11 |
| ACP-FR-039 | Apply an advance to invoices | Should | 3.11 |
| ACP-FR-040 | Accrue and reverse GR/IR balances | Must | 3.11 |
| ACP-FR-041 | Clear and age GR/IR items | Must | 3.11 |
| ACP-FR-042 | Reconcile a supplier statement | Should | 3.12 |
| ACP-FR-043 | Manage supplier disputes | Should | 3.12 |
| ACP-FR-044 | Apply supplier payment blocks | Must | 3.12 |
| ACP-FR-045 | Produce supplier aging | Must | 3.13 |
| ACP-FR-046 | Forecast cash requirements | Should | 3.13 |
| ACP-FR-047 | Select and snapshot exchange rates | Must | 3.14 |
| ACP-FR-048 | Recognize realized exchange differences | Must | 3.14 |
| ACP-FR-049 | Request issuance of a post-dated cheque | Should | 3.15 |
| ACP-FR-050 | Propose fixed-asset capitalization | Could | 3.15 |
| ACP-FR-051 | Accumulate statutory supplier reporting | Should | 3.16 |
| ACP-FR-052 | Control supplier bank-detail changes | Must | 3.16 |
| ACP-FR-053 | Maintain audit trail | Must | 3.16 |
| ACP-FR-054 | Apply retention and legal hold | Should | 3.16 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Advance | A payment made before goods or services are received, usually against a purchase order or contract, held as an asset until applied. |
| Aging | Classification of open items by time past due as of a stated date, in configured buckets. |
| Allocation | The application of value from a payment, credit, prepayment, advance, netting confirmation, or write-off to an open item. |
| ACP control account | The ledger account, mapped to `AP_TRADE`, whose balance must equal the total of open supplier items. |
| Approval policy | The effective-dated rule that determines the number and roles of approvals for a document. |
| Approval record | ACP-owned evidence of the required approval steps and decisions for a document. |
| Bank-detail change | A controlled change to the bank account to which a supplier is paid. |
| Block | A supplier-level or site-level restriction that prevents payment. |
| Credit note | A supplier document that reduces a payable. |
| Debit note | An organisation-issued document that reduces a payable when no supplier credit note exists. |
| Discount date | The last date on which an early-payment discount may be taken. |
| Distribution | The accounting allocation of an invoice line to an account and dimensions. |
| Duplicate invoice | A second billing document for a charge already recorded or paid. |
| Early-payment discount | A reduction in the amount payable for settlement by a stated date. |
| Four-way match | Matching invoice, purchase order, receipt, and inspection or service acceptance. |
| GR/IR | Goods received not invoiced, and the converse invoiced not received; a clearing account with a credit balance for the former and a debit balance for the latter. |
| Hold | A document-level restriction that blocks approval or payment. |
| Input tax | Tax charged by a supplier that may be recoverable in whole or in part. |
| Installment | A portion of an invoice payable on its own due date under a multi-payment term. |
| Legal hold | A directive that suspends retention disposition for records relevant to an investigation. |
| Match | The comparison of invoice values with purchase-order, receipt, inspection, or service-entry values against tolerances. |
| Netting | Offsetting a supplier payable against a receivable or another payable so that only the net amount is disbursed. |
| Open item | A posted liability or credit tracked until it is settled or written off. |
| Payment proposal | A reviewed set of proposed payments and offsets for a run. |
| Payment run | The execution cycle that turns an approved proposal into payments. |
| Payment term | The rule set that determines due dates, installments, and discount periods. |
| PDC | Post-dated cheque, an instrument with a future cheque date. |
| Prepayment | A payment made before an invoice, held as an asset and applied later. |
| Realized exchange difference | The functional-currency difference between initial recognition and settlement of a foreign-currency item. |
| Remittance advice | The business notification to a supplier of what was paid and what was deducted. |
| Retention period | The minimum period for which a record must be kept before disposition, by jurisdiction and record class. |
| Reverse charge | A tax treatment where the buyer accounts for both the input and the related tax liability. |
| Segregation of duties | The separation of incompatible capabilities between actors. |
| Settlement | The application of value that reduces an open item's outstanding balance; recorded as a `PaymentAllocation` with its source, amount, discount, withholding, and FX difference. |
| Statutory supplier reporting | Jurisdiction-specific reporting of payments to suppliers, such as Forms 1099-MISC and 1099-NEC. |
| Supplier statement | A supplier's record of the balance and activity for the organisation's account. |
| Three-way match | Matching invoice, purchase order, and receipt. |
| Tolerance | A configured allowance for a variance, by percentage, absolute amount, or both. |
| Tolerance profile | The effective combination of quantity, price, line-amount, and total tolerances for a legal entity, supplier, item category, and document type. |
| Two-way match | Matching invoice and purchase order. |
| Withholding tax | Tax deducted from a supplier payment and remitted to a tax authority. |

---

## Appendix C. Standalone Build Checklist

A team building ACP alone must be able to complete the following without another module specification.

**Local definitions and data**

- [ ] Own the 26 entities in §2.1 with their fields, invariants, and lifecycles.
- [ ] Implement the 16 external entity views in §2.2 with the stated fallbacks.
- [ ] Implement the 8 state machines in §2.4, including terminal states and reversal paths.
- [ ] Implement the 17 invariants in §2.5 and verify them at the stated points.

**Local interfaces and stubs**

- [ ] Implement the four required inbound interfaces: `EXT-ACP-SUP-01`, `EXT-ACP-TERM-01`,
      `EXT-ACP-PROC-01`, `EXT-ACP-GNL-02`, each with a local stub.
- [ ] Implement the required outbound `EXT-ACP-GNL-01` with a journal stub that enforces balance, period,
      account, dimension, and idempotency rules.
- [ ] Implement the optional interfaces `EXT-ACP-MCR-01`, `EXT-ACP-MCR-02`, `EXT-ACP-CSB-01`,
      `EXT-ACP-CSB-02`, `EXT-ACP-PDC-01`, `EXT-ACP-PDC-02`, `EXT-ACP-FAS-01`, `EXT-ACP-ACR-01`,
      `EXT-ACP-TAX-01`, and their stubs.
- [ ] Publish the 12 events in §7.4 with the stated payloads, keys, and duplicate behaviour.
- [ ] Consume the 10 events in §7.5 with the stated duplicate and out-of-order behaviour.

**Posting contract**

- [ ] Implement the journal schema, all 21 account purposes, and all 18 posting templates in §7.6.
- [ ] Verify every template's debits equal credits and that no template posts an unnamed residual.
- [ ] Implement the PDC issuance and reinstatement rows that ACP owns, without posting PDC's bank leg.
- [ ] Confirm that the events listed in §7.6.9 produce no journal.

**Standalone operation**

- [ ] Run with only the GNL stub, manual payment confirmation, one currency, and PDC, FAS, and CSB disabled.
- [ ] Record `interface_mode` on documents created in a degraded mode.
- [ ] Enforce dual control on manual payment confirmation and manual rate approval.
- [ ] Produce aging, cash forecast, GR/IR accrual, control reconciliation, and statutory reporting from
      local data.

**Acceptance**

- [ ] Pass all 24 contract scenarios in §7.8.2.
- [ ] Complete the standalone acceptance sequence in §7.8.3.
- [ ] Re-run every worked example in §4.2 and §5 and confirm the arithmetic.
- [ ] Verify that replaying an invoice journal, a payment instruction, and a settlement confirmation
      produces no duplicate effect.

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

**Global data in this module:** no owned global entity; supplier, tax-code, currency, and bank views are global or external references.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| SupplierInvoice | `(tenant_id, legal_entity_id, supplier_id, supplier_invoice_number, fiscal_year)` |
| Payment | `(tenant_id, legal_entity_id, payment_number)` |
| PaymentProposal | `(tenant_id, legal_entity_id, proposal_number)` |
| SupplierOpenItem | `(tenant_id, legal_entity_id, open_item_id)` |
| SupplierStatement | `(tenant_id, supplier_id, statement_reference)` |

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

