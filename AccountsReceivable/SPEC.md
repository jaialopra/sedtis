---
module_id: ACR
module_name: Accounts Receivable
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [MCR, CSB, PDC, ACP, "external tax service", "credit bureau"]
provides_to: [GNL, MCR, CSB, PDC, ACP]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Accounts Receivable — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial specification: invoice-to-cash lifecycle, credit, collections, bad debt, multi-currency, PDC, netting, GNL posting contract. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the business functionality of the Accounts Receivable (ACR) module of an
ERP system. It is the contract between the business, functional designers, and an independent
implementation team for everything a receivable organization does from the moment a customer is
granted credit until the receivable is settled, written off, or handed to legal counsel.

The module manages:

- the **customer receivable** as a subledger of open items that must reconcile to the general ledger;
- **invoicing** (one-off, recurring, installment, milestone, intercompany) and **credit/debit notes**;
- **revenue determination**, output tax, customer withholding, and basic deferred revenue;
- **credit management** — limits, exposure, holds, releases, reviews, insurance, overrides;
- **cash collection** — receipts by cash, cheque, transfer, card, and online reference, and their
  application to open items, including partial, on-account, unapplied, unidentified, short-paid, and
  reversed cases;
- **collections** — dunning profiles and levels, fees, promises to pay, escalation, and legal referral;
- **measurement** — aging, statements, provisions, write-offs, recoveries, late-payment interest, and
  realized foreign-exchange results;
- **special receivable forms** — customer deposits and advances, post-dated cheque receipts,
  intercompany receivables, and netting against supplier balances.

The module is the system of record for the customer receivable. It owns the invoice, the receipt, the
application, the customer open item, the credit decision, the collection action, and the write-off.
It does not own the ledger, the bank relationship, the cheque instrument, the customer master, or the
currency and rate master; those are defined as external entity views and interfaces in this document.

### 1.2 Business Outcomes

| ID | Outcome | Measure of success |
|---|---|---|
| BO-01 | Every revenue-bearing customer document is billed once, correctly, and in the period in which it is earned. | No unexplained difference between billed revenue in ACR and posted revenue in the ledger at period close. |
| BO-02 | Cash is applied to the correct invoices on the day it is identified. | At least 80% of receipt value auto-applied; unapplied cash older than the configured threshold is under a defined limit. |
| BO-03 | Credit risk is taken deliberately and within an approved limit. | No invoice posted to a customer whose exposure exceeds an approved limit without a recorded override. |
| BO-04 | Overdue receivables are pursued on a defined, auditable schedule that stops when the reason for non-payment is removed. | Every overdue item is covered by a dunning action, a promise to pay, a dispute, or a hold, at every month end. |
| BO-05 | Receivable balances are measured, provided for, and written off on approved, reproducible rules. | Provision and write-off calculations reproducible from retained inputs; every write-off approved and posted. |
| BO-06 | The ACR subledger reconciles to the ledger control accounts exactly at every period close. | Zero unexplained difference between open-item totals and control balances; differences within documented rounding. |

### 1.3 In Scope

1. Customer invoice capture — direct invoice, invoice with external sales-order and delivery
   references, recurring invoice, installment invoice, milestone (progress) invoice, intercompany
   invoice.
2. Invoice lines, tax lines, withholding lines, discounts, freight-type charges, retention amounts,
   and revenue account determination with dimensions.
3. Basic deferred revenue: a straight-line release schedule attached to a line, and its monthly
   release.
4. Credit notes, debit notes, and their application against invoices.
5. Output tax determination through an external tax service or a local tax-code table; tax exemption
   and reverse-charge handling as configured flags; customer withholding tax.
6. Credit profiles, credit limits by customer and currency, exposure calculation, holds and releases,
   periodic credit review, credit insurance registration, override authority.
7. Receipt capture for cash, cheque (non-PDC), bank transfer, card, and online payment reference;
   single and multiple invoice references; overpayment; foreign-currency receipts.
8. Cash application — automatic matching with confidence scoring, manual application, partial
   application, on-account and unapplied cash, unidentified receipts, reapplication, short-pay and
   deduction handling, application reversal, receipt reversal.
9. Payment terms (net days, month-end, installments, cut-off, non-working-day adjustment), installment
   plans, rescheduling, and early-payment discounts.
10. Dunning profiles, levels, grace periods, fees, dunning runs, letters as business notices,
    escalation, promises to pay, broken promises, collection cases, call notes, holds, legal referral.
11. Disputes and deductions: reason codes, dispute lifecycle, freeze of dunning, resolution by credit
    note, write-off, or rejection, dispute aging.
12. Bad-debt provision by parameterized aging matrix, specific provision, write-off with approval,
    recovery of written-off amounts, tax relief on write-off as a jurisdiction parameter.
13. Late-payment interest: rule, grace period, simple-interest basis, rate composition, accrual,
    posting, waiver.
14. Customer deposits and advances, their application to invoices, and refunds.
15. Post-dated cheque receipts: registration request to the cheque register, application basis,
    clearance-driven settlement, bounce reinstatement, replacement.
16. Intercompany receivables and netting against supplier balances for the same business partner.
17. Multi-currency: rate selection and snapshot, realized exchange differences on application
    (including partial application), rounding, and the exposure feed for revaluation.
18. Aging, customer statements, statement reconciliation, cash forecasting from expected receipts.
19. Reporting, controls, segregation of duties, period close, and audit evidence for the above.
20. The complete general ledger posting contract that ACR emits.

### 1.4 Out of Scope

1. Sales order management, quotation, pricing, discount policy definition, and delivery execution.
   ACR receives references and amounts; it does not price or fulfil.
2. Inventory valuation and cost of goods sold. ACR may receive a cost reference for margin reporting
   and does not post inventory or COGS entries.
3. Deep revenue recognition under IFRS 15 or ASC 606 — performance-obligation identification,
   contract modification accounting, variable consideration allocation, contract assets and
   liabilities beyond the basic deferred-revenue schedule defined here.
4. Bank account management, payment execution, bank statement handling, bank reconciliation, and bank
   charges. These belong to the Cash and Bank domain (module CSB) and are consumed through a defined
   interface.
5. Cheque custody, deposit, clearing, endorsement, discounting, and stop payment. These belong to the
   Post-Dated Cheques domain (module PDC) and are consumed through a defined interface.
6. Tax rate maintenance, tax return filing, and tax authority reporting formats. ACR determines and
   posts tax from configured or externally supplied rates.
7. Customer master data maintenance (legal name, addresses, tax registrations) — consumed as an
   external view.
8. Currency master, exchange-rate maintenance, unrealized revaluation, and translation — owned by
   MultiCurrency (module MCR); ACR consumes rates and reports realized results.
9. Credit scoring model development and credit bureau data acquisition beyond the optional report
   request defined here.
10. Legal proceedings, litigation management, and external collection-agency operations. ACR records
    the referral and its outcome.
11. Debt factoring, securitization, and receivables financing.
12. Dunning letter visual design, postal and email delivery mechanics, and e-invoicing network
    transport.
13. Payroll, fixed assets, and supplier-side payables functionality.

### 1.5 Actors and Roles

| Actor | Type | Responsibilities in this module |
|---|---|---|
| ACR Specialist | Internal human role | Capture invoices, credit notes, and receipts; apply cash; maintain receipt references; correct identified receipts. |
| Credit Controller | Internal human role | Maintain credit profiles, set and propose limit changes, review exposure, place and release credit holds, record credit insurance, evaluate credit bureau reports. |
| Collections Analyst | Internal human role | Run dunning, issue notices, record promises to pay, work collection cases, record call notes, recommend escalation and write-off. |
| Sales Representative | Internal human role | Request invoices from orders, view customer credit status, respond to disputes, request credit overrides. |
| ACR Manager | Internal human role | Approve credit overrides above tolerance, credit limit changes, write-offs, refunds, interest and fee waivers, legal referral. |
| Treasurer | Internal human role | Confirm bank credits and deposit dates, approve refunds for payment, approve credit insurance and bank guarantee references. |
| Tax Accountant | Internal human role | Maintain tax and withholding configuration, review tax corrections, authorize write-off tax relief. |
| Customer | External party | Receives invoices and statements, remits payment and remittance advice, raises disputes, confirms balances. |
| Auditor | Internal human role (read-only) | Inspects invoices, applications, approvals, dunning history, provisions, write-offs, and reconciliation evidence. |
| Scheduler | System actor | Executes date-driven work: recurring invoices, due-date aging, dunning runs, interest accrual, provision runs, statement generation. |
| Credit Bureau | External service (optional) | Supplies credit reports and scores used in credit review. |
| Tax Service | External service (optional) | Determines tax treatment and amounts for invoice lines. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Receivable | A customer's obligation to pay for goods or services delivered, recognized as an open item in this module. |
| Customer invoice | The billing document that creates one or more receivable open items. |
| Credit note | A document that reduces a receivable, typically for a return, price correction, rebate, or dispute settlement. |
| Debit note | A document that increases a receivable without a new sale, such as a price adjustment, freight recharge, or penalty. |
| Receipt | A record of value received from a customer: cash, cheque, transfer, card, or online payment reference. |
| Application | The act of allocating receipt value, credit note value, or deposit value to a specific open item. |
| Applied amount | The portion of a receipt allocated to open items. |
| Unapplied cash | Receipt value received from an identified customer but not yet allocated to an open item. It is a liability, not revenue. |
| On-account amount | Synonym for unapplied cash held against a customer account for future allocation. |
| Unidentified receipt | Receipt value for which the paying customer is not yet known; it cannot be applied until identified. |
| Customer open item | The subledger record of an amount receivable, with its own due date, settlement progress, and status. |
| Settlement | The reduction of an open item by application of a receipt, credit note, deposit, write-off, or netting. |
| Payment term | The rule set that derives due dates, installments, and early-payment discounts for an invoice. |
| Due date | The calendar date on which payment of an open item becomes overdue. |
| Installment plan | A schedule that splits a receivable into dated portions, either from the payment term or from an approved rescheduling. |
| Credit limit | The maximum approved exposure the business is willing to hold for a customer, expressed in a stated currency. |
| Credit exposure | The measured amount at risk for a customer: open receivables plus committed unbilled orders, less unapplied cash and available deposits. |
| Credit hold | A block that prevents new invoices or deliveries from being released to a customer until a credit decision is recorded. |
| Dunning | The structured, escalating process of reminding a customer of overdue amounts and requesting payment. |
| Dunning level | The escalation step assigned to an overdue item, derived from days overdue, amount, and customer risk. |
| Promise to pay | A customer commitment, recorded by a collections analyst, to pay a stated amount by a stated date. |
| Broken promise | A promise to pay whose date has passed without the promised amount being received. |
| Dispute | A customer's formal objection to all or part of an open item, which freezes dunning and defines a resolution path. |
| Deduction | An amount withheld by a customer from a payment, usually citing a reason such as damage, rebate, or short delivery. |
| Short pay | A receipt smaller than the open amount it references. |
| Write-off | The approved removal of an uncollectible amount from receivables. |
| Provision (allowance) | The estimated expected credit loss on receivables, recorded as an allowance against the receivable balance. |
| Recovery | A payment received for an amount previously written off. |
| Late-payment interest | Simple interest charged on overdue amounts under a contractual or statutory rule. |
| Retention | A portion of an invoice withheld by the customer until a contractual milestone or warranty period ends. |
| Withholding tax (customer) | Tax that the customer is legally required to deduct from payment and remit to a tax authority on the supplier's behalf. |
| Customer deposit / advance | Value received before the corresponding invoice exists; a liability to deliver goods, services, or a refund. |
| Post-dated cheque (PDC) | A cheque dated in the future, held until its maturity and presented for clearing on or after that date. |
| Aging bucket | A time band, measured from due date, used to classify and report open items. |
| Statement | A periodic notice to a customer listing movements and the closing balance, used to confirm the receivable. |
| Realized exchange difference | The difference between the functional-currency value of a receivable at recognition and the functional-currency value of the consideration received at settlement. |
| Netting | The offset of a customer receivable against a supplier payable for the same business partner, producing a single settlement. |
| Days sales outstanding (DSO) | The average number of days that credit sales remain uncollected. |
| Override | An approved exception to a credit limit, tolerance, or policy threshold, recorded with actor, reason, and expiry. |
| Deferred revenue | Consideration received or billed for which the performance obligation is not yet satisfied; released to revenue over the schedule. |

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


This module owns the following entities. Types follow the notation in §8 of the project standard:
`money` is an object `{"amount": "<decimal string>", "currency": "<ISO 4217>"}`; `ref(Entity)`
references an entity defined in this specification; `ref(XView)` references an external entity view
defined in §2.2. All amounts are exact decimals; no binary floating point is used anywhere
*(shared definition, locally restated)*.

#### 2.1.1 CustomerInvoice

```json
{
  "name": "CustomerInvoice",
  "kind": "aggregate_root",
  "description": "A customer billing document that creates receivable open items.",
  "identity": ["invoice_id"],
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "From the ACR invoice sequence; unique per legal entity and fiscal year."},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true, "immutable": true},
    {"name": "customer_invoice_number", "type": "string(40)", "required": false,
     "description": "Customer's own reference; not the internal identity."},
    {"name": "invoice_type", "type": "enum(DIRECT|ORDER_BASED|RECURRING|INSTALLMENT|MILESTONE|INTERCOMPANY)",
     "required": true, "immutable": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "exchange_rate", "type": "rate", "required": true,
     "description": "1 unit of currency = rate units of the ledger functional currency, as of posting_date."},
    {"name": "payment_term_id", "type": "ref(PaymentTermView)", "required": true},
    {"name": "payment_term_snapshot", "type": "object", "required": true,
     "description": "Frozen copy of the payment-term rules used to derive due dates."},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "withholding_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "receivable_amount", "type": "money", "required": true,
     "description": "Amount the customer is expected to remit: gross_amount minus withholding_amount."},
    {"name": "functional_total", "type": "money", "required": true,
     "description": "gross_amount converted at exchange_rate, rounded once to functional minor units."},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|PartiallySettled|Settled|Disputed|Reversed|Cancelled)",
     "required": true},
    {"name": "credit_decision", "type": "enum(NotRequired|WithinLimit|Overridden|Held)",
     "required": true, "description": "Recorded outcome of the credit check at approval."},
    {"name": "credit_override_id", "type": "uuid", "required": false},
    {"name": "billing_reference", "type": "object", "required": false,
     "description": "{order_id, delivery_id, milestone_id}; present for ORDER_BASED, RECURRING and MILESTONE invoices."},
    {"name": "intercompany", "type": "object", "required": false,
     "description": "{counterparty_legal_entity_id, agreement_id, settlement_due_date}; required when invoice_type = INTERCOMPANY."},
    {"name": "snapshot", "type": "object", "required": true,
     "description": "Customer legal name, tax registrations, billing address, credit group, and default currency at posting."},
    {"name": "lines", "type": "array(InvoiceLine)", "required": true, "min_items": 1},
    {"name": "tax_lines", "type": "array(TaxLine)", "required": true},
    {"name": "withholding_lines", "type": "array(WithholdingLine)", "required": true},
    {"name": "installment_plan_id", "type": "ref(InstallmentPlan)", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reversal_of_invoice_id", "type": "ref(CustomerInvoice)", "required": false},
    {"name": "reversal_reason_code", "type": "string(20)", "required": false}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "net_amount.amount = SUM(lines.net_amount.amount)",
    "tax_amount.amount = SUM(tax_lines.tax_amount.amount)",
    "withholding_amount.amount = SUM(withholding_lines.amount.amount)",
    "receivable_amount.amount = gross_amount.amount - withholding_amount.amount",
    "net_amount.currency = tax_amount.currency = gross_amount.currency = currency",
    "status IN (Posted, PartiallySettled, Settled, Disputed, Reversed) implies journal_id EXISTS"
  ],
  "lifecycle": "ACR-SM-001"
}
```

#### 2.1.2 InvoiceLine

```json
{
  "name": "InvoiceLine",
  "kind": "entity",
  "description": "A billed item, service period, or charge within a customer invoice.",
  "identity": ["invoice_line_id"],
  "fields": [
    {"name": "invoice_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": true, "immutable": true},
    {"name": "line_number", "type": "int", "required": true, "immutable": true},
    {"name": "item_reference", "type": "string(60)", "required": false,
     "description": "External item, product, or service identifier."},
    {"name": "description", "type": "string(240)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "discount_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "net_amount", "type": "money", "required": true,
     "description": "quantity x unit_price - discount_amount, rounded to currency minor units."},
    {"name": "revenue_account_purpose", "type": "string(40)", "required": true,
     "description": "Configured purpose that resolves to a revenue account in the ledger."},
    {"name": "dimensions", "type": "object", "required": false,
     "description": "{cost_center, profit_center, project, contract, sales_region}."},
    {"name": "service_period_start", "type": "date", "required": false},
    {"name": "service_period_end", "type": "date", "required": false},
    {"name": "deferred_months", "type": "int", "required": false, "default": 0,
     "description": "Number of calendar months over which this line's net amount is released from deferred revenue."},
    {"name": "retention_percent", "type": "decimal(5,2)", "required": false, "default": "0.00"},
    {"name": "cost_reference", "type": "money", "required": false,
     "description": "Informational cost of goods or service supplied by an external system; never posted by ACR."}
  ],
  "invariants": [
    "net_amount.amount = ROUND_HALF_UP(quantity * unit_price.amount, MINOR_UNITS(unit_price.currency)) - discount_amount.amount",
    "service_period_end >= service_period_start when either is present",
    "deferred_months >= 0"
  ]
}
```

#### 2.1.3 TaxLine

```json
{
  "name": "TaxLine",
  "kind": "entity",
  "description": "A calculated output-tax component of an invoice, retained as evidence of the tax determination.",
  "identity": ["tax_line_id"],
  "fields": [
    {"name": "tax_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": true, "immutable": true},
    {"name": "tax_code_id", "type": "ref(TaxCodeView)", "required": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true, "description": "ISO 3166-1 alpha-2 country code."},
    {"name": "taxable_base", "type": "money", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "reverse_charge", "type": "bool", "required": true, "default": false},
    {"name": "exemption_reason", "type": "string(40)", "required": false},
    {"name": "determination_source", "type": "enum(LOCAL_TABLE|TAX_SERVICE|MANUAL_OVERRIDE)", "required": true}
  ],
  "invariants": [
    "tax_amount.amount = ROUND_HALF_UP(taxable_base.amount * rate, MINOR_UNITS(tax_amount.currency))",
    "taxable_base.currency = tax_amount.currency"
  ]
}
```

#### 2.1.4 WithholdingLine

```json
{
  "name": "WithholdingLine",
  "kind": "entity",
  "description": "An amount a customer is legally required to deduct from payment and remit to a tax authority.",
  "identity": ["withholding_line_id"],
  "fields": [
    {"name": "withholding_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": true, "immutable": true},
    {"name": "withholding_code_id", "type": "ref(WithholdingTaxCodeView)", "required": true},
    {"name": "base_amount", "type": "money", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "receivable_from", "type": "enum(CUSTOMER|TAX_AUTHORITY)", "required": true,
     "description": "TAX_AUTHORITY when a certificate is obtainable and the withheld amount is recoverable from the authority."},
    {"name": "certificate_reference", "type": "string(40)", "required": false}
  ],
  "invariants": [
    "amount.amount = ROUND_HALF_UP(base_amount.amount * rate, MINOR_UNITS(amount.currency))"
  ]
}
```

#### 2.1.5 CreditNote

```json
{
  "name": "CreditNote",
  "kind": "aggregate_root",
  "description": "A document that reduces a receivable, with or without reference to an invoice.",
  "identity": ["credit_note_id"],
  "fields": [
    {"name": "credit_note_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": false,
     "description": "Present for invoice-referenced credits; absent for on-account credits."},
    {"name": "reason_code", "type": "enum(RETURN|PRICE_ADJUSTMENT|REBATE|DISPUTE_SETTLEMENT|BILLING_ERROR|GOODWILL|OTHER)",
     "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "exchange_rate", "type": "rate", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Applied|PartiallyApplied|Reversed|Cancelled)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "lines", "type": "array(InvoiceLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "gross_amount.amount > 0",
    "invoice_id EXISTS implies invoice.customer_id = customer_id and invoice.currency = currency"
  ],
  "lifecycle": "ACR-SM-001"
}
```

#### 2.1.6 DebitNote

```json
{
  "name": "DebitNote",
  "kind": "aggregate_root",
  "description": "A document that increases a receivable without a new sale, such as a price adjustment, freight recharge, or contractual penalty.",
  "identity": ["debit_note_id"],
  "fields": [
    {"name": "debit_note_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": false},
    {"name": "reason_code", "type": "enum(PRICE_ADJUSTMENT|FREIGHT_RECHARGE|PENALTY|TAX_CORRECTION|OTHER)", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "exchange_rate", "type": "rate", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "revenue_account_purpose", "type": "string(40)", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|PartiallySettled|Settled|Reversed|Cancelled)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": ["gross_amount.amount = net_amount.amount + tax_amount.amount", "gross_amount.amount > 0"],
  "lifecycle": "ACR-SM-001"
}
```

#### 2.1.7 Receipt

```json
{
  "name": "Receipt",
  "kind": "aggregate_root",
  "description": "Value received from a customer, identified or unidentified, and its allocation state.",
  "identity": ["receipt_id"],
  "fields": [
    {"name": "receipt_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": false,
     "description": "Absent while the receipt is unidentified."},
    {"name": "receipt_date", "type": "date", "required": true, "immutable": true},
    {"name": "value_date", "type": "date", "required": true,
     "description": "Date the funds are available to the business; used as the exchange date for foreign currency."},
    {"name": "deposit_date", "type": "date", "required": false},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "exchange_rate", "type": "rate", "required": true},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "applied_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "unapplied_amount", "type": "money", "required": true},
    {"name": "refunded_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "method", "type": "enum(CASH|CHEQUE|TRANSFER|CARD|ONLINE)", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccountView)", "required": false,
     "description": "Required for CASH and TRANSFER; for CHEQUE it is the bank named by the instrument until deposit."},
    {"name": "instrument_reference", "type": "string(60)", "required": false,
     "description": "Cheque number, card authorisation code, or online payment reference."},
    {"name": "remittance_reference", "type": "string(140)", "required": false,
     "description": "Customer remittance advice text or structured reference; evidence for matching."},
    {"name": "pdc_request_id", "type": "ref(PDCRequest)", "required": false},
    {"name": "status", "type": "enum(Unidentified|Posted|PartiallyApplied|Applied|Reversed)", "required": true},
    {"name": "reversal_reason_code", "type": "enum(NSF|STOPPED|DUPLICATE|RETURNED|USER_ERROR)", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount = applied_amount.amount + unapplied_amount.amount + refunded_amount.amount",
    "status = Reversed implies EXISTS reversal journal",
    "status = Unidentified implies customer_id NOT EXISTS and applied_amount.amount = 0"
  ],
  "lifecycle": "ACR-SM-003"
}
```

#### 2.1.8 ReceiptApplication

```json
{
  "name": "ReceiptApplication",
  "kind": "entity",
  "description": "The allocation of receipt value to one open item, with its realized exchange result.",
  "identity": ["application_id"],
  "fields": [
    {"name": "application_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_id", "type": "ref(Receipt)", "required": true},
    {"name": "open_item_id", "type": "ref(CustomerOpenItem)", "required": true},
    {"name": "applied_amount", "type": "money", "required": true,
     "description": "Amount in the open item's transaction currency, non-negative."},
    {"name": "applied_functional_amount", "type": "money", "required": true,
     "description": "Receivable relieved in the ledger functional currency at the item's initial rate."},
    {"name": "cash_functional_amount", "type": "money", "required": true,
     "description": "Receipt value consumed in the functional currency at the receipt's rate."},
    {"name": "fx_gain_loss", "type": "money", "required": true,
     "description": "cash_functional_amount - applied_functional_amount; positive is a gain."},
    {"name": "discount_taken", "type": "money", "required": true, "default": "0.00"},
    {"name": "deduction_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "deduction_reason_code", "type": "string(20)", "required": false},
    {"name": "applied_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Active|Reversed)", "required": true},
    {"name": "reversal_reason_code", "type": "string(20)", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "applied_amount.amount > 0",
    "applied_amount.currency IN (receipt.currency, open_item.currency)",
    "applied_amount.amount <= open_item.outstanding_amount.amount at application time",
    "status = Active implies open_item.outstanding_amount includes this application effect"
  ]
}
```

#### 2.1.9 CustomerOpenItem

```json
{
  "name": "CustomerOpenItem",
  "kind": "aggregate_root",
  "description": "The subledger record of an amount receivable, its due date, and its settlement progress.",
  "identity": ["open_item_id"],
  "fields": [
    {"name": "open_item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "document_type", "type": "enum(INVOICE|CREDIT_NOTE|DEBIT_NOTE|INTEREST|DUNNING_FEE|CHARGEBACK)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true, "description": "ID of the originating document."},
    {"name": "document_number", "type": "string(32)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "initial_rate", "type": "rate", "required": true,
     "description": "Rate at initial recognition; remains the basis for realized differences."},
    {"name": "initial_functional_amount", "type": "money", "required": true},
    {"name": "original_amount", "type": "money", "required": true},
    {"name": "settled_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "written_off_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "outstanding_amount", "type": "money", "required": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Open|PartiallySettled|Settled|Disputed|WrittenOff|Closed)", "required": true},
    {"name": "dispute_id", "type": "ref(Dispute)", "required": false},
    {"name": "dunning_level", "type": "int", "required": true, "default": 0},
    {"name": "last_dunning_date", "type": "date", "required": false},
    {"name": "promise_to_pay_id", "type": "ref(PromiseToPay)", "required": false},
    {"name": "dunning_block_reason", "type": "string(20)", "required": false,
     "description": "DISPUTE, PROMISE, HOLD, LEGAL, CREDIT_NOTE_PENDING, DECEASED, INSOLVENCY."},
    {"name": "control_account_purpose", "type": "string(40)", "required": true},
    {"name": "dimensions", "type": "object", "required": false},
    {"name": "installment_sequence", "type": "int", "required": false},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "original_amount.amount = settled_amount.amount + written_off_amount.amount + outstanding_amount.amount",
    "outstanding_amount.amount >= 0",
    "status = Settled implies outstanding_amount.amount = 0",
    "status = WrittenOff implies written_off_amount.amount > 0",
    "dunning_level >= 0"
  ],
  "lifecycle": "ACR-SM-002"
}
```

#### 2.1.10 CreditProfile

```json
{
  "name": "CreditProfile",
  "kind": "aggregate_root",
  "description": "The credit policy held for one customer in one legal entity.",
  "identity": ["credit_profile_id"],
  "fields": [
    {"name": "credit_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "limit_amount", "type": "money", "required": true},
    {"name": "limit_expiry_date", "type": "date", "required": false},
    {"name": "risk_category", "type": "enum(A|B|C|D|E)", "required": true,
     "description": "A is lowest risk; E is highest."},
    {"name": "payment_behavior_score", "type": "decimal(5,2)", "required": false,
     "description": "Average days late over the trailing 12 months, computed by ACR."},
    {"name": "review_frequency_months", "type": "int", "required": true, "default": 12},
    {"name": "next_review_date", "type": "date", "required": true},
    {"name": "insurance", "type": "object", "required": false,
     "description": "{insurer, policy_reference, covered_amount, cover_percent, valid_to}."},
    {"name": "security", "type": "object", "required": false,
     "description": "{security_type: BANK_GUARANTEE|PARENT_GUARANTEE|DEPOSIT|LETTER_OF_CREDIT, reference, amount, valid_to}."},
    {"name": "hold", "type": "object", "required": false,
     "description": "{is_held, reason_code, placed_by, placed_at, release_authority_role}."},
    {"name": "status", "type": "enum(Active|Restricted|Blocked)", "required": true},
    {"name": "last_review_id", "type": "ref(CreditReview)", "required": false}
  ],
  "invariants": [
    "limit_amount.amount >= 0",
    "status = Blocked implies hold.is_held = true",
    "next_review_date >= latest CreditReview.review_date"
  ],
  "lifecycle": "ACR-SM-008"
}
```

#### 2.1.11 CreditReview

```json
{
  "name": "CreditReview",
  "kind": "entity",
  "description": "A recorded credit decision with the exposure evidence that supported it.",
  "identity": ["review_id"],
  "fields": [
    {"name": "review_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "review_date", "type": "date", "required": true},
    {"name": "trigger", "type": "enum(SCHEDULED|LIMIT_REQUEST|EXCEPTION|BUREAU_ALERT|INSURANCE_CHANGE)", "required": true},
    {"name": "exposure_snapshot", "type": "object", "required": true,
     "description": "{open_receivables, open_orders, unapplied_cash, deposits, exposure, currency, as_of}."},
    {"name": "bureau_report", "type": "object", "required": false,
     "description": "{report_id, provider, score, rating, adverse_flags[]} from the credit bureau view."},
    {"name": "previous_limit", "type": "money", "required": true},
    {"name": "proposed_limit", "type": "money", "required": true},
    {"name": "decision", "type": "enum(Unchanged|Increased|Decreased|Hold|Release|Blocked)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "decided_at", "type": "datetime", "required": false},
    {"name": "reason", "type": "string(240)", "required": true}
  ],
  "invariants": [
    "decision IN (Increased, Decreased) implies approved_by EXISTS and proposed_limit <> previous_limit",
    "exposure_snapshot.as_of = review_date"
  ]
}
```

#### 2.1.12 InstallmentPlan

```json
{
  "name": "InstallmentPlan",
  "kind": "entity",
  "description": "The dated split of a receivable, derived from a payment term or from an approved rescheduling.",
  "identity": ["plan_id"],
  "fields": [
    {"name": "plan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(INVOICE|DEBIT_NOTE|RESCHEDULE)", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "source", "type": "enum(PAYMENT_TERM|APPROVED_RESCHEDULE)", "required": true},
    {"name": "approval_reference", "type": "uuid", "required": false,
     "description": "Required when source = APPROVED_RESCHEDULE."},
    {"name": "installments", "type": "array(object)", "required": true, "min_items": 1,
     "description": "[{sequence, due_date, amount, settled_amount, status}] with status enum(Open|PartiallySettled|Settled|Overdue)."}
  ],
  "invariants": [
    "SUM(installments.amount) = total_amount",
    "installments.sequence is a contiguous sequence starting at 1",
    "installments[*].due_date are non-decreasing in sequence order"
  ]
}
```

#### 2.1.13 RevenueSchedule

```json
{
  "name": "RevenueSchedule",
  "kind": "entity",
  "description": "A straight-line deferred-revenue release schedule for one invoice line.",
  "identity": ["schedule_id"],
  "fields": [
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_id", "type": "ref(CustomerInvoice)", "required": true},
    {"name": "invoice_line_id", "type": "ref(InvoiceLine)", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "deferred_amount", "type": "money", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "months", "type": "int", "required": true},
    {"name": "released_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "remaining_amount", "type": "money", "required": true},
    {"name": "next_release_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Completed|Cancelled)", "required": true}
  ],
  "invariants": [
    "remaining_amount.amount = deferred_amount.amount - released_amount.amount",
    "months >= 1",
    "end_date > start_date",
    "status = Completed implies remaining_amount.amount = 0"
  ]
}
```

#### 2.1.14 DunningProfile

```json
{
  "name": "DunningProfile",
  "kind": "configuration_entity",
  "description": "The escalation ladder, fees, and grace periods applied to a group of customers.",
  "identity": ["dunning_profile_id"],
  "fields": [
    {"name": "dunning_profile_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(60)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true, "description": "Fee currency."},
    {"name": "minimum_dunning_amount", "type": "money", "required": true, "default": "10.00"},
    {"name": "levels", "type": "array(object)", "required": true, "min_items": 1,
     "description": "[{level, min_days_overdue, max_days_overdue, fee_amount, grace_days, notice_text_code, escalation_role}]."},
    {"name": "legal_referral_level", "type": "int", "required": true},
    {"name": "interest_applies", "type": "bool", "required": true, "default": false},
    {"name": "active", "type": "bool", "required": true, "default": true}
  ],
  "invariants": [
    "levels are contiguous and start at 1",
    "levels[*].max_days_overdue >= levels[*].min_days_overdue",
    "legal_referral_level EXISTS in levels"
  ]
}
```

#### 2.1.15 DunningRun

```json
{
  "name": "DunningRun",
  "kind": "aggregate_root",
  "description": "One execution of dunning selection and notice creation for a set of customers.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "run_date", "type": "date", "required": true},
    {"name": "profile_ids", "type": "array(uuid)", "required": true},
    {"name": "selection", "type": "object", "required": true,
     "description": "{customer_ids[], min_days_overdue, min_amount, include_disputed=false}."},
    {"name": "items_selected", "type": "int", "required": true},
    {"name": "items_dunned", "type": "int", "required": true},
    {"name": "items_blocked", "type": "int", "required": true},
    {"name": "total_fees", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Issued|Reversed)", "required": true},
    {"name": "letter_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "items_selected = items_dunned + items_blocked",
    "status = Issued implies letter_ids EXISTS",
    "status = Reversed implies all related fees are reversed"
  ]
}
```

#### 2.1.16 DunningLetter

```json
{
  "name": "DunningLetter",
  "kind": "entity",
  "description": "A dunning notice issued to one customer at one level, retained as collection evidence.",
  "identity": ["letter_id"],
  "fields": [
    {"name": "letter_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_id", "type": "ref(DunningRun)", "required": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "level", "type": "int", "required": true},
    {"name": "open_item_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "amount_dunned", "type": "money", "required": true},
    {"name": "fee_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "issued_at", "type": "datetime", "required": true},
    {"name": "delivery_channel", "type": "enum(PRINT|EMAIL|PORTAL)", "required": true},
    {"name": "status", "type": "enum(Issued|Cancelled)", "required": true},
    {"name": "cancellation_reason", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "amount_dunned > 0",
    "level >= 1",
    "status = Cancelled implies cancellation_reason EXISTS"
  ]
}
```

#### 2.1.17 CollectionCase

```json
{
  "name": "CollectionCase",
  "kind": "aggregate_root",
  "description": "A focused collection effort for a customer, with notes, promises, and escalation.",
  "identity": ["case_id"],
  "fields": [
    {"name": "case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "opened_date", "type": "date", "required": true},
    {"name": "reason_code", "type": "enum(NON_PAYMENT|PARTIAL_PAYMENT|DISPUTE|INSOLVENCY|BROKEN_PROMISE|CHEQUE_BOUNCE|ESCALATION)", "required": true},
    {"name": "severity", "type": "enum(Low|Medium|High|Critical)", "required": true},
    {"name": "owner_role", "type": "enum(COLLECTIONS_ANALYST|CREDIT_CONTROLLER|AR_MANAGER)", "required": true},
    {"name": "exposure_at_open", "type": "money", "required": true},
    {"name": "status", "type": "enum(Open|Working|PromiseActive|Escalated|Legal|Closed)", "required": true},
    {"name": "notes", "type": "array(object)", "required": false,
     "description": "[{at, actor_id, channel: PHONE|EMAIL|PORTAL|LETTER|VISIT, summary, next_action_date}]."},
    {"name": "legal_referral", "type": "object", "required": false,
     "description": "{referred_at, counsel_reference, claim_amount, currency, outcome, closed_at}."},
    {"name": "closed_at", "type": "datetime", "required": false},
    {"name": "closure_reason", "type": "enum(SETTLED|PROMISE_KEPT|WRITTEN_OFF|LEGAL_RECOVERY|NO_ACTION)", "required": false}
  ],
  "invariants": [
    "status = Legal implies legal_referral.referred_at EXISTS",
    "status = Closed implies closed_at EXISTS and closure_reason EXISTS"
  ],
  "lifecycle": "ACR-SM-005"
}
```

#### 2.1.18 PromiseToPay

```json
{
  "name": "PromiseToPay",
  "kind": "entity",
  "description": "A customer commitment to pay stated open items by a stated date.",
  "identity": ["promise_id"],
  "fields": [
    {"name": "promise_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "case_id", "type": "ref(CollectionCase)", "required": false},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "open_item_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "promised_amount", "type": "money", "required": true},
    {"name": "promised_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "recorded_by", "type": "uuid", "required": true},
    {"name": "recorded_at", "type": "datetime", "required": true},
    {"name": "channel", "type": "enum(PHONE|EMAIL|PORTAL|LETTER|MEETING)", "required": true},
    {"name": "status", "type": "enum(Active|Kept|Broken|Cancelled)", "required": true},
    {"name": "kept_amount", "type": "money", "required": false},
    {"name": "kept_date", "type": "date", "required": false}
  ],
  "invariants": [
    "promised_amount.amount > 0",
    "promised_date > recorded_at date",
    "status = Kept implies kept_amount.amount >= promised_amount.amount"
  ],
  "lifecycle": "ACR-SM-006"
}
```

#### 2.1.19 Dispute

```json
{
  "name": "Dispute",
  "kind": "aggregate_root",
  "description": "A customer objection to an open item, with its resolution path and evidence.",
  "identity": ["dispute_id"],
  "fields": [
    {"name": "dispute_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "open_item_id", "type": "ref(CustomerOpenItem)", "required": true},
    {"name": "disputed_amount", "type": "money", "required": true},
    {"name": "reason_code", "type": "enum(PRICE|QUANTITY|QUALITY|DAMAGE|DELIVERY|REBATE|DUPLICATE_BILLING|TAX|CONTRACT_TERMS|OTHER)",
     "required": true},
    {"name": "raised_at", "type": "datetime", "required": true},
    {"name": "raised_by", "type": "uuid", "required": true},
    {"name": "customer_evidence_reference", "type": "string(140)", "required": false},
    {"name": "status", "type": "enum(Raised|UnderReview|Accepted|PartiallyAccepted|Rejected|Closed)", "required": true},
    {"name": "resolution", "type": "object", "required": false,
     "description": "{resolution_type: CREDIT_NOTE|WRITE_OFF|REBILL|NO_ACTION, document_id, approved_by, resolved_at, notes}."},
    {"name": "resolved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "0 < disputed_amount.amount <= open_item.outstanding_amount.amount",
    "status IN (Accepted, PartiallyAccepted) implies resolution.resolution_type IN (CREDIT_NOTE, WRITE_OFF, REBILL)",
    "status = Closed implies resolution EXISTS"
  ],
  "lifecycle": "ACR-SM-004"
}
```

#### 2.1.20 WriteOff

```json
{
  "name": "WriteOff",
  "kind": "aggregate_root",
  "description": "An approved removal of uncollectible amounts from receivables.",
  "identity": ["write_off_id"],
  "fields": [
    {"name": "write_off_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "open_item_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_relief_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "provision_applied", "type": "money", "required": true, "default": "0.00"},
    {"name": "expense_amount", "type": "money", "required": true},
    {"name": "reason_code", "type": "enum(INSOLVENCY|LEGAL_LIMITATION|COST_BENEFIT|UNCOLLECTIBLE|DISPUTE_SETTLEMENT|SMALL_BALANCE)", "required": true},
    {"name": "recovery_expected", "type": "bool", "required": true, "default": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed)", "required": true},
    {"name": "approval_id", "type": "uuid", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_relief_amount.amount",
    "net_amount.amount = provision_applied.amount + expense_amount.amount",
    "status = Posted implies journal_id EXISTS",
    "SUM(open_item_ids.outstanding_amount) >= gross_amount.amount"
  ],
  "lifecycle": "ACR-SM-007"
}
```

#### 2.1.21 Refund

```json
{
  "name": "Refund",
  "kind": "aggregate_root",
  "description": "An approved payment of a customer credit balance.",
  "identity": ["refund_id"],
  "fields": [
    {"name": "refund_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "source", "type": "enum(UNAPPLIED_CASH|DEPOSIT|CREDIT_NOTE|OVERPAYMENT)", "required": true},
    {"name": "source_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "method", "type": "enum(TRANSFER|CHEQUE|CARD_REVERSAL|CASH)", "required": true},
    {"name": "bank_account_id", "type": "ref(BankAccountView)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Paid|Reversed|Cancelled)", "required": true},
    {"name": "approval_id", "type": "uuid", "required": false},
    {"name": "paid_at", "type": "datetime", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "amount.amount > 0",
    "amount.amount <= available credit balance of the customer in the same currency",
    "status = Paid implies journal_id EXISTS and paid_at EXISTS"
  ],
  "lifecycle": "ACR-SM-009"
}
```

#### 2.1.22 CustomerDeposit

```json
{
  "name": "CustomerDeposit",
  "kind": "aggregate_root",
  "description": "Value received before invoicing, held as a liability until applied or refunded.",
  "identity": ["deposit_id"],
  "fields": [
    {"name": "deposit_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "receipt_id", "type": "ref(Receipt)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "original_amount", "type": "money", "required": true},
    {"name": "applied_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "refunded_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "available_amount", "type": "money", "required": true},
    {"name": "received_date", "type": "date", "required": true},
    {"name": "purpose", "type": "enum(GOODS_ADVANCE|SECURITY|SERVICE_RETAINER)", "required": true},
    {"name": "expiry_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Received|Available|PartiallyApplied|FullyApplied|Refunded)", "required": true}
  ],
  "invariants": [
    "original_amount.amount = applied_amount.amount + refunded_amount.amount + available_amount.amount",
    "available_amount.amount >= 0",
    "status = FullyApplied implies available_amount.amount = 0 and applied_amount.amount > 0"
  ],
  "lifecycle": "ACR-SM-010"
}
```

#### 2.1.23 InterestCharge

```json
{
  "name": "InterestCharge",
  "kind": "entity",
  "description": "A calculated late-payment interest amount for one open item and one accrual period.",
  "identity": ["charge_id"],
  "fields": [
    {"name": "charge_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "open_item_id", "type": "ref(CustomerOpenItem)", "required": true},
    {"name": "period_from", "type": "date", "required": true},
    {"name": "period_to", "type": "date", "required": true},
    {"name": "days", "type": "int", "required": true},
    {"name": "principal", "type": "money", "required": true},
    {"name": "reference_rate", "type": "decimal(9,6)", "required": true},
    {"name": "margin_points", "type": "decimal(9,6)", "required": true},
    {"name": "annual_rate", "type": "decimal(9,6)", "required": true},
    {"name": "day_count_basis", "type": "int", "required": true, "description": "365 or 360."},
    {"name": "amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Calculated|Posted|Waived|Reversed)", "required": true},
    {"name": "waiver_reference", "type": "uuid", "required": false},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "annual_rate = reference_rate + margin_points",
    "days = period_to - period_from + 1 in calendar days, > 0",
    "amount.amount = ROUND_HALF_UP(principal.amount * annual_rate * days / day_count_basis, MINOR_UNITS(amount.currency))"
  ]
}
```

#### 2.1.24 PDCRequest

```json
{
  "name": "PDCRequest",
  "kind": "aggregate_root",
  "description": "This module's request to the cheque register to take custody of a received post-dated cheque, and the resulting settlement state.",
  "identity": ["request_id"],
  "fields": [
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "open_item_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "cheque_number", "type": "string(20)", "required": true},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "drawer_name", "type": "string(120)", "required": true},
    {"name": "drawee_bank_name", "type": "string(120)", "required": false},
    {"name": "pdc_cheque_id", "type": "uuid", "required": false,
     "description": "Identifier assigned by the cheque register."},
    {"name": "recognition_point", "type": "enum(AT_CLEARANCE|AT_DEPOSIT|AT_RECEIPT)", "required": true,
     "description": "AT_CLEARANCE: receivable relieved when the cheque clears. AT_DEPOSIT: relieved when the cheque is deposited. AT_RECEIPT: relieved at registration through PDC_CHEQUE_IN_HAND."},
    {"name": "receipt_id", "type": "ref(Receipt)", "required": false},
    {"name": "status", "type": "enum(Requested|Registered|Rejected|Cleared|Bounced|Replaced|Cancelled)", "required": true},
    {"name": "bounce", "type": "object", "required": false,
     "description": "{bounce_date, reason_code, bank_charge, reinstated_at, replacement_request_id}."}
  ],
  "invariants": [
    "maturity_date >= cheque_date",
    "status IN (Cleared, Bounced) implies pdc_cheque_id EXISTS",
    "status = Bounced implies bounce.reinstated_at EXISTS"
  ],
  "lifecycle": "ACR-SM-011"
}
```

#### 2.1.25 CustomerStatement

```json
{
  "name": "CustomerStatement",
  "kind": "aggregate_root",
  "description": "A generated statement of account for a customer and period, retained as balance-confirmation evidence.",
  "identity": ["statement_id"],
  "fields": [
    {"name": "statement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_id", "type": "ref(CustomerView)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "period_from", "type": "date", "required": true},
    {"name": "period_to", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "invoiced_amount", "type": "money", "required": true},
    {"name": "credited_amount", "type": "money", "required": true},
    {"name": "receipts_applied", "type": "money", "required": true},
    {"name": "interest_and_fees", "type": "money", "required": true},
    {"name": "written_off_amount", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "status", "type": "enum(Generated|Issued|Disputed|Confirmed)", "required": true},
    {"name": "issued_at", "type": "datetime", "required": false},
    {"name": "delivery_channel", "type": "enum(PRINT|EMAIL|PORTAL)", "required": false},
    {"name": "reconciliation", "type": "object", "required": false,
     "description": "{customer_confirmed_balance, difference, difference_reason, evidence_reference, confirmed_at}."}
  ],
  "invariants": [
    "closing_balance.amount = opening_balance.amount + invoiced_amount.amount - credited_amount.amount - receipts_applied.amount + interest_and_fees.amount - written_off_amount.amount",
    "period_to > period_from",
    "status = Confirmed implies reconciliation.customer_confirmed_balance EXISTS"
  ]
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned by another party. This module never writes
these records. Fields not listed are not used. Where a field is marked as snapshotted, the value is
copied onto the transaction and later master-data changes do not alter it.

#### 2.2.1 CustomerView

```json
{
  "name": "CustomerView",
  "owner": "Business partner master (external to this module)",
  "purpose": "Identity, tax registration, currency, and payment-term defaults needed to bill and collect.",
  "fields": [
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true, "snapshot": true},
    {"name": "tax_registration_numbers", "type": "array(string(40))", "required": false, "snapshot": true},
    {"name": "billing_address", "type": "object", "required": false, "snapshot": true},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "payment_term_id", "type": "ref(PaymentTermView)", "required": false, "snapshot": true},
    {"name": "credit_group", "type": "string(20)", "required": false,
     "description": "Customers sharing a credit group are assessed together for exposure."},
    {"name": "statement_cycle", "type": "enum(WEEKLY|MONTHLY|QUARTERLY|NONE)", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read at invoice capture, credit check, receipt identification, and statement generation. Transaction snapshots are immutable.",
  "fallback": "If the customer service is unavailable, capture is blocked for new customers; existing customers use their last retained view. Receipts may still be recorded as unidentified."
}
```

#### 2.2.2 PaymentTermView

```json
{
  "name": "PaymentTermView",
  "owner": "Shared configuration (external to this module)",
  "purpose": "Due-date, installment, cut-off, and early-payment-discount rules.",
  "fields": [
    {"name": "payment_term_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(60)", "required": true},
    {"name": "due_date_basis", "type": "enum(INVOICE_DATE|MONTH_END|FIXED_DAY)", "required": true},
    {"name": "net_days", "type": "int", "required": true},
    {"name": "cutoff_day", "type": "int", "required": false, "description": "1..31; used with MONTH_END."},
    {"name": "fixed_day_of_month", "type": "int", "required": false, "description": "1..31; used with FIXED_DAY."},
    {"name": "installments", "type": "array(object)", "required": false,
     "description": "[{sequence, percentage, days, basis: INVOICE_DATE|MONTH_END}] summing to 100 percent."},
    {"name": "early_payment_discount", "type": "object", "required": false,
     "description": "{discount_days, discount_percent, basis: NET|GROSS}."},
    {"name": "non_working_day_rule", "type": "enum(NONE|NEXT_WORKING_DAY|PREVIOUS_WORKING_DAY)", "required": true},
    {"name": "grace_days", "type": "int", "required": true, "default": 0}
  ],
  "freshness": "Read at invoice capture and snapshotted onto the invoice.",
  "fallback": "If unavailable, the last retained definition is used and the invoice records that a stale payment term was applied."
}
```

#### 2.2.3 TaxCodeView

```json
{
  "name": "TaxCodeView",
  "owner": "Tax configuration (external to this module)",
  "purpose": "Output-tax rate and treatment applied to invoice lines.",
  "fields": [
    {"name": "tax_code_id", "type": "uuid", "required": true},
    {"name": "name", "type": "string(60)", "required": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true},
    {"name": "tax_type", "type": "enum(STANDARD|REDUCED|ZERO|EXEMPT|REVERSE_CHARGE|OUT_OF_SCOPE)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "recoverable_percent", "type": "decimal(5,2)", "required": false},
    {"name": "reverse_charge", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false}
  ],
  "freshness": "Read at invoice posting for the posting date's effective version; the applied rate is snapshotted on TaxLine.",
  "fallback": "If unavailable and no local table entry matches, invoice posting is blocked with ACR-E-006."
}
```

#### 2.2.4 WithholdingTaxCodeView

```json
{
  "name": "WithholdingTaxCodeView",
  "owner": "Tax configuration (external to this module)",
  "purpose": "Customer withholding rate and recoverability.",
  "fields": [
    {"name": "withholding_code_id", "type": "uuid", "required": true},
    {"name": "jurisdiction", "type": "string(2)", "required": true},
    {"name": "basis", "type": "enum(NET|GROSS|TAX_EXCLUSIVE)", "required": true},
    {"name": "rate", "type": "decimal(9,6)", "required": true},
    {"name": "threshold", "type": "money", "required": false},
    {"name": "certificate_required", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true}
  ],
  "freshness": "Read at invoice capture; snapshotted on WithholdingLine.",
  "fallback": "If unavailable, withholding is not calculated and the invoice is flagged for tax review."
}
```

#### 2.2.5 CurrencyView

```json
{
  "name": "CurrencyView",
  "owner": "MultiCurrency (module MCR)",
  "purpose": "Currency identity and minor-unit scale used for all rounding.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "name", "type": "string(60)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|UP|DOWN)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read at document capture and posting.",
  "fallback": "ISO 4217 minor units are used as the default when the currency service is unavailable; a currency with no local definition cannot be posted."
}
```

#### 2.2.6 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency (module MCR)",
  "purpose": "Conversion of transaction currency to the ledger functional currency.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "source", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Draft|Published|Suspended)", "required": true}
  ],
  "freshness": "Read at posting and at application; the rate used is snapshotted on the document or open item.",
  "fallback": "If no published rate exists, the actor may enter a manual rate only when the configuration allows manual rates; otherwise posting is blocked with ACR-E-007."
}
```

#### 2.2.7 LedgerPeriodView

```json
{
  "name": "LedgerPeriodView",
  "owner": "General Ledger (module GNL)",
  "purpose": "Confirm that the functional currency, chart of accounts, and posting period accept the journal.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read before each journal submission; never cached beyond the transaction.",
  "fallback": "If the ledger service is unavailable, the journal is queued and the document remains unposted; the actor is informed that posting is pending ledger availability."
}
```

#### 2.2.8 BankAccountView

```json
{
  "name": "BankAccountView",
  "owner": "Cash and Bank (module CSB)",
  "purpose": "Identify the bank or cash account into which a receipt is deposited.",
  "fields": [
    {"name": "bank_account_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "account_name", "type": "string(120)", "required": true},
    {"name": "masked_number", "type": "string(34)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "account_type", "type": "enum(BANK|CASH|PETTY_CASH)", "required": true},
    {"name": "gl_account_purpose", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Closed)", "required": true}
  ],
  "freshness": "Read at receipt capture and at refund execution.",
  "fallback": "If unavailable, receipts may be recorded against a retained account reference but are marked as pending deposit confirmation."
}
```

#### 2.2.9 PostDatedChequeView

```json
{
  "name": "PostDatedChequeView",
  "owner": "Post-Dated Cheques (module PDC)",
  "purpose": "Status of a received cheque instrument held in custody, used to decide when the receivable is settled.",
  "fields": [
    {"name": "cheque_id", "type": "uuid", "required": true},
    {"name": "direction", "type": "enum(RECEIVED|ISSUED)", "required": true},
    {"name": "party_id", "type": "uuid", "required": true},
    {"name": "cheque_number", "type": "string(20)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "cheque_date", "type": "date", "required": true},
    {"name": "maturity_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Registered|Held|Endorsed|Deposited|Cleared|Bounced|Replaced|Discounted|Cancelled|Returned)", "required": true},
    {"name": "bank_account_id", "type": "uuid", "required": false}
  ],
  "freshness": "Read on demand when a cheque status is queried; status changes also arrive as events.",
  "fallback": "If unavailable, PDC receipts are suspended; already-registered cheques keep their last known status and the actor is warned that status may be stale."
}
```

#### 2.2.10 SalesOrderView

```json
{
  "name": "SalesOrderView",
  "owner": "Order management (external to this module)",
  "purpose": "Committed, not-yet-invoiced value that must count in credit exposure, and the reference for order-based invoicing.",
  "fields": [
    {"name": "order_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "committed_amount", "type": "money", "required": true},
    {"name": "invoiced_amount", "type": "money", "required": true},
    {"name": "open_commitment", "type": "money", "required": true},
    {"name": "requested_delivery_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Open|PartiallyDelivered|Delivered|Closed|Cancelled)", "required": true}
  ],
  "freshness": "Read at credit check and at exposure reporting; a snapshot time is recorded with each exposure figure.",
  "fallback": "If unavailable, exposure is computed from receivables and unapplied cash only, and the exposure report states that open orders were excluded."
}
```

#### 2.2.11 DeliveryView

```json
{
  "name": "DeliveryView",
  "owner": "Order management (external to this module)",
  "purpose": "Evidence that goods or services were delivered, used as the billing reference for order-based invoices.",
  "fields": [
    {"name": "delivery_id", "type": "uuid", "required": true},
    {"name": "order_id", "type": "uuid", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "delivery_date", "type": "date", "required": true},
    {"name": "delivered_value", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Planned|Shipped|Delivered|Returned|Cancelled)", "required": true}
  ],
  "freshness": "Read at invoice capture for the specific delivery.",
  "fallback": "If unavailable, the invoice may be captured as DIRECT with the delivery reference recorded as free text and flagged for later reconciliation."
}
```

#### 2.2.12 SupplierBalanceView

```json
{
  "name": "SupplierBalanceView",
  "owner": "Accounts Payable (module ACP)",
  "purpose": "Supplier payable available for offset against a customer receivable for the same business partner.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "open_payables_amount", "type": "money", "required": true},
    {"name": "due_items", "type": "array(object)", "required": false,
     "description": "[{supplier_invoice_id, document_number, due_date, outstanding_amount}]."},
    {"name": "status", "type": "enum(Active|Blocked)", "required": true}
  ],
  "freshness": "Read at netting proposal; the confirmed payable list is frozen when the netting agreement is executed.",
  "fallback": "If unavailable, netting is not offered and the receivable is collected normally."
}
```

#### 2.2.13 CreditBureauReportView

```json
{
  "name": "CreditBureauReportView",
  "owner": "External credit bureau (optional service)",
  "purpose": "Third-party credit evidence used in credit review.",
  "fields": [
    {"name": "report_id", "type": "string(60)", "required": true},
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "provider", "type": "string(60)", "required": true},
    {"name": "retrieved_at", "type": "datetime", "required": true},
    {"name": "score", "type": "int", "required": false},
    {"name": "rating", "type": "string(10)", "required": false},
    {"name": "recommended_limit", "type": "money", "required": false},
    {"name": "adverse_flags", "type": "array(string(40))", "required": false},
    {"name": "valid_to", "type": "date", "required": false}
  ],
  "freshness": "Requested at credit review; the retrieved report is retained as evidence.",
  "fallback": "If unavailable, credit review proceeds on internal payment history and manual references, and the review records that no bureau report was available."
}
```

### 2.3 Entity Relationships

```text
CustomerView 1 --- * CustomerInvoice 1 --- * InvoiceLine
                              | 1
                              +--- * TaxLine
                              +--- * WithholdingLine
                              +--- 0..1 InstallmentPlan 1 --- * installment portions
                              +--- * RevenueSchedule  (one per deferred line)
                              +--- * CustomerOpenItem   (one per installment portion)

CustomerInvoice 1 --- * CreditNote
CustomerInvoice 1 --- * DebitNote

CustomerView 1 --- * Receipt 1 --- * ReceiptApplication * --- 1 CustomerOpenItem
Receipt 1 --- 0..1 CustomerDeposit
Receipt 1 --- 0..1 PDCRequest

CustomerView 1 --- 1 CreditProfile 1 --- * CreditReview
CustomerView 1 --- * DunningLetter * --- 1 DunningRun * --- 1 DunningProfile
CustomerView 1 --- * CollectionCase 1 --- * PromiseToPay
CustomerOpenItem 1 --- 0..1 Dispute
CustomerOpenItem 1 --- * WriteOff (many-to-many expressed by open_item_ids)
CustomerView 1 --- * Refund
CustomerView 1 --- * InterestCharge * --- 1 CustomerOpenItem
CustomerView 1 --- * CustomerStatement
```

A customer has one credit profile per legal entity. A credit group may span several customers; exposure
is aggregated at credit-group level for the hold decision (ACR-BR-012). Every settlement-bearing document
creates open items, and every settlement action creates or reverses a `ReceiptApplication`, a
`WriteOff`, a `Refund`, or a netting reference. Open items are never deleted: they move to `Settled`,
`WrittenOff`, or `Closed` and remain readable.

### 2.4 State Machines and Lifecycles

#### 2.4.1 ACR-SM-001 — Customer document lifecycle (invoice, credit note, debit note)

| State | Meaning |
|---|---|
| Draft | Captured, not yet submitted; fully editable. |
| Submitted | Entered for approval; content frozen for the approver. |
| Approved | Approved; awaiting posting. |
| Posted | Journal accepted by the ledger; open items exist. |
| PartiallySettled | Posted and partly settled. |
| Settled | Fully settled; no open amount. |
| Disputed | One or more open items carry an active dispute. |
| Reversed | Reversing document posted; no further settlement permitted. |
| Cancelled | Abandoned before posting; no accounting effect. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Required fields complete; totals reconcile | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; separation of duties satisfied | Approved | Approval evidence stored |
| Submitted | Reject | Approver records reason | Draft | Reason retained |
| Draft, Approved | Cancel | No journal exists | Cancelled | Document number retained, not reused |
| Approved | Post | Period open; accounts determined; credit check passed or overridden | Posted | Journal emitted; open items created |
| Posted | Settle (partial) | Settlement amount below receivable | PartiallySettled | Settlement records created |
| Posted, PartiallySettled | Settle (full) | Outstanding becomes zero | Settled | Open items closed |
| Posted, PartiallySettled | Raise dispute | Disputed amount within outstanding | Disputed | Dunning blocked; dispute record created |
| Disputed | Resolve dispute | Resolution recorded | Posted or PartiallySettled | Dunning unblocked; credit note or write-off linked |
| Posted, PartiallySettled, Disputed | Reverse | Reversal approved; reversal period open; no settlement remains, or settlements are reversed first | Reversed | Reversing journal; open items cancelled |

#### 2.4.2 ACR-SM-002 — Customer open item

| State | Meaning |
|---|---|
| Open | Amount outstanding, no settlement yet. |
| PartiallySettled | Some settlement recorded; outstanding remains. |
| Settled | Outstanding is zero through settlement. |
| Disputed | An active dispute covers all or part of the item. |
| WrittenOff | Outstanding removed by an approved write-off. |
| Closed | Terminal; no further action, including after reversal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Partial settlement | 0 < settled amount < outstanding | PartiallySettled | Settlement recorded; aging continues |
| Open, PartiallySettled | Full settlement | Settled amount = outstanding | Settled | Closed after the settlement date's period closes |
| Open, PartiallySettled | Dispute raised | Disputed amount <= outstanding | Disputed | Dunning block set |
| Disputed | Dispute resolved | Resolution recorded | Open or PartiallySettled | Dunning block cleared |
| Open, PartiallySettled, Disputed | Write off | Approved; amount <= outstanding | WrittenOff | Write-off amount recorded; journal emitted |
| Settled, WrittenOff | Close | Period of final movement closed | Closed | Item becomes read-only |
| Settled, Closed | Application reversed | Reversal approved | Open | Receivable reinstated |

#### 2.4.3 ACR-SM-003 — Receipt

| State | Meaning |
|---|---|
| Unidentified | Value received; paying customer unknown. |
| Posted | Journal posted; value available for application. |
| PartiallyApplied | Some value applied to open items. |
| Applied | Fully applied; unapplied amount zero. |
| Reversed | Reversing journal posted; no further application. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Unidentified | Identify customer | Customer confirmed | Posted | Receipt becomes applicable |
| Posted | Apply | Applications posted | PartiallyApplied or Applied | Applications created |
| PartiallyApplied | Apply remaining | Applications posted | Applied | Unapplied amount becomes zero |
| Any posted state | Reverse | Approved; not yet refunded beyond available value | Reversed | Applications reversed; open items reinstated |
| Reversed | — | — | Terminal | Retained for audit |

#### 2.4.4 ACR-SM-004 — Dispute

| State | Meaning |
|---|---|
| Raised | Customer objection recorded; evidence pending. |
| UnderReview | Being investigated by ACR and sales. |
| Accepted | Customer position accepted in full. |
| PartiallyAccepted | Part of the disputed amount accepted. |
| Rejected | Customer position rejected. |
| Closed | Resolution executed and evidence filed. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Raised | Start review | Reviewer assigned | UnderReview | Dunning block confirmed |
| UnderReview | Accept | Resolution type recorded | Accepted | Credit note or write-off drafted |
| UnderReview | Partially accept | Accepted portion < disputed amount | PartiallyAccepted | Credit note drafted for accepted portion |
| UnderReview | Reject | Reason recorded | Rejected | Dunning resumes; customer notified |
| Accepted, PartiallyAccepted, Rejected | Close | Resolution document posted or no action recorded | Closed | Dispute aging stops |

#### 2.4.5 ACR-SM-005 — Collection case

| State | Meaning |
|---|---|
| Open | Case created; not yet worked. |
| Working | Analyst actively pursuing. |
| PromiseActive | A current promise to pay covers the case. |
| Escalated | Raised to ACR Manager or sales leadership. |
| Legal | Referred to legal counsel. |
| Closed | Terminal; outcome recorded. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Open | Begin work | Owner assigned | Working | Call notes begin |
| Working | Record promise | Promise date in future | PromiseActive | Dunning suppression for the promise window |
| PromiseActive | Promise kept | Receipt applied for promised amount | Closed | Closure reason PROMISE_KEPT |
| PromiseActive | Promise broken | Promise date passed; amount not received | Working | Broken-promise counter incremented |
| Working, PromiseActive | Escalate | Severity High or Critical | Escalated | Approval-level owner assigned |
| Escalated | Refer to legal | ACR Manager approval; amount above legal threshold | Legal | Legal referral recorded; dunning stops |
| Working, Escalated | Write off | Approved write-off posted | Closed | Closure reason WRITTEN_OFF |
| Legal | Close | Recovery or abandonment recorded | Closed | Closure reason LEGAL_RECOVERY or WRITTEN_OFF |

#### 2.4.6 ACR-SM-006 — Promise to pay

| State | Meaning |
|---|---|
| Active | Commitment recorded; window open. |
| Kept | Promised amount received by the promised date. |
| Broken | Promised date passed with insufficient receipt. |
| Cancelled | Superseded or withdrawn before the date. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Receipt covers promise | Applied value >= promised amount on or before promised date | Kept | Case moved to Closed if no other promise |
| Active | Date passes | Receipts below promised amount | Broken | Broken-promise count incremented; escalation rule applied |
| Active | Cancel | Recorded reason | Cancelled | Dunning resumes |

#### 2.4.7 ACR-SM-007 — Write-off

| State | Meaning |
|---|---|
| Draft | Prepared; not submitted. |
| Submitted | Awaiting approval. |
| Approved | Approved; awaiting posting. |
| Posted | Journal accepted; receivables reduced. |
| Reversed | Reversing journal posted; receivable reinstated. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Open items outstanding and eligible | Submitted | Approval request raised |
| Submitted | Approve | Approver authority covers amount; SoD satisfied | Approved | Approval evidence stored |
| Submitted | Reject | Reason recorded | Draft | Reason retained |
| Approved | Post | Period open; tax relief determined | Posted | Write-off journal; open items WrittenOff |
| Posted | Reverse | Within reversal window; approved | Reversed | Reversing journal; open items reinstated |

#### 2.4.8 ACR-SM-008 — Credit profile

| State | Meaning |
|---|---|
| Active | Normal credit terms apply. |
| Restricted | Trading allowed only with conditions (prepayment, reduced limit, security). |
| Blocked | New invoices and releases are prevented. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Active | Place hold | Credit controller decision | Blocked | Hold recorded; new invoices held |
| Active | Restrict | Credit review decision | Restricted | Restriction conditions recorded |
| Restricted | Release | Approved review; exposure within limit | Active | Hold cleared |
| Blocked | Release | ACR Manager approval; exposure within limit or override recorded | Active or Restricted | Release evidence recorded |
| Any | Review decision | Review completed | Active, Restricted, or Blocked | next_review_date advanced |

#### 2.4.9 ACR-SM-009 — Refund

| State | Meaning |
|---|---|
| Draft | Prepared; not submitted. |
| Submitted | Awaiting approval. |
| Approved | Approved; awaiting payment execution. |
| Paid | Payment confirmed; journals posted. |
| Reversed | Payment failed or was returned; credit balance reinstated. |
| Cancelled | Abandoned before approval. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Available credit balance sufficient | Submitted | Approval request raised |
| Submitted | Approve | Authority and SoD satisfied | Approved | Approval evidence stored |
| Approved | Pay | Bank confirmation received | Paid | Refund journal; source balance reduced |
| Approved | Cancel | Reason recorded | Cancelled | Balance remains available |
| Paid | Reverse | Payment returned or failed | Reversed | Reinstating journal; balance restored |

#### 2.4.10 ACR-SM-010 — Customer deposit

| State | Meaning |
|---|---|
| Received | Value received; not yet available for application. |
| Available | Confirmed and available to apply. |
| PartiallyApplied | Some value applied to invoices. |
| FullyApplied | No value remaining; all applied. |
| Refunded | Remaining value paid back to the customer. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Received | Confirm availability | Deposit confirmed (bank or manual) | Available | Deposit liability posted |
| Available | Apply | Amount <= available | PartiallyApplied or FullyApplied | Deposit applied to open items |
| PartiallyApplied | Apply remaining | Amount <= available | FullyApplied | Available amount becomes zero |
| Available, PartiallyApplied | Refund | Refund approved | Refunded | Deposit liability reduced; refund posted |

#### 2.4.11 ACR-SM-011 — PDC receipt request

| State | Meaning |
|---|---|
| Requested | Registration sent to the cheque register. |
| Registered | Cheque taken into custody; awaiting maturity. |
| Cleared | Cheque cleared; value received. |
| Bounced | Cheque dishonoured; receivable reinstated. |
| Replaced | Replaced by another instrument. |
| Rejected | Register refused registration. |
| Cancelled | Withdrawn before maturity. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Register | Register accepts instrument | Registered | Cheque reference stored |
| Requested | Reject | Register records reason | Rejected | Actor informed; item stays overdue |
| Registered | Clear | Clearing confirmed | Cleared | Receipt created and applied |
| Registered | Bounce | Dishonour confirmed | Bounced | Receivable reinstated; fee treatment per policy |
| Registered, Bounced | Replace | Replacement registered | Replaced | Old instrument closed; new request created |
| Registered | Cancel | Customer collects cheque or stops it | Cancelled | Cheque returned; item stays overdue |

### 2.5 Key Invariants

Invariants are checked at the stated time. `Continuous` means after every committed business
transaction; `Posting` means before a journal is emitted; `Close` means during period-end
reconciliation.

| ID | Invariant | Checked |
|---|---|---|
| INV-01 | For every open item: `original_amount = settled_amount + written_off_amount + outstanding_amount`. | Continuous |
| INV-02 | For every receipt: `amount = applied_amount + unapplied_amount + refunded_amount`. | Continuous |
| INV-03 | Debits equal credits in the functional currency for every journal emitted, to the minor unit. | Posting |
| INV-04 | The sum of open-item outstanding amounts per control-account purpose equals the ledger control balance for that purpose, within documented rounding. | Close |
| INV-05 | No receipt value is recognized as revenue: unapplied cash is always a liability purpose. | Posting |
| INV-06 | A posted document, application, or journal is immutable; corrections are reversals or new documents. | Continuous |
| INV-07 | Every dunning notice references at least one open item that was overdue on the run date. | Continuous |
| INV-08 | A disputed open item is never dunned until the dispute is closed or partially resolved. | Continuous |
| INV-09 | A credit limit override records actor, role, amount, reason, and expiry date. | Continuous |
| INV-10 | A write-off never exceeds the outstanding amount of the referenced open items. | Continuous |
| INV-11 | The sum of realized exchange differences over the life of an open item equals the difference between total functional cash received and the functional amount recognized at inception. | Close |
| INV-12 | Customer statement closing balance equals the sum of open-item outstanding amounts for that customer and currency at the statement date. | Continuous |
| INV-13 | A receipt cannot be applied to an open item of a different customer unless the configuration explicitly allows third-party payment and the override is recorded. | Continuous |
| INV-14 | Every approval records actor, role, timestamp, policy, and decision; the same actor cannot satisfy two required steps where segregation is mandated. | Continuous |

---

## 3. Functional Requirements

Requirement blocks follow the structure: title, Priority (MoSCoW), Actors, Statement, and Acceptance
criteria. Preconditions, Trigger, Inputs, Outcome, Rules, and Interfaces appear where they add
normative content. Every calculation references a calculation rule in §4.2 and every failure path
references an error in §4.4.

### 3.1 Invoice Capture and Document Types

#### ACR-FR-001 — Capture a direct customer invoice

- **Priority:** Must
- **Actors:** ACR Specialist
- **Statement:** The module shall record a customer invoice with customer, legal entity, currency,
  document date, posting date, payment term, and one or more invoice lines, and shall derive net,
  tax, withholding, gross, and receivable amounts before the invoice can be submitted for approval.
- **Preconditions:** The customer is `Active`; the posting period is `Open`; the payment term exists.
- **Trigger:** A billing request from the business or a direct entry by an ACR Specialist.
- **Outcome:** A `CustomerInvoice` exists in status `Draft` with a document number from the ACR invoice
  sequence; no journal has been posted and no open item exists.
- **Rules:** ACR-BR-001, ACR-BR-002, ACR-CALC-003, ACR-CALC-004
- **Interfaces:** EXT-ACR-TAX-01 (optional), EXT-ACR-GNL-02
- **Acceptance criteria:**
  1. Given an active customer and an open period, when an invoice is captured with one line of
     quantity 10 at 100.00 USD and a 5% tax code, then the module records net 1,000.00 USD, tax
     50.00 USD, gross 1,050.00 USD, receivable 1,050.00 USD, and status `Draft`.
  2. Given a captured gross amount that differs from net plus tax by more than 0.01 USD, when the
     invoice is submitted, then the module rejects it with ACR-E-002 and preserves the draft.
  3. Given an invoice number that already exists for the same customer and fiscal year, when capture
     is attempted, then the module rejects it with ACR-E-001 and does not create a second invoice.

#### ACR-FR-002 — Invoice against an order and delivery reference

- **Priority:** Must
- **Actors:** ACR Specialist, Sales Representative
- **Statement:** The module shall capture an order-based invoice only with a delivery reference, and
  shall reject a billed quantity that exceeds the delivered, not previously billed quantity.
- **Preconditions:** The order and delivery are visible through `SalesOrderView` and `DeliveryView`.
- **Rules:** ACR-BR-003, ACR-BR-004
- **Interfaces:** EXT-ACR-ORD-01 (provided by order management; see §7.3), EXT-ACR-GNL-01
- **Acceptance criteria:**
  1. Given a delivery of 100 units of which 60 were already invoiced, when an invoice for 40 units is
     captured, then the invoice is accepted and records the delivery and order references.
  2. Given the same delivery, when an invoice for 45 units is captured, then the module rejects it
     with ACR-E-027 and states the 40 units still billable.
  3. Given a delivery marked `Returned`, when an invoice referencing it is captured, then the module
     rejects it with ACR-E-027.

#### ACR-FR-003 — Generate recurring invoices from a template

- **Priority:** Should
- **Actors:** ACR Specialist, Scheduler
- **Statement:** The module shall generate invoices from a recurring template at the configured
  frequency and interval, using the template's customer, lines, payment term, and revenue purpose,
  and shall not generate more than one invoice per customer and billing period.
- **Preconditions:** The template is active and its start date has been reached.
- **Trigger:** The scheduled recurring-invoice run.
- **Rules:** ACR-BR-005, ACR-BR-006
- **Acceptance criteria:**
  1. Given a monthly template starting 2026-11-01 with one line of 2,500.00 USD, when the December
     2026 run executes, then exactly one `Draft` invoice dated 2026-12-01 for 2,500.00 USD exists.
  2. Given the December run has already generated an invoice for the template, when the run executes
     again in the same period, then no second invoice is created and the run reports the template as
     already generated.
  3. Given a run date on which the scheduler did not execute, when the next run executes, then the
     missed period is generated with its original period date and the run reports it as a late
     generation.

#### ACR-FR-004 — Milestone and installment invoicing

- **Priority:** Should
- **Actors:** ACR Specialist, Sales Representative, ACR Manager
- **Statement:** The module shall bill a milestone or installment amount that references a contract
  milestone or an installment percentage, shall not bill more than the contract value in total, and
  shall create an installment plan for the resulting receivables.
- **Preconditions:** A contract reference with milestones exists; the customer is active.
- **Rules:** ACR-BR-007, ACR-CALC-001, ACR-CALC-002
- **Acceptance criteria:**
  1. Given a contract of 100,000.00 AED billed 40% on signature, 30% on delivery, and 30% on
     acceptance, when the delivery milestone is billed, then the invoice is 30,000.00 AED and the
     cumulative billed value is 70,000.00 AED.
  2. Given the same contract, when a milestone invoice would raise cumulative billing above
     100,000.00 AED, then the module rejects it with ACR-E-030.
  3. Given a line with 10% retention, when the invoice is posted, then 90% of the line is due on the
     invoice due date and 10% becomes a separate open item due on the retention release date.

#### ACR-FR-005 — Issue a credit note

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager (approval where configured)
- **Statement:** The module shall issue a credit note with a reason code that reduces the referenced
  invoice's open balance or, when no invoice is referenced, creates an on-account credit for the
  customer, and shall post the reversal of revenue and output tax.
- **Preconditions:** The referenced invoice is `Posted`, `PartiallySettled`, or `Disputed`.
- **Rules:** ACR-BR-008, ACR-BR-009
- **Acceptance criteria:**
  1. Given a posted invoice of 5,250.00 USD with 2,500.00 USD outstanding, when a credit note of
     1,000.00 USD net plus 50.00 USD tax is issued against it, then the invoice outstanding becomes
     1,450.00 USD and the credit note posts a debit to revenue of 1,000.00 USD and to output tax of
     50.00 USD.
  2. Given the same invoice, when a credit note of 3,000.00 USD is issued against it, then the module
     rejects it with ACR-E-014 because it exceeds the 2,500.00 USD outstanding.
  3. Given a credit note with no invoice reference, when posted, then it creates an on-account credit
     available for application and does not change any invoice's outstanding amount.

#### ACR-FR-006 — Issue a debit note

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall issue a debit note that increases a customer's receivable for a
  price adjustment, recharge, penalty, or tax correction, with a reason code, a revenue or charge
  account purpose, and its own due date.
- **Rules:** ACR-BR-010
- **Acceptance criteria:**
  1. Given a delivered shipment with an under-billed freight charge of 300.00 USD plus 15.00 USD tax,
     when a debit note is issued, then a receivable of 315.00 USD is created with the stated due date
     and the debit note posts to the configured freight-recharge purpose.
  2. Given a debit note without a reason code, when submitted, then the module rejects it with
     ACR-E-032.
  3. Given a debit note whose posting period is `Closed`, when posted, then the module rejects it with
     ACR-E-003 and no receivable is created.

### 3.2 Revenue Determination, Deferred Revenue, and Intercompany Billing

#### ACR-FR-007 — Determine the revenue account for each line

- **Priority:** Must
- **Actors:** ACR Specialist, Tax Accountant
- **Statement:** The module shall resolve each invoice line's revenue account from the configured
  mapping for its revenue purpose, item category, and legal entity, and shall reject posting when no
  active mapping exists.
- **Rules:** ACR-BR-011
- **Interfaces:** EXT-ACR-GNL-01
- **Acceptance criteria:**
  1. Given a line with revenue purpose `SERVICE_REVENUE` mapped to account 410200 for the legal
     entity, when the invoice posts, then the revenue line carries purpose `AR_REVENUE` and account
     410200.
  2. Given a line with revenue purpose `CONSULTING` that has no active mapping, when posting is
     attempted, then the module rejects it with ACR-E-031 and the invoice stays `Approved`.
  3. Given a mapping that is effective from 2027-01-01, when an invoice is posted on 2026-12-15, then
     the mapping in force on the posting date is used and the applied purpose is recorded on the line.

#### ACR-FR-008 — Create a deferred revenue schedule

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall create a straight-line deferred revenue schedule for any line
  marked with a service period and a deferred month count, posting the deferred portion to deferred
  revenue at invoice posting and releasing it in equal monthly amounts over the schedule.
- **Rules:** ACR-BR-013, ACR-CALC-005
- **Acceptance criteria:**
  1. Given a line of 12,000.00 USD for a 12-month service starting 2027-01-01, when the invoice posts
     on 2026-12-20, then 12,000.00 USD is credited to deferred revenue and the schedule releases
     1,000.00 USD per month from January 2027.
  2. Given a deferred amount of 10,000.00 USD over three months, when the schedule is created, then
     the monthly releases are 3,333.33 USD, 3,333.33 USD, and 3,333.34 USD, and the sum equals
     10,000.00 USD.
  3. Given a line with a service period ending before it starts, when the invoice is submitted, then
     the module rejects it with ACR-E-033.

#### ACR-FR-009 — Release deferred revenue on schedule

- **Priority:** Should
- **Actors:** Scheduler, ACR Specialist
- **Statement:** The module shall release deferred revenue once per schedule period on the scheduled
  release date, shall not release the same period twice, and shall post the release against the
  invoice's original revenue dimensions.
- **Rules:** ACR-BR-013, ACR-CALC-005
- **Acceptance criteria:**
  1. Given an active schedule with a release due 2027-01-31, when the January release run executes,
     then a journal debits deferred revenue 1,000.00 USD and credits revenue 1,000.00 USD.
  2. Given the January release already posted, when the run is repeated, then no second journal is
     produced and the schedule's released amount is unchanged.
  3. Given a schedule whose invoice was fully credited before release, when the release run executes,
     then the remaining deferred amount is released in one entry and the schedule is `Completed`.

#### ACR-FR-010 — Bill an intercompany receivable

- **Priority:** Should
- **Actors:** ACR Specialist, Tax Accountant
- **Statement:** The module shall bill an intercompany receivable with the counterparty legal entity,
  an intercompany agreement reference, and a settlement due date, and shall mark the resulting open
  item for intercompany reconciliation without posting to the counterparty's books.
- **Rules:** ACR-BR-014
- **Acceptance criteria:**
  1. Given legal entity A billing legal entity B 50,000.00 USD under agreement IC-2026-07, when the
     invoice posts, then the open item carries the counterparty legal entity and agreement reference
     and the journal debits `AR_TRADE` with the intercompany dimension.
  2. Given an intercompany invoice without a counterparty legal entity, when submitted, then the
     module rejects it with ACR-E-034.
  3. Given an intercompany invoice whose settlement due date precedes the invoice date, when
     submitted, then the module rejects it with ACR-E-034.

### 3.3 Output Tax and Customer Withholding

#### ACR-FR-011 — Determine output tax

- **Priority:** Must
- **Actors:** ACR Specialist, Tax Accountant
- **Statement:** The module shall determine output tax per invoice line from the effective tax code,
  or from the external tax service when enabled, shall round tax per tax line, and shall record the
  determination source and applied rate on the invoice.
- **Rules:** ACR-BR-015, ACR-CALC-003
- **Interfaces:** EXT-ACR-TAX-01 (optional)
- **Acceptance criteria:**
  1. Given three lines of 1,234.56 USD each taxed at 5% per tax line, when the invoice is captured,
     then each line's tax is 61.73 USD and total tax is 185.19 USD.
  2. Given a tax code with an effective-from date after the invoice's posting date, when the invoice
     is captured, then the module rejects it with ACR-E-006.
  3. Given the external tax service returns 500.00 USD tax for a taxable base of 10,000.00 USD at 5%,
     when the result differs from the locally calculated amount, then the service result is used and
     the difference is recorded as a determination note on the tax line.

#### ACR-FR-012 — Apply customer withholding tax

- **Priority:** Must
- **Actors:** ACR Specialist, Tax Accountant
- **Statement:** The module shall calculate customer withholding on the configured basis, reduce the
  amount the customer is expected to remit by the withheld amount, and record the withheld amount as
  a receivable from the customer or the tax authority according to the withholding code.
- **Rules:** ACR-BR-016, ACR-CALC-004
- **Acceptance criteria:**
  1. Given a net amount of 10,000.00 EUR and a 2% withholding code on net, when the invoice is
     captured, then withholding is 200.00 EUR, the receivable from the customer is gross minus
     200.00 EUR, and the withholding line is posted to `AR_WITHHOLDING_RECEIVABLE`.
  2. Given a withholding code with `certificate_required = true`, when the invoice is posted without
     a certificate reference, then the module posts the invoice and flags the withholding line as
     awaiting certificate, and reports it in ACR-RPT-013.
  3. Given a customer flagged as withholding-exempt for the jurisdiction, when the invoice is captured,
     then no withholding line is created and the exemption reason is recorded.

#### ACR-FR-013 — Correct output tax on a posted invoice

- **Priority:** Should
- **Actors:** Tax Accountant, ACR Manager
- **Statement:** The module shall correct tax on a posted invoice only by issuing a credit note or
  debit note that references the invoice and carries a `TAX_CORRECTION` reason, and shall never edit
  the posted tax lines.
- **Rules:** ACR-BR-017
- **Acceptance criteria:**
  1. Given a posted invoice with tax overstated by 45.00 USD, when a tax-correction credit note is
     issued, then the credit note posts a debit to output tax of 45.00 USD and reduces the invoice
     open balance by 45.00 USD.
  2. Given a posted invoice, when an actor attempts to change a tax line directly, then the module
     refuses the change and reports ACR-E-035.
  3. Given a correction that would make cumulative tax credit exceed cumulative tax charged on the
     invoice, when submitted, then the module rejects it with ACR-E-014.

### 3.4 Credit Management

#### ACR-FR-014 — Maintain a customer credit profile

- **Priority:** Must
- **Actors:** Credit Controller
- **Statement:** The module shall maintain one credit profile per customer and legal entity with a
  credit limit and its currency, a risk category, a review frequency, security and insurance
  references, and a status of `Active`, `Restricted`, or `Blocked`.
- **Rules:** ACR-BR-018, ACR-BR-019
- **Acceptance criteria:**
  1. Given a customer with no credit profile, when a profile is created with a limit of 250,000.00 USD
     and risk category B, then the profile is `Active` and the next review date is 12 months after
     creation.
  2. Given an existing profile, when a second profile is created for the same customer and legal
     entity, then the module rejects it with ACR-E-036.
  3. Given a profile with `limit_expiry_date` in the past, when a new invoice is approved, then the
     credit check treats the limit as zero and raises a hold.

#### ACR-FR-015 — Calculate credit exposure

- **Priority:** Must
- **Actors:** Credit Controller, Scheduler
- **Statement:** The module shall calculate credit exposure for a customer as open receivables plus
  committed unbilled orders, less unapplied cash and available customer deposits, in the profile's
  limit currency, and shall record the components and the snapshot time of the calculation.
- **Rules:** ACR-BR-020, ACR-CALC-006
- **Acceptance criteria:**
  1. Given open receivables of 180,400.00 USD, open orders of 45,000.00 USD, unapplied cash of
     12,500.00 USD, and available deposits of 5,000.00 USD, when exposure is calculated, then it is
     207,900.00 USD and available credit is 42,100.00 USD against a 250,000.00 USD limit.
  2. Given that `SalesOrderView` is unavailable, when exposure is calculated, then the module reports
     exposure as 162,900.00 USD, marks the figure as excluding open orders, and does not use it to
     release a credit hold.
  3. Given a credit group with three customers, when exposure is calculated for the hold decision,
     then the group's combined exposure is used and each customer's contribution is retained.

#### ACR-FR-016 — Apply a credit check and hold at invoice approval

- **Priority:** Must
- **Actors:** ACR Specialist, Credit Controller
- **Statement:** The module shall evaluate credit exposure plus the new invoice amount against the
  customer's approved limit at invoice approval, shall hold the invoice when exposure would exceed
  the limit, and shall release the hold only through an approved release or an override.
- **Rules:** ACR-BR-021, ACR-BR-022, ACR-ALG-002
- **Acceptance criteria:**
  1. Given available credit of 42,100.00 USD, when an invoice of 50,000.00 USD is approved, then the
     invoice is held with ACR-E-004, its credit decision is `Held`, and no journal is posted.
  2. Given the same customer, when a 7,900.00 USD override within the 5% controller tolerance is
     approved by the Credit Controller with a 30-day expiry, then the invoice is released, the
     decision is `Overridden`, and the override is recorded.
  3. Given a held invoice, when the customer pays 60,000.00 USD that is applied before the release,
     then the hold can be released because exposure now permits it, and the release records the
     recalculated exposure.

#### ACR-FR-017 — Perform a periodic credit review

- **Priority:** Should
- **Actors:** Credit Controller, ACR Manager
- **Statement:** The module shall schedule and record a credit review for each profile at its review
  frequency or when triggered by a limit request, an exception, a bureau alert, or an insurance
  change, and shall record the exposure evidence, the decision, and the approver.
- **Rules:** ACR-BR-023
- **Acceptance criteria:**
  1. Given a profile with a review due 2026-12-15, when a review is completed on that date with no
     limit change, then the decision `Unchanged` is recorded and the next review date advances by the
     review frequency.
  2. Given a review that proposes increasing the limit from 250,000.00 USD to 400,000.00 USD, when it
     is submitted without ACR Manager approval, then the module rejects it with ACR-E-016.
  3. Given an overdue review, when a new invoice is approved for that customer, then the invoice is
     held and the reason states that the credit review is overdue.

#### ACR-FR-018 — Record credit insurance and security

- **Priority:** Could
- **Actors:** Credit Controller, Treasurer
- **Statement:** The module shall record credit insurance cover and security instruments against a
  credit profile, shall cap the covered exposure at the insured percentage, and shall flag a profile
  whose cover has expired.
- **Rules:** ACR-BR-024
- **Acceptance criteria:**
  1. Given insurance covering 75% of 200,000.00 USD, when exposure is 180,000.00 USD, then covered
     exposure is 135,000.00 USD and uninsured exposure is 45,000.00 USD.
  2. Given a policy that expired on 2026-11-30, when exposure is reported on 2026-12-31, then the
     profile is flagged as uninsured from the expiry date and the exposure report shows the gap.
  3. Given a bank guarantee of 50,000.00 USD recorded as security, when the credit check runs, then
     the guaranteed amount is added to available credit but is not treated as cash.

#### ACR-FR-019 — Override a credit limit

- **Priority:** Must
- **Actors:** Credit Controller, ACR Manager
- **Statement:** The module shall allow a credit limit to be exceeded only through a recorded
  override that states the amount, the actor and role, the reason, and the expiry date, and shall
  require ACR Manager approval above the configured controller tolerance.
- **Rules:** ACR-BR-025, ACR-BR-026
- **Acceptance criteria:**
  1. Given a limit of 250,000.00 USD and exposure of 257,900.00 USD, when the Credit Controller
     records an override of 7,900.00 USD within the 5% tolerance, then the override is accepted with
     a 30-day expiry and the invoice is released.
  2. Given the same case, when the required override is 20,000.00 USD, then the module rejects the
     controller's override with ACR-E-016 and requires ACR Manager approval.
  3. Given an expired override, when a new invoice is approved, then the expired override is not
     considered and the invoice is held.

### 3.5 Receipts

#### ACR-FR-020 — Record a customer receipt

- **Priority:** Must
- **Actors:** ACR Specialist
- **Statement:** The module shall record a receipt with customer, method, amount, currency, receipt
  date, value date, and bank or cash account, shall post it to unapplied cash on posting, and shall
  make it available for application only after it is posted.
- **Preconditions:** The bank or cash account is `Active` and accepts the receipt currency.
- **Rules:** ACR-BR-027, ACR-BR-028
- **Interfaces:** EXT-ACR-CSB-01 (optional)
- **Acceptance criteria:**
  1. Given an active USD bank account, when a 5,500.00 USD transfer is recorded on 2026-12-05, then a
     `Posted` receipt exists with unapplied amount 5,500.00 USD and a journal debits the bank purpose
     and credits `AR_UNAPPLIED_CASH`.
  2. Given a USD receipt against an account that only accepts AED, when the receipt is posted, then
     the module rejects it with ACR-E-037.
  3. Given a receipt with a value date before the receipt date, when posted, then the value date is
     used as the exchange date and the receipt records both dates.

#### ACR-FR-021 — Capture a remittance advice as a receipt batch

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall capture a remittance advice or lockbox file as a batch of receipts,
  shall validate each line against the batch control total, and shall create receipts only for lines
  that pass validation while reporting failed lines separately.
- **Rules:** ACR-BR-029, ACR-BR-030
- **Acceptance criteria:**
  1. Given a batch of three receipts totalling 30,000.00 USD against a control total of
     30,000.00 USD, when the batch is processed, then three receipts are created and the batch
     balances to zero.
  2. Given a batch whose lines total 29,950.00 USD against a control total of 30,000.00 USD, when the
     batch is processed, then the module rejects the batch with ACR-E-038 and creates no receipts.
  3. Given a batch containing one line with an invalid currency, when processed, then the valid lines
     create receipts and the invalid line is reported with ACR-E-037 without blocking the batch.

#### ACR-FR-022 — Record and resolve an unidentified receipt

- **Priority:** Must
- **Actors:** ACR Specialist
- **Statement:** The module shall record a receipt whose paying customer is unknown as
  `Unidentified`, shall prevent its application until the customer is identified, and shall record
  the identification actor and date when it is resolved.
- **Rules:** ACR-BR-031
- **Acceptance criteria:**
  1. Given a 4,000.00 USD transfer with no customer reference, when recorded, then the receipt is
     `Unidentified` and cannot be applied; attempting to apply it returns ACR-E-013.
  2. Given an unidentified receipt, when the customer is identified from the bank narrative, then the
     receipt becomes `Posted`, is available for application, and retains the identification evidence.
  3. Given an unidentified receipt older than the configured aging threshold, when the unapplied cash
     report runs, then the receipt appears in the unidentified section with its age in days.

#### ACR-FR-023 — Reverse a receipt

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager (approval where configured)
- **Statement:** The module shall reverse a posted receipt by posting a reversing journal, reversing
  its active applications, reinstating the affected open items, and retaining the original receipt
  and reversal link for audit.
- **Rules:** ACR-BR-032, ACR-BR-033
- **Acceptance criteria:**
  1. Given a 5,500.00 USD receipt of which 5,000.00 USD is applied, when the receipt is reversed for
     reason `NSF`, then the open item outstanding increases by 5,000.00 USD, the application status
     becomes `Reversed`, and a reversing journal is posted.
  2. Given the same receipt, when reversal is attempted after 500.00 USD has already been refunded,
     then the module rejects it with ACR-E-039 because the refunded value cannot be reversed.
  3. Given an already reversed receipt, when reversal is attempted again, then the module rejects it
     with ACR-E-011 and no second journal is posted.

### 3.6 Cash Application

#### ACR-FR-024 — Match receipts automatically

- **Priority:** Must
- **Actors:** Scheduler, ACR Specialist
- **Statement:** The module shall evaluate each posted receipt against the customer's open items using
  invoice reference, amount, and date evidence, shall apply it automatically when the match score
  reaches the configured threshold, and shall place every below-threshold receipt in an exception
  queue with a suggested match.
- **Preconditions:** The receipt is `Posted` with an identified customer.
- **Rules:** ACR-BR-034, ACR-BR-035, ACR-ALG-003
- **Acceptance criteria:**
  1. Given a 30,000.00 USD receipt whose remittance references INV-1001 for 12,000.00 USD and
     INV-1003 for 18,000.00 USD, when auto-matching runs, then both invoices are applied in full, the
     receipt is `Applied`, and unapplied amount is 0.00 USD.
  2. Given a 5,000.00 USD receipt referencing INV-1005 with 4,980.00 USD outstanding, when
     auto-matching runs, then 4,980.00 USD is applied, 20.00 USD remains unapplied, and the receipt is
     `PartiallyApplied`.
  3. Given a 10,000.00 USD receipt with no invoice reference and two open items of 6,000.00 USD and
     4,000.00 USD, when auto-matching runs, then no application is created and the receipt is
     presented in the exception queue with a suggested oldest-first match.

#### ACR-FR-025 — Apply a receipt manually

- **Priority:** Must
- **Actors:** ACR Specialist
- **Statement:** The module shall allow an ACR Specialist to apply a posted receipt to one or more open
  items of the same customer and currency, shall reject an application that exceeds either the
  receipt's unapplied amount or the item's outstanding amount, and shall record the actor and date.
- **Rules:** ACR-BR-036, ACR-BR-037
- **Acceptance criteria:**
  1. Given a receipt with 5,000.00 USD unapplied and an open item with 8,000.00 USD outstanding, when
     3,000.00 USD is applied, then the item's outstanding becomes 5,000.00 USD and the receipt's
     unapplied amount becomes 2,000.00 USD.
  2. Given the same receipt, when 6,000.00 USD is applied, then the module rejects it with ACR-E-009
     and changes nothing.
  3. Given applications to three open items in one action, when the application is committed, then all
     three applications share the same application date and one journal is emitted for the total.

#### ACR-FR-026 — Handle partial application and unapplied cash

- **Priority:** Must
- **Actors:** ACR Specialist, Credit Controller
- **Statement:** The module shall keep any receipt value not applied as unapplied cash against the
  customer, shall age it from the value date, and shall report it separately from receivables until it
  is applied, refunded, or written back.
- **Rules:** ACR-BR-038, ACR-CALC-007
- **Acceptance criteria:**
  1. Given a 5,500.00 USD receipt applied to 5,000.00 USD of invoices, when the application is posted,
     then 500.00 USD is unapplied cash and the exposure calculation subtracts it.
  2. Given unapplied cash older than the configured 30-day threshold, when the unapplied cash report
     runs, then the amount appears in the over-30-days column and is flagged for the Credit
     Controller.
  3. Given an attempt to post unapplied cash to revenue directly, when the action is requested, then
     the module refuses it because no revenue posting path exists for unapplied cash.

#### ACR-FR-027 — Record a short payment and its deduction

- **Priority:** Must
- **Actors:** ACR Specialist, Collections Analyst
- **Statement:** The module shall record a short payment against the referenced invoice, shall
  distinguish the shortfall as a deduction with a reason code, an unapplied remainder, or a partial
  payment, and shall route the deduction to a dispute or a resolution path without leaving the
  invoice silently understated.
- **Rules:** ACR-BR-039, ACR-BR-040, ACR-ALG-005
- **Acceptance criteria:**
  1. Given an invoice of 10,000.00 USD and a 9,700.00 USD receipt citing a 300.00 USD damage
     deduction, when the deduction is recorded, then the invoice is fully settled, a deduction of
     300.00 USD is routed to a dispute with reason `DAMAGE`, and the receipt is `Applied`.
  2. Given a 9,700.00 USD receipt with no deduction reason, when recorded against a 10,000.00 USD
     invoice, then the invoice remains open with 300.00 USD outstanding and the shortfall is flagged
     as an unexplained short pay.
  3. Given a deduction that is approved as a credit note, when the credit note posts, then the dispute
     closes and the deduction is no longer reported as open.

#### ACR-FR-028 — Reapply unapplied cash

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall allow previously unapplied cash, including cash released by a
  reversed application, to be applied to any eligible open item of the same customer and currency,
  and shall preserve the full application history.
- **Rules:** ACR-BR-041
- **Acceptance criteria:**
  1. Given 500.00 USD unapplied cash and a new invoice of 2,000.00 USD, when 500.00 USD is applied,
     then the invoice outstanding becomes 1,500.00 USD and the unapplied balance becomes zero.
  2. Given an application reversed on 2026-12-10, when the released value is reapplied on 2026-12-15,
     then both the reversed and the new application are visible in the receipt history.
  3. Given unapplied cash in USD and an open item in EUR, when application is attempted, then the
     module rejects it with ACR-E-010 unless cross-currency application is configured and a rate is
     recorded.

#### ACR-FR-029 — Reverse a receipt application

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager (approval where configured)
- **Statement:** The module shall reverse a receipt application by posting the opposite journal,
  restoring the open item's outstanding amount, returning the value to the receipt's unapplied
  balance, and reversing any realized exchange difference in the same journal.
- **Rules:** ACR-BR-042, ACR-CALC-008
- **Acceptance criteria:**
  1. Given an application of 4,000.00 EUR that realized a gain of 80.00 USD, when the application is
     reversed, then the open item outstanding increases by 4,000.00 EUR, a loss of 80.00 USD is
     posted, and the receipt's unapplied amount increases by 4,000.00 EUR.
  2. Given an application whose receipt has been fully refunded, when reversal is attempted, then the
     module rejects it with ACR-E-039.
  3. Given two applications on one receipt, when one is reversed, then the other remains `Active` and
     the receipt status recalculates to `PartiallyApplied`.

### 3.7 Payment Terms, Due Dates, Installment Plans, and Discounts

#### ACR-FR-030 — Derive due dates from payment terms

- **Priority:** Must
- **Actors:** ACR Specialist, Scheduler
- **Statement:** The module shall derive each invoice's due date from the snapshotted payment term,
  applying the due-date basis, net days, cut-off day, installments, grace days, and the configured
  non-working-day adjustment, and shall record the derivation basis on the open item.
- **Rules:** ACR-BR-043, ACR-CALC-001, ACR-ALG-001
- **Acceptance criteria:**
  1. Given a document date of 2026-11-20 and a term of 30 days net from invoice date, when the due
     date is derived, then it is 2026-12-20.
  2. Given the same document date and a term of 30 days net, month-end basis with a cut-off day of 25,
     when the due date is derived, then it is 2026-12-31.
  3. Given a derived due date that falls on a non-working day when the rule is `NEXT_WORKING_DAY`,
     when the due date is stored, then it moves to the next working day and the original derived date
     is retained as evidence.

#### ACR-FR-031 — Create and reschedule an installment plan

- **Priority:** Should
- **Actors:** ACR Specialist, ACR Manager (reschedule approval)
- **Statement:** The module shall create an installment plan from a payment term or from an approved
  reschedule, shall generate one open item per installment, and shall not alter a plan once any
  installment is settled except through a new approved reschedule that reverses and recreates the
  remaining installments.
- **Rules:** ACR-BR-044, ACR-CALC-002
- **Acceptance criteria:**
  1. Given an invoice of 100,000.00 AED with a 40/30/30 percent installment term, when it is posted,
     then three open items of 40,000.00, 30,000.00, and 30,000.00 AED are created with the plan's due
     dates.
  2. Given an approved reschedule of the remaining 60,000.00 AED into four equal quarterly
     installments, when the reschedule is applied, then the two remaining open items are closed as
     rescheduled and four new items of 15,000.00 AED each are created.
  3. Given a plan whose installments do not sum to the receivable amount, when it is created, then the
     module rejects it with ACR-E-028.

#### ACR-FR-032 — Apply an early-payment discount

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall grant the early-payment discount stated in the snapshotted payment
  term when payment is received within the discount window, shall post the discount to
  `AR_DISCOUNT_ALLOWED`, and shall not grant it after the window closes without an approved override.
- **Rules:** ACR-BR-045, ACR-CALC-009
- **Acceptance criteria:**
  1. Given an invoice of 50,000.00 USD with terms 2/10 net 30 and a receipt on day 8 for
     49,000.00 USD, when applied, then the invoice is settled, 1,000.00 USD is posted to
     `AR_DISCOUNT_ALLOWED`, and no amount remains open.
  2. Given the same invoice, when a receipt for 49,000.00 USD arrives on day 12, then the discount is
     not granted, the invoice remains open for 1,000.00 USD, and the receipt is treated as a short
     payment.
  3. Given a discount already granted, when the receipt is reversed, then the discount is reversed in
     the same journal and the invoice is reinstated at its full amount.

### 3.8 Dunning and Collections

#### ACR-FR-033 — Maintain dunning profiles

- **Priority:** Must
- **Actors:** ACR Manager, Collections Analyst
- **Statement:** The module shall maintain dunning profiles with contiguous levels, each level's days
  overdue range, fee, grace period, notice text code, and escalation role, plus a minimum dunning
  amount, a legal-referral level, and an interest flag.
- **Rules:** ACR-BR-046
- **Acceptance criteria:**
  1. Given a profile with five levels from 1 to 90+ days overdue, when the profile is saved, then the
     levels are accepted because ranges are contiguous and start at level 1.
  2. Given a profile whose level 3 starts at day 30 and level 2 ends at day 25, when the profile is
     saved, then the module rejects it with ACR-E-040.
  3. Given a profile assigned to a customer, when that customer's invoice becomes overdue, then the
     level is derived from that profile only.

#### ACR-FR-034 — Run dunning and issue notices

- **Priority:** Must
- **Actors:** Collections Analyst, Scheduler
- **Statement:** The module shall select overdue open items for a dunning run, exclude items that are
  disputed, under a current promise, legally blocked, below the minimum amount, or in a dunning hold,
  assign each remaining item its dunning level, and issue one notice per customer and level.
- **Rules:** ACR-BR-047, ACR-BR-048, ACR-ALG-007
- **Acceptance criteria:**
  1. Given an invoice of 12,000.00 USD due 2026-11-15 and a run on 2026-12-31, when the run executes,
     then the item is 46 days overdue, is assigned level 3, and one level-3 notice is issued for the
     customer.
  2. Given the same customer has a disputed item, when the run executes, then the disputed item is
     excluded, counted in `items_blocked`, and no notice includes it.
  3. Given an item of 8.00 USD with a profile minimum of 10.00 USD, when the run executes, then the
     item is not dunned and the run reports it as below the minimum amount.

#### ACR-FR-035 — Charge dunning fees

- **Priority:** Should
- **Actors:** Collections Analyst, ACR Manager (waiver)
- **Statement:** The module shall charge the profile's fee once per level increase, post it as a
  receivable against a dunning-fee income purpose, give it its own due date, and never charge the same
  level twice for the same item.
- **Rules:** ACR-BR-049, ACR-CALC-010
- **Acceptance criteria:**
  1. Given a level-3 fee of 50.00 USD and an item reaching level 3 for the first time, when the run is
     issued, then a fee open item of 50.00 USD is created and a journal debits `AR_TRADE` and credits
     `AR_DUNNING_FEE_INCOME`.
  2. Given the item remains at level 3 at the next run, when the run is issued, then no additional fee
     is charged and the notice states the fee already charged.
  3. Given a fee waiver approved by the ACR Manager before issue, when the run is issued, then no fee
     open item is created and the waiver reference is recorded on the notice.

#### ACR-FR-036 — Record a promise to pay

- **Priority:** Should
- **Actors:** Collections Analyst
- **Statement:** The module shall record a promise to pay with the promised amount, date, items, and
  contact channel, and shall suppress dunning for the promised items until the promised date, after
  which the promise is evaluated as kept or broken.
- **Rules:** ACR-BR-050
- **Acceptance criteria:**
  1. Given a promise of 12,000.00 USD by 2027-01-10 recorded on 2026-12-20, when a dunning run
     executes on 2026-12-31, then the promised items are excluded and the promise is `Active`.
  2. Given a promised date of 2026-12-01 recorded on 2026-12-05, when the promise is saved, then the
     module rejects it with ACR-E-026.
  3. Given a receipt of 12,000.00 USD applied on 2027-01-08 to the promised items, then the promise
     becomes `Kept` and the case records the kept amount and date.

#### ACR-FR-037 — Handle a broken promise and escalate

- **Priority:** Should
- **Actors:** Collections Analyst, ACR Manager
- **Statement:** The module shall mark a promise broken when its date passes without the promised
  amount being received, shall resume dunning at the level the item would otherwise have reached, and
  shall escalate the collection case according to the configured broken-promise rule.
- **Rules:** ACR-BR-051, ACR-BR-052, ACR-ALG-007
- **Acceptance criteria:**
  1. Given a promise of 12,000.00 USD due 2027-01-10 and receipts of 5,000.00 USD by that date, when
     the promise is evaluated on 2027-01-11, then it is `Broken` and the remaining 7,000.00 USD
     resumes dunning.
  2. Given a second broken promise for the same customer within 90 days, when the promise is
     evaluated, then the case severity becomes `High` and the case moves to `Escalated`.
  3. Given a broken promise and an active dispute raised the same day, when the next run executes,
     then the disputed item is excluded despite the broken promise.

#### ACR-FR-038 — Manage a collection case and legal referral

- **Priority:** Should
- **Actors:** Collections Analyst, ACR Manager
- **Statement:** The module shall open and maintain a collection case with severity, owner role, call
  notes, promises, and escalation, and shall refer a case to legal only with ACR Manager approval and
  only when the exposure exceeds the configured legal threshold.
- **Rules:** ACR-BR-053, ACR-BR-054
- **Acceptance criteria:**
  1. Given an exposure of 95,000.00 USD and a legal threshold of 50,000.00 USD, when the ACR Manager
     approves referral, then the case becomes `Legal`, the referral details are recorded, and dunning
     stops for the included items.
  2. Given an exposure of 20,000.00 USD, when legal referral is requested, then the module rejects it
     with ACR-E-041 because the threshold is not met.
  3. Given a case in `Legal`, when a recovery receipt is applied, then the case can be closed with
     closure reason `LEGAL_RECOVERY` and the recovered amount is recorded.

### 3.9 Disputes and Deductions

#### ACR-FR-039 — Raise and evaluate a dispute

- **Priority:** Must
- **Actors:** ACR Specialist, Collections Analyst, Sales Representative
- **Statement:** The module shall record a dispute against an open item with a disputed amount, reason
  code, and evidence reference, shall freeze dunning on the item, and shall track the dispute's age
  separately from the receivable's age.
- **Rules:** ACR-BR-055, ACR-BR-056
- **Acceptance criteria:**
  1. Given an open item of 10,000.00 USD, when a dispute of 3,000.00 USD is raised with reason
     `DAMAGE`, then the item status becomes `Disputed` and the next dunning run excludes it.
  2. Given the same item, when a dispute of 12,000.00 USD is raised, then the module rejects it with
     ACR-E-042 because it exceeds the item amount.
  3. Given a dispute open for 45 days, when the dispute aging report runs, then the amount appears in
     the 31–60 day bucket and the related receivable is reported as disputed rather than delinquent.

#### ACR-FR-040 — Resolve a dispute

- **Priority:** Must
- **Actors:** ACR Manager, ACR Specialist
- **Statement:** The module shall resolve a dispute by recording an accepted, partially accepted, or
  rejected outcome, shall create the chosen resolution document (credit note, write-off, rebill, or
  no action), and shall resume dunning on the undisputed balance.
- **Rules:** ACR-BR-057, ACR-BR-058
- **Acceptance criteria:**
  1. Given a 3,000.00 USD dispute accepted in full, when the credit note posts against the item, then
     the dispute is `Closed`, the item becomes `PartiallySettled` for the remaining 7,000.00 USD, and
     dunning resumes on that balance.
  2. Given a dispute partially accepted at 1,200.00 USD of 3,000.00 USD, when resolution is recorded,
     then a credit note for 1,200.00 USD is required and the remaining 1,800.00 USD is rejected to the
     customer with a recorded reason.
  3. Given a resolution that creates no document and records `NO_ACTION`, when the dispute closes,
     then the full item amount returns to normal aging and the next run duns it.

### 3.10 Bad Debt, Provision, Write-Off, and Recovery

#### ACR-FR-041 — Calculate the bad-debt provision

- **Priority:** Must
- **Actors:** ACR Manager, Tax Accountant, Scheduler
- **Statement:** The module shall calculate a period-end provision by applying the configured
  provision-matrix rates to open receivable balances grouped by aging bucket, shall allow a specific
  provision for named items, and shall post only the movement between the required and existing
  allowance.
- **Rules:** ACR-BR-059, ACR-CALC-011, ACR-ALG-009
- **Acceptance criteria:**
  1. Given bucket balances of 500,000.00, 200,000.00, 120,000.00, 80,000.00, 60,000.00, and
     40,000.00 USD and rates of 0.5%, 2%, 5%, 15%, 40%, and 80%, when the provision runs, then the
     required allowance is 80,500.00 USD.
  2. Given an existing allowance of 62,300.00 USD, when the same run executes, then a top-up of
     18,200.00 USD is posted, debiting `AR_BAD_DEBT_EXPENSE` and crediting the allowance purpose.
  3. Given a bucket with no configured rate, when the provision runs, then the module rejects the run
     with ACR-E-025 and posts nothing.

#### ACR-FR-042 — Write off a receivable

- **Priority:** Must
- **Actors:** Collections Analyst, ACR Manager, Tax Accountant
- **Statement:** The module shall write off approved uncollectible amounts, applying the specific
  provision first, the remaining amount to bad-debt expense, and any recoverable output tax to the tax
  purpose, and shall require approval appropriate to the amount.
- **Rules:** ACR-BR-060, ACR-BR-061, ACR-CALC-012
- **Acceptance criteria:**
  1. Given an invoice of 8,000.00 USD including 380.95 USD output tax, aged 210 days, with tax relief
     allowed after 180 days, when the write-off is posted, then 380.95 USD is debited to output tax,
     7,619.05 USD is debited to the allowance, and 8,000.00 USD is credited to `AR_TRADE`.
  2. Given a write-off of 30,000.00 USD against a threshold of 25,000.00 USD approved only by the
     Collections Analyst, when posted, then the module rejects it with ACR-E-016.
  3. Given a write-off whose amount exceeds the selected items' outstanding amounts, when submitted,
     then the module rejects it with ACR-E-015.

#### ACR-FR-043 — Record a recovery of a written-off amount

- **Priority:** Should
- **Actors:** ACR Specialist
- **Statement:** The module shall record a recovery received against a previously written-off item,
  shall post it to a bad-debt recovery income purpose, and shall not reinstate the written-off item
  unless the recovery is part of an approved reversal of the write-off.
- **Rules:** ACR-BR-062
- **Acceptance criteria:**
  1. Given an invoice written off at 8,000.00 USD, when 3,000.00 USD is received, then a journal
     debits the bank purpose and credits `AR_BAD_DEBT_RECOVERY` for 3,000.00 USD, and the written-off
     item remains `WrittenOff`.
  2. Given the same recovery, when it is later decided to reverse the entire write-off, then a
     reversing write-off journal reinstates 8,000.00 USD and the 3,000.00 USD recovery is reclassified
     against the reinstated receivable.
  3. Given a recovery in a currency different from the written-off item, when recorded, then the
     module rejects it with ACR-E-010 and requires conversion to the item currency first.

### 3.11 Late-Payment Interest

#### ACR-FR-044 — Charge late-payment interest

- **Priority:** Should
- **Actors:** ACR Manager, Collections Analyst, Scheduler
- **Statement:** The module shall calculate simple late-payment interest on overdue principal from the
  day after the due date plus any configured grace period, using the configured reference rate plus
  margin and day-count basis, shall post it as a separate receivable, and shall calculate it only on
  amounts that are overdue and not disputed.
- **Rules:** ACR-BR-063, ACR-BR-064, ACR-CALC-013, ACR-ALG-008
- **Acceptance criteria:**
  1. Given a principal of 12,000.00 USD overdue from 2026-11-16, a rate of 12.25% per year, a
     365-day basis, and no grace, when interest is calculated to 2026-12-31, then 46 days are charged
     and the amount is 185.26 USD.
  2. Given a 5-day contractual grace period, when the same calculation runs, then 41 days are charged
     and the amount is 165.12 USD.
  3. Given an item under an active dispute, when the interest run executes, then no interest is
     calculated for that item and the run reports it as excluded.

### 3.12 Customer Deposits, Refunds, and Credit Balances

#### ACR-FR-045 — Record and apply a customer deposit

- **Priority:** Should
- **Actors:** ACR Specialist, Treasurer
- **Statement:** The module shall record a customer deposit or advance as a liability before invoicing,
  shall make it available for application once its receipt is posted, and shall apply it to open items
  only up to its available amount.
- **Rules:** ACR-BR-065, ACR-BR-066
- **Acceptance criteria:**
  1. Given a 20,000.00 USD deposit received on 2026-11-10, when recorded, then a journal debits the
     bank purpose and credits `AR_DEPOSIT` for 20,000.00 USD and the deposit is `Available`.
  2. Given the same deposit and an invoice of 21,000.00 USD including tax, when 20,000.00 USD of the
     deposit is applied, then the invoice outstanding becomes 1,000.00 USD and the deposit becomes
     `FullyApplied` with zero available.
  3. Given a deposit with 5,000.00 USD available, when 6,000.00 USD is applied, then the module
     rejects it with ACR-E-022.

#### ACR-FR-046 — Refund a customer credit balance

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager, Treasurer
- **Statement:** The module shall refund a customer credit balance from unapplied cash, deposits, or
  on-account credits only after approval appropriate to the amount, shall pay only through a method
  valid for the originating source, and shall reverse the refund if the payment fails.
- **Rules:** ACR-BR-067, ACR-BR-068, ACR-ALG-010
- **Acceptance criteria:**
  1. Given unapplied cash of 3,000.00 USD and a refund threshold of 10,000.00 USD, when a refund of
     3,000.00 USD is approved, then a journal debits `AR_UNAPPLIED_CASH` and credits the bank purpose
     for 3,000.00 USD and the receipt's unapplied amount becomes zero.
  2. Given available credit of 3,000.00 USD, when a refund of 4,000.00 USD is requested, then the
     module rejects it with ACR-E-017.
  3. Given a card-originated receipt, when a refund by bank transfer is requested, then the module
     rejects it with ACR-E-043 and requires a card reversal or an approved exception.

#### ACR-FR-047 — Offset a credit balance against invoices

- **Priority:** Should
- **Actors:** ACR Specialist, Scheduler
- **Statement:** The module shall offset available on-account credits, unapplied cash, and deposits
  against a customer's open items when configured to do so automatically at invoice posting, and shall
  otherwise require manual application.
- **Rules:** ACR-BR-069, ACR-BR-070
- **Acceptance criteria:**
  1. Given an on-account credit of 1,500.00 USD and a new invoice of 2,000.00 USD with automatic
     offset enabled, when the invoice posts, then 1,500.00 USD is applied, the invoice outstanding is
     500.00 USD, and the credit balance is zero.
  2. Given the same facts with automatic offset disabled, when the invoice posts, then the invoice
     outstanding is 2,000.00 USD and the credit remains available.
  3. Given a credit balance in EUR and an invoice in USD, when automatic offset runs, then no offset
     occurs and the invoice is listed in the cross-currency offset report.

### 3.13 Post-Dated Cheque Receipts

#### ACR-FR-048 — Register a received post-dated cheque

- **Priority:** Should
- **Actors:** ACR Specialist, Collections Analyst
- **Statement:** The module shall request registration of a received post-dated cheque with the cheque
  register, shall record the instrument details and the application basis, and shall recognize the
  receivable according to that basis: at clearance (`AT_CLEARANCE`), at deposit (`AT_DEPOSIT`), or at
  registration (`AT_RECEIPT`).
- **Rules:** ACR-BR-071, ACR-BR-072
- **Interfaces:** EXT-ACR-PDC-01 (optional)
- **Acceptance criteria:**
  1. Given a customer cheque of 15,000.00 USD dated 2027-01-15 and an `AT_CLEARANCE` basis, when the
     registration is accepted, then a `PDCRequest` is `Registered`, no receipt exists, and the invoice
     remains open but is excluded from dunning until maturity.
  2. Given the same cheque, when the register reports `Cleared` on 2027-01-16, then a receipt for
     15,000.00 USD is created, applied to the invoice, and the invoice is settled.
  3. Given the same cheque number already registered for the customer, when registration is
     requested, then the module rejects it with ACR-E-044.

#### ACR-FR-049 — Reinstate a receivable after a bounced cheque

- **Priority:** Should
- **Actors:** ACR Specialist, Collections Analyst
- **Statement:** The module shall reinstate the receivable when a registered cheque bounces, shall
  reverse any application made on the strength of that cheque, shall resume dunning with a bounce
  reason, and shall record the replacement instrument when one is provided.
- **Rules:** ACR-BR-073, ACR-BR-074
- **Acceptance criteria:**
  1. Given a cleared cheque of 15,000.00 USD and a bounce reported for the same cheque, when the
     bounce is processed, then the receipt and its applications are reversed, the invoice outstanding
     returns to 15,000.00 USD, and the case notes record the bounce.
  2. Given a cleared cheque under an `AT_RECEIPT` basis, when the bounce is processed, then a journal
     debits `AR_TRADE` and credits `PDC_DISHONOURED` for 15,000.00 USD and dunning resumes.
  3. Given a bounced cheque replaced by a new cheque of 14,000.00 USD with 1,000.00 USD paid in cash,
     when the replacement is registered, then the original request becomes `Replaced`, the invoice
     outstanding becomes 14,000.00 USD, and the new request is `Registered`.

### 3.14 Netting with Supplier Balances

#### ACR-FR-050 — Net a receivable against a supplier balance

- **Priority:** Could
- **Actors:** ACR Manager, Treasurer
- **Statement:** The module shall propose a netting of a customer receivable against a supplier payable
  for the same business partner and legal entity, shall require confirmation of the payable from the
  payables domain, and shall post only its own side of the settlement to a clearing purpose that must
  net to zero with the payables side. Netting is performed in the receivable's currency; a
  cross-currency netting is treated as two settlements with their own exchange conversion and is not
  a single netting.
- **Rules:** ACR-BR-075, ACR-BR-076
- **Interfaces:** EXT-ACR-ACP-01 (optional)
- **Acceptance criteria:**
  1. Given a receivable of 30,000.00 USD and a confirmed payable of 18,000.00 USD for the same
     partner, when the netting is executed, then 18,000.00 USD of the receivable is settled, a journal
     debits `AR_NETTING_CLEARING` and credits `AR_TRADE` for 18,000.00 USD, and 12,000.00 USD remains
     to be collected.
  2. Given the same partner with no confirmed payable, when netting is requested, then the module
     rejects it with ACR-E-045 and leaves the receivable unchanged.
  3. Given a netting executed on 2026-12-20, when the clearing purpose is reviewed at close, then the
     ACR and ACP sides balance to zero and any residual is reported as a reconciliation break.

### 3.15 Multi-Currency and Realized Exchange Differences

#### ACR-FR-051 — Select and snapshot the exchange rate

- **Priority:** Must
- **Actors:** ACR Specialist, Scheduler
- **Statement:** The module shall convert each document to the ledger functional currency using the
  configured rate type and the rate effective on the posting date, or on the value date for receipts,
  and shall snapshot the rate and functional amount on the document and on each open item.
- **Rules:** ACR-BR-077, ACR-CALC-014
- **Interfaces:** EXT-ACR-MCR-01 (optional)
- **Acceptance criteria:**
  1. Given an invoice of 10,000.00 EUR on 2026-11-01 with a rate of 1.0800 EUR to USD, when posted,
     then the functional amount is 10,800.00 USD and the rate 1.0800 is stored on the invoice and its
     open item.
  2. Given no published rate for the posting date and manual rates disabled, when posting is
     attempted, then the module rejects it with ACR-E-007.
  3. Given a manual rate entered with the configured authority, when posted, then the rate is stored
     with its source recorded as `MANUAL_OVERRIDE` and is visible in the realized FX report.

#### ACR-FR-052 — Recognize realized exchange differences on application

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager
- **Statement:** The module shall recognize a realized exchange gain or loss on every receipt
  application in a foreign currency, computed as the functional value of the cash consumed less the
  functional amount of the receivable relieved at the item's initial rate, including on partial
  application.
- **Rules:** ACR-BR-078, ACR-CALC-015, ACR-ALG-004
- **Acceptance criteria:**
  1. Given an invoice of 10,000.00 EUR at 1.0800 EUR to USD and a 4,000.00 EUR receipt at 1.1000, when
     4,000.00 EUR is applied, then a realized gain of 80.00 USD is posted and 6,000.00 EUR remains
     outstanding.
  2. Given the remaining 6,000.00 EUR settled at 1.0600, when applied, then a realized loss of
     120.00 USD is posted and the item is settled.
  3. Given the two applications, when the realized FX report runs for the item, then the net result is
     a loss of 40.00 USD and total functional cash of 10,760.00 USD against 10,800.00 USD recognized.

### 3.16 Aging, Statements, and Period Close

#### ACR-FR-053 — Produce an aging of receivables

- **Priority:** Must
- **Actors:** ACR Specialist, ACR Manager, Scheduler
- **Statement:** The module shall age every open item from its due date into the configured buckets,
  shall report disputed items and credit balances separately, and shall reconcile the aging total to
  the open-item total for the same selection.
- **Rules:** ACR-BR-079, ACR-CALC-016, ACR-ALG-006
- **Acceptance criteria:**
  1. Given open items of 10,000.00 USD due 2027-01-10, 5,000.00 due 2026-12-20, 7,000.00 due
     2026-11-15, and 3,000.00 due 2026-09-30, when aged at 2026-12-31, then the buckets hold 10,000.00
     current, 5,000.00 in 1–30, 7,000.00 in 31–60, and 3,000.00 in 91–180 days.
  2. Given the same selection includes a 2,000.00 USD disputed item, when the report runs, then the
     item is shown in the disputed section and excluded from the delinquency buckets.
  3. Given a customer with a 1,500.00 USD credit balance, when the report runs, then the credit
     balance is shown separately and is not netted against another customer's receivable.

#### ACR-FR-054 — Issue a customer statement

- **Priority:** Should
- **Actors:** ACR Specialist, Scheduler
- **Statement:** The module shall generate a statement per customer and currency for a period showing
  opening balance, invoices, credit notes, receipts applied, interest and fees, write-offs, and closing
  balance, and shall retain the statement and any customer confirmation as reconciliation evidence.
- **Rules:** ACR-BR-080, ACR-CALC-017
- **Acceptance criteria:**
  1. Given an opening balance of 250,000.00 USD, invoices of 120,000.00, credit notes of 8,000.00,
     receipts applied of 95,000.00, interest of 1,200.00, and write-offs of 4,000.00, when the
     statement is generated, then the closing balance is 264,200.00 USD.
  2. Given a customer statement issued on 2026-12-31, when the customer confirms a different balance,
     then the statement records the confirmed balance, the difference, and the difference reason.
  3. Given a statement period in which no movement occurred, when the run executes, then the
     statement is still generated with identical opening and closing balances.

#### ACR-FR-055 — Close the receivables subledger

- **Priority:** Must
- **Actors:** ACR Manager, Auditor
- **Statement:** The module shall close the receivables subledger for a period by cutting off invoice
  and receipt capture, completing all applications and dunning for the period, reconciling open-item
  totals to the ledger control accounts, and recording a signed-off close result.
- **Rules:** ACR-BR-081, ACR-BR-082
- **Interfaces:** EXT-ACR-GNL-02
- **Acceptance criteria:**
  1. Given open-item totals of 1,250,000.00 USD by control purpose that equal the ledger balances,
     when the close is signed off, then the close result records zero difference and the sign-off
     actor and time.
  2. Given a difference of 0.03 USD attributable to documented rounding, when the close runs, then the
     difference is accepted only if it is within the configured rounding tolerance and is disclosed.
  3. Given unposted journals remaining in the ACR posting queue, when close is attempted, then the
     module blocks the close with ACR-E-046 until the queue is cleared or cancelled with authority.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are grouped by capability. `Timing` states when the rule is enforced. `Error` names the business
error raised on violation; `—` means the rule changes behavior without raising an error.

#### 4.1.1 Invoicing and Document Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-001 | A customer invoice requires customer, legal entity, ledger, currency, document date, posting date, payment term, and at least one line with a revenue purpose. | All invoices | Submit | ACR-E-047 |
| ACR-BR-002 | Gross amount must equal net plus tax within the configured document tolerance of 0.01 in the document currency. | All invoices | Submit and post | ACR-E-002 |
| ACR-BR-003 | An order-based invoice requires an existing delivery reference; a delivery marked `Returned` or `Cancelled` cannot be invoiced. | ORDER_BASED invoices | Capture | ACR-E-027 |
| ACR-BR-004 | Billed quantity per delivery may not exceed delivered quantity less quantity already invoiced for that delivery. | ORDER_BASED invoices | Capture and post | ACR-E-027 |
| ACR-BR-005 | A recurring template generates at most one invoice per customer, template, and billing period; a repeat run reports the period as already generated. | Recurring invoices | Generation | — |
| ACR-BR-006 | A recurring invoice uses the template's current customer, line, term, and revenue data at generation time and snapshots them; later template changes do not alter generated invoices. | Recurring invoices | Generation | — |
| ACR-BR-007 | Cumulative billed value for a contract may not exceed the contract value; retention amounts are part of the contract value and are billed within it. | Milestone and installment invoices | Capture and post | ACR-E-030 |
| ACR-BR-008 | An invoice-referenced credit note may not exceed the referenced invoice line's cumulative open balance; an on-account credit note has no such limit but requires a reason code. | Credit notes | Submit and post | ACR-E-014 |
| ACR-BR-009 | Every credit note requires a reason code from the configured reason list. | Credit notes | Submit | ACR-E-032 |
| ACR-BR-010 | Every debit note requires a reason code, a revenue or charge account purpose, and a due date not earlier than its document date. | Debit notes | Submit | ACR-E-032 |
| ACR-BR-011 | Each invoice line's revenue purpose must resolve to an active ledger account mapping for the legal entity and posting date. | All invoices | Post | ACR-E-031 |
| ACR-BR-012 | Document numbers are unique per legal entity, document type, and fiscal year; they are never reused, including after cancellation. | All documents | Number assignment | ACR-E-001 |

#### 4.1.2 Revenue, Deferred Revenue, and Tax Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-013 | A deferred revenue schedule is created only when a line has both a service period and a deferred month count greater than zero; release is straight-line by month with the residual in the final period. | Invoices with deferred lines | Post and release run | ACR-E-033 |
| ACR-BR-014 | An intercompany invoice requires a counterparty legal entity and an agreement reference, and its settlement due date may not precede its document date. | INTERCOMPANY invoices | Submit | ACR-E-034 |
| ACR-BR-015 | Output tax is determined per line from the tax code effective on the posting date, or from the external tax service when enabled; tax is rounded per tax line. | All invoices and credit notes | Capture and post | ACR-E-006 |
| ACR-BR-016 | Customer withholding is calculated on the code's basis, reduces the amount expected from the customer, and is recorded as recoverable from the authority when a certificate is obtainable. | Invoices with withholding | Capture | — |
| ACR-BR-017 | Posted documents and their tax lines are immutable; tax corrections are made only by a referencing credit or debit note with the `TAX_CORRECTION` reason. | Posted documents | Any change attempt | ACR-E-035 |

#### 4.1.3 Credit Management Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-018 | A customer has exactly one credit profile per legal entity; the profile defines the limit, its currency, risk category, and review frequency. | All customers | Profile creation | ACR-E-036 |
| ACR-BR-019 | A credit limit whose expiry date has passed is treated as zero for new credit decisions until renewed. | All customers | Credit check | ACR-E-004 |
| ACR-BR-020 | Exposure = open receivables + committed unbilled orders − unapplied cash − available deposits, converted to the limit currency at the rate effective on the exposure date. | All customers | Credit check and reporting | — |
| ACR-BR-021 | A new invoice is held when projected exposure (current exposure plus the invoice's receivable amount) exceeds the approved limit plus any active override. | All invoices | Approval | ACR-E-004 |
| ACR-BR-022 | A credit hold is released only by an actor holding release authority, after recalculating exposure within the limit plus override, and the release records the recalculated exposure. | Held invoices | Release | ACR-E-016 |
| ACR-BR-023 | A credit review is due at the profile's review frequency or on a qualifying trigger; an overdue review places new invoices on hold. | All customers | Review scheduling | ACR-E-004 |
| ACR-BR-024 | Credit insurance cover is capped at the insured percentage of the covered amount; cover that has expired is excluded from available cover and flagged. | Insured customers | Exposure reporting | — |
| ACR-BR-025 | A credit override records the overridden amount, actor, role, reason, and expiry date; an expired override has no effect. | Held invoices | Override | ACR-E-016 |
| ACR-BR-026 | A Credit Controller may override up to the configured tolerance of 5% of the limit for at most 30 days; any larger or longer override requires ACR Manager approval. | Held invoices | Override | ACR-E-016 |

#### 4.1.4 Receipt Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-027 | A receipt requires a method, amount, currency, receipt date, value date, and the method-specific fields: bank or cash account for `CASH` and `TRANSFER`, instrument reference for `CHEQUE`, `CARD`, and `ONLINE`. | All receipts | Post | ACR-E-047 |
| ACR-BR-028 | A posted receipt credits an unapplied-cash liability purpose and never a revenue purpose, regardless of whether the customer or invoice is known. | All receipts | Post | — |
| ACR-BR-029 | A receipt batch must balance to its declared control total before any receipt in the batch is created. | Receipt batches | Batch validation | ACR-E-038 |
| ACR-BR-030 | A batch line's currency must be accepted by the target bank or cash account, or by a multi-currency account in the functional currency. | Receipt batches | Batch validation | ACR-E-037 |
| ACR-BR-031 | An unidentified receipt has no customer, appears as unidentified in reporting, and cannot be applied until a customer is recorded. | Unidentified receipts | Application | ACR-E-013 |
| ACR-BR-032 | Reversing a receipt reverses all its active applications in the same action, returning the affected open items to their pre-application state. | All receipts | Reversal | ACR-E-039 |
| ACR-BR-033 | A receipt is treated as a possible duplicate when the same customer, instrument reference, amount, and value date already exist; the actor must confirm or cancel. | All receipts | Capture | ACR-E-012 |

#### 4.1.5 Application Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-034 | Automatic application occurs only when the match score reaches the configured threshold of 85 out of 100; below that, the receipt is queued with a suggested match. | Posted receipts | Auto-match | — |
| ACR-BR-035 | A receipt may be applied only to open items of the same customer unless third-party payment is enabled and the override is recorded. | All applications | Application | ACR-E-049 |
| ACR-BR-036 | An application may not exceed the receipt's unapplied amount or the open item's outstanding amount. | All applications | Application | ACR-E-009 |
| ACR-BR-037 | An application's currency must equal the open item's currency unless cross-currency application is configured; the applied amount is then stated in the item currency with the cash amount in the receipt currency. | All applications | Application | ACR-E-010 |
| ACR-BR-038 | Unapplied cash is aged from the receipt's value date and is never netted against revenue or receivables for reporting. | All receipts | Reporting | — |
| ACR-BR-039 | A short payment must be given a disposition: partial payment, deduction with a reason, dispute, or write-off recommendation; an undisposed short payment is reported daily. | Short-paid receipts | Application | — |
| ACR-BR-040 | A deduction requires a reason code and is routed to a dispute; it is cleared only by a credit note, a write-off, or an explicit rejection. | Deductions | Application | ACR-E-032 |
| ACR-BR-041 | Reapplication may use only unapplied value of the same customer and currency, and preserves the link to the original receipt. | Unapplied cash | Reapplication | ACR-E-010 |
| ACR-BR-042 | Reversing an application restores the open item's outstanding amount, returns value to the receipt, and reverses the application's realized exchange difference in the same journal. | All applications | Reversal | ACR-E-039 |

#### 4.1.6 Payment Term, Installment, and Discount Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-043 | Due dates are derived from the payment term snapshotted at capture; non-working-day adjustment follows the term's rule and the recorded original date is retained. | All documents | Capture and post | — |
| ACR-BR-044 | Installment amounts must sum exactly to the receivable amount; any rounding residual is assigned to the final installment. | Installment plans | Plan creation | ACR-E-028 |
| ACR-BR-045 | An early-payment discount is granted only when the receipt value date is within the discount window; a late discount requires ACR Manager approval and is recorded as an override. | Discounted terms | Application | ACR-E-029 |

#### 4.1.7 Dunning and Collection Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-046 | Dunning levels must be contiguous, start at level 1, and include the configured legal-referral level. | Dunning profiles | Profile save | ACR-E-040 |
| ACR-BR-047 | A dunning run excludes items that are disputed, under a current promise, legally blocked, under a dunning hold, covered by a registered post-dated cheque awaiting maturity, below the profile minimum, or not yet overdue. | Dunning runs | Run selection | — |
| ACR-BR-048 | One notice is issued per customer and level per run, and an item is included in at most one notice per run. | Dunning runs | Run issue | — |
| ACR-BR-049 | A dunning fee is charged once per level increase per item; remaining at the same level never repeats the fee. | Dunning runs | Run issue | — |
| ACR-BR-050 | A promise to pay must state a future date, suppress dunning for the promised items until that date, and be evaluated as kept or broken on the next business day after it. | Promises to pay | Promise and evaluation | ACR-E-026 |
| ACR-BR-051 | A broken promise restores dunning at the level the item would have reached had the promise not existed. | Broken promises | Evaluation | — |
| ACR-BR-052 | Two or more broken promises for the same customer within 90 days raise the collection case severity to at least `High`. | Collection cases | Evaluation | — |
| ACR-BR-053 | Legal referral requires ACR Manager approval and exposure above the configured legal threshold; referral stops dunning for the referred items. | Collection cases | Referral | ACR-E-041 |
| ACR-BR-054 | Dunning stops for an item when it is settled, written off, disputed, under a current promise, legally referred, covered by a registered cheque awaiting maturity, or placed on an approved hold. | All dunning | Run selection | ACR-E-018 |

#### 4.1.8 Dispute Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-055 | A dispute amount must be greater than zero and may not exceed the open item's outstanding amount. | Disputes | Raise | ACR-E-042 |
| ACR-BR-056 | A dispute freezes dunning on the affected item; when partial-dispute dunning is enabled, only the undisputed portion may be dunned. | Disputes | Raise and run | — |
| ACR-BR-057 | An accepted or partially accepted dispute requires a resolution document (credit note, write-off, or rebill) before it can close. | Disputes | Resolution | ACR-E-016 |
| ACR-BR-058 | A rejected dispute returns the item to normal aging from its original due date; the dispute period does not extend the due date. | Disputes | Resolution | — |

#### 4.1.9 Bad-Debt Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-059 | Every aging bucket with a non-zero balance must have a provision rate; a missing rate blocks the provision run. | Provision runs | Run | ACR-E-025 |
| ACR-BR-060 | A write-off requires approval appropriate to its amount and may not be approved by the actor who prepared it. | Write-offs | Approval | ACR-E-016 |
| ACR-BR-061 | A write-off is applied first against the specific provision for the item, then against bad-debt expense; output tax relief is recognized only when the jurisdiction permits it and the aging condition is met. An `UNCOLLECTIBLE` write-off additionally requires at least 90 days overdue. | Write-offs | Post | ACR-E-015 |
| ACR-BR-062 | A recovery is posted to recovery income and does not reinstate the written-off item unless the write-off itself is reversed through the approved reversal path. | Recoveries | Post | — |

#### 4.1.10 Interest Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-063 | Interest is calculated on overdue, undisputed principal only, as simple interest on the configured day-count basis, with no compounding; interest already charged does not itself bear interest. | Interest runs | Run | — |
| ACR-BR-064 | Waiving interest requires ACR Manager approval and records the waived amount, reason, and actor. | Interest waivers | Waiver | ACR-E-019 |

#### 4.1.11 Deposit and Refund Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-065 | A customer deposit becomes available for application only after its originating receipt is posted. | Deposits | Application | — |
| ACR-BR-066 | A deposit application may not exceed the deposit's available amount. | Deposits | Application | ACR-E-022 |
| ACR-BR-067 | A refund may not exceed the customer's available credit balance in the refund currency, net of amounts already committed to other refunds. | Refunds | Submit | ACR-E-017 |
| ACR-BR-068 | A refund's payment method must be valid for its source: card-originated value is refunded by card reversal, transfer-originated value by transfer, and cash by cash. | Refunds | Submit | ACR-E-043 |
| ACR-BR-069 | Automatic offset applies only to the same customer, legal entity, and currency, and never to another customer's balance. | Automatic offset | Invoice posting | — |
| ACR-BR-070 | Automatic offset settles the oldest due items first and stops when the credit balance or eligible items are exhausted. | Automatic offset | Invoice posting | — |

#### 4.1.12 Post-Dated Cheque Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-071 | A post-dated cheque request requires cheque number, cheque date, maturity date not earlier than cheque date, amount, currency, and drawer name. | PDC receipts | Registration request | ACR-E-020 |
| ACR-BR-072 | The default application basis is `AT_CLEARANCE`. `AT_DEPOSIT` recognizes the receivable at deposit; `AT_RECEIPT` recognizes it at registration through `PDC_CHEQUE_IN_HAND`. PDC owns the bank leg; ACR posts only its receivable and clearing sides and never posts `BANK_MAIN` for a PDC receipt while PDC is present. | PDC receipts | Registration | — |
| ACR-BR-073 | A bounce reinstates the receivable, reverses any application made on the strength of the cheque, and resumes dunning from the original due date with a bounce reason. | PDC receipts | Bounce processing | — |
| ACR-BR-074 | A replacement cheque closes the original request as `Replaced`, links the new request, and leaves any unpaid difference as an open receivable. | PDC receipts | Replacement | — |

#### 4.1.13 Netting Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-075 | Netting requires a confirmed payable for the same business partner and legal entity from the payables domain, within the netting currency. | Netting | Proposal | ACR-E-045 |
| ACR-BR-076 | This module posts only its own side of a netting to `AR_NETTING_CLEARING`; the clearing balance must reach zero with the payables side, and any residual is a reconciliation break. | Netting | Post and close | — |

#### 4.1.14 Foreign-Currency Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-077 | The rate type for invoices is the configured invoicing rate type and for receipts the configured cash rate type; a manual rate is permitted only with the configured authority and is recorded as a manual override. | Foreign-currency documents | Post | ACR-E-007 |
| ACR-BR-078 | A realized exchange difference is recognized on every application in a foreign currency, including partial applications, and is reversed when the application is reversed. | Foreign-currency applications | Application and reversal | — |

#### 4.1.15 Aging, Statement, and Close Rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| ACR-BR-079 | Aging is measured from each open item's due date into configured buckets; disputed items and credit balances are reported separately from delinquent receivables. | Aging | Reporting | — |
| ACR-BR-080 | A statement's closing balance must equal opening balance plus movements for the period and must equal the sum of open-item outstanding amounts for the customer and currency at the statement date. | Statements | Generation | — |
| ACR-BR-081 | Period close is blocked while ACR journals remain unposted or unaccepted. | Period close | Close | ACR-E-046 |
| ACR-BR-082 | A close difference is accepted only within the configured rounding tolerance and must be disclosed with its cause; any other difference blocks sign-off. | Period close | Close | ACR-E-024 |

### 4.2 Calculation Rules

Money and rate conventions used by every calculation *(shared definition, locally restated)*: amounts
are decimal strings; internal precision is at least 6 decimal places; final monetary results are
rounded half-up to the ISO 4217 minor units of the target currency; a rate is quoted as 1 unit of
`from` = rate units of `to`, with rate type and effective date; amounts in different currencies are
never added or compared without conversion; negative results are represented by the sign of the
stated difference, never by negative debit or credit values in a journal line.

#### ACR-CALC-001 — Due date derivation

- **Inputs:** `document_date` (date), `due_date_basis` (enum), `net_days` (int ≥ 0), `cutoff_day`
  (int 1–31, optional), `fixed_day_of_month` (int 1–31, optional), `non_working_day_rule` (enum),
  `working_calendar` (calendar).
- **Formula:**
  - `INVOICE_DATE`: `due = document_date + net_days`.
  - `MONTH_END`: `base = last_day_of_month(document_date)`; if `cutoff_day` is set and
    `day(document_date) > cutoff_day`, then `base = last_day_of_month(base + 1 day)`;
    `due = last_day_of_month(base + net_days)`.
  - `FIXED_DAY`: `due = date_in_month(document_date + net_days, fixed_day_of_month)`, clipped to that
    month's last day.
  - Then apply `non_working_day_rule`: `NONE` keeps the date, `NEXT_WORKING_DAY` moves forward to the
    next working day, `PREVIOUS_WORKING_DAY` moves back to the previous working day.
- **Rounding:** none; dates are whole calendar days. The pre-adjustment date is retained as evidence.
- **Sign convention:** not applicable.
- **Worked example:** document date 2026-11-20, net 30 days.
  - `INVOICE_DATE`: 2026-11-20 + 30 = **2026-12-20**.
  - `MONTH_END`, cut-off 25: day 20 ≤ 25, so base is 2026-11-30; +30 days = 2026-12-30; last day of
    that month = **2026-12-31**.
  - `FIXED_DAY` day 15: 2026-12-20 belongs to December 2026, so the due date is **2026-12-15**.
- **Edge cases:** `net_days = 0` with `MONTH_END` gives the last day of the invoice's month; `FIXED_DAY`
  31 in a 28-day month clips to the 28th; a next-working-day adjustment that crosses a month end is
  allowed and is recorded with both dates; a term with cut-off day but `INVOICE_DATE` basis ignores the
  cut-off.

#### ACR-CALC-002 — Installment schedule amounts

- **Inputs:** `total_amount` (money), `percentages[]` (decimal(5,2), sum 100.00), `due_dates[]`.
- **Formula:** for each installment `i` except the last,
  `amount_i = ROUND_HALF_UP(total_amount × percentage_i / 100, MINOR_UNITS(currency))`; the last
  installment is `total_amount − SUM(amount_1..n−1)`.
- **Rounding:** each installment rounded to currency minor units; the residual is carried by the final
  installment so that the schedule sums exactly to the total.
- **Sign convention:** all amounts positive.
- **Worked example:** 100,000.00 AED at 40/30/30 gives 40,000.00, 30,000.00, 30,000.00 AED. For
  10,000.00 USD in three equal parts, `10,000.00 / 3 = 3,333.333...` → 3,333.33, 3,333.33, and the
  final installment 10,000.00 − 6,666.66 = **3,333.34** USD.
- **Edge cases:** a single 100% installment produces one installment equal to the total; percentages
  that do not sum to 100.00 are rejected with ACR-E-028; a zero-percent installment is not created.

#### ACR-CALC-003 — Output tax per tax line

- **Inputs:** `taxable_base` (money), `rate` (decimal(9,6)), `rounding_level` (enum
  `PER_TAX_LINE|PER_DOCUMENT`).
- **Formula:** `tax = ROUND_HALF_UP(taxable_base × rate, MINOR_UNITS(currency))` per tax line when the
  level is `PER_TAX_LINE`; when `PER_DOCUMENT`, `tax = ROUND_HALF_UP(SUM(taxable_base) × rate,
  MINOR_UNITS(currency))` and the difference to the sum of line taxes is absorbed by the largest tax
  line.
- **Rounding:** half-up at the rounding level; the configured statutory mode overrides half-up when
  the tax code names one.
- **Sign convention:** tax on invoices is positive and credited; tax on credit notes is positive and
  debited.
- **Worked example:** three lines of 1,234.56 USD each at 5%:
  `1,234.56 × 0.05 = 61.728` → **61.73** per line; total tax **185.19** USD. Document-level
  rounding would give `3,703.68 × 0.05 = 185.184` → 185.18 USD; the configured `PER_TAX_LINE` policy
  therefore charges 185.19 USD.
- **Edge cases:** a zero-rated or exempt code produces 0.00 and records the exemption reason; a
  reverse-charge code produces 0.00 tax on the invoice and a memorandum note; a missing rate rejects
  capture with ACR-E-006.

#### ACR-CALC-004 — Customer withholding

- **Inputs:** `basis` (enum `NET|GROSS|TAX_EXCLUSIVE`), `rate` (decimal(9,6)), `threshold` (money,
  optional), invoice net, tax, and gross amounts.
- **Formula:** `base = net` for `NET`, `base = gross` for `GROSS`, `base = net + tax` for
  `TAX_EXCLUSIVE`; if a threshold exists and `base < threshold` then `withholding = 0`;
  otherwise `withholding = ROUND_HALF_UP(base × rate, MINOR_UNITS(currency))`.
  `receivable_from_customer = gross − withholding`.
- **Rounding:** half-up to currency minor units, once per withholding line.
- **Sign convention:** withholding is positive; it reduces the receivable from the customer and is
  debited to a recoverable purpose when a certificate is obtainable.
- **Worked example:** net 10,000.00 EUR, tax 500.00 EUR, gross 10,500.00 EUR, code on net at 2%:
  withholding = **200.00 EUR**; amount expected from the customer = **10,300.00 EUR**.
- **Edge cases:** `threshold` not exceeded produces zero withholding and no withholding line; a
  customer flagged exempt produces no line; a jurisdiction that requires withholding on the tax
  inclusive amount uses `GROSS` as configured, which is a jurisdiction parameter, not a universal rule.

#### ACR-CALC-005 — Deferred revenue release

- **Inputs:** `deferred_amount` (money), `months` (int ≥ 1), `start_date`.
- **Formula:** `monthly = ROUND_HALF_UP(deferred_amount / months, MINOR_UNITS(currency))`; releases
  1..n−1 are `monthly`; release n is `deferred_amount − monthly × (n − 1)`.
- **Rounding:** half-up per release; residual in the final period.
- **Sign convention:** release debits deferred revenue and credits revenue; both positive.
- **Worked example:** 10,000.00 USD over three months → 3,333.33, 3,333.33, and 3,333.34 USD, summing
  to 10,000.00 USD. A 12,000.00 USD annual service releases 1,000.00 USD per month.
- **Edge cases:** `months = 1` releases the whole amount at the start date; early termination releases
  the remaining balance in one entry; a deferred amount below one minor unit per month is released in
  the first period.

#### ACR-CALC-006 — Credit exposure and available credit

- **Inputs:** open receivables, committed unbilled orders, unapplied cash, available deposits, limit
  currency, exposure-date rate, approved limit, active override amount.
- **Formula:** `exposure = open_receivables + open_orders − unapplied_cash − available_deposits`,
  each converted to the limit currency at the exposure-date rate; `available_credit =
  limit + override − exposure`; `projected = exposure + new_receivable`.
- **Rounding:** convert and round once per component to the limit currency minor units; the result is
  a management measure, not a posting.
- **Sign convention:** unapplied cash and deposits reduce exposure; a customer in credit shows negative
  exposure, reported as a credit balance and floored at zero for limit utilization.
- **Worked example:** open receivables 180,400.00 + open orders 45,000.00 − unapplied cash
  12,500.00 − deposits 5,000.00 = **207,900.00 USD** exposure; limit 250,000.00 → available
  **42,100.00 USD**. A new invoice of 50,000.00 gives projected exposure 257,900.00, which is
  7,900.00 over the limit and 103.16% utilization.
- **Edge cases:** missing order data excludes open orders and marks the figure as incomplete; an
  expired override is excluded; a credit group aggregates member exposures before comparison with the
  group limit; a limit in a different currency from the receivables is converted at the exposure date.

#### ACR-CALC-007 — Unapplied cash aging

- **Inputs:** `value_date`, `as_of_date`, unapplied amount.
- **Formula:** `age_days = as_of_date − value_date`; buckets `0–30`, `31–60`, `61–90`, `over 90`.
- **Rounding:** none; whole days.
- **Sign convention:** positive age; a future value date yields a negative age and is reported as
  "not yet value-dated".
- **Worked example:** unapplied cash value-dated 2026-11-05, report as of 2026-12-31: age **56 days**,
  bucket **31–60**.
- **Edge cases:** a partially applied receipt ages the remaining unapplied value from the original
  value date, not from the application date; unidentified receipts are aged separately from
  identified unapplied cash.

#### ACR-CALC-008 — Reversal of a realized exchange difference

- **Inputs:** original application `applied_amount`, `cash_functional_amount`,
  `applied_functional_amount`, `fx_gain_loss`, reversal date and rate.
- **Formula:** the reversal posts `−original.fx_gain_loss`; the open item is restored by
  `applied_amount` at its original rate, and the receipt's unapplied balance increases by
  `applied_amount` at the receipt's original rate.
- **Rounding:** the reversed amount equals the original posted amount exactly, so the pair nets to
  zero.
- **Sign convention:** a reversal of a gain is a loss and vice versa.
- **Worked example:** an application realized a gain of 80.00 USD; its reversal posts a loss of
  **80.00 USD**, restores 4,000.00 EUR outstanding, and returns 4,000.00 EUR to unapplied cash.
- **Edge cases:** a reversal in a later period posts in that later period's open period and does not
  restate the earlier period; a reversal after the item was written off is blocked and requires a
  write-off reversal first.

#### ACR-CALC-009 — Early-payment discount

- **Inputs:** `discount_percent`, `discount_days`, `invoice_date`, `receipt_value_date`,
  `eligible_amount`.
- **Formula:** eligible when `receipt_value_date ≤ invoice_date + discount_days`;
  `discount = ROUND_HALF_UP(eligible_amount × discount_percent / 100, MINOR_UNITS(currency))`;
  `cash_due = eligible_amount − discount`.
- **Rounding:** half-up to currency minor units.
- **Sign convention:** discount is positive and debited to `AR_DISCOUNT_ALLOWED`.
- **Worked example:** invoice 50,000.00 USD, terms 2/10 net 30, receipt on day 8 for the full amount:
  discount **1,000.00 USD**, cash due **49,000.00 USD**.
- **Edge cases:** a partial payment within the window earns the discount only on the amount paid
  (proportional policy, the default); a payment after the window earns nothing unless an approved
  override is recorded; a discount is never granted on tax unless the tax configuration states that
  the taxable base is reduced.

#### ACR-CALC-010 — Dunning fee

- **Inputs:** the item's previous dunning level, the new level, the profile's fee per level.
- **Formula:** `fee = profile.levels[new_level].fee_amount` when `new_level > previous_level`, else
  `0`; the cumulative fee per item never exceeds the sum of fees for the levels reached.
- **Rounding:** fees are stated in the profile currency and are not converted on the item; a profile's
  currency must match the customer's statement currency.
- **Sign convention:** fee is positive and posted to a receivable against dunning-fee income.
- **Worked example:** levels 2 and 3 carry 25.00 and 50.00 USD. An item first dunned at level 2 is
  charged 25.00; on reaching level 3 it is charged 50.00; cumulative fees **75.00 USD**; remaining at
  level 3 charges nothing further.
- **Edge cases:** a fee waived before issue produces no open item; a reversed dunning run reverses its
  fees; a level decrease caused by a partial payment does not refund fees already charged.

#### ACR-CALC-011 — Bad-debt provision

- **Inputs:** aging-bucket balances, bucket provision rates, specific provisions, existing allowance
  balance.
- **Formula:** `required = SUM(bucket_balance × rate) + specific_provisions`;
  `movement = required − existing_allowance`; a positive movement is a charge, a negative movement is
  a release.
- **Rounding:** each bucket contribution is rounded to functional currency minor units; the total is
  the sum of rounded contributions.
- **Sign convention:** charge debits bad-debt expense and credits the allowance; release reverses that.
- **Worked example:** balances 500,000.00 at 0.5%, 200,000.00 at 2%, 120,000.00 at 5%, 80,000.00 at
  15%, 60,000.00 at 40%, and 40,000.00 at 80% produce 2,500.00 + 4,000.00 + 6,000.00 + 12,000.00 +
  24,000.00 + 32,000.00 = **80,500.00 USD** required. With an existing allowance of 62,300.00, the
  movement is **18,200.00 USD** charge.
- **Edge cases:** a bucket with a zero balance needs no rate; a negative movement larger than the
  allowance is capped at the allowance balance; disputed items remain in their aging bucket unless a
  separate dispute provision policy is configured.

#### ACR-CALC-012 — Write-off amount and tax relief

- **Inputs:** gross amount, output tax rate(s), days overdue, jurisdiction tax-relief parameters,
  specific provision available.
- **Formula:** when relief is permitted and `days_overdue ≥ relief_min_days` and output tax was
  charged, `tax_portion = ROUND_HALF_UP(gross × rate / (1 + rate), MINOR_UNITS(currency))` and
  `net_portion = gross − tax_portion`; otherwise `tax_portion = 0` and `net_portion = gross`.
  `provision_applied = MIN(specific_provision, net_portion)`; `expense = net_portion − provision_applied`.
- **Rounding:** half-up to currency minor units; the portions sum exactly to the gross amount.
- **Sign convention:** write-off debits provision and/or expense and, when relieved, tax; it credits
  the receivable. All values positive.
- **Worked example:** gross 8,000.00 USD including 5% output tax, 210 days overdue, relief available
  after 180 days: `tax_portion = 8,000.00 × 0.05 / 1.05 = 380.95`, `net_portion = 7,619.05`; with no
  specific provision the expense is 7,619.05 and total debits equal 8,000.00.
- **Edge cases:** an invoice with several tax rates allocates the tax portion pro rata by tax line; a
  write-off before the relief period records no tax relief and a later note is not permitted without
  reopening the write-off; a zero-rated invoice has no tax portion.

#### ACR-CALC-013 — Late-payment interest

- **Inputs:** `principal` (overdue amount), `reference_rate`, `margin_points`, `day_count_basis`
  (360 or 365), `grace_days`, `period_from`, `period_to`.
- **Formula:** `annual_rate = reference_rate + margin_points`;
  `start = max(period_from, due_date + grace_days + 1 day)`; `days = period_to − start + 1`;
  `interest = ROUND_HALF_UP(principal × annual_rate × days / day_count_basis, MINOR_UNITS(currency))`.
  The day count includes both the first chargeable day and the period end date.
- **Rounding:** half-up once per charge; no compounding; interest is not added to principal.
- **Sign convention:** interest is positive and posted to a receivable against interest income.
- **Worked example:** principal 12,000.00 USD, reference 4.25% plus 8.00 points = 12.25% per year,
  365-day basis, due 2026-11-15, period to 2026-12-31:
  `12,000.00 × 0.1225 × 46 / 365 = 185.2603` → **185.26 USD**. With 5 grace days, 41 days:
  `12,000.00 × 0.1225 × 41 / 365 = 165.1233` → **165.12 USD**.
- **Edge cases:** a leap day inside the period still uses the configured basis; a statutory maximum
  rate caps the result and the cap is recorded; a partial payment reduces the principal from its value
  date, producing a split calculation; interest on interest is never calculated.

#### ACR-CALC-014 — Functional-currency amount of a document

- **Inputs:** transaction amount, rate (1 unit of transaction currency = rate units of functional
  currency), rate effective date.
- **Formula:** `functional = ROUND_HALF_UP(amount × rate, MINOR_UNITS(functional_currency))`.
- **Rounding:** once, at the document level for the total, and once per journal line for line amounts;
  a residual between the rounded total and the sum of rounded lines is posted to `ROUNDING`.
- **Sign convention:** positive amounts; the functional amount carries the same direction as the
  transaction amount.
- **Worked example:** 10,000.00 EUR at 1.0850 EUR to USD gives **10,850.00 USD**; a second line of
  3,333.33 EUR at the same rate gives `3,333.33 × 1.0850 = 3,616.67` USD (3,616.663...).
- **Edge cases:** a missing or suspended rate blocks posting with ACR-E-007; an inverse-quoted rate is
  inverted to 12 decimal places before use and the inversion is recorded; triangulation through the
  functional currency rounds only at the final step.

#### ACR-CALC-015 — Realized exchange difference on application

- **Inputs:** `applied_amount` in the item currency, `initial_rate` of the open item, receipt rate and
  `allocated_cash_amount` in the receipt currency, functional currency.
- **Formula:** `relieved_functional = ROUND_HALF_UP(applied_amount × initial_rate,
  MINOR_UNITS(functional))`; `cash_functional = ROUND_HALF_UP(allocated_cash_amount × receipt_rate,
  MINOR_UNITS(functional))`; `fx = cash_functional − relieved_functional`; positive is a gain.
- **Rounding:** each side rounded once to functional minor units; the difference is exact by
  construction.
- **Sign convention:** positive = gain credited to `FX_GAIN_REALIZED`; negative = loss debited to
  `FX_LOSS_REALIZED`.
- **Worked example:** invoice 10,000.00 EUR at 1.0800 (10,800.00 USD); receipt 4,000.00 EUR at 1.1000
  (4,400.00 USD); applied 4,000.00 EUR: relieved 4,320.00, cash 4,400.00, **gain 80.00 USD**. The
  remaining 6,000.00 EUR at 1.0600: relieved 6,480.00, cash 6,360.00, **loss 120.00 USD**. Net over
  the item: **loss 40.00 USD**, and total functional cash 10,760.00 against 10,800.00 recognized.
- **Edge cases:** a same-currency application produces zero FX; a cross-currency application states
  both amounts and the derived cross rate to at least 12 significant digits; rounding at line level
  may produce a 0.01 residual, which is assigned to `ROUNDING` and disclosed in the FX report.

#### ACR-CALC-016 — Aging bucket assignment

- **Inputs:** `due_date`, `as_of_date`, bucket boundaries.
- **Formula:** `days_past_due = as_of_date − due_date`; `days_past_due ≤ 0` → Current; `1–30` →
  bucket 1; `31–60` → bucket 2; `61–90` → bucket 3; `91–180` → bucket 4; `> 180` → bucket 5.
- **Rounding:** none; whole days, calculated on calendar dates, not on 30-day months.
- **Sign convention:** positive days are overdue; zero or negative are current.
- **Worked example:** as of 2026-12-31, an item due 2026-11-15 is `46` days past due → bucket
  **31–60**; an item due 2026-09-30 is `92` days → bucket **91–180**; an item due 2027-01-10 is
  `−10` days → **Current**.
- **Edge cases:** an item due on the as-of date is Current, not overdue; a disputed item remains in its
  aging bucket for total-aging purposes but is reported in a separate disputed section; a credit
  balance is reported as a negative amount in its own section, never as a receivable.

#### ACR-CALC-017 — Statement closing balance

- **Inputs:** opening balance, invoiced amount, credited amount, receipts applied, interest and fees,
  write-offs, for one customer and currency.
- **Formula:** `closing = opening + invoiced − credited − receipts_applied + interest_and_fees −
  written_off`; `closing` must also equal `SUM(open_item.outstanding_amount)` for the same selection.
- **Rounding:** each component is a posted amount already rounded; the statement total is exact.
- **Sign convention:** debit balances positive; a credit balance is shown as negative and labelled.
- **Worked example:** 250,000.00 + 120,000.00 − 8,000.00 − 95,000.00 + 1,200.00 − 4,000.00 =
  **264,200.00 USD**.
- **Edge cases:** a statement period with no movement shows equal opening and closing balances; a
  customer with balances in several currencies receives one statement per currency; unapplied cash is
  shown as a credit line, not netted silently into receivables.

### 4.3 Validation Rules

Validation rules are entry checks. They are enforced before the business rule they support and never
replace it. `Error` names the business error raised.

| ID | Validation | Applies to | Error |
|---|---|---|---|
| ACR-VAL-001 | A document date may not be more than the configured 7 calendar days in the future. | Invoices, credit notes, debit notes, receipts | ACR-E-047 |
| ACR-VAL-002 | The posting date must fall in a period that is `Open`, or `SoftClosed` with adjustment authority. | All posting documents | ACR-E-003 |
| ACR-VAL-003 | The document currency must be defined, active, and permitted for the legal entity. | All documents | ACR-E-037 |
| ACR-VAL-004 | The customer must exist and not be in status `Inactive` or `Blocked`. | Invoices, credit notes, debit notes, receipts | ACR-E-005 |
| ACR-VAL-005 | Invoice line quantity must be greater than zero and unit price must not be negative. | Invoice lines | ACR-E-047 |
| ACR-VAL-006 | The tax code must be effective on the posting date and applicable to the customer's jurisdiction. | Invoices, credit notes, debit notes | ACR-E-006 |
| ACR-VAL-007 | The payment term must exist and be effective on the document date. | Invoices, debit notes | ACR-E-047 |
| ACR-VAL-008 | Installment percentages must sum to 100.00 and each due date must be non-decreasing. | Installment plans | ACR-E-028 |
| ACR-VAL-009 | A receipt amount must be greater than zero and its value date may not be later than 60 days after the receipt date. | Receipts | ACR-E-047 |
| ACR-VAL-010 | An application date may not precede the receipt's value date. | Applications | ACR-E-047 |
| ACR-VAL-011 | An open item must be in status `Open`, `PartiallySettled`, or `Disputed` with an undisputed balance to accept an application. | Applications | ACR-E-008 |
| ACR-VAL-012 | A write-off must carry a reason code and at least one open item with outstanding amount. | Write-offs | ACR-E-047 |
| ACR-VAL-013 | A refund's bank account must be active and belong to the refund's legal entity. | Refunds | ACR-E-047 |
| ACR-VAL-014 | A dunning run date may not be in the future. | Dunning runs | ACR-E-047 |
| ACR-VAL-015 | A statement period may not fall inside a closed or permanently closed period. | Statements | ACR-E-023 |
| ACR-VAL-016 | An exchange rate used for posting must be greater than zero and its effective date may not be later than the posting date. | Foreign-currency documents | ACR-E-007 |
| ACR-VAL-017 | A customer invoice number must not already exist for the same customer and fiscal year. | Invoices | ACR-E-001 |
| ACR-VAL-018 | A cheque maturity date may not precede its cheque date. | PDC requests | ACR-E-020 |
| ACR-VAL-019 | A credit override expiry may not be more than 90 days after its approval date. | Overrides | ACR-E-016 |
| ACR-VAL-020 | Aging bucket boundaries must be contiguous, non-overlapping, and cover all positive ages. | Aging configuration | ACR-E-040 |
| ACR-VAL-021 | A provision rate must be between 0 and 1 inclusive. | Provision configuration | ACR-E-025 |
| ACR-VAL-022 | A late-payment interest rate used must not be below the configured minimum reference rate. | Interest configuration | ACR-E-047 |
| ACR-VAL-023 | A deduction reason code must exist in the configured deduction reason list. | Short payments | ACR-E-032 |
| ACR-VAL-024 | A dunning fee currency must equal the customer's statement currency for the legal entity. | Dunning profiles | ACR-E-040 |

### 4.4 Error Catalog

Errors are grouped by class. Classes are `VALIDATION`, `DUPLICATE`, `POLICY`, `CREDIT`, `PERIOD`,
`APPROVAL`, `IMMUTABLE`, `RATE`, `DEPENDENCY`, and `RECONCILIATION` *(shared definition, locally
restated)*. The class determines the recovery pattern expected from the actor.

#### 4.4.1 Document and Master-Data Errors

| ID | Condition | Class | Business message | Recovery |
|---|---|---|---|---|
| ACR-E-001 | Invoice number already used for customer and fiscal year | DUPLICATE | "This invoice number already exists for this customer and fiscal year." | Open the existing invoice or correct the number. |
| ACR-E-002 | Gross differs from net plus tax beyond tolerance | VALIDATION | "Invoice total does not equal net plus tax." | Correct the lines, tax, or total. |
| ACR-E-003 | Posting period closed or not open for adjustment | PERIOD | "The accounting period for this date does not accept postings." | Change the posting date or request an authorized reopening. |
| ACR-E-005 | Customer blocked or inactive | VALIDATION | "The customer is not active for billing." | Reactivate the customer or select another. |
| ACR-E-006 | Tax code missing, ineffective, or rate absent | VALIDATION | "No valid tax rate applies to this line on the posting date." | Correct the tax code or posting date. |
| ACR-E-020 | PDC registration data incomplete or invalid | VALIDATION | "Cheque details are incomplete or the maturity date precedes the cheque date." | Complete or correct the cheque details. |
| ACR-E-023 | Statement period locked | PERIOD | "The statement period is closed and cannot be reported on." | Generate the statement for an open period. |
| ACR-E-024 | Close difference exceeds tolerance | RECONCILIATION | "The receivables subledger does not reconcile to the control accounts." | Investigate the break and post an adjustment with evidence. |
| ACR-E-025 | Provision rate missing for a bucket with balance | VALIDATION | "A provision rate is missing for an aging bucket with a balance." | Configure the rate and rerun. |
| ACR-E-027 | Billing exceeds delivered quantity | POLICY | "The billed quantity exceeds the delivered, unbilled quantity." | Correct the quantity or bill the remaining delivery later. |
| ACR-E-028 | Installment plan does not reconcile | VALIDATION | "Installments do not sum to the receivable amount." | Correct percentages or amounts. |
| ACR-E-030 | Cumulative billing exceeds contract value | POLICY | "Billing would exceed the contract value." | Correct the milestone amount or the contract. |
| ACR-E-031 | No revenue account mapping | VALIDATION | "No revenue account is mapped for this revenue purpose." | Configure the mapping. |
| ACR-E-032 | Required reason code missing | VALIDATION | "A reason code is required for this document." | Select a reason code. |
| ACR-E-033 | Invalid service period | VALIDATION | "The service period end precedes its start." | Correct the service period. |
| ACR-E-034 | Invalid intercompany reference | VALIDATION | "The intercompany counterparty, agreement, or settlement date is invalid." | Correct the intercompany reference. |
| ACR-E-037 | Currency not accepted | VALIDATION | "The currency is not accepted by the selected bank or cash account." | Choose an account that accepts the currency. |
| ACR-E-047 | Required field missing | VALIDATION | "A required field is missing or out of range." | Complete the field. |

#### 4.4.2 Receipt and Application Errors

| ID | Condition | Class | Business message | Recovery |
|---|---|---|---|---|
| ACR-E-008 | Open item not open for application | VALIDATION | "This item is no longer open for application." | Refresh the item and select an open item. |
| ACR-E-009 | Application exceeds available amount | VALIDATION | "The applied amount exceeds the receipt or the item balance." | Reduce the applied amount. |
| ACR-E-010 | Currency mismatch | VALIDATION | "The receipt and the item are in different currencies." | Apply in the item currency or use an approved cross-currency application. |
| ACR-E-011 | Receipt already reversed | IMMUTABLE | "This receipt has already been reversed." | Use the reversing receipt. |
| ACR-E-012 | Possible duplicate receipt | DUPLICATE | "A receipt with the same customer, instrument, amount, and date already exists." | Confirm the duplicate or cancel the new entry. |
| ACR-E-013 | Unidentified receipt cannot be applied | VALIDATION | "Identify the customer before applying this receipt." | Record the customer, then apply. |
| ACR-E-038 | Batch does not balance to control total | VALIDATION | "The batch total does not match its control total." | Correct the batch and reprocess. |
| ACR-E-039 | Reversal not permitted | POLICY | "The receipt or application cannot be reversed because value has already been refunded." | Reverse the refund first, then reverse the receipt. |
| ACR-E-043 | Refund method invalid for source | POLICY | "This payment method is not valid for the originating receipt." | Use the permitted method or obtain an approved exception. |
| ACR-E-049 | Application to another customer | POLICY | "Receipts may not be applied to another customer's items." | Use the correct customer or an approved third-party payment. |

#### 4.4.3 Credit and Collection Errors

| ID | Condition | Class | Business message | Recovery |
|---|---|---|---|---|
| ACR-E-004 | Credit limit exceeded | CREDIT | "The customer's credit limit would be exceeded." | Collect outstanding amounts, reduce exposure, or obtain an override. |
| ACR-E-016 | Approval missing or segregation violated | APPROVAL | "This action requires an approval that is missing or invalid." | Obtain approval from an authorized role. |
| ACR-E-017 | Refund exceeds available balance | POLICY | "The refund exceeds the available credit balance." | Reduce the refund amount. |
| ACR-E-018 | Dunning blocked for item | POLICY | "Dunning is blocked for this item." | Remove the block reason or exclude the item. |
| ACR-E-019 | Interest waiver not authorized | APPROVAL | "Only an authorized approver may waive interest." | Obtain ACR Manager approval. |
| ACR-E-026 | Promise date not in the future | VALIDATION | "The promised date must be after today." | Choose a later date. |
| ACR-E-029 | Discount outside window without approval | APPROVAL | "The early-payment discount window has closed." | Obtain approval or apply the payment without discount. |
| ACR-E-036 | Credit profile already exists | DUPLICATE | "A credit profile already exists for this customer and legal entity." | Edit the existing profile. |
| ACR-E-040 | Dunning levels or fees invalid | VALIDATION | "Dunning levels are not contiguous, or the fee currency does not match." | Correct the profile. |
| ACR-E-041 | Legal referral threshold not met | POLICY | "The exposure is below the legal-referral threshold." | Continue internal collection or escalate differently. |
| ACR-E-042 | Dispute exceeds item amount | VALIDATION | "The disputed amount exceeds the open item amount." | Reduce the disputed amount. |

#### 4.4.4 Accounting, Rate, and Dependency Errors

| ID | Condition | Class | Business message | Recovery |
|---|---|---|---|---|
| ACR-E-007 | Exchange rate missing or suspended | RATE | "No published exchange rate exists for this date and currency pair." | Publish the rate or enter an authorized manual rate. |
| ACR-E-014 | Document exceeds open balance | POLICY | "The amount exceeds the invoice's open balance." | Reduce the amount or issue an on-account credit. |
| ACR-E-015 | Write-off exceeds outstanding | POLICY | "The write-off exceeds the outstanding amount of the selected items." | Correct the selection or the amount. |
| ACR-E-022 | Deposit application exceeds available | POLICY | "The amount exceeds the deposit's available balance." | Reduce the applied amount. |
| ACR-E-035 | Posted document edit attempted | IMMUTABLE | "Posted documents cannot be changed." | Issue a correcting credit or debit note. |
| ACR-E-044 | Cheque already registered | DUPLICATE | "This cheque is already registered for the customer." | Link the existing registration or correct the cheque number. |
| ACR-E-045 | No confirmed payable for netting | DEPENDENCY | "The payable balance could not be confirmed for netting." | Retry when the payables confirmation is available, or collect normally. |
| ACR-E-046 | Close blocked by unposted journals | PERIOD | "The period cannot close while receivables journals are unposted." | Clear or cancel the posting queue with authority. |

---

## 5. Algorithms

Algorithms use the project pseudocode notation *(shared definition, locally restated)*: keywords in
uppercase, `LET x := expression` for assignment, `ROUND_HALF_UP(x, c)` for rounding to `c` decimal
places, `MINOR_UNITS(currency)` for the ISO 4217 scale, and `CONVERT(amount, from, to, rate_type,
date)` for currency conversion as defined in ACR-CALC-014. Every algorithm states its rounding points;
money of different currencies is never added without conversion.

### 5.1 ACR-ALG-001 — Derive the due-date and installment schedule

```text
ALGORITHM ACR-ALG-001 — Derive the due-date and installment schedule

INPUT:
  document_date: date
  total_amount: money
  term: PaymentTermView snapshot           // basis, net_days, cutoff_day, installments[], non_working_rule
  working_calendar: calendar
OUTPUT:
  schedule: list of {sequence: int, due_date: date, amount: money, derived_date: date}

PRECONDITIONS:
  - total_amount.amount > 0
  - term.installments is empty OR SUM(term.installments.percentage) = 100.00

POSTCONDITIONS:
  - SUM(schedule.amount) = total_amount exactly
  - schedule[*].due_date is non-decreasing by sequence
  - every due_date has been adjusted by the non-working-day rule

STEPS:
  1. LET portions := term.installments
     IF portions is empty THEN portions := [{sequence: 1, percentage: 100.00, days: 0, basis: term.due_date_basis}]
  2. FOR EACH p IN portions ORDER BY p.sequence:
       LET base_date := document_date
       IF p.basis = INVOICE_DATE THEN LET derived := base_date + p.days
       ELSE IF p.basis = MONTH_END THEN
         LET m := last_day_of_month(base_date)
         IF term.cutoff_day EXISTS AND day(base_date) > term.cutoff_day THEN
           LET m := last_day_of_month(m + 1 day)
         LET derived := last_day_of_month(m + p.days)
       ELSE LET derived := date_in_month(base_date + p.days, term.fixed_day_of_month)
       LET due := ADJUST_NON_WORKING(derived, term.non_working_day_rule, working_calendar)
       LET amount := ROUND_HALF_UP(total_amount.amount * p.percentage / 100, MINOR_UNITS(total_amount.currency))
       APPEND {p.sequence, due, amount, derived} TO schedule
  3. LET residual := total_amount.amount - SUM(schedule.amount)
     LET schedule[last].amount := schedule[last].amount + residual
  4. IF SUM(schedule.amount) <> total_amount.amount THEN RAISE ACR-E-028
  5. IF schedule[*].due_date is not non-decreasing THEN RAISE ACR-E-028
  6. RETURN schedule

ERRORS:
  - ACR-E-028 when portions do not sum to 100.00, or dates are decreasing
  - ACR-E-047 when the basis is invalid for the term

EXAMPLE:
  document_date = 2026-11-20; total = 100,000.00 AED; term = 40% at invoice, 30% after 30 days,
  30% after 60 days; non-working rule NONE
  → sequence 1: 40,000.00 due 2026-11-20 (derived 2026-11-20)
  → sequence 2: 30,000.00 due 2026-12-20 (derived 2026-12-20)
  → sequence 3: 30,000.00 due 2027-01-19 (derived 2027-01-19)
  Sum = 100,000.00 AED.

  Same invoice with a month-end term of 30 days and cut-off 25: derived base 2026-11-30, plus 30 days
  = 2026-12-30, last day of that month = 2026-12-31, which is the single installment due date.
```

### 5.2 ACR-ALG-002 — Credit exposure and hold decision

```text
ALGORITHM ACR-ALG-002 — Credit exposure and hold decision

INPUT:
  customer_id, legal_entity_id: uuid
  as_of: date
  new_receivable: money                    // 0.00 when evaluating an existing exposure
  profile: CreditProfile
  credit_group_members: list<uuid>         // contains customer_id; other members share the group
  policy: {include_open_orders: bool, require_complete_exposure: bool}
OUTPUT:
  decision: enum(APPROVE | HOLD)
  exposure: money
  available_credit: money
  reason: string

PRECONDITIONS:
  - profile.status <> Blocked OR release authority is recorded

POSTCONDITIONS:
  - decision = HOLD implies no journal is posted for the document
  - exposure is expressed in profile.limit_amount.currency

STEPS:
  1. LET open_receivables := SUM(open_item.outstanding_amount) FOR members WHERE item.status IN
       (Open, PartiallySettled, Disputed), CONVERT to limit currency at as_of
  2. LET order_data_available := TRUE
     IF policy.include_open_orders THEN
       TRY LET open_orders := SUM(SalesOrderView.open_commitment) FOR members
       CATCH LET open_orders := 0.00; LET order_data_available := FALSE
     ELSE LET open_orders := 0.00
  3. LET unapplied := SUM(receipt.unapplied_amount) FOR members, CONVERT at as_of
  4. LET deposits := SUM(customer_deposit.available_amount) FOR members, CONVERT at as_of
  5. LET exposure := open_receivables + open_orders - unapplied - deposits
  6. LET limit := profile.limit_amount
     IF profile.limit_expiry_date EXISTS AND profile.limit_expiry_date < as_of THEN LET limit := 0.00
  7. LET override := SUM(active credit overrides) WHERE expiry_date >= as_of
  8. LET available := limit + override - exposure
  9. LET projected := exposure + new_receivable
 10. IF projected > limit + override THEN
       RETURN HOLD, exposure, available,
         "projected " + projected + " exceeds approved " + (limit + override)
     ELSE IF order_data_available = FALSE AND policy.require_complete_exposure THEN
       RETURN HOLD, exposure, available, "open orders unavailable; exposure incomplete"
     ELSE RETURN APPROVE, exposure, available, "within approved limit"

ERRORS:
  - ACR-E-004 when the decision is HOLD and the actor attempts to post
  - ACR-E-016 when a release is attempted without release authority

EXAMPLE:
  members = {C-1001}; open receivables 180,400.00 USD; open orders 45,000.00 USD; unapplied cash
  12,500.00 USD; deposits 5,000.00 USD; limit 250,000.00 USD in USD; no override
  → exposure = 180,400.00 + 45,000.00 - 12,500.00 - 5,000.00 = 207,900.00
  → available = 42,100.00
  → new invoice 50,000.00: projected 257,900.00 > 250,000.00 → HOLD, breach 7,900.00 (103.16% of limit)
  An override of 7,900.00 within the 5% controller tolerance (12,500.00) releases the invoice.
```

### 5.3 ACR-ALG-003 — Automatic cash matching

```text
ALGORITHM ACR-ALG-003 — Automatic cash matching

INPUT:
  receipt: Receipt                          // posted, customer identified
  candidates: list<CustomerOpenItem>        // same customer, same currency, status Open/PartiallySettled
  threshold: int                            // configured, default 85
  date_window_days: int                     // configured, default 30
  amount_tolerance: money                   // configured, default 25.00 or 1% of the item
OUTPUT:
  applications: list<{open_item, amount}>
  exceptions: list<{open_item, score, reason}>
  unapplied: money

PRECONDITIONS:
  - receipt.status IN (Posted, PartiallyApplied)
  - receipt.unapplied_amount > 0

POSTCONDITIONS:
  - SUM(applications.amount) <= receipt.unapplied_amount
  - no application exceeds its open item's outstanding amount

STEPS:
  1. LET references := PARSE_INVOICE_NUMBERS(receipt.remittance_reference)
  2. LET scored := []
     FOR EACH item IN candidates:
       LET score := 0
       IF item.document_number IN references THEN LET score := score + 50
       ELSE IF PARTIAL_REFERENCE_MATCH(item.document_number, references) THEN LET score := score + 30
       ELSE IF receipt.remittance_reference CONTAINS customer reference THEN LET score := score + 20
       IF ABS(item.outstanding_amount - receipt.unapplied_amount) = 0 THEN LET score := score + 30
       ELSE IF ABS(item.outstanding_amount - receipt.unapplied_amount) <= amount_tolerance THEN
         LET score := score + 20
       IF ABS(item.due_date - receipt.value_date) <= date_window_days THEN LET score := score + 10
       APPEND {item, score} TO scored
  3. IF COUNT(scored) = 1 THEN LET scored[0].score := scored[0].score + 10
  4. LET referenced_total := SUM(item.outstanding_amount) FOR items IN references
     IF referenced_total = receipt.unapplied_amount THEN
       FOR EACH s IN scored WHERE s.item IS referenced: LET s.score := s.score + 10
  5. ORDER scored BY score DESC, item.due_date ASC
  6. LET remaining := receipt.unapplied_amount
     FOR EACH s IN scored WHERE s.score >= threshold AND remaining > 0:
       LET amount := MIN(remaining, s.item.outstanding_amount)
       APPEND {s.item, amount} TO applications
       LET remaining := remaining - amount
  7. FOR EACH s IN scored WHERE s.score < threshold:
       APPEND {s.item, s.score, "below threshold"} TO exceptions
  8. RETURN applications, exceptions, remaining

ERRORS:
  - ACR-E-009 if an application exceeds the item outstanding (defensive check)
  - ACR-E-049 if a candidate belongs to another customer

EXAMPLE:
  Receipt R-9001 = 30,000.00 USD, remittance references INV-1001 (12,000.00 open) and INV-1003
  (18,000.00 open), both due within 30 days of the value date.
  → each item: 50 (exact reference) + 30 (amount equals item outstanding) + 10 (date window)
    + 10 (referenced total equals receipt) = 100 → both applied; unapplied 0.00.

  Receipt R-9002 = 5,000.00 USD referencing INV-1005 with 4,980.00 open, tolerance 25.00.
  → 50 + 20 (difference 20.00 within tolerance) + 10 (date) + 10 (single candidate) = 90
  → applied 4,980.00; unapplied 20.00; receipt becomes PartiallyApplied.

  Receipt R-9003 = 10,000.00 USD, no reference, two candidates 6,000.00 and 4,000.00.
  → each: 0 (no reference) + 0 (amount does not equal or approximate the receipt) + 10 (date within
    window) + 0 (more than one candidate) = 10 → no application; both appear in the exception queue
    with the combined 6,000.00 + 4,000.00 portfolio offered as a suggested match.
```

### 5.4 ACR-ALG-004 — Apply a receipt and recognize realized exchange

```text
ALGORITHM ACR-ALG-004 — Apply a receipt and recognize realized exchange

INPUT:
  receipt: Receipt
  applications: list<{open_item: CustomerOpenItem, applied_amount: money, discount: money}>
  functional_currency: string(3)
OUTPUT:
  journal: JournalEntry per §7.6
  fx_total: money

PRECONDITIONS:
  - every applied_amount.currency = open_item.currency
  - applied_amount.amount <= open_item.outstanding_amount
  - SUM(applied_amount) <= receipt.unapplied_amount

POSTCONDITIONS:
  - SUM(journal debits) = SUM(journal credits) in functional currency
  - receipt.unapplied_amount decreases by the applied amounts
  - open items' settled and outstanding amounts change by the applied amounts
  - fx_total = SUM(application.fx_gain_loss)

STEPS:
  1. LET total_cash_functional := 0.00
     LET total_relieved := 0.00
     FOR EACH a IN applications:
       LET a.relieved := ROUND_HALF_UP(a.applied_amount.amount * a.open_item.initial_rate,
                                      MINOR_UNITS(functional_currency))
       IF a.applied_amount.currency = receipt.currency THEN
         LET a.cash := ROUND_HALF_UP(a.applied_amount.amount * receipt.exchange_rate,
                                     MINOR_UNITS(functional_currency))
       ELSE
         LET a.cash := ROUND_HALF_UP(CONVERT(a.applied_amount, a.applied_amount.currency,
                                     receipt.currency, SPOT, receipt.value_date).amount
                                     * receipt.exchange_rate, MINOR_UNITS(functional_currency))
       LET a.fx := a.cash - a.relieved - ROUND_HALF_UP(a.discount.amount * a.open_item.initial_rate,
                                                        MINOR_UNITS(functional_currency))
       LET total_cash_functional := total_cash_functional + a.cash
       LET total_relieved := total_relieved + a.relieved
  2. FOR EACH a IN applications:
       LET a.open_item.settled_amount := a.open_item.settled_amount + a.applied_amount
       LET a.open_item.outstanding_amount := a.open_item.outstanding_amount - a.applied_amount
       IF a.open_item.outstanding_amount = 0 THEN LET a.open_item.status := Settled
       ELSE LET a.open_item.status := PartiallySettled
       CREATE ReceiptApplication with status Active
  3. LET receipt.applied_amount := receipt.applied_amount + SUM(applied_amount)
     LET receipt.unapplied_amount := receipt.unapplied_amount - SUM(applied_amount)
     LET receipt.status := Applied WHEN unapplied_amount = 0 ELSE PartiallyApplied
  4. LET fx_total := total_cash_functional - total_relieved
  5. LET lines := []
     APPEND debit(line, AR_UNAPPLIED_CASH, total_cash_functional)      // cash consumed from holding
     APPEND credit(line, AR_TRADE, total_relieved)                     // receivable relieved
     IF fx_total > 0 THEN APPEND credit(line, FX_GAIN_REALIZED, fx_total)
     IF fx_total < 0 THEN APPEND debit(line, FX_LOSS_REALIZED, ABS(fx_total))
     LET residual := SUM(debits) - SUM(credits)
     IF residual <> 0 THEN APPEND line(ROUNDING, residual)
  6. POST journal with source_event_id = application batch id
  7. RETURN journal, fx_total

ERRORS:
  - ACR-E-009 when an application exceeds a limit
  - ACR-E-010 when the item and receipt currencies differ without cross-currency configuration
  - ACR-E-008 when the item is not open
  - ACR-E-024 when the ledger rejects the journal

EXAMPLE:
  Invoice INV-2001: 10,000.00 EUR at 1.0800 → 10,800.00 USD functional; receipt 4,000.00 EUR at
  1.1000 → 4,400.00 USD; apply 4,000.00 EUR.
  → relieved 4,000.00 × 1.0800 = 4,320.00; cash 4,000.00 × 1.1000 = 4,400.00; fx = +80.00
  → journal: Dr AR_UNAPPLIED_CASH 4,400.00; Cr AR_TRADE 4,320.00; Cr FX_GAIN_REALIZED 80.00.
  Remaining item: 6,000.00 EUR outstanding, carrying 6,480.00 USD.
  Later 6,000.00 EUR at 1.0600 → relieved 6,480.00, cash 6,360.00, fx = -120.00
  → journal: Dr AR_UNAPPLIED_CASH 6,360.00; Dr FX_LOSS_REALIZED 120.00; Cr AR_TRADE 6,480.00.
  Item net FX = +80.00 - 120.00 = -40.00 USD, matching 10,760.00 cash against 10,800.00 recognized.
```

### 5.5 ACR-ALG-005 — Short-payment disposition

```text
ALGORITHM ACR-ALG-005 — Short-payment disposition

INPUT:
  receipt_amount: money
  invoice_outstanding: money
  cited_deduction_reason: string(20) or null
  tolerance: money                         // configured, default 25.00 or 1% of invoice
  dispute_allowed: bool
OUTPUT:
  disposition: enum(FULL | PARTIAL | DEDUCTION | UNEXPLAINED)
  deduction_amount: money
  remaining_outstanding: money

PRECONDITIONS:
  - receipt_amount.amount > 0
  - invoice_outstanding.amount > 0

POSTCONDITIONS:
  - receipt_amount.amount + deduction_amount.amount + remaining_outstanding.amount
    = invoice_outstanding.amount
  - disposition = DEDUCTION implies a dispute exists with the cited reason

STEPS:
  1. LET shortfall := invoice_outstanding.amount - receipt_amount.amount
  2. IF shortfall = 0 THEN RETURN FULL, 0.00, 0.00
  3. IF shortfall < 0 THEN
       LET overpayment := ABS(shortfall)
       RETURN FULL with unapplied overpayment, 0.00, 0.00
  4. IF cited_deduction_reason EXISTS AND dispute_allowed THEN
       CREATE dispute for shortfall with cited reason
       RETURN DEDUCTION, shortfall, 0.00
  5. IF shortfall <= tolerance THEN
       CREATE dispute for shortfall with reason UNEXPLAINED_SHORT_PAY for controller review
       RETURN DEDUCTION, shortfall, 0.00
  6. RETURN UNEXPLAINED, 0.00, shortfall

ERRORS:
  - ACR-E-032 when a deduction reason is required but missing for a routed dispute
  - ACR-E-042 when the deduction exceeds the item's disputed capacity

EXAMPLE:
  Invoice 10,000.00 USD; receipt 9,700.00 USD citing DAMAGE 300.00
  → shortfall 300.00; reason present → DEDUCTION 300.00, remaining 0.00; invoice settled; dispute
    opened for 300.00 USD with reason DAMAGE.

  Invoice 10,000.00 USD; receipt 9,700.00 USD with no reason
  → shortfall 300.00 > tolerance 100.00 → UNEXPLAINED; invoice remains open for 300.00 USD and the
    receipt is reported in the daily short-pay list.

  Invoice 5,000.00 USD; receipt 4,990.00 USD with no reason, tolerance 25.00
  → shortfall 10.00 ≤ tolerance → DEDUCTION of 10.00 routed for review; invoice settled.
```

### 5.6 ACR-ALG-006 — Compute aging and reconcile to open items

```text
ALGORITHM ACR-ALG-006 — Compute aging and reconcile to open items

INPUT:
  as_of: date
  selection: {legal_entity_id, customer_ids[], currency}
  buckets: list<{name, from_days, to_days}>   // configured and validated contiguous
OUTPUT:
  aging: list<{customer_id, bucket, amount}>
  disputed: list<{customer_id, amount}>
  credit_balances: list<{customer_id, amount}>
  total_open: money

PRECONDITIONS:
  - buckets cover every positive age without gaps or overlaps
  - as_of is a valid business date

POSTCONDITIONS:
  - SUM(aging.amount) + SUM(disputed.amount) = SUM(open_item.outstanding_amount) for the selection
  - credit balances are reported separately and never reduce another customer's receivable

STEPS:
  1. LET items := open items FOR selection WHERE status IN (Open, PartiallySettled, Disputed)
  2. LET total_open := SUM(items.outstanding_amount)
  3. FOR EACH item IN items:
       LET days := as_of - item.due_date
       IF item.status = Disputed THEN
         APPEND {item.customer_id, item.outstanding_amount} TO disputed
       ELSE IF days <= 0 THEN
         APPEND {item.customer_id, "Current", item.outstanding_amount} TO aging
       ELSE
         LET b := FIRST bucket WHERE days >= b.from_days AND days <= b.to_days
         IF b NOT EXISTS THEN RAISE ACR-E-040
         APPEND {item.customer_id, b.name, item.outstanding_amount} TO aging
  4. LET credits := SUM(receipt.unapplied_amount) + SUM(customer_deposit.available_amount)
       FOR selection
  5. LET aged_total := SUM(aging.amount) + SUM(disputed.amount)
     IF aged_total <> total_open THEN RAISE ACR-E-024
  6. RETURN aging, disputed, credits, total_open

ERRORS:
  - ACR-E-040 when an age falls outside configured buckets
  - ACR-E-024 when the aged total does not equal the open-item total

EXAMPLE:
  as_of 2026-12-31; items: 10,000.00 due 2027-01-10 (days -10 → Current); 5,000.00 due 2026-12-20
  (11 days → 1–30); 7,000.00 due 2026-11-15 (46 days → 31–60); 3,000.00 due 2026-09-30 (92 days →
  91–180).
  → aging: 10,000.00 Current; 5,000.00 1–30; 7,000.00 31–60; 3,000.00 91–180; total 25,000.00.
  With a 2,000.00 disputed item, total_open becomes 27,000.00 and the disputed section shows 2,000.00.
```

### 5.7 ACR-ALG-007 — Determine the dunning level and fee

```text
ALGORITHM ACR-ALG-007 — Determine the dunning level and fee

INPUT:
  run_date: date
  items: list<CustomerOpenItem>            // status Open or PartiallySettled, same legal entity
  profiles: map<customer_id, DunningProfile>
  promise_index: map<open_item_id, PromiseToPay>
  dispute_index: map<open_item_id, Dispute>
  pdc_index: map<open_item_id, PDCRequest>
OUTPUT:
  notices: list<{customer_id, level, items[], fee_amount}>
  blocked: list<{open_item_id, reason}>

PRECONDITIONS:
  - run_date is not in the future
  - every profile's levels are contiguous and include the legal-referral level

POSTCONDITIONS:
  - every dunned item is overdue on run_date
  - fee_amount = SUM of level fees for items whose level increased, once per level
  - no disputed or promised item appears in a notice

STEPS:
  1. FOR EACH item IN items:
       IF item.status = Disputed OR dispute_index[item] EXISTS THEN
         APPEND {item, "DISPUTE"} TO blocked; CONTINUE
       IF promise_index[item] EXISTS AND promise_index[item].status = Active
          AND promise_index[item].promised_date >= run_date THEN
         APPEND {item, "PROMISE"} TO blocked; CONTINUE
       IF item.dunning_block_reason IN (LEGAL, HOLD, INSOLVENCY) THEN
         APPEND {item, item.dunning_block_reason} TO blocked; CONTINUE
       IF pdc_index[item] EXISTS AND pdc_index[item].status = Registered
          AND pdc_index[item].maturity_date > run_date THEN
         APPEND {item, "PDC_PENDING"} TO blocked; CONTINUE
       LET profile := profiles[item.customer_id]
       LET days := run_date - item.due_date - profile.levels[item.dunning_level].grace_days
       IF days <= 0 THEN APPEND {item, "NOT_OVERDUE"} TO blocked; CONTINUE
       IF item.outstanding_amount < profile.minimum_dunning_amount THEN
         APPEND {item, "BELOW_MINIMUM"} TO blocked; CONTINUE
       LET level := MAX(level IN profile.levels WHERE level.min_days_overdue <= days)
       LET fee := 0.00
       IF level.level > item.dunning_level THEN LET fee := level.fee_amount
       APPEND {customer_id: item.customer_id, level: level.level, item, fee} TO candidate
  2. GROUP candidate BY customer_id, level
     FOR EACH group:
       LET notice := {customer_id, level, items: group.items,
                      fee_amount: SUM(item.fee) for fees > 0}
       APPEND notice TO notices
  3. FOR EACH notice: IF notice.fee_amount > 0 THEN POST fee journal and create fee open items
  4. FOR EACH item IN notices.items:
       LET item.dunning_level := notice.level
       LET item.last_dunning_date := run_date
  5. RETURN notices, blocked

ERRORS:
  - ACR-E-040 when a profile's levels are invalid
  - ACR-E-018 when an item carries an unreleased dunning block

EXAMPLE:
  Run 2026-12-31; invoice INV-3001 12,000.00 USD due 2026-11-15; profile levels: 1 = 1–14 days
  (fee 0.00), 2 = 15–30 (25.00), 3 = 31–60 (50.00), 4 = 61–90 (100.00), 5 = 91+ (150.00);
  item.dunning_level = 2 from a run on 2026-12-01 (16 days overdue).
  → days = 46 → level 3; 3 > 2 → fee 50.00; notice at level 3 for 12,000.00 + 50.00 fee.
  → cumulative fees charged to the item: 25.00 (level 2) + 50.00 (level 3) = 75.00.
```

### 5.8 ACR-ALG-008 — Accrue late-payment interest

```text
ALGORITHM ACR-ALG-008 — Accrue late-payment interest

INPUT:
  period_from, period_to: date
  items: list<CustomerOpenItem>
  policy: {reference_rate, margin_points, day_count_basis, grace_days, min_charge, cap_rate}
OUTPUT:
  charges: list<InterestCharge>
  skipped: list<{open_item_id, reason}>

PRECONDITIONS:
  - period_to > period_from
  - policy.reference_rate >= 0

POSTCONDITIONS:
  - for each charge: days > 0 and amount >= policy.min_charge
  - no charge is calculated on an item in status Disputed or WrittenOff
  - interest is not added to the principal used for the next period

STEPS:
  1. FOR EACH item IN items:
       IF item.status IN (Disputed, WrittenOff, Settled, Closed) THEN
         APPEND {item, "NOT_CHARGEABLE"} TO skipped; CONTINUE
       LET start := MAX(period_from, item.due_date + policy.grace_days + 1 day)
       LET days := period_to - start + 1
       IF days <= 0 THEN APPEND {item, "IN_GRACE"} TO skipped; CONTINUE
       LET rate := MIN(policy.reference_rate + policy.margin_points, policy.cap_rate)
       LET principal := item.outstanding_amount
       LET amount := ROUND_HALF_UP(principal * rate * days / policy.day_count_basis,
                                   MINOR_UNITS(principal.currency))
       IF amount < policy.min_charge THEN
         APPEND {item, "BELOW_MIN_CHARGE"} TO skipped; CONTINUE
       CREATE InterestCharge{principal, rate, days, amount, status: Calculated}
       APPEND charge TO charges
  2. POST charges to interest income and create interest open items with due date period_to + 7 days
  3. RETURN charges, skipped

ERRORS:
  - ACR-E-019 when a waiver is recorded without approval
  - ACR-E-047 when the configured rate is below the permitted minimum

EXAMPLE:
  principal 12,000.00 USD; due 2026-11-15; period_to 2026-12-31; reference 4.25%, margin 8.00 points,
  365-day basis, no grace.
  → start 2026-11-16; days = 46; rate 12.25%
  → 12,000.00 × 0.1225 × 46 / 365 = 185.2603 → 185.26 USD.
  With a 5-day grace: start 2026-11-21; days = 41 → 12,000.00 × 0.1225 × 41 / 365 = 165.1233
  → 165.12 USD.
```

### 5.9 ACR-ALG-009 — Provision run and write-off eligibility

```text
ALGORITHM ACR-ALG-009 — Provision run and write-off eligibility

INPUT:
  as_of: date
  bucket_balances: map<bucket, money>      // from ACR-ALG-006
  bucket_rates: map<bucket, decimal(5,4)>
  specific_provisions: list<{customer_id, open_item_id, amount}>
  existing_allowance: money
  write_off_candidates: list<{open_item_id, reason_code, days_overdue, gross_amount, tax_rate}>
OUTPUT:
  provision_movement: money
  write_off_plan: list<{open_item_id, net_portion, tax_portion, provision_applied, expense}>

PRECONDITIONS:
  - every bucket with a non-zero balance has a rate
  - existing_allowance >= 0

POSTCONDITIONS:
  - required_allowance = SUM(bucket_balance × rate) + SUM(specific_provisions)
  - provision_movement = required_allowance - existing_allowance
  - for every planned write-off: net_portion + tax_portion = gross_amount
  - provision_applied + expense = net_portion

STEPS:
  1. LET required := 0.00
     FOR EACH bucket IN bucket_balances WHERE balance > 0:
       IF bucket_rates[bucket] NOT EXISTS THEN RAISE ACR-E-025
       LET required := required + ROUND_HALF_UP(balance * rate, MINOR_UNITS(functional_currency))
     LET required := required + SUM(specific_provisions.amount)
  2. LET movement := required - existing_allowance
     IF movement > 0 THEN POST Dr AR_BAD_DEBT_EXPENSE / Cr AR_BAD_DEBT_ALLOWANCE movement
     IF movement < 0 THEN POST Dr AR_BAD_DEBT_ALLOWANCE / Cr AR_BAD_DEBT_EXPENSE ABS(movement)
  3. FOR EACH w IN write_off_candidates:
       IF w.reason_code = UNCOLLECTIBLE AND w.days_overdue < 90 THEN
         APPEND {w, "NOT_ELIGIBLE"} TO rejected; CONTINUE
       LET relief_allowed := policy.tax_relief_enabled
                            AND w.days_overdue >= policy.tax_relief_min_days
       IF relief_allowed AND w.tax_rate > 0 THEN
         LET tax := ROUND_HALF_UP(w.gross_amount * w.tax_rate / (1 + w.tax_rate),
                                  MINOR_UNITS(currency))
       ELSE LET tax := 0.00
       LET net := w.gross_amount - tax
       LET applied := MIN(specific_provision_for(w), net)
       LET expense := net - applied
       APPEND {w.open_item_id, net, tax, applied, expense} TO write_off_plan
  4. RETURN movement, write_off_plan

ERRORS:
  - ACR-E-025 when a bucket rate is missing
  - ACR-E-015 when a planned write-off exceeds the item outstanding

EXAMPLE:
  bucket balances 500,000.00 / 200,000.00 / 120,000.00 / 80,000.00 / 60,000.00 / 40,000.00 USD at
  0.5% / 2% / 5% / 15% / 40% / 80% → required 80,500.00; existing 62,300.00 → movement 18,200.00
  charge.

  Write-off candidate: 8,000.00 USD gross including 5% tax, 210 days overdue, relief from 180 days,
  no specific provision → tax 8,000.00 × 0.05 / 1.05 = 380.95; net 7,619.05; applied 0.00;
  expense 7,619.05; total debits 7,619.05 + 380.95 = 8,000.00 = credit to the receivable.
```

### 5.10 ACR-ALG-010 — Refund eligibility and credit balance

```text
ALGORITHM ACR-ALG-010 — Refund eligibility and credit balance

INPUT:
  customer_id, legal_entity_id, currency
  requested_amount: money
  method: enum(TRANSFER|CHEQUE|CARD_REVERSAL|CASH)
OUTPUT:
  allocation: list<{source_type, source_id, amount}>
  approved: bool
  reason: string

PRECONDITIONS:
  - requested_amount.amount > 0
  - requested_amount.currency = the customer's credit balance currency

POSTCONDITIONS:
  - SUM(allocation.amount) = requested_amount
  - no source is reduced below zero
  - the refund method is valid for every source used

STEPS:
  1. LET sources := []
     APPEND unapplied receipts (Available) FOR customer
     APPEND customer deposits (Available) FOR customer
     APPEND on-account credit notes (unapplied) FOR customer
     APPEND open overpayments FOR customer
  2. LET committed := SUM(refund.amount) FOR refunds IN (Submitted, Approved)
     LET available := SUM(sources.available_amount) - committed
  3. IF requested_amount > available THEN RAISE ACR-E-017
  4. ORDER sources BY source_priority (unapplied cash, overpayment, deposit, credit note),
     then by value_date ASC
  5. LET remaining := requested_amount
     FOR EACH s IN sources WHILE remaining > 0:
       LET amount := MIN(remaining, s.available_amount)
       APPEND {s.type, s.id, amount} TO allocation
       LET remaining := remaining - amount
  6. FOR EACH a IN allocation:
       IF NOT METHOD_VALID(a.source_type, method) THEN RAISE ACR-E-043
  7. IF requested_amount >= policy.refund_approval_threshold THEN REQUIRE ACR Manager approval
  8. POST Dr source purposes / Cr bank or cash purpose for the allocated amounts
  9. RETURN allocation, TRUE, "refundable"

ERRORS:
  - ACR-E-017 when the request exceeds available credit
  - ACR-E-043 when the method is invalid for a source
  - ACR-E-016 when approval is required and missing

EXAMPLE:
  Customer C-3001, USD: unapplied cash 3,000.00; deposit available 2,000.00; no credit notes.
  Requested refund 5,000.00 by TRANSFER, threshold 10,000.00.
  → allocation: unapplied cash 3,000.00 + deposit 2,000.00; approved without manager approval.
  → journal: Dr AR_UNAPPLIED_CASH 3,000.00; Dr AR_DEPOSIT 2,000.00; Cr BANK_MAIN 5,000.00.
  A request for 6,000.00 would be rejected with ACR-E-017.
```

---

## 6. End-to-End Processes

Each process lists the actors, the trigger, the numbered business steps, the accounting and event
consequences, and the exceptional paths. Processes are business sequences; the module does not require
the steps to be executed in one session or by one actor.

### 6.1 ACR-PROC-001 — Invoice to cash

- **Purpose:** Convert a delivered sale or a service period into a receivable and collect it.
- **Actors:** Sales Representative, ACR Specialist, Credit Controller, Customer, Treasurer.
- **Trigger:** A delivery, a contract milestone, a recurring billing date, or a direct billing request.
- **Steps:**
  1. The billing source supplies the customer, lines, quantities, amounts, currency, and references.
  2. The ACR Specialist captures the invoice; the module determines tax, withholding, revenue accounts,
     and any deferred schedule (ACR-FR-001 to ACR-FR-012).
  3. The module evaluates credit exposure and either approves or holds the invoice (ACR-FR-016,
     ACR-ALG-002).
  4. An authorized approver approves; the module posts the invoice and creates open items
     (ACR-FR-001, §7.6 template PT-01) and publishes `evt.acr.invoice.posted`.
  5. The customer receives the invoice and later the statement (ACR-FR-054).
  6. The customer remits; the ACR Specialist records the receipt and posts it to unapplied cash
     (ACR-FR-020, PT-04), publishing `evt.acr.receipt.posted`.
  7. The module auto-matches or the ACR Specialist applies the receipt (ACR-FR-024, ACR-FR-025,
     ACR-ALG-003, ACR-ALG-004), publishing `evt.acr.receipt.applied` and posting PT-05 with any realized
     exchange difference.
  8. The open item becomes `Settled`; dunning, interest, and promises stop for it (ACR-BR-054).
  9. Any shortfall, overpayment, or deduction follows ACR-FR-027 and ACR-PROC-004.
- **Accounting:** PT-01 at invoice posting; PT-04 and PT-05 at receipt and application.
- **Exceptions:** credit hold (ACR-FR-016), missing rate (ACR-E-007), closed period (ACR-E-003),
  unidentified receipt (ACR-FR-022), duplicate receipt (ACR-E-012).

### 6.2 ACR-PROC-002 — Credit assessment and hold resolution

- **Purpose:** Decide how much credit to grant, monitor it, and resolve breaches deliberately.
- **Actors:** Credit Controller, ACR Manager, Sales Representative, Treasurer, Credit Bureau (optional).
- **Trigger:** A new customer, a limit request, a scheduled review, an exposure breach, or a bureau
  alert.
- **Steps:**
  1. The Credit Controller creates or updates the credit profile with a proposed limit and risk
     category (ACR-FR-014).
  2. The module computes exposure from receivables, open orders, unapplied cash, and deposits
     (ACR-FR-015, ACR-ALG-002).
  3. Where enabled, the module requests a bureau report and records it with the review (ACR-FR-017).
  4. The Credit Controller records a review decision; increases, decreases, and blocks require
     ACR Manager approval (ACR-FR-017).
  5. At each invoice approval, the module repeats the exposure check and holds on breach
     (ACR-FR-016).
  6. A held invoice is released by payment, by a limit change, or by a recorded override with an
     expiry date (ACR-FR-019).
  7. Reviews recur at the profile's frequency; an overdue review holds new invoices (ACR-BR-023).
- **Accounting:** none; credit decisions produce no journal.
- **Exceptions:** stale exposure data (ACR-FR-015 criterion 2), exhausted limit (ACR-E-004), unauthorized
  override (ACR-E-016).

### 6.3 ACR-PROC-003 — Dunning and collection escalation

- **Purpose:** Pursue overdue receivables on a defined, auditable escalation path.
- **Actors:** Collections Analyst, ACR Manager, Sales Representative, Customer, legal counsel.
- **Trigger:** A scheduled dunning run, a collection case opening, or a broken promise.
- **Steps:**
  1. The Collections Analyst selects the profile, run date, and minimum criteria; the module proposes
     items and levels (ACR-FR-034, ACR-ALG-007).
  2. The module excludes disputed, promised, legally blocked, held, below-minimum, and not-yet-overdue
     items (ACR-BR-047).
  3. The run issues notices per customer and level and charges any level fee once (ACR-FR-035).
  4. The customer responds by paying, promising, disputing, or not responding.
  5. A payment settles the item and stops dunning; a promise suppresses dunning until its date
     (ACR-FR-036); a dispute freezes dunning (ACR-FR-039); silence escalates the level at the next run.
  6. A broken promise resumes dunning at the level the item would otherwise have reached and may
     escalate the case (ACR-FR-037).
  7. Cases above the legal threshold may be referred to legal with ACR Manager approval (ACR-FR-038);
     referral stops dunning.
  8. Uncollectible balances are recommended for write-off (ACR-PROC-005).
- **Accounting:** PT-12 for dunning fees; PT-11 for interest when the profile charges it; PT-05 for
  subsequent payments.
- **Exceptions:** missing profile (ACR-E-040), blocked item (ACR-E-018), legal threshold not met
  (ACR-E-041).

### 6.4 ACR-PROC-004 — Dispute to resolution

- **Purpose:** Resolve customer objections without losing the receivable or the relationship.
- **Actors:** Customer, ACR Specialist, Sales Representative, ACR Manager, Collections Analyst.
- **Trigger:** A customer objection, a short-payment deduction, or an internal quality notification.
- **Steps:**
  1. The ACR Specialist records the dispute against the open item with amount, reason, and evidence
     (ACR-FR-039).
  2. The module freezes dunning for the item and starts dispute aging (ACR-BR-056).
  3. Sales and ACR investigate; the customer provides supporting evidence.
  4. The ACR Manager records the outcome: accepted, partially accepted, or rejected (ACR-FR-040).
  5. Accepted portions are settled by a credit note, a write-off, or a rebill; rejected portions
     return to normal aging from the original due date (ACR-BR-058).
  6. The dispute closes; dunning resumes on any remaining balance (ACR-FR-040).
  7. Open disputes are reviewed at period close and reported by age and reason (ACR-RPT-010).
- **Accounting:** PT-02 for credit notes; PT-07 for write-offs; otherwise none.
- **Exceptions:** dispute larger than the item (ACR-E-042), resolution without a document (ACR-E-016).

### 6.5 ACR-PROC-005 — Provision, write-off, and recovery

- **Purpose:** Measure expected credit losses, remove uncollectible balances, and recognize recoveries.
- **Actors:** ACR Manager, Tax Accountant, Collections Analyst, Auditor.
- **Trigger:** Period-end provision run, a collection recommendation, or a receipt against a
  written-off balance.
- **Steps:**
  1. At period close the module ages receivables and applies the provision matrix plus specific
     provisions (ACR-FR-041, ACR-ALG-009).
  2. The movement against the existing allowance is posted (PT-08).
  3. For an uncollectible item the Collections Analyst prepares a write-off with reason and evidence
     (ACR-FR-042).
  4. Approval follows the amount matrix and segregation of duties (ACR-BR-060).
  5. The module posts the write-off, applying the specific provision, the remaining net amount to
     expense, and any permitted tax relief (PT-07), and publishes
     `evt.acr.invoice.written_off`.
  6. A later receipt against the written-off balance is recorded as a recovery (ACR-FR-043, PT-09).
  7. Provision, write-off, and recovery are reported and reconciled at close (ACR-RPT-011).
- **Accounting:** PT-08, PT-07, PT-09.
- **Exceptions:** missing provision rate (ACR-E-025), write-off above outstanding (ACR-E-015),
  approval missing (ACR-E-016).

### 6.6 ACR-PROC-006 — Post-dated cheque receipt lifecycle

- **Purpose:** Accept a future-dated cheque as a collection instrument without treating it as cash
  before it clears.
- **Actors:** ACR Specialist, Collections Analyst, PDC custodian (external role), Customer.
- **Trigger:** A customer delivers a cheque dated in the future.
- **Steps:**
  1. The ACR Specialist records the cheque details and requests registration (ACR-FR-048).
  2. The cheque register takes custody, assigns a cheque reference, and reports `Registered`.
  3. The module links the request to the open items and suppresses dunning until maturity
     (ACR-BR-047).
  4. At maturity the register deposits and clears the cheque; the module receives a `cleared` event,
     creates a receipt, and applies it (ACR-FR-048).
  5. If the cheque bounces, the module reinstates the receivable, reverses any application, resumes
     dunning with a bounce reason, and records the replacement if one is provided (ACR-FR-049).
  6. Any bank charge is recorded by the bank domain, not by this module (ACR-BR-073 note).
- **Accounting:** PT-15 according to the application basis (`AT_RECEIPT`, `AT_DEPOSIT`, or
  `AT_CLEARANCE`). PDC posts the bank leg; ACR posts only its receivable and clearing sides.
- **Exceptions:** duplicate cheque (ACR-E-044), invalid maturity date (ACR-E-020), registration rejected
  by the register (ACR-FR-048 criterion 1 failure path).

### 6.7 ACR-PROC-007 — Period-end receivables close

- **Purpose:** Produce a complete, reconciled, signed-off receivables subledger for the period.
- **Actors:** ACR Manager, ACR Specialist, Collections Analyst, Auditor, GNL accountant.
- **Trigger:** The scheduled period close.
- **Steps:**
  1. Cut off invoice, credit-note, and receipt capture for the period after the announced deadline.
  2. Clear the posting queue: every document is posted, cancelled, or deferred with a reason.
  3. Complete applications and identify or escalate all unidentified receipts (ACR-FR-022).
  4. Run dunning for the period and record promises and disputes (ACR-FR-034).
  5. Run interest accrual and the provision calculation (ACR-FR-044, ACR-FR-041).
  6. Reconcile open-item totals by control purpose to the ledger balances and explain any difference
     (ACR-FR-055).
  7. Review the aging, the statement run, and the unapplied cash position (ACR-RPT-001, ACR-RPT-002,
     ACR-RPT-005).
  8. Record the close result with actor, time, difference, and evidence; hand the result to the
     ledger close (ACR-FR-055).
  9. Post-close adjustments are permitted only through an authorized adjustment period and are
     disclosed.
- **Accounting:** PT-08 provision; PT-11 interest; any late adjustments through the standard
  templates.
- **Exceptions:** unposted journals (ACR-E-046), reconciliation break (ACR-E-024), statements for a
  closed period (ACR-E-023).

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: GNL; their contracts are defined in §7.2. Optional peers: MCR, CSB, PDC,
ACP, an external tax service, and a credit bureau; their contracts are defined in §7.3 and their
degraded modes are defined in §7.7.

#### 7.1.1 Data ownership

| Data | Ownership in this specification | This module's rights |
|---|---|---|
| Customer invoice, credit note, debit note | ACR | Create, read, reverse |
| Invoice line, tax line, withholding line | ACR | Create, read |
| Receipt, receipt application | ACR | Create, read, reverse |
| Customer open item | ACR | Create, read, settle, write off, close |
| Credit profile, credit review, credit override | ACR | Create, read, update |
| Installment plan, revenue schedule | ACR | Create, read, complete |
| Dunning profile, dunning run, dunning letter | ACR | Create, read, cancel |
| Collection case, promise to pay, dispute | ACR | Create, read, update, close |
| Write-off, refund, customer deposit, interest charge | ACR | Create, read, post, reverse |
| PDC request | ACR (request) and PDC (instrument) | Create request, read status |
| Customer statement | ACR | Generate, read, record confirmation |
| Customer master, payment terms, tax codes | External (views in §2.2) | Read and snapshot only |
| Currency, exchange rates | MCR | Read and snapshot only |
| Ledger, chart of accounts, periods, journals | GNL | Submit journals, read acceptance |
| Bank and cash accounts, statements, reconciliation | CSB | Read account view, request deposit confirmation |
| Cheque register, custody, clearing, dishonour | PDC | Request registration, read status |
| Supplier open items and payables | ACP | Read through a confirmed netting view |
| Sales orders and deliveries | External order management | Read only |

This module never writes another party's records. Every cross-boundary change is a request defined in
§7.2 or §7.3, or a consumed event defined in §7.5.

#### 7.1.2 Boundary with the general ledger

The ledger owns accounts, periods, journals, and balances. This module owns the accounting
consequence of its documents and emits one journal per business event per ledger, identified by
`source_event_id`. The ledger accepts or rejects; it does not recalculate ACR amounts. A rejected
journal leaves the ACR document unposted and correctable. The ledger never initiates customer
documents; it may report a period status change that this module consumes.

#### 7.1.3 Boundary with Cash and Bank

- **ACR owns** the customer receipt: the fact that value was received, from which customer, by which
  method, the application to open items, and the resulting receivable movement.
- **CSB owns** the bank and cash account, the bank credit confirmation, the deposit date evidence, bank
  charges, bank interest, and bank reconciliation.
- **Posting split:** ACR posts the receipt journal, including the debit to the bank or cash account
  purpose, exactly once per receipt. CSB does not re-post that receipt. CSB posts only bank charges,
  bank interest, corrections, and reconciliation adjustments on its own account. This keeps "one
  source, one journal" true and avoids double counting.
- **Confirmation:** when CSB is enabled, ACR sends the receipt details to CSB for deposit/credit
  confirmation and stores the confirmation reference and confirmed value date. ACR never waits for CSB
  to post the cash entry before making a receipt applicable, unless the configuration requires bank
  confirmation before application.
- **Manual mode:** when CSB is absent, the ACR Specialist records the bank credit confirmation as a
  manual deposit confirmation on the receipt, with the confirming actor and date (§7.7).

#### 7.1.4 Boundary with Post-Dated Cheques

- **ACR owns** the customer receivable and the decision to apply a cheque to specific open items.
- **PDC owns** the instrument: registration, custody, maturity, deposit, clearing, dishonour,
  endorsement, discounting, replacement, and stop payment.
- **Request:** ACR sends the instrument details and the open items to PDC as a registration request,
  and receives a cheque identifier and status.
- **Settlement:** PDC owns the bank leg of cheque clearing. Under the default `AT_CLEARANCE` basis, ACR
  recognizes the receipt when PDC reports the cheque cleared and posts
  `Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE`; PDC posts `Dr BANK_MAIN / Cr PDC_RECEIVED_CLEARING` for
  the same cheque. Under `AT_DEPOSIT`, ACR posts `Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE` when PDC
  reports the deposit; PDC posts the bank leg at clearing. Under `AT_RECEIPT`, ACR posts
  `Dr PDC_CHEQUE_IN_HAND / Cr AR_TRADE` at registration; PDC posts the deposit and clearing movements,
  and ACR posts no further entry at clearing. When PDC is absent, ACR posts the bank leg itself
  (`Dr BANK_MAIN / Cr AR_TRADE`) and uses `AR_CHEQUES_IN_COLLECTION` for its own cheque tracking. ACR
  and PDC never both post the bank leg for the same cheque.
- **Bounce:** ACR consumes the bounce event, reinstates the receivable, and reverses any application
  made on the strength of the cheque. If the cheque had cleared, ACR posts
  `Dr AR_TRADE / Cr PDC_DISHONOURED`; if it had not cleared under `AT_RECEIPT`, ACR posts
  `Dr AR_TRADE / Cr PDC_CHEQUE_IN_HAND`. PDC reverses its own bank and clearing entries. Bank charges
  arising from the bounce are recorded by the bank domain (CSB), not by ACR.

#### 7.1.5 Boundary with Accounts Payable

ACR never reads supplier invoices directly and never posts to an ACP control account. For netting, ACR
requests a confirmed payable balance for the same business partner and legal entity, proposes the
offset, and posts only its own side to `AR_NETTING_CLEARING`. ACP posts its mirror side. The clearing
account must net to zero per partner and cycle; a residual is a reconciliation break owned jointly.

#### 7.1.6 Boundary with MultiCurrency

MCR owns currency master data, rate types, rate publication, revaluation, and translation. ACR reads the
rate effective on the posting or value date, snapshots it, computes realized differences on
application, and reports open-item exposure for revaluation. ACR never posts unrealized revaluation or
translation; it consumes the revaluation result only as reporting information.

#### 7.1.7 Boundary with the external tax service and credit bureau

The tax service, when enabled, determines tax treatment and amounts; ACR records the service result and
the determination source, and posts what the service returns. The credit bureau supplies a credit
report used as evidence in a credit review; ACR stores the report reference, score, and adverse flags
and never treats the bureau's recommendation as an automatic decision. Both services are optional and
have local fallbacks (§7.7).

### 7.2 Required Inbound Interfaces

The required peer contract with GNL is bidirectional. It is grouped here because acceptance of this
module depends on both directions: the journal request must be accepted, and the period inquiry must
return a valid posting window. The journal request is described first.

#### EXT-ACR-GNL-01 — Post a journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request (ACR → GNL), synchronous acceptance with a stored result.
- **Dependency:** Required.
- **Owner:** GNL module; GNL validates and accepts journals. ACR owns the journal content.
- **Purpose:** Record the accounting consequence of every ACR business event exactly once.
- **Trigger:** A document, application, write-off, provision, interest, refund, deposit, or netting
  event reaches its posting point.
- **Request:** `JournalEntry` as defined in §7.6.1, including `source_module` = `ACR`,
  `source_document_type`, `source_document_id`, `source_event_id`, functional and transaction
  currency amounts, and one or more lines each carrying an `account_purpose`.
- **Response:**

```json
{
  "journal_id": "uuid",
  "status": "Posted",
  "ledger_id": "uuid",
  "period_id": "uuid",
  "posting_date": "2026-12-31",
  "accepted_at": "2026-12-31T18:04:12+04:00",
  "replayed": false
}
```

- **Success result:** Journal accepted with status `Posted` and a `journal_id`; ACR stores the
  identifier on the source document.
- **Business errors (GNL published catalogue):** GNL-E-009 period does not accept the posting; GNL-E-001
  journal not balanced; GNL-E-002 account or ledger configuration invalid; GNL-E-004 duplicate
  `source_event_id` with different content; GNL-E-005 account purpose not mapped; GNL-E-008 required
  dimension missing. The peer-owned codes are defined in the local mapping below so this
  specification remains self-contained.

  | GNL error | Meaning ACR relies on | ACR handling |
  |---|---|---|
  | GNL-E-001 | Journal is unbalanced or incomplete | Reject submission; correct the lines or amounts. |
  | GNL-E-002 | Ledger, account, or purpose configuration is invalid or unknown | Correct the account mapping and resubmit. |
  | GNL-E-004 | Same source event replayed with different content | Do not retry; investigate the conflicting content. |
  | GNL-E-005 | Account purpose is not mapped in the ledger | Correct the purpose mapping; no partial posting. |
  | GNL-E-008 | A required dimension is missing or invalid | Supply the dimension and resubmit. |
  | GNL-E-009 | Period or ledger does not accept the posting | Change the posting date or obtain reopen authority. |
- **Idempotency:** `source_event_id` is unique per ledger. A replay with the same `source_event_id`
  and identical content returns the original `journal_id` with `replayed = true` and posts nothing. A
  replay with different content is rejected with GNL-E-004.
- **Timing:** Before the ACR document is reported as posted. If GNL rejects, the ACR document remains
  `Approved` (or the settlement remains `Calculated`), the error is retained with the document, and
  the actor is told which correction is required.
- **Ordering:** Journals for one `source_document_id` are submitted in business sequence; a reversal is
  submitted only after the original is accepted.
- **Standalone stub:** Accept any journal whose debits equal credits in functional currency, whose
  `account_purpose` values exist in a stub purpose table, and whose `posting_date` falls in a stub
  period not marked closed. Reject duplicates by `source_event_id` and unbalanced journals. Return a
  deterministic `journal_id` derived from `source_event_id` so replays are stable.
- **Data ownership:** GNL may store the whole journal as submitted. GNL must not assume that ACR amounts
  can be recalculated from ACR documents, and must not alter line amounts. ACR must not assume that
  acceptance implies period closure or reporting.
- **Conformance scenarios:**
  1. Balanced journal in an open period → accepted once with `journal_id`; a replay returns the same
     `journal_id` and `replayed = true`, and no second journal exists.
  2. Journal dated in a `Closed` period → rejected with GNL-E-009; the ACR document stays `Approved`,
     no open item is created, and the error is visible on the document.
  3. Journal whose debits do not equal credits → rejected with GNL-E-001; nothing is partially posted.
  4. Journal using an account purpose not mapped for the ledger → rejected with GNL-E-005; ACR reports
     ACR-E-024 and retains the correction context.

#### EXT-ACR-GNL-02 — Validate period and account mapping (v1.0.0)

- **Direction:** Outbound inquiry (ACR → GNL), inbound response.
- **Dependency:** Required.
- **Owner:** GNL module.
- **Purpose:** Confirm before capture or posting that the posting date's period accepts postings and
  that every account purpose used by the document resolves to a valid account with its required
  dimensions.
- **Trigger:** Document submission, posting attempt, and period-close validation.
- **Request:**

```json
{
  "ledger_id": "uuid",
  "posting_date": "2026-12-31",
  "account_purposes": ["AR_TRADE", "AR_REVENUE", "AR_OUTPUT_TAX"],
  "dimensions": {"cost_center": "CC-100", "project": null}
}
```

- **Response:**

```json
{
  "period_id": "uuid",
  "period_status": "Open",
  "adjustment_allowed": false,
  "accounts": [
    {"account_purpose": "AR_TRADE", "account_code": "120100", "valid": true,
     "required_dimensions": ["cost_center"]},
    {"account_purpose": "AR_REVENUE", "account_code": "410200", "valid": true,
     "required_dimensions": []}
  ],
  "validated_at": "2026-12-31T17:58:03+04:00"
}
```

- **Success result:** All requested purposes are valid and the period accepts postings.
- **Business errors (GNL published catalogue):** GNL-E-009 period does not accept the posting;
  GNL-E-005 purpose not mapped; GNL-E-008 required dimension missing.
- **Idempotency:** Read-only inquiry; repeating it has no effect.
- **Timing:** Called before capture submission and again before each posting attempt; the result is
  never cached beyond the transaction.
- **Standalone stub:** Return an `Open` stub period for any date inside the stub calendar and a valid
  account for every purpose in a fixed stub purpose table; return `Closed` for dates before the stub
  calendar start.
- **Data ownership:** GNL owns the response; ACR stores only the validation result and timestamp with
  the document, not the chart of accounts.
- **Conformance scenarios:**
  1. Open period and valid purposes → response `Open` with all accounts valid; ACR proceeds.
  2. Closed period → `period_status = Closed`; ACR blocks posting with ACR-E-003 and no journal is sent.
  3. Missing required dimension → GNL returns GNL-E-008; ACR rejects submission with ACR-E-047 before any
     journal is created.

### 7.3 Provided Outbound Interfaces

Each interface below is optional. Every one has a stub and a degraded mode. The direction shown is the
direction of the primary request.

#### EXT-ACR-MCR-01 — Look up an exchange rate (v1.0.0)

- **Direction:** Outbound request (ACR → MCR).
- **Dependency:** Optional.
- **Owner:** MCR module.
- **Purpose:** Obtain the rate that converts a document or receipt currency into the ledger functional
  currency for a stated rate type and date.
- **Trigger:** Document capture, posting, application, and refund.
- **Request:** `{"from_currency": "EUR", "to_currency": "USD", "rate_type": "SPOT",
  "effective_date": "2026-11-01"}`
- **Response:** `{"from_currency": "EUR", "to_currency": "USD", "rate_type": "SPOT",
  "effective_date": "2026-11-01", "rate": "1.080000000000", "source": "CENTRAL_BANK",
  "status": "Published"}`
- **Success result:** A published rate greater than zero, with its type, effective date, and source.
- **Business errors (MCR published catalogue):** MCR-E-004 no eligible rate for the pair, type, and
  date; MCR-E-006 rate not approved or published; MCR-E-014 no direct, inverse, or triangulated path.
- **Idempotency:** Read-only; repeating has no effect.
- **Timing:** Immediately before posting or application; the returned rate is snapshotted.
- **Standalone stub:** A fixed rate table with at least EUR/USD 1.0800, GBP/USD 1.2500, and
  USD/AED 3.6725, plus any rate entered manually by an authorized actor. Returns MCR-E-004 when no
  entry exists.
- **Data ownership:** MCR owns rates. ACR stores the rate, type, date, and source as a snapshot and does
  not maintain a parallel rate master.
- **Conformance scenarios:**
  1. EUR/USD on 2026-11-01 → rate 1.0800 returned; ACR posts 10,000.00 EUR as 10,800.00 USD.
  2. Pair with no published rate and manual rates disabled → MCR-E-004; ACR rejects posting with
     ACR-E-007.
  3. Unapproved rate → MCR-E-006; ACR rejects posting and states that the rate is not published, not missing.

#### EXT-ACR-MCR-02 — Provide open-item exposure for revaluation (v1.0.0)

- **Direction:** Outbound (ACR → MCR), ACR supplies; MCR consumes.
- **Dependency:** Optional.
- **Owner:** ACR owns the open items; MCR owns the revaluation run.
- **Purpose:** Give MCR the open monetary items and their initial rates so that unrealized revaluation
  and disclosure can be computed without reading ACR data directly.
- **Trigger:** MCR requests an exposure extract for an as-of date, or the ACR period close completes.
- **Request:** `{"legal_entity_id": "uuid", "as_of": "2026-12-31", "currency": "EUR",
  "open_items": [{"open_item_id": "uuid", "customer_id": "uuid", "outstanding_amount": "6000.00",
  "currency": "EUR", "initial_rate": "1.080000000000", "due_date": "2026-12-20",
  "control_account_purpose": "AR_TRADE"}]}`
- **Response:** `{"extract_id": "uuid", "as_of": "2026-12-31", "item_count": 1,
  "status": "Accepted", "content_hash": "sha256:..."}`
- **Success result:** Extract accepted with an identifier and content hash.
- **Business errors (MCR published catalogue):** MCR-E-018 target period does not accept the posting;
  MCR-E-003 currency is not active; MCR-E-017 a conflicting extract exists for the same as-of with
  different content.
- **Idempotency:** `extract_id` is derived from `legal_entity_id + as_of + content_hash`; an identical
  extract returns the same identifier and is not duplicated.
- **Timing:** After ACR close cut-off and before MCR's revaluation run.
- **Standalone stub:** Accept any extract and echo the item count.
- **Data ownership:** MCR owns revaluation results. ACR reports only realized differences in its own
  ledger postings and never posts unrealized amounts.
- **Conformance scenarios:**
  1. Extract of a 6,000.00 EUR item with initial rate 1.0800 → accepted; MCR computes revaluation.
  2. Duplicate extract with identical content → same `extract_id`, no second extract.
  3. Extract with an as-of date in a closed period → MCR-E-018; ACR reports the revaluation window as
     unavailable and continues closing.

#### EXT-ACR-CSB-01 — Confirm a receipt deposit or bank credit (v1.0.0)

- **Direction:** Outbound request (ACR → CSB), with an asynchronous confirmation event.
- **Dependency:** Optional.
- **Owner:** CSB module for confirmation; ACR for the receipt and its application.
- **Purpose:** Confirm that the value recorded in ACR was credited to a specific bank or cash account on
  a specific value date.
- **Trigger:** Receipt posting, or the daily deposit batch.
- **Request:** `{"receipt_id": "uuid", "bank_account_id": "uuid", "method": "TRANSFER",
  "amount": {"amount": "5500.00", "currency": "USD"}, "value_date": "2026-12-05",
  "instrument_reference": "TRX-88213"}`
- **Response:** `{"confirmation_id": "uuid", "receipt_id": "uuid", "status": "Confirmed",
  "confirmed_value_date": "2026-12-05", "bank_reference": "FT2612050091"}`
- **Success result:** Status `Confirmed` with a bank reference and confirmed value date; ACR stores
  both and marks the receipt confirmed.
- **Business errors (CSB published catalogue):** CSB-E-001 account is not in a state that permits the
  action; CSB-E-004 amount or currency does not match the account; CSB-E-024 value date falls outside a
  period that accepts the movement. A repeated confirmation request is an idempotent success and is
  not an error.
- **Idempotency:** `receipt_id` is unique per request; a repeat returns the same confirmation.
- **Timing:** Asynchronous within the same business day; application may proceed before confirmation
  unless the configuration requires confirmation first.
- **Standalone stub:** Return `Confirmed` with a deterministic identifier for any known stub account;
  return CSB-E-001 for an unknown or closed account. Support a manual mode where the actor records the
  confirmation directly.
- **Data ownership:** CSB owns the bank record and the statement. ACR stores only the confirmation
  reference, status, and confirmed date.
- **Conformance scenarios:**
  1. Receipt of 5,500.00 USD to an active account → confirmed; ACR records the bank reference.
  2. Receipt to a closed account → CSB-E-001; the receipt stays `Posted` but is flagged
     "deposit unconfirmed" and appears in ACR-RPT-004.
  3. Repeat of the same confirmation request → same `confirmation_id`; no duplicate confirmation.

#### EXT-ACR-PDC-01 — Register a received post-dated cheque (v1.0.0)

- **Direction:** Outbound request (ACR → PDC), with lifecycle events returning.
- **Dependency:** Optional.
- **Owner:** PDC module for the instrument; ACR for the receivable and application intent.
- **Purpose:** Place a received cheque into custody and receive its lifecycle status.
- **Trigger:** A customer delivers a future-dated cheque that the business accepts.
- **Request:** `{"request_id": "uuid", "customer_id": "uuid", "legal_entity_id": "uuid",
  "cheque_number": "004512", "cheque_date": "2027-01-15", "maturity_date": "2027-01-15",
  "amount": {"amount": "15000.00", "currency": "USD"}, "drawer_name": "Acme Trading FZE",
  "drawee_bank_name": "Emirates NBD", "open_item_ids": ["uuid"], "recognition_point": "AT_CLEARANCE"}`
- **Response:** `{"cheque_id": "uuid", "request_id": "uuid", "status": "Registered",
  "custody_reference": "CUST-2026-0451", "registered_at": "2026-12-18T10:12:00+04:00"}`
- **Success result:** Status `Registered` with a cheque identifier and custody reference.
- **Business errors:** PDC-E-001 duplicate cheque number for the customer; PDC-E-002 maturity date
  before cheque date; PDC-E-003 party blocked for cheque acceptance; PDC-E-004 custody capacity
  unavailable.
- **Idempotency:** `request_id` is unique; a repeat returns the original `cheque_id` and status.
- **Timing:** Registration is synchronous; clearing and bounce arrive as events (§7.5).
- **Standalone stub:** Accept any request with a valid date order and unique cheque number, assign a
  sequential cheque identifier, and expose a manual "mark cleared" and "mark bounced" action for
  testing.
- **Data ownership:** PDC owns the cheque register and custody. ACR stores the `cheque_id`, status, and
  dates; it never changes cheque status itself.
- **Conformance scenarios:**
  1. Valid request → `Registered`; ACR records the cheque identifier and excludes the items from
     dunning until maturity.
  2. Same cheque number for the same customer → PDC-E-001; ACR reports ACR-E-044 and does not create a
     second request.
  3. Maturity date before cheque date → PDC-E-002; ACR reports ACR-E-020 and the request is not created.

#### EXT-ACR-ACP-01 — Confirm a payable for netting (v1.0.0)

- **Direction:** Outbound inquiry (ACR → ACP).
- **Dependency:** Optional.
- **Owner:** ACP module.
- **Purpose:** Confirm the supplier payable available for offset against a customer receivable for the
  same business partner.
- **Trigger:** A netting proposal is prepared.
- **Request:** `{"partner_id": "uuid", "legal_entity_id": "uuid", "currency": "USD",
  "as_of": "2026-12-20", "receivable_amount": {"amount": "30000.00", "currency": "USD"}}`
- **Response:** `{"confirmation_id": "uuid", "partner_id": "uuid", "currency": "USD",
  "confirmed_payable_amount": {"amount": "18000.00", "currency": "USD"},
  "items": [{"supplier_invoice_id": "uuid", "document_number": "SI-2026-00421",
  "due_date": "2026-12-28", "outstanding_amount": "18000.00"}], "status": "Confirmed"}`
- **Success result:** Confirmed payable with the supporting items frozen for the netting agreement.
- **Business errors (local ACR handling):** the ACP confirmation returns status `NotAvailable` when no
  open payable exists, the partner does not match, or the currency differs; ACR raises ACR-E-045. If the
  ACP service is unavailable after retry, ACR raises ACR-E-045 and records the dependency failure.
- **Idempotency:** `confirmation_id` is unique per partner, as-of date, and content; a repeat returns
  the same confirmation.
- **Timing:** At proposal; the confirmation is valid for the netting execution date recorded on it.
- **Standalone stub:** Return a configured payable amount per partner, or `status = NotAvailable` when
  none is configured.
- **Data ownership:** ACP owns payables. ACR stores only the confirmation identifier and the amounts used
  in the netting; it never posts to an ACP account.
- **Conformance scenarios:**
  1. Partner with 18,000.00 USD payable → confirmed; ACR nets 18,000.00 against a 30,000.00 receivable.
  2. Partner with no payable → `status = NotAvailable`; ACR reports ACR-E-045 and leaves the receivable unchanged.
  3. Payable in a different currency → `status = NotAvailable`; netting is not proposed and ACR-E-045 is recorded.

#### EXT-ACR-TAX-01 — Determine output tax (v1.0.0)

- **Direction:** Outbound request (ACR → external tax service).
- **Dependency:** Optional.
- **Owner:** External tax service; ACR owns the invoice and the applied result.
- **Purpose:** Determine tax treatment and amounts when an external determination engine is used
  instead of the local tax table.
- **Trigger:** Invoice or credit-note capture when the configuration selects external determination.
- **Request:** `{"legal_entity_id": "uuid", "customer_id": "uuid", "jurisdiction": "AE",
  "document_date": "2026-12-01", "currency": "AED",
  "lines": [{"line_id": "1", "amount": "10000.00", "item_category": "SERVICE",
  "ship_from": "AE", "ship_to": "AE", "customer_tax_id": "100..."}]}`
- **Response:** `{"lines": [{"line_id": "1", "tax_code": "VAT5", "rate": "0.050000",
  "tax_amount": "500.00", "jurisdiction": "AE", "reverse_charge": false}],
  "total_tax": "500.00", "determination_id": "uuid"}`
- **Success result:** A tax result per line with code, rate, amount, jurisdiction, and determination
  identifier.
- **Business errors:** TAX-E-001 address or jurisdiction not determinable; TAX-E-002 service
  unavailable; TAX-E-003 customer tax registration invalid.
- **Idempotency:** `determination_id` is unique per request; ACR stores it on the tax line.
- **Timing:** During capture, before approval; a result older than the capture session is not reused.
- **Standalone stub:** A local rate table keyed by jurisdiction and item category, reproducing the
  configured rates (for example AE standard 5%).
- **Data ownership:** The service owns the determination; ACR stores the returned result and the
  determination identifier as evidence and posts what was returned.
- **Conformance scenarios:**
  1. AE service line of 10,000.00 AED at 5% → tax 500.00 AED; ACR records `determination_source =
     TAX_SERVICE`.
  2. Service unavailable → TAX-E-002; ACR falls back to the local tax table and records
     `determination_source = LOCAL_TABLE` with a warning.
  3. Invalid customer tax registration → TAX-E-003; ACR blocks approval and asks for corrected master
     data.

#### EXT-ACR-CRB-01 — Obtain a credit bureau report (v1.0.0)

- **Direction:** Outbound request (ACR → credit bureau).
- **Dependency:** Optional.
- **Owner:** External credit bureau.
- **Purpose:** Obtain third-party credit evidence for a credit review.
- **Trigger:** A credit review with bureau evidence enabled, or a scheduled refresh.
- **Request:** `{"partner_id": "uuid", "legal_name": "Acme Trading FZE",
  "registration_number": "CN-1234567", "country": "AE", "requested_limit": {"amount": "250000.00",
  "currency": "USD"}, "consent_reference": "CONSENT-2026-0044"}`
- **Response:** `{"report_id": "CR-2026-8891", "score": 72, "rating": "B",
  "recommended_limit": {"amount": "300000.00", "currency": "USD"},
  "adverse_flags": ["LATE_PAYMENT_90D"], "valid_to": "2027-03-31"}`
- **Success result:** A report with score, rating, recommended limit, adverse flags, and validity.
- **Business errors:** CRB-E-001 partner not found; CRB-E-002 consent missing or expired;
  CRB-E-003 bureau unavailable.
- **Idempotency:** `report_id` is unique; a repeat request within the validity period returns the same
  report reference without a new enquiry.
- **Timing:** At review; the report is evidence and is stored with the review.
- **Standalone stub:** Return a fixed report (score 72, rating B, no adverse flags) for any partner
  identifier, and CRB-E-001 for an unknown identifier.
- **Data ownership:** The bureau owns the report. ACR stores the reference and summary; it never treats
  the recommended limit as an approved limit.
- **Conformance scenarios:**
  1. Report returned → stored with the review; the Credit Controller decides independently.
  2. Consent missing → CRB-E-002; the review proceeds without bureau data and records the gap.
  3. Bureau unavailable → CRB-E-003; the review proceeds on internal history and is marked
     "bureau evidence unavailable".

#### EXT-ACR-ORD-01 — Read order and delivery commitments (v1.0.0)

- **Direction:** Inbound view (ACR consumes from external order management).
- **Dependency:** Optional.
- **Owner:** External order management.
- **Purpose:** Supply committed unbilled order value for credit exposure and delivery references for
  order-based invoicing.
- **Trigger:** Credit exposure calculation and order-based invoice capture.
- **Request:** `{"customer_id": "uuid", "as_of": "2026-12-31"}` or
  `{"delivery_id": "uuid"}`.
- **Response:** `{"orders": [{"order_id": "uuid", "currency": "USD", "committed_amount": "45000.00",
  "invoiced_amount": "0.00", "open_commitment": "45000.00", "status": "Open",
  "requested_delivery_date": "2027-01-15"}], "as_of": "2026-12-31T08:00:00+04:00"}`
- **Success result:** Commitments with a stated snapshot time, or a delivery with delivered value and
  status.
- **Business errors:** ORD-E-001 order service unavailable; ORD-E-002 order not found;
  ORD-E-003 delivery already fully invoiced.
- **Idempotency:** Read-only.
- **Timing:** At exposure calculation and invoice capture; the snapshot time is recorded with the
  exposure figure.
- **Standalone stub:** Return an empty commitment list, or a configured fixture for named customers,
  and ORD-E-002 for unknown identifiers.
- **Data ownership:** Order management owns orders and deliveries. ACR stores references and uses the
  values for exposure and billing eligibility only.
- **Conformance scenarios:**
  1. Customer with 45,000.00 USD open commitment → included in exposure and labelled with its
     snapshot time.
  2. Order service unavailable → ORD-E-001; exposure excludes orders and is marked incomplete
     (ACR-FR-015 criterion 2).
  3. Delivery already fully invoiced → ORD-E-003; ACR rejects the invoice with ACR-E-027.

### 7.4 Published Events

All events are business facts in the past tense, versioned, and idempotent by `event_id`. `key` is the
ordering key: events with the same key are delivered in publication order. Consumers must tolerate
unknown optional fields.

#### 7.4.1 evt.acr.invoice.posted (v1.0.0)

```json
{
  "event": "evt.acr.invoice.posted",
  "version": "1.0.0",
  "trigger": "Customer invoice committed as Posted and its journal accepted",
  "key": "legal_entity_id + invoice_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "invoice_id": "uuid",
    "invoice_number": "INV-2026-00421",
    "legal_entity_id": "uuid",
    "customer_id": "uuid",
    "currency": "EUR",
    "net_amount": "10000.00",
    "tax_amount": "500.00",
    "gross_amount": "10500.00",
    "withholding_amount": "200.00",
    "due_date": "2026-12-20",
    "journal_id": "uuid",
    "posted_at": "2026-11-05T11:20:00+04:00"
  },
  "consumers": ["GNL", "MCR", "CSB", "PDC", "ACR reporting"],
  "duplicate_behavior": "Consumers ignore an event_id already processed. A replay never creates a second receivable.",
  "out_of_order_behavior": "A reversal may arrive before this event; consumers keep a pending-reversal marker until the posting event arrives."
}
```

#### 7.4.2 evt.acr.invoice.reversed (v1.0.0)

```json
{
  "event": "evt.acr.invoice.reversed",
  "version": "1.0.0",
  "trigger": "A posted invoice is reversed by a reversing document",
  "key": "legal_entity_id + invoice_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "invoice_id": "uuid",
    "reversal_document_id": "uuid",
    "reversal_journal_id": "uuid",
    "reason_code": "BILLING_ERROR",
    "reversed_at": "2026-11-20T09:00:00+04:00"
  },
  "consumers": ["GNL", "MCR", "PDC"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "If the invoice posting event has not arrived, the reversal is retained and applied when the posting event arrives."
}
```

#### 7.4.3 evt.acr.credit_note.posted (v1.0.0)

```json
{
  "event": "evt.acr.credit_note.posted",
  "version": "1.0.0",
  "trigger": "A credit note is committed as Posted",
  "key": "legal_entity_id + credit_note_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "credit_note_id": "uuid",
    "credit_note_number": "CN-2026-0007",
    "customer_id": "uuid",
    "invoice_id": "uuid",
    "currency": "EUR",
    "net_amount": "2000.00",
    "tax_amount": "100.00",
    "gross_amount": "2100.00",
    "journal_id": "uuid",
    "posted_at": "2026-11-20T10:00:00+04:00"
  },
  "consumers": ["GNL", "MCR", "ACR reporting"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "An invoice reversal may follow; consumers net the two facts by document identity."
}
```

#### 7.4.4 evt.acr.receipt.posted (v1.0.0)

```json
{
  "event": "evt.acr.receipt.posted",
  "version": "1.0.0",
  "trigger": "A receipt is committed as Posted or identified",
  "key": "legal_entity_id + receipt_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "receipt_id": "uuid",
    "receipt_number": "RCP-2026-0091",
    "customer_id": "uuid",
    "method": "TRANSFER",
    "amount": "5500.00",
    "currency": "USD",
    "value_date": "2026-12-05",
    "bank_account_id": "uuid",
    "unapplied_amount": "5500.00",
    "journal_id": "uuid",
    "posted_at": "2026-12-05T15:40:00+04:00"
  },
  "consumers": ["GNL", "CSB", "MCR"],
  "duplicate_behavior": "Ignored when event_id is known; consumers must not create a second cash movement.",
  "out_of_order_behavior": "An application event may arrive before this event; consumers buffer applications until the receipt exists."
}
```

#### 7.4.5 evt.acr.receipt.applied (v1.0.0)

```json
{
  "event": "evt.acr.receipt.applied",
  "version": "1.0.0",
  "trigger": "One or more applications of a receipt are committed",
  "key": "legal_entity_id + receipt_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "receipt_id": "uuid",
    "customer_id": "uuid",
    "application_ids": ["uuid"],
    "invoice_ids": ["uuid"],
    "allocated_amount": "30000.00",
    "unapplied_amount": "0.00",
    "fx_gain_loss": "80.00",
    "currency": "USD",
    "applied_at": "2026-12-05T16:00:00+04:00"
  },
  "consumers": ["GNL", "MCR"],
  "duplicate_behavior": "Ignored when event_id is known; applications are not re-posted.",
  "out_of_order_behavior": "Applications received before the receipt posting event are buffered and applied in receipt order."
}
```

#### 7.4.6 evt.acr.receipt.reversed (v1.0.0)

```json
{
  "event": "evt.acr.receipt.reversed",
  "version": "1.0.0",
  "trigger": "A receipt reversal is committed",
  "key": "legal_entity_id + receipt_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "receipt_id": "uuid",
    "reversal_journal_id": "uuid",
    "reversed_application_ids": ["uuid"],
    "reason_code": "NSF",
    "reversed_at": "2026-12-10T09:15:00+04:00"
  },
  "consumers": ["GNL", "CSB"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "A reversal for an unknown receipt is retained as pending for a configured window, then reported as an orphan event."
}
```

#### 7.4.7 evt.acr.invoice.written_off (v1.0.0)

```json
{
  "event": "evt.acr.invoice.written_off",
  "version": "1.0.0",
  "trigger": "A write-off is posted",
  "key": "legal_entity_id + write_off_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "write_off_id": "uuid",
    "invoice_ids": ["uuid"],
    "customer_id": "uuid",
    "amount": "8000.00",
    "currency": "USD",
    "tax_relief_amount": "380.95",
    "reason_code": "UNCOLLECTIBLE",
    "journal_id": "uuid",
    "posted_at": "2026-12-31T17:00:00+04:00"
  },
  "consumers": ["GNL", "ACR reporting"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "A write-off for an unknown invoice is retained and reconciled at close."
}
```

#### 7.4.8 evt.acr.dunning.issued (v1.0.0)

```json
{
  "event": "evt.acr.dunning.issued",
  "version": "1.0.0",
  "trigger": "A dunning run is issued and its notices created",
  "key": "legal_entity_id + dunning_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "dunning_run_id": "uuid",
    "customer_id": "uuid",
    "letter_ids": ["uuid"],
    "invoice_ids": ["uuid"],
    "level": 3,
    "amount_dunned": "12000.00",
    "fee_amount": "50.00",
    "currency": "USD",
    "issued_at": "2026-12-31T08:00:00+04:00"
  },
  "consumers": ["Collections", "ACR reporting", "Sales (view)"],
  "duplicate_behavior": "Ignored when event_id is known; a customer is not charged twice.",
  "out_of_order_behavior": "A later-level notice may arrive before an earlier one; consumers order by `level`, not by arrival."
}
```

#### 7.4.9 evt.acr.dispute.raised (v1.0.0)

```json
{
  "event": "evt.acr.dispute.raised",
  "version": "1.0.0",
  "trigger": "A dispute is recorded against an open item",
  "key": "legal_entity_id + dispute_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "dispute_id": "uuid",
    "customer_id": "uuid",
    "open_item_id": "uuid",
    "disputed_amount": "3000.00",
    "currency": "USD",
    "reason_code": "DAMAGE",
    "raised_at": "2026-12-02T11:00:00+04:00"
  },
  "consumers": ["Collections", "Sales", "ACR reporting"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "A resolution event may arrive before the raise event; consumers keep the resolution pending."
}
```

#### 7.4.10 evt.acr.refund.paid (v1.0.0)

```json
{
  "event": "evt.acr.refund.paid",
  "version": "1.0.0",
  "trigger": "A refund payment is confirmed and posted",
  "key": "legal_entity_id + refund_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "refund_id": "uuid",
    "customer_id": "uuid",
    "amount": "3000.00",
    "currency": "USD",
    "method": "TRANSFER",
    "journal_id": "uuid",
    "paid_at": "2026-12-15T14:00:00+04:00"
  },
  "consumers": ["GNL", "CSB"],
  "duplicate_behavior": "Ignored when event_id is known.",
  "out_of_order_behavior": "A refund paid event for an unknown refund is retained as pending and reported."
}
```

#### 7.4.11 evt.acr.provision.posted (v1.0.0)

```json
{
  "event": "evt.acr.provision.posted",
  "version": "1.0.0",
  "trigger": "A bad-debt provision movement is posted at period end",
  "key": "legal_entity_id + provision_run_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "provision_run_id": "uuid",
    "as_of": "2026-12-31",
    "required_allowance": "80500.00",
    "existing_allowance": "62300.00",
    "movement": "18200.00",
    "currency": "USD",
    "journal_id": "uuid",
    "posted_at": "2026-12-31T18:00:00+04:00"
  },
  "consumers": ["GNL", "ACR reporting", "Audit"],
  "duplicate_behavior": "Ignored when event_id is known; a re-run with the same as-of produces a new run identifier only when the content changes.",
  "out_of_order_behavior": "Provision events are ordered by `as_of`; a late event for an earlier date is reported as a restatement candidate, not applied silently."
}
```

### 7.5 Consumed Events

| Event (version) | Producer | Use in this module | Duplicate behavior | Out-of-order / unknown behavior |
|---|---|---|---|---|
| `evt.pdc.cheque.deposited` (1.0.0) | PDC | Under `AT_DEPOSIT`, recognize the receipt and post `Dr PDC_RECEIVED_CLEARING / Cr AR_TRADE`; under other bases, record the deposit as status evidence only. | Ignored by `event_id`; a second deposit for the same cheque does not create a second receipt. | A deposit for an unknown cheque is retained pending; a deposit after clearance is recorded as evidence only. |
| `evt.pdc.cheque.cleared` (1.0.0) | PDC | Settle the linked open items. Under `AT_CLEARANCE`, create the receipt and apply it; under `AT_DEPOSIT`, apply the receipt recognized at deposit; under `AT_RECEIPT`, mark the existing receipt cleared and apply it. Never post the bank leg. | Ignored by `event_id`; a second clear for the same cheque does not create a second receipt. | If the cheque is unknown, the event is retained pending for 30 days and reported as an orphan; if the request is already `Cancelled`, the event is recorded but does not settle the item. |
| `evt.pdc.cheque.bounced` (1.0.0) | PDC | Reinstate the receivable, reverse applications made on the cheque, resume dunning, record the bounce. | Ignored by `event_id`; a repeated bounce does not double-reinstate. | A bounce for an unknown cheque is retained pending; a bounce after a replacement is accepted only if it references the replaced cheque and the replacement is not yet cleared. |
| `evt.pdc.cheque.replaced` (1.0.0) | PDC | Close the original request as `Replaced` and link the new request. | Ignored by `event_id`. | If the new cheque is unknown, the replacement is pending until registration completes; a replacement for a cleared cheque is refused and reported. |
| `evt.pdc.cheque.cancelled` (1.0.0) | PDC | Return the cheque to the customer; keep the receivable overdue and dunning eligible. | Ignored by `event_id`. | A cancellation for a cleared or bounced cheque is reported as a conflict, not applied. |
| `evt.mcr.rate.published` (1.0.0) | MCR | Invalidate any cached rate for the pair and date; no document is repriced. | Idempotent by `rate_id`. | A rate published for a past date does not change posted documents; it applies only to future postings. |
| `evt.gnl.period.status_changed` (1.0.0) | GNL | Mark the period as `Open`, `SoftClosed`, `Closed`, or `PermanentlyClosed` for capture and posting checks. | Idempotent by `event_id`; the latest status by `effective_at` wins. | Out-of-order status changes are resolved by `effective_at`; a status event for an unknown period is retained and reported. |
| `evt.csb.reconciliation.completed` (1.0.0) | CSB | Record that receipt confirmations for a bank account and period were reconciled; supports the ACR control reconciliation. | Idempotent by `reconciliation_id`. | A reconciliation for a period with open ACR confirmations is reported as a dependency for close, not as an ACR error. |

Unknown events are ignored and counted in the module's interface exception report; they never change
business data. Events with an unsupported major version are rejected with ACR-E-024 (reconciliation
error) and escalated.

### 7.6 General Ledger Posting Contract

This section defines every journal this module emits. It is complete: a GNL implementation can accept
ACR journals from this section alone, and an ACR implementation can post from it alone.

#### 7.6.1 Journal entry schema

```json
{
  "journal_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-11-05",
  "document_date": "2026-11-05",
  "period_id": "uuid",
  "source_module": "ACR",
  "source_document_type": "CUSTOMER_INVOICE",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Customer invoice INV-2026-0100",
  "transaction_currency": "EUR",
  "functional_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_purpose": "AR_TRADE",
      "debit": "11175.50",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "10300.00",
      "exchange_rate": "1.085000000000",
      "dimensions": {"cost_center": "CC-100", "project": "PRJ-7", "sales_region": "EMEA"},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Receivable, gross less withholding",
      "due_date": "2026-12-20"
    }
  ],
  "reverses_journal_id": null,
  "status": "Posted"
}
```

Rules for the schema:

- `source_module` is always `ACR`. `source_document_type` is one of `CUSTOMER_INVOICE`,
  `CREDIT_NOTE`, `DEBIT_NOTE`, `RECEIPT`, `RECEIPT_APPLICATION`, `WRITE_OFF`, `PROVISION`,
  `RECOVERY`, `REFUND`, `DEPOSIT`, `INTEREST`, `DUNNING_FEE`, `NETTING`, `PDC_RECEIPT`,
  `DEFERRED_RELEASE`.
- Exactly one of `debit` or `credit` is greater than zero on each line; both may be zero only for a
  memorandum line, which this module does not emit.
- `debit` and `credit` are in the functional currency; `transaction_amount` and `exchange_rate` are
  present whenever the transaction currency differs from the functional currency.
- `dimensions` are copied from the source document; cost center and project are mandatory where the
  mapped account requires them.
- `partner_id` is the customer for ACR postings and the counterparty partner for netting.
- `due_date` is populated on receivable-creating lines so the ledger can present an aged control
  balance.
- A journal is immutable once accepted; corrections are reversing journals with
  `reverses_journal_id`.

#### 7.6.2 Account purposes and mapping

Purpose names are canonical *(shared definition, locally restated)*. Each is mapped by configuration
to one account per ledger and legal entity. The `Nature` column states the expected account type for
validation; `Used by` lists the templates that reference it.

| Purpose | Nature | Meaning | Used by |
|---|---|---|---|
| `AR_TRADE` | Asset (control) | Trade receivable control account. | PT-01, PT-04, PT-06, PT-08, PT-09, PT-10, PT-13, PT-14, PT-15 |
| `AR_WITHHOLDING_RECEIVABLE` | Asset | Amount withheld by a customer, recoverable from the tax authority. | PT-01 |
| `AR_UNAPPLIED_CASH` | Liability | Value received but not yet applied to a receivable. | PT-05, PT-06, PT-07, PT-08, PT-10 |
| `AR_ADVANCE` | Liability | Customer advance applied to future invoices (goods advance, service retainer). | PT-11, PT-12, PT-07 |
| `AR_DEPOSIT` | Liability | Customer security deposit held. | PT-11, PT-12, PT-07 |
| `AR_REVENUE` | Income | Revenue recognized on invoices and released from deferral. | PT-01, PT-02, PT-03, PT-04, PT-17 |
| `AR_DEFERRED_REVENUE` | Liability | Revenue billed but not yet earned. | PT-01, PT-17 |
| `AR_OUTPUT_TAX` | Liability | Output tax charged on invoices and credited on notes. | PT-01, PT-02, PT-03, PT-04, PT-08 |
| `AR_DISCOUNT_ALLOWED` | Expense / contra-revenue | Early-payment discount granted to a customer. | PT-06 |
| `AR_INTEREST_INCOME` | Income | Late-payment interest charged to customers. | PT-13 |
| `AR_DUNNING_FEE_INCOME` | Income | Dunning fees charged to customers. | PT-14 |
| `AR_BAD_DEBT_EXPENSE` | Expense | Provision charge and unprovided write-off. | PT-08, PT-09 |
| `AR_BAD_DEBT_ALLOWANCE` | Contra-asset | Cumulative expected-credit-loss allowance. | PT-08, PT-09 |
| `AR_BAD_DEBT_RECOVERY` | Income | Amounts recovered from previously written-off balances. | PT-10 |
| `AR_WRITE_OFF` | Expense | Direct write-off where no allowance is maintained. | PT-08 (alternative) |
| `AR_CHEQUES_IN_COLLECTION` | Asset | ACR's own cheques-in-collection record, used only when PDC is absent and ACR performs its own cheque tracking. | PT-15 |
| `PDC_CHEQUE_IN_HAND` | Asset | PDC-owned cheque-in-custody account; ACR credits its receivable against it at registration under `AT_RECEIPT` and reverses it if the cheque bounces before clearance. | PT-15 |
| `PDC_RECEIVED_CLEARING` | Asset / clearing | PDC-owned cheque clearing account; ACR posts its receivable side here at deposit or clearance and reverses it on a pre-clearance bounce. PDC posts the bank leg against the same configured account. | PT-15 |
| `PDC_DISHONOURED` | Asset / receivable | PDC-owned dishonoured-cheque receivable; ACR credits it when reinstating the customer receivable after a cleared cheque bounces, and it is cleared when the customer pays. | PT-15 |
| `AR_NETTING_CLEARING` | Asset / liability clearing | ACR side of a customer/supplier netting, cleared by the ACP side. | PT-16 |
| `FX_GAIN_REALIZED` | Income | Realized exchange gain on settlement. | PT-06, PT-13 |
| `FX_LOSS_REALIZED` | Expense | Realized exchange loss on settlement. | PT-06, PT-13 |
| `ROUNDING` | Expense / income | Residual from functional-currency rounding. | PT-18 |
| `BANK_MAIN` | Asset | Bank account receiving a customer receipt or paying a refund; mapped through the bank account's own purpose. Used for PDC clearing only when PDC is absent. | PT-05, PT-07, PT-10, PT-15 |
| `CASH_MAIN` | Asset | Cash account receiving a cash receipt. | PT-05, PT-07 |

The bank and cash purposes are supplied by the bank account view (§2.2.8) and are not remapped by ACR.
If a bank account's purpose is not mapped in the ledger, the receipt is rejected with ACR-E-024.

#### 7.6.3 Posting templates

| ID | Business event | Debit purpose | Credit purpose | Amount basis | Dimensions | Timing |
|---|---|---|---|---|---|---|
| PT-01 | Customer invoice posted | `AR_TRADE` for receivable; `AR_WITHHOLDING_RECEIVABLE` for withholding | `AR_REVENUE` for recognized net; `AR_DEFERRED_REVENUE` for deferred net; `AR_OUTPUT_TAX` for tax | Receivable = gross − withholding; revenue split by deferred schedule | Line dimensions; customer partner | Invoice posting date |
| PT-02 | Credit note against an invoice | `AR_REVENUE`; `AR_OUTPUT_TAX` | `AR_TRADE` | Note net and tax | Original invoice dimensions | Credit note posting date |
| PT-03 | On-account credit note | `AR_REVENUE`; `AR_OUTPUT_TAX` | `AR_UNAPPLIED_CASH` | Note net and tax | Reason-code dimension | Credit note posting date |
| PT-04 | Debit note posted | `AR_TRADE` | `AR_REVENUE` or charge purpose; `AR_OUTPUT_TAX` | Note net and tax | Note dimensions | Debit note posting date |
| PT-05 | Receipt posted | `BANK_MAIN` or `CASH_MAIN` | `AR_UNAPPLIED_CASH` | Receipt functional amount | Bank account, legal entity | Value date |
| PT-06 | Receipt applied | `AR_UNAPPLIED_CASH` for cash consumed; `AR_DISCOUNT_ALLOWED` for discount; `FX_LOSS_REALIZED` for a loss | `AR_TRADE` for receivable relieved; `FX_GAIN_REALIZED` for a gain | Cash functional vs receivable relieved at initial rate | Item dimensions | Application date |
| PT-07 | Unapplied cash, advance, or deposit refunded | `AR_UNAPPLIED_CASH`, `AR_ADVANCE`, or `AR_DEPOSIT` | `BANK_MAIN` or `CASH_MAIN` | Refund amount | Customer, refund method | Payment date |
| PT-08 | Receivable written off | `AR_BAD_DEBT_ALLOWANCE` (provision applied); `AR_BAD_DEBT_EXPENSE` or `AR_WRITE_OFF` (residual net); `AR_OUTPUT_TAX` (tax relief) | `AR_TRADE` | Gross amount split into net, tax relief, provision, expense | Item dimensions, reason code | Write-off posting date |
| PT-09 | Provision movement | `AR_BAD_DEBT_EXPENSE` for a charge; `AR_BAD_DEBT_ALLOWANCE` for a release | `AR_BAD_DEBT_ALLOWANCE` for a charge; `AR_BAD_DEBT_EXPENSE` for a release | Movement amount | Legal entity, aging-bucket dimension | Period-end posting date |
| PT-10 | Recovery of a written-off amount | `BANK_MAIN` or `CASH_MAIN` | `AR_BAD_DEBT_RECOVERY` | Amount received | Customer, original reason code | Receipt value date |
| PT-11 | Customer advance or deposit received | `BANK_MAIN` or `CASH_MAIN` | `AR_ADVANCE` for goods advances and retainers; `AR_DEPOSIT` for security deposits | Amount received | Customer, purpose | Receipt value date |
| PT-12 | Advance or deposit applied | `AR_ADVANCE` or `AR_DEPOSIT` | `AR_TRADE` | Amount applied | Customer, invoice | Application date |
| PT-13 | Late-payment interest charged | `AR_TRADE` | `AR_INTEREST_INCOME` | Interest amount | Customer, item | Accrual period end |
| PT-14 | Dunning fee charged | `AR_TRADE` | `AR_DUNNING_FEE_INCOME` | Fee amount | Customer, dunning level | Dunning run date |
| PT-15 | PDC receipt (all recognition bases) | See the step table in §7.6.3.1 | See the step table in §7.6.3.1 | Cheque amount | Customer, cheque reference | Registration, clearing, or bounce date |
| PT-16 | Netting against a supplier payable | `AR_NETTING_CLEARING` | `AR_TRADE` | Netted amount | Partner, netting agreement | Netting execution date |
| PT-17 | Deferred revenue released | `AR_DEFERRED_REVENUE` | `AR_REVENUE` | Release amount | Original invoice line dimensions | Scheduled release date |
| PT-18 | Rounding residual | `ROUNDING` when credits exceed debits | `ROUNDING` when debits exceed credits | Residual to the minor unit | Legal entity | With the originating journal |

Templates not used by a given configuration are not emitted: for example, PT-17 exists only when a
deferred schedule exists, and PT-15 only when a PDC receipt is recorded.

##### 7.6.3.1 PDC receipt postings (PT-15)

PDC owns the instrument and the bank leg of cheque clearing. ACR posts only its receivable and
clearing sides. The clearing purpose is mapped by configuration to the same GNL account that PDC uses
for `PDC_RECEIVED_CLEARING`, so the two sides meet and the account nets to zero after clearance.

| Recognition basis | Step | Debit purpose | Credit purpose | Timing |
|---|---|---|---|---|
| `AT_RECEIPT` | Registration | `PDC_CHEQUE_IN_HAND` | `AR_TRADE` | Cheque registration |
| `AT_RECEIPT` | Clearance | none | none | PDC clears the instrument |
| `AT_RECEIPT` | Bounce before clearance | `AR_TRADE` | `PDC_CHEQUE_IN_HAND` | PDC bounce event |
| `AT_RECEIPT` | Bounce after clearance | `AR_TRADE` | `PDC_DISHONOURED` | PDC bounce event |
| `AT_DEPOSIT` | Registration | none | none | — |
| `AT_DEPOSIT` | Deposit | `PDC_RECEIVED_CLEARING` | `AR_TRADE` | PDC deposit event |
| `AT_DEPOSIT` | Bounce before clearance | `AR_TRADE` | `PDC_RECEIVED_CLEARING` | PDC bounce event |
| `AT_DEPOSIT` | Bounce after clearance | `AR_TRADE` | `PDC_DISHONOURED` | PDC bounce event |
| `AT_CLEARANCE` (default) | Registration | none | none | — |
| `AT_CLEARANCE` (default) | Clearance | `PDC_RECEIVED_CLEARING` | `AR_TRADE` | PDC clearing event |
| `AT_CLEARANCE` (default) | Bounce after clearance | `AR_TRADE` | `PDC_DISHONOURED` | PDC bounce event |
| PDC absent (degraded) | Clearance | `BANK_MAIN` | `AR_TRADE` | Bank confirmation |

When PDC is present it posts `Dr BANK_MAIN / Cr PDC_RECEIVED_CLEARING` at clearance and reverses that
entry on bounce. ACR never posts `BANK_MAIN` for a PDC receipt while PDC is present. When PDC is
absent, ACR performs both sides itself and keeps its own cheque-in-collection record.

#### 7.6.4 Worked journal examples

Every example is balanced in the functional currency to the minor unit. `Dr` = debit, `Cr` = credit.

**J-01 — Invoice with output tax and customer withholding.** Invoice INV-2026-0100, customer C-2001,
EUR, document and posting date 2026-11-05, rate 1.0850 EUR to USD, net 10,000.00 EUR, output tax 5%
500.00 EUR, gross 10,500.00 EUR, customer withholding 2% of net 200.00 EUR, receivable 10,300.00 EUR.

| Line | Purpose | Dr (USD) | Cr (USD) | Transaction amount |
|---|---|---|---|---|
| 1 | `AR_TRADE` | 11,175.50 | — | 10,300.00 EUR |
| 2 | `AR_WITHHOLDING_RECEIVABLE` | 217.00 | — | 200.00 EUR |
| 3 | `AR_REVENUE` | — | 10,850.00 | 10,000.00 EUR |
| 4 | `AR_OUTPUT_TAX` | — | 542.50 | 500.00 EUR |
| **Total** | | **11,392.50** | **11,392.50** | |

**J-01b — The same invoice with 6,000.00 EUR of the net deferred over 12 months.** Revenue recognized
at posting is 4,000.00 EUR = 4,340.00 USD; deferred is 6,000.00 EUR = 6,510.00 USD.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_TRADE` | 11,175.50 | — |
| 2 | `AR_WITHHOLDING_RECEIVABLE` | 217.00 | — |
| 3 | `AR_REVENUE` | — | 4,340.00 |
| 4 | `AR_DEFERRED_REVENUE` | — | 6,510.00 |
| 5 | `AR_OUTPUT_TAX` | — | 542.50 |
| **Total** | | **11,392.50** | **11,392.50** |

**J-02 — Credit note.** CN-2026-0007 against INV-2026-0100, net 2,000.00 EUR, tax 100.00 EUR,
gross 2,100.00 EUR at 1.0850.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_REVENUE` | 2,170.00 | — |
| 2 | `AR_OUTPUT_TAX` | 108.50 | — |
| 3 | `AR_TRADE` | — | 2,278.50 |
| **Total** | | **2,278.50** | **2,278.50** |

**J-03 — Receipt, partial application, and realized exchange.** Invoice 10,000.00 EUR at 1.0800
(10,800.00 USD). Receipt 1: 4,000.00 EUR at 1.1000 (4,400.00 USD), applied 4,000.00 EUR. Receipt 2:
6,000.00 EUR at 1.0600 (6,360.00 USD), applied 6,000.00 EUR.

Receipt 1 posting (PT-05):

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `BANK_MAIN` | 4,400.00 | — |
| 2 | `AR_UNAPPLIED_CASH` | — | 4,400.00 |

Receipt 1 application (PT-06): relieved 4,000.00 × 1.0800 = 4,320.00; cash 4,400.00; gain 80.00.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_UNAPPLIED_CASH` | 4,400.00 | — |
| 2 | `AR_TRADE` | — | 4,320.00 |
| 3 | `FX_GAIN_REALIZED` | — | 80.00 |
| **Total** | | **4,400.00** | **4,400.00** |

Receipt 2 posting: Dr `BANK_MAIN` 6,360.00 / Cr `AR_UNAPPLIED_CASH` 6,360.00.
Receipt 2 application: relieved 6,000.00 × 1.0800 = 6,480.00; cash 6,360.00; loss 120.00.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_UNAPPLIED_CASH` | 6,360.00 | — |
| 2 | `FX_LOSS_REALIZED` | 120.00 | — |
| 3 | `AR_TRADE` | — | 6,480.00 |
| **Total** | | **6,480.00** | **6,480.00** |

Over the item: cash 10,760.00, receivable relieved 10,800.00, net exchange loss 40.00 = 80.00 gain
less 120.00 loss.

**J-04 — Write-off with tax relief.** Gross 8,000.00 USD including 5% output tax (tax 380.95, net
7,619.05); specific provision available 5,000.00 USD; tax relief permitted at 180 days; item 210 days
overdue.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_BAD_DEBT_ALLOWANCE` | 5,000.00 | — |
| 2 | `AR_BAD_DEBT_EXPENSE` | 2,619.05 | — |
| 3 | `AR_OUTPUT_TAX` | 380.95 | — |
| 4 | `AR_TRADE` | — | 8,000.00 |
| **Total** | | **8,000.00** | **8,000.00** |

**J-05 — Provision movement.** Required allowance 80,500.00 USD; existing 62,300.00 USD; charge
18,200.00 USD.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_BAD_DEBT_EXPENSE` | 18,200.00 | — |
| 2 | `AR_BAD_DEBT_ALLOWANCE` | — | 18,200.00 |

A release is the mirror: Dr `AR_BAD_DEBT_ALLOWANCE` / Cr `AR_BAD_DEBT_EXPENSE`.

**J-06 — Deposit received, applied, and refunded.** Deposit 20,000.00 USD received; invoice
21,000.00 USD (net 20,000.00 + tax 1,000.00); deposit applied 20,000.00; unused deposit 5,000.00
refunded in a separate case.

| Step | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| Deposit received | `BANK_MAIN` / `AR_ADVANCE` | 20,000.00 | 20,000.00 |
| Invoice posted | `AR_TRADE` / `AR_REVENUE` + `AR_OUTPUT_TAX` | 21,000.00 | 20,000.00 + 1,000.00 |
| Deposit applied | `AR_ADVANCE` / `AR_TRADE` | 20,000.00 | 20,000.00 |
| Refund of unused deposit | `AR_ADVANCE` / `BANK_MAIN` | 5,000.00 | 5,000.00 |

Each row is a separate balanced journal; the invoice row balances at 21,000.00 on both sides.

**J-07 — Netting against a supplier payable.** Receivable 30,000.00 USD; confirmed payable
18,000.00 USD; netted 18,000.00 USD.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_NETTING_CLEARING` | 18,000.00 | — |
| 2 | `AR_TRADE` | — | 18,000.00 |

ACP posts the mirror: Dr `AP_TRADE` 18,000.00 / Cr `AP_NETTING_CLEARING` 18,000.00. The two clearing
balances net to zero.

**J-08 — PDC receipt under `AT_RECEIPT`, then bounce.** Cheque 15,000.00 USD registered, cleared, and
later bounced.

| Step | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| Registration | `PDC_CHEQUE_IN_HAND` / `AR_TRADE` | 15,000.00 | 15,000.00 |
| Clearance | no ACR entry; PDC posts `BANK_MAIN` / `PDC_RECEIVED_CLEARING` | — | — |
| Bounce | `AR_TRADE` / `PDC_DISHONOURED` | 15,000.00 | 15,000.00 |

Under `AT_RECEIPT`, ACR recognizes the receivable at registration; PDC posts the deposit and clearing
movements. A bounce before clearance reverses ACR's registration against `PDC_CHEQUE_IN_HAND`; a bounce
after clearance reinstates the receivable against `PDC_DISHONOURED`.

Under the default `AT_CLEARANCE` basis, registration posts nothing; clearance posts
Dr `PDC_RECEIVED_CLEARING` / Cr `AR_TRADE`, and a bounce after clearance posts
Dr `AR_TRADE` / Cr `PDC_DISHONOURED`. Under `AT_DEPOSIT`, the same posting occurs at the deposit event
instead of clearance. If PDC is absent, ACR posts Dr `BANK_MAIN` / Cr `AR_TRADE` at clearance instead
and does not use a PDC clearing purpose.

**J-09 — Interest and dunning fee.** Interest 185.26 USD; dunning fee 50.00 USD.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| Interest | `AR_TRADE` / `AR_INTEREST_INCOME` | 185.26 | 185.26 |
| Fee | `AR_TRADE` / `AR_DUNNING_FEE_INCOME` | 50.00 | 50.00 |

**J-10 — Rounding residual.** Three invoice lines of 1,234.56 EUR each at 1.0857. Each line's
functional amount is 1,340.36 USD (1,340.361792); the document total 3,703.68 EUR converts to
4,021.09 USD.

| Line | Purpose | Dr (USD) | Cr (USD) |
|---|---|---|---|
| 1 | `AR_TRADE` | 4,021.09 | — |
| 2 | `AR_REVENUE` (line 1) | — | 1,340.36 |
| 3 | `AR_REVENUE` (line 2) | — | 1,340.36 |
| 4 | `AR_REVENUE` (line 3) | — | 1,340.36 |
| 5 | `ROUNDING` | — | 0.01 |
| **Total** | | **4,021.09** | **4,021.09** |

#### 7.6.5 Period and reversal rules

1. The posting date of an invoice, credit note, or debit note is its stated `posting_date`. Receipts
   post on their value date. Applications post on the application date. Provisions post on the period
   end date. Interest posts on the accrual period end date.
2. A journal may post only to an `Open` period, or a `SoftClosed` period when the posting carries
   adjustment authority and the period is flagged `adjustment_allowed`.
3. A rejected journal never leaves a partial posting. The originating document retains its prior
   status and the error code.
4. A reversal mirrors the original journal line for line, references `reverses_journal_id`, and posts
   on the configured reversal date: the original posting date when its period is still open, otherwise
   the first day of the next open period. The rule is configuration (ACR-CFG-012).
5. A reversal is posted only once per original journal. A second reversal request is rejected with
   ACR-E-035 because the posted journal and its reversal are immutable.
6. Reversing an invoice cancels its open items only when no settlement exists; when settlements
   exist, the reversal is blocked until they are reversed, or it reverses the remaining balance with
   the settled portion handled by a credit note.
7. Journals for closed periods are never re-dated silently; a correction in a later period is
   disclosed as such in the reconciliation.

#### 7.6.6 Rounding and residual rules

1. Each journal line's functional amount is rounded half-up to the functional currency minor units.
2. The document total is converted and rounded once. When the rounded total differs from the sum of
   rounded lines, the difference is posted to `ROUNDING` (PT-18) and disclosed in the journal
   description; it is never absorbed into a revenue or tax line.
3. Tax is rounded per tax line according to ACR-CALC-003; the document tax total is the sum of rounded
   tax lines.
4. Realized exchange differences are computed from rounded functional amounts, so a pair of
   application and reversal nets to zero exactly.
5. A residual larger than the configured tolerance of 1.00 in functional currency is treated as a
   calculation defect and blocks posting with ACR-E-024 rather than being posted to `ROUNDING`.

#### 7.6.7 Idempotency and rejection behavior

1. `source_event_id` is unique per ledger. A replay with identical content returns the original
   `journal_id` and posts nothing; a replay with different content is rejected with GNL-E-004.
2. A journal rejected by the ledger creates no posting. The ACR document stores the rejection code and
   message, remains in its pre-posting status, and can be corrected and resubmitted with the same
   `source_event_id` because no journal was created.
3. A timeout where acceptance is unknown is resolved by querying the ledger for
   `source_event_id` before retrying; this module never retries blindly.
4. Posting failures are reported to the actor in business terms ("the accounting period is closed",
   "the revenue account is not configured") and are listed in ACR-RPT-015 until resolved.
5. A journal that is accepted but later reversed by the ledger (for example, a ledger-side
   period-close adjustment) is reported as a reconciliation break, not silently overwritten.

#### 7.6.8 Business events with no accounting consequence

The following events are recorded without a journal: credit profile creation and change, credit
review and limit decision, credit override, dunning letter issue without a fee, dispute raise and
investigation, promise to pay and its cancellation, collection case creation and notes, statement
generation and customer confirmation, cheque registration under the `AT_CLEARANCE` basis, receipt
identification of an unidentified receipt (reclassification only, no value movement), and report
generation. These events remain auditable through §9.3.

### 7.7 Standalone and Degraded Modes

This module must be usable with no peer except a ledger stub. The table states what is lost, what
still works, how the actor is informed, what is retained for later completion, and whether the mode is
permitted in production.

| Missing peer | Capability lost | What still works | Actor message (business terms) | Retained for later | Production allowed |
|---|---|---|---|---|---|
| GNL (stub in use) | Real ledger posting, period control, and account validation are simulated. | Every ACR function, with journals accepted by the stub and stored. | "Posting is running against the accounting stub; balances are not in the ledger." | All journals with `source_event_id`, ready for replay. | No — development and acceptance only. |
| MCR (single currency or manual rates) | Automatic rate lookup, published rate history, and revaluation exposure feed. | Single-currency invoicing and collection in the ledger currency; foreign-currency documents with manually entered rates when enabled. | "Exchange rates must be entered manually for this document; the rate is recorded as a manual override." | Rate, rate type, source `MANUAL_OVERRIDE`, and the document awaiting conversion. | Yes, if manual rates are approved and disclosed; realized FX is still calculated and posted. |
| CSB (manual deposit confirmation) | Automatic deposit/credit confirmation and bank reference matching. | Receipts, application, refunds, and reconciliation of the ACR control account. | "The bank credit is not yet confirmed; confirm the deposit manually to complete the receipt." | Receipt with status `Posted` and a pending-confirmation flag. | Yes, with a documented manual confirmation procedure. |
| PDC (PDC receipts disabled) | Cheque custody, maturity, clearing, bounce, replacement, and discounting. | All non-cheque receipts; cheques may be recorded as immediate `CHEQUE` receipts when the business accepts the instrument risk. | "Post-dated cheque handling is not available; record the cheque as a normal receipt or manage it outside the system." | Cheque details in the receipt instrument reference; no `PDCRequest`. | Yes, if cheques are not accepted or are handled under an external custody procedure. |
| ACP (no netting) | Offsetting receivables against supplier payables. | Normal collection and payment of the receivable. | "Netting with payables is not available; collect the receivable normally." | The netting proposal is not created; no data is retained. | Yes. |
| External tax service | External tax determination and jurisdictional content. | Local tax table determination with configured rates. | "Tax was determined from the local tax table; review it if the transaction is cross-border." | Tax line with `determination_source = LOCAL_TABLE`. | Yes, if the local table is maintained and reviewed. |
| Credit bureau | Third-party credit evidence. | Credit review on internal payment history, references, and security. | "No credit bureau report is available; the review records that external evidence was not used." | Review with a recorded evidence gap. | Yes, with a documented alternative assessment. |
| Order management | Committed order value in exposure and delivery references for billing. | Direct invoicing, receivables, cash application, credit control on invoiced exposure. | "Open order commitments are excluded from this exposure figure." | Exposure figure flagged as incomplete with its snapshot time. | Yes, if the credit policy defines an exposure buffer for unbilled orders. |

**Single-currency standalone profile.** With MCR absent, the module operates in the ledger functional
currency only: foreign-currency invoicing is disabled by configuration, all money objects carry the
functional currency, realized FX is always zero, and the FX report states that no foreign-currency
transactions exist.

**Manual deposit confirmation procedure (CSB absent).** The ACR Specialist records the bank reference
and confirmed value date on the receipt and marks it confirmed, with the confirming actor and
timestamp. The procedure requires a second actor to review the daily confirmed-receipt list against
the bank statement, and that review is retained as evidence (ACR-RPT-004).

**Cheque handling without PDC.** A cheque may be recorded as a `CHEQUE` receipt only when the
instrument is bank-guaranteed or the credit policy accepts the risk. Otherwise the cheque is handled
under an external custody procedure: ACR records only a memorandum reference to the instrument, the
receivable remains open, and dunning follows the normal overdue rules. This mode is permitted only
with an approved policy exception and a documented custody procedure.

### 7.8 Contract Test Scenarios

These scenarios are the acceptance suite for the interfaces. Each is executable against the stubs
defined in §7.2 and §7.3, without any peer implementation.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| CTS-01 | EXT-ACR-GNL-01 | Balanced invoice journal into an open period | Accepted; `journal_id` returned; one journal exists. |
| CTS-02 | EXT-ACR-GNL-01 | Replay of CTS-01 with the same `source_event_id` | Same `journal_id`, `replayed = true`, no second journal. |
| CTS-03 | EXT-ACR-GNL-01 | Replay with the same `source_event_id` but a different amount | Rejected with GNL-E-004; no change to the original. |
| CTS-04 | EXT-ACR-GNL-01 | Journal into a closed period | Rejected with GNL-E-009; document remains `Approved`; no open item created. |
| CTS-05 | EXT-ACR-GNL-01 | Journal with unequal debits and credits | Rejected with GNL-E-001; nothing partially posted. |
| CTS-06 | EXT-ACR-GNL-01 | Journal with an unmapped account purpose | Rejected with GNL-E-005; ACR reports ACR-E-024 with the purpose named. |
| CTS-07 | EXT-ACR-GNL-02 | Period inquiry for an open date | `period_status = Open`; all purposes valid. |
| CTS-08 | EXT-ACR-GNL-02 | Period inquiry for a closed date | `period_status = Closed`; ACR blocks posting with ACR-E-003. |
| CTS-09 | EXT-ACR-GNL-02 | Inquiry with a missing required dimension | GNL-E-008; ACR rejects submission with ACR-E-047 before creating a journal. |
| CTS-10 | EXT-ACR-MCR-01 | Rate lookup EUR/USD 2026-11-01 | Rate 1.0800; invoice posts 10,800.00 USD for 10,000.00 EUR. |
| CTS-11 | EXT-ACR-MCR-01 | Rate lookup for a date with no published rate | MCR-E-004; ACR rejects posting with ACR-E-007. |
| CTS-12 | EXT-ACR-MCR-01 | Rate lookup returns an unapproved rate | MCR-E-006; ACR rejects posting and names the rate status. |
| CTS-13 | EXT-ACR-MCR-02 | Exposure extract for 2026-12-31 | Accepted with `extract_id` and content hash. |
| CTS-14 | EXT-ACR-MCR-02 | Identical extract repeated | Same `extract_id`; no duplicate extract. |
| CTS-15 | EXT-ACR-CSB-01 | Receipt confirmation to an active account | `Confirmed` with bank reference; receipt marked confirmed. |
| CTS-16 | EXT-ACR-CSB-01 | Confirmation to a closed account | CSB-E-001; receipt stays `Posted`, flagged unconfirmed, appears in ACR-RPT-004. |
| CTS-17 | EXT-ACR-CSB-01 | Duplicate confirmation request for the same receipt | Same `confirmation_id`; no second confirmation. |
| CTS-18 | EXT-ACR-PDC-01 | Valid cheque registration | `Registered` with `cheque_id`; items excluded from dunning until maturity. |
| CTS-19 | EXT-ACR-PDC-01 | Duplicate cheque number for the customer | PDC-E-001; ACR reports ACR-E-044 and creates no request. |
| CTS-20 | EXT-ACR-PDC-01 | Maturity date before cheque date | PDC-E-002; ACR reports ACR-E-020. |
| CTS-21 | EXT-ACR-PDC-01 | Clearing event for a registered cheque | Receipt created and applied; open items settled; `evt.acr.receipt.applied` published. |
| CTS-22 | EXT-ACR-PDC-01 | Bounce event after a cleared cheque | Receivable reinstated, application reversed, dunning resumes. |
| CTS-23 | EXT-ACR-ACP-01 | Confirmed payable of 18,000.00 against a 30,000.00 receivable | Netting of 18,000.00 posts; 12,000.00 remains open. |
| CTS-24 | EXT-ACR-ACP-01 | No payable for the partner | `status = NotAvailable`; ACR reports ACR-E-045; receivable unchanged. |
| CTS-25 | EXT-ACR-TAX-01 | AE service line at 5% | Tax 500.00 AED recorded with `determination_source = TAX_SERVICE`. |
| CTS-26 | EXT-ACR-TAX-01 | Tax service unavailable | TAX-E-002; local table used and flagged; invoice still postable. |
| CTS-27 | EXT-ACR-CRB-01 | Bureau report returned for a review | Report stored with the review; recommended limit not auto-applied. |
| CTS-28 | EXT-ACR-CRB-01 | Consent missing | CRB-E-002; review proceeds and records the evidence gap. |
| CTS-29 | EXT-ACR-ORD-01 | Order commitment of 45,000.00 | Included in exposure with its snapshot time. |
| CTS-30 | EXT-ACR-ORD-01 | Order service unavailable | ORD-E-001; exposure excludes orders and is marked incomplete. |
| CTS-31 | Event | `evt.acr.receipt.applied` delivered twice | Second delivery ignored; no duplicate application or journal. |
| CTS-32 | Event | `evt.pdc.cheque.bounced` arrives before `evt.pdc.cheque.registered` | Event retained pending; processed when registration arrives; no orphan receivable. |

---

## 8. Reports and Inquiries

Each report states the business question, the grain, parameters, business columns, totals, drill-down
target, typical recipients, and its reconciliation purpose. Layout is deliberately not specified.

#### ACR-RPT-001 — Receivables aging

- **Question:** How much is owed, how overdue is it, and where is the risk concentrated?
- **Grain:** One row per customer and aging bucket.
- **Parameters:** Legal entity, as-of date, currency, customer group, include-disputed flag.
- **Columns:** Customer, credit group, currency, current, 1–30, 31–60, 61–90, 91–180, over 180,
  disputed (separate), total outstanding, credit balance (separate), limit utilization percentage.
- **Totals:** Per customer, per bucket, per currency, and grand total; disputed and credit balances
  shown in separate sections, never netted.
- **Drill-down:** Customer → open item → document.
- **Recipients:** ACR Manager, Credit Controller, CFO, Auditor.
- **Reconciliation:** Total must equal the open-item total for the selection and reconcile to the
  `AR_TRADE` control balance at the as-of date (ACR-FR-053, ACR-ALG-006).

#### ACR-RPT-002 — Customer statement

- **Question:** What does this customer owe, and what moved during the period?
- **Grain:** One row per document movement date, per customer and currency.
- **Parameters:** Customer, legal entity, period from and to, currency, include-zero-movement flag.
- **Columns:** Date, document type, document number, due date, debit, credit, running balance,
  unapplied cash line, dispute reference.
- **Totals:** Opening balance, invoiced, credited, receipts applied, interest and fees, write-offs,
  closing balance.
- **Drill-down:** Document → application history → dispute.
- **Recipients:** Customer, ACR Specialist, Collections Analyst.
- **Reconciliation:** Closing balance must equal the customer's open-item total and is retained with
  any customer confirmation (ACR-CALC-017).

#### ACR-RPT-003 — Invoice and credit-note register

- **Question:** What was billed, to whom, in which period, and at what tax treatment?
- **Grain:** One row per invoice, credit note, or debit note line.
- **Parameters:** Legal entity, posting date range, document type, customer, currency, revenue
  purpose, tax code, status.
- **Columns:** Document number, type, customer, document date, posting date, currency, net, tax,
  withholding, gross, revenue purpose, tax code, status, journal reference.
- **Totals:** Net, tax, withholding, gross by document type and currency.
- **Drill-down:** Document → journal → tax line.
- **Recipients:** Tax Accountant, ACR Manager, Auditor.
- **Reconciliation:** Totals must equal posted revenue and output-tax journals for the period.

#### ACR-RPT-004 — Receipt register and deposit confirmation

- **Question:** What cash was recorded, by which method, into which account, and is it confirmed?
- **Grain:** One row per receipt.
- **Parameters:** Legal entity, value date range, method, bank account, customer, confirmation status.
- **Columns:** Receipt number, customer, method, instrument reference, currency, amount, value date,
  bank account, applied, unapplied, confirmation status, confirmation reference, confirming actor.
- **Totals:** By method, bank account, and currency; confirmed versus unconfirmed value.
- **Drill-down:** Receipt → applications → journal.
- **Recipients:** Treasurer, ACR Specialist, Auditor.
- **Reconciliation:** Confirmed receipts must reconcile to bank credits for the period; unconfirmed
  receipts are listed for the manual confirmation procedure (§7.7).

#### ACR-RPT-005 — Unapplied and unidentified cash

- **Question:** What cash is sitting unapplied, for how long, and why?
- **Grain:** One row per receipt with unapplied value.
- **Parameters:** Legal entity, as-of date, currency, age bucket, identified-status flag.
- **Columns:** Receipt number, customer (or "unidentified"), currency, amount, value date, age in
  days, unapplied amount, age bucket, owner, suggested match, last action.
- **Totals:** By age bucket and currency; identified versus unidentified.
- **Drill-down:** Receipt → application history → customer.
- **Recipients:** ACR Manager, Credit Controller, Treasurer.
- **Reconciliation:** Total unapplied must equal the `AR_UNAPPLIED_CASH` liability balance.

#### ACR-RPT-006 — Credit exposure

- **Question:** How much credit risk is outstanding per customer and group, and how much room is left?
- **Grain:** One row per customer, with a group subtotal.
- **Parameters:** Legal entity, as-of date, limit currency, risk category, include-orders flag.
- **Columns:** Customer, credit group, limit, currency, open receivables, open orders, unapplied cash,
  deposits, exposure, available credit, utilization percentage, override amount and expiry, risk
  category, insurance cover, next review date, data-completeness flag.
- **Totals:** By group and legal entity; count of customers over limit.
- **Drill-down:** Customer → exposure components → credit review.
- **Recipients:** Credit Controller, ACR Manager, Treasurer, CFO.
- **Reconciliation:** Exposure components must tie to the aging report and the order commitment view
  at the same snapshot time (ACR-FR-015).

#### ACR-RPT-007 — Credit hold and override log

- **Question:** Which customers are on hold, why, who released them, and on what authority?
- **Grain:** One row per hold or override event.
- **Parameters:** Legal entity, date range, actor, authority role, reason.
- **Columns:** Customer, event type (hold, release, override, restriction, block), amount, limit,
  exposure at event, reason, actor, authority role, approval reference, expiry date.
- **Totals:** Count and value by event type and actor.
- **Drill-down:** Customer → credit profile → review.
- **Recipients:** ACR Manager, Auditor, Internal Control.
- **Reconciliation:** Every override in the log must correspond to a released invoice; no released
  invoice may exist without a documented basis.

#### ACR-RPT-008 — Dunning history

- **Question:** What was dunned, at which level, when, and with what response?
- **Grain:** One row per dunning letter and included item.
- **Parameters:** Legal entity, run date range, profile, level, customer, outcome.
- **Columns:** Run date, customer, level, items, amount dunned, fee, currency, delivery channel,
  subsequent payment date, promise reference, dispute reference, outcome.
- **Totals:** Notices, amount dunned, fees, by level and month.
- **Drill-down:** Letter → items → payments and promises.
- **Recipients:** Collections Analyst, ACR Manager.
- **Reconciliation:** Every overdue item above the minimum at each month end must appear in a notice,
  a promise, a dispute, a hold, or an exception list (BO-04).

#### ACR-RPT-009 — Collection worklist

- **Question:** Which cases need action today, and who owns them?
- **Grain:** One row per open collection case or promise.
- **Parameters:** Legal entity, owner role, severity, due date, status, broken-promise count.
- **Columns:** Case, customer, exposure, severity, status, owner, last contact, next action date,
  promise amount and date, broken promises, escalation flag.
- **Totals:** Case count and exposure by severity and owner.
- **Drill-down:** Case → notes → documents.
- **Recipients:** Collections Analyst, ACR Manager, Sales leadership.
- **Reconciliation:** Every case with a past next-action date is listed; no case is closed without a
  closure reason.

#### ACR-RPT-010 — Dispute aging

- **Question:** What disputes are open, how old, for what reason, and how much is at stake?
- **Grain:** One row per dispute.
- **Parameters:** Legal entity, as-of date, reason, status, age bucket, customer.
- **Columns:** Dispute, customer, item, disputed amount, reason, raised date, age days, age bucket,
  status, owner, resolution type, resolved date.
- **Totals:** By reason, age bucket, and legal entity.
- **Drill-down:** Dispute → item → resolution document.
- **Recipients:** ACR Manager, Sales leadership, Quality.
- **Reconciliation:** Total disputed must equal the disputed section of the aging report; disputes
  older than the configured threshold are escalated.

#### ACR-RPT-011 — Provision, write-off, and recovery register

- **Question:** What did we provide, write off, and recover, and on what authority?
- **Grain:** One row per provision movement, write-off, or recovery.
- **Parameters:** Legal entity, period, reason, approver, customer, currency.
- **Columns:** Type, date, customer, items, gross, tax relief, provision applied, expense, recovery,
  reason, approver, journal reference.
- **Totals:** By type and period; allowance opening, movement, closing.
- **Drill-down:** Entry → write-off → item → journal.
- **Recipients:** ACR Manager, Tax Accountant, Auditor.
- **Reconciliation:** Allowance movement must equal the posted provision journals; write-offs must
  equal the reduction in open items (ACR-FR-041, ACR-FR-042).

#### ACR-RPT-012 — Interest and fee register

- **Question:** What interest and fees were charged, waived, or reversed, and on what basis?
- **Grain:** One row per interest charge or dunning fee.
- **Parameters:** Legal entity, period, customer, status, currency.
- **Columns:** Type, customer, item, principal, rate, days, amount, currency, status, waiver
  reference, journal reference.
- **Totals:** Charged, waived, reversed, by period and customer.
- **Drill-down:** Charge → item → journal.
- **Recipients:** ACR Manager, Collections Analyst, Tax Accountant.
- **Reconciliation:** Posted interest must equal the interest income account balance; waivers must
  carry approval evidence (ACR-FR-044).

#### ACR-RPT-013 — Withholding certificate register

- **Question:** Which withheld amounts are outstanding, and which certificates are missing?
- **Grain:** One row per withholding line.
- **Parameters:** Legal entity, jurisdiction, customer, period, certificate status.
- **Columns:** Invoice, customer, jurisdiction, code, base, rate, withheld amount, certificate
  reference, certificate status, age, receivable-from.
- **Totals:** Withheld by jurisdiction and customer; certificates outstanding.
- **Drill-down:** Withholding line → invoice → certificate evidence.
- **Recipients:** Tax Accountant, ACR Manager.
- **Reconciliation:** Total withholding receivable must equal `AR_WITHHOLDING_RECEIVABLE`; missing
  certificates older than the configured period are escalated.

#### ACR-RPT-014 — Realized exchange gain and loss

- **Question:** What exchange result did settlement produce, and where did it come from?
- **Grain:** One row per receipt application in a foreign currency.
- **Parameters:** Legal entity, application date range, currency pair, customer, gain/loss.
- **Columns:** Document, customer, item currency, applied amount, initial rate, cash amount, receipt
  rate, relieved functional, cash functional, gain or loss, journal reference, reversal flag.
- **Totals:** Gains, losses, net by currency pair and period.
- **Drill-down:** Application → item → journal.
- **Recipients:** Treasury, ACR Manager, Auditor.
- **Reconciliation:** Net realized result must equal the movement in the FX gain and loss accounts;
  cumulative result per item must equal the difference between total cash and initial recognition
  (INV-11).

#### ACR-RPT-015 — Posting exception queue

- **Question:** Which ACR documents are not posted, and why?
- **Grain:** One row per unposted or rejected document or journal.
- **Parameters:** Legal entity, date range, error class, owner, age.
- **Columns:** Document, type, amount, currency, status, error code, business message, first failure,
  last attempt, retry count, owner, required action.
- **Totals:** Count and value by error class and age.
- **Drill-down:** Document → journal attempt → error detail.
- **Recipients:** ACR Specialist, ACR Manager.
- **Reconciliation:** No document may remain in this queue at period close without an explicit
  deferral reason (ACR-BR-081).

#### ACR-RPT-016 — Expected receipts and cash forecast

- **Question:** What cash is expected, when, and how confident is the expectation?
- **Grain:** One row per open item expected to be collected, with a promise overlay.
- **Parameters:** Legal entity, forecast horizon, currency, confidence basis.
- **Columns:** Customer, item, due date, expected date, outstanding amount, probability class
  (promised, on time, overdue, disputed), promise reference, historical collection rate.
- **Totals:** By week or month, by currency and confidence class.
- **Drill-down:** Item → customer payment history.
- **Recipients:** Treasurer, CFO, ACR Manager.
- **Reconciliation:** Forecast totals must start from the aging report and reconcile to it for the
  same as-of date.

#### ACR-RPT-017 — ACR control reconciliation

- **Question:** Does the receivables subledger agree with the ledger, and if not, where?
- **Grain:** One row per control purpose per ledger.
- **Parameters:** Legal entity, ledger, period, currency.
- **Columns:** Control purpose, subledger balance, ledger balance, difference, unexplained difference,
  rounding difference, open-item count, unposted journal count, last reconciliation, sign-off.
- **Totals:** Total difference, split into documented rounding and unexplained.
- **Drill-down:** Purpose → open items → journal.
- **Recipients:** ACR Manager, GNL accountant, Auditor.
- **Reconciliation:** This report is the reconciliation; an unexplained difference blocks close
  (ACR-FR-055, ACR-BR-082).

#### ACR-RPT-018 — Deposit and advance aging

- **Question:** What customer money is held before invoicing, and how old is it?
- **Grain:** One row per deposit or advance.
- **Parameters:** Legal entity, as-of date, customer, purpose, currency, age bucket.
- **Columns:** Customer, purpose, currency, original, applied, refunded, available, received date, age
  days, expiry date, status.
- **Totals:** By purpose, age bucket, and currency.
- **Drill-down:** Deposit → receipt → applications and refunds.
- **Recipients:** ACR Manager, Treasurer.
- **Reconciliation:** Total available must equal the `AR_ADVANCE` and `AR_DEPOSIT` balances; deposits
  older than the configured threshold are reviewed for refund or revenue recognition.

#### ACR-RPT-019 — Collection performance and DSO

- **Question:** How well are receivables being collected, and is performance improving?
- **Grain:** One row per period and legal entity, with customer-level detail available.
- **Parameters:** Legal entity, period range, currency, segment, collector.
- **Columns:** Opening receivables, credit sales, cash collected, closing receivables, DSO, average
  days late, percentage overdue, percentage disputed, broken promises, write-off percentage,
  collection effectiveness index.
- **Totals:** Weighted DSO and percentages for the legal entity.
- **Drill-down:** Period → aging snapshot → customer.
- **Recipients:** CFO, ACR Manager, Treasurer.
- **Reconciliation:** Credit sales in the formula must equal invoiced amounts less credit notes for
  the period; closing receivables must equal the aging total.

#### ACR-RPT-020 — Customer balance confirmation

- **Question:** Has the customer confirmed the balance we believe is owed?
- **Grain:** One row per customer and confirmation cycle.
- **Parameters:** Legal entity, cycle, customer segment, currency, confirmation status.
- **Columns:** Customer, currency, balance confirmed, balance per ACR, difference, difference reason,
  confirmation date, confirming party, evidence reference, follow-up action.
- **Totals:** Confirmed amount, unconfirmed amount, total difference.
- **Drill-down:** Customer → statement → open items.
- **Recipients:** ACR Manager, Auditor, External audit.
- **Reconciliation:** Differences must be explained by a dispute, an unrecorded payment, or a timing
  item before the confirmation cycle closes.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The following capability pairs must not be held by the same actor, regardless of role assignment.
Where an organization is too small to separate them, a documented compensating control (independent
review or post-hoc audit) is recorded as an approved exception.

| ID | Capability A | Capability B | Risk controlled |
|---|---|---|---|
| SOD-01 | Capture or edit an invoice | Approve the same invoice | Fictitious or inflated revenue |
| SOD-02 | Capture a credit note | Approve the same credit note | Concealed receivable or revenue reduction |
| SOD-03 | Record a receipt | Apply the same receipt to open items | Misapplied cash and concealment of overdue items |
| SOD-04 | Apply a receipt | Reverse the same application | Manipulation of aging by reversing settlements |
| SOD-05 | Maintain a credit limit | Release a credit hold or approve an override | Self-granted credit |
| SOD-06 | Prepare a write-off | Approve the same write-off | Concealment of collectible receivables |
| SOD-07 | Approve a write-off | Post the same write-off | Unauthorized balance removal |
| SOD-08 | Prepare a refund | Approve the same refund | Diversion of customer funds |
| SOD-09 | Approve a refund | Confirm the bank payment of the same refund | Payment to an unauthorized beneficiary |
| SOD-10 | Maintain bank details for refunds | Approve the refund using those details | Payment diversion |
| SOD-11 | Maintain dunning profiles | Waive dunning fees or interest | Fee manipulation |
| SOD-12 | Calculate the provision | Approve the provision run | Earnings manipulation |
| SOD-13 | Manage credit bureau evidence | Approve the limit decision based on it | Evidence tampering |
| SOD-14 | Record a deposit | Refund the same deposit | Deposit diversion |

### 9.2 Approval Matrix

| Object | Condition | Required approval | Dual control |
|---|---|---|---|
| Invoice | Within limit and no exception | ACR Specialist approval authority only | No |
| Invoice | Credit hold or override | Credit Controller; ACR Manager above tolerance | No |
| Credit limit | Up to 250,000.00 in limit currency | Credit Controller | No |
| Credit limit | Above 250,000.00 or risk category D/E | ACR Manager | No |
| Credit override | Up to 5% of limit and up to 30 days | Credit Controller | No |
| Credit override | Above 5% or longer than 30 days | ACR Manager | No |
| Credit hold release | Any amount | Credit Controller or ACR Manager, not the actor who placed it | No |
| Credit note | Up to 5,000.00 in document currency | ACR Manager | No |
| Credit note | Above 5,000.00 | ACR Manager and Tax Accountant | No |
| Write-off | Up to 25,000.00 | ACR Manager | Yes, second reviewer |
| Write-off | Above 25,000.00 | CFO | Yes, second reviewer |
| Refund | Up to 10,000.00 | ACR Manager | No |
| Refund | Above 10,000.00 | ACR Manager and Treasurer | Yes |
| Interest waiver | Any amount | ACR Manager | No |
| Dunning fee waiver | Any amount | ACR Manager | No |
| Legal referral | Any amount above the legal threshold | ACR Manager | No |
| Provision run | Any movement | ACR Manager | Yes, Tax Accountant review |

Delegation is permitted only for a named deputy for a maximum of 30 consecutive days and is recorded
with the delegate, the delegator, the period, and the reason. A delegate may not approve an action
they prepared.

### 9.3 Audit Trail

The module retains, for every business object and every state change: the actor, the actor's role, the
timestamp, the action, the before and after summary of financially relevant fields, the reason where
one is required, and the source of the change (manual, scheduled, or interface).

Immutable evidence:

1. Posted invoices, credit notes, debit notes, and their lines, tax lines, and withholding lines.
2. Posted receipts, applications, reversals, and the complete application history of every receipt.
3. Credit limit history, every credit review decision, and every override with its expiry.
4. Every dunning run, letter, fee, waiver, promise, broken promise, and collection case note.
5. Every dispute, its evidence reference, resolution, and the document that settled it.
6. Every write-off, provision movement, recovery, and tax-relief decision.
7. Every refund, its approval chain, and its payment confirmation.
8. Every close result with its reconciliation evidence and sign-off.
9. Every interface message sent or received that changed business data, with its idempotency key.

Audit evidence is viewable by the Auditor role and by the ACR Manager, and is never editable by any
role. Evidence is retained after the business object is closed.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Open-item total by control purpose versus ledger `AR_TRADE` and related control accounts | Every period close and on demand | Zero, except documented rounding up to 1.00 in functional currency | Investigate; post an adjustment journal with evidence; block sign-off until resolved (ACR-E-024). |
| Unapplied cash total versus `AR_UNAPPLIED_CASH` | Daily and at close | Zero | Identify or refund the difference; escalate items older than the configured age. |
| Deposits and advances versus `AR_ADVANCE` and `AR_DEPOSIT` | Monthly and at close | Zero | Reconcile to receipts; review aged deposits for refund or application. |
| Withholding receivable versus `AR_WITHHOLDING_RECEIVABLE` | Monthly | Zero | Chase missing certificates; escalate aged balances. |
| Realized FX total versus FX gain and loss accounts | Monthly | Zero | Investigate rate or rounding differences; correct in the next period. |
| Provision allowance versus posted provision journals | Every provision run | Zero | Recalculate and correct before close. |
| Dunning fees and interest versus their income accounts | Monthly | Zero | Reconcile waived and reversed amounts. |
| Receipt confirmations versus bank credits | Every statement cycle | Zero at sign-off | Unconfirmed receipts are listed and aged; escalate per §7.7. |

Period controls:

1. Capture for a period closes at the announced cut-off; documents dated after cut-off post to the
   next open period.
2. A `SoftClosed` period accepts only adjustment postings from authorized roles, and the adjustment
   reason is recorded.
3. A `Closed` period accepts nothing; correction requires reopening by the ledger authority with a
   documented reason, or posting in the next open period with disclosure.
4. Closing the ACR subledger requires: no unposted journals, all receipts identified or escalated, all
   applications complete, dunning run for the period, interest and provision posted, and the control
   reconciliation signed off.
5. The close result records the actor, timestamp, difference, and evidence reference, and is handed to
   the ledger close.
6. Reopening a closed ACR period requires ACR Manager and GNL authority approval; the reopen and the
   subsequent re-close are both recorded.

### 9.5 Compliance and Retention

1. **Credit-loss accounting.** Provisioning follows the expected-credit-loss model for trade
   receivables where the applicable financial reporting framework requires it: an aging-based
   provision matrix with forward-looking adjustments supplied as parameter changes, not as hard-coded
   rates. The rates are jurisdiction- and framework-specific configuration, reviewed at least annually
   and on any material change in collection experience.
2. **Tax records.** Invoices, credit notes, debit notes, withholding certificates, and write-off tax
   relief evidence are retained for the period required by the applicable tax jurisdiction, and for
   at least the period required by the financial reporting framework, whichever is longer. The
   default retention period is 10 years from the end of the fiscal year of the document; a
   jurisdiction may set a longer period by configuration.
3. **Late-payment interest.** Interest rates, grace periods, and caps are jurisdiction-specific
   configuration with an effective date. Where a statutory regime applies, the configured rate may not
   fall below the statutory minimum and the calculation must use the statutory basis; the module
   records the legal basis and effective date with each rate change.
4. **Write-off tax relief.** The availability of output-tax relief on bad debts, the minimum aging
   period, and any required evidence are jurisdiction parameters with an effective date. The module
   never applies relief that the configuration does not permit for the document's jurisdiction.
5. **Data privacy.** Customer contact and bank details used in collections and refunds are limited to
   what the process requires. Access to collection notes and dispute evidence is restricted to the
   roles in §1.5; retention of collection notes follows the retention period above.
6. **Legal hold.** A customer or document under legal hold is excluded from purge regardless of the
   retention period, and the hold is released only by the legal authority named in the hold record.
7. **Audit access.** The Auditor role has read access to all retained evidence, including interface
   logs and approval chains, without the ability to change any record.

---

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. Each parameter states its scope, default,
allowed values, business effect, and effective timing. Scope is the legal entity unless stated
otherwise. Changes take effect from the next business transaction unless an effective date is stated.

| ID | Parameter | Type | Default | Allowed values | Business effect | Effective |
|---|---|---|---|---|---|---|
| ACR-CFG-001 | Credit policy defaults | object | `{"default_limit": "0.00", "limit_currency": "USD", "review_frequency_months": 12}` | Limit ≥ 0; any active currency; review 1–36 months | Supplies the limit and review frequency when a profile is created without them; a zero limit blocks all new credit until a profile is approved. | On profile creation |
| ACR-CFG-002 | Exposure components | object | `{"include_open_orders": true, "include_unapplied_cash": true, "include_deposits": true}` | Each true or false | Determines whether committed orders, unapplied cash, and available deposits enter the exposure calculation. Disabling orders requires a documented policy buffer. | Next exposure calculation |
| ACR-CFG-003 | Credit override policy | object | `{"tolerance_percent": "5.00", "max_days": 30, "require_reason": true}` | 0–25%; 1–90 days | Sets the Credit Controller's override authority; above it ACR Manager approval is required, and an override never exceeds the expiry. | Next override |
| ACR-CFG-004 | Auto-match policy | object | `{"threshold": 85, "date_window_days": 30, "amount_tolerance_percent": "1.00", "amount_tolerance_min": "25.00"}` | Threshold 50–100; window 1–90 days | Sets the score required for automatic application and the evidence window for amount and date matching. | Next match |
| ACR-CFG-005 | Short-pay tolerance | object | `{"amount": "25.00", "percent": "1.00"}` | Amount ≥ 0; percent 0–5 | A shortfall at or below the tolerance is treated as a deduction for review rather than an unexplained partial payment. | Next application |
| ACR-CFG-006 | Unapplied cash alert age | int | 30 | 1–180 days | Age at which unapplied cash is flagged for the Credit Controller and reported in ACR-RPT-005. | Next report run |
| ACR-CFG-007 | Dunning minimum amount | money | 10.00 | 0–1,000.00 in profile currency | Items below this amount are not dunned and appear in the run's blocked list. | Next run |
| ACR-CFG-008 | Late-interest policy | object | `{"reference_rate": "4.25", "margin_points": "8.00", "basis": 365, "grace_days": 0, "min_charge": "1.00", "cap_rate": "24.00"}` | Rate 0–50%; basis 360 or 365; grace 0–90 days | Sets the annual rate composition, day-count basis, grace period, minimum charge, and cap. Statutory regimes override the reference rate by effective-dated configuration. | Next accrual |
| ACR-CFG-009 | Provision matrix | array | `[{"bucket":"Current","rate":"0.005"},{"bucket":"1-30","rate":"0.02"},{"bucket":"31-60","rate":"0.05"},{"bucket":"61-90","rate":"0.15"},{"bucket":"91-180","rate":"0.40"},{"bucket":"over180","rate":"0.80"}]` | Each rate 0–1; every bucket must have a rate | Determines the required allowance; a change is effective for the next provision run and is disclosed as a change in estimate. | Next provision run |
| ACR-CFG-010 | Write-off approval threshold | money | 25,000.00 | 0–10,000,000.00 | Write-offs at or above the threshold require the next approval level and dual review. | Next write-off |
| ACR-CFG-011 | Refund approval threshold | money | 10,000.00 | 0–10,000,000.00 | Refunds at or above the threshold require ACR Manager and Treasurer approval. | Next refund |
| ACR-CFG-012 | Journal reversal date rule | enum | `NEXT_OPEN_PERIOD` | `SAME_PERIOD`, `NEXT_OPEN_PERIOD`, `SPECIFIED_DATE` | Chooses the posting date of reversal journals when the original period is closed. | Next reversal |
| ACR-CFG-013 | Rounding and tax rounding policy | object | `{"tax_rounding_level": "PER_TAX_LINE", "residual_tolerance": "1.00", "rounding_mode": "HALF_UP"}` | Level `PER_TAX_LINE` or `PER_DOCUMENT`; tolerance 0–10.00 | Controls whether tax rounds per line or per document, and the residual above which posting is blocked instead of posted to `ROUNDING`. | Next posting |
| ACR-CFG-014 | Aging bucket definition | array | Current, 1–30, 31–60, 61–90, 91–180, over 180 | Contiguous, non-overlapping, covering all positive ages | Defines the buckets used by aging, the provision matrix, and all aging reports. | Next report run |
| ACR-CFG-015 | PDC application basis | enum | `AT_CLEARANCE` | `AT_CLEARANCE`, `AT_DEPOSIT`, `AT_RECEIPT` | Decides whether a cheque settles the receivable at clearance, deposit, or registration. `AT_RECEIPT` uses `PDC_CHEQUE_IN_HAND`; `AT_DEPOSIT` uses `PDC_RECEIVED_CLEARING`; `AT_CLEARANCE` uses `PDC_RECEIVED_CLEARING` at clearing. PDC always owns the bank leg when present. | Next PDC request |
| ACR-CFG-016 | Write-off tax relief | object | `{"enabled": true, "min_days_overdue": 180, "jurisdiction": "AE"}` | Enabled flag; days 0–720; jurisdiction per tax regime | Permits output-tax relief on bad debts only when the jurisdiction and aging conditions are met. | Next write-off |
| ACR-CFG-017 | Automatic offset | object | `{"enabled": false, "order": ["UNAPPLIED_CASH", "OVERPAYMENT", "DEPOSIT", "CREDIT_NOTE"]}` | Enabled flag; any order of the four sources | Applies available credit to new invoices at posting; disabled means manual application only. | Next invoice posting |
| ACR-CFG-018 | Manual rate policy | object | `{"allowed": false, "authority_role": "TREASURER", "max_deviation_percent": "2.00"}` | Allowed flag; role; 0–10% | Permits a manual exchange rate within a deviation band from the latest published rate, recorded as a manual override. | Next document |
| ACR-CFG-019 | Receipt confirmation policy | object | `{"require_confirmation_before_application": false, "require_second_review_when_manual": true}` | Each true or false | Requires bank confirmation before cash is applied, and requires a second review when confirmation is manual (CSB absent). | Next receipt |
| ACR-CFG-020 | Statement and dunning cycle | object | `{"statement_cycle": "MONTHLY", "dunning_run_frequency": "WEEKLY", "statement_day": 5}` | Cycle `WEEKLY`, `MONTHLY`, `QUARTERLY`; run frequency `DAILY`, `WEEKLY`, `MONTHLY` | Sets when statements and dunning runs are produced and the statement cut-off day. | Next cycle |

---

## 11. Edge Cases and Error Handling

| ID | Condition | Handling | Resulting state |
|---|---|---|---|
| EC-01 | One receipt pays several invoices and exceeds their total | Apply to the referenced invoices up to their outstanding amounts; the surplus stays unapplied cash and is reported in ACR-RPT-005. | Receipt `Applied` or `PartiallyApplied`; surplus available for reapplication or refund. |
| EC-02 | Receipt currency differs from the invoice currency | Apply only when cross-currency is configured (ACR-BR-037); otherwise reject with ACR-E-010 and record the customer's remittance currency. | Receipt remains available; item unchanged. |
| EC-03 | Invoice reversal requested after partial settlement | Block the reversal; require a credit note for the unsettled balance and a separate correction for the settled portion, or reverse the applications first. | Invoice stays `PartiallySettled`; correction path recorded. |
| EC-04 | Credit note exceeds the invoice's open balance | Reject with ACR-E-014 when invoice-referenced; offer an on-account credit note for the excess, which credits unapplied cash (PT-03). | Invoice unchanged; on-account credit available if chosen. |
| EC-05 | Same customer invoice number used in a different fiscal year | Allow it; uniqueness is scoped to customer and fiscal year (ACR-BR-012). | New invoice created with its own internal identity. |
| EC-06 | Customer enters insolvency or legal proceedings | Block dunning and interest, set the case to `Legal`, and require ACR Manager approval for any further action. | Items excluded from dunning; reported in ACR-RPT-009. |
| EC-07 | Payment received before any invoice exists | Record as a deposit or advance (PT-11), not as a receipt applied to nothing; apply it when the invoice posts. | Deposit `Available`; receivable created later and settled from the deposit. |
| EC-08 | Funds arrive with a value date in a closed period | Post the receipt in the next open period using the actual value date for exchange purposes; disclose the period difference at close. | Receipt posted in the open period; prior period unchanged. |
| EC-09 | A cheque clears and later bounces across a period boundary | Reinstate the receivable in the current open period; do not restate the closed period; disclose the reinstatement as a post-close event. | Item returns to `Open`; current-period loss of settlement disclosed. |
| EC-10 | Revaluation by MCR changed the carrying amount before settlement | Recognize realized FX against the item's initial rate, not the revalued amount; the revaluation difference remains MCR's. | Realized FX posted per ACR-CALC-015; no double counting. |
| EC-11 | Receipt in a currency the bank account does not accept | Reject at capture with ACR-E-037 and suggest an account that accepts the currency. | No receipt created. |
| EC-12 | Write-off of an invoice with several tax rates | Allocate the gross amount and tax relief pro rata by tax line before applying the provision (ACR-CALC-012). | Write-off portions sum exactly to the gross amount. |
| EC-13 | Dispute raised against an item already written off | Reject the dispute; the item is no longer an open receivable. Offer a write-off reversal if the objection is valid. | No dispute created; case referred to the ACR Manager. |
| EC-14 | Refund requested for a receipt already reversed | Reject with ACR-E-039; the value no longer exists. | No refund created. |
| EC-15 | Dunning run date falls on a non-working day | Permit the run; date the notices the next working day and record both dates. | Notices issued with adjusted issue date. |
| EC-16 | Customer disputes part of an item after a partial payment | Record the dispute against the undisputed remaining balance; keep the paid portion settled. | Item `Disputed` for the disputed amount only. |
| EC-17 | Customer master data changes after invoicing | Use the invoice snapshot; do not rewrite the invoice or the open item's customer details. | Snapshot stable (INV-06, §2.2.1). |
| EC-18 | Two actors attempt the same approval or override | Accept the first committed decision; reject the second as already decided and show the recorded decision. | Single approval evidence; no duplicate effect. |
| EC-19 | A recurring template is deactivated mid-period | Stop future generation; keep already generated invoices and their schedules. | No new invoice; history retained. |
| EC-20 | A statement is generated for a customer with only a credit balance | Generate the statement showing the credit balance and no receivable; do not suppress it. | Statement `Generated`; balance labelled as credit. |

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

| ID | Assumption | Impact if wrong |
|---|---|---|
| ASM-001 | Each legal entity posts to one primary ledger with one functional currency; secondary ledgers receive the same journals by ledger-specific mapping. | Multi-ledger posting rules and the control reconciliation would need a per-ledger dimension. |
| ASM-002 | The customer master provides a stable customer identifier and, where used, a credit group; ACR stores both as snapshots. | Credit group aggregation and statements would need a local grouping entity. |
| ASM-003 | Payment terms and tax codes are maintained outside ACR and are effective-dated. | ACR would need to own term and tax maintenance, expanding scope. |
| ASM-004 | Bank credit confirmation can be performed manually with a documented second review when CSB is absent. | The standalone mode would not be acceptable for cash control. |
| ASM-005 | The business does not factor, securitize, or pledge receivables in this release. | Factoring proceeds, derecognition, and disclosure requirements are out of scope. |
| ASM-006 | Revenue recognition is point-in-time unless a line carries a service period and deferred months. | Contracts with multiple performance obligations would need contract accounting outside this module. |

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| ACR-OQ-001 | Should unapplied cash reduce credit exposure by default, or only when it is designated as available for offset? | Exposure, limit utilization, and hold decisions differ. | Keep the current default (reduce by all unapplied cash) and review after one quarter of data; the parameter ACR-CFG-002 allows change without redesign. |
| ACR-OQ-002 | Should disputed items be excluded from the provision matrix and provided separately? | Provision amount and dispute-aging reporting. | Current default includes disputed items in their aging bucket. Decide with the auditors; if excluded, a separate dispute-provision rate is required. |
| ACR-OQ-003 | Does ACR or CSB post the bank leg of a customer receipt? | Double posting or missing cash if the boundary is implemented inconsistently. | Working rule: ACR posts the bank leg once and CSB posts only charges, interest, and adjustments; this matches the CSB ownership rule that the transaction-owning module posts the principal and bank leg. Confirmation remains a project-level governance item, not an implementation blocker. |
| ACR-OQ-004 | Is retention a separate open item or part of the invoice receivable? | Aging, dunning, and cash application behavior. | Current design creates a separate open item due at the retention release date. Confirm with the construction or contracting business. |
| ACR-OQ-005 | Should on-account credit notes reduce credit exposure immediately? | Credit decisions and limit utilization. | Current design treats them as available credit (ACR-CFG-017 order). Confirm whether finance prefers to exclude them until applied. |
| ACR-OQ-006 | Do any operating jurisdictions require compounding late-payment interest? | Interest calculation and legal compliance. | Current design is simple interest only, per the EU regime. Add a jurisdiction-specific compounding rule as configuration if a jurisdiction requires it, with legal sign-off. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|---|
| S-01 | Directive 2011/7/EU on combating late payment in commercial transactions | European Parliament and Council, via EUR-Lex | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32011L0007 | 2026-12-06 | Late-payment interest as simple daily interest at the reference rate plus at least eight percentage points; fixed compensation for recovery costs; 30-day and 60-day payment periods; instalment schedules where interest applies only to overdue amounts. |
| S-02 | Oracle Receivables User Guide — Receipts and Applications | Oracle | https://docs.oracle.com/cd/E18727_01/doc.121/e13522/T355475T382159.htm | 2026-12-06 | Receipt types, unidentified receipts, unapplied and on-account cash, partial and multi-invoice application, application reversal, and the realized foreign-exchange calculation for cross-currency applications. |
| S-03 | Top 9 IFRS 9 Impairment Considerations for Non-Financial Institutions | PwC Viewpoint (Canada) | https://viewpoint.pwc.com/dt/ca/en/pwc/accounting_consulting_services_acs/newsletters/internal-external-newsletters-(conrefs)/Externally-Available-Newsletters-/IFRS/2017063_top_9_ifrs_9_CA.html | 2026-12-06 | The simplified approach for trade receivables and the use of a provision matrix to measure lifetime expected credit losses (IFRS 9.B.5.35, illustrative example 12). Only the opening section of the page was retrievable; the citation is limited to that concept. |

No source code, database schema reference, decompiled artifact, private API documentation, or leaked
material was used. All three sources were opened during authorship. Vendor configuration screens and
transaction codes visible in search results were not used as requirements.

### 13.2 Derivation Notes

**Sourced (S).** The following statements are informed by the sources above and are marked where they
appear:

- S: Late-payment interest is simple interest calculated daily on the overdue amount, at a reference
  rate plus a margin, with a fixed minimum compensation for recovery costs (S-01). Reflected in
  ACR-CALC-013, ACR-FR-044, ACR-CFG-008, and §9.5.3.
- S: Instalment schedules do not remove late-payment interest on missed instalments; interest is
  calculated on the overdue amount only (S-01). Reflected in ACR-FR-044 and ACR-ALG-008.
- S: Commercial payment periods are commonly 30 or 60 days, and a payment period longer than 60 days
  requires express agreement (S-01). Reflected as the configurable due-date bases and the default term
  patterns in ACR-CALC-001, not as a universal rule.
- S: A receipt may be unidentified, unapplied, or on-account, and only an identified receipt can be
  applied; cross-currency application produces a realized gain or loss computed as allocated receipt
  value less amount applied, both in functional currency (S-02). Reflected in ACR-FR-020 to ACR-FR-022,
  ACR-CALC-015, and ACR-ALG-004.
- S: Trade receivables without a significant financing component may be provided for using a provision
  matrix under the IFRS 9 simplified approach (S-03). Reflected in ACR-FR-041, ACR-CALC-011, and
  ACR-CFG-009 as a parameterized matrix, not as a fixed accounting policy.

**Derived (D).** The following are this project's own business analysis and carry no third-party
claim:

- D: The exposure formula (open receivables + open orders − unapplied cash − deposits) and the hold
  decision procedure (ACR-CALC-006, ACR-ALG-002). Commercial credit practice varies; the formula is a
  deliberate, parameterized design.
- D: The match-scoring model and threshold (ACR-ALG-003), the short-pay disposition rules
  (ACR-ALG-005), and the deduction routing.
- D: The dunning level, fee, and escalation model (ACR-ALG-007, ACR-FR-033 to ACR-FR-037), including
  broken-promise escalation and the legal-referral threshold.
- D: The write-off split between provision, expense, and tax relief (ACR-CALC-012), and the recovery
  treatment without reinstatement.
- D: The account-purpose set, the posting templates, and every worked journal in §7.6. They follow
  double-entry principles and the canonical purpose vocabulary restated in this document.
- D: The boundary decisions in §7.1, in particular that ACR posts the bank leg of a customer receipt
  once and CSB does not re-post it; that ACR requests PDC registration and consumes lifecycle events;
  and that netting is posted to a clearing purpose from both sides.
- D: All state machines, invariants, reports, controls, and configuration defaults.
- D: The retention period of 10 years and the legal-hold behavior are stated as defaults; they are
  jurisdiction parameters, not legal advice.

**Jurisdiction-specific content.** Late-payment interest rates and caps, write-off tax relief
availability and minimum aging, withholding rules, and retention periods are configuration with an
effective date and a stated jurisdiction. No jurisdiction-specific rate or threshold is asserted as a
universal rule in this specification.

---

## Appendix A. Requirement Index

All 55 functional requirements, with priority and location. Priorities are MoSCoW as defined in §3.

| ID | Title | Priority | Section |
|---|---|---|---|
| ACR-FR-001 | Capture a direct customer invoice | Must | §3.1 |
| ACR-FR-002 | Invoice against an order and delivery reference | Must | §3.1 |
| ACR-FR-003 | Generate recurring invoices from a template | Should | §3.1 |
| ACR-FR-004 | Milestone and installment invoicing | Should | §3.1 |
| ACR-FR-005 | Issue a credit note | Must | §3.1 |
| ACR-FR-006 | Issue a debit note | Should | §3.1 |
| ACR-FR-007 | Determine the revenue account for each line | Must | §3.2 |
| ACR-FR-008 | Create a deferred revenue schedule | Should | §3.2 |
| ACR-FR-009 | Release deferred revenue on schedule | Should | §3.2 |
| ACR-FR-010 | Bill an intercompany receivable | Should | §3.2 |
| ACR-FR-011 | Determine output tax | Must | §3.3 |
| ACR-FR-012 | Apply customer withholding tax | Must | §3.3 |
| ACR-FR-013 | Correct output tax on a posted invoice | Should | §3.3 |
| ACR-FR-014 | Maintain a customer credit profile | Must | §3.4 |
| ACR-FR-015 | Calculate credit exposure | Must | §3.4 |
| ACR-FR-016 | Apply a credit check and hold at invoice approval | Must | §3.4 |
| ACR-FR-017 | Perform a periodic credit review | Should | §3.4 |
| ACR-FR-018 | Record credit insurance and security | Could | §3.4 |
| ACR-FR-019 | Override a credit limit | Must | §3.4 |
| ACR-FR-020 | Record a customer receipt | Must | §3.5 |
| ACR-FR-021 | Capture a remittance advice as a receipt batch | Should | §3.5 |
| ACR-FR-022 | Record and resolve an unidentified receipt | Must | §3.5 |
| ACR-FR-023 | Reverse a receipt | Must | §3.5 |
| ACR-FR-024 | Match receipts automatically | Must | §3.6 |
| ACR-FR-025 | Apply a receipt manually | Must | §3.6 |
| ACR-FR-026 | Handle partial application and unapplied cash | Must | §3.6 |
| ACR-FR-027 | Record a short payment and its deduction | Must | §3.6 |
| ACR-FR-028 | Reapply unapplied cash | Should | §3.6 |
| ACR-FR-029 | Reverse a receipt application | Must | §3.6 |
| ACR-FR-030 | Derive due dates from payment terms | Must | §3.7 |
| ACR-FR-031 | Create and reschedule an installment plan | Should | §3.7 |
| ACR-FR-032 | Apply an early-payment discount | Should | §3.7 |
| ACR-FR-033 | Maintain dunning profiles | Must | §3.8 |
| ACR-FR-034 | Run dunning and issue notices | Must | §3.8 |
| ACR-FR-035 | Charge dunning fees | Should | §3.8 |
| ACR-FR-036 | Record a promise to pay | Should | §3.8 |
| ACR-FR-037 | Handle a broken promise and escalate | Should | §3.8 |
| ACR-FR-038 | Manage a collection case and legal referral | Should | §3.8 |
| ACR-FR-039 | Raise and evaluate a dispute | Must | §3.9 |
| ACR-FR-040 | Resolve a dispute | Must | §3.9 |
| ACR-FR-041 | Calculate the bad-debt provision | Must | §3.10 |
| ACR-FR-042 | Write off a receivable | Must | §3.10 |
| ACR-FR-043 | Record a recovery of a written-off amount | Should | §3.10 |
| ACR-FR-044 | Charge late-payment interest | Should | §3.11 |
| ACR-FR-045 | Record and apply a customer deposit | Should | §3.12 |
| ACR-FR-046 | Refund a customer credit balance | Must | §3.12 |
| ACR-FR-047 | Offset a credit balance against invoices | Should | §3.12 |
| ACR-FR-048 | Register a received post-dated cheque | Should | §3.13 |
| ACR-FR-049 | Reinstate a receivable after a bounced cheque | Should | §3.13 |
| ACR-FR-050 | Net a receivable against a supplier balance | Could | §3.14 |
| ACR-FR-051 | Select and snapshot the exchange rate | Must | §3.15 |
| ACR-FR-052 | Recognize realized exchange differences on application | Must | §3.15 |
| ACR-FR-053 | Produce an aging of receivables | Must | §3.16 |
| ACR-FR-054 | Issue a customer statement | Should | §3.16 |
| ACR-FR-055 | Close the receivables subledger | Must | §3.16 |

**Coverage summary:** 30 Must, 23 Should, 2 Could, 0 Won't. The two `Could` requirements
(ACR-FR-018 credit insurance, ACR-FR-050 netting) may be deferred without blocking go-live; their data
structures remain in the domain model so that they can be enabled later without migration.

**Identifier gaps.** Numbering contains deliberate gaps. Reserved numbers were never issued and are
never reused, so a gap indicates a retired or reserved item rather than a missing requirement. All
referenced identifiers in this document resolve to a definition in the same file.

**Other identifier families used in this document:**

| Family | Range | Count | Location |
|---|---|---|---|
| Business rules | ACR-BR-001 … ACR-BR-082 | 82 | §4.1 |
| Calculation rules | ACR-CALC-001 … ACR-CALC-017 | 17 | §4.2 |
| Validation rules | ACR-VAL-001 … ACR-VAL-024 | 24 | §4.3 |
| Algorithms | ACR-ALG-001 … ACR-ALG-010 | 10 | §5 |
| Processes | ACR-PROC-001 … ACR-PROC-007 | 7 | §6 |
| Interfaces | EXT-ACR-GNL-01/02, EXT-ACR-MCR-01/02, EXT-ACR-CSB-01, EXT-ACR-PDC-01, EXT-ACR-ACP-01, EXT-ACR-TAX-01, EXT-ACR-CRB-01, EXT-ACR-ORD-01 | 10 | §7.2, §7.3 |
| Published events | evt.acr.* | 11 | §7.4 |
| Consumed events | evt.pdc.*, evt.mcr.*, evt.gnl.*, evt.csb.* | 7 | §7.5 |
| Posting templates | PT-01 … PT-18 | 18 | §7.6.3 |
| Reports | ACR-RPT-001 … ACR-RPT-020 | 20 | §8 |
| Configuration | ACR-CFG-001 … ACR-CFG-020 | 20 | §10 |
| Business errors | ACR-E-001 … ACR-E-047, ACR-E-049 | 47 issued | §4.4 |
| Open questions | ACR-OQ-001 … ACR-OQ-006 | 6 | §12.2 |
| Assumptions | ASM-001 … ASM-006 | 6 | §12.1 |
| Edge cases | EC-01 … EC-20 | 20 | §11 |
| Contract tests | CTS-01 … CTS-32 | 32 | §7.8 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Aging bucket | A configured time band measured from an open item's due date, used to classify, report, and provide for receivables. |
| Allocation | The distribution of a receipt, credit note, or deposit amount across one or more open items. Also called application. |
| Application | The recorded act of settling part or all of an open item with receipt, credit, deposit, or write-off value. |
| Auto-match | The rule-based selection and scoring of open items for a receipt without manual intervention. |
| Bank confirmation | Evidence that a recorded receipt was credited to the named bank account on a value date. |
| Bounce | The dishonour of a cheque by the drawee bank, which reinstates the receivable. |
| Chargeback | A card payment reversed by the cardholder's bank; recorded as a receipt reversal with a card-specific reason. |
| Clearing account | A ledger account that temporarily holds one side of a transaction until the matching side is posted, and which must net to zero. |
| Collection case | A focused collection effort for a customer, with severity, owner, notes, promises, and escalation. |
| Control account purpose | The account purpose used for the subledger control balance, reconciled to the open-item total. |
| Credit exposure | The measured amount at risk for a customer: open receivables plus committed unbilled orders, less unapplied cash and available deposits. |
| Credit group | A set of customers assessed together for credit exposure and limits. |
| Credit hold | A block on releasing new invoices or deliveries until a credit decision is recorded. |
| Credit insurance | A policy that covers a percentage of losses from customer default, recorded against a credit profile. |
| Credit limit | The maximum approved exposure for a customer, in a stated currency, with an optional expiry. |
| Credit note | A document that reduces a receivable for a return, adjustment, rebate, or dispute settlement. |
| Days sales outstanding (DSO) | The average number of days credit sales remain uncollected. |
| Debit note | A document that increases a receivable without a new sale. |
| Deduction | An amount withheld by a customer from a payment, with a stated reason. |
| Deferred revenue | Billed or received consideration for which the performance obligation is not yet satisfied. |
| Deposit (customer) | Value received before invoicing, held as a liability until applied or refunded. A security deposit uses the `AR_DEPOSIT` purpose; a goods advance or retainer uses `AR_ADVANCE`. |
| Dispute | A customer's formal objection to all or part of an open item, which freezes dunning. |
| Dunning | The structured, escalating process of reminding a customer of overdue amounts. |
| Dunning level | The escalation step assigned to an overdue item, derived from days overdue and the profile. |
| Dunning run | One execution of dunning selection, level assignment, fee charging, and notice creation. |
| Escalation | Movement of a collection case to a higher severity, owner, or legal referral. |
| Grace period | Days after the due date before interest, dunning, or a fee applies. |
| Installment plan | The dated split of a receivable into portions, from a payment term or an approved reschedule. |
| Late-payment interest | Simple interest on overdue principal under a contractual or statutory rule. |
| Legal referral | Transfer of a collection case to legal counsel, with ACR Manager approval, stopping dunning. |
| Netting | Offsetting a customer receivable against a supplier payable for the same business partner, producing one settlement. |
| Open item | The subledger record of an amount receivable with its own due date and settlement progress. |
| Override | An approved exception to a credit limit, tolerance, or policy threshold, with actor, reason, and expiry. |
| PDC (post-dated cheque) | A cheque dated in the future, held in custody until maturity and presented on or after that date. |
| Promise to pay | A customer commitment to pay stated items by a stated date, recorded by a collections analyst. |
| Broken promise | A promise whose date passed without the promised amount being received. |
| Provision (allowance) | The estimated expected credit loss on receivables, recorded against the receivable balance. |
| Realized exchange difference | The difference between the functional value of a receivable at recognition and the functional value of the consideration received at settlement. |
| Receipt | A record of value received from a customer by cash, cheque, transfer, card, or online reference. |
| Recovery | A payment received for an amount previously written off. |
| Refund | An approved payment of a customer credit balance. |
| Remittance advice | The customer's statement of which invoices a payment covers, used as matching evidence. |
| Retention | A portion of an invoice withheld by the customer until a milestone or warranty period ends. |
| Revenue purpose | The configured classification on an invoice line that resolves to a revenue account. |
| Short pay | A receipt smaller than the open amount it references. |
| Statement | A periodic notice to a customer listing movements and the closing balance. |
| Suspense | A holding classification for value that cannot yet be attributed to a customer or document. |
| Third-party payment | A receipt applied to another customer's items, permitted only under an explicit configuration and override. |
| Tolerance | A configured amount or percentage within which a difference is accepted without an exception. |
| Unapplied cash | Identified receipt value not yet allocated to an open item; a liability, never revenue. |
| Unidentified receipt | Receipt value for which the paying customer is unknown; it cannot be applied. |
| Value date | The date on which funds are available to the business; used as the exchange date for foreign-currency receipts. |
| Withholding (customer) | Tax the customer deducts from payment and remits to a tax authority on the supplier's behalf. |
| Write-off | The approved removal of an uncollectible amount from receivables. |

---

## Appendix C. Standalone Build Checklist

A team implementing this module with no other module implementation must be able to complete every
item below using only this specification.

**Data and state**

- [ ] Implement all 25 owned entities in §2.1 with their fields, types, required flags, and invariants.
- [ ] Implement the 13 external entity views in §2.2 as injected data sources with the stated fallback.
- [ ] Implement the 11 state machines in §2.4 with every guard and side effect, including reversal and
      reopen paths.
- [ ] Enforce the 14 invariants in §2.5 at the stated check points.

**Rules and calculations**

- [ ] Implement the 82 business rules in §4.1 with their timing and error.
- [ ] Implement the 17 calculations in §4.2 with the stated rounding points.
- [ ] Implement the 24 validation rules in §4.3 before their dependent business rules.
- [ ] Implement the 47 business errors in §4.4 with the stated class and recovery, using the exact
      identifiers.
- [ ] Implement the 10 algorithms in §5 with preconditions, postconditions, and errors.

**Interfaces and posting**

- [ ] Implement the journal schema, purposes, templates, period rules, rounding rules, and idempotency
      of §7.6.
- [ ] Build the GNL stub of EXT-ACR-GNL-01 and EXT-ACR-GNL-02: balanced-journal acceptance, closed-period
      rejection, duplicate rejection, deterministic journal identifiers, and a stub purpose table.
- [ ] Build stubs for every optional interface in §7.3, including their duplicated, failing, and
      unavailable paths.
- [ ] Publish the 11 events in §7.4 with version, key, and payload, and consume the 7 events in §7.5
      with duplicate, out-of-order, and unknown handling.
- [ ] Pass the 32 contract test scenarios in §7.8.

**Standalone profiles**

- [ ] Run with the GNL stub, single currency, no CSB, no PDC, no ACP, no tax service, and no bureau.
- [ ] Demonstrate manual deposit confirmation with second review.
- [ ] Demonstrate that PDC receipts are disabled cleanly when the register is absent, and that a
      cheque can be recorded as an immediate receipt only under an approved policy.
- [ ] Demonstrate that every journal still balances with the stub and that every document reaches a
      terminal or correctable status.

**Reports and controls**

- [ ] Produce the 20 reports in §8 with the stated grain, parameters, totals, and reconciliation
      purpose.
- [ ] Enforce the 14 segregation-of-duties pairs in §9.1 and the approval matrix in §9.2.
- [ ] Record the audit evidence in §9.3 for every state change.
- [ ] Execute the reconciliations in §9.4 and block close on an unexplained break.
- [ ] Apply the retention and legal-hold rules in §9.5 as configuration.

**Configuration and acceptance**

- [ ] Seed the 20 configuration parameters in §10 with their defaults.
- [ ] Seed a chart of account purposes covering every purpose used by the templates in §7.6.3.
- [ ] Seed at least one payment term per due-date basis, one dunning profile with at least three
      levels, one provision matrix, and one aging bucket set.
- [ ] Execute the acceptance criteria of all 55 requirements in §3 and record the evidence.
- [ ] Verify all arithmetic in §4.2, §5, and §7.6.4 against the stated numbers.

**Definition of done.** The module is done for acceptance when every box above is checked, every
requirement in Appendix A has passed its acceptance criteria, and the ACR control reconciliation of
ACR-RPT-017 returns zero unexplained difference in a full simulated period that includes an invoice, a
credit note, a foreign-currency receipt with partial application, a short payment, a dispute, a
dunning run, a provision, a write-off, a recovery, a deposit, a refund, a PDC receipt with a bounce,
and a netting.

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

**Global data in this module:** no owned global entity; customer, tax-code, currency, and bank views are global or external references.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| CustomerInvoice | `(tenant_id, legal_entity_id, customer_id, invoice_number, fiscal_year)` |
| Receipt | `(tenant_id, legal_entity_id, receipt_number)` |
| DunningRun | `(tenant_id, legal_entity_id, dunning_run_number)` |
| CustomerOpenItem | `(tenant_id, legal_entity_id, open_item_id)` |
| CreditProfile | `(tenant_id, customer_id, legal_entity_id)` |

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
