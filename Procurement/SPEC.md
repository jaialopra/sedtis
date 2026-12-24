---
module_id: PUR
module_name: Procurement
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [MDM, INV, ACP, GNL]
  optional: [VAT, GEC, MCR]
provides_to: [MDM, INV, ACP, GNL, GEC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Procurement — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Procurement module (PUR) at shared-dictionary version 2.0.0: supplier qualification, purchase requisitions, approval, RFQ and comparative bid analysis, purchase orders, blanket agreements, delivery schedules, partial receipts, purchase returns, invoice matching, supplier scorecards, budget commitments, tax and import evidence, and audit. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Procurement module (PUR) turns an internal business need into a controlled supplier commitment, a
receipt of goods or acceptance of services, and an evidence pack that Accounts Payable can match to a
supplier invoice. It covers **purchase requisitions and approval**, **requests for quotation (RFQ)**,
**supplier quotations and comparative bid analysis**, **purchase orders**, **blanket and outline
agreements**, **delivery schedules**, **partial receipts**, **purchase returns**, **three-way match
preparation**, **supplier evaluation**, and **budget commitment control**.

PUR is a **sourcing, commitment, and evidence** module. It does not own the supplier master, the stock
ledger, the payable ledger, the general ledger, or tax rates. The supplier master belongs to Master
Data (MDM); physical stock and warehouse movements belong to Inventory (INV); the supplier invoice,
payable, and payment belong to Accounts Payable (ACP); journals, budgets, and periods belong to General
Ledger (GNL); tax determination belongs to the tax service (VAT); and import duty, customs value, and
declaration evidence belong to the excise and customs module (GEC). PUR requests, records, and hands
over; the owning module decides and posts.

The module is deliberately **commitment-centric**. A requisition is a request for authority to spend, a
purchase order is a commitment to a supplier, and a receipt is evidence that the commitment has been
partly or wholly fulfilled. PUR records these facts, enforces approval and budget policy, and produces
the match evidence that lets ACP pay only for what was ordered and received. No journal entry originates
in PUR; the accounting consequence is posted by Accounts Payable or General Ledger, with Inventory
supplying the stock and receipt facts.

PUR is also **supplier-performance aware**. It records delivery, quality, price, and responsiveness
inputs from its own documents and from receipt confirmations, calculates a transparent scorecard, and
feeds the standing back to sourcing decisions and to the supplier master.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every purchase is authorised before commitment | Every purchase order traces to an approved requisition, an approved award or agreement, or a recorded direct-order justification, with the approval band and approvers recorded. |
| Competition is real and comparable | Every RFQ above the configured threshold has at least the minimum number of qualified respondents, and every award has a documented comparison or a recorded sole-source justification. |
| Commitments are controlled | Every purchase order, change order, and blanket release has a budget check, an approval, and a commitment reference. |
| Receipts are accurate and partial delivery is normal | Every receipt line reconciles ordered, received, returned, and open quantities, within configured tolerances. |
| Suppliers are paid for what arrived | Every invoice match handoff compares order, receipt or service acceptance, and invoice, and states the variance and its disposition. |
| Supplier performance is visible | Every evaluated supplier has a period scorecard with criteria, weights, inputs, standing, and a sourcing consequence. |
| Import purchases carry customs evidence | Every import line above the configured threshold has a tariff classification, customs value, origin, and evidence reference for GEC. |
| The module works before its peers exist | Local supplier, item, warehouse, budget, and tax stubs allow a standalone procurement cycle to be accepted without MDM, INV, ACP, or GNL. |

### 1.3 In Scope

1. **Supplier qualification and sourcing readiness.** Procurement qualification status, approved
   supplier list by category, suspension and disqualification, and sourcing category setup.
2. **Purchase requisitions.** Header and lines, need-by date, delivery location, cost dimensions,
   estimated value, budget requirement, submission, approval, rejection, return, and consolidation.
3. **Approval policy.** Document value bands, approval authority, delegation, segregation of duties,
   approval evidence, and escalation.
4. **Requests for quotation.** RFQ creation from requisitions, supplier invitation, deadlines, sealed
   responses, clarification, and closing.
5. **Supplier quotations.** Capture, revision, validity, currency, delivery promise, payment terms,
   line pricing, and responsiveness.
6. **Comparative bid analysis.** Evaluated price, lead time, quality, commercial terms, weighted
   scoring, ranking, split award, and sole-source justification.
7. **Purchase orders.** Creation from requisition or quotation, approval, issue, supplier
   acknowledgement, delivery schedule, revision by change order, cancellation, and short close.
8. **Blanket and outline agreements.** Negotiated price and quantity framework, validity, call-off
   releases, consumption limits, indexation, and expiry.
9. **Delivery schedules.** Scheduled quantities and dates per order line, rescheduling, expediting,
   and lateness measurement.
10. **Goods receipt requests and returns.** Receipt request to INV, confirmation from INV, partial
    receipt, over-receipt and under-receipt tolerances, service acceptance, and return to supplier.
11. **Invoice matching handoff.** Three-way match evidence, price and quantity variance, tolerance
    evaluation, exception resolution, hold and release, and handoff to ACP.
12. **Supplier evaluation.** Delivery, quality, price, and responsiveness inputs; criteria and weights;
    period scoring; standing; warning and blocking actions; scorecard publication.
13. **Budget commitment.** Availability check, commitment, adjustment, consumption, release,
    override, and reconciliation to GNL budget.
14. **Tax and import evidence.** Tax determination request, tax code snapshot, tariff classification,
    customs value, origin, duty estimate, and evidence pack for GEC.
15. **Controls, audit, and reporting.** Segregation of duties, approval matrix, immutable evidence,
    retention, legal hold, reconciliation, and procurement reports.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Supplier master block, bank details, tax registration, and supplier onboarding | Owned by MDM. PUR reads a local supplier view, owns the procurement qualification, and publishes the scorecard standing. |
| Stock ledger, warehouse locations, stock valuation, and inventory postings | Owned by INV. PUR requests a receipt and consumes the confirmation. |
| Supplier invoice capture, payable, payment, withholding, and remittance | Owned by ACP. PUR supplies match evidence and PO terms; ACP posts the liability and pays. |
| Journal entries, account determination, fiscal periods, and budget ledger ownership | Owned by GNL. PUR requests a commitment and release; GNL owns the budget and the ledger. |
| Tax rates, tax codes, VAT return content, and tax determination rules | Owned by the tax service (VAT). PUR requests a determination and snapshots the result. |
| Customs declaration filing, duty computation, excise, and drawback | Owned by GEC. PUR supplies import evidence and consumes declaration status. |
| Physical inspection, quality inspection results, and non-conformance disposition | Owned by quality or INV. PUR consumes the accepted and rejected quantities. |
| Demand planning, MRP, production scheduling, and material requirements | Owned by planning or manufacturing. PUR receives a requisition or a planned need. |
| Project accounting, asset capitalization, and cost allocation rules | Owned by the project, fixed-asset, and ledger modules. PUR captures dimensions and flags. |
| Contract law advice, sanctions screening implementation, and supplier onboarding | External or owned by MDM compliance. PUR records evidence and blocks where policy requires. |
| UI layout, database schema, API protocol, and infrastructure | Project-wide exclusion. PUR defines business facts, rules, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Requester** | States the need, creates or submits a requisition, and confirms the business requirement. |
| **Department Manager** | Approves requisitions and orders within the departmental authority band. |
| **Procurement Manager** | Owns sourcing policy, approves sourcing decisions, and approves orders within the procurement authority band. |
| **Buyer** | Issues RFQs, captures quotations, prepares comparisons, creates orders, and expedites delivery. |
| **Category Manager** | Owns category strategy, approved supplier list, blanket agreements, and award decisions. |
| **Finance Controller** | Approves high-value commitments, budget overrides, and match exceptions outside tolerance. |
| **Budget Owner** | Confirms budget availability and accepts the commitment against the budget. |
| **Receiving Clerk** | Confirms what physically arrived; employed by INV and referenced here as the receipt confirmer. |
| **Accounts Payable Specialist** | Receives the match handoff, processes the supplier invoice, and resolves payables-side discrepancies. |
| **Supplier** | Receives the RFQ or order, submits a quotation, acknowledges the order, and delivers. |
| **Tax Specialist** | Confirms tax treatment and the tax code snapshot where the tax service is unavailable. |
| **Trade Compliance Officer** | Confirms tariff classification, origin, customs value, and import evidence. |
| **Procurement Administrator** | Maintains approval bands, tolerances, categories, sequences, and scorecard criteria. |
| **Internal Auditor** | Samples requisitions, awards, orders, receipts, matches, and approvals for evidence. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **PUR** | The Procurement module. |
| **Purchase requisition** | An internal request for authority to procure a stated quantity of goods or services by a stated date. |
| **Requisition line** | One requested item, service, or cost line with quantity, estimated price, need-by date, and delivery location. |
| **Sourcing event** | An RFQ or a documented sole-source decision that establishes the supplier and price basis for a requirement. |
| **RFQ** | A request for quotation issued to one or more qualified suppliers. |
| **Supplier quotation** | A supplier's offer of price, delivery, validity, and commercial terms in response to an RFQ or a direct request. |
| **Comparative bid analysis** | The documented comparison of responsive quotations using evaluated price and configured non-price criteria. |
| **Evaluated price** | The comparable cost of a quotation after freight, insurance, duty, non-recoverable tax, and discounts are allocated to the quoted quantity. |
| **Award** | The decision to source a requisition line or quantity from a selected quotation, in whole or in part. |
| **Purchase order** | A commitment to a supplier for stated lines, quantities, prices, delivery dates, and terms. |
| **Change order** | A controlled revision to an issued purchase order that changes value, quantity, price, delivery, or terms. |
| **Blanket agreement** | A framework with a supplier for repeat purchases at agreed prices or quantities over a validity period. |
| **Release order** | A purchase order created under a blanket agreement, consuming the agreement's value or quantity limit. |
| **Delivery schedule** | The dated quantities expected against an order line or agreement. |
| **Goods receipt request** | PUR's instruction to INV to receive a stated quantity against an order line. |
| **Receipt confirmation** | INV's confirmation of the quantity actually received, accepted, rejected, and posted. |
| **Partial receipt** | A receipt that fulfils only part of the ordered quantity, leaving the order line open. |
| **Purchase return** | The return of received goods to a supplier, with a corresponding reduction of the matched quantity. |
| **Three-way match** | The comparison of the purchase order, the receipt or service acceptance, and the supplier invoice. |
| **Match exception** | A price, quantity, tax, or terms difference outside the configured tolerance. |
| **Budget commitment** | A reservation of budget for an approved requisition or order, held in GNL's budget ledger. |
| **Functional currency** | The currency of the legal entity's ledger, used for approval thresholds and budget comparison. |
| **Scorecard** | A period evaluation of a supplier against weighted delivery, quality, price, and responsiveness criteria. |
| **Standing** | The score band and the sourcing action attached to it, such as preferred, watch, or blocked. |
| **Sole-source justification** | The recorded business reason for awarding without competition, with the approving authority. |
| **Exact decimal** | A base-10 value with no binary floating-point representation, equivalent to Java `BigDecimal` and stored as PostgreSQL `NUMERIC`. |
| **Tenant** | An isolated business customer of the platform; every tenant-scoped record carries `tenant_id`. |

---

## 2. Domain Model

### 2.1 Owned Entities

PUR owns requisitions, approvals, supplier qualifications, RFQs, quotations, bid comparisons, purchase
orders, change orders, blanket agreements, delivery schedules, receipt requests, purchase returns,
invoice match records, budget commitments, and supplier scorecards. It does not own the supplier
master, item master, stock ledger, payable ledger, ledger accounts, or tax rates.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key, every tenant-scoped unique key, foreign key, and index. Global reference entities
are limited to ISO currencies and ISO country codes, as restated in Appendix D. Every money, price,
rate, percentage, and quantity value is an exact decimal equivalent to Java `BigDecimal`, stored as
PostgreSQL `NUMERIC`; binary floating point is never used.

#### 2.1.1 PurchaseRequisition

```json
{
  "name": "PurchaseRequisition",
  "description": "An internal request for authority to procure goods or services by a required date.",
  "identity": ["tenant_id", "requisition_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "requisition_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "requester_id", "type": "uuid", "required": true},
    {"name": "department_id", "type": "uuid", "required": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "requisition_date", "type": "date", "required": true},
    {"name": "required_by_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "estimated_value", "type": "money", "required": true},
    {"name": "functional_value", "type": "money", "required": false},
    {"name": "exchange_rate", "type": "decimal(18,12)", "required": false},
    {"name": "rate_date", "type": "date", "required": false},
    {"name": "rate_source", "type": "string(40)", "required": false},
    {"name": "approval_band", "type": "string(40)", "required": false},
    {"name": "budget_commitment_id", "type": "ref(BudgetCommitment)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|PendingApproval|Approved|Rejected|Returned|Sourcing|Ordered|Closed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(RequisitionLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "estimated_value.amount = SUM(lines.estimated_line_value.amount)",
    "estimated_value.currency = currency",
    "required_by_date is not earlier than requisition_date",
    "an Approved requisition has ApprovalRecords for every level required by its approval band",
    "a Sourcing or Ordered requisition has an Approved status history"
  ],
  "lifecycle": "PUR-SM-001"
}
```

#### 2.1.2 RequisitionLine

```json
{
  "name": "RequisitionLine",
  "description": "One requested item or service with quantity, estimated price, need-by date, and delivery location.",
  "identity": ["tenant_id", "requisition_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "requisition_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "requisition_id", "type": "ref(PurchaseRequisition)", "required": true},
    {"name": "line_number", "type": "integer", "required": true},
    {"name": "item_id", "type": "uuid", "required": false},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "procurement_type", "type": "enum(STOCK|SERVICE|CAPITAL|IMPORT)", "required": true},
    {"name": "unit_of_measure", "type": "string(20)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "estimated_unit_price", "type": "money", "required": true},
    {"name": "estimated_line_value", "type": "money", "required": true},
    {"name": "non_recoverable_tax", "type": "money", "required": true},
    {"name": "need_by_date", "type": "date", "required": true},
    {"name": "delivery_location_id", "type": "uuid", "required": true},
    {"name": "cost_center_id", "type": "uuid", "required": false},
    {"name": "project_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "quantity > 0",
    "estimated_line_value.amount = ROUND_HALF_UP(quantity * estimated_unit_price.amount, currency_scale) + non_recoverable_tax.amount",
    "estimated_unit_price.currency = non_recoverable_tax.currency",
    "an IMPORT line has a country of origin and a tariff classification before award"
  ]
}
```

#### 2.1.3 ApprovalRecord

```json
{
  "name": "ApprovalRecord",
  "description": "The immutable evidence of one approval decision on a procurement document.",
  "identity": ["tenant_id", "approval_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type", "type": "enum(REQUISITION|ORDER|CHANGE_ORDER|MATCH_EXCEPTION|BUDGET_OVERRIDE|SOLE_SOURCE)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "document_version", "type": "integer", "required": true},
    {"name": "approval_level", "type": "integer", "required": true},
    {"name": "required_role", "type": "string(60)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": true},
    {"name": "decision", "type": "enum(APPROVED|REJECTED|RETURNED|DELEGATED)", "required": true},
    {"name": "decided_at", "type": "datetime", "required": true},
    {"name": "reason", "type": "string(500)", "required": false},
    {"name": "functional_value_at_decision", "type": "money", "required": true},
    {"name": "delegator_id", "type": "uuid", "required": false},
    {"name": "evidence_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "an approval decision is immutable",
    "actor_id <> requester_id for a requisition or order approval",
    "a DELEGATED decision names a delegator and an effective delegation",
    "the approval level does not exceed the number of levels required by the band"
  ]
}
```

#### 2.1.4 SupplierQualification

```json
{
  "name": "SupplierQualification",
  "description": "The procurement qualification of a supplier for a category, with evidence and validity.",
  "identity": ["tenant_id", "qualification_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "qualification_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "qualification_status", "type": "enum(PENDING|QUALIFIED|CONDITIONAL|SUSPENDED|DISQUALIFIED)", "required": true},
    {"name": "evidence_refs", "type": "array(string(120))", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "suspension_reason", "type": "string(500)", "required": false},
    {"name": "status", "type": "enum(Active|Superseded|Revoked)", "required": true}
  ],
  "invariants": [
    "one Active qualification per supplier and category",
    "a QUALIFIED or CONDITIONAL qualification has at least one evidence reference and an approving actor",
    "a Superseded or Revoked qualification is never used for a new sourcing event",
    "a SUSPENDED or DISQUALIFIED qualification prevents new orders in the category",
    "valid_to is not earlier than valid_from"
  ],
  "lifecycle": "PUR-SM-007"
}
```

#### 2.1.5 RequestForQuotation

```json
{
  "name": "RequestForQuotation",
  "description": "An invitation to qualified suppliers to quote for requisition lines, with a response deadline.",
  "identity": ["tenant_id", "rfq_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rfq_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "requisition_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "issue_date", "type": "date", "required": false},
    {"name": "response_deadline", "type": "datetime", "required": true},
    {"name": "sealed_until_deadline", "type": "bool", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "invited_supplier_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Draft|Issued|Closed|Awarded|Cancelled)", "required": true},
    {"name": "lines", "type": "array(RfqLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "response_deadline is after issue_date",
    "every invited supplier has an Active qualification for the category or a recorded waiver",
    "a sealed RFQ does not reveal quotation values to unauthorised actors before the deadline",
    "an Awarded RFQ has at least one award decision"
  ],
  "lifecycle": "PUR-SM-002"
}
```

#### 2.1.6 SupplierQuotation

```json
{
  "name": "SupplierQuotation",
  "description": "A supplier's offer in response to an RFQ or a direct request, with price, delivery, and validity.",
  "identity": ["tenant_id", "quotation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_number", "type": "string(60)", "required": true},
    {"name": "rfq_id", "type": "ref(RequestForQuotation)", "required": false},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "revision", "type": "integer", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "valid_until", "type": "date", "required": true},
    {"name": "lead_time_days", "type": "integer", "required": true},
    {"name": "payment_term_code", "type": "string(40)", "required": false},
    {"name": "freight_amount", "type": "money", "required": false},
    {"name": "insurance_amount", "type": "money", "required": false},
    {"name": "duty_amount", "type": "money", "required": false},
    {"name": "evaluated_total", "type": "money", "required": false},
    {"name": "responsiveness", "type": "enum(RESPONSIVE|NON_RESPONSIVE|PARTIAL)", "required": true},
    {"name": "status", "type": "enum(Received|UnderReview|Shortlisted|Awarded|Rejected|Expired|Withdrawn)", "required": true},
    {"name": "lines", "type": "array(QuotationLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "revision increases by one for each replacement of the same supplier quotation",
    "a quotation received after the RFQ deadline is recorded but marked late",
    "a NON_RESPONSIVE quotation is not awarded",
    "valid_until is not earlier than received_at"
  ],
  "lifecycle": "PUR-SM-003"
}
```

#### 2.1.7 QuotationLine

```json
{
  "name": "QuotationLine",
  "description": "One priced line of a supplier quotation, with quoted quantity, unit price, and lead time.",
  "identity": ["tenant_id", "quotation_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_id", "type": "ref(SupplierQuotation)", "required": true},
    {"name": "rfq_line_id", "type": "uuid", "required": false},
    {"name": "item_id", "type": "uuid", "required": false},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "unit_of_measure", "type": "string(20)", "required": true},
    {"name": "quoted_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "discount_percent", "type": "decimal(9,4)", "required": true},
    {"name": "line_total", "type": "money", "required": true},
    {"name": "lead_time_days", "type": "integer", "required": true},
    {"name": "country_of_origin", "type": "string(2)", "required": false},
    {"name": "tariff_code", "type": "string(20)", "required": false}
  ],
  "invariants": [
    "quoted_quantity > 0",
    "unit_price.currency = line_total.currency",
    "line_total.amount = ROUND_HALF_UP(quoted_quantity * unit_price.amount * (1 - discount_percent / 100), currency_scale)",
    "an IMPORT line has a country of origin"
  ]
}
```

#### 2.1.8 BidComparison

```json
{
  "name": "BidComparison",
  "description": "The documented comparative analysis of responsive quotations for an RFQ or direct sourcing event.",
  "identity": ["tenant_id", "comparison_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "comparison_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rfq_id", "type": "ref(RequestForQuotation)", "required": true},
    {"name": "comparison_date", "type": "date", "required": true},
    {"name": "evaluation_currency", "type": "string(3)", "required": true},
    {"name": "weights", "type": "object", "required": true},
    {"name": "quotation_scores", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "recommended_quotation_id", "type": "uuid", "required": false},
    {"name": "split_award", "type": "bool", "required": true},
    {"name": "sole_source", "type": "bool", "required": true},
    {"name": "justification", "type": "string(1000)", "required": false},
    {"name": "status", "type": "enum(Draft|Reviewed|Approved|Superseded)", "required": true}
  ],
  "invariants": [
    "weights sum to 100.00",
    "every scored quotation is RESPONSIVE",
    "a split award records the quantity and value awarded to each supplier",
    "a sole-source comparison has an approved justification and no quotation ranking"
  ],
  "lifecycle": "PUR-SM-004"
}
```

#### 2.1.9 PurchaseOrder

```json
{
  "name": "PurchaseOrder",
  "description": "A commitment to a supplier for stated lines, quantities, prices, delivery dates, and terms.",
  "identity": ["tenant_id", "order_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "supplier_legal_name", "type": "string(200)", "required": true},
    {"name": "supplier_tax_registration", "type": "string(40)", "required": false},
    {"name": "payment_term_code", "type": "string(40)", "required": false},
    {"name": "remit_to_reference", "type": "string(60)", "required": false},
    {"name": "source_type", "type": "enum(REQUISITION|QUOTATION|AGREEMENT|DIRECT)", "required": true},
    {"name": "source_id", "type": "uuid", "required": false},
    {"name": "agreement_id", "type": "ref(BlanketAgreement)", "required": false},
    {"name": "order_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "exchange_rate", "type": "decimal(18,12)", "required": false},
    {"name": "rate_date", "type": "date", "required": false},
    {"name": "rate_source", "type": "string(40)", "required": false},
    {"name": "net_value", "type": "money", "required": true},
    {"name": "tax_value", "type": "money", "required": true},
    {"name": "gross_value", "type": "money", "required": true},
    {"name": "version", "type": "integer", "required": true},
    {"name": "budget_commitment_id", "type": "ref(BudgetCommitment)", "required": false},
    {"name": "status", "type": "enum(Draft|PendingApproval|Approved|Issued|Acknowledged|PartiallyReceived|Received|Closed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(PurchaseOrderLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "gross_value.amount = net_value.amount + tax_value.amount",
    "net_value.amount = SUM(lines.line_net_value.amount)",
    "every line currency equals the order currency",
    "the supplier snapshot is immutable after the order is issued",
    "an Issued order has an Approved status history and a budget commitment or recorded override",
    "a version increase has an approved PurchaseOrderChange"
  ],
  "lifecycle": "PUR-SM-005"
}
```

#### 2.1.10 PurchaseOrderLine

```json
{
  "name": "PurchaseOrderLine",
  "description": "One ordered line with ordered, received, accepted, rejected, returned, invoiced, and open quantities.",
  "identity": ["tenant_id", "order_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(PurchaseOrder)", "required": true},
    {"name": "line_number", "type": "integer", "required": true},
    {"name": "item_id", "type": "uuid", "required": false},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "procurement_type", "type": "enum(STOCK|SERVICE|CAPITAL|IMPORT)", "required": true},
    {"name": "unit_of_measure", "type": "string(20)", "required": true},
    {"name": "ordered_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "line_net_value", "type": "money", "required": true},
    {"name": "tax_code", "type": "string(40)", "required": true},
    {"name": "tax_rate", "type": "decimal(9,4)", "required": true},
    {"name": "tax_recoverable", "type": "bool", "required": true},
    {"name": "tax_jurisdiction", "type": "string(20)", "required": false},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "received_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "accepted_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "rejected_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "returned_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "invoiced_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "open_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "required_by_date", "type": "date", "required": true},
    {"name": "delivery_location_id", "type": "uuid", "required": true}
  ],
  "invariants": [
    "ordered_quantity > 0",
    "line_net_value.amount = ROUND_HALF_UP(ordered_quantity * unit_price.amount, currency_scale)",
    "received_quantity = accepted_quantity + rejected_quantity",
    "returned_quantity <= accepted_quantity",
    "open_quantity = GREATEST(ordered_quantity - received_quantity, 0)",
    "invoiced_quantity <= accepted_quantity - returned_quantity for a STOCK or IMPORT line"
  ]
}
```

#### 2.1.11 PurchaseOrderChange

```json
{
  "name": "PurchaseOrderChange",
  "description": "A controlled revision to an issued purchase order, with reason, value delta, and approval.",
  "identity": ["tenant_id", "change_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(PurchaseOrder)", "required": true},
    {"name": "from_version", "type": "integer", "required": true},
    {"name": "to_version", "type": "integer", "required": true},
    {"name": "change_type", "type": "enum(QUANTITY|PRICE|DELIVERY|TERMS|SUPPLIER|CANCEL_LINE)", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "value_delta", "type": "money", "required": true},
    {"name": "quantity_delta", "type": "decimal(18,6)", "required": true},
    {"name": "requires_reapproval", "type": "bool", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Draft|PendingApproval|Approved|Applied|Rejected|Cancelled)", "required": true}
  ],
  "invariants": [
    "to_version = from_version + 1",
    "a change that reduces quantity cannot reduce below received_quantity",
    "a positive value delta is checked against budget before application",
    "an Applied change has an approval when requires_reapproval is true"
  ],
  "lifecycle": "PUR-SM-006"
}
```

#### 2.1.12 BlanketAgreement

```json
{
  "name": "BlanketAgreement",
  "description": "A framework with a supplier for repeat purchases at agreed prices or quantities over a validity period.",
  "identity": ["tenant_id", "agreement_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "agreement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "category_code", "type": "string(40)", "required": true},
    {"name": "agreement_type", "type": "enum(VALUE|QUANTITY|PRICE_ONLY)", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "value_limit", "type": "money", "required": false},
    {"name": "quantity_limit", "type": "decimal(18,6)", "required": false},
    {"name": "consumed_value", "type": "money", "required": true},
    {"name": "consumed_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "indexation_percent", "type": "decimal(9,4)", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Expired|Closed|Cancelled)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "valid_to is not earlier than valid_from",
    "a VALUE agreement has a value_limit and no quantity_limit",
    "a QUANTITY agreement has a quantity_limit and no value_limit",
    "consumed_value is not greater than value_limit for a VALUE agreement",
    "consumed_quantity is not greater than quantity_limit for a QUANTITY agreement"
  ],
  "lifecycle": "PUR-SM-008"
}
```

#### 2.1.13 DeliverySchedule

```json
{
  "name": "DeliverySchedule",
  "description": "The dated quantities expected against an order line, used for expediting and lateness measurement.",
  "identity": ["tenant_id", "schedule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_line_id", "type": "ref(PurchaseOrderLine)", "required": true},
    {"name": "schedule_number", "type": "integer", "required": true},
    {"name": "scheduled_date", "type": "date", "required": true},
    {"name": "scheduled_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "confirmed_date", "type": "date", "required": false},
    {"name": "receipt_request_id", "type": "ref(GoodsReceiptRequest)", "required": false},
    {"name": "status", "type": "enum(Planned|Confirmed|Shipped|Delivered|Missed|Cancelled)", "required": true},
    {"name": "source", "type": "enum(ORDER|SUPPLIER_ACKNOWLEDGEMENT|RESCHEDULE|EXPEDITE)", "required": true},
    {"name": "reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "SUM(scheduled_quantity) over schedules in Planned, Confirmed, or Shipped status equals the order line open quantity",
    "a Delivered schedule has a matching receipt confirmation",
    "a Missed schedule remains visible for scorecard calculation",
    "a schedule date is not before the order date"
  ]
}
```

#### 2.1.14 GoodsReceiptRequest

```json
{
  "name": "GoodsReceiptRequest",
  "description": "PUR's request to Inventory to receive a stated quantity against an order line, with tolerance context.",
  "identity": ["tenant_id", "receipt_request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(PurchaseOrder)", "required": true},
    {"name": "warehouse_id", "type": "uuid", "required": true},
    {"name": "receiving_location_code", "type": "string(40)", "required": false},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "expected_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Requested|PartiallyConfirmed|Confirmed|Rejected|Cancelled|Closed)", "required": true},
    {"name": "lines", "type": "array(ReceiptRequestLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "an order must be Issued, Acknowledged, or PartiallyReceived",
    "every line quantity is positive",
    "a Confirmed request has at least one line with an inventory_receipt_id"
  ],
  "lifecycle": "PUR-SM-009"
}
```

#### 2.1.15 ReceiptRequestLine

```json
{
  "name": "ReceiptRequestLine",
  "description": "One requested receipt quantity with the order line reference and confirmation quantities.",
  "identity": ["tenant_id", "receipt_request_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_request_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "receipt_request_id", "type": "ref(GoodsReceiptRequest)", "required": true},
    {"name": "order_line_id", "type": "ref(PurchaseOrderLine)", "required": true},
    {"name": "requested_quantity", "type": "decimal(18,6)", "required": true},
    {"name": "confirmed_quantity", "type": "decimal(18,6)", "required": false},
    {"name": "accepted_quantity", "type": "decimal(18,6)", "required": false},
    {"name": "rejected_quantity", "type": "decimal(18,6)", "required": false},
    {"name": "returned_quantity", "type": "decimal(18,6)", "required": false},
    {"name": "inventory_receipt_id", "type": "uuid", "required": false},
    {"name": "confirmation_status", "type": "enum(Pending|Partial|Confirmed|Rejected)", "required": true}
  ],
  "invariants": [
    "requested_quantity > 0",
    "a confirmed or partially confirmed line has confirmed_quantity = accepted_quantity + rejected_quantity",
    "returned_quantity <= accepted_quantity",
    "a Confirmed line has an inventory_receipt_id"
  ]
}
```

#### 2.1.16 PurchaseReturn

```json
{
  "name": "PurchaseReturn",
  "description": "The return of received goods to a supplier, linked to the order, receipt, and reason.",
  "identity": ["tenant_id", "return_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(PurchaseOrder)", "required": true},
    {"name": "receipt_request_id", "type": "ref(GoodsReceiptRequest)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "return_date", "type": "date", "required": true},
    {"name": "reason", "type": "enum(DAMAGED|WRONG_ITEM|QUALITY_REJECT|OVER_DELIVERY|COMMERCIAL|OTHER)", "required": true},
    {"name": "quantity", "type": "decimal(18,6)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "return_value", "type": "money", "required": true},
    {"name": "inventory_return_id", "type": "uuid", "required": false},
    {"name": "debit_note_reference", "type": "string(60)", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Dispatched|Confirmed|Credited|Closed|Cancelled)", "required": true}
  ],
  "invariants": [
    "return_value.amount = ROUND_HALF_UP(quantity * unit_price.amount, currency_scale)",
    "quantity <= received quantity less prior returns for the same order line",
    "an Approved return has an approving actor other than the requester",
    "a Credited return has a supplier credit or debit-note reference"
  ],
  "lifecycle": "PUR-SM-010"
}
```

#### 2.1.17 InvoiceMatchRecord

```json
{
  "name": "InvoiceMatchRecord",
  "description": "The three-way match evidence prepared by PUR for Accounts Payable, with variances and disposition.",
  "identity": ["tenant_id", "match_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "match_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(PurchaseOrder)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "supplier_invoice_reference", "type": "string(60)", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "invoice_currency", "type": "string(3)", "required": true},
    {"name": "invoice_net_amount", "type": "money", "required": true},
    {"name": "invoice_tax_amount", "type": "money", "required": true},
    {"name": "matched_receipt_value", "type": "money", "required": true},
    {"name": "price_variance", "type": "money", "required": true},
    {"name": "quantity_variance", "type": "decimal(18,6)", "required": true},
    {"name": "tax_variance", "type": "money", "required": true},
    {"name": "tolerance_breached", "type": "bool", "required": true},
    {"name": "match_status", "type": "enum(Prepared|Matched|Exception|Resolved|Released|Rejected)", "required": true},
    {"name": "resolution_reason", "type": "string(500)", "required": false},
    {"name": "released_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "price_variance.amount = ROUND_HALF_UP(SUM((invoice_unit_price - order_unit_price) * matched_quantity), currency_scale)",
    "quantity_variance = SUM(invoice_quantity - accepted_quantity)",
    "tolerance_breached is true when any absolute variance exceeds its configured tolerance",
    "a Released record has a resolution or a within-tolerance match",
    "a Released record is immutable"
  ],
  "lifecycle": "PUR-SM-011"
}
```

#### 2.1.18 BudgetCommitment

```json
{
  "name": "BudgetCommitment",
  "description": "A reservation of budget in GNL's budget ledger for an approved requisition or purchase order.",
  "identity": ["tenant_id", "commitment_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "commitment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "budget_account_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "integer", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "document_type", "type": "enum(REQUISITION|ORDER|CHANGE_ORDER)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "committed_amount", "type": "money", "required": true},
    {"name": "consumed_amount", "type": "money", "required": true},
    {"name": "released_amount", "type": "money", "required": true},
    {"name": "open_amount", "type": "money", "required": true},
    {"name": "external_commitment_ref", "type": "string(60)", "required": false},
    {"name": "status", "type": "enum(Proposed|Committed|PartiallyConsumed|Consumed|Released|Rejected)", "required": true}
  ],
  "invariants": [
    "committed_amount.amount = consumed_amount.amount + released_amount.amount + open_amount",
    "open_amount is not negative",
    "a Committed or PartiallyConsumed commitment has an external_commitment_ref or a recorded degraded-mode flag",
    "a Released commitment has released_amount equal to its open amount before release"
  ],
  "lifecycle": "PUR-SM-012"
}
```

#### 2.1.19 SupplierScorecard

```json
{
  "name": "SupplierScorecard",
  "description": "A period evaluation of a supplier against weighted delivery, quality, price, and responsiveness criteria.",
  "identity": ["tenant_id", "scorecard_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "scorecard_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "category_code", "type": "string(40)", "required": false},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "criteria", "type": "array(object)", "required": true, "min_items": 1},
    {"name": "period_score", "type": "decimal(9,2)", "required": true},
    {"name": "weighted_score", "type": "decimal(9,2)", "required": false},
    {"name": "standing", "type": "enum(PREFERRED|APPROVED|WATCH|BLOCKED)", "required": true},
    {"name": "action", "type": "enum(NONE|WARN|BLOCK_RFQ|BLOCK_ORDER)", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Published|Superseded)", "required": true},
    {"name": "published_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "period_end is not earlier than period_start",
    "criteria weights sum to 100.00",
    "period_score is between 0.00 and 100.00",
    "a Published scorecard is immutable and superseded by a new period only",
    "a BLOCKED standing has a BLOCK_RFQ or BLOCK_ORDER action"
  ],
  "lifecycle": "PUR-SM-013"
}
```

### 2.2 External Entity Views

Each view is a local, minimal definition of data owned elsewhere. PUR relies only on the fields
listed, reads them at the stated point, and applies the stated fallback when the owner is unavailable.
The owned data is never modified by PUR; a change flows through the owner's interface or event.

| View | Owner | Purpose and fields relied on | Freshness | Fallback when unavailable |
|---|---|---|---|---|
| **LegalEntityView** | GNL | Legal entity, functional currency, fiscal calendar, period status, budget control flag. Fields: `legal_entity_id`, `functional_currency`, `fiscal_year`, `period_id`, `period_status`, `budget_control_enabled`. | Read at document submission and approval. | Standalone entity profile with a configured functional currency and a manually maintained open-period flag. |
| **SupplierView** | MDM | Supplier identity, legal name, status, default currency, payment terms, tax registration, country, category eligibility, bank reference. Fields: `supplier_id`, `legal_name`, `status`, `default_currency`, `payment_term_code`, `tax_registration_number`, `country_code`, `category_codes`, `bank_reference`. | Read at RFQ invitation, order creation, and match preparation; the document keeps an immutable snapshot. | Local supplier register entry created and approved by the Procurement Administrator; marked as a local supplier. |
| **ItemView** | MDM | Item identity, description, unit of measure, item type, stock flag, default tax category, tariff code, country of origin. Fields: `item_id`, `description`, `unit_of_measure`, `item_type`, `is_stock_item`, `default_tax_category`, `tariff_code`, `country_of_origin`. | Read when a line is added; the line keeps a description and unit-of-measure snapshot. | Free-text line description with a locally maintained unit of measure and item type. |
| **WarehouseView** | INV | Warehouse identity, site, receiving capability, default receipt location. Fields: `warehouse_id`, `site_code`, `receiving_enabled`, `default_location_code`. | Read when a receipt request is prepared. | Local delivery location list maintained by the Procurement Administrator. |
| **BudgetView** | GNL | Budget account, fiscal year, period, budget amount, actual amount, committed amount, available amount, control mode. Fields: `budget_account_id`, `fiscal_year`, `period_id`, `budget_amount`, `actual_amount`, `committed_amount`, `available_amount`, `control_mode`. | Read at requisition submission, order approval, change order, and release. | Local commitment register with manual budget amounts; every document is flagged as locally controlled. |
| **TaxCodeView** | VAT | Tax code, rate, jurisdiction, recoverability, effective dates, tax category. Fields: `tax_code`, `rate`, `jurisdiction_code`, `recoverable`, `effective_from`, `effective_to`, `tax_category`. | Read when a line is priced or a tax determination is requested; the order line snapshots the code and rate. | Manual tax code and rate entered by the Tax Specialist; marked as a manual determination. |
| **CurrencyRateView** | MCR | Rate type, from currency, to currency, rate, effective date. Fields: `from_currency`, `to_currency`, `rate_type`, `rate`, `effective_date`. | Read at submission for threshold conversion and at comparison for evaluated price. | Manual rate entry approved by the Finance Controller; the rate source and approver are recorded. |
| **CustomsTariffView** | GEC | Tariff classification, duty rate, preferential origin indicator, restricted-goods flag, valuation method. Fields: `tariff_code`, `description`, `duty_rate`, `origin_rule`, `restricted`, `valuation_method`. | Read when an import line is added and when the evidence pack is assembled. | Manual tariff classification and duty estimate approved by the Trade Compliance Officer; flagged as unverified. |
| **InvoiceLineView** | ACP | Supplier invoice identity, line quantities, unit prices, tax amounts, invoice currency, invoice date. Fields: `invoice_id`, `invoice_reference`, `invoice_date`, `currency`, `line_number`, `item_id`, `quantity`, `unit_price`, `tax_amount`. | Read when ACP requests a match; PUR keeps the match evidence. | Manual invoice-line entry by the ACP Specialist for the match; marked as a manual match input. |

### 2.3 Entity Relationships

| Parent | Child or related entity | Cardinality | Business rule |
|---|---|---|---|
| PurchaseRequisition | RequisitionLine | 1 : 1..n | A requisition has at least one line and is valued from its lines. |
| PurchaseRequisition | ApprovalRecord | 1 : 0..n | Each approval level records one decision per document version. |
| PurchaseRequisition | RequestForQuotation | n : m | Several requisitions may be consolidated into one RFQ; a requisition line may be sourced once. |
| RequestForQuotation | RfqLine | 1 : 1..n | Each RFQ line maps to one or more requisition lines. |
| RequestForQuotation | SupplierQuotation | 1 : 0..n | Only invited, qualified suppliers may quote; late quotes are recorded as late. |
| SupplierQuotation | QuotationLine | 1 : 1..n | Each quotation line maps to an RFQ line or a direct requirement. |
| RequestForQuotation | BidComparison | 1 : 0..1 | A comparison is required before award above the configured threshold. |
| SupplierQuotation | PurchaseOrder | 1 : 0..n | An award may create one order or several split-award orders. |
| PurchaseRequisition | PurchaseOrder | 1 : 0..n | An approved requisition may be ordered in parts. |
| BlanketAgreement | PurchaseOrder | 1 : 0..n | A release order references exactly one agreement and consumes its limit. |
| PurchaseOrder | PurchaseOrderLine | 1 : 1..n | Order value is the sum of line net values plus tax. |
| PurchaseOrder | PurchaseOrderChange | 1 : 0..n | A version increase requires an applied change order. |
| PurchaseOrderLine | DeliverySchedule | 1 : 0..n | Active schedules sum to the line open quantity. |
| PurchaseOrder | GoodsReceiptRequest | 1 : 0..n | Receipt requests reference issued or acknowledged orders. |
| GoodsReceiptRequest | ReceiptRequestLine | 1 : 1..n | Each requested line maps to one order line. |
| GoodsReceiptRequest | PurchaseReturn | 1 : 0..n | A return references the receipt that introduced the goods. |
| PurchaseOrder | InvoiceMatchRecord | 1 : 0..n | A match record references one order and one supplier invoice reference. |
| PurchaseRequisition or PurchaseOrder | BudgetCommitment | 1 : 0..1 | One active commitment per document version; changes adjust the same commitment. |
| SupplierQualification | RequestForQuotation or PurchaseOrder | 1 : 0..n | An active qualification is required for the category unless a waiver is recorded. |
| SupplierScorecard | SupplierQualification | 0..1 : 0..n | A blocking standing may suspend qualification, subject to the configured action. |

### 2.4 State Machines and Lifecycles

| ID | Lifecycle | Meaning |
|---|---|---|
| PUR-SM-001 | Purchase requisition | From a stated need to an approved, sourced, ordered, or closed request. |
| PUR-SM-002 | Request for quotation | From preparation to issue, close, award, or cancellation. |
| PUR-SM-003 | Supplier quotation | From receipt to review, shortlist, award, rejection, expiry, or withdrawal. |
| PUR-SM-004 | Bid comparison | From draft analysis to review, approval, or supersession. |
| PUR-SM-005 | Purchase order | From draft to approval, issue, acknowledgement, receipt, closure, or cancellation. |
| PUR-SM-006 | Purchase order change | From a proposed revision to approval, application, rejection, or cancellation. |
| PUR-SM-007 | Supplier qualification | From pending review to qualified, conditional, suspended, or disqualified. |
| PUR-SM-008 | Blanket agreement | From draft to active, suspended, expired, closed, or cancelled. |
| PUR-SM-009 | Goods receipt request | From request to partial or full confirmation, rejection, closure, or cancellation. |
| PUR-SM-010 | Purchase return | From draft to approval, dispatch, confirmation, credit, closure, or cancellation. |
| PUR-SM-011 | Invoice match record | From preparation to match, exception, resolution, release, or rejection. |
| PUR-SM-012 | Budget commitment | From proposal to commitment, consumption, release, or rejection. |
| PUR-SM-013 | Supplier scorecard | From draft to calculated, published, or superseded. |

#### PUR-SM-001 — Purchase requisition

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | At least one complete line; required-by date valid | Submitted | Version fixed; budget check requested. |
| Submitted | Route for approval | Approval band resolved from functional value | PendingApproval | Approval levels and required roles recorded; event `evt.pur.requisition.submitted`. |
| PendingApproval | Final approval | All required levels approved; requester is not the approver; budget available or override approved | Approved | Budget commitment committed; approval evidence stored; event `evt.pur.requisition.approved`. |
| PendingApproval | Reject | A required approver rejects with a reason | Rejected | Requisition becomes terminal; budget reservation not created. |
| PendingApproval | Return for change | Approver requires a change | Returned | Reason stored; requester may revise and resubmit as a new version. |
| Returned | Revise | Changes applied | Draft | Prior version retained in history. |
| Approved | Start sourcing | Category requires competition | Sourcing | RFQ or sourcing event created. |
| Approved | Order directly | Direct-order policy allows it, or a valid agreement exists | Ordered | Purchase order created and approved separately. |
| Sourcing | Award and order | Award approved | Ordered | Purchase order created from the award. |
| Approved, Sourcing, or Ordered | Cancel | No open order line remains, or the remaining lines are cancelled | Cancelled | Open budget commitment released. |
| Ordered | Close | Every line is ordered and either received, cancelled, or closed | Closed | Requisition becomes read-only evidence. |

#### PUR-SM-002 — Request for quotation

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Issue | Minimum qualified suppliers invited; deadline in the future; lines complete | Issued | Invitations recorded; event `evt.pur.rfq.issued`; sealed responses enabled where configured. |
| Issued | Close | Deadline reached or buyer closes the RFQ | Closed | Late quotations recorded as late; no further invitations. |
| Closed | Award | Comparison approved; award within quotation validity | Awarded | Award decision stored; event `evt.pur.quotation.awarded`. |
| Draft or Issued | Cancel | No award made | Cancelled | Invited suppliers notified; reason stored. |
| Closed | Cancel | No responsive quotation or business need withdrawn | Cancelled | Reason and approver stored. |

#### PUR-SM-003 — Supplier quotation

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Received | Open review | Quotation is complete enough to evaluate | UnderReview | Responsiveness assessment starts; sealed values become visible after the deadline. |
| UnderReview | Shortlist | Quotation is responsive and scores above the shortlist threshold | Shortlisted | Included in the bid comparison. |
| UnderReview | Reject | Quotation is non-responsive or non-compliant | Rejected | Reason stored; supplier notified. |
| Shortlisted | Award | Award approved for a quantity or value | Awarded | Awarded quantity and value stored; order may be created. |
| Shortlisted | Reject | Another quotation is awarded | Rejected | Reason stored; supplier notified. |
| Received, UnderReview, or Shortlisted | Expire | Validity date passed before award | Expired | Quotation remains historical evidence. |
| Received, UnderReview, or Shortlisted | Withdraw | Supplier withdraws before award | Withdrawn | Withdrawal evidence stored; comparison is recalculated. |

#### PUR-SM-004 — Bid comparison

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Review | Weights total 100; all scored quotations responsive; evaluated prices complete | Reviewed | Reviewer recorded; comparison visible for award. |
| Reviewed | Approve | Category Manager or delegated authority approves the recommendation | Approved | Award recommendation becomes actionable; evidence hash stored. |
| Reviewed | Return | Reviewer requires correction | Draft | Correction reason stored; prior calculation retained. |
| Approved | Supersede | A new comparison version is required | Superseded | Prior version retained; award must reference the current version. |

#### PUR-SM-005 — Purchase order

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Lines complete; supplier qualified; budget check requested | PendingApproval | Approval band and required roles recorded. |
| PendingApproval | Approve | All required approvals; budget available or override approved; requester is not the approver | Approved | Commitment committed; approval evidence stored. |
| Approved | Issue | Issue date valid; supplier contact available | Issued | Event `evt.pur.order.issued`; supplier acknowledgement requested. |
| Issued | Acknowledge | Supplier confirms or proposes delivery dates | Acknowledged | Delivery schedules updated from the acknowledgement. |
| Issued or Acknowledged | Full receipt | Every line is received in full | Received | Open quantities zero; schedules closed; event `evt.pur.receipt.confirmed`. |
| Issued or Acknowledged | First partial receipt | INV confirms a quantity less than ordered | PartiallyReceived | Received quantities updated; event `evt.pur.receipt.confirmed`. |
| PartiallyReceived | Full receipt | Every line received or closed | Received | Open quantities zero; schedules closed. |
| Received | Close | Invoice matching or short close completed | Closed | Commitment consumed or released; order read-only. |
| Draft or PendingApproval | Cancel | No receipt exists | Cancelled | Approval request withdrawn. |
| Approved, Issued, or Acknowledged | Cancel | No unreversed receipt exists | Cancelled | Commitment released; supplier notified; event `evt.pur.order.cancelled`. |
| PartiallyReceived | Short close | Remaining quantity will not be delivered; approval recorded | Closed | Open quantity cancelled; commitment released. |

#### PUR-SM-006 — Purchase order change

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Change reason; value and quantity delta computed; received quantities respected | PendingApproval | Approval band for the delta resolved. |
| PendingApproval | Approve | Required approval obtained | Approved | Approval evidence stored. |
| Approved | Apply | Order is not Closed or Cancelled; new quantity not below received | Applied | Order version incremented; commitment adjusted; event `evt.pur.order.changed`. |
| PendingApproval | Reject | Approver rejects the change | Rejected | Order remains at the prior version. |
| Draft | Cancel | Change no longer required | Cancelled | No order effect. |

#### PUR-SM-007 — Supplier qualification

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| PENDING | Qualify | Evidence complete; category review passed | QUALIFIED | Qualification becomes active; approved-by stored. |
| PENDING | Qualify conditionally | A minor gap has a corrective action and an expiry | CONDITIONAL | Condition and expiry stored; sourcing warning shown. |
| QUALIFIED | Suspend | Compliance, quality, or performance concern | SUSPENDED | New RFQs and orders in the category blocked; existing orders honoured. |
| CONDITIONAL | Qualify | Corrective action closed | QUALIFIED | Condition cleared. |
| SUSPENDED | Reinstate | Suspension resolved and approved | QUALIFIED | Block lifted; reinstatement evidence stored. |
| PENDING, QUALIFIED, CONDITIONAL, or SUSPENDED | Disqualify | Serious integrity, legal, or safety failure | DISQUALIFIED | Permanent block until a new qualification is approved; suppliers notified. |

#### PUR-SM-008 — Blanket agreement

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Activate | Approval obtained; validity and limit valid | Active | Event `evt.pur.agreement.activated`; releases permitted. |
| Active | Suspend | Commercial or compliance hold | Suspended | New release orders blocked; existing releases unaffected. |
| Suspended | Reinstate | Hold resolved | Active | Releases permitted again. |
| Active or Suspended | Expire | Validity end date passed | Expired | No new releases; consumption remains visible. |
| Active or Expired | Close | Business decision or limit exhausted | Closed | Agreement read-only; remaining limit not reusable. |
| Draft | Cancel | Never activated | Cancelled | No release exists. |
| Active | Cancel | No consumption exists and both parties agree | Cancelled | Releases cancelled; evidence stored. |

#### PUR-SM-009 — Goods receipt request

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Partial confirmation | INV confirms a quantity less than requested | PartiallyConfirmed | Confirmed, accepted, and rejected quantities stored. |
| Requested or PartiallyConfirmed | Full confirmation | Requested quantity confirmed in total | Confirmed | Order line received quantity updated; event `evt.pur.receipt.confirmed`. |
| Requested | Reject | INV cannot receive, for example wrong location or closed warehouse | Rejected | Reason stored; order remains open. |
| Requested | Cancel | Goods no longer expected | Cancelled | No stock effect. |
| Confirmed or PartiallyConfirmed | Close | Order line short-closed | Closed | Open quantity cancelled with approval. |

#### PUR-SM-010 — Purchase return

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Quantity within received less prior returns; reason recorded | Approved | Return number assigned; supplier notified. |
| Approved | Dispatch | Goods leave the location | Dispatched | INV return requested; evidence stored. |
| Dispatched | Confirm | INV confirms the stock return | Confirmed | Returned quantity updated; match eligibility reduced. |
| Confirmed | Credit | Supplier credit or debit note recorded | Credited | Debit-note reference stored; ACP notified. |
| Credited | Close | Financial settlement of the return completed | Closed | Return read-only. |
| Draft or Approved | Cancel | Goods not returned | Cancelled | No quantity effect. |

#### PUR-SM-011 — Invoice match record

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Prepared | Match | All variances within tolerance | Matched | Evidence ready; event `evt.pur.invoice_match.ready`. |
| Prepared | Exception | Any variance outside tolerance | Exception | Exception reason and variance stored; event `evt.pur.invoice_match.exception`. |
| Exception | Resolve | Authorised resolution: accept, adjust order, or reject | Resolved | Resolution evidence stored. |
| Matched or Resolved | Release | Release authority confirmed | Released | Handoff to ACP completed; record immutable. |
| Prepared or Exception | Reject | Invoice does not correspond to the order or receipt | Rejected | ACP informed; no payment release. |

#### PUR-SM-012 — Budget commitment

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Proposed | Commit | GNL accepts the reservation | Committed | External commitment reference stored. |
| Proposed | Reject | Budget unavailable and no override | Rejected | Document approval blocked. |
| Committed | Partial consumption | Receipt or invoice consumes part of the commitment | PartiallyConsumed | Consumed amount increased. |
| Committed or PartiallyConsumed | Full consumption | Consumed amount equals committed amount | Consumed | Open amount zero. |
| Committed or PartiallyConsumed | Release | Document cancelled or closed | Released | Open amount released in GNL. |

#### PUR-SM-013 — Supplier scorecard

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Period inputs complete; weights total 100 | Calculated | Criteria scores, period score, and standing computed. |
| Calculated | Publish | Procurement Manager reviews and publishes | Published | Event `evt.pur.scorecard.published`; standing action becomes effective. |
| Published | Supersede | A correction or new period replaces the scorecard | Superseded | Prior scorecard retained for history. |

### 2.5 Key Invariants

| Invariant | Enforcement point |
|---|---|
| Every purchase order traces to an approved requisition, an approved award, an active agreement, or a recorded direct-order justification. | Order approval |
| A document's approval band is determined in functional currency at the submission-date rate. | Submission and approval |
| The requester of a document cannot be the approver of the same document version. | Approval |
| A commitment exists for every approved requisition and every approved order, or a recorded override exists. | Approval and issue |
| Ordered quantity equals received quantity plus open quantity, allowing for cancelled quantity. | Receipt confirmation |
| Returned quantity never exceeds received quantity less prior returns. | Return approval |
| Invoiced quantity never exceeds accepted quantity for stock and import lines. | Match preparation |
| A match record with any variance outside tolerance is not released without an authorised resolution. | Match release |
| Agreement consumption never exceeds its value or quantity limit. | Release order approval |
| A purchase order cannot be cancelled while an unreversed receipt exists. | Cancellation |
| A change order cannot reduce ordered quantity below received quantity. | Change application |
| Every published scorecard has criteria weights totalling 100.00 and a standing action. | Scorecard calculation |
| A blocked supplier cannot receive a new RFQ or order unless an approved exception exists. | RFQ issue and order approval |
| Approval, match release, and scorecard publication records are immutable. | Every commit |
| Money, prices, rates, percentages, and quantities are exact decimals; no binary floating point is used. | Every calculation |
| Every tenant-scoped record begins its primary key with `tenant_id`. | Every commit |
| No journal entry is created by PUR; commitment requests and match evidence are the only accounting-facing outputs. | Every event |
| A tax code and rate snapshot on an order line is not overwritten by a later tax-rate change. | Order issue and tax update |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement has one business decision, a MoSCoW priority,
named actors, preconditions, a trigger, an observable outcome, the rules that constrain it, and testable
acceptance criteria. A `Must` requirement is needed for go-live; a `Should` requirement has a documented
workaround. Cross-references use requirement, rule, calculation, and interface identifiers defined in this
specification.

### 3.1 Supplier Qualification and Sourcing Readiness

#### PUR-FR-001 — Record a supplier qualification

- **Priority:** Must
- **Actors:** Category Manager, Procurement Administrator
- **Statement:** The module shall record a procurement qualification for a supplier and category with
  evidence references, validity dates, and an approval, and shall treat only a `QUALIFIED` or
  `CONDITIONAL` qualification as usable for sourcing.
- **Preconditions:** The supplier exists in the supplier view and is not blocked in the supplier master.
- **Trigger:** Completion of supplier onboarding or a category review.
- **Outcome:** A `SupplierQualification` exists for the supplier and category with status `QUALIFIED`,
  `CONDITIONAL`, or `PENDING`, and the evidence set is stored.
- **Rules:** PUR-BR-001, PUR-BR-002
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given an active supplier and two evidence references, when a qualification is approved, then one
     `Active` qualification exists for the supplier and category and its status is `QUALIFIED`.
  2. Given a `QUALIFIED` qualification with a validity end date, when the end date passes, then the
     qualification is `SUSPENDED` automatically and new RFQs in the category are blocked.
  3. Given a second active qualification for the same supplier and category, when approval is
     attempted, then the module rejects it and preserves the first qualification.

#### PUR-FR-002 — Maintain the approved supplier list by category

- **Priority:** Must
- **Actors:** Category Manager
- **Statement:** The module shall maintain an approved supplier list for each procurement category and
  shall state, for every category, the minimum number of qualified suppliers required for a competitive
  sourcing event.
- **Preconditions:** At least one supplier qualification exists for the category.
- **Trigger:** Category strategy review or a sourcing request.
- **Outcome:** The approved supplier list shows qualified, conditional, suspended, and disqualified
  suppliers with their validity and evidence status.
- **Rules:** PUR-BR-001, PUR-BR-003, PUR-CFG-013
- **Acceptance criteria:**
  1. Given three qualified suppliers in a category, when the approved supplier list is produced, then it
     lists all three with validity dates and qualification status.
  2. Given a category with two qualified suppliers and a configured minimum of three, when an RFQ is
     issued, then the module warns before issue and requires a recorded waiver to continue.
  3. Given a supplier whose qualification is `SUSPENDED`, when the list is produced, then the supplier
     appears in the suspended section and is not selectable for a new RFQ.

#### PUR-FR-003 — Suspend or disqualify a supplier for procurement

- **Priority:** Must
- **Actors:** Category Manager, Procurement Manager, Trade Compliance Officer
- **Statement:** The module shall suspend or disqualify a supplier qualification with a reason and
  evidence, shall block new RFQs and orders in the affected categories, and shall not cancel or alter
  purchase orders that are already issued.
- **Preconditions:** An active qualification exists and the actor holds the authority for the action.
- **Trigger:** A quality failure, compliance finding, performance breach, or reinstatement decision.
- **Outcome:** The qualification status becomes `SUSPENDED` or `DISQUALIFIED`, the reason and actor are
  recorded, and the block applies to new sourcing.
- **Rules:** PUR-BR-004, PUR-BR-005
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given a qualified supplier and a recorded quality failure, when the Category Manager suspends the
     qualification, then a new RFQ invitation is rejected with PUR-E-009 and existing issued orders
     remain valid.
  2. Given a suspended supplier, when the suspension is resolved and reinstated, then the qualification
     returns to `QUALIFIED` and the reinstate evidence is stored.
  3. Given a disqualification, when a buyer attempts a new order, then the order is blocked even if the
     supplier master still shows the supplier as active.

#### PUR-FR-004 — Classify a procurement line

- **Priority:** Must
- **Actors:** Requester, Buyer
- **Statement:** The module shall classify each procurement line as `STOCK`, `SERVICE`, `CAPITAL`, or
  `IMPORT`, and shall use that classification to determine receipt behavior, tax determination, customs
  evidence, and invoice-match mode.
- **Preconditions:** The line has a description, unit of measure, quantity, and price basis.
- **Trigger:** Line creation or revision.
- **Outcome:** The line carries one procurement type and the type-specific attributes required for its
  downstream path.
- **Rules:** PUR-BR-006, PUR-BR-007, PUR-BR-008
- **Interfaces:** EXT-PUR-MDM-02, EXT-PUR-VAT-01, EXT-PUR-GEC-01
- **Acceptance criteria:**
  1. Given an `IMPORT` line, when the line is saved without a country of origin or tariff
     classification, then the module rejects it with PUR-E-028.
  2. Given a `SERVICE` line, when the matching mode is determined, then a service acceptance replaces a
     quantity receipt and the line never requires a stock warehouse.
  3. Given a `STOCK` line, when the line is saved, then a warehouse and receiving location are required
     before the line can be ordered.

### 3.2 Purchase Requisitions

#### PUR-FR-005 — Create a purchase requisition

- **Priority:** Must
- **Actors:** Requester, Buyer
- **Statement:** The module shall create a purchase requisition with legal entity, requester,
  department, category, requisition date, required-by date, currency, and delivery destination, and
  shall assign a business document number that is unique within the legal entity and fiscal year.
- **Preconditions:** The requester is active for the legal entity and the category is enabled.
- **Trigger:** A business need is identified.
- **Outcome:** A `PurchaseRequisition` exists in `Draft` with a document number and no financial effect.
- **Rules:** PUR-BR-009, PUR-BR-010
- **Acceptance criteria:**
  1. Given an authorised requester and an enabled category, when a requisition is created, then it is
     `Draft`, has a document number, and has no budget commitment.
  2. Given a required-by date earlier than the requisition date, when the requisition is saved, then the
     module rejects it.
  3. Given two requisitions created in the same legal entity and fiscal year, when both are saved, then
     their document numbers differ and neither is reused.

#### PUR-FR-006 — Add and validate requisition lines

- **Priority:** Must
- **Actors:** Requester, Buyer
- **Statement:** The module shall require each requisition line to state a description, quantity greater
  than zero, unit of measure, estimated unit price, need-by date, delivery location, and procurement
  type, and shall calculate the line value and requisition total from those inputs.
- **Preconditions:** A `Draft` requisition exists.
- **Trigger:** A line is added or changed.
- **Outcome:** The requisition has one or more valid lines and a current estimated value.
- **Rules:** PUR-BR-009, PUR-BR-011, PUR-CALC-001
- **Acceptance criteria:**
  1. Given a line of 120 units at 42.50 USD, when the line is added, then the line value is 5,100.00 USD
     and the requisition total includes it.
  2. Given a line with zero quantity, when it is saved, then the module rejects it with PUR-E-001.
  3. Given a line with a need-by date after the requisition required-by date, when it is saved, then the
     module warns and requires a line-level justification before submission.

#### PUR-FR-007 — Estimate the requisition value and budget requirement

- **Priority:** Must
- **Actors:** Buyer, Budget Owner
- **Statement:** The module shall calculate the requisition estimated value as the sum of line net values
  plus non-recoverable tax, convert it to the functional currency at the submission-date rate for
  approval and budget purposes, and record the rate source.
- **Preconditions:** At least one line exists and the legal entity has a functional currency.
- **Trigger:** Requisition save or submission.
- **Outcome:** The requisition carries an estimated value in document currency, a functional value, the
  rate and rate date, and a budget requirement.
- **Rules:** PUR-BR-011, PUR-BR-012, PUR-CALC-001, PUR-CALC-002
- **Interfaces:** EXT-PUR-MCR-01, EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given lines of 5,100.00, 1,770.00, and 7,200.00 plus 120.00 non-recoverable tax, when values are
     calculated, then the estimated value is 14,190.00 in document currency.
  2. Given an estimated value of 40,000.00 USD and a functional rate of 3.6725 AED per USD, when the
     functional value is calculated, then it is 146,900.00 AED and the band is the 25,000.01–150,000.00
     band.
  3. Given no effective rate for the document currency, when submission is attempted, then the module
     rejects it with PUR-E-010 and keeps the requisition in `Draft`.

#### PUR-FR-008 — Submit a requisition for approval

- **Priority:** Must
- **Actors:** Requester
- **Statement:** The module shall submit a complete requisition for approval, determine the approval band
  and required approval levels from the functional value, request a budget check, and prevent sourcing
  and ordering until the requisition is approved.
- **Preconditions:** The requisition is `Draft` or `Returned`, has valid lines, and the requester is
  authorised for the department.
- **Trigger:** Requester submits the requisition.
- **Outcome:** The requisition is `PendingApproval`, an approval route is recorded, and a proposed budget
  commitment exists.
- **Rules:** PUR-BR-013, PUR-BR-014, PUR-BR-015, PUR-CALC-002, PUR-CFG-001, PUR-CFG-002
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given a requisition valued at 146,900.00 AED and a two-level band, when it is submitted, then two
     approval levels are required and the status is `PendingApproval`.
  2. Given a requisition whose department has no budget, when it is submitted under blocking budget
     control, then submission is rejected with PUR-E-005 and no approval route is created.
  3. Given a `Draft` requisition with no lines, when submission is attempted, then the module rejects it
     with PUR-E-001.

#### PUR-FR-009 — Approve, reject, or return a requisition

- **Priority:** Must
- **Actors:** Department Manager, Procurement Manager, Finance Controller, Chief Financial Officer
- **Statement:** The module shall record each approval decision against the document version, enforce the
  required approval order and segregation of duties, approve the requisition when all levels approve,
  and require a reason for rejection or return.
- **Preconditions:** The requisition is `PendingApproval` and the actor holds the required role and
  authority for the band.
- **Trigger:** An approver records a decision.
- **Outcome:** The requisition becomes `Approved`, `Rejected`, or `Returned`, with immutable approval
  evidence; approval commits the budget reservation.
- **Rules:** PUR-BR-016, PUR-BR-017, PUR-BR-018, PUR-BR-019, PUR-CFG-002
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given a two-level requisition, when the Department Manager approves first, then the requisition
     remains `PendingApproval` and only the second level is outstanding.
  2. Given a requester who is also an approver, when that actor attempts to approve the requisition, then
     the module rejects it with PUR-E-004.
  3. Given an approver whose limit is 100,000.00 AED, when that actor approves a 146,900.00 AED
     requisition alone, then the module rejects it with PUR-E-003 and the requisition remains pending.

#### PUR-FR-010 — Consolidate requisitions into a sourcing event

- **Priority:** Should
- **Actors:** Buyer, Category Manager
- **Statement:** The module shall consolidate approved requisition lines from one or more requisitions
  into a single RFQ, preserve the link from each RFQ line to its requisition lines, and prevent the same
  requisition quantity from being sourced twice.
- **Preconditions:** The requisitions are `Approved` and their categories are compatible.
- **Trigger:** Buyer selects requisition lines for sourcing.
- **Outcome:** An RFQ exists with consolidated lines, each carrying the sourced quantity and the
  remaining requisition quantity.
- **Rules:** PUR-BR-020, PUR-BR-021
- **Acceptance criteria:**
  1. Given two approved requisitions for the same category and delivery location, when their lines are
     consolidated, then one RFQ contains both lines and each retains its requisition reference.
  2. Given a requisition line of 500 units already sourced by 300 units, when consolidation is
     attempted for 250 units, then the module rejects it with PUR-E-002 and shows 200 units remaining.
  3. Given a consolidated RFQ, when one requisition is cancelled before award, then the RFQ line quantity
     is reduced and the other requisition remains sourced.

### 3.3 RFQ, Quotations, and Comparative Bid Analysis

#### PUR-FR-011 — Issue a request for quotation

- **Priority:** Must
- **Actors:** Buyer, Category Manager
- **Statement:** The module shall issue an RFQ to at least the configured minimum number of qualified
  suppliers, set a response deadline, record the invited suppliers, and keep quotation values sealed
  until the deadline when sealed sourcing is configured.
- **Preconditions:** The RFQ is `Draft`, has complete lines, a future deadline, and at least the minimum
  qualified suppliers or a recorded waiver.
- **Trigger:** Buyer issues the RFQ.
- **Outcome:** The RFQ is `Issued`, invitations are recorded, and the response deadline governs
  acceptance and visibility.
- **Rules:** PUR-BR-022, PUR-BR-023, PUR-BR-024, PUR-CFG-013, PUR-CFG-014, PUR-CFG-015
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given three qualified suppliers and a minimum of three, when the RFQ is issued, then it is `Issued`
     with three invitations and a response deadline.
  2. Given two qualified suppliers and a minimum of three, when issue is attempted without a waiver,
     then the module rejects it with PUR-E-007.
  3. Given sealed sourcing, when a buyer opens the RFQ before the deadline, then quotation values are not
     visible and only the response status is shown.

#### PUR-FR-012 — Record a supplier quotation

- **Priority:** Must
- **Actors:** Buyer, Supplier
- **Statement:** The module shall record a supplier quotation with quotation number, supplier, revision,
  receipt time, currency, validity date, lead time, payment terms, freight, insurance, duty, and one or
  more quotation lines, and shall evaluate responsiveness against the RFQ requirements.
- **Preconditions:** The RFQ is `Issued` or `Closed`, and the supplier is invited and qualified.
- **Trigger:** A supplier submits a quotation.
- **Outcome:** A `SupplierQuotation` exists with status `Received` and its lines, and the quotation is
  marked responsive, partially responsive, or non-responsive.
- **Rules:** PUR-BR-025, PUR-BR-026, PUR-BR-027, PUR-BR-028, PUR-CFG-016
- **Interfaces:** EXT-PUR-MCR-01
- **Acceptance criteria:**
  1. Given an invited qualified supplier and a complete quotation, when it is recorded, then it is
     `Received`, `RESPONSIVE`, and its lines are linked to the RFQ lines.
  2. Given a quotation currency with no effective rate, when the quotation is evaluated, then the module
     rejects the evaluation with PUR-E-010 and keeps the quotation unranked.
  3. Given a quotation that omits a required delivery location and validity date, when it is recorded,
     then it is `PARTIAL` and excluded from an automatic award recommendation.

#### PUR-FR-013 — Revise or withdraw a supplier quotation

- **Priority:** Must
- **Actors:** Buyer, Supplier
- **Statement:** The module shall preserve every quotation revision, increment the revision number for a
  replacement, keep the prior revision for audit, and prevent a revision after the quotation has been
  awarded.
- **Preconditions:** The quotation is `Received`, `UnderReview`, or `Shortlisted` and has not been awarded.
- **Trigger:** Supplier submits a corrected quotation or withdraws.
- **Outcome:** A new revision exists with the prior revision retained, or the quotation is `Withdrawn`;
  the bid comparison is marked for recalculation.
- **Rules:** PUR-BR-029, PUR-BR-030
- **Acceptance criteria:**
  1. Given revision 1 of a quotation, when revision 2 is recorded, then revision 1 remains readable and
     the current revision is 2.
  2. Given an awarded quotation, when a revision is attempted, then the module rejects it with PUR-E-024.
  3. Given a withdrawn quotation, when a comparison is produced, then the withdrawn quotation is excluded
     from ranking and its withdrawal reason is shown.

#### PUR-FR-014 — Compare supplier quotations

- **Priority:** Must
- **Actors:** Buyer, Category Manager
- **Statement:** The module shall compare responsive quotations using evaluated price and the configured
  non-price criteria, calculate a weighted score for each quotation, rank the quotations, and record the
  comparison as evidence for the award.
- **Preconditions:** At least two responsive quotations exist, or a sole-source justification is recorded.
- **Trigger:** Buyer completes quotation evaluation.
- **Outcome:** A `BidComparison` exists with evaluated prices, criterion scores, weighted totals, ranking,
  and a recommendation.
- **Rules:** PUR-BR-031, PUR-BR-032, PUR-BR-033, PUR-CALC-003, PUR-CALC-004, PUR-CFG-017
- **Interfaces:** EXT-PUR-MCR-01, EXT-PUR-GEC-01
- **Acceptance criteria:**
  1. Given three responsive quotations with evaluated prices of 108.15, 107.73, and 112.72 USD, when
     the comparison is calculated, then the price scores are 99.61, 100.00, and 95.57 respectively.
  2. Given weights of 50% price, 25% lead time, 15% quality, and 10% commercial, when the scores are
     calculated, then the highest weighted total is selected as the recommendation and the calculation is
     reproducible from the stored inputs.
  3. Given a comparison whose weights total 95%, when it is submitted for review, then the module rejects
     it with PUR-E-025.

#### PUR-FR-015 — Award a quotation

- **Priority:** Must
- **Actors:** Category Manager, Procurement Manager, Finance Controller
- **Statement:** The module shall award all or part of an RFQ to one or more responsive quotations,
  enforce quotation validity, record the awarded quantity and value, require an approved comparison or a
  sole-source justification, and create the resulting purchase order in `Draft`.
- **Preconditions:** The RFQ is `Closed`, the comparison is `Approved`, and the award approval is recorded.
- **Trigger:** Category Manager confirms the award.
- **Outcome:** The quotation is `Awarded`, the RFQ is `Awarded`, and one or more draft purchase orders
  reference the award.
- **Rules:** PUR-BR-034, PUR-BR-035, PUR-BR-036, PUR-BR-037
- **Acceptance criteria:**
  1. Given an approved comparison recommending supplier A for 500 units, when the award is confirmed,
     then supplier A's quotation is `Awarded` and a draft order for 500 units is created at the quoted
     price.
  2. Given a split award of 300 units to A and 200 units to B, when both awards are confirmed, then each
     quotation records its awarded quantity and the total awarded quantity does not exceed 500 units.
  3. Given a quotation whose validity ended before the award date, when the award is attempted, then the
     module rejects it with PUR-E-012 unless a renewed validity is recorded.

#### PUR-FR-016 — Close or cancel an RFQ without award

- **Priority:** Should
- **Actors:** Buyer, Category Manager
- **Statement:** The module shall close or cancel an RFQ without award when there is no responsive
  quotation, the requirement is withdrawn, or the sourcing strategy changes, and shall record the reason,
  the actor, and the disposition of every quotation.
- **Preconditions:** The RFQ is `Draft`, `Issued`, or `Closed` and has no completed award.
- **Trigger:** Sourcing decision to stop the event.
- **Outcome:** The RFQ is `Cancelled`, quotations are `Rejected` or `Expired`, and the linked requisitions
  return to `Approved` or `Sourcing` for re-sourcing.
- **Rules:** PUR-BR-038
- **Acceptance criteria:**
  1. Given an issued RFQ with no responses, when the buyer cancels it, then the RFQ is `Cancelled` with a
     reason and the requisitions can be sourced again.
  2. Given a closed RFQ with three quotations, when it is cancelled, then all three quotations are
     `Rejected` and retain their evaluation evidence.
  3. Given a cancelled RFQ, when a buyer attempts to award one of its quotations, then the module rejects
     the award.

### 3.4 Purchase Orders

#### PUR-FR-017 — Create a purchase order

- **Priority:** Must
- **Actors:** Buyer, Requester
- **Statement:** The module shall create a purchase order from an approved requisition, an awarded
  quotation, an active blanket agreement, or a justified direct purchase, snapshot the supplier and
  commercial terms, and record the order lines, prices, tax codes, delivery dates, and delivery locations.
- **Preconditions:** The source document is approved and valid, the supplier is qualified and not blocked,
  and the lines carry a valid price and tax basis.
- **Trigger:** Buyer converts an approved source into an order.
- **Outcome:** A `PurchaseOrder` exists in `Draft` with version 1, a document number, and a supplier
  snapshot.
- **Rules:** PUR-BR-039, PUR-BR-040, PUR-BR-041, PUR-BR-042, PUR-CFG-026
- **Interfaces:** EXT-PUR-MDM-01, EXT-PUR-MDM-02, EXT-PUR-VAT-01
- **Acceptance criteria:**
  1. Given an approved requisition for 500 units, when an order is created, then the order is `Draft`,
     version 1, and its net value equals the ordered quantity multiplied by the order price.
  2. Given a direct order without a requisition or agreement, when it is created above the configured
     direct-order threshold (PUR-CFG-026), then the module rejects it with PUR-E-029 until a
     justification is recorded.
  3. Given a blocked supplier, when an order is created, then the module rejects it with PUR-E-023.

#### PUR-FR-018 — Approve a purchase order

- **Priority:** Must
- **Actors:** Department Manager, Procurement Manager, Finance Controller, Chief Financial Officer
- **Statement:** The module shall approve a purchase order only when all approval levels for its
  functional value have approved, the approver is not the requester or buyer who created it, and the
  budget commitment is committed or an authorised override is recorded.
- **Preconditions:** The order is `PendingApproval`, the budget check has completed, and the supplier
  qualification is valid.
- **Trigger:** An approver records a decision.
- **Outcome:** The order is `Approved` with immutable approval evidence and a committed budget
  reservation, or `Cancelled` when rejected before issue.
- **Rules:** PUR-BR-043, PUR-BR-044, PUR-BR-045, PUR-CALC-002, PUR-CFG-003, PUR-CFG-006
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an order of 48,000.00 EUR and a functional rate of 3.95 AED per EUR, when the band is
     determined, then the functional value is 189,600.00 AED and three approval levels are required.
  2. Given an order within a two-level band, when only the first approval is recorded, then the order
     remains `PendingApproval` and cannot be issued.
  3. Given the buyer who created the order, when that buyer attempts to approve it, then the module
     rejects the approval with PUR-E-004.

#### PUR-FR-019 — Issue a purchase order to the supplier

- **Priority:** Must
- **Actors:** Buyer
- **Statement:** The module shall issue only an approved order, record the issue date and supplier
  contact, publish the order facts, and request supplier acknowledgement with delivery dates.
- **Preconditions:** The order is `Approved` and the supplier is active and qualified.
- **Trigger:** Buyer issues the order.
- **Outcome:** The order is `Issued`, the supplier receives the commitment, and the event
  `evt.pur.order.issued` is published.
- **Rules:** PUR-BR-046, PUR-BR-047
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given an approved order, when it is issued, then it is `Issued` and the issue date and supplier
     contact are recorded.
  2. Given a `Draft` order, when issue is attempted, then the module rejects it with PUR-E-015.
  3. Given an issued order, when the supplier is suspended after issue, then the order remains valid and
     only new commitments are blocked.

#### PUR-FR-020 — Amend a purchase order by change order

- **Priority:** Must
- **Actors:** Buyer, Procurement Manager, Finance Controller
- **Statement:** The module shall amend an issued order only through a change order that records the
  change type, reason, value delta, quantity delta, and required reapproval, and shall increment the
  order version only when the change is approved and applied.
- **Preconditions:** The order is `Approved`, `Issued`, `Acknowledged`, or `PartiallyReceived` and the
  proposed quantity does not fall below the received quantity.
- **Trigger:** A price, quantity, delivery, term, supplier, or line cancellation change is requested.
- **Outcome:** A `PurchaseOrderChange` exists; on application the order version increases, the commitment
  is adjusted, and the change is published.
- **Rules:** PUR-BR-048, PUR-BR-049, PUR-BR-050, PUR-CALC-008, PUR-CFG-004
- **Interfaces:** EXT-PUR-INV-01, EXT-PUR-ACP-01, EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an order of 100 units at 12.50 USD, when 20 units are added at 12.40 USD, then the value delta
     is 248.00 USD and the new order value is 1,498.00 USD.
  2. Given 95 units already received, when a change reduces the ordered quantity to 90, then the module
     rejects it with PUR-E-016.
  3. Given a change with a positive delta above the reapproval threshold, when the change is applied
     without approval, then the module rejects it with PUR-E-003.

#### PUR-FR-021 — Cancel a purchase order

- **Priority:** Must
- **Actors:** Buyer, Procurement Manager
- **Statement:** The module shall cancel an order only when no unreversed receipt exists, record the
  cancellation reason and actor, release the open budget commitment, notify Inventory and Accounts
  Payable, and preserve the order and its history as evidence.
- **Preconditions:** The order is `Draft`, `PendingApproval`, `Approved`, `Issued`, or `Acknowledged`.
- **Trigger:** Business decision to stop the purchase before any receipt.
- **Outcome:** The order is `Cancelled`, the commitment is released, and consumers are notified through
  events and interfaces.
- **Rules:** PUR-BR-051, PUR-BR-052, PUR-CALC-008
- **Interfaces:** EXT-PUR-INV-01, EXT-PUR-ACP-01, EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an issued order with no receipts, when it is cancelled, then it is `Cancelled` and the open
     commitment is released.
  2. Given an order with one confirmed receipt, when cancellation is attempted, then the module rejects it
     with PUR-E-017 and requires a return or a short close.
  3. Given a cancelled order, when Accounts Payable presents an invoice reference, then the match is
     rejected with PUR-E-022.

#### PUR-FR-022 — Close a purchase order short

- **Priority:** Must
- **Actors:** Procurement Manager, Budget Owner
- **Statement:** The module shall close an order short when the supplier will not deliver the remaining
  quantity, record the reason and approval, cancel the remaining open quantity, release the unused
  commitment, and preserve received and invoiced quantities.
- **Preconditions:** The order is `PartiallyReceived` or `Received` and the remaining quantity is not
  expected.
- **Trigger:** Supplier confirmation of non-delivery or a business decision to stop the balance.
- **Outcome:** The order is `Closed`, the open quantity is zero, and the unused commitment is released.
- **Rules:** PUR-BR-053, PUR-BR-054
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an order for 1,000 units with 980 received, when it is short-closed, then 20 units are
     cancelled, the order is `Closed`, and the commitment for 20 units is released.
  2. Given an order short-closed without approval, when the action is attempted, then the module rejects
     it with PUR-E-003.
  3. Given a short-closed order, when the supplier later delivers the cancelled quantity, then the receipt
     request is rejected with PUR-E-019.

#### PUR-FR-023 — Record a supplier order acknowledgement

- **Priority:** Should
- **Actors:** Buyer, Supplier
- **Statement:** The module shall record the supplier's acknowledgement or proposed change to delivery
  dates and quantities, update the delivery schedule from the acknowledgement, and keep the original
  promise for lateness measurement.
- **Preconditions:** The order is `Issued`.
- **Trigger:** Supplier acknowledges the order or proposes revised delivery dates.
- **Outcome:** The order is `Acknowledged`, the delivery schedule shows confirmed dates, and the original
  promise remains recorded.
- **Rules:** PUR-BR-055, PUR-BR-056
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given an issued order with one line due on 2027-01-15, when the supplier confirms that date, then the
     order is `Acknowledged` and the schedule shows a confirmed date.
  2. Given a supplier proposal to move delivery to 2027-01-25, when the buyer accepts it, then the schedule
     records both the original and the confirmed date.
  3. Given a supplier proposal that reduces the ordered quantity, when it is recorded, then the module
     requires a change order before the order value is reduced.

### 3.5 Blanket and Outline Agreements

#### PUR-FR-024 — Establish a blanket agreement

- **Priority:** Must
- **Actors:** Category Manager, Procurement Manager, Finance Controller
- **Statement:** The module shall establish a blanket agreement with a supplier for a category, agreement
  type, validity period, currency, agreed lines and prices, and either a value limit, a quantity limit, or
  a price-only basis, including an approved indexation basis where the agreement provides one, and shall
  activate it only after approval.
- **Preconditions:** The supplier is qualified for the category and the commercial terms are recorded.
- **Trigger:** Completion of a negotiation or a framework tender.
- **Outcome:** A `BlanketAgreement` exists in `Draft` and becomes `Active` on approval, with its limit and
  validity enforced on every release.
- **Rules:** PUR-BR-057, PUR-BR-058, PUR-BR-059
- **Acceptance criteria:**
  1. Given a value agreement of 500,000.00 AED valid for one year, when it is approved, then it is
     `Active`, consumption is zero, and its value limit is 500,000.00 AED.
  2. Given an agreement with a validity end date before its start date, when it is saved, then the module
     rejects it.
  3. Given a quantity agreement without a quantity limit, when it is saved, then the module rejects it
     because the agreement type requires a limit.

#### PUR-FR-025 — Create a release order against an agreement

- **Priority:** Must
- **Actors:** Buyer, Requester
- **Statement:** The module shall create a release order against an active agreement at the agreed price,
  consume the agreement's value or quantity, block a release that exceeds the limit or falls outside the
  validity period, and warn when consumption passes the configured warning percentage.
- **Preconditions:** The agreement is `Active` on the order date and the line is within the agreement
  scope.
- **Trigger:** A buyer places a call-off order under the agreement.
- **Outcome:** A `PurchaseOrder` of source type `AGREEMENT` exists, the agreement consumption is updated
  on approval, and the remaining limit is visible.
- **Rules:** PUR-BR-060, PUR-BR-061, PUR-BR-062, PUR-CFG-021
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an active value agreement with 100,000.00 AED remaining, when a 30,000.00 AED release is
     approved, then consumption becomes 30,000.00 AED and the remaining limit is 70,000.00 AED.
  2. Given an agreement that expired yesterday, when a release is created, then the module rejects it with
     PUR-E-014.
  3. Given a release that would consume 105% of the value limit, when it is submitted, then the module
     rejects it with PUR-E-013.

#### PUR-FR-026 — Monitor agreement consumption and expiry

- **Priority:** Should
- **Actors:** Category Manager, Procurement Administrator
- **Statement:** The module shall monitor agreement consumption and validity, warn before expiry and
  before the limit is exhausted, and prevent an expired or suspended agreement from being used for a new
  release.
- **Preconditions:** At least one agreement is `Active`.
- **Trigger:** Scheduled review or a release that changes consumption.
- **Outcome:** Agreements approaching expiry or exhaustion are flagged, and the agreement report shows
  consumed, remaining, and expiring values.
- **Rules:** PUR-BR-063, PUR-CFG-021
- **Acceptance criteria:**
  1. Given an agreement that ends in 30 days, when the monitoring review runs, then it appears in the
     expiring list.
  2. Given an agreement at 92% consumption and a warning threshold of 90%, when the next release is
     prepared, then the buyer sees a warning before approval.
  3. Given an expired agreement, when a release is attempted, then the module rejects it with PUR-E-014
     even if the supplier is otherwise qualified.

### 3.6 Delivery Schedules and Expediting

#### PUR-FR-027 — Maintain a delivery schedule

- **Priority:** Must
- **Actors:** Buyer, Supplier
- **Statement:** The module shall maintain one or more dated quantities for every open order line and
  shall require the active schedule quantities to equal the line open quantity.
- **Preconditions:** The order is `Issued` or `Acknowledged` and has an open quantity.
- **Trigger:** Order creation, supplier acknowledgement, or a schedule change.
- **Outcome:** `DeliverySchedule` records exist whose active quantities reconcile to the order line open
  quantity.
- **Rules:** PUR-BR-064, PUR-BR-065
- **Acceptance criteria:**
  1. Given an open line of 500 units, when a schedule of 200 units on 2027-01-10 and 300 units on
     2027-01-25 is recorded, then the schedule quantities total 500 units.
  2. Given a schedule total of 480 units for a 500-unit open line, when the order is issued, then the
     module rejects the issue and shows the 20-unit difference.
  3. Given a line with a single schedule, when a second schedule is added, then the first is reduced so
     that the total still equals the open quantity.

#### PUR-FR-028 — Reschedule or expedite a delivery

- **Priority:** Should
- **Actors:** Buyer, Supplier
- **Statement:** The module shall record a reschedule or expedite request with the original date, the
  requested date, the reason, and the supplier response, and shall retain the original promise for
  lateness and scorecard measurement.
- **Preconditions:** The schedule is `Planned` or `Confirmed` and the order is not closed.
- **Trigger:** Supply delay, demand change, or expediting decision.
- **Outcome:** The schedule shows the new date and status, and the original promise remains in history.
- **Rules:** PUR-BR-066, PUR-BR-067
- **Acceptance criteria:**
  1. Given a confirmed delivery of 2027-01-15, when the buyer reschedules to 2027-01-22 with a reason,
     then the new date is 2027-01-22 and the original date remains in history.
  2. Given a reschedule requested by the supplier, when the buyer rejects it, then the original date
     remains the promise and the rejection is recorded.
  3. Given a delivery after the original promise, when lateness is measured, then the line is late even
     if the rescheduled date was met.

### 3.7 Goods Receipt and Purchase Returns

#### PUR-FR-029 — Request a goods receipt

- **Priority:** Must
- **Actors:** Buyer, Receiving Clerk
- **Statement:** The module shall request a goods receipt from Inventory for an issued, acknowledged, or
  partially received order, stating the order line, requested quantity, warehouse, expected date, and
  receiving location, and shall not change the stock ledger itself.
- **Preconditions:** The order is `Issued`, `Acknowledged`, or `PartiallyReceived` and the warehouse is
  receiving-enabled.
- **Trigger:** Goods are expected or physically arrive.
- **Outcome:** A `GoodsReceiptRequest` exists in `Requested` status and is handed to Inventory; PUR records
  the request but owns no stock quantity.
- **Rules:** PUR-BR-068, PUR-BR-069, PUR-BR-070
- **Interfaces:** EXT-PUR-INV-01
- **Acceptance criteria:**
  1. Given an issued order with 500 open units, when a receipt of 200 units is requested, then the request
     is `Requested` and Inventory receives the request reference.
  2. Given a cancelled order, when a receipt is requested, then the module rejects it with PUR-E-019.
  3. Given a service line, when a receipt is requested, then the module requires a service acceptance
     record instead of a warehouse quantity.

#### PUR-FR-030 — Record a partial receipt

- **Priority:** Must
- **Actors:** Receiving Clerk, Buyer
- **Statement:** The module shall record the receipt confirmation from Inventory, update received,
  accepted, rejected, returned, and open quantities, keep the order open for the balance, and mark the
  order `PartiallyReceived` when any line remains open.
- **Preconditions:** A receipt request is `Requested` or `PartiallyConfirmed`.
- **Trigger:** Inventory confirms the received, accepted, and rejected quantities.
- **Outcome:** The receipt request is `PartiallyConfirmed` or `Confirmed`, order line quantities are
  updated, and the event `evt.pur.receipt.confirmed` is published.
- **Rules:** PUR-BR-071, PUR-BR-072, PUR-BR-073, PUR-CALC-005
- **Interfaces:** EXT-PUR-INV-01
- **Acceptance criteria:**
  1. Given an order for 1,000 units, when 400 units are confirmed, then received is 400, open is 600, and
     the order is `PartiallyReceived`.
  2. Given a second confirmation of 580 units, when it is recorded, then received is 980 and open is 20.
  3. Given a confirmed receipt of 980 units against 1,000 ordered, when the match is prepared, then only
     980 units are eligible for invoice matching.

#### PUR-FR-031 — Enforce receipt quantity tolerances

- **Priority:** Must
- **Actors:** Receiving Clerk, Procurement Manager
- **Statement:** The module shall enforce the configured over-receipt and under-receipt tolerances, accept
  a receipt within tolerance, require approval above the over-receipt tolerance, and flag an under-receipt
  that exceeds the tolerance for short-close or follow-up action.
- **Preconditions:** The order line has an ordered quantity and configured tolerances.
- **Trigger:** A receipt confirmation is recorded.
- **Outcome:** The receipt is accepted, accepted with a shortfall flag, or rejected with a tolerance error
  and an approval requirement.
- **Rules:** PUR-BR-074, PUR-BR-075, PUR-CALC-005, PUR-CFG-011, PUR-CFG-012
- **Acceptance criteria:**
  1. Given an order for 1,000 units, a 2% over-receipt tolerance, and a receipt of 1,020 units, when the
     receipt is recorded, then it is accepted as the maximum permitted quantity.
  2. Given the same order and a receipt of 1,025 units, when the receipt is recorded without approval,
     then the module rejects it with PUR-E-018.
  3. Given a receipt of 940 units against 1,000 ordered with a 5% under-receipt tolerance, when it is
     recorded, then it is accepted with a shortfall escalation flag and an open quantity of 60 units.

#### PUR-FR-032 — Return goods to a supplier

- **Priority:** Must
- **Actors:** Buyer, Receiving Clerk, Procurement Manager
- **Statement:** The module shall record a purchase return with the order, receipt, quantity, reason, and
  value, validate the returnable quantity as received less prior returns, request the stock return from
  Inventory, and record the supplier credit or debit-note reference.
- **Preconditions:** The goods were received, the receipt is confirmed, and the returnable quantity is
  positive.
- **Trigger:** Damaged, wrong, rejected, over-delivered, or commercially returned goods.
- **Outcome:** A `PurchaseReturn` exists in `Draft` and progresses to `Approved`, `Dispatched`,
  `Confirmed`, and `Credited`; the matched and returnable quantities are reduced.
- **Rules:** PUR-BR-076, PUR-BR-077, PUR-BR-078, PUR-CALC-006
- **Interfaces:** EXT-PUR-INV-01, EXT-PUR-ACP-01
- **Acceptance criteria:**
  1. Given 980 units received and no prior returns, when 30 units are returned for damage, then 950 units
     remain returnable and 950 units remain match-eligible.
  2. Given 30 units already returned, when a further 955 units are returned against 980 received, then the
     module rejects it with PUR-E-020.
  3. Given an approved return, when Inventory confirms the stock return, then the return is `Confirmed`
     and the supplier credit reference can be recorded.

### 3.8 Invoice Matching Handoff

#### PUR-FR-033 — Prepare a three-way match record

- **Priority:** Must
- **Actors:** Buyer, Accounts Payable Specialist
- **Statement:** The module shall prepare a three-way match record that compares the purchase order, the
  accepted receipt or service acceptance, and the supplier invoice lines, calculates price, quantity, and
  tax variances, and classifies the result as matched or exception. Stock and import lines use a three-way
  comparison; service lines use a two-way comparison against the accepted service, according to
  configuration.
- **Preconditions:** The order is issued or partially received, a receipt or service acceptance exists,
  and the supplier invoice lines are available.
- **Trigger:** Accounts Payable requests a match for a supplier invoice.
- **Outcome:** An `InvoiceMatchRecord` exists in `Matched` or `Exception` with variances, tolerance
  result, and evidence; the matching event is published.
- **Rules:** PUR-BR-079, PUR-BR-080, PUR-BR-081, PUR-CALC-006, PUR-CFG-007, PUR-CFG-008, PUR-CFG-009, PUR-CFG-010
- **Interfaces:** EXT-PUR-ACP-01, EXT-PUR-VAT-01
- **Acceptance criteria:**
  1. Given an order for 100 units at 12.50 USD, 98 units received, and an invoice for 98 units at
     12.80 USD, when the match is prepared, then the price variance is 29.40 USD and the record is
     `Exception` because the tolerance is 25.00 USD.
  2. Given the same receipt and an invoice for 98 units at 12.70 USD, when the match is prepared, then the
     price variance is 19.60 USD, within tolerance, and the record is `Matched`.
  3. Given a service line with an accepted service value of 8,000.00 USD and an invoice for 8,000.00 USD,
     when the match is prepared, then the record is `Matched` without a quantity variance.

#### PUR-FR-034 — Resolve a match exception

- **Priority:** Must
- **Actors:** Procurement Manager, Finance Controller, Accounts Payable Specialist
- **Statement:** The module shall require an authorised resolution for every match exception, record the
  resolution type, reason, approver, and revised quantities or prices, and prevent release while an
  unresolved exception exists.
- **Preconditions:** The match record is `Exception`.
- **Trigger:** A price, quantity, tax, or terms variance outside tolerance.
- **Outcome:** The match record is `Resolved` with an accepted resolution, or `Rejected`; the resolution
  is immutable evidence.
- **Rules:** PUR-BR-082, PUR-BR-083, PUR-BR-084
- **Interfaces:** EXT-PUR-ACP-01
- **Acceptance criteria:**
  1. Given a price variance of 29.40 USD against a 25.00 USD tolerance, when the Finance Controller
     approves the variance with a reason, then the match is `Resolved` and can be released.
  2. Given the same exception, when the buyer attempts to resolve it without the required authority, then
     the module rejects the resolution with PUR-E-003.
  3. Given an unresolved exception, when release is attempted, then the module rejects it with PUR-E-021.

#### PUR-FR-035 — Release or hold a match record for Accounts Payable

- **Priority:** Must
- **Actors:** Procurement Manager, Finance Controller
- **Statement:** The module shall release only a matched or resolved record to Accounts Payable, provide
  the complete match evidence and order terms, and record a hold with a reason when the invoice must not
  proceed.
- **Preconditions:** The match record is `Matched` or `Resolved` and the released value is within the
  approved commitment or has a budget override.
- **Trigger:** Procurement release decision.
- **Outcome:** The match record is `Released`, the handoff to Accounts Payable is complete, and the order
  line invoiced quantity is updated.
- **Rules:** PUR-BR-085, PUR-BR-086, PUR-CALC-006
- **Interfaces:** EXT-PUR-ACP-01
- **Acceptance criteria:**
  1. Given a matched record for 1,225.00 USD, when it is released, then Accounts Payable receives the
     match reference and the order line invoiced quantity increases by 98 units.
  2. Given a cancelled order and a presented invoice, when release is attempted, then the module rejects
     it with PUR-E-022.
  3. Given a released record, when a duplicate release is requested with the same match reference, then
     the module returns the original release result without creating a second handoff.

### 3.9 Supplier Evaluation and Scorecards

#### PUR-FR-036 — Capture supplier performance inputs

- **Priority:** Must
- **Actors:** Buyer, Receiving Clerk, Accounts Payable Specialist
- **Statement:** The module shall capture supplier performance inputs for every evaluated period: promised
  and actual delivery dates, accepted and rejected quantities, return quantities and reasons, quotation
  response times, price changes, and invoice-match exceptions attributable to the supplier.
- **Preconditions:** The supplier has at least one order, quotation, or receipt in the period.
- **Trigger:** Receipt confirmation, return confirmation, quotation receipt, or match resolution.
- **Outcome:** Performance facts exist with supplier, category, period, source document, and value; no
  subjective adjustment is applied without a reason.
- **Rules:** PUR-BR-087, PUR-BR-088
- **Interfaces:** EXT-PUR-INV-01, EXT-PUR-ACP-01
- **Acceptance criteria:**
  1. Given a receipt confirmed three days after the promised date, when performance inputs are captured,
     then the delivery fact records three late days and the source receipt.
  2. Given 100 units received and 4 rejected, when quality inputs are captured, then the acceptance rate
     is 96.00% for that receipt.
  3. Given a quotation received after the RFQ deadline, when responsiveness is captured, then the
     response is recorded as late and is excluded from the responsiveness numerator.

#### PUR-FR-037 — Calculate a supplier scorecard

- **Priority:** Must
- **Actors:** Procurement Manager, Category Manager
- **Statement:** The module shall calculate a period scorecard for a supplier from configured criteria and
  weights, apply the configured period weighting, derive the standing, and produce a reproducible result
  from the stored inputs.
- **Preconditions:** The period is complete, the criteria weights total 100.00, and at least one
  performance input exists or a no-activity policy is configured.
- **Trigger:** Period close or a manual scorecard calculation.
- **Outcome:** A `SupplierScorecard` exists in `Calculated` with criterion scores, period score, weighted
  score, and standing.
- **Rules:** PUR-BR-089, PUR-BR-090, PUR-CALC-009, PUR-CFG-018, PUR-CFG-019, PUR-CFG-020, PUR-CFG-027
- **Acceptance criteria:**
  1. Given on-time 92%, quality 97%, price index 96, and responsiveness 80%, when weights of 40%, 35%,
     15%, and 10% are applied, then the period score is 93.15.
  2. Given period scores of 93.15, 88.00, and 85.00 with weights of 60%, 30%, and 10%, when the weighted
     score is calculated, then it is 90.79 and the standing is `PREFERRED`.
  3. Given a period with no receipts or quotations, when the scorecard is calculated, then the configured
     no-activity policy applies and the scorecard states the basis.

#### PUR-FR-038 — Publish a scorecard and apply its consequence

- **Priority:** Must
- **Actors:** Procurement Manager, Category Manager
- **Statement:** The module shall publish a reviewed scorecard, apply the configured standing action to
  new RFQs and orders, record an exception when a blocked supplier must be used, and publish the scorecard
  fact to consumers.
- **Preconditions:** The scorecard is `Calculated` and reviewed by the Procurement Manager.
- **Trigger:** Scorecard publication.
- **Outcome:** The scorecard is `Published`, the standing action is effective, and the event
  `evt.pur.scorecard.published` is published.
- **Rules:** PUR-BR-091, PUR-BR-092, PUR-BR-093
- **Interfaces:** EXT-PUR-MDM-01
- **Acceptance criteria:**
  1. Given a score of 48.00 with a `BLOCKED` standing and a `BLOCK_ORDER` action, when the scorecard is
     published, then a new order for the supplier is rejected with PUR-E-023.
  2. Given the same supplier and an approved emergency exception, when an order is created, then the order
     is allowed and the exception reference is stored.
  3. Given a published scorecard, when the same period is recalculated, then a new version is created and
     the prior published version remains readable.

### 3.10 Budget Commitment and Funds Control

#### PUR-FR-039 — Check budget availability

- **Priority:** Must
- **Actors:** Buyer, Budget Owner, Finance Controller
- **Statement:** The module shall check budget availability against the budget account, fiscal year, and
  period before approving a requisition, order, or positive change order, using the available amount
  returned by the budget owner.
- **Preconditions:** The document has a budget account and a functional value, and the period is not
  closed.
- **Trigger:** Requisition submission, order submission, or change order submission.
- **Outcome:** The check returns available, warning, or blocked with the available amount and the shortfall
  or excess; the result is recorded on the document.
- **Rules:** PUR-BR-094, PUR-BR-095, PUR-BR-096, PUR-CALC-007, PUR-CFG-005, PUR-CFG-006
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given a budget of 500,000.00 AED, actual 120,000.00 AED, and open commitments of 210,000.00 AED, when
     availability is checked, then the available amount is 170,000.00 AED.
  2. Given a new requisition of 180,000.00 AED against 170,000.00 AED available and blocking control, when
     it is submitted, then the module rejects it with PUR-E-005 and shows a 10,000.00 AED shortfall.
  3. Given the same shortfall and an authorised override within the configured limit, when the Finance
     Controller approves the override, then the document proceeds with the override recorded.

#### PUR-FR-040 — Commit and adjust budget

- **Priority:** Must
- **Actors:** Buyer, Finance Controller
- **Statement:** The module shall request a budget commitment on approval, record the external commitment
  reference, adjust the commitment for an applied change order, and keep the commitment reconciled to the
  document value.
- **Preconditions:** The document is approved or a change order is applied.
- **Trigger:** Approval or change application.
- **Outcome:** A `BudgetCommitment` exists in `Committed` or `PartiallyConsumed` with a reference, and its
  committed amount equals the open commitment of the document.
- **Rules:** PUR-BR-097, PUR-BR-098, PUR-CALC-007, PUR-CALC-008
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given an approved order of 1,250.00 USD, when the commitment is requested, then a commitment of
     1,250.00 USD exists with the budget owner's reference.
  2. Given an applied change that increases the order by 248.00 USD, when the commitment is adjusted, then
     the committed amount becomes 1,498.00 USD.
  3. Given a commitment request replayed with the same document version, when the budget owner returns the
     original reference, then the module records one commitment and does not double-count it.

#### PUR-FR-041 — Release a budget commitment

- **Priority:** Must
- **Actors:** Buyer, Finance Controller
- **Statement:** The module shall release the open portion of a commitment when a document is cancelled,
  short-closed, or fully consumed, and shall record the released amount, reason, and external release
  reference.
- **Preconditions:** The commitment is `Committed` or `PartiallyConsumed` and its document is cancelled,
  closed, or fully consumed.
- **Trigger:** Cancellation, short close, final invoice match release, or period-end cleanup.
- **Outcome:** The commitment is `Released` or `Consumed` with no negative open amount, and the budget
  owner's available amount increases by the released amount.
- **Rules:** PUR-BR-099, PUR-BR-100, PUR-CALC-008, PUR-CFG-022
- **Interfaces:** EXT-PUR-GNL-01
- **Acceptance criteria:**
  1. Given a commitment of 1,250.00 USD and an order cancelled before receipt, when the release is
     recorded, then 1,250.00 USD is released and the commitment is `Released`.
  2. Given a commitment of 1,250.00 USD, 1,225.00 USD invoiced, and a 25.00 USD short close, when the
     release is recorded, then 25.00 USD is released and the commitment is `Consumed`.
  3. Given a closed budget period, when release is attempted, then the module records the release as
     pending and routes it to the next open period with the Finance Controller's approval.

### 3.11 Tax and Import Evidence

#### PUR-FR-042 — Determine the tax treatment of a procurement line

- **Priority:** Must
- **Actors:** Buyer, Tax Specialist
- **Statement:** The module shall request a tax determination for each order line from the tax service
  using the legal entity, supplier, item or category, procurement type, origin, and destination, and shall
  snapshot the returned tax code, rate, recoverability, and jurisdiction on the line.
- **Preconditions:** The line has a supplier, item or category, legal entity, and delivery destination.
- **Trigger:** Order line creation or a tax-relevant change before issue.
- **Outcome:** The order line carries a tax code and rate snapshot, the recoverable and non-recoverable
  amounts, and the determination source.
- **Rules:** PUR-BR-101, PUR-BR-102, PUR-BR-103, PUR-CFG-025
- **Interfaces:** EXT-PUR-VAT-01
- **Acceptance criteria:**
  1. Given a standard-rated domestic line, when the tax service returns a 5% recoverable code, then the
     line stores the code, 5% rate, and recoverable flag.
  2. Given no effective tax code, when the order is submitted, then the module rejects it with PUR-E-027.
  3. Given a tax rate change after the order was issued, when the order is reopened, then the line keeps
     its original tax snapshot and a change order is required to use the new rate.

#### PUR-FR-043 — Assemble import and customs evidence

- **Priority:** Should
- **Actors:** Trade Compliance Officer, Buyer
- **Statement:** The module shall assemble an import evidence pack for every import order above the
  configured threshold, containing the tariff classification, country of origin, customs value basis,
  freight and insurance, estimated duty, supplier invoice reference, and supporting document references,
  and shall hand it to the customs module.
- **Preconditions:** The order has at least one `IMPORT` line and the threshold is met.
- **Trigger:** Order issue or preparation of the customs declaration.
- **Outcome:** An evidence pack exists with a completeness status and is available to the customs module;
  incomplete packs block the affected line from release to customs.
- **Rules:** PUR-BR-104, PUR-BR-105, PUR-CFG-023
- **Interfaces:** EXT-PUR-GEC-01
- **Acceptance criteria:**
  1. Given an import order of 60,000.00 USD and a 10,000.00 USD threshold, when the evidence pack is
     assembled, then it contains the tariff code, origin, customs value, freight, insurance, and duty
     estimate.
  2. Given an import line with no tariff classification, when the pack is assembled, then the module
     reports PUR-E-028 and marks the pack incomplete.
  3. Given a completed pack, when the customs module acknowledges it, then the pack stores the
     acknowledgement reference and the declaration status.

### 3.12 Controls, Audit, and Reporting

#### PUR-FR-044 — Enforce segregation of duties

- **Priority:** Must
- **Actors:** Procurement Administrator, Internal Auditor
- **Statement:** The module shall prevent the same actor from holding incompatible procurement
  capabilities: requester and approver, buyer and approver, receipt confirmer and match releaser, and
  scorecard definer and scorecard publisher.
- **Preconditions:** The actor has at least one procurement role.
- **Trigger:** Role assignment or an attempted action.
- **Outcome:** The incompatible action is rejected with a business error, and the attempted conflict is
  recorded for the Internal Auditor.
- **Rules:** PUR-BR-106, PUR-BR-107
- **Acceptance criteria:**
  1. Given an actor who approved a requisition and also holds the buyer capability, when that actor
     attempts to issue the resulting order, then the module rejects the issue with PUR-E-004.
  2. Given an actor who confirmed a receipt, when that actor attempts to release the related match, then
     the module rejects the release with PUR-E-004.
  3. Given a procurement administrator, when incompatible capabilities are assigned, then the assignment
     is rejected and the conflict is logged.

#### PUR-FR-045 — Record an immutable procurement audit trail

- **Priority:** Must
- **Actors:** Internal Auditor, Procurement Administrator
- **Statement:** The module shall record an immutable audit trail for every material procurement fact:
  creation, submission, approval, rejection, award, issue, change, receipt, return, match resolution,
  release, cancellation, and scorecard publication, including actor, time, document version, before and
  after values, reason, and evidence hash.
- **Preconditions:** A material procurement action occurs.
- **Trigger:** Any state change or approval decision.
- **Outcome:** Audit entries exist that cannot be edited or deleted, and the trail can be reconstructed
  for a document or a supplier.
- **Rules:** PUR-BR-108, PUR-BR-109
- **Acceptance criteria:**
  1. Given an approved order, when the audit trail is produced, then it shows the creator, each approver,
     the approval times, and the approved version.
  2. Given an attempt to edit an approval decision, when the change is submitted, then the module rejects
     it and retains the original evidence.
  3. Given a cancelled order, when the trail is produced, then it shows the cancellation reason, the actor,
     and the released commitment amount.

#### PUR-FR-046 — Retain and dispose of procurement records

- **Priority:** Must
- **Actors:** Procurement Administrator, Internal Auditor, Legal Counsel
- **Statement:** The module shall retain procurement documents and evidence for the configured retention
  period, apply a legal hold that prevents disposal, and dispose of eligible records only through an
  approved, logged disposition.
- **Preconditions:** A record has reached the end of its retention period or is placed on legal hold.
- **Trigger:** Retention review or a legal hold instruction.
- **Outcome:** Records are retained, held, or disposed with evidence; no record under legal hold is
  deleted.
- **Rules:** PUR-BR-110, PUR-BR-111, PUR-CFG-024
- **Acceptance criteria:**
  1. Given a record within its retention period, when disposal is attempted, then the module rejects it
     with PUR-E-026 and the record remains available.
  2. Given a record under legal hold, when disposal is attempted, then the module rejects it with
     PUR-E-026.
  3. Given an eligible record and an approved disposition, when disposal is completed, then the
     disposition log records the record identity, approver, date, and basis.

#### PUR-FR-047 — Produce procurement reports and inquiries

- **Priority:** Must
- **Actors:** Buyer, Procurement Manager, Finance Controller, Internal Auditor
- **Statement:** The module shall produce the reports and inquiries in §8 from the recorded procurement
  facts, support filtering by legal entity, period, supplier, category, buyer, and status, and show the
  reconciliation basis for every total.
- **Preconditions:** Procurement documents exist for the requested scope.
- **Trigger:** Management review, period close, audit, or operational follow-up.
- **Outcome:** Reports are produced with the stated grain, parameters, columns, and totals, and every row
  drills to its source document.
- **Rules:** PUR-BR-112
- **Acceptance criteria:**
  1. Given orders in two legal entities, when the order register is produced for one legal entity, then
     only that entity's orders appear and the total equals the sum of their open values.
  2. Given a commitment report, when the total committed amount is compared with the open order value,
     then the two agree or the report shows the reconciling difference.
  3. Given a report row, when the user drills down, then the referenced requisition, order, receipt, or
     match record is available as evidence.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

The catalog states every business rule with its scope, enforcement timing, and the error raised when it is
violated. A rule with no error is a control that changes the document state or the evidence rather than a
rejection.

#### Supplier qualification and category rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-001 | A supplier qualification requires at least one evidence reference and an approving actor. | All qualifications | Approval | PUR-E-009 |
| PUR-BR-002 | Only a `QUALIFIED` or `CONDITIONAL` qualification permits sourcing in its category. | RFQ and order | Invitation and approval | PUR-E-009 |
| PUR-BR-003 | A competitive category requires the configured minimum number of qualified suppliers; a shortfall requires a recorded waiver. | RFQ issue | Issue | PUR-E-007 |
| PUR-BR-004 | A suspended qualification blocks new RFQs and orders in the category but does not alter issued orders. | Supplier and category | Invitation and order approval | PUR-E-009 |
| PUR-BR-005 | A disqualified supplier remains blocked until a new qualification is approved. | Supplier and category | Invitation and order approval | PUR-E-009 |
| PUR-BR-006 | A `STOCK` line requires a receiving warehouse; a `SERVICE` line requires service acceptance; a `CAPITAL` line is identified for downstream capitalization review; an `IMPORT` line requires origin and tariff data. | All lines | Line save and order issue | PUR-E-001 |
| PUR-BR-007 | An `IMPORT` line requires a country of origin and a tariff classification before the order is issued. | Import lines | Order issue | PUR-E-028 |
| PUR-BR-008 | A `SERVICE` line is matched on accepted service value and never requires a stock receipt. | Service lines | Match preparation | — |

#### Requisition and approval rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-009 | A requisition requires at least one line with a positive quantity, unit of measure, price, need-by date, and delivery location. | Requisitions | Submit | PUR-E-001 |
| PUR-BR-010 | Document numbers are unique within the legal entity, document type, and fiscal year and are never reused. | All documents | Creation | — |
| PUR-BR-011 | Estimated value is the sum of line net values plus non-recoverable tax, in document currency. | Requisitions and quotes | Save and submit | PUR-E-001 |
| PUR-BR-012 | Functional value uses the submission-date rate, and the rate, rate date, and rate source are recorded. | Approval and budget | Submit | PUR-E-010 |
| PUR-BR-013 | A requisition must be approved before sourcing or ordering, unless an emergency purchase is approved retrospectively under the emergency policy. | Requisitions | Sourcing and order | PUR-E-002 |
| PUR-BR-014 | A budget check is required at requisition submission and again at order approval. | Requisitions and orders | Submit and approval | PUR-E-005 |
| PUR-BR-015 | A submitted requisition version is fixed; a change requires a return and a new version. | Requisitions | Submission | — |
| PUR-BR-016 | Approval levels and approver limits follow the configured band and the actor's recorded authority. | Requisitions, orders, changes | Approval | PUR-E-003 |
| PUR-BR-017 | The requester or creator of a document cannot approve the same document version. | Requisitions, orders, changes, matches | Approval | PUR-E-004 |
| PUR-BR-018 | Approval decisions are immutable; a rejection or return requires a reason. | All approvals | Approval | — |
| PUR-BR-019 | Final approval of a requisition commits its budget reservation. | Requisitions | Final approval | PUR-E-005 |
| PUR-BR-020 | An RFQ line cannot exceed the unsourced quantity of its requisition lines. | RFQ creation | Save | PUR-E-002 |
| PUR-BR-021 | A requisition line quantity cannot be sourced twice; the remaining quantity is tracked until ordered or cancelled. | Requisitions | Sourcing | PUR-E-002 |
| PUR-BR-022 | An RFQ requires at least the configured minimum number of qualified invited suppliers or a recorded waiver. | RFQ issue | Issue | PUR-E-007 |
| PUR-BR-023 | An RFQ response deadline must be in the future at issue, and a quotation received after the deadline is recorded as late. | RFQ and quotations | Receipt | PUR-E-008 |
| PUR-BR-024 | When sealed sourcing is configured, quotation values are not visible before the deadline. | Sealed RFQs | Before deadline | — |

#### Quotation and award rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-025 | A quotation may be recorded only for an invited supplier with a valid qualification, unless a waiver is recorded. | Quotations | Receipt | PUR-E-009 |
| PUR-BR-026 | A quotation states currency, validity date, lead time, payment terms, and at least one line. | Quotations | Receipt | PUR-E-010 |
| PUR-BR-027 | A quotation line must use the RFQ unit of measure and a comparable item or specification. | Quotations | Evaluation | PUR-E-011 |
| PUR-BR-028 | A quotation revision increments the revision number and preserves every prior revision. | Quotations | Revision | PUR-E-024 |
| PUR-BR-029 | A quotation awarded or rejected cannot be revised, except through a new sourcing event. | Quotations | Revision | PUR-E-024 |
| PUR-BR-030 | A withdrawn quotation is excluded from ranking and retains its withdrawal evidence. | Quotations | Comparison | — |
| PUR-BR-031 | Evaluated price includes freight, insurance, duty, and non-recoverable tax, less discounts, allocated to the quoted quantity. | Quotations | Comparison | PUR-E-011 |
| PUR-BR-032 | Comparison weights must total 100.00 and every scored quotation must be responsive. | Comparisons | Review | PUR-E-025 |
| PUR-BR-033 | The lowest evaluated price is not the sole award criterion; a recommendation that is not the lowest evaluated price requires a recorded justification. | Awards | Approval | — |
| PUR-BR-034 | An award must occur within the quotation validity period or after a recorded renewal. | Awards | Award | PUR-E-012 |
| PUR-BR-035 | A split award must not exceed the sourced quantity, and each awarded supplier records its own quantity and value. | Awards | Award | — |
| PUR-BR-036 | An award creates a draft purchase order and does not itself create a commitment. | Awards | Award | — |
| PUR-BR-037 | A sole-source award requires a recorded justification and the approval of the Category Manager and Procurement Manager. | Sole-source awards | Award | PUR-E-007 |
| PUR-BR-038 | Cancelling an RFQ disposes every quotation as rejected or expired and prevents a later award. | RFQ cancellation | Cancellation | — |

#### Purchase order and change rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-039 | A purchase order requires an approved requisition, an approved award, an active agreement, or a justified direct purchase. | Orders | Creation | PUR-E-029 |
| PUR-BR-040 | The supplier identity, legal name, tax registration, currency, payment terms, and remit-to reference are snapshotted at order creation. | Orders | Creation | — |
| PUR-BR-041 | An order price cannot exceed the awarded or agreement price without an approved change order. | Orders | Creation and change | PUR-E-003 |
| PUR-BR-042 | An order quantity cannot exceed the awarded or requisition quantity without an approved change order. | Orders | Creation and change | PUR-E-003 |
| PUR-BR-043 | The approval band for an order is determined from its functional value at submission. | Orders | Submit | — |
| PUR-BR-044 | The buyer who created an order cannot approve it; a separate approver is required at every level. | Orders | Approval | PUR-E-004 |
| PUR-BR-045 | An order must be approved before it is issued. | Orders | Issue | PUR-E-015 |
| PUR-BR-046 | Issuing an order records the issue date, supplier contact, and order version and publishes the order fact. | Orders | Issue | — |
| PUR-BR-047 | A supplier suspension after issue does not cancel or invalidate the issued order. | Orders | After issue | — |
| PUR-BR-048 | Any change to an issued order requires a change order with a change type, reason, and value or quantity delta. | Orders | Change | — |
| PUR-BR-049 | A change cannot reduce the ordered quantity below the received quantity. | Orders | Change application | PUR-E-016 |
| PUR-BR-050 | A positive value delta at or above the configured threshold requires reapproval before application. | Orders | Change approval | PUR-E-003 |
| PUR-BR-051 | An order with an unreversed receipt cannot be cancelled; it must be returned or short-closed. | Orders | Cancellation | PUR-E-017 |
| PUR-BR-052 | Cancellation releases the open commitment and notifies Inventory and Accounts Payable. | Orders | Cancellation | PUR-E-022 |
| PUR-BR-053 | A short close requires a reason and approval and cancels only the undelivered quantity. | Orders | Short close | PUR-E-003 |
| PUR-BR-054 | A short-closed quantity cannot be received later without a new order or an approved reopening. | Orders | Receipt | PUR-E-019 |
| PUR-BR-055 | A supplier acknowledgement records confirmed dates and quantities and retains the original promise. | Orders | Acknowledgement | — |
| PUR-BR-056 | A supplier proposal that changes quantity or price requires a change order before it takes effect. | Orders | Acknowledgement | — |

#### Agreement and schedule rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-057 | An agreement states its type, validity, currency, lines, and the limit required by its type. | Agreements | Creation | PUR-E-014 |
| PUR-BR-058 | An agreement becomes active only after approval. | Agreements | Activation | — |
| PUR-BR-059 | Agreement prices are fixed for the validity period unless an approved indexation clause applies. | Agreements | Release | — |
| PUR-BR-060 | A release order may reference only an active agreement whose validity covers the release date. | Releases | Creation and approval | PUR-E-014 |
| PUR-BR-061 | A release cannot exceed the remaining value or quantity limit of its agreement. | Releases | Approval | PUR-E-013 |
| PUR-BR-062 | A release uses the agreement price, adjusted only by an approved indexation. | Releases | Creation | — |
| PUR-BR-063 | Agreement consumption warns at the configured warning percentage and blocks above 100%. | Agreements | Release | PUR-E-013 |
| PUR-BR-064 | Active delivery schedule quantities must equal the order line open quantity. | Orders | Issue and change | — |
| PUR-BR-065 | A schedule date cannot be earlier than the order date. | Orders | Schedule save | — |
| PUR-BR-066 | A reschedule or expedite records the original date, requested date, reason, and supplier response. | Schedules | Reschedule | — |
| PUR-BR-067 | Lateness is measured against the original promise, not a later agreed reschedule. | Scorecards | Measurement | — |

#### Receipt and return rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-068 | A receipt may be requested only against an issued, acknowledged, or partially received order. | Receipts | Request | PUR-E-019 |
| PUR-BR-069 | A receipt request states the order line, requested quantity, warehouse, expected date, and receiving location. | Receipts | Request | — |
| PUR-BR-070 | PUR records receipt requests and confirmations but never posts a stock quantity or stock value. | Receipts | All | — |
| PUR-BR-071 | Confirmed quantity equals accepted quantity plus rejected quantity; open quantity equals ordered quantity less received quantity. | Receipts | Confirmation | — |
| PUR-BR-072 | A partial receipt keeps the order and line open for the balance. | Receipts | Confirmation | — |
| PUR-BR-073 | Match-eligible quantity equals accepted quantity less returned quantity. | Receipts and returns | Match | — |
| PUR-BR-074 | A receipt within the over-receipt tolerance is accepted; above it requires approval. | Receipts | Confirmation | PUR-E-018 |
| PUR-BR-075 | An under-receipt beyond the tolerance is accepted with a shortfall flag and a follow-up action. | Receipts | Confirmation | — |
| PUR-BR-076 | A return quantity cannot exceed received quantity less prior returns for the same order line. | Returns | Approval | PUR-E-020 |
| PUR-BR-077 | A return requires a reason and an approval by an actor other than the requester. | Returns | Approval | PUR-E-004 |
| PUR-BR-078 | A confirmed return reduces the match-eligible quantity and notifies Accounts Payable. | Returns | Confirmation | — |

#### Invoice matching rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-079 | A three-way match requires an order, an accepted receipt or service acceptance, and supplier invoice lines. | Matches | Preparation | PUR-E-021 |
| PUR-BR-080 | Price variance equals the difference between invoice and order unit price multiplied by the matched quantity. | Matches | Preparation | — |
| PUR-BR-081 | Tax variance is measured against the tax snapshot on the order line. | Matches | Preparation | PUR-E-027 |
| PUR-BR-082 | An exception requires an authorised resolution before release. | Matches | Resolution | PUR-E-021 |
| PUR-BR-083 | Resolution types are accept variance, adjust order, or reject invoice; each requires a reason. | Matches | Resolution | — |
| PUR-BR-084 | A match cannot be released while an unresolved exception exists. | Matches | Release | PUR-E-021 |
| PUR-BR-085 | Only a matched or resolved record may be released to Accounts Payable. | Matches | Release | PUR-E-021 |
| PUR-BR-086 | Release is idempotent by match reference; a replay returns the original result. | Matches | Release | — |

#### Scorecard, budget, tax, and audit rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| PUR-BR-087 | Performance inputs are captured only from source documents and confirmed events. | Scorecards | Capture | — |
| PUR-BR-088 | A subjective adjustment to a performance input requires a reason and an approver. | Scorecards | Capture | — |
| PUR-BR-089 | Scorecard criteria weights must total 100.00. | Scorecards | Calculation | PUR-E-025 |
| PUR-BR-090 | A period with no activity uses the configured no-activity policy and states its basis. | Scorecards | Calculation | — |
| PUR-BR-091 | A published scorecard is immutable and is superseded only by a new period or version. | Scorecards | Publication | — |
| PUR-BR-092 | A `BLOCK_RFQ` or `BLOCK_ORDER` action prevents a new invitation or order for the supplier. | Sourcing | Invitation and order | PUR-E-023 |
| PUR-BR-093 | An override of a block requires an approved exception and records the exception reference. | Sourcing | Invitation and order | PUR-E-023 |
| PUR-BR-094 | Budget availability is checked before every approval that creates or increases a commitment. | Budget | Submit and approval | PUR-E-005 |
| PUR-BR-095 | A closed budget period cannot receive a new commitment. | Budget | Commitment | PUR-E-006 |
| PUR-BR-096 | A budget override requires the configured authority and must not exceed the override limit. | Budget | Approval | PUR-E-003 |
| PUR-BR-097 | A commitment amount equals the open value of the document it secures. | Budget | Commitment | — |
| PUR-BR-098 | A change order adjusts the existing commitment by its value delta. | Budget | Change application | — |
| PUR-BR-099 | A release cannot exceed the open amount of the commitment and cannot create a negative balance. | Budget | Release | — |
| PUR-BR-100 | A release in a closed period is routed to the next open period with Finance Controller approval. | Budget | Release | PUR-E-006 |
| PUR-BR-101 | Tax determination is requested when a line is created or a tax-relevant attribute changes before issue. | Tax | Line save and issue | PUR-E-027 |
| PUR-BR-102 | The tax code, rate, recoverability, and jurisdiction are snapshotted at order issue and are not overwritten by later rate changes. | Tax | Issue | — |
| PUR-BR-103 | A missing or ineffective tax code blocks order submission. | Tax | Submit | PUR-E-027 |
| PUR-BR-104 | Import evidence is required for every import order above the configured threshold. | Import | Issue and handoff | PUR-E-028 |
| PUR-BR-105 | An incomplete import evidence pack blocks the customs handoff for the affected line. | Import | Handoff | PUR-E-028 |
| PUR-BR-106 | Incompatible capability pairs are requester/approver, buyer/approver, receipt confirmer/match releaser, and scorecard definer/publisher. | Segregation of duties | Assignment and action | PUR-E-004 |
| PUR-BR-107 | A segregation-of-duties conflict is rejected and logged for audit. | Segregation of duties | Assignment | PUR-E-004 |
| PUR-BR-108 | Procurement audit entries are immutable and record actor, time, document version, before and after values, reason, and evidence hash. | Audit | Every material action | — |
| PUR-BR-109 | Approval, match release, and scorecard publication evidence cannot be deleted. | Audit | Deletion | PUR-E-026 |
| PUR-BR-110 | Procurement documents and evidence are retained for the configured retention period. | Retention | Disposal review | PUR-E-026 |
| PUR-BR-111 | A legal hold prevents disposal until it is released by Legal Counsel. | Retention | Disposal | PUR-E-026 |
| PUR-BR-112 | Every report total reconciles to its source documents and every row drills to a document. | Reporting | Report run | — |

### 4.2 Calculation Rules

All calculations use exact decimal arithmetic. Intermediate values keep at least six decimal places,
and final monetary values are rounded half-up to the currency's ISO 4217 minor units unless a rule
states otherwise. Quantities keep up to six decimal places. A rate is always quoted as **1 unit of
`from_currency` = rate units of `to_currency`** with its rate type and effective date.

#### PUR-CALC-001 — Requisition and order line value

- **Inputs:** quantity (decimal, > 0), unit price (money), discount percent (0–100), non-recoverable tax
  (money), currency scale.
- **Formula:** `line_net = ROUND_HALF_UP(quantity × unit_price × (1 − discount_percent / 100), currency_scale)`;
  `line_value = line_net + non_recoverable_tax`;
  `document_value = SUM(line_value)`.
- **Rounding:** each line is rounded to currency minor units before summation; the document total is the
  exact sum of rounded lines, with no second rounding.
- **Sign convention:** amounts are non-negative; a credit or return is recorded as a separate negative
  business document, not as a negative quantity on an order.
- **Worked example:** 120 units at 42.50 USD = 5,100.00; 15 units at 118.00 USD = 1,770.00; 3 units at
  2,400.00 USD = 7,200.00 plus 120.00 non-recoverable tax = 7,320.00. Document value = 5,100.00 +
  1,770.00 + 7,320.00 = 14,190.00 USD.
- **Edge cases:** a zero price is allowed only for a free-of-charge sample line with a reason; a discount
  of 100% produces a zero line value and requires approval; a missing currency scale defaults to two
  decimals; a quantity of zero is rejected.

#### PUR-CALC-002 — Functional value and approval band

- **Inputs:** document value (money), document currency, functional currency, exchange rate on the
  submission date, approval bands (money ranges in functional currency).
- **Formula:** `functional_value = ROUND_HALF_UP(document_value × rate, functional_currency_scale)`;
  select the first band whose lower bound ≤ functional value ≤ upper bound. The upper bound is inclusive;
  a value one minor unit above a boundary moves to the next band.
- **Rounding:** the functional value is rounded once to functional currency minor units before band
  selection. The document currency value is not rounded again.
- **Worked example:** 40,000.00 USD at 3.6725 AED/USD = 146,900.00 AED, which falls in the
  25,000.01–150,000.00 band and requires two approval levels. 48,000.00 EUR at 3.95 AED/EUR =
  189,600.00 AED, which falls in the 150,000.01–500,000.00 band and requires three levels.
- **Edge cases:** a value exactly at 150,000.00 AED stays in the two-level band; a missing rate blocks
  submission with PUR-E-010; a zero or negative rate is rejected.

#### PUR-CALC-003 — Evaluated quotation price

- **Inputs:** quoted line totals, freight, insurance, duty rate, non-recoverable tax, discounts, quoted
  quantity, and the customs value basis.
- **Formula:** `goods = SUM(quoted line totals)`;
  `customs_value = goods + freight + insurance` when the applicable customs basis is CIF, otherwise
  `customs_value = goods`;
  `duty = ROUND_HALF_UP(customs_value × duty_rate / 100, currency_scale)`;
  `evaluated_total = goods + freight + insurance + duty + non_recoverable_tax − discounts`;
  `evaluated_unit_price = ROUND_HALF_UP(evaluated_total / quoted_quantity, 4)`.
- **Rounding:** components are rounded to currency minor units before the total; the unit evaluated price
  is rounded to four decimal places for ranking only and is never posted.
- **Worked example (CIF basis):** Supplier A quotes 500 units at 100.00 USD, freight 1,200.00, insurance
  300.00, duty 5%, non-recoverable tax 1,000.00, and a 1,000.00 discount. Goods = 50,000.00; CIF =
  51,500.00; duty = 2,575.00; evaluated total = 54,075.00; unit evaluated price = 108.1500. Supplier B
  quotes 500 units at 98.00 with freight 2,000.00 and insurance 300.00: goods = 49,000.00; CIF =
  51,300.00; duty = 2,565.00; evaluated total = 53,865.00; unit price = 107.7300. Supplier C quotes
  500 units at 104.00 with freight 1,000.00, insurance 200.00, duty 5%, and non-recoverable tax 500.00:
  evaluated total = 56,360.00; unit price = 112.7200.
- **Edge cases:** a quotation that does not state a duty basis uses the buyer's recorded assumption and
  is marked provisional; a zero-quantity quotation is non-responsive; a negative freight or discount is
  rejected.

#### PUR-CALC-004 — Comparative quotation score

- **Inputs:** evaluated unit prices, lead times in days, quality scores (0–100), commercial scores
  (0–100), and criterion weights totalling 100.00.
- **Formula:** `price_score = ROUND_HALF_UP(lowest_evaluated_price / quotation_evaluated_price × 100, 2)`;
  `lead_score = ROUND_HALF_UP(shortest_lead_time / quotation_lead_time × 100, 2)`, capped at 100.00;
  `weighted_total = ROUND_HALF_UP(SUM(criterion_score × weight / 100), 2)`.
- **Rounding:** each criterion score is rounded to two decimals; the weighted total is rounded once at the
  end to two decimals. Ranking uses the rounded weighted total; a tie is broken by the lower evaluated
  price, then by the earlier delivery date.
- **Worked example:** A has evaluated 108.15, 21 days, quality 88, commercial 80; B has 107.73, 24 days,
  quality 92, commercial 90; C has 112.72, 28 days, quality 75, commercial 70. Price scores: A 99.61,
  B 100.00, C 95.57. Lead scores: A 100.00, B 87.50, C 75.00. With weights 50/25/15/10, A = 49.805 +
  25.000 + 13.200 + 8.000 = 96.01; B = 50.000 + 21.875 + 13.800 + 9.000 = 94.68; C = 47.785 + 18.750 +
  11.250 + 7.000 = 84.79. A ranks first, B second, C third.
- **Edge cases:** a lead time of zero is invalid; a missing quality score uses a configured neutral value
  and is flagged; a quotation that is non-responsive is excluded before scoring.

#### PUR-CALC-005 — Receipt tolerance bounds

- **Inputs:** ordered quantity, received-to-date quantity, over-receipt percent, under-receipt percent.
- **Formula:** `max_receipt = ordered_quantity × (1 + over_receipt_percent / 100)`;
  `min_expected = ordered_quantity × (1 − under_receipt_percent / 100)`;
  accept when `received_to_date ≤ max_receipt`; flag a shortfall when `received_to_date < ordered_quantity`;
  escalate when `received_to_date < min_expected`.
- **Rounding:** bounds keep six decimal places; a receipt quantity is compared exactly and is never
  rounded up to the bound.
- **Worked example:** ordered 1,000 units, over-receipt 2%, under-receipt 5%. `max_receipt` = 1,020.000000;
  `min_expected` = 950.000000. A receipt of 980 units is accepted with a 20-unit shortfall flag. A receipt
  of 1,025 units exceeds the maximum by 5 units and requires approval or rejection. A receipt of 940 units
  is 60 units short, below `min_expected`, and requires a follow-up or short-close decision.
- **Edge cases:** a zero over-receipt tolerance means no over-receipt is allowed; a receipt exactly at the
  bound is accepted; an over-receipt approval is recorded against the receipt and does not change the
  order quantity.

#### PUR-CALC-006 — Three-way match variance

- **Inputs:** order unit price and quantity, accepted quantity, invoice unit price and quantity, order tax
  snapshot and invoice tax, price tolerance percent and absolute, quantity tolerance percent and
  absolute.
- **Formula:** `price_variance = ROUND_HALF_UP(SUM((invoice_unit_price − order_unit_price) × matched_quantity), currency_scale)`;
  `quantity_variance = SUM(invoice_quantity − accepted_quantity)`;
  `tax_variance = ROUND_HALF_UP(invoice_tax − expected_tax_on_matched_quantity, currency_scale)`;
  `price_tolerance = MAX(absolute_price_tolerance, ROUND_HALF_UP(matched_order_value × price_tolerance_percent / 100, currency_scale))`;
  `quantity_tolerance = MAX(absolute_quantity_tolerance, ROUND_HALF_UP(matched_quantity × quantity_tolerance_percent / 100, 6))`.
  A variance passes when its absolute value is less than or equal to its tolerance.
- **Rounding:** each variance is rounded to currency minor units; the tolerance is rounded once to
  currency minor units; quantities are compared exactly to six decimal places.
- **Worked example:** order 100 units at 12.50 USD, received 98, invoice 98 units at 12.80 USD, both
  zero-rated. Matched order value = 1,225.00. Price variance = (12.80 − 12.50) × 98 = 29.40.
  Price tolerance = MAX(25.00, 2% × 1,225.00 = 24.50) = 25.00. 29.40 > 25.00, so the match is an
  exception. At an invoice price of 12.70, the variance is 19.60, which is within tolerance, so the match
  is matched.
- **Edge cases:** a zero matched value uses the absolute tolerance only; a credit line is matched as a
  negative business document and not as a negative quantity; a missing tax snapshot blocks the match with
  PUR-E-027.

#### PUR-CALC-007 — Budget availability

- **Inputs:** budget amount, actual amount, open commitments, requested amount, control mode.
- **Formula:** `available = budget_amount − actual_amount − open_commitments`;
  `shortfall = MAX(requested_amount − available, 0)`.
  Under `WARN`, the document proceeds with a warning; under `BLOCK`, it proceeds only with an approved
  override; under `OFF`, the check is recorded but does not block.
- **Rounding:** all amounts are in functional currency minor units; the available amount is not rounded
  after subtraction.
- **Worked example:** budget 500,000.00 AED, actual 120,000.00 AED, open commitments 210,000.00 AED, so
  available = 170,000.00 AED. A requisition of 180,000.00 AED has a shortfall of 10,000.00 AED and is
  blocked under `BLOCK` control unless an override within the configured limit is approved.
- **Edge cases:** a negative available amount is shown as zero available with an over-commitment flag; a
  closed period returns no availability and blocks with PUR-E-006; a budget account with no budget line
  is treated as zero budget.

#### PUR-CALC-008 — Commitment consumption and release

- **Inputs:** committed amount, consumed amount, released amount, matched invoice value, document status.
- **Formula:** `open_amount = committed_amount − consumed_amount − released_amount`;
  on match release, `consumed_amount += MIN(matched_value, open_amount)`;
  on cancellation or short close, `released_amount += open_amount`;
  a matched value above the commitment is recorded as an over-commitment variance and requires a separate
  budget check.
- **Rounding:** commitment amounts are in functional currency minor units and are not re-rounded on each
  movement.
- **Worked example:** an order commits 1,250.00 USD. A matched invoice of 1,225.00 USD consumes 1,225.00
  and leaves 25.00 open; a short close releases 25.00. If the matched invoice is 1,254.40, consumption is
  capped at 1,250.00, the open amount becomes zero, and the 4.40 difference is an over-commitment
  variance requiring a budget check.
- **Edge cases:** a release cannot exceed the open amount; a replayed release with the same reference is
  ignored; a commitment in a closed period is routed to the next open period.

#### PUR-CALC-009 — Supplier scorecard

- **Inputs:** period performance values, criterion weights totalling 100.00, period weights, prior period
  scores, standing bands.
- **Formula:** `criterion_score = ROUND_HALF_UP(performance_value × 100 / target_value, 2)`, capped at
  100.00 where the criterion defines a maximum;
  `period_score = ROUND_HALF_UP(SUM(criterion_score × criterion_weight / 100), 2)`;
  `weighted_score = ROUND_HALF_UP(SUM(period_score × period_weight / 100), 2)`.
- **Rounding:** criterion and period scores are rounded to two decimals; the weighted score is rounded
  once to two decimals. Standing is assigned from the rounded weighted score.
- **Worked example:** on-time 92%, quality 97%, price index 96, responsiveness 80%, with weights 40/35/15/10:
  period score = 36.80 + 33.95 + 14.40 + 8.00 = 93.15. With period weights 60/30/10 and prior scores
  88.00 and 85.00: weighted score = 55.89 + 26.40 + 8.50 = 90.79, which is `PREFERRED` under a
  85.00–100.00 band.
- **Edge cases:** a period with no receipts and no quotations uses the configured neutral policy; a
  divided-by-zero criterion returns the neutral value rather than zero; weights that do not total 100.00
  are rejected with PUR-E-025.

### 4.3 Validation Rules

| Validation | Applies to | Timing | Error |
|---|---|---|---|
| Required header fields are present: legal entity, supplier or requester, category, currency, date, and delivery destination. | All documents | Save and submit | PUR-E-001 |
| Document date is not later than the submission date and the required-by date is not earlier than the document date. | Requisitions and orders | Save | PUR-E-001 |
| Quantity is greater than zero and unit price is zero or positive. | Lines | Save | PUR-E-001 |
| Currency is a valid ISO 4217 code and matches the currency of all money fields on the line. | All documents | Save | PUR-E-010 |
| Unit of measure on a quotation line matches the RFQ line, or a documented conversion is recorded. | Quotations | Evaluation | PUR-E-011 |
| Supplier has an active qualification for the category or a recorded waiver. | RFQ and order | Issue and approval | PUR-E-009 |
| Tax code exists and is effective on the order date. | Order lines | Submit | PUR-E-027 |
| Budget account exists and its period is open. | Requisition and order | Submit | PUR-E-006 |
| Quotation receipt time is not later than the RFQ deadline for ranking. | Quotations | Receipt | PUR-E-008 |
| Agreement is active and the release date is within its validity. | Release orders | Submit | PUR-E-014 |
| Receipt quantity is within the over-receipt bound. | Receipts | Confirmation | PUR-E-018 |
| Return quantity does not exceed received less prior returns. | Returns | Approval | PUR-E-020 |
| Match variances are within tolerance or an approved resolution exists. | Matches | Release | PUR-E-021 |
| Comparison and scorecard weights total 100.00. | Comparisons and scorecards | Review and calculation | PUR-E-025 |
| Import evidence pack is complete above the configured threshold. | Import orders | Issue and handoff | PUR-E-028 |
| A document under legal hold is not eligible for disposal. | Retention | Disposal | PUR-E-026 |
| Direct order has a justification and the required approval. | Direct orders | Approval | PUR-E-029 |

### 4.4 Error Catalog

| ID | Condition | Business message | Recovery |
|---|---|---|---|
| PUR-E-001 | Required line or header data is missing or invalid. | "The requisition or order line is incomplete; a description, positive quantity, unit of measure, price, and date are required." | Complete the line or remove it. |
| PUR-E-002 | Requisition is not approved, or its quantity is already sourced or ordered. | "This requisition quantity is not available for sourcing." | Select an approved, unsourced quantity or reduce the request. |
| PUR-E-003 | The actor's approval authority is below the required band or delta. | "Your approval limit does not cover this value; a higher authority is required." | Route to the correct approver or split the document within policy. |
| PUR-E-004 | The actor is the requester, creator, or otherwise segregated from the action. | "You cannot approve or release a document you created or confirmed." | Assign the action to an independent actor. |
| PUR-E-005 | Available budget is less than the requested commitment. | "Budget is insufficient for this commitment; the shortfall is shown." | Reduce the amount, choose another budget account, or obtain an approved override. |
| PUR-E-006 | The budget or accounting period is closed. | "The budget period is closed and cannot accept a new commitment or release." | Use the next open period or request a period adjustment from Finance. |
| PUR-E-007 | The minimum number of qualified respondents or competition is not met. | "Competition is below the configured minimum for this category." | Invite more qualified suppliers or record an approved waiver or sole-source justification. |
| PUR-E-008 | A quotation was received after the RFQ deadline. | "This quotation was received after the deadline and is recorded as late." | Keep it as evidence; it cannot be ranked unless the deadline is formally extended. |
| PUR-E-009 | The supplier is not qualified for the category, is suspended, or is disqualified. | "This supplier is not approved for procurement in this category." | Select a qualified supplier or complete qualification or an approved waiver. |
| PUR-E-010 | Currency or exchange rate is missing or invalid. | "No effective exchange rate is available for this currency and date." | Record an approved manual rate or correct the currency. |
| PUR-E-011 | Quotation lines are not comparable to the RFQ lines. | "The quotation cannot be compared because its item, unit of measure, or specification differs." | Request a compliant quotation or record a documented conversion. |
| PUR-E-012 | The award date is after the quotation validity date. | "The quotation has expired and cannot be awarded without renewal." | Obtain a renewed validity or re-source the requirement. |
| PUR-E-013 | The release would exceed the agreement limit. | "This release exceeds the remaining agreement limit." | Reduce the release, extend the agreement, or place a separate order. |
| PUR-E-014 | The agreement is expired, suspended, or not active on the release date. | "This agreement is not available for a release on the requested date." | Use an active agreement or obtain a new approval. |
| PUR-E-015 | The order is not approved or is not in a state that permits issue. | "The order must be approved before it can be issued." | Complete approval or correct the order state. |
| PUR-E-016 | A change would reduce the ordered quantity below the received quantity. | "The quantity cannot fall below what has already been received." | Return the excess or keep the quantity at or above the received quantity. |
| PUR-E-017 | Cancellation is blocked by an unreversed receipt. | "This order has received goods and cannot be cancelled; return the goods or close it short." | Process a return or an approved short close. |
| PUR-E-018 | The receipt exceeds the over-receipt tolerance. | "The receipt exceeds the permitted over-receipt quantity." | Reduce the receipt or obtain an approved over-receipt. |
| PUR-E-019 | The order is closed or cancelled and cannot receive. | "This order is no longer open for receipt." | Create a new order or reopen under the approved policy. |
| PUR-E-020 | The return exceeds the returnable quantity. | "The return quantity exceeds what was received and not already returned." | Reduce the return quantity. |
| PUR-E-021 | A match variance is outside tolerance and unresolved. | "The invoice does not match the order and receipt within tolerance." | Resolve the exception, adjust the order, or reject the invoice. |
| PUR-E-022 | The invoice references a cancelled or closed order. | "The order is not open for invoice matching." | Correct the order reference or process the invoice outside the match. |
| PUR-E-023 | The supplier is blocked by a published scorecard standing. | "This supplier is blocked for new procurement; an approved exception is required." | Use another supplier or record an approved exception. |
| PUR-E-024 | A duplicate or disallowed quotation revision was submitted. | "This quotation revision cannot be recorded; the quotation is already awarded or the revision already exists." | Correct the revision or start a new sourcing event. |
| PUR-E-025 | Comparison or scorecard weights do not total 100.00. | "The evaluation weights must total 100.00." | Correct the weights before review. |
| PUR-E-026 | The record is under legal hold or within its retention period. | "This record cannot be disposed of while it is retained or on legal hold." | Keep the record or obtain a release of the hold. |
| PUR-E-027 | Tax code is missing, ineffective, or the tax snapshot is unavailable. | "A valid tax code is required before this line can be ordered or matched." | Request a tax determination or record an approved manual code. |
| PUR-E-028 | Import evidence is incomplete. | "The import evidence pack is incomplete; tariff, origin, or customs value is missing." | Complete the evidence with the Trade Compliance Officer. |
| PUR-E-029 | A direct order lacks a justification or required approval. | "A direct order above the threshold requires a recorded justification and approval." | Record the justification and route it for approval. |
| PUR-E-030 | A concurrent change conflicts with the current document version. | "The document was changed by another action; reload the current version before applying this change." | Reload the current version and reapply the change. |

## 5. Algorithms

Algorithms are written in neutral pseudocode and use the exact-decimal and rate conventions restated in
§4.2. Each algorithm states its inputs, outputs, preconditions, postconditions, steps, errors, and a worked
example.

### 5.1 PUR-ALG-001 — Approve a requisition

```text
ALGORITHM PUR-ALG-001 — Approve a requisition

INPUT:
  requisition: PurchaseRequisition          // status PendingApproval
  actor: Actor                              // approver identity and recorded limit
  policy: ApprovalPolicy                    // bands, required levels, override rules
  budget: BudgetSnapshot                    // available amount for the budget account
OUTPUT:
  status: enum(Approved | PendingApproval)
  commitment_id: uuid                       // present only when Approved

PRECONDITIONS:
  - requisition.status = PendingApproval
  - actor holds the role required by the current approval level
  - requisition.version is the version the actor is approving

POSTCONDITIONS:
  - an ApprovalRecord exists for the actor, version, and level
  - status = Approved only when every required level has approved
  - an Approved requisition has a committed budget reservation or a recorded override

STEPS:
  1. IF requisition.status <> PendingApproval THEN RAISE PUR-E-002
  2. IF actor.actor_id = requisition.requester_id THEN RAISE PUR-E-004
  3. LET functional_value := CALC-002(requisition.estimated_value, rate_on_submission_date)
  4. LET band := FIND policy.band WHERE band.lower <= functional_value <= band.upper
  5. IF actor.limit < functional_value THEN RAISE PUR-E-003
  6. LET approved_levels := COUNT(ApprovalRecord WHERE document = requisition
        AND version = requisition.version AND decision = APPROVED)
  7. IF approved_levels + 1 < band.required_levels THEN
       RECORD ApprovalRecord{actor, level = approved_levels + 1, decision = APPROVED}
       RETURN PendingApproval, NULL
  8. IF budget.shortfall > 0 THEN
       IF policy.control_mode = BLOCK AND NOT EXISTS approved_override THEN RAISE PUR-E-005
       IF policy.control_mode = WARN THEN RECORD budget warning
  9. LET commitment_id := PUR-ALG-006(requisition, budget, requisition.estimated_value)
 10. RECORD ApprovalRecord{actor, level = band.required_levels, decision = APPROVED}
 11. SET requisition.status := Approved
 12. PUBLISH evt.pur.requisition.approved
 13. RETURN Approved, commitment_id

ERRORS:
  - PUR-E-002 if the requisition is not pending approval
  - PUR-E-003 if the actor's authority is below the band
  - PUR-E-004 if the actor is the requester
  - PUR-E-005 if blocking budget control finds a shortfall without an override

EXAMPLE:
  Requisition of 146,900.00 AED, two-level band, available budget 170,000.00 AED.
  Department Manager approves first: one of two levels is complete, status remains PendingApproval.
  Procurement Manager approves second: the reservation of 146,900.00 AED is committed, the status is
  Approved, and evt.pur.requisition.approved is published once.
```

### 5.2 PUR-ALG-002 — Rank responsive quotations

```text
ALGORITHM PUR-ALG-002 — Rank responsive quotations

INPUT:
  quotations: list<SupplierQuotation>       // all quotations for the RFQ
  weights: object                            // price, lead, quality, commercial; total 100
  scorecards: map<supplier_id, decimal>      // quality score 0..100
  rates: map<currency, rate>                 // to evaluation currency
OUTPUT:
  ranking: list<RankedQuotation>             // ordered best first
  excluded: list<ExcludedQuotation>          // reason per quotation

PRECONDITIONS:
  - weights total 100.00
  - evaluation currency is the legal entity's functional currency
  - every quotation belongs to the same RFQ

POSTCONDITIONS:
  - every included quotation is RESPONSIVE and received on or before the deadline
  - ranking is ordered by weighted_total descending, then evaluated price ascending
  - no quotation appears in both ranking and excluded

STEPS:
  1. LET included := empty list
  2. FOR EACH q IN quotations:
       IF q.status IN (Withdrawn, Expired, Rejected) THEN APPEND q TO excluded; CONTINUE
       IF q.received_at > rfq.response_deadline THEN APPEND q TO excluded WITH late; CONTINUE
       IF q.responsiveness <> RESPONSIVE THEN APPEND q TO excluded WITH non_responsive; CONTINUE
       IF any line unit_of_measure <> rfq line unit_of_measure THEN
          APPEND q TO excluded WITH not_comparable; CONTINUE
       APPEND q TO included
  3. IF COUNT(included) < policy.minimum_responses AND NOT rfq.sole_source THEN RAISE PUR-E-007
  4. FOR EACH q IN included:
       LET q.evaluated_total := CALC-003(q.lines, q.freight, q.insurance, duty_basis)
       LET q.evaluated_unit_price := ROUND_HALF_UP(q.evaluated_total / q.quoted_quantity, 4)
       LET q.quality_score := scorecards[q.supplier_id] OR policy.neutral_quality
       LET q.commercial_score := score_payment_terms_and_validity(q)
  5. LET lowest_price := MIN(included.evaluated_unit_price)
  6. LET shortest_lead := MIN(included.lead_time_days)
  7. FOR EACH q IN included:
       LET q.price_score := ROUND_HALF_UP(lowest_price / q.evaluated_unit_price * 100, 2)
       LET q.lead_score := MIN(100.00, ROUND_HALF_UP(shortest_lead / q.lead_time_days * 100, 2))
       LET q.weighted_total := ROUND_HALF_UP(
            q.price_score * weights.price / 100
          + q.lead_score * weights.lead / 100
          + q.quality_score * weights.quality / 100
          + q.commercial_score * weights.commercial / 100, 2)
  8. ORDER included BY weighted_total DESC, evaluated_unit_price ASC, lead_time_days ASC
  9. RETURN included AS ranking, excluded

ERRORS:
  - PUR-E-007 if responsive quotations are below the configured minimum and no sole source is recorded
  - PUR-E-010 if a quotation currency has no effective rate
  - PUR-E-011 if a quotation line is not comparable to the RFQ line
  - PUR-E-025 if the weights do not total 100.00

EXAMPLE:
  A: 108.15 evaluated, 21 days, quality 88, commercial 80.
  B: 107.73 evaluated, 24 days, quality 92, commercial 90.
  C: 112.72 evaluated, 28 days, quality 75, commercial 70.
  Price scores 99.61 / 100.00 / 95.57; lead scores 100.00 / 87.50 / 75.00.
  Weighted totals: A 96.01, B 94.68, C 84.79. Ranking A, B, C.
```

### 5.3 PUR-ALG-003 — Apply a receipt confirmation

```text
ALGORITHM PUR-ALG-003 — Apply a receipt confirmation

INPUT:
  order: PurchaseOrder                       // issued, acknowledged, or partially received
  confirmation: ReceiptConfirmation          // accepted and rejected quantities per order line
  tolerances: object                         // over-receipt and under-receipt percent
OUTPUT:
  order_status: enum(PartiallyReceived | Received)
  line_results: list<LineReceiptResult>      // received, open, over, short

PRECONDITIONS:
  - order.status IN (Issued, Acknowledged, PartiallyReceived)
  - confirmation.quantity > 0 for every line
  - every confirmation line references an order line of this order

POSTCONDITIONS:
  - received_quantity increases by accepted + rejected quantity
  - open_quantity = MAX(ordered_quantity - received_quantity, 0)
  - no line is received above the over-receipt bound without an approved over-receipt

STEPS:
  1. IF order.status IN (Closed, Cancelled) THEN RAISE PUR-E-019
  2. FOR EACH c IN confirmation.lines:
       LET line := FIND order.line WHERE line_id = c.order_line_id
       IF line IS NULL THEN RAISE PUR-E-001
       LET max_receipt := CALC-005(line.ordered_quantity, tolerances.over_receipt_percent)
       LET new_received := line.received_quantity + c.accepted_quantity + c.rejected_quantity
       IF new_received > max_receipt AND NOT c.over_receipt_approved THEN RAISE PUR-E-018
       IF c.accepted_quantity + c.rejected_quantity <= 0 THEN RAISE PUR-E-001
       SET line.received_quantity := new_received
       SET line.open_quantity := MAX(line.ordered_quantity - new_received, 0)
       SET line.accepted_quantity := line.accepted_quantity + c.accepted_quantity
       SET line.rejected_quantity := line.rejected_quantity + c.rejected_quantity
       APPEND LineReceiptResult{line, new_received, line.open_quantity,
              over = MAX(new_received - line.ordered_quantity, 0),
              short = MAX(line.ordered_quantity - new_received, 0)} TO line_results
  3. IF EVERY line.open_quantity = 0 THEN SET order.status := Received
     ELSE SET order.status := PartiallyReceived
  4. PUBLISH evt.pur.receipt.confirmed
  5. RETURN order.status, line_results

ERRORS:
  - PUR-E-018 if a receipt exceeds the over-receipt bound without approval
  - PUR-E-019 if the order is closed or cancelled
  - PUR-E-001 if a confirmation line is invalid or unmatched

EXAMPLE:
  Ordered 1,000 units. First confirmation 400 → received 400, open 600, PartiallyReceived.
  Second confirmation 580 → received 980, open 20, PartiallyReceived.
  Third confirmation 30 → received 1,010, open 0, over 10, within the 1,020 bound; status Received.
```

### 5.4 PUR-ALG-004 — Prepare a three-way match record

```text
ALGORITHM PUR-ALG-004 — Prepare a three-way match record

INPUT:
  order: PurchaseOrder
  receipts: list<ReceiptConfirmation>        // accepted quantities and values
  invoice: InvoiceLineView                   // supplier invoice lines
  tolerances: object                         // price and quantity tolerances
OUTPUT:
  match: InvoiceMatchRecord                  // Matched or Exception
  variances: object                          // price, quantity, tax, total

PRECONDITIONS:
  - order.status NOT IN (Cancelled)
  - order has at least one accepted receipt or service acceptance
  - invoice currency equals order currency, or a rate is recorded for comparison

POSTCONDITIONS:
  - every invoice line is matched to an order line and accepted quantity
  - variance and tolerance are recorded for every matched line
  - the record is Matched only when every variance is within tolerance

STEPS:
  1. IF order.status = Cancelled THEN RAISE PUR-E-022
  2. IF no accepted receipt or service acceptance exists THEN RAISE PUR-E-021
  3. FOR EACH invoice_line IN invoice.lines:
       LET order_line := FIND order.line WHERE item AND line_reference MATCH
       IF order_line IS NULL THEN RAISE PUR-E-021
       LET accepted := accepted_quantity(order_line, receipts) - returned_quantity(order_line)
       IF accepted <= 0 THEN RAISE PUR-E-021
       LET matched_qty := MIN(invoice_line.quantity, accepted)
       LET matched_value := ROUND_HALF_UP(matched_qty * order_line.unit_price, currency_scale)
       LET price_variance := ROUND_HALF_UP(
            (invoice_line.unit_price - order_line.unit_price) * matched_qty, currency_scale)
       LET quantity_variance := invoice_line.quantity - accepted
       LET tax_variance := ROUND_HALF_UP(invoice_line.tax_amount
            - order_line.tax_snapshot * matched_qty, currency_scale)
       LET tolerance := CALC-006(matched_value, tolerances)
       IF ABS(price_variance) > tolerance.price
          OR ABS(quantity_variance) > tolerance.quantity
          OR ABS(tax_variance) > tolerance.tax THEN SET breached := TRUE
  4. LET total := SUM(price_variance) + SUM(tax_variance)
  5. IF breached THEN SET match.match_status := Exception
     ELSE SET match.match_status := Matched
  6. PUBLISH evt.pur.invoice_match.ready OR evt.pur.invoice_match.exception
  7. RETURN match, variances

ERRORS:
  - PUR-E-021 if no receipt, no accepted quantity, or an unmatched line exists
  - PUR-E-022 if the order is cancelled
  - PUR-E-027 if the tax snapshot is missing or ineffective

EXAMPLE:
  Order 100 units at 12.50 USD; received 98; invoice 98 at 12.80 USD; both zero-rated.
  Price variance = 29.40; tolerance = MAX(25.00, 2% × 1,225.00) = 25.00 → Exception.
  At 12.70 USD the variance is 19.60 → Matched.
```

### 5.5 PUR-ALG-005 — Apply a purchase order change

```text
ALGORITHM PUR-ALG-005 — Apply a purchase order change

INPUT:
  order: PurchaseOrder                       // Approved, Issued, Acknowledged, or PartiallyReceived
  change: PurchaseOrderChange                // proposed delta and reason
  threshold: money                           // reapproval threshold for a positive delta
  budget: BudgetSnapshot
OUTPUT:
  order_version: integer
  commitment_delta: money
  status: enum(Applied | PendingApproval | Rejected)

PRECONDITIONS:
  - order.status NOT IN (Closed, Cancelled)
  - change.to_version = order.version + 1
  - change.reason is present
POSTCONDITIONS:
  - applied change increases the order version by exactly one
  - no ordered quantity is below the received quantity
  - the commitment is adjusted by the applied value delta
  - a change requiring reapproval is not applied before approval

STEPS:
  1. IF order.status IN (Closed, Cancelled) THEN RAISE PUR-E-015
  2. IF change.from_version <> order.version THEN RAISE PUR-E-030
  3. IF change.new_ordered_quantity < order.received_quantity THEN RAISE PUR-E-016
  4. LET delta := CALC-001(change.new_lines) - CALC-001(order.lines)
  5. SET change.requires_reapproval :=
       ABS(delta) >= threshold
       OR change.change_type IN (SUPPLIER, TERMS)
       OR change.new_ordered_quantity > order.awarded_quantity
  6. IF change.requires_reapproval AND NOT change.approved THEN
       SET change.status := PendingApproval
       RETURN order.version, 0, PendingApproval
  7. IF delta > 0 THEN
       LET check := budget_check(budget, delta)
       IF check.shortfall > 0 AND NOT check.override_approved THEN RAISE PUR-E-005
  8. SET order.lines := change.new_lines
     SET order.version := change.to_version
     SET change.status := Applied
  9. IF delta <> 0 THEN SET commitment_delta := PUR-ALG-006(order, budget, delta, ADJUSTMENT)
 10. PUBLISH evt.pur.order.changed
 11. RETURN order.version, commitment_delta, Applied

ERRORS:
  - PUR-E-003 if reapproval is required and not obtained
  - PUR-E-005 if a positive delta has insufficient budget
  - PUR-E-015 if the order is closed or cancelled
  - PUR-E-016 if the new quantity is below the received quantity
  - PUR-E-030 if the change was prepared against an older version

EXAMPLE:
  Order 100 units at 12.50 USD, value 1,250.00. Change adds 20 units at 12.40 USD, delta 248.00,
  new value 1,498.00. The 5,000.00 reapproval threshold is not reached, so the change applies as
  version 2 and the commitment increases from 1,250.00 to 1,498.00.
```

### 5.6 PUR-ALG-006 — Commit or adjust budget

```text
ALGORITHM PUR-ALG-006 — Commit or adjust budget

INPUT:
  document: object                           // requisition, order, or change
  budget: BudgetSnapshot                     // budget account, period, available amount
  amount: money                              // functional currency
  mode: enum(NEW | ADJUSTMENT | RELEASE)
OUTPUT:
  commitment_id: uuid
  external_ref: string
  status: enum(Committed | Rejected | Released)

PRECONDITIONS:
  - amount >= 0 for NEW and ADJUSTMENT; amount > 0 for RELEASE
  - budget period is Open
  - the document has a budget account
POSTCONDITIONS:
  - one active commitment exists per document version
  - a replayed request with the same idempotency key returns the original reference
  - the available amount decreases by a new commitment and increases by a release

STEPS:
  1. IF budget.period_status <> Open THEN RAISE PUR-E-006
  2. LET key := document.type + ":" + document.id + ":" + document.version + ":" + mode
  3. IF EXISTS commitment WHERE idempotency_key = key THEN RETURN existing
  4. LET available := CALC-007(budget.budget_amount, budget.actual_amount,
        budget.open_commitments)
  5. IF mode IN (NEW, ADJUSTMENT) AND amount > available THEN
       IF budget.control_mode = BLOCK AND NOT budget.override_approved THEN RAISE PUR-E-005
       IF budget.override_amount > budget.override_limit THEN RAISE PUR-E-003
       RECORD override evidence
  6. IF mode = RELEASE THEN
       LET released := MIN(amount, commitment.open_amount)
       REQUEST budget release of released
       SET commitment.released_amount := commitment.released_amount + released
       SET commitment.status := RELEASED WHEN commitment.open_amount = 0
       RETURN commitment.id, release_ref, Released
  7. REQUEST budget reservation of amount with the budget owner
  8. IF budget owner rejects THEN RAISE PUR-E-005
  9. STORE commitment{committed_amount = amount, external_ref, idempotency_key}
 10. RETURN commitment.id, external_ref, Committed

ERRORS:
  - PUR-E-003 if an override exceeds the configured limit
  - PUR-E-005 if the budget owner rejects the reservation
  - PUR-E-006 if the budget period is closed

EXAMPLE:
  Budget 500,000.00 AED, actual 120,000.00 AED, open commitments 210,000.00 AED, available
  170,000.00 AED. A 180,000.00 AED requisition has a 10,000.00 AED shortfall; an override of
  10,000.00 AED within the configured limit is approved and the commitment is recorded once.
```

### 5.7 PUR-ALG-007 — Cancel or short-close an order

```text
ALGORITHM PUR-ALG-007 — Cancel or short-close an order

INPUT:
  order: PurchaseOrder
  action: enum(CANCEL | SHORT_CLOSE)
  reason: string
  actor: Actor
OUTPUT:
  status: enum(Cancelled | Closed)
  released_amount: money
  blocked_lines: list<OrderLine>

PRECONDITIONS:
  - order.status IN (Draft, PendingApproval, Approved, Issued, Acknowledged, PartiallyReceived, Received)
  - reason is present
  - the actor holds the required authority
POSTCONDITIONS:
  - a cancelled order has no unreversed receipt
  - a short close cancels only the undelivered quantity
  - the open commitment is released and the consumers are notified

STEPS:
  1. LET received_lines := order.lines WHERE received_quantity > returned_quantity
  2. IF action = CANCEL AND COUNT(received_lines) > 0 THEN RAISE PUR-E-017
  3. IF action = SHORT_CLOSE THEN
       FOR EACH line IN received_lines WHERE open_quantity > 0:
          SET line.cancelled_quantity := line.open_quantity
          SET line.open_quantity := 0
       SET status := Closed
     ELSE
       SET status := Cancelled
  4. LET releasable := commitment.open_amount
  5. LET released := PUR-ALG-006(order, budget, releasable, RELEASE)
  6. PUBLISH evt.pur.order.cancelled for CANCEL, or evt.pur.order.closed for SHORT_CLOSE
  7. NOTIFY INV and ACP with the final order version and released amount
  8. RETURN status, released, blocked_lines

ERRORS:
  - PUR-E-017 if a cancellation is attempted after an unreversed receipt
  - PUR-E-003 if the actor lacks cancellation or short-close authority
  - PUR-E-006 if the release falls in a closed budget period

EXAMPLE:
  Order value 1,250.00, received and invoiced 1,225.00, commitment open 25.00.
  A short close cancels the 20 undelivered units, releases 25.00, sets the order to Closed, and
  notifies Inventory and Accounts Payable of the final version.
```

### 5.8 PUR-ALG-008 — Calculate and publish a supplier scorecard

```text
ALGORITHM PUR-ALG-008 — Calculate and publish a supplier scorecard

INPUT:
  supplier_id: uuid
  period: DateRange
  performance: PerformanceFacts            // on-time, quality, price, responsiveness
  criteria: list<Criterion>                 // weight, formula, maximum
  period_weights: list<decimal>             // current, prior, older
  standing_bands: list<Band>
OUTPUT:
  scorecard: SupplierScorecard              // Calculated or Published
  standing: enum(PREFERRED | APPROVED | WATCH | BLOCKED)
  action: enum(NONE | WARN | BLOCK_RFQ | BLOCK_ORDER)

PRECONDITIONS:
  - SUM(criteria.weight) = 100.00
  - the period is complete
  - standing bands cover 0.00 to 100.00 without gaps
POSTCONDITIONS:
  - every criterion score is between 0.00 and 100.00
  - the period score is reproducible from the stored performance facts
  - publishing is immutable and supersedes the prior published scorecard for the period

STEPS:
  1. IF SUM(criteria.weight) <> 100.00 THEN RAISE PUR-E-025
  2. IF performance has no receipts and no quotations THEN
       APPLY configured no-activity policy
       SET basis := NO_ACTIVITY
  3. FOR EACH criterion IN criteria:
       LET value := criterion.formula(performance)
       SET criterion.score := MIN(100.00, MAX(0.00, ROUND_HALF_UP(value, 2)))
  4. LET period_score := ROUND_HALF_UP(SUM(criterion.score * criterion.weight / 100), 2)
  5. LET weighted_score := ROUND_HALF_UP(SUM(period_score[i] * period_weights[i] / 100), 2)
  6. LET band := FIND standing_bands WHERE band.min <= weighted_score <= band.max
  7. SET standing := band.standing; SET action := band.action
  8. STORE scorecard{period, criteria, period_score, weighted_score, standing, action}
  9. IF publish_requested THEN
       SET scorecard.status := Published
       SET scorecard.published_at := now
       PUBLISH evt.pur.scorecard.published
 10. RETURN scorecard, standing, action

ERRORS:
  - PUR-E-025 if criteria weights do not total 100.00
  - PUR-E-023 if a blocking action is applied and a sourcing attempt follows without an exception

EXAMPLE:
  On-time 92%, quality 97%, price index 96, responsiveness 80% with weights 40/35/15/10:
  period score = 36.80 + 33.95 + 14.40 + 8.00 = 93.15.
  Current 93.15, prior 88.00, older 85.00 with weights 60/30/10:
  weighted score = 55.89 + 26.40 + 8.50 = 90.79 → PREFERRED, action NONE.
```

## 6. End-to-End Processes

The processes below show how the requirements, rules, interfaces, and events combine into a complete
procure-to-pay cycle. Each process names its actors, trigger, steps, outcomes, and the controls that leave
evidence.

### 6.1 PUR-PROC-001 — Requisition to purchase order

**Purpose.** Convert an approved business need into a committed supplier order with a documented
approval, budget, and sourcing basis.

**Actors.** Requester, Department Manager, Buyer, Procurement Manager, Finance Controller, Budget Owner.

**Trigger.** A department identifies a need for goods or services.

**Steps.**

1. The Requester creates a requisition with category, required-by date, delivery destination, and one or
   more lines.
2. The module validates the lines, calculates the estimated value and functional value, and checks the
   budget account.
3. The module determines the approval band and routes the requisition to the required approvers.
4. Each approver records a decision; the final approval commits the budget reservation.
5. The Buyer decides the sourcing route: competitive RFQ, an existing blanket agreement, or a justified
   direct order.
6. For a competitive route, PUR-PROC-002 applies. For an agreement, PUR-PROC-003 applies. For a direct
   order, a justification and approval are recorded.
7. The module creates a purchase order in `Draft` from the approved requisition and the award or
   agreement.
8. The order is approved under its own band, the commitment is confirmed, and the order is issued to the
   supplier.
9. The supplier acknowledges, the delivery schedule is confirmed, and the receipt process begins under
   PUR-PROC-004.

**Outcomes.** An approved purchase order with a committed budget, an issued commitment to a qualified
supplier, and a complete evidence chain from need to order.

**Controls and evidence.** Requisition approval, budget commitment, supplier qualification, award or
direct-order justification, order approval, and issue record.

### 6.2 PUR-PROC-002 — Competitive RFQ and award

**Purpose.** Obtain comparable offers from qualified suppliers and award the requirement on a documented
value basis.

**Actors.** Buyer, Category Manager, Procurement Manager, Finance Controller, Supplier.

**Trigger.** An approved requisition requires competition, or a category review decides to re-tender.

**Steps.**

1. The Buyer consolidates approved requisition lines into an RFQ and invites at least the configured
   minimum number of qualified suppliers.
2. The RFQ is issued with a response deadline and, where configured, sealed responses.
3. Suppliers submit quotations; the module records receipt time, revision, currency, validity, lead time,
   freight, insurance, duty, and line prices.
4. Late or non-responsive quotations are recorded but excluded from ranking.
5. The module calculates evaluated price, normalizes price, lead time, quality, and commercial scores,
   and produces the bid comparison.
6. The Buyer records a recommendation; a recommendation that is not the lowest evaluated price requires a
   justification.
7. The Category Manager or higher authority approves the comparison and the award.
8. The module awards all or part of the quantity, creates draft purchase orders, and links each order to
   the award.
9. Unsuccessful suppliers are notified and their quotations are rejected with a reason.

**Outcomes.** A reproducible comparison, an approved award, draft orders at the awarded prices, and a
complete sourcing record.

**Controls and evidence.** Minimum competition, sealed bids, responsiveness checks, evaluated price
calculation, comparison approval, split-award justification, and sole-source approval.

### 6.3 PUR-PROC-003 — Blanket agreement call-off

**Purpose.** Use a negotiated framework for repeat purchases without re-tendering every requirement.

**Actors.** Category Manager, Buyer, Requester, Budget Owner.

**Trigger.** A requirement falls within an active blanket agreement.

**Steps.**

1. The Category Manager establishes and activates the agreement with its lines, prices, validity, and
   value or quantity limit.
2. The Buyer creates a release order against the agreement for the required quantity and delivery date.
3. The module validates the agreement validity, the line price, and the remaining limit, and warns when
   consumption passes the configured warning percentage.
4. The release order follows the normal order approval and budget commitment.
5. The order is issued, acknowledged, received, and matched under the standard processes.
6. Consumption is updated on approval and is visible on the agreement.
7. The module monitors expiry and exhaustion and blocks a new release when either is reached.

**Outcomes.** A compliant call-off at the agreed price, an updated agreement consumption, and a visible
remaining limit.

**Controls and evidence.** Agreement approval, validity check, limit check, price check, and consumption
history.

### 6.4 PUR-PROC-004 — Partial receipt and short close

**Purpose.** Record what actually arrived, keep the balance open, and close the order responsibly when the
supplier cannot deliver the remainder.

**Actors.** Buyer, Receiving Clerk, Procurement Manager, Budget Owner.

**Trigger.** Goods arrive in a quantity different from the ordered quantity, or delivery stops before the
full quantity.

**Steps.**

1. The Buyer or Receiving Clerk creates a receipt request for the expected quantity and warehouse.
2. Inventory confirms the accepted and rejected quantities; PUR records the confirmation.
3. The module compares the receipt to the ordered quantity and to the over-receipt and under-receipt
   tolerances.
4. A receipt within tolerance updates received and open quantities and leaves the order
   `PartiallyReceived`.
5. A receipt above the over-receipt tolerance requires approval or rejection.
6. The supplier confirms that the remaining quantity will not be delivered, or the buyer decides to stop
   the balance.
7. The Procurement Manager approves a short close with a reason, the remaining quantity is cancelled, and
   the unused commitment is released.
8. Inventory and Accounts Payable receive the final order version and the released quantity.

**Outcomes.** Accurate received quantities, a documented shortfall, a closed order, and a released
commitment.

**Controls and evidence.** Receipt confirmation, tolerance decision, short-close approval, and released
commitment reference.

### 6.5 PUR-PROC-005 — Three-way match and Accounts Payable handoff

**Purpose.** Give Accounts Payable the evidence to pay only for what was ordered and received.

**Actors.** Accounts Payable Specialist, Buyer, Procurement Manager, Finance Controller.

**Trigger.** A supplier invoice is presented for payment against a purchase order.

**Steps.**

1. Accounts Payable presents the invoice lines and reference to PUR.
2. PUR confirms the order is not cancelled, the receipt or service acceptance exists, and the accepted
   quantity is positive.
3. The module matches each invoice line to the order line and the accepted quantity, then calculates
   price, quantity, and tax variances against the configured tolerances.
4. If every variance is within tolerance, the match record is `Matched`.
5. If any variance is outside tolerance, the match record is `Exception` and the event
   `evt.pur.invoice_match.exception` is published.
6. The Procurement Manager, Finance Controller, or ACP Specialist resolves the exception by accepting the
   variance, adjusting the order, or rejecting the invoice.
7. PUR releases the matched or resolved record to Accounts Payable with the order terms, match evidence,
   and release reference.
8. Accounts Payable posts the supplier liability and pays; PUR posts no journal.
9. A duplicate release request with the same match reference returns the original result.

**Outcomes.** A matched or resolved invoice, a complete evidence pack, and a controlled ACP handoff.

**Controls and evidence.** Three-way comparison, tolerance calculation, exception approval, release
authority, and idempotent handoff.

### 6.6 PUR-PROC-006 — Purchase return and supplier credit

**Purpose.** Return rejected, damaged, wrong, or excess goods and reduce the matched quantity and supplier
balance.

**Actors.** Receiving Clerk, Buyer, Procurement Manager, Accounts Payable Specialist.

**Trigger.** Goods fail acceptance, are delivered in error, or are returned for a commercial reason.

**Steps.**

1. The Buyer records a purchase return with the order, receipt, quantity, reason, and value.
2. The module validates the quantity against received less prior returns and routes the return for
   approval.
3. The approved return is sent to Inventory as a stock return request.
4. Inventory confirms the goods left the location; PUR records the confirmed return.
5. The module reduces the match-eligible quantity and notifies Accounts Payable.
6. Accounts Payable records the supplier credit or debit note and links it to the return.
7. The return is credited and closed; the order line returned quantity is final.

**Outcomes.** Goods returned, stock and payable effects owned by Inventory and Accounts Payable, and a
reduced match-eligible quantity.

**Controls and evidence.** Return reason, approval, Inventory confirmation, supplier credit reference, and
updated match eligibility.

### 6.7 PUR-PROC-007 — Supplier scorecard cycle

**Purpose.** Turn delivery, quality, price, and responsiveness facts into a transparent supplier standing
and a sourcing consequence.

**Actors.** Buyer, Receiving Clerk, Procurement Manager, Category Manager, Supplier.

**Trigger.** Period end or a supplier review.

**Steps.**

1. The module collects performance inputs from orders, schedules, receipts, returns, quotations, and match
   exceptions.
2. The Procurement Manager confirms the period is complete and the criteria weights are current.
3. The module calculates the criterion scores, period score, weighted score, and standing.
4. The Category Manager reviews the result and any qualitative evidence.
5. The Procurement Manager publishes the scorecard; the standing action becomes effective.
6. The module applies the action to new RFQs and orders and, where configured, to the supplier
   qualification.
7. The supplier receives the performance summary and, for a watch or blocked standing, a corrective action
   request.
8. The next period starts with the prior scores retained for trend analysis.

**Outcomes.** A published scorecard, a visible standing, a sourcing consequence, and a corrective-action
record.

**Controls and evidence.** Source inputs, weights, calculation, review, publication, and action history.

### 6.8 PUR-PROC-008 — Change order and cancellation governance

**Purpose.** Change or stop a commitment without breaking received quantities, approval authority, or
budget integrity.

**Actors.** Buyer, Procurement Manager, Finance Controller, Supplier.

**Trigger.** A price, quantity, delivery, term, supplier, or cancellation change is required after issue.

**Steps.**

1. The Buyer records the proposed change with the change type, reason, new lines, and delta.
2. The module checks the order state, the current version, and the received quantity.
3. The module calculates the value delta and determines whether reapproval is required.
4. A change requiring approval is routed to the appropriate authority; a change within the threshold is
   applied directly.
5. On approval, the order version increases, the commitment is adjusted, and the consumers are notified.
6. If the order must stop, the Buyer requests cancellation; the module blocks cancellation when an
   unreversed receipt exists.
7. An order with receipts is short-closed instead, releasing only the undelivered commitment.
8. The supplier is notified, the final version is recorded, and the audit trail preserves the original and
   changed values.

**Outcomes.** A controlled change or termination, an adjusted commitment, and a preserved evidence chain.

**Controls and evidence.** Change reason, delta calculation, reapproval decision, cancellation guard,
short-close approval, and final version.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers are MDM (supplier and item master), INV (goods receipt and stock return),
ACP (supplier invoice and match handoff), and GNL (budget, period, and ledger); their contracts are
defined in §7.2 and §7.3. Optional peers are VAT (tax determination), GEC (import and customs evidence),
and MCR (exchange rates); their degraded modes are defined in §7.7. Every external entity has a local view
in §2.2, every interface has a local stub in this section, and every accounting-facing output is a
commitment request or match evidence, never a journal.

| Peer | Classification | Why it is needed | Contract |
|---|---|---|---|
| MDM | Required | Supplier identity, status, terms, item and unit-of-measure data | EXT-PUR-MDM-01, EXT-PUR-MDM-02 |
| INV | Required | Physical receipt, accepted and rejected quantities, stock return | EXT-PUR-INV-01 |
| ACP | Required | Supplier invoice lines and posting of the payable | EXT-PUR-ACP-01 |
| GNL | Required | Budget availability, commitment, release, period status | EXT-PUR-GNL-01 |
| VAT | Optional | Tax code and rate determination | EXT-PUR-VAT-01 |
| GEC | Optional | Tariff, customs value, duty estimate, declaration evidence | EXT-PUR-GEC-01 |
| MCR | Optional | Exchange rate for functional value and evaluated price | EXT-PUR-MCR-01 |

| Business data | Owner | PUR access |
|---|---|---|
| Supplier master, bank details, tax registration, supplier block | MDM | Read through a local view; keep an immutable document snapshot. |
| Item master, unit of measure, item type, tariff code | MDM | Read through a local view; keep a line description and unit-of-measure snapshot. |
| Stock quantity, stock value, warehouse, stock ledger | INV | Request a receipt or return; consume the confirmation. PUR never writes stock. |
| Supplier invoice, payable, payment, withholding | ACP | Supply match evidence; consume invoice status. PUR never writes a payable. |
| Journal, account balance, budget ledger, fiscal period | GNL | Request budget availability, commitment, and release; consume period and budget status. PUR never posts. |
| Tax rate, tax code, tax determination | VAT | Request a determination; keep the order-line snapshot. PUR never owns a rate. |
| Customs declaration, duty, excise, origin verification | GEC | Supply an evidence pack; consume declaration status. |
| Exchange rate, rate type, revaluation | MCR | Request a rate; record the rate, source, and date. PUR never revalues. |
| Requisition, RFQ, quotation, comparison, order, change, agreement, schedule, receipt request, return, match record, commitment, scorecard, approval | PUR | Own and retain as business evidence. |

**Dependency rule.** A Required peer has a local stub so PUR can be built and accepted before the peer
exists. An Optional peer has a defined degraded mode. No interface below requires the reader to open
another module's specification.

### 7.2 Required Inbound Interfaces

This subsection defines the required supplier interface and the optional item interface. Both are inbound:
PUR requests data and the peer responds. A required interface has a full local stub; the optional item
interface has a free-text fallback.

#### EXT-PUR-MDM-01 — Read supplier master and category eligibility (v1.0.0)

- **Direction:** Inbound request and response (PUR requests; MDM responds).
- **Dependency:** Required
- **Owner:** MDM (owns the supplier master and the supplier block).
- **Purpose:** Supply the identity, status, terms, category eligibility, and tax registration needed to
  invite a supplier, create an order, and prepare a match.
- **Trigger:** RFQ invitation, order creation, order issue, match preparation, scorecard publication.
- **Request:** `supplier_id`, `as_of_date`, `include_categories` (bool), `include_bank_reference` (bool).
- **Response:** `SupplierView` per §2.2 plus `blocked` (bool), `block_reason` (string), and
  `category_eligibility` (array of category codes with effective dates).
- **Success result:** The supplier view is returned with a version stamp and, where requested, the current
  category eligibility.
- **Business errors:** supplier not found; supplier inactive; supplier blocked; category not eligible;
  malformed supplier identifier. Each error returns a business reason and no partial view.
- **Idempotency:** The call is read-only and keyed by `supplier_id` and `as_of_date`; a replay returns the
  same view and version and creates no record.
- **Timing:** Before the document is saved or issued. If MDM is unavailable, the degraded mode in §7.7
  applies and the document is flagged as using a local supplier.
- **Standalone stub:** A local supplier register with supplier identifier, legal name, status, currency,
  payment terms, category eligibility, tax registration, and block flag. It returns the same response
  shape and supports active, inactive, and blocked states.
- **Conformance scenarios:**
  1. Active supplier with category eligibility → view returned; an RFQ invitation is accepted.
  2. Blocked supplier → view returned with `blocked = true`; a new order is rejected with PUR-E-023.
  3. Replay of the same request → identical view and version; no duplicate supplier record is created.
- **Data ownership:** PUR stores only the supplier snapshot on its documents and the qualification it
  owns. PUR does not change the supplier master, bank details, or block flag.

#### EXT-PUR-MDM-02 — Read item and unit-of-measure data (v1.0.0)

- **Direction:** Inbound request and response (PUR requests; MDM responds).
- **Dependency:** Optional
- **Owner:** MDM (owns the item master).
- **Purpose:** Supply item description, unit of measure, item type, stock flag, default tax category,
  tariff code, and country of origin for requisition and order lines.
- **Trigger:** Line creation or item selection.
- **Request:** `item_id` or `item_code`, `as_of_date`.
- **Response:** `ItemView` per §2.2, including `base_unit_of_measure` and `alternate_units`.
- **Success result:** The item view is returned with its unit-of-measure definition.
- **Business errors:** item not found; item inactive; unit of measure not defined; item not permitted for
  the legal entity.
- **Idempotency:** Read-only; repeated calls return the same item version and create no record.
- **Timing:** When a line is added. If the item service is unavailable, free-text entry is permitted with
  a local unit of measure and the line is flagged.
- **Standalone stub:** A local item list with code, description, unit of measure, item type, stock flag,
  tax category, tariff code, and origin. It also supports a free-text item with no master record.
- **Conformance scenarios:**
  1. Stock item with a defined unit of measure → item data is copied to the line; the line is valid.
  2. Service item → the line is classified `SERVICE` and requires acceptance rather than a stock receipt.
  3. Unknown item code in standalone mode → free-text line is accepted with a warning and a local
     unit-of-measure entry.
- **Data ownership:** PUR keeps a line description and unit-of-measure snapshot; it does not create or
  change item master data.

### 7.3 Provided Outbound Interfaces

These interfaces carry PUR's requests and evidence to the module that owns the accounting, stock, tax, or
customs decision. Each block states the request and response contract, the business errors, the
idempotency key, the timing, the standalone stub, and at least three conformance scenarios.

#### EXT-PUR-INV-01 — Request and confirm a goods receipt or return (v1.0.0)

- **Direction:** Outbound request and inbound confirmation (PUR requests; INV confirms).
- **Dependency:** Required
- **Owner:** INV (owns the stock ledger, warehouse receipt, and stock return).
- **Purpose:** Ask Inventory to receive an ordered quantity or return goods, and receive the accepted,
  rejected, and posted quantities that make the order line complete.
- **Trigger:** A receipt request is created, or a purchase return is approved.
- **Request:** `receipt_request_id`, `order_id`, `order_version`, `supplier_id`, `warehouse_id`,
  `expected_date`, lines with `order_line_id`, `requested_quantity`, `unit_of_measure`, and
  `idempotency_key`. A return request adds `return_id`, `return_reason`, and `return_quantity`.
- **Response:** `inventory_receipt_id`, `status` (`Posted`, `PartiallyPosted`, `Rejected`), per-line
  `accepted_quantity`, `rejected_quantity`, `posted_at`, and `reversal_reference`.
- **Success result:** Inventory confirms the receipt or return and returns the posted quantities and the
  inventory reference.
- **Business errors:** warehouse not receiving; item not stockable; quantity exceeds the permitted bound;
  duplicate request; order reference unknown; return quantity exceeds the posted receipt.
- **Idempotency:** `receipt_request_id` is unique per tenant and order; a replay returns the original
  inventory receipt and does not post a second stock movement. A duplicate confirmation is ignored and the
  original quantities are retained.
- **Timing:** Before PUR reports the line as received or returned. If Inventory rejects the request, the
  request remains `Requested` and the order remains open.
- **Standalone stub:** A local receipt journal that accepts the request, records accepted and rejected
  quantities, and returns a deterministic inventory reference. It enforces the same quantity and duplicate
  rules but does not maintain stock balances.
- **Conformance scenarios:**
  1. Full receipt of 500 units → confirmation returns 500 accepted, order line open quantity zero.
  2. Partial receipt of 200 units against 500 → confirmation returns 200 accepted, 300 open, and the
     order remains `PartiallyReceived`.
  3. Replay of the same `receipt_request_id` → the original inventory reference is returned; no second
     receipt is posted.
- **Data ownership:** INV owns stock quantity and stock value. PUR stores the receipt request, the
  confirmation reference, and the accepted, rejected, and returned quantities as evidence.

#### EXT-PUR-ACP-01 — Hand off a released invoice match (v1.0.0)

- **Direction:** Outbound request and inbound acknowledgement (PUR sends; ACP acknowledges).
- **Dependency:** Required
- **Owner:** ACP (owns the supplier invoice, payable, tax posting, and payment).
- **Purpose:** Give Accounts Payable the order terms, receipt evidence, variance result, and release
  decision needed to post and pay the supplier invoice.
- **Trigger:** A match record reaches `Released`.
- **Request:** `match_id`, `order_id`, `order_version`, `supplier_id`, `supplier_invoice_reference`,
  `invoice_date`, `invoice_currency`, invoice lines with quantity, unit price and tax, matched order lines,
  receipt references, price and quantity variances, tolerance result, resolution reference, payment terms,
  tax snapshot, and `idempotency_key`.
- **Response:** `invoice_link_id`, `acceptance_status` (`Accepted`, `Rejected`, `Duplicate`), accepted
  amount, and the reason for rejection.
- **Success result:** ACP accepts the handoff and links the invoice to the match evidence.
- **Business errors:** invoice already posted; duplicate invoice reference; currency mismatch; invoice
  period closed; match record not released; supplier does not match the order.
- **Idempotency:** The key is `match_id` plus `supplier_invoice_reference`. A replay returns the original
  `invoice_link_id` and does not create a second payable.
- **Timing:** After PUR release and before ACP posts the invoice. If ACP rejects the handoff, the match
  remains released with a `handoff_rejected` status and a reason; a corrected handoff uses a new
  `match_id` version.
- **Standalone stub:** A local match-acceptance log that validates the released status and the invoice
  reference, returns a deterministic link identifier, and rejects duplicates and cancelled orders.
- **Conformance scenarios:**
  1. Released matched record → accepted; an invoice link is returned and the payable can be posted by ACP.
  2. Released record for a cancelled order → rejected with a business reason; no payable is created.
  3. Replay of the same match and invoice reference → original link returned; no duplicate payable.
- **Data ownership:** ACP owns the invoice and the payable. PUR keeps the match evidence and the release
  record; it does not create the invoice or change the supplier balance.

#### EXT-PUR-GNL-01 — Check, commit, adjust, and release budget (v1.0.0)

- **Direction:** Outbound request and inbound response (PUR requests; GNL owns the budget ledger).
- **Dependency:** Required
- **Owner:** GNL (owns the budget ledger, fiscal period, and availability).
- **Purpose:** Obtain availability, reserve budget for an approved document, adjust it for a change, and
  release it on cancellation or closure.
- **Trigger:** Requisition submission, order submission, change application, cancellation, short close, or
  final match release.
- **Request:** `legal_entity_id`, `budget_account_id`, `fiscal_year`, `period_id`, `document_type`,
  `document_id`, `document_version`, `amount` in functional currency, `mode`
  (`CHECK`, `COMMIT`, `ADJUST`, `RELEASE`), and `idempotency_key`.
- **Response:** `available_amount`, `committed_amount`, `commitment_ref`, `status`
  (`Accepted`, `Rejected`, `Insufficient`, `PeriodClosed`), and `rejection_reason`.
- **Success result:** GNL accepts the reservation or release and returns the commitment reference and the
  updated available amount.
- **Business errors:** budget account not found; budget period closed; insufficient budget; duplicate
  commitment; currency mismatch; commitment already released.
- **Idempotency:** The key is `document_type` + `document_id` + `document_version` + `mode`. A replay
  returns the original commitment reference and does not double-count the reservation.
- **Timing:** Synchronously before approval or issue. If GNL is unavailable, the local commitment register
  in §7.7 is used and the document is flagged as locally controlled.
- **Standalone stub:** A local budget register with budget, actual, committed, and available amounts per
  account and period. It accepts `CHECK`, `COMMIT`, `ADJUST`, and `RELEASE`, enforces a closed-period
  flag, and returns deterministic references.
- **Conformance scenarios:**
  1. Available budget 170,000.00 and commitment 146,900.00 → accepted with a commitment reference.
  2. Closed period → rejected with a period-closed reason; no commitment is created.
  3. Replay of the same document version and mode → original reference returned; available amount is
     unchanged.
- **Data ownership:** GNL owns the budget ledger and availability. PUR stores the commitment reference,
  amount, and status as evidence and never writes the budget ledger.

#### EXT-PUR-VAT-01 — Determine tax for a procurement line (v1.0.0)

- **Direction:** Outbound request and inbound response (PUR requests; VAT determines).
- **Dependency:** Optional
- **Owner:** VAT (owns tax rates, tax codes, and determination rules).
- **Purpose:** Determine the tax code, rate, recoverability, and jurisdiction for a line and snapshot the
  result on the order.
- **Trigger:** Line creation, a tax-relevant change before issue, or match preparation.
- **Request:** `legal_entity_id`, `supplier_id`, `item_id` or `category_code`, `procurement_type`,
  `transaction_date`, `country_of_origin`, `destination_country`, `destination_region`, `amount`, and
  `currency`.
- **Response:** `tax_code`, `rate`, `recoverable` (bool), `jurisdiction_code`, `effective_from`,
  `effective_to`, and `determination_reference`.
- **Success result:** A valid determination is returned and snapshotted on the line.
- **Business errors:** no determination for the facts; tax code expired; unsupported jurisdiction;
  invalid category; rate not effective on the transaction date.
- **Idempotency:** The request is keyed by a hash of its business inputs and the determination date; a
  replay returns the same determination and creates no side effect.
- **Timing:** At line save and before order submission. If VAT is unavailable, the Tax Specialist records a
  manual tax code and rate, and the line is flagged as manually determined.
- **Standalone stub:** A local tax code table with code, rate, recoverability, jurisdiction, and effective
  dates, plus a manual determination path.
- **Conformance scenarios:**
  1. Standard domestic line → a 5% recoverable code is returned and stored on the line.
  2. Import line with a valid origin → the import tax code is returned with the jurisdiction.
  3. No effective code → rejected with a business reason; order submission is blocked with PUR-E-027.
- **Data ownership:** VAT owns the rate and the determination rule. PUR owns the snapshotted code and rate
  on its order line.

#### EXT-PUR-GEC-01 — Provide import and customs evidence (v1.0.0)

- **Direction:** Outbound request and inbound acknowledgement (PUR sends; GEC acknowledges).
- **Dependency:** Optional
- **Owner:** GEC (owns tariff, duty, customs declaration, and import evidence acceptance).
- **Purpose:** Provide the tariff classification, origin, customs value, freight, insurance, estimated
  duty, and document references needed for an import declaration.
- **Trigger:** Import order issue, evidence-pack assembly, or a customs declaration request.
- **Request:** `order_id`, `order_version`, `legal_entity_id`, `supplier_id`, `country_of_origin`,
  `destination_country`, lines with `tariff_code`, `goods_value`, `freight`, `insurance`,
  `customs_value`, `duty_rate`, `duty_estimate`, document references, and `idempotency_key`.
- **Response:** `evidence_pack_ref`, `completeness` (`Complete`, `Incomplete`), `missing_items`,
  `declaration_ref`, and `status`.
- **Success result:** GEC accepts the pack and returns a reference; the declaration can proceed.
- **Business errors:** tariff code unknown; restricted goods; origin not evidenced; customs value basis
  missing; valuation mismatch; duplicate pack.
- **Idempotency:** The key is `order_id` + `order_version` + `evidence_pack_ref`; a replay returns the
  original acceptance and does not create a second pack.
- **Timing:** Before the customs declaration is filed. An incomplete pack blocks the affected line from
  the customs handoff.
- **Standalone stub:** A local evidence register that validates required fields, computes a duty estimate
  from a local tariff table, marks completeness, and returns a deterministic pack reference.
- **Conformance scenarios:**
  1. Complete import pack above the threshold → accepted with a pack reference and complete status.
  2. Missing tariff classification → incomplete; PUR-E-028 is reported and no declaration reference is
     issued.
  3. Replay of the same order version → original pack reference returned; no duplicate pack.
- **Data ownership:** GEC owns the declaration, duty determination, and acceptance. PUR owns the order
  evidence and the submitted pack reference.

#### EXT-PUR-MCR-01 — Read an exchange rate (v1.0.0)

- **Direction:** Outbound request and inbound response (PUR requests; MCR responds).
- **Dependency:** Optional
- **Owner:** MCR (owns currencies, rate types, rates, and revaluation).
- **Purpose:** Convert a document value to the functional currency for approval and evaluation, and
  convert quotation values into a common evaluation currency.
- **Trigger:** Requisition submission, order submission, quotation comparison, or match preparation.
- **Request:** `from_currency`, `to_currency`, `rate_type`, `effective_date`, and `rate_source_preference`.
- **Response:** `rate`, `rate_type`, `effective_date`, `source`, and `inverse_rate`.
- **Success result:** A rate with at least 12 significant digits is returned, with its source and
  effective date.
- **Business errors:** rate not found; rate not effective on the date; unsupported currency; stale rate
  beyond the configured age.
- **Idempotency:** Read-only; repeated calls for the same currency pair, type, and date return the same
  rate version.
- **Timing:** Before the value is used for approval or comparison. If MCR is unavailable, a manual rate is
  entered and approved by the Finance Controller, and the source is recorded as manual.
- **Standalone stub:** A local rate table with currency pair, rate type, rate, and effective date,
  including a manual-entry path and a stale-rate flag.
- **Conformance scenarios:**
  1. Direct rate USD→AED 3.6725 → 40,000.00 USD converts to 146,900.00 AED.
  2. No effective rate → a business error is returned and submission is blocked with PUR-E-010.
  3. Replay for the same pair, type, and date → the same rate version is returned; no side effect.
- **Data ownership:** MCR owns rates and revaluation. PUR records the rate, source, and date used on its
  document.

### 7.4 Published Events

PUR publishes business facts in the past tense. The ordering key is the legal entity and the document
identifier; the idempotency key is the event name plus the document identifier and version. A consumer
that receives a duplicate event discards it; a consumer that receives an older version after a newer one
keeps the newer version and records the out-of-order arrival.

| Event | Trigger | Payload | Consumers | Ordering key |
|---|---|---|---|---|
| `evt.pur.requisition.submitted` | Requisition enters approval. | tenant, requisition, legal entity, requester, category, functional value, band | Approval, audit | legal entity + requisition |
| `evt.pur.requisition.approved` | Final requisition approval. | tenant, requisition, version, approvers, functional value, commitment | GNL view, audit | legal entity + requisition |
| `evt.pur.rfq.issued` | RFQ issued to suppliers. | tenant, RFQ, category, invited suppliers, deadline, sealed flag | Sourcing, audit | legal entity + RFQ |
| `evt.pur.quotation.received` | Quotation recorded. | tenant, quotation, RFQ, supplier, currency, validity, lead time, responsiveness | Sourcing, audit | legal entity + quotation |
| `evt.pur.quotation.awarded` | Award approved. | tenant, RFQ, quotation, supplier, awarded quantity, awarded value, order references | ACP view, audit | legal entity + RFQ |
| `evt.pur.order.approved` | Order approved. | tenant, order, version, supplier, net, gross, approvers, commitment | GNL view, audit | legal entity + order |
| `evt.pur.order.issued` | Order issued to supplier. | tenant, order, version, supplier, currency, net, gross, required date | INV, ACP, MDM, audit | legal entity + order |
| `evt.pur.order.changed` | Change applied to an order. | tenant, order, from version, to version, value delta, quantity delta, reason | INV, ACP, GNL, audit | legal entity + order |
| `evt.pur.order.cancelled` | Order cancelled before receipt. | tenant, order, version, reason, released commitment | INV, ACP, GNL, audit | legal entity + order |
| `evt.pur.order.closed` | Order closed or short-closed. | tenant, order, version, closed quantity, released commitment | INV, ACP, GNL, audit | legal entity + order |
| `evt.pur.receipt.requested` | Receipt request sent to INV. | tenant, receipt request, order, warehouse, lines, expected date | INV, audit | legal entity + receipt request |
| `evt.pur.receipt.confirmed` | INV confirmation recorded. | tenant, receipt request, order, accepted, rejected, open, inventory reference | ACP, scorecard, audit | legal entity + receipt request |
| `evt.pur.return.requested` | Return approved for dispatch. | tenant, return, order, receipt, quantity, value, reason | INV, ACP, scorecard, audit | legal entity + return |
| `evt.pur.invoice_match.ready` | Match prepared within tolerance. | tenant, match, order, supplier invoice reference, matched value, variances | ACP, audit | legal entity + match |
| `evt.pur.invoice_match.exception` | Match prepared outside tolerance. | tenant, match, order, supplier invoice reference, variances, breached tolerance | ACP, approval, audit | legal entity + match |
| `evt.pur.scorecard.published` | Scorecard published. | tenant, scorecard, supplier, period, score, standing, action | MDM, sourcing, audit | legal entity + supplier + period |
| `evt.pur.agreement.activated` | Agreement becomes active. | tenant, agreement, supplier, category, limit, validity | Sourcing, audit | legal entity + agreement |

```json
{
  "event": "evt.pur.order.issued",
  "version": "1.0.0",
  "tenant_id": "6f1c2a90-3d4e-4b7a-9c21-8e5f0a1b2c34",
  "trigger": "Purchase order committed as Issued",
  "key": "tenant_id + legal_entity_id + order_id",
  "idempotency_key": "evt.pur.order.issued:order_id:version",
  "payload": {
    "order_id": "0b7d4e11-9a2c-4f6e-8d31-5c9a7e2f1b60",
    "legal_entity_id": "a3e5c7d9-1b2f-4a6c-8e0d-7f9b3c5a1e28",
    "supplier_id": "c4d6e8f0-2a3b-4c5d-9e7f-1a2b3c4d5e6f",
    "currency": "USD",
    "net_value": "1250.00",
    "gross_value": "1250.00",
    "order_version": 1,
    "issued_at": "2026-12-09T09:30:00+04:00"
  }
}
```

### 7.5 Consumed Events

| Event | Producer | Reaction | Duplicate and out-of-order behavior |
|---|---|---|---|
| `evt.mdm.supplier.updated` | MDM | Refresh the supplier view for new documents; existing snapshots are unchanged. | Duplicate ignored by supplier version; an older version is discarded and the newer version kept. |
| `evt.mdm.supplier.blocked` | MDM | Block new RFQs and orders; existing orders remain valid and are flagged for review. | Duplicate ignored; an unblock event with a newer version lifts the block. |
| `evt.inv.receipt.posted` | INV | Reconcile the receipt confirmation and update accepted and open quantities if the confirmation was not already applied. | Duplicate ignored by inventory receipt reference; an out-of-order receipt is applied in receipt-date order. |
| `evt.inv.receipt.reversed` | INV | Reopen the reversed quantity, flag any match prepared from it, and require a new confirmation. | Duplicate ignored; a reversal older than the latest confirmation is rejected as out of order. |
| `evt.acp.invoice.posted` | ACP | Mark the matched order line invoiced and link the invoice reference. | Duplicate ignored by invoice reference; a later invoice version supersedes the earlier link. |
| `evt.acp.invoice.reversed` | ACP | Reopen the invoiced quantity and flag the related match record for review. | Duplicate ignored; a reversal before the latest match release is held for manual review. |
| `evt.gnl.period.status_changed` | GNL | Apply the new period status to commitment and release checks. | Duplicate ignored by period and status version; the latest status wins even if it arrives early. |
| `evt.gnl.journal.posted` | GNL | Reconcile the accrual or payable journal reference for the order; no PUR posting is created. | Duplicate ignored by journal reference; journals out of period order are listed for review. |
| `evt.mcr.rate.published` | MCR | Refresh the rate used for future submissions and comparisons; document snapshots are not changed. | Duplicate ignored by rate version; the rate effective on the document date is selected. |
| `evt.vat.rate.changed` | VAT | Refresh tax determination for future lines; issued orders keep their tax snapshot. | Duplicate ignored by tax code and effective date; a rate with an earlier effective date does not replace a newer one. |
| `evt.gec.declaration.completed` | GEC | Record the declaration reference and completion status on the import evidence pack. | Duplicate ignored by declaration reference; a completed declaration cannot be replaced by a draft. |

An unknown event is ignored and recorded in the interface log with its source and identifier. An event
that fails validation is retained with a rejection reason and does not partially update a document.

### 7.6 General Ledger Posting Contract

**PUR posts no journal entries.** It owns no ledger account, no account-determination rule, no posting
template, no fiscal period, and no journal. It does not post accruals, inventory value, expense, tax, or
payable entries. Accounts Payable posts the supplier invoice and payable, Inventory supplies the stock and
receipt facts, and General Ledger posts the resulting journals and owns the budget and period; PUR posts
none of them. The only accounting-facing outputs of PUR are (a) a **budget commitment request** to
GNL, which GNL records in its budget ledger as a memorandum reservation and later consumes or releases,
and (b) **match evidence and release** to ACP, which uses it to decide the invoice posting. A commitment
is not a journal and does not affect the trial balance.

| Business event | Accounting consequence | Owner of the posting | Evidence PUR provides |
|---|---|---|---|
| Requisition approved | Budget commitment reserved; no journal. | GNL budget ledger | Commitment reference, functional value, approvers. |
| Purchase order approved and issued | Commitment confirmed; no journal. | GNL budget ledger | Order version, commitment reference, supplier snapshot. |
| Goods received | Inventory value and goods-received accrual, where the ledger policy requires it. | GNL posts on INV's instruction | Receipt confirmation, accepted quantity, order price. |
| Service accepted | Service acceptance evidence; expense is recognized by ACP when the invoice is posted. | ACP | Acceptance record, accepted value, order terms. |
| Supplier invoice posted | Supplier payable, expense or inventory, and tax. | ACP posts; GNL accepts the journal | Match record, variances, release decision, tax snapshot. |
| Purchase return | Inventory reversal and supplier debit or credit. | GNL posts on INV or ACP instruction | Return, confirmed quantity, supplier credit reference. |
| Order cancelled or short-closed | Commitment release; no journal. | GNL budget ledger | Released amount and reason. |
| Scorecard published | No accounting consequence. | None | Scorecard and standing. |

**Handoff sequence.** PUR commits budget through `EXT-PUR-GNL-01` before approval. INV confirms the receipt
through `EXT-PUR-INV-01`. ACP receives the released match through `EXT-PUR-ACP-01`,
posts the supplier invoice, and uses the order terms and tax snapshot in the match evidence. GNL owns the
period status that determines whether a commitment, release, or invoice posting is allowed.

**Rejection behavior.** If GNL rejects a commitment or release, the document does not proceed and the
business error is shown to the actor; PUR does not retry with a different amount. If ACP rejects a match
handoff, the match remains released with a rejected handoff status and a reason; a corrected handoff uses a
new match version. If INV rejects a receipt request, the order remains open and the receipt request
remains `Requested`.

**Rounding and residual.** PUR rounds document values to the document currency's minor units and
commitments to the functional currency's minor units. Any residual difference between the matched value and
the invoice is recorded as a variance in the match record and is resolved by ACP under its own posting
rules. PUR does not create a rounding journal.

**Period rules.** PUR does not own a period and does not open, close, or reopen one. It reads the period
status through its budget and legal-entity views, blocks a new commitment in a closed period, and routes a
closed-period release to the next open period with Finance Controller approval.

**Idempotency.** A commitment request is idempotent by document type, document identifier, version, and
mode. A match handoff is idempotent by match identifier and supplier invoice reference. A duplicate request
returns the original result and does not create a second commitment or payable.

### 7.7 Standalone and Degraded Modes

| Missing peer | Capability lost | What still works | Actor information | Retained data | Production permission |
|---|---|---|---|---|---|
| MDM | Supplier master validation, supplier block, item master | Local supplier register, category eligibility, local item list, qualification | Every document shows "local supplier" or "local item" and the reason. | Supplier and item snapshots, qualification evidence | Allowed for a single entity with Procurement Manager approval and later reconciliation to MDM. |
| INV | Physical stock receipt and stock return | Receipt journal, accepted and rejected quantities, open quantity, service acceptance | Receipt is marked "locally confirmed; no stock movement". | Receipt request, confirmation, accepted and rejected quantities | Allowed for services and non-stock purchases; stock purchases require INV before go-live. |
| ACP | Invoice posting and payment | Match preparation, exception resolution, release log, export of match evidence | Match is marked "released to external ACP". | Match record, release reference, invoice reference | Allowed where ACP is external; PUR never posts or pays. |
| GNL | Budget ledger and period control | Local commitment register with manual budget amounts, closed-period flag, override | Document is marked "locally controlled budget". | Commitment, release, override, and reconciliation evidence | Allowed for a single entity with Finance Controller approval and manual budget reconciliation. |
| VAT | Tax determination | Manual tax code and rate, recoverability, jurisdiction | Line is marked "manual tax determination". | Code, rate, jurisdiction, approver, effective date | Allowed with Tax Specialist approval; not allowed for a jurisdiction requiring automated determination. |
| GEC | Tariff, duty estimate, declaration evidence | Manual tariff classification, duty estimate, evidence register | Import line is marked "customs evidence unverified". | Tariff, origin, customs value, duty estimate, document references | Allowed for low-volume, non-restricted imports with Trade Compliance Officer approval. |
| MCR | Exchange-rate lookup and rate source | Manual rate with Finance Controller approval; single-currency operation | Document shows "manual rate" and the approver. | Rate, source, date, approver | Allowed for a single currency or with Finance Controller approval; not allowed where a statutory rate source is mandatory. |

A degraded mode is visible on every affected document, report, and evidence record. It is never silently
applied, and a document created in a degraded mode states the mode and the approver.

### 7.8 Contract Test Scenarios

1. **Requisition approval band:** 40,000.00 USD at 3.6725 AED/USD = 146,900.00 AED requires two
   approvals; the first leaves the requisition pending and the second approves it.
2. **Budget shortfall:** available 170,000.00 AED, request 180,000.00 AED → blocked with a 10,000.00 AED
   shortfall under blocking control; an approved override within the limit allows it.
3. **Minimum competition:** two qualified suppliers against a minimum of three → RFQ issue rejected with
   PUR-E-007 unless a waiver is recorded.
4. **Quotation ranking:** A 96.01, B 94.68, C 84.79 → ranking A, B, C; the comparison is reproducible.
5. **Split award:** 300 units to A and 200 units to B against a 500-unit requirement → both quotations
   awarded, total awarded quantity 500.
6. **Partial receipt:** 400 units then 580 units against 1,000 → received 980, open 20, order
   `PartiallyReceived`.
7. **Over-receipt:** 1,025 units against 1,000 with a 2% tolerance → rejected with PUR-E-018 unless an
   over-receipt is approved; 1,020 units is accepted.
8. **Return:** 30 units returned from 980 received → 950 returnable; a further 955-unit return is rejected
   with PUR-E-020.
9. **Match within tolerance:** 98 units at 12.70 against 12.50 → variance 19.60 ≤ 25.00 → matched.
10. **Match exception:** 98 units at 12.80 against 12.50 → variance 29.40 > 25.00 → exception; resolution
    is required before release.
11. **Change order:** 20 units added at 12.40 to a 100-unit order at 12.50 → delta 248.00, new value
    1,498.00, commitment adjusted.
12. **Cancellation guard:** an order with a confirmed receipt cannot be cancelled (PUR-E-017); a short
    close releases only the undelivered commitment.
13. **Commitment replay:** the same document version and mode replayed to GNL → the original commitment
    reference is returned and the available amount is unchanged.
14. **Scorecard:** on-time 92, quality 97, price 96, responsiveness 80 → period score 93.15; with prior
    88.00 and 85.00 at 60/30/10 → weighted 90.79 and `PREFERRED`.
15. **Degraded supplier:** MDM unavailable, local supplier used → the document is marked local and the
    qualification evidence is retained.

## 8. Reports and Inquiries

Every report states its business question, grain, parameters, columns, totals, drill-down target, and
reconciliation purpose. Reports show business values only; layout and chart type are out of scope. A row
drills to the source document named in the drill-down column.

| ID | Report and business question | Grain | Parameters | Key columns | Totals and subtotals | Drill-down | Typical recipients | Reconciliation purpose |
|---|---|---|---|---|---|---|---|---|
| PUR-RPT-001 | Requisition register — what was requested, by whom, and at what value? | One requisition line | Legal entity, period, department, category, status | Requisition, date, requester, department, category, line, quantity, estimated value, status | Total estimated and functional value by department and category | Requisition | Procurement Manager, Budget Owner | Total equals the sum of approved requisition values. |
| PUR-RPT-002 | Requisition approval aging — what is waiting, and for how long? | One pending approval step | Legal entity, approver, age band, category | Requisition, value, band, level, approver, days pending, submitted date | Count and value by age band and approver | Requisition | Department Manager, Procurement Manager | Pending count reconciles to the open approval queue. |
| PUR-RPT-003 | RFQ response and competition — did the market respond? | One RFQ and invited supplier | Period, category, buyer, status | RFQ, category, supplier, invited date, response date, late flag, responsiveness, quotation value | Response rate and invited count by category | RFQ | Category Manager, Buyer | Invited count equals the recorded invitations. |
| PUR-RPT-004 | Bid comparison and award — who won, at what evaluated price, and why? | One quotation in an RFQ | RFQ, category, date range | Supplier, evaluated price, price score, lead score, quality score, commercial score, weighted total, rank, awarded quantity, awarded value, sole-source flag | Total awarded value and split-award quantity | Comparison | Category Manager, Finance Controller | Awarded quantity does not exceed the sourced quantity. |
| PUR-RPT-005 | Purchase order register — what have we committed? | One order line | Legal entity, period, supplier, category, status | Order, date, supplier, line, ordered quantity, received, invoiced, open, unit price, net, gross, status | Total committed, received, invoiced, and open value | Purchase order | Buyer, Finance Controller | Total open value reconciles to open commitments. |
| PUR-RPT-006 | Open order and delivery schedule — what is due and what is late? | One delivery schedule line | Legal entity, due-date range, supplier, buyer | Order, line, scheduled date, confirmed date, scheduled quantity, days late, status | Quantity and value by due week and status | Delivery schedule | Buyer, Receiving Clerk | Scheduled quantities sum to order line open quantity. |
| PUR-RPT-007 | Receipt and shortfall — what arrived and what remains? | One receipt request line | Period, warehouse, supplier, tolerance status | Order, receipt request, requested, confirmed, accepted, rejected, open, shortfall percent, tolerance flag | Accepted and rejected quantity by supplier and warehouse | Goods receipt request | Buyer, Receiving Clerk, Procurement Manager | Received plus open equals ordered quantity. |
| PUR-RPT-008 | Purchase return register — what went back and why? | One purchase return | Period, supplier, reason, status | Return, order, receipt, quantity, value, reason, approval, dispatch, credit reference, status | Returned quantity and value by reason and supplier | Purchase return | Buyer, Accounts Payable Specialist | Returned quantity does not exceed received less prior returns. |
| PUR-RPT-009 | Three-way match exception — where does the invoice differ? | One match line or variance | Period, supplier, buyer, variance type | Match, invoice reference, order, variance type, variance amount, tolerance, breach flag, resolution, resolver | Total variance by type and supplier | Invoice match record | Procurement Manager, Finance Controller, ACP Specialist | Variances reconcile to the difference between invoice and matched order value. |
| PUR-RPT-010 | Invoice match and release — what has been released to ACP? | One released match | Period, legal entity, supplier, handoff status | Match, invoice reference, released value, released at, ACP link, handoff status | Released value by period and supplier | Invoice match record | Finance Controller, ACP Specialist | Released value reconciles to ACP's invoice link total. |
| PUR-RPT-011 | Blanket agreement consumption — how much framework remains? | One agreement | Category, supplier, status, expiry window | Agreement, type, limit, consumed value or quantity, remaining, consumption percent, expiry, release count | Consumed and remaining by category and supplier | Blanket agreement | Category Manager, Procurement Manager | Consumption equals the sum of approved release orders. |
| PUR-RPT-012 | Budget commitment versus actual — are commitments funded? | One budget account and period | Legal entity, fiscal year, period, budget account | Budget, actual, open commitment, available, over-commitment, document count | Total budget, actual, commitment, and available | Budget commitment | Budget Owner, Finance Controller | Available equals budget less actual less open commitment. |
| PUR-RPT-013 | Procurement spend analysis — where is spend going? | One supplier and category and period | Legal entity, period, category, supplier, procurement type | Spend, order count, receipt value, return value, average order value, price variance, on-time percent | Spend by category, supplier, and legal entity | Purchase order | Procurement Manager, Finance Controller | Spend reconciles to posted order and invoice values. |
| PUR-RPT-014 | Change order and cancellation audit — what changed and who approved it? | One change or cancellation | Period, document type, approver, reason | Document, from and to version, change type, value delta, quantity delta, reason, approver, date, released commitment | Value delta and released amount by approver and type | Purchase order change | Internal Auditor, Procurement Manager | Every applied version has an approval or a within-threshold decision. |
| PUR-RPT-015 | Supplier scorecard and standing — how is the supplier performing? | One supplier and period | Period, category, standing, action | Supplier, criteria scores, period score, weighted score, standing, action, trend, prior score, input count | Weighted score by category and period | Supplier scorecard | Category Manager, Procurement Manager | Weighted score reproduces the published calculation. |
| PUR-RPT-016 | Import and customs evidence register — is the import file complete? | One import order line | Period, origin, tariff code, completeness status | Order, line, tariff code, origin, customs value, freight, insurance, duty estimate, pack status, declaration reference | Customs value and duty estimate by origin and tariff | Import evidence pack | Trade Compliance Officer, Finance Controller | Evidence-pack value reconciles to the import order line value. |

**Report rules.** A report respects the user's legal-entity and category access. A report total is
calculated from the same snapshot as the rows and is never a separate estimate. A report that includes a
degraded-mode document marks it and shows the degraded reason. A report row for a cancelled or closed
document remains visible for the retention period.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability A | Capability B | Conflict and control |
|---|---|---|
| Create or submit a requisition | Approve the same requisition version | The requester cannot approve; a different actor with the required limit must approve. |
| Create or issue a purchase order | Approve the same order | The buyer cannot approve the order; a separate approver is required at every level. |
| Confirm a goods receipt | Release the related invoice match | The receiving actor cannot release the match; Procurement or Finance releases it. |
| Define scorecard criteria and weights | Publish the scorecard | The definer cannot publish without Procurement Manager review. |
| Approve a supplier qualification | Award an order to that supplier without competition | The qualifier may participate in the award only with a recorded conflict declaration and a second approver. |
| Change a purchase order | Approve the change order | The change initiator cannot approve a change requiring reapproval. |
| Maintain bank or remit-to data | Create or approve a purchase order | Supplier bank data is owned by MDM; PUR cannot change it and does not pay. |

A conflicting assignment is rejected at role assignment and recorded in the audit trail. An emergency
override requires the Procurement Manager and Finance Controller and names the conflict in the evidence.

### 9.2 Approval Matrix

| Functional value band | Requisition | Purchase order | Change order or override | Additional control |
|---|---|---|---|---|
| 0.00–25,000.00 | Department Manager | Department Manager | Buyer within limit | Budget check. |
| 25,000.01–150,000.00 | Department Manager + Procurement Manager | Department Manager + Procurement Manager | Procurement Manager | Budget check and supplier qualification. |
| 150,000.01–500,000.00 | Department Manager + Procurement Manager + Finance Controller | Department Manager + Procurement Manager + Finance Controller | Finance Controller | Budget check, competition or sole-source approval. |
| 500,000.01 and above | Department Manager + Procurement Manager + Finance Controller + Chief Financial Officer | Department Manager + Procurement Manager + Finance Controller + Chief Financial Officer | Chief Financial Officer | Budget check, competition, and a documented sourcing strategy. |

Bands are configuration, stated in functional currency. The matrix applies to requisitions, orders, and
positive change orders. A negative change releases commitment and requires the same authority as the
original order only when it changes the supplier or terms. Delegation is recorded with a delegator, a
delegatee, a validity period, and a limit that cannot exceed the delegator's own limit.

### 9.3 Audit Trail

| Business fact | Evidence retained | Immutability |
|---|---|---|
| Requisition creation and submission | Requester, department, lines, estimated value, functional value, rate, budget check | Versioned; a change creates a new version. |
| Approval decision | Approver, role, limit, level, decision, time, reason, document version, evidence hash | Immutable; cannot be edited or deleted. |
| RFQ issue and quotation receipt | Invitations, deadline, sealed flag, receipt time, revision, responsiveness, values | Revision history retained. |
| Comparison and award | Evaluated prices, scores, weights, rank, recommendation, justification, approver | Approved comparison immutable; a new version supersedes. |
| Order issue and change | Supplier snapshot, lines, prices, tax snapshot, version, change reason, delta, approver | Issued versions immutable; change history retained. |
| Receipt and return | Request, confirmation, accepted, rejected, returned, inventory reference, reason | Confirmation immutable; reversal creates a new record. |
| Match and release | Invoice reference, line comparison, variances, tolerance, resolution, release actor, ACP link | Released record immutable. |
| Scorecard publication | Inputs, criteria, weights, scores, standing, action, publisher | Published scorecard immutable. |
| Commitment and release | Amount, mode, reference, period, approver, release reason | Movement history retained. |

The audit trail is available to the Internal Auditor for the retention period. An actor can see the
documents they are entitled to; the auditor can see the full chain for a document or supplier.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break action |
|---|---|---|---|
| Open order value versus open budget commitments | Daily and at period end | 0.01 in functional currency | Investigate the order and commitment; correct the commitment or the order; record the break owner. |
| Received quantity versus Inventory confirmation | Every receipt | 0.000001 unit | Reject the confirmation, re-request the receipt, and record the difference. |
| Invoiced quantity versus accepted less returned quantity | Every match and at period end | 0.000001 unit | Hold the match, resolve the quantity, and correct the return or receipt. |
| Match release total versus ACP invoice links | Daily and at period end | 0.01 in invoice currency | Reconcile the release reference; re-send the idempotent handoff or correct ACP. |
| Agreement consumption versus approved releases | Weekly and at period end | 0.01 in agreement currency | Recalculate consumption from release orders and correct the agreement. |
| Scorecard inputs versus source documents | Each scorecard period | 0.01 score point | Recalculate from the source; supersede the scorecard if published in error. |

**Period controls.** PUR does not open or close a fiscal period. It reads the period status from GNL,
blocks new commitments in a closed period, and routes a closed-period release to the next open period with
Finance Controller approval. A period-end procurement cut-off confirms that every receipt is confirmed,
every match is released or held, and every open commitment is reconciled. A reopened period is visible to
PUR and allows the affected commitment or release to be corrected with evidence.

### 9.5 Compliance and Retention

| Record | Retention basis | Default period | Legal hold |
|---|---|---|---|
| Requisition, approval, and sourcing evidence | Procurement control and audit | 10 years after the fiscal year end | Supported |
| Purchase order, change order, and agreement | Contract and audit evidence | 10 years after the last order activity | Supported |
| Receipt, return, and match evidence | Three-way match and customs evidence | 10 years after the fiscal year end | Supported |
| Import and customs evidence | Customs and tax evidence | 10 years after the declaration date, or the jurisdiction's longer period | Supported |
| Scorecard and supplier performance | Supplier management evidence | 5 years after the period end | Supported |

Retention periods are configuration and may be lengthened by jurisdiction. A legal hold overrides the
retention period and blocks disposal until Legal Counsel releases it. Disposal requires an approved
disposition, a record of the records disposed, and the legal basis. Records are retained in a readable form
for the full period, including the evidence hash and the approval chain. A jurisdiction with a longer
statutory period is recorded as a configuration override with its effective date.

## 10. Configuration Parameters

Configuration is business policy. Each parameter states its scope and whether a change applies
immediately or from a date. A parameter that affects an approval, tolerance, or block applies to documents
submitted after the change; an issued document keeps the policy snapshot it was approved under.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| PUR-CFG-001 | Requisition approval enabled | bool | true | true / false | Legal entity | When false, only low-value categories configured as exempt may skip requisition approval; all other categories still require it. | Immediate; new submissions only. |
| PUR-CFG-002 | Requisition approval bands | table of money ranges and levels | 25,000 / 150,000 / 500,000 | Ascending ranges with 1–4 levels | Legal entity | Determines the number of approvals and the required roles for a requisition. | From the effective date; documents in progress keep their band. |
| PUR-CFG-003 | Purchase order approval bands | table of money ranges and levels | 25,000 / 150,000 / 500,000 | Ascending ranges with 1–4 levels | Legal entity | Determines the number of approvals and the required roles for an order. | From the effective date; documents in progress keep their band. |
| PUR-CFG-004 | Change order reapproval threshold | money | 5,000.00 | 0.00–1,000,000.00 | Legal entity | A positive or absolute value delta at or above the threshold requires reapproval; a supplier or terms change always requires it. | Immediate; new changes only. |
| PUR-CFG-005 | Budget control mode | enum | BLOCK | BLOCK / WARN / OFF | Legal entity | BLOCK prevents a commitment without budget; WARN records and proceeds; OFF records the check without blocking. | Immediate; new submissions only. |
| PUR-CFG-006 | Budget override limit | money | 10,000.00 | 0.00–1,000,000.00 | Legal entity and role | Maximum shortfall an authorised override may cover; above it the document is blocked. | Immediate. |
| PUR-CFG-007 | Three-way match mode | enum | THREE_WAY | THREE_WAY / TWO_WAY / OFF | Legal entity and category | Stock and import lines use three-way matching; service lines use two-way order-and-acceptance matching. | Immediate; new matches only. |
| PUR-CFG-008 | Price tolerance percent | percentage | 2.00 | 0.00–100.00 | Legal entity and category | Percentage of matched order value allowed as a price variance. | Immediate; new matches only. |
| PUR-CFG-009 | Price tolerance absolute | money | 25.00 | 0.00–1,000,000.00 | Legal entity and category | Absolute price variance allowed regardless of percentage; the larger of the two tolerances applies. | Immediate; new matches only. |
| PUR-CFG-010 | Quantity tolerance percent | percentage | 0.00 | 0.00–100.00 | Legal entity and category | Invoiced quantity variance allowed against accepted quantity. | Immediate; new matches only. |
| PUR-CFG-011 | Over-receipt tolerance | percentage | 2.00 | 0.00–100.00 | Legal entity and category | Maximum quantity above the ordered quantity that can be received without approval. | Immediate; new receipts only. |
| PUR-CFG-012 | Under-receipt tolerance | percentage | 5.00 | 0.00–100.00 | Legal entity and category | Shortfall below the ordered quantity that is accepted with a flag; below it a follow-up or short close is required. | Immediate; new receipts only. |
| PUR-CFG-013 | Minimum RFQ respondents | integer | 3 | 1–20 | Category | Minimum qualified suppliers that must be invited and the minimum responsive quotations for a competitive award. | Immediate; new RFQs only. |
| PUR-CFG-014 | RFQ response window | integer days | 10 | 1–90 | Category | Default number of days between RFQ issue and response deadline. | Immediate; new RFQs only. |
| PUR-CFG-015 | Sealed quotations | bool | true | true / false | Category | When true, quotation values are hidden from buyers until the response deadline. | Immediate; new RFQs only. |
| PUR-CFG-016 | Quotation validity | integer days | 30 | 1–365 | Category | Default validity period applied when a supplier does not state one; a stated validity always prevails. | Immediate; new quotations only. |
| PUR-CFG-017 | Comparison weights | table of percentages | price 50, lead 25, quality 15, commercial 10 | Total 100.00 | Category | Weights used in the comparative quotation score. | From the effective date; existing comparisons keep their weights. |
| PUR-CFG-018 | Scorecard criteria weights | table of percentages | on-time 40, quality 35, price 15, responsiveness 10 | Total 100.00 | Category | Weights used to calculate the period scorecard. | From the effective date; published scorecards are unchanged. |
| PUR-CFG-019 | Scorecard period weights | table of percentages | current 60, prior 30, older 10 | Total 100.00 | Category | Weighting of the current and prior periods in the weighted score. | From the effective date; the next calculation uses the new weights. |
| PUR-CFG-020 | Scorecard standing bands | table of score ranges | 85.00 / 70.00 / 50.00 | Non-overlapping bands covering 0–100 | Category | Maps a weighted score to PREFERRED, APPROVED, WATCH, or BLOCKED and to a sourcing action. | From the effective date; published scorecards keep their standing. |
| PUR-CFG-021 | Agreement consumption warning | percentage | 90.00 | 0.00–100.00 | Category | Warns the buyer when agreement consumption reaches the percentage; a release above 100% is always blocked. | Immediate. |
| PUR-CFG-022 | Commitment auto-release days | integer days | 30 | 0–180 | Legal entity | Days after an order closes or cancels before an unreleased balance is routed for release review. | Immediate; new closures only. |
| PUR-CFG-023 | Import evidence threshold | money | 10,000.00 | 0.00–100,000,000.00 | Legal entity | Import orders at or above the threshold require a complete customs evidence pack before the handoff. | Immediate; new orders only. |
| PUR-CFG-024 | Record retention | integer years | 10 | 1–30 | Legal entity and jurisdiction | Retention period for procurement records; a jurisdiction override may lengthen but not shorten it below the statutory minimum. | From the effective date; existing records use the longer period. |
| PUR-CFG-025 | Tax determination source | enum | VAT | VAT / MANUAL | Legal entity | VAT requests a determination from the tax service; MANUAL requires the Tax Specialist to record the code and rate. | Immediate; new lines only. |
| PUR-CFG-026 | Direct order threshold | money | 5,000.00 | 0.00–1,000,000.00 | Legal entity | Direct orders at or above the threshold require a recorded justification and approval; below it a reason is still required. | Immediate; new orders only. |
| PUR-CFG-027 | Scorecard no-activity policy | enum | NEUTRAL | NEUTRAL / EXCLUDE / PERFECT | Category | Defines the criterion result when a period has no receipts or quotations: neutral score, exclusion from the weighted score, or a perfect score. | Immediate; the next calculation uses it. |

## 11. Edge Cases and Error Handling

| Edge case | Detection | Behavior | Result |
|---|---|---|---|
| Agreement expires after the order is issued | Release date check at each release | The existing order remains valid; a new release is blocked with PUR-E-014. | Issued commitment honoured; no new call-off. |
| Supplier is blocked after the order is issued | Supplier event or scorecard publication | The order remains valid and is flagged for review; new RFQs and orders are blocked with PUR-E-023. | No automatic cancellation. |
| Exchange rate is missing at submission | Rate lookup returns no effective rate | Submission is blocked with PUR-E-010; the document remains `Draft`. | No commitment or approval route. |
| Duplicate quotation revision arrives | Revision number already exists | The duplicate is rejected with PUR-E-024; the current revision is unchanged. | Prior evidence preserved. |
| Receipt exceeds the over-receipt tolerance | Receipt confirmation above the bound | The receipt is rejected with PUR-E-018 unless an approved over-receipt is recorded. | Order remains open for the accepted quantity. |
| Receipt is below the under-receipt tolerance | Shortfall below the bound | The receipt is accepted with a flag and a follow-up or short-close decision. | Short close releases the undelivered commitment. |
| Price changes after the order is issued | Invoice price differs from the order price | The difference is a match variance; it is accepted only within tolerance or with a resolution. | No silent price change. |
| Invoice arrives before the receipt | No accepted receipt exists | The match is an exception with PUR-E-021; the invoice is held. | Match after the receipt is confirmed. |
| Order is cancelled after an invoice is posted | Cancellation guard sees an unreversed receipt | Cancellation is rejected with PUR-E-017; a return or short close is required. | ACP resolves the invoice separately. |
| Goods are returned after the invoice is posted | Return against an invoiced line | The return is recorded, match eligibility is reduced, and ACP is notified for a debit note. | Supplier balance corrected by ACP. |
| RFQ receives no responses | No responsive quotation at the deadline | The RFQ is closed or cancelled; the requisition returns to `Approved` or `Sourcing`. | Re-source with a wider supplier list or a sole-source justification. |
| Scorecard period has no activity | No receipts and no quotations | The configured no-activity policy applies and the basis is stated. | Neutral, excluded, or perfect result, never a division error. |
| Budget period closes during approval | Period status changes before final approval | The commitment is rejected with PUR-E-006; the document waits for the next open period or an approved adjustment. | No posting in a closed period. |
| Tax rate changes after the order is issued | New VAT rate event | The order keeps its tax snapshot; a change order is required to use the new rate. | No retroactive tax change. |
| Customs authority holds a shipment | GEC declaration status | The import evidence pack is flagged, the line is held from receipt release, and the Trade Compliance Officer is notified. | Order remains open. |
| Quotation unit of measure differs from the RFQ | Line comparison | The quotation is non-comparable with PUR-E-011 unless a documented conversion is recorded. | Excluded from automatic ranking. |
| Two buyers change the same order concurrently | Version mismatch at application | The later change is rejected with PUR-E-030 and must be reloaded. | One version wins; no lost update. |
| Service is delivered but no acceptance is recorded | Match finds no acceptance | The match is blocked with PUR-E-021 until the service acceptance is recorded. | No payment for unaccepted services. |
| Order creation is retried after a timeout | Same source and document key | The original order is returned; a duplicate order is not created. | Idempotent order creation. |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. Each legal entity has one functional currency and one fiscal calendar, both owned by GNL.
2. A supplier is identified by an MDM supplier identifier; a local supplier register is used only in a
   degraded mode or a standalone build.
3. Approval authorities are recorded per actor and per legal entity; a delegation is valid only within the
   delegator's limit and validity period.
4. Prices and quantities are exact decimals; a price is always stated per unit of measure.
5. A purchase order is the only commitment document; a requisition is not a commitment until approved.
6. Inventory owns the stock quantity and stock value, and Accounts Payable owns the payable and payment.
7. The tax service is the authority for tax rates; PUR stores only the snapshot used on its documents.
8. A scorecard is a decision aid; a blocking action is subject to a documented exception process.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| PUR-OQ-001 | Should a release order under a blanket agreement require a fresh approval above the order band, or is the agreement approval sufficient? | Determines whether high-value call-offs can bypass the order approval matrix. | Require the order band for the release value, with the agreement approval as additional evidence. |
| PUR-OQ-002 | How should a service acceptance be evidenced when no inventory receipt exists? | Affects the three-way match for services and the ACP handoff. | Define a service acceptance record with acceptor, date, accepted value, and evidence reference as a local extension of the receipt contract. |
| PUR-OQ-003 | When the order commitment is created, should the earlier requisition reservation be released to avoid reserving the same budget twice? | A double reservation would overstate commitments and understate availability. | Release the requisition reservation on order commitment, keep the chain reference, and report the movement in the commitment audit. |
| PUR-OQ-004 | Which date and rate should convert quotations for comparison when the RFQ deadline and award date differ? | Changes the ranking in a moving currency market. | Use the award-date rate for the final award and the deadline-date rate for the preliminary comparison, and record both. |
| PUR-OQ-005 | Should supplier scorecards block at supplier level or at supplier-and-category level? | A supplier may be strong in one category and weak in another. | Default to supplier-and-category, with a supplier-level block only for integrity or compliance failures. |
| PUR-OQ-006 | How should advance payments and prepayments affect the commitment and the match? | A prepayment reduces the payable but not the received value. | Treat a prepayment as an ACP instrument; reduce the match release by the applied prepayment and keep the commitment until the goods are received. |
| PUR-OQ-007 | Should a retrospective purchase order be allowed after delivery? | Affects control over unapproved spend. | Allow only with a recorded exception, Procurement Manager and Finance Controller approval, and a matching receipt already confirmed. |
| PUR-OQ-008 | What is the statutory retention period for procurement records in each GCC jurisdiction? | Affects the default retention and legal hold. | Keep the 10-year default and record jurisdiction overrides with legal confirmation. |
| PUR-OQ-009 | Should a split award require a separate approval per supplier or one approval for the whole award? | Affects approval effort and accountability. | One award approval covering the whole split, with each supplier's quantity and value recorded. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources below are public vendor documentation, help centers, or published standards. No source code,
repository, database schema, private API, or internal design document was used. A search result that
pointed to a code repository was deliberately excluded and was not read.

| Source | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|
| Requests for quotation (Odoo 18 documentation) | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/purchase/manage_deals/rfq.html | 2026-12-09 | The RFQ concept, vendor selection, response deadline, and the link from an RFQ to a blanket agreement. |
| Blanket orders (Odoo 18 documentation) | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/purchase/manage_deals/blanket_orders.html | 2026-12-09 | Long-term purchase agreements and the idea of releasing recurring orders against agreed terms. |
| Bill control policies (Odoo 18 documentation) | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/purchase/manage_deals/control_bills.html | 2026-12-09 | The business idea of controlling a vendor bill against ordered and received quantities. |
| Purchase Analysis report (Odoo 18 documentation) | Odoo S.A. | https://www.odoo.com/documentation/18.0/applications/inventory_and_mrp/purchase/advanced/analyze.html | 2026-12-09 | Purchase analysis as a business inquiry by supplier, item, and period. |
| Procurement Cycle Overview | Frappe Technologies (ERPNext documentation) | https://docs.frappe.io/erpnext/procurement-cycle-overview | 2026-12-09 | The standard document sequence, partial delivery behavior, and the distinction between commitment, stock, and payable. |
| Supplier Scorecard | Frappe Technologies (ERPNext documentation) | https://docs.frappe.io/erpnext/supplier-scorecard | 2026-12-09 | Supplier evaluation variables, weighted criteria, period weighting, standing bands, and sourcing actions. |
| Introduction to Buying | Frappe Technologies (ERPNext documentation) | https://docs.frappe.io/erpnext/buying | 2026-12-09 | The separation of purchase order, purchase receipt, supplier invoice, and payment, including partial receipt and partial billing. |

### 13.2 Derivation Notes

| Statement | Type | Basis |
|---|---|---|
| A procurement cycle can run from a request through quotation, order, receipt, invoice, and payment, with shorter variants for services and low-risk purchases. | S | Public buying and procurement-cycle documentation; restated in PUR-PROC-001 and §1.3. |
| A partial receipt keeps the remaining order quantity open, and separate receipts can cover the balance. | S | Public procurement-cycle documentation; restated in FR-030 and CALC-005. |
| Three-way matching compares the order, the receipt, and the supplier invoice, and a bill can be controlled against received quantities. | S | Public bill-control documentation; restated in FR-033 and CALC-006. |
| A supplier scorecard uses measured variables, weighted criteria, a period score, standing bands, and a warning or blocking action. | S | Public supplier-scorecard documentation; restated in FR-036 to FR-038 and CALC-009. |
| A blanket agreement supports repeat orders at agreed prices over a validity period. | S | Public blanket-order documentation; restated in FR-024 to FR-026. |
| Approval bands, delegation limits, and segregation of duties are stated as business policy. | D | First-principles control design; the exact bands are configuration. |
| Budget commitment is a memorandum reservation in the budget ledger, not a journal, and is consumed or released as the order progresses. | D | Ownership boundary between PUR and GNL; see §7.6. |
| Evaluated price includes freight, insurance, duty, and non-recoverable tax, and comparison uses weighted price, lead time, quality, and commercial scores. | D | Procurement analysis; the weights and duty basis are configuration. |
| A cancellation is blocked after an unreversed receipt, and a short close releases only the undelivered commitment. | D | Control design derived from the commitment and receipt facts. |
| Import evidence includes tariff classification, origin, customs value, freight, insurance, and duty estimate, and is handed to the customs module. | D | Trade-compliance business analysis; jurisdiction values remain configuration. |
| PUR posts no journal and owns no stock, payable, tax rate, or budget ledger. | D | Module ownership boundary; see §7.1 and §7.6. |
| Event names, payloads, state machines, calculations, and the 47 functional requirements are the project's own business analysis. | D | Derived from the scope and the public sources above; no third-party text was copied. |

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| PUR-FR-001 | Record a supplier qualification | Must | 3.1 |
| PUR-FR-002 | Maintain the approved supplier list by category | Must | 3.1 |
| PUR-FR-003 | Suspend or disqualify a supplier for procurement | Must | 3.1 |
| PUR-FR-004 | Classify a procurement line | Must | 3.1 |
| PUR-FR-005 | Create a purchase requisition | Must | 3.2 |
| PUR-FR-006 | Add and validate requisition lines | Must | 3.2 |
| PUR-FR-007 | Estimate the requisition value and budget requirement | Must | 3.2 |
| PUR-FR-008 | Submit a requisition for approval | Must | 3.2 |
| PUR-FR-009 | Approve, reject, or return a requisition | Must | 3.2 |
| PUR-FR-010 | Consolidate requisitions into a sourcing event | Should | 3.2 |
| PUR-FR-011 | Issue a request for quotation | Must | 3.3 |
| PUR-FR-012 | Record a supplier quotation | Must | 3.3 |
| PUR-FR-013 | Revise or withdraw a supplier quotation | Must | 3.3 |
| PUR-FR-014 | Compare supplier quotations | Must | 3.3 |
| PUR-FR-015 | Award a quotation | Must | 3.3 |
| PUR-FR-016 | Close or cancel an RFQ without award | Should | 3.3 |
| PUR-FR-017 | Create a purchase order | Must | 3.4 |
| PUR-FR-018 | Approve a purchase order | Must | 3.4 |
| PUR-FR-019 | Issue a purchase order to the supplier | Must | 3.4 |
| PUR-FR-020 | Amend a purchase order by change order | Must | 3.4 |
| PUR-FR-021 | Cancel a purchase order | Must | 3.4 |
| PUR-FR-022 | Close a purchase order short | Must | 3.4 |
| PUR-FR-023 | Record a supplier order acknowledgement | Should | 3.4 |
| PUR-FR-024 | Establish a blanket agreement | Must | 3.5 |
| PUR-FR-025 | Create a release order against an agreement | Must | 3.5 |
| PUR-FR-026 | Monitor agreement consumption and expiry | Should | 3.5 |
| PUR-FR-027 | Maintain a delivery schedule | Must | 3.6 |
| PUR-FR-028 | Reschedule or expedite a delivery | Should | 3.6 |
| PUR-FR-029 | Request a goods receipt | Must | 3.7 |
| PUR-FR-030 | Record a partial receipt | Must | 3.7 |
| PUR-FR-031 | Enforce receipt quantity tolerances | Must | 3.7 |
| PUR-FR-032 | Return goods to a supplier | Must | 3.7 |
| PUR-FR-033 | Prepare a three-way match record | Must | 3.8 |
| PUR-FR-034 | Resolve a match exception | Must | 3.8 |
| PUR-FR-035 | Release or hold a match record for Accounts Payable | Must | 3.8 |
| PUR-FR-036 | Capture supplier performance inputs | Must | 3.9 |
| PUR-FR-037 | Calculate a supplier scorecard | Must | 3.9 |
| PUR-FR-038 | Publish a scorecard and apply its consequence | Must | 3.9 |
| PUR-FR-039 | Check budget availability | Must | 3.10 |
| PUR-FR-040 | Commit and adjust budget | Must | 3.10 |
| PUR-FR-041 | Release a budget commitment | Must | 3.10 |
| PUR-FR-042 | Determine the tax treatment of a procurement line | Must | 3.11 |
| PUR-FR-043 | Assemble import and customs evidence | Should | 3.11 |
| PUR-FR-044 | Enforce segregation of duties | Must | 3.12 |
| PUR-FR-045 | Record an immutable procurement audit trail | Must | 3.12 |
| PUR-FR-046 | Retain and dispose of procurement records | Must | 3.12 |
| PUR-FR-047 | Produce procurement reports and inquiries | Must | 3.12 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Approval band** | A functional-currency value range that determines the number and roles of required approvals. |
| **Approval record** | Immutable evidence of one approval, rejection, return, or delegation decision. |
| **Award** | The approved decision to source a quantity from a selected quotation. |
| **Blanket agreement** | A framework for repeat purchases at agreed prices or quantities over a validity period. |
| **Bid comparison** | The documented comparison of responsive quotations using evaluated price and weighted criteria. |
| **Budget commitment** | A reservation of budget in the budget ledger for an approved document; not a journal. |
| **Change order** | A controlled revision to an issued purchase order. |
| **Conditional qualification** | A qualification with an open corrective action and an expiry that permits sourcing with a warning. |
| **Customs value** | The value used for duty: goods plus freight and insurance on a CIF basis, or goods only where the applicable basis requires it. |
| **Delivery schedule** | The dated quantities expected against an open order line. |
| **Direct order** | A purchase order created without an RFQ or agreement, permitted only with a recorded justification. |
| **Disqualified supplier** | A supplier permanently blocked from sourcing until a new qualification is approved. |
| **Document version** | The immutable revision number of a requisition, order, change, or match record. |
| **Evaluated price** | The comparable cost of a quotation after freight, insurance, duty, non-recoverable tax, and discounts. |
| **Exact decimal** | A base-10 value with no binary floating-point representation, equivalent to Java `BigDecimal` and stored as PostgreSQL `NUMERIC`. |
| **Functional currency** | The currency of the legal entity's ledger, used for approval thresholds and budget comparison. |
| **Goods receipt request** | PUR's instruction to Inventory to receive a stated quantity against an order line. |
| **Import evidence pack** | The tariff, origin, customs value, freight, insurance, duty estimate, and document references supplied to the customs module. |
| **Invoice match record** | The evidence comparing order, receipt or service acceptance, and supplier invoice, with variances and disposition. |
| **Legal hold** | A directive that prevents disposal of records regardless of the retention period. |
| **Match exception** | A price, quantity, tax, or terms variance outside tolerance that requires an authorised resolution. |
| **Minimum respondent** | The configured number of qualified suppliers that must be invited or must respond for a competitive sourcing event. |
| **Partial receipt** | A receipt that fulfils only part of the ordered quantity and leaves the line open. |
| **Procurement type** | The line classification `STOCK`, `SERVICE`, `CAPITAL`, or `IMPORT`, which determines receipt, tax, and evidence behavior. |
| **Purchase order** | A commitment to a supplier for stated lines, quantities, prices, delivery dates, and terms. |
| **Purchase requisition** | An internal request for authority to procure goods or services. |
| **Purchase return** | The return of received goods to a supplier with a reason and a corresponding quantity reduction. |
| **Release order** | A purchase order created under a blanket agreement that consumes its limit. |
| **Requisition line** | One requested item or service with quantity, price, need-by date, and delivery location. |
| **Responsive quotation** | A quotation that meets the RFQ's item, unit-of-measure, delivery, and validity requirements. |
| **RFQ** | A request for quotation issued to one or more qualified suppliers. |
| **Scorecard** | A period evaluation of a supplier against weighted delivery, quality, price, and responsiveness criteria. |
| **Segregation of duties** | The separation of incompatible capabilities so one actor cannot both initiate and approve or confirm and release. |
| **Short close** | The approved cancellation of the undelivered quantity of an order that has already received goods. |
| **Sole-source justification** | The recorded business reason for awarding without competition, with approving authority. |
| **Standing** | The score band and sourcing action attached to a supplier scorecard: preferred, approved, watch, or blocked. |
| **Supplier qualification** | The procurement approval of a supplier for a category, with evidence and validity. |
| **Three-way match** | The comparison of the purchase order, the receipt or service acceptance, and the supplier invoice. |
| **Tenant** | An isolated business customer of the platform; every tenant-scoped record carries `tenant_id`. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create the local supplier register, item list, warehouse list, budget register, tax code table, rate table, and customs tariff table defined in §2.2 and §7.7.
- [ ] Implement supplier qualification, approved supplier list, suspension, and disqualification.
- [ ] Implement requisition creation, line validation, value calculation, functional conversion, submission, approval bands, approval, rejection, and return.
- [ ] Implement RFQ issue, invitations, deadlines, sealed responses, quotation capture, revisions, withdrawal, responsiveness, evaluated price, comparison scoring, award, and cancellation.
- [ ] Implement purchase order creation, approval, issue, supplier acknowledgement, delivery scheduling, change orders, cancellation, and short close.
- [ ] Implement blanket agreements, release orders, consumption limits, expiry, and indexation.
- [ ] Implement receipt requests, partial receipts, over-receipt and under-receipt tolerances, service acceptance, and purchase returns.
- [ ] Implement three-way match preparation, price and quantity variance, tolerance evaluation, exception resolution, release, and idempotent ACP handoff.
- [ ] Implement supplier performance inputs, scorecard criteria and weights, period weighting, standing, publishing, and sourcing actions.
- [ ] Implement budget availability, commitment, adjustment, release, override, and reconciliation.
- [ ] Implement tax determination and snapshot, import evidence assembly, and the customs handoff.
- [ ] Implement segregation of duties, immutable audit trail, retention, legal hold, and disposition.
- [ ] Implement the 16 reports in §8 and the configuration parameters in §10.
- [ ] Implement the published and consumed events in §7.4 and §7.5, including duplicate and out-of-order behavior.
- [ ] Recompute every worked example in §4 and §5 and confirm the figures.
- [ ] Pass the contract test scenarios in §7.8 and the structural check for this specification.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** Every PUR table uses `NUMERIC` for money, prices, rates, percentages, and
   quantities. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business
   numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Document values, evaluated prices, variances,
   commitments, tolerances, and scorecard results use exact base-10 arithmetic. Binary floating point is
   never used, and JSON payloads carry decimals as strings.
3. **Tenant-leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, every natural unique key, every composite foreign key, and every
   tenant-scoped index. No cross-tenant reference is permitted.
4. **Immutable identity.** Each owned entity has an immutable internal identifier and, where the business
   needs it, a document number unique within the legal entity, document type, and fiscal year. Identifiers
   are never reused.
5. **Global reference data.** ISO 4217 currency codes and ISO 3166 country codes are global reference
   data. Tenant-specific rates, tax codes, tolerances, approval bands, and scorecard weights always carry
   `tenant_id`.
6. **Immutability of evidence.** Approval records, issued order versions, confirmed receipts, released
   match records, published scorecards, and audit entries are immutable. A correction creates a new
   version, a reversal, or a superseding record.
7. **Dates and time.** Business dates are ISO 8601 Gregorian dates. Policy dates, validity periods, and
   schedule dates use the legal entity's calendar. A timestamp with an offset is used for decisions and
   publications.
8. **Currency.** Each document records its transaction currency, functional currency, rate, rate date, and
   rate source. Approval thresholds and budget commitments are compared in functional currency.
9. **Conformance checks.** A build is accepted when it passes the structural check for this specification,
   the contract test scenarios in §7.8, the worked examples in §4 and §5, and the reconciliation in §9.4.
10. **Degraded-mode evidence.** A record created while a peer is unavailable carries the degraded-mode
    flag, the reason, and the approver, and is reported as degraded until it is reconciled.

