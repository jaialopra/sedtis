---
module_id: SAL
module_name: Sales and Order Management
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [MDM, VAT, INV, ACR]
  optional: [MCR]
provides_to: [ACR, INV]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Sales and Order Management — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Sales and Order Management module (SAL): quotations, sales orders, price lists and promotions, tax determination handoff, availability and reservation, approval and credit control, delivery and backorders, invoicing handoff, returns and credit notes, sales agreements, and commission inputs. Baseline aligned to shared dictionary 2.0.0. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Sales and Order Management module (SAL) is the commercial order-to-cash backbone of a small or
medium enterprise. It turns a customer request into a priced quotation, a confirmed sales order, a
reserved and delivered fulfilment, and a request for a customer invoice or credit note. It gives sales,
finance, and warehouse staff one agreed record of what the customer bought, at which price and terms,
what has been delivered, what remains open, and what has been billed.

SAL is a **commercial commitment, pricing, fulfilment-coordination, and evidence** module. It does not
own the stock ledger, the general ledger, the customer master, or tax rates. Inventory (INV) owns stock
quantities, reservations as stock facts, and stock movements. Accounts Receivable (ACR) owns customer
invoices, credit notes, receivables, credit profiles, and the journal postings that reach the general
ledger (GNL). GCC VAT (VAT) owns tax rates, tax categories, place-of-supply rules, and the tax
determination. Master data (MDM) owns the customer and item records. SAL snapshots the values it needs,
coordinates the handoffs, and retains the commercial evidence.

The module is deliberately **universal for an SME**: it supports stocked goods, services, project
milestones, mixed orders, multi-currency selling, customer-specific price lists, promotional discounts,
partial delivery, backorders, sales returns, blanket sales agreements, and optional sales-commission
inputs. It is not a CRM, a warehouse-management system, a billing engine, or a tax engine.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every customer commitment is recorded once | Every quotation and order has a customer, legal entity, currency, lines, price source, owner, and status. |
| Prices and discounts are correct and authorised | Every line has a price-list source, a discount basis, a margin result, and an approval where policy requires one. |
| Tax is correct at the point of sale | Every taxable line has a VAT determination reference, a tax amount, and a snapshotted tax treatment. |
| Availability is promised honestly | Every stock line has an ATP result, a reservation reference, and a promised date that reflects the available supply. |
| Fulfilment is complete and traceable | Every delivery references its order lines; partial deliveries and backorders reconcile to the open quantity. |
| Billing follows fulfilment | Every invoice request references delivered or accepted quantities and cannot exceed the billable balance. |
| Returns are controlled | Every return is authorised, received, disposed of, and credited against the original sale. |
| The module works before its peers exist | Master-data import, a stock stub, a tax stub, and a credit stub allow standalone acceptance. |

### 1.3 In Scope

1. **Quotations.** Draft, issue, accept, expire, revise, cancel, and convert to a sales order; validity,
   version, customer acceptance evidence, and quotation register.
2. **Sales orders.** Header and lines, customer purchase-order reference, requested delivery dates,
   payment terms, ship-to address, order type, order status, holds, cancellation, closure, and change
   history.
3. **Price lists and pricing.** Customer, customer-group, channel, and general price lists; currency;
   quantity breaks; effective dates; price snapshots; price overrides.
4. **Discounts and promotions.** Line discounts, order-level discounts, promotional discounts,
   free-goods promotions, stacking and exclusivity rules, discount authority, and margin floors.
5. **Tax determination handoff.** Line-level VAT determination request to VAT, tax snapshot, tax
   recalculation before invoicing, and tax evidence.
6. **Availability and reservation.** ATP calculation from inventory availability, promise dates,
   reservation requests to INV, partial reservation, release, expiry, and substitution.
7. **Approval and credit control.** Approval routing by value, discount, and margin; segregation of
   duties; credit-limit check requests to ACR; credit exception approval.
8. **Fulfilment and delivery.** Delivery creation, release to INV, confirmation of stock issue, partial
   delivery, over-delivery tolerance, backorders, delivery cancellation, and delivery evidence.
9. **Invoicing handoff.** Invoice request to ACR from delivered or accepted quantities, billing
   progress, invoice reconciliation, and credit-note requests.
10. **Sales returns.** Return authorisation, return window, returnable quantity, receipt and
    disposition, restocking fee, return credit, exchange, and commercial credit without goods.
11. **Sales agreements.** Committed quantity or value, validity, price agreement, call-off orders,
    consumption tracking, suspension, expiry, and termination.
12. **Commission inputs.** Optional sales-representative attribution, commission basis, rate, split,
    approval, export, and reversal on return.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Stock ledger, stock valuation, warehouse transfers, picking execution | Owned by INV. SAL requests reservations and delivery release; INV owns the stock facts. |
| Customer invoices, credit notes, receivables, dunning, cash application | Owned by ACR. SAL raises invoice and credit-note requests and tracks the result. |
| Journal entries, chart of accounts, period close, trial balance | Owned by GNL. SAL posts no journals; ACR posts the sales and credit-note journals. |
| VAT rates, tax codes, place-of-supply rules, VAT returns | Owned by VAT. SAL requests a determination and snapshots the result. |
| Customer master, item master, credit profile, payment terms | Owned by MDM and ACR. SAL reads and snapshots the values it needs. |
| Commission payout, payroll, or bank payment | External to SAL. SAL produces commission inputs only. |
| CRM pipeline, lead scoring, marketing automation | Out of scope; SAL starts at the quotation. |
| User-interface layout, database schema, API protocol, infrastructure | Project-wide exclusion; SAL defines business fields, rules, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Sales Representative** | Creates quotations and orders, applies permitted prices and discounts, records the customer purchase order, and requests exceptions. |
| **Sales Manager** | Approves orders, discounts, and returns within the first approval level; reviews the order book and backorders. |
| **Sales Director** | Approves the second level and commercial exceptions above the manager's authority. |
| **Finance Director** | Approves the highest value, discount, margin, and credit exceptions; owns the commercial risk decision. |
| **Credit Controller** | Performs the credit-limit check with ACR and approves or rejects credit exceptions within delegated authority. |
| **Pricing Manager** | Maintains price lists and promotions and approves price overrides outside the published price. |
| **Fulfilment Coordinator** | Creates deliveries, requests reservations, releases deliveries to INV, and manages partial delivery and backorders. |
| **Returns Clerk** | Authorises customer returns, records receipt and disposition, and initiates the return credit. |
| **Order Administrator** | Maintains order data, applies approved changes, cancels or closes orders, and reconciles open quantities. |
| **Data Steward** | Maintains customer and item master-data quality and approves a verified manual snapshot when MDM is unavailable. |
| **Inventory System Actor (INV)** | Confirms stock issues and return receipts; owns stock quantities, reservations, and movements. |
| **Accounts Receivable System Actor (ACR)** | Issues invoices and credit notes, returns credit decisions, and posts the receivable journal. |
| **Internal Auditor** | Samples quotations, approvals, price overrides, deliveries, returns, and credit requests for evidence. |
| **Customer** | Requests an offer, accepts it, issues a purchase order, receives goods or services, and returns goods under the agreed policy. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Quotation** | A time-limited commercial offer to a customer for identified items, quantities, prices, taxes, and terms. |
| **Sales order** | The customer's accepted commitment and the company's obligation to deliver and bill under stated terms. |
| **Order line** | One item, service, or milestone on a quotation or order with quantity, unit of measure, price, discount, tax, and fulfilment data. |
| **Price list** | An effective-dated set of selling prices for a scope such as a customer, customer group, channel, or all customers. |
| **Price list entry** | One item price within a price list, optionally with a quantity break and a validity period. |
| **Promotion** | A time-bound selling rule that grants a percentage discount, an amount discount, or free goods when its eligibility condition is met. |
| **Discount** | A reduction from the list price or from the line or order net amount, expressed as a percentage or an amount. |
| **Net amount** | Line or document value after quantity, unit price, and discounts, excluding tax. |
| **Gross amount** | Net amount plus tax. |
| **ATP** | Available-to-promise: the quantity that can be promised to a customer after reservations, safety stock, and expected incoming supply are considered. |
| **Reservation** | A request to INV to hold a quantity of stock for a specific order line and need date. |
| **Delivery** | The commercial record of goods or services handed to the customer, referencing the order lines and quantities fulfilled. |
| **Partial delivery** | A delivery of less than the open order quantity, leaving a remainder to be delivered later or closed. |
| **Backorder** | The undelivered remainder of an order line that remains a live commitment with a promised date and an expiry policy. |
| **Return authorisation** | The approved permission for a customer to return identified quantities from a delivery, with a reason and disposition. |
| **Credit note request** | A request to ACR to issue a customer credit note for a return, price correction, or commercial credit. |
| **Sales agreement** | A framework contract with a customer for committed quantities or value over a period, released through call-off orders. |
| **Call-off** | A sales order released against a sales agreement, consuming the agreement's committed quantity or value. |
| **Approval level** | The authority tier required for an order, discount, margin, return, or credit exception, determined by configured thresholds. |
| **Credit exposure** | The customer's current receivable plus open order commitments, compared with the approved credit limit. |
| **Commission input** | The calculated sales-representative commission basis, rate, amount, and split handed to an external payout process. |
| **Price snapshot** | The immutable record of the list price, unit price, discount, promotion, and price source used when an order was confirmed. |
| **Tax determination** | The VAT result for a line: tax treatment, tax category, rate, tax amount, place of supply, and rule version. |
| **Fulfilment type** | The way a line is fulfilled: stocked goods, a service, or a project milestone. |
| **Change history** | The append-only record of each approved change to a confirmed order, with before and after values, actor, reason, and approval. |

---

## 2. Domain Model

### 2.1 Owned Entities

SAL owns quotations, quotation lines, sales orders, order lines, deliveries, delivery lines, return
authorisations, return lines, credit-note requests, price lists, price-list entries, promotions, sales
agreements, order changes, approval records, and commission inputs. It does not own stock, customer
invoices, credit notes, journals, customer master data, item master data, credit profiles, or tax
rates.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and of every tenant-scoped unique key, foreign key, and index. Every money, rate,
percentage, quantity, and duration is an exact decimal equivalent to Java `BigDecimal`, stored as
PostgreSQL `NUMERIC`; binary floating point is not used. JSON decimals are serialised as strings.

#### 2.1.1 Quotation

```json
{
  "name": "Quotation",
  "description": "A time-limited commercial offer to a customer, with priced lines and an acceptance state.",
  "identity": ["tenant_id", "quotation_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "quotation_date", "type": "date", "required": true},
    {"name": "valid_until", "type": "date", "required": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": false},
    {"name": "sales_rep_id", "type": "uuid", "required": true},
    {"name": "customer_po_reference", "type": "string(60)", "required": false},
    {"name": "status", "type": "enum(Draft|Issued|Accepted|Converted|Expired|Cancelled)", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "subtotal", "type": "money", "required": true},
    {"name": "discount_total", "type": "money", "required": true},
    {"name": "order_discount_percent", "type": "percentage", "required": false},
    {"name": "order_discount_total", "type": "money", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "tax_total", "type": "money", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "converted_order_id", "type": "ref(SalesOrder)", "required": false},
    {"name": "lines", "type": "array(QuotationLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "valid_until is on or after quotation_date",
    "subtotal = SUM(lines.list_amount.amount)",
    "discount_total = SUM(lines.discount_amount.amount)",
    "order_discount_total = SUM(lines.order_discount_allocated.amount)",
    "net_total = subtotal - discount_total",
    "tax_total = SUM(lines.tax_amount.amount)",
    "gross_total = net_total + tax_total",
    "a Converted quotation has exactly one converted_order_id",
    "an Issued, Accepted, Converted, Expired, or Cancelled quotation is not edited; a revision creates a new version"
  ],
  "lifecycle": "SAL-SM-001"
}
```

#### 2.1.2 QuotationLine

```json
{
  "name": "QuotationLine",
  "description": "One priced item, service, or milestone on a quotation.",
  "identity": ["tenant_id", "quotation_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "quotation_id", "type": "ref(Quotation)", "required": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "fulfilment_type", "type": "enum(STOCK|SERVICE|MILESTONE)", "required": true},
    {"name": "quantity", "type": "decimal(18,4)", "required": true},
    {"name": "list_price", "type": "money", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "price_adjustment_amount", "type": "money", "required": true},
    {"name": "discount_percent", "type": "percentage", "required": false},
    {"name": "line_discount_amount", "type": "money", "required": true},
    {"name": "promotion_discount_amount", "type": "money", "required": true},
    {"name": "order_discount_allocated", "type": "money", "required": true},
    {"name": "discount_amount", "type": "money", "required": true},
    {"name": "list_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_determination_id", "type": "string(64)", "required": false},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "price_source", "type": "enum(PRICE_LIST|CUSTOMER_AGREEMENT|MANUAL_OVERRIDE|PROMOTION)", "required": true},
    {"name": "standard_cost", "type": "money", "required": false},
    {"name": "margin_percent", "type": "percentage", "required": false},
    {"name": "margin_floor", "type": "percentage", "required": false},
    {"name": "margin_override_reason", "type": "string(500)", "required": false},
    {"name": "margin_override_by", "type": "uuid", "required": false},
    {"name": "warehouse_id", "type": "uuid", "required": false},
    {"name": "promised_date", "type": "date", "required": false}
  ],
  "invariants": [
    "quantity > 0",
    "list_amount = quantity * list_price",
    "price_adjustment_amount = (list_price - unit_price) * quantity",
    "discount_amount = price_adjustment_amount + line_discount_amount + promotion_discount_amount + order_discount_allocated",
    "discount_amount <= list_amount",
    "net_amount = list_amount - discount_amount",
    "gross_amount = net_amount + tax_amount",
    "discount_percent applies only to the line discount and is between 0 and 100 when present",
    "margin_percent = (net_amount / quantity - standard_cost) / (net_amount / quantity) * 100 when standard_cost is present"
  ]
}
```

#### 2.1.3 SalesOrder

```json
{
  "name": "SalesOrder",
  "description": "The customer's confirmed commercial commitment, with delivery and billing progress.",
  "identity": ["tenant_id", "order_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "quotation_id", "type": "ref(Quotation)", "required": false},
    {"name": "agreement_id", "type": "ref(SalesAgreement)", "required": false},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "order_date", "type": "date", "required": true},
    {"name": "requested_delivery_date", "type": "date", "required": true},
    {"name": "payment_term_id", "type": "uuid", "required": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": false},
    {"name": "sales_rep_id", "type": "uuid", "required": true},
    {"name": "customer_po_reference", "type": "string(60)", "required": false},
    {"name": "customer_po_date", "type": "date", "required": false},
    {"name": "ship_to_address", "type": "string(500)", "required": true},
    {"name": "status", "type": "enum(Draft|PendingApproval|Approved|OnHold|PartiallyDelivered|Delivered|Closed|Cancelled)", "required": true},
    {"name": "delivery_status", "type": "enum(NotStarted|PartiallyDelivered|Delivered)", "required": true},
    {"name": "billing_status", "type": "enum(NotBilled|PartiallyBilled|Billed)", "required": true},
    {"name": "reservation_status", "type": "enum(NONE|PARTIAL|RESERVED|RELEASED|EXPIRED)", "required": true},
    {"name": "credit_check_id", "type": "string(64)", "required": false},
    {"name": "version", "type": "int", "required": true},
    {"name": "subtotal", "type": "money", "required": true},
    {"name": "discount_total", "type": "money", "required": true},
    {"name": "order_discount_percent", "type": "percentage", "required": false},
    {"name": "order_discount_total", "type": "money", "required": true},
    {"name": "net_total", "type": "money", "required": true},
    {"name": "tax_total", "type": "money", "required": true},
    {"name": "gross_total", "type": "money", "required": true},
    {"name": "closed_reason", "type": "string(500)", "required": false},
    {"name": "cancellation_reason", "type": "string(500)", "required": false},
    {"name": "lines", "type": "array(SalesOrderLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "net_total = subtotal - discount_total",
    "gross_total = net_total + tax_total",
    "subtotal = SUM(lines.list_amount.amount)",
    "discount_total = SUM(lines.discount_amount.amount)",
    "order_discount_total = SUM(lines.order_discount_allocated.amount)",
    "tax_total = SUM(lines.tax_amount.amount)",
    "status is Approved or later only when an approved ApprovalRecord exists or approval is not required",
    "delivery_status and billing_status agree with the sum of confirmed deliveries and issued invoices",
    "a Closed or Cancelled order is immutable"
  ],
  "lifecycle": "SAL-SM-002"
}
```

#### 2.1.4 SalesOrderLine

```json
{
  "name": "SalesOrderLine",
  "description": "One ordered item, service, or milestone with its price, tax, reservation, delivery, return, and billing progress.",
  "identity": ["tenant_id", "order_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "fulfilment_type", "type": "enum(STOCK|SERVICE|MILESTONE)", "required": true},
    {"name": "quantity", "type": "decimal(18,4)", "required": true},
    {"name": "cancelled_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "delivered_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "returned_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "replacement_return_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "reserved_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "invoiced_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "credited_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "backorder_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "list_price", "type": "money", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "price_adjustment_amount", "type": "money", "required": true},
    {"name": "discount_percent", "type": "percentage", "required": false},
    {"name": "line_discount_amount", "type": "money", "required": true},
    {"name": "promotion_discount_amount", "type": "money", "required": true},
    {"name": "order_discount_allocated", "type": "money", "required": true},
    {"name": "discount_amount", "type": "money", "required": true},
    {"name": "promotion_id", "type": "ref(Promotion)", "required": false},
    {"name": "standard_cost", "type": "money", "required": false},
    {"name": "margin_percent", "type": "percentage", "required": false},
    {"name": "margin_floor", "type": "percentage", "required": false},
    {"name": "margin_override_reason", "type": "string(500)", "required": false},
    {"name": "margin_override_by", "type": "uuid", "required": false},
    {"name": "list_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_determination_id", "type": "string(64)", "required": false},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "warehouse_id", "type": "uuid", "required": false},
    {"name": "promised_date", "type": "date", "required": false},
    {"name": "line_status", "type": "enum(OPEN|RESERVED|PARTIALLY_DELIVERED|DELIVERED|CLOSED|CANCELLED)", "required": true}
  ],
  "invariants": [
    "delivered_quantity + cancelled_quantity <= quantity",
    "returned_quantity <= delivered_quantity",
    "replacement_return_quantity <= returned_quantity",
    "invoiced_quantity <= delivered_quantity for a STOCK line and <= quantity for SERVICE or MILESTONE",
    "credited_quantity <= invoiced_quantity",
    "reserved_quantity <= quantity - delivered_quantity - cancelled_quantity + replacement_return_quantity",
    "backorder_quantity = quantity - cancelled_quantity - delivered_quantity + replacement_return_quantity when a replacement is required",
    "price_adjustment_amount = (list_price - unit_price) * quantity",
    "discount_amount = price_adjustment_amount + line_discount_amount + promotion_discount_amount + order_discount_allocated",
    "discount_amount <= list_amount",
    "net_amount = list_amount - discount_amount and gross_amount = net_amount + tax_amount",
    "margin_percent = (net_amount / quantity - standard_cost) / (net_amount / quantity) * 100 when standard_cost is present",
    "a DELIVERED or CLOSED line keeps its price and tax snapshot"
  ]
}
```

#### 2.1.5 Delivery

```json
{
  "name": "Delivery",
  "description": "The commercial record of goods or services handed to the customer, released to inventory for stock issue.",
  "identity": ["tenant_id", "delivery_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "delivery_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "delivery_date", "type": "date", "required": true},
    {"name": "warehouse_id", "type": "uuid", "required": true},
    {"name": "ship_to_address", "type": "string(500)", "required": true},
    {"name": "status", "type": "enum(Draft|Ready|Released|Confirmed|Failed|Cancelled)", "required": true},
    {"name": "inventory_release_id", "type": "string(64)", "required": false},
    {"name": "confirmed_at", "type": "datetime", "required": false},
    {"name": "failure_reason", "type": "string(500)", "required": false},
    {"name": "cancellation_reason", "type": "string(500)", "required": false},
    {"name": "lines", "type": "array(DeliveryLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "every delivery line references a line of the same order",
    "a Confirmed delivery has an inventory_release_id and confirmed_at",
    "the sum of confirmed delivery quantities never exceeds the open order quantity plus the configured over-delivery tolerance",
    "a Confirmed or Cancelled delivery is immutable"
  ],
  "lifecycle": "SAL-SM-003"
}
```

#### 2.1.6 DeliveryLine

```json
{
  "name": "DeliveryLine",
  "description": "One order line quantity included in a delivery, with the inventory movement reference.",
  "identity": ["tenant_id", "delivery_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "delivery_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "delivery_id", "type": "ref(Delivery)", "required": true},
    {"name": "order_line_id", "type": "ref(SalesOrderLine)", "required": true},
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "quantity", "type": "decimal(18,4)", "required": true},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "confirmed_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "inventory_movement_id", "type": "string(64)", "required": false},
    {"name": "serial_batch_reference", "type": "string(120)", "required": false}
  ],
  "invariants": [
    "quantity > 0",
    "confirmed_quantity is zero before confirmation and equals quantity after confirmation",
    "for a Confirmed delivery, every line has an inventory_movement_id for a STOCK item"
  ]
}
```

#### 2.1.7 ReturnAuthorization

```json
{
  "name": "ReturnAuthorization",
  "description": "The approved permission for a customer to return quantities from a delivery, with reason and disposition.",
  "identity": ["tenant_id", "return_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "delivery_id", "type": "ref(Delivery)", "required": true},
    {"name": "invoice_id", "type": "string(64)", "required": false},
    {"name": "request_date", "type": "date", "required": true},
    {"name": "return_window_end", "type": "date", "required": true},
    {"name": "reason_code", "type": "enum(DAMAGED|DEFECTIVE|WRONG_ITEM|NOT_AS_DESCRIBED|LATE_DELIVERY|COMMERCIAL_CREDIT|OTHER)", "required": true},
    {"name": "reason_text", "type": "string(500)", "required": true},
    {"name": "inspection_warehouse_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Requested|Approved|Rejected|Received|Credited|Closed|Cancelled)", "required": true},
    {"name": "credit_note_request_id", "type": "ref(CreditNoteRequest)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "lines", "type": "array(ReturnLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "request_date is not later than return_window_end",
    "an Approved return has approved_by",
    "every return line references a delivery line of delivery_id",
    "a Credited return has a credit_note_request_id",
    "a Rejected or Cancelled return has no received quantity"
  ],
  "lifecycle": "SAL-SM-004"
}
```

#### 2.1.8 ReturnLine

```json
{
  "name": "ReturnLine",
  "description": "One returned quantity, its disposition, and the credit calculated from the original sale.",
  "identity": ["tenant_id", "return_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "return_id", "type": "ref(ReturnAuthorization)", "required": true},
    {"name": "delivery_line_id", "type": "ref(DeliveryLine)", "required": true},
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "quantity_requested", "type": "decimal(18,4)", "required": true},
    {"name": "quantity_received", "type": "decimal(18,4)", "required": true},
    {"name": "quantity_credited", "type": "decimal(18,4)", "required": true},
    {"name": "disposition", "type": "enum(RESTOCK|SCRAP|REPAIR|QUARANTINE)", "required": true},
    {"name": "replacement_required", "type": "bool", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "restocking_fee", "type": "money", "required": true},
    {"name": "net_credit", "type": "money", "required": true},
    {"name": "tax_credit", "type": "money", "required": true},
    {"name": "gross_credit", "type": "money", "required": true}
  ],
  "invariants": [
    "quantity_requested > 0",
    "quantity_received <= quantity_requested",
    "quantity_credited <= quantity_received",
    "net_credit = quantity_credited * unit_price - restocking_fee",
    "gross_credit = net_credit + tax_credit"
  ]
}
```

#### 2.1.9 CreditNoteRequest

```json
{
  "name": "CreditNoteRequest",
  "description": "A request to ACR to issue a customer credit note for a return, price correction, or commercial credit.",
  "identity": ["tenant_id", "credit_note_request_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "credit_note_request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "return_id", "type": "ref(ReturnAuthorization)", "required": false},
    {"name": "invoice_id", "type": "string(64)", "required": false},
    {"name": "reason", "type": "enum(RETURN|PRICE_CORRECTION|COMMERCIAL_CREDIT|TAX_CORRECTION|OTHER)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Requested|Submitted|Issued|Failed|Cancelled)", "required": true},
    {"name": "ar_credit_note_id", "type": "string(64)", "required": false},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "failure_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "gross_amount = net_amount + tax_amount",
    "one active request per return",
    "an Issued request is immutable and has an ar_credit_note_id",
    "a Failed request is retried with the same document_number and a new attempt reference"
  ],
  "lifecycle": "SAL-SM-005"
}
```

#### 2.1.10 PriceList

```json
{
  "name": "PriceList",
  "description": "An effective-dated set of selling prices for a customer, customer group, channel, or all customers.",
  "identity": ["tenant_id", "price_list_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "scope", "type": "enum(CUSTOMER|CUSTOMER_GROUP|CHANNEL|GENERAL)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": false},
    {"name": "customer_group", "type": "string(60)", "required": false},
    {"name": "channel", "type": "string(60)", "required": false},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "priority", "type": "int", "required": true},
    {"name": "includes_tax", "type": "bool", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|EXPIRED)", "required": true},
    {"name": "entries", "type": "array(PriceListEntry)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "valid_to is on or after valid_from when present",
    "the scope field matching the scope value is present and the other scope fields are absent",
    "two ACTIVE lists with the same scope value, currency, and priority do not overlap in date",
    "an entry currency equals the price-list currency",
    "an ACTIVE list has at least one ACTIVE entry"
  ]
}
```

#### 2.1.11 PriceListEntry

```json
{
  "name": "PriceListEntry",
  "description": "One item price in a price list, optionally restricted by quantity break, unit of measure, and period.",
  "identity": ["tenant_id", "price_list_entry_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_entry_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": true},
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "min_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "unit_price", "type": "money", "required": true},
    {"name": "discount_percent", "type": "percentage", "required": false},
    {"name": "valid_from", "type": "date", "required": false},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(ACTIVE|SUSPENDED|EXPIRED)", "required": true}
  ],
  "invariants": [
    "min_quantity > 0",
    "unit_price is zero or positive",
    "one entry per price list, item, unit of measure, and minimum quantity",
    "the most specific quantity break that does not exceed the ordered quantity applies"
  ]
}
```

#### 2.1.12 Promotion

```json
{
  "name": "Promotion",
  "description": "A time-bound selling rule that grants a discount or free goods when its eligibility condition is met.",
  "identity": ["tenant_id", "promotion_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "promotion_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "promotion_type", "type": "enum(PERCENT_OFF|AMOUNT_OFF|FREE_GOODS|THRESHOLD)", "required": true},
    {"name": "scope", "type": "enum(ITEM|ITEM_GROUP|ORDER)", "required": true},
    {"name": "eligibility_condition", "type": "string(500)", "required": true},
    {"name": "discount_percent", "type": "percentage", "required": false},
    {"name": "discount_amount", "type": "money", "required": false},
    {"name": "free_item_id", "type": "uuid", "required": false},
    {"name": "free_quantity", "type": "decimal(18,4)", "required": false},
    {"name": "min_order_amount", "type": "money", "required": false},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "stacking_policy", "type": "enum(STACKABLE|EXCLUSIVE|BEST_ONLY)", "required": true},
    {"name": "priority", "type": "int", "required": true},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|SUSPENDED|EXPIRED)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "end_date is on or after start_date",
    "discount_percent is between 0 and 100 when present",
    "a FREE_GOODS promotion has free_item_id and free_quantity",
    "an ACTIVE promotion has approved_by",
    "an EXCLUSIVE promotion is never combined with another promotion on the same line"
  ]
}
```

#### 2.1.13 SalesAgreement

```json
{
  "name": "SalesAgreement",
  "description": "A framework contract with committed quantity or value over a period, released through call-off orders.",
  "identity": ["tenant_id", "agreement_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "agreement_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "committed_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "committed_value", "type": "money", "required": true},
    {"name": "consumed_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "consumed_value", "type": "money", "required": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": false},
    {"name": "items", "type": "array(object)", "required": true,
     "description": "Each item has item_id, committed_quantity, and agreed_price."},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Expired|Terminated)", "required": true},
    {"name": "renewal_option", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "end_date is on or after start_date",
    "consumed_quantity <= committed_quantity",
    "consumed_value <= committed_value",
    "a call-off is accepted only when status is Active and the call-off date is within the validity",
    "the sum of item committed quantities equals committed_quantity"
  ],
  "lifecycle": "SAL-SM-006"
}
```

#### 2.1.14 SalesOrderChange

```json
{
  "name": "SalesOrderChange",
  "description": "An append-only record of one approved or proposed change to a confirmed sales order.",
  "identity": ["tenant_id", "change_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "change_number", "type": "int", "required": true},
    {"name": "change_type", "type": "enum(QUANTITY|PRICE|DISCOUNT|DELIVERY_DATE|CUSTOMER_PO|ADDRESS|OTHER)", "required": true},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "before_snapshot", "type": "object", "required": true},
    {"name": "after_snapshot", "type": "object", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approval_required", "type": "bool", "required": true},
    {"name": "applied", "type": "bool", "required": true},
    {"name": "changed_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "change_number is sequential per order",
    "before_snapshot and after_snapshot are retained unchanged",
    "an approved change is applied at most once",
    "a change that reduces quantity below delivered or invoiced quantity is rejected"
  ]
}
```

#### 2.1.15 ApprovalRecord

```json
{
  "name": "ApprovalRecord",
  "description": "The evidence of one approval decision for an order, quotation, return, credit, price override, or credit exception.",
  "identity": ["tenant_id", "approval_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_type", "type": "enum(QUOTATION|SALES_ORDER|RETURN|CREDIT_NOTE|PRICE_OVERRIDE|CREDIT_EXCEPTION)", "required": true},
    {"name": "document_id", "type": "uuid", "required": true},
    {"name": "level", "type": "int", "required": true},
    {"name": "required_role", "type": "string(60)", "required": true},
    {"name": "approval_basis_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Pending|Approved|Rejected|Withdrawn|Expired)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "decided_by", "type": "uuid", "required": false},
    {"name": "decided_at", "type": "datetime", "required": false},
    {"name": "reason", "type": "string(500)", "required": false},
    {"name": "expires_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "decided_by is different from requested_by",
    "an Approved or Rejected record has decided_by and decided_at",
    "an Approved record is immutable",
    "the level sequence is completed from the lowest required level upward"
  ],
  "lifecycle": "SAL-SM-007"
}
```

#### 2.1.16 CommissionInput

```json
{
  "name": "CommissionInput",
  "description": "The calculated commission basis, rate, amount, and split for one order line and sales representative.",
  "identity": ["tenant_id", "commission_input_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "commission_input_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "order_id", "type": "ref(SalesOrder)", "required": true},
    {"name": "order_line_id", "type": "ref(SalesOrderLine)", "required": true},
    {"name": "sales_rep_id", "type": "uuid", "required": true},
    {"name": "basis_type", "type": "enum(INVOICED|COLLECTED|BOOKED)", "required": true},
    {"name": "basis_amount", "type": "money", "required": true},
    {"name": "commission_rate", "type": "percentage", "required": true},
    {"name": "commission_amount", "type": "money", "required": true},
    {"name": "split_percent", "type": "percentage", "required": true},
    {"name": "status", "type": "enum(DRAFT|CALCULATED|APPROVED|EXPORTED|REVERSED)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "export_reference", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "basis_amount is zero or positive",
    "commission_amount = basis_amount * commission_rate",
    "split_percent is between 0 and 100",
    "a REVERSED input negates the original commission_amount",
    "an EXPORTED input is not recalculated; a correction creates a new input"
  ]
}
```

### 2.2 External Entity Views

SAL relies on the following local views of data owned by other modules. Each view states the fields SAL
uses, the owner, freshness, and the fallback when the data is unavailable. SAL never writes the owned
data; it snapshots the values needed for commercial evidence.

```json
{
  "name": "CustomerView",
  "owner": "Master data (MDM)",
  "purpose": "Identify the customer, its currency, tax status, payment terms, and selling scope.",
  "fields": [
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true},
    {"name": "default_currency", "type": "string(3)", "required": true},
    {"name": "payment_term_id", "type": "uuid", "required": true},
    {"name": "price_list_id", "type": "uuid", "required": false},
    {"name": "tax_registration_number", "type": "string(40)", "required": false},
    {"name": "tax_category", "type": "string(40)", "required": true},
    {"name": "sales_rep_id", "type": "uuid", "required": false},
    {"name": "billing_address", "type": "object", "required": true},
    {"name": "ship_to_addresses", "type": "array(object)", "required": false}
  ],
  "freshness": "Read when a quotation or order is created; the order keeps an immutable snapshot of the billing name, tax number, tax category, currency, payment terms, and addresses.",
  "fallback": "If MDM is unavailable, an approved manual customer snapshot may be used and is marked UNVERIFIED; the order cannot be confirmed until a verified snapshot is available unless a Finance Director override is recorded."
}
```

```json
{
  "name": "ItemView",
  "owner": "Master data (MDM)",
  "purpose": "Identify the item or service, its unit of measure, fulfilment type, and default tax category.",
  "fields": [
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "sku", "type": "string(60)", "required": true},
    {"name": "description", "type": "string(500)", "required": true},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "item_type", "type": "enum(STOCK|SERVICE)", "required": true},
    {"name": "tax_category", "type": "string(40)", "required": true},
    {"name": "default_price", "type": "money", "required": false},
    {"name": "standard_cost", "type": "money", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Read when a line is added; the order line keeps the description, unit of measure, fulfilment type, and tax category used at confirmation.",
  "fallback": "If MDM is unavailable, an approved manual item snapshot may be used and is marked UNVERIFIED; a blocked item is always rejected."
}
```

```json
{
  "name": "InventoryAvailabilityView",
  "owner": "Inventory (INV)",
  "purpose": "Calculate ATP and confirm a reservation for a stock item at a warehouse.",
  "fields": [
    {"name": "item_id", "type": "uuid", "required": true},
    {"name": "warehouse_id", "type": "uuid", "required": true},
    {"name": "on_hand_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "reserved_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "safety_stock_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "incoming_quantity", "type": "decimal(18,4)", "required": true},
    {"name": "incoming_date", "type": "date", "required": false},
    {"name": "uom", "type": "string(10)", "required": true},
    {"name": "as_of", "type": "datetime", "required": true}
  ],
  "freshness": "Read in real time before a reservation; a reservation is valid only for the quantity and need date confirmed by INV.",
  "fallback": "If INV is unavailable, stock lines cannot be reserved or confirmed; service and milestone lines continue, and the shortage is recorded as an open availability case."
}
```

```json
{
  "name": "CreditProfileView",
  "owner": "Accounts Receivable (ACR)",
  "purpose": "Evaluate customer credit exposure against the approved limit before order confirmation.",
  "fields": [
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "credit_limit", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "current_exposure", "type": "money", "required": true},
    {"name": "open_order_exposure", "type": "money", "required": false},
    {"name": "overdue_amount", "type": "money", "required": true},
    {"name": "payment_behavior", "type": "enum(GOOD|WATCH|POOR|UNRATED)", "required": true},
    {"name": "status", "type": "enum(ACTIVE|SUSPENDED|BLOCKED)", "required": true},
    {"name": "last_reviewed_at", "type": "datetime", "required": false}
  ],
  "freshness": "Read at each credit check; the decision and the exposure snapshot are stored on the check result.",
  "fallback": "If ACR is unavailable, the check is UNKNOWN; when the configured credit policy requires a check, the order remains PendingApproval until a result is available or a recorded Finance Director override is approved."
}
```

```json
{
  "name": "TaxDeterminationView",
  "owner": "GCC VAT (VAT)",
  "purpose": "Provide the tax treatment, rate, place of supply, and tax amount for a sales line.",
  "fields": [
    {"name": "determination_id", "type": "string(64)", "required": true},
    {"name": "tax_category", "type": "string(40)", "required": true},
    {"name": "tax_treatment", "type": "string(60)", "required": true},
    {"name": "place_of_supply", "type": "string(60)", "required": true},
    {"name": "tax_rate", "type": "percentage", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "rule_version", "type": "string(40)", "required": true},
    {"name": "determined_at", "type": "datetime", "required": true}
  ],
  "freshness": "Requested per line before confirmation and again before an invoice request when the line or date changes.",
  "fallback": "If VAT is unavailable, taxable lines cannot be confirmed; the quotation may retain a PENDING tax marker and a zero tax amount, and the order is blocked until a determination is returned."
}
```

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency (MCR)",
  "purpose": "Convert a transaction-currency amount to the functional currency for approval and credit thresholds.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "rate_type", "type": "string(40)", "required": true},
    {"name": "effective_date", "type": "date", "required": true}
  ],
  "freshness": "Read when an approval or credit threshold is evaluated; the rate and rate date are stored on the decision.",
  "fallback": "If MCR is unavailable, the actor may enter a documented manual rate; the order is marked MANUAL_RATE and the approval evidence includes the rate source."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| Quotation → QuotationLine | 1 : 1..n | A quotation has at least one line; lines belong to one quotation. |
| Quotation → SalesOrder | 0..1 : 1 | A quotation converts at most once; an order may originate from zero or one quotation. |
| SalesOrder → SalesOrderLine | 1 : 1..n | An order has at least one line; lines carry delivery, return, and billing progress. |
| SalesOrder → Delivery | 1 : 0..n | An order may be delivered in several deliveries. |
| Delivery → DeliveryLine | 1 : 1..n | Every delivery line references one order line. |
| SalesOrderLine → DeliveryLine | 1 : 0..n | A line may be delivered across several deliveries, never beyond its open quantity. |
| DeliveryLine → ReturnLine | 1 : 0..n | Returns are always traceable to a delivered quantity. |
| ReturnAuthorization → ReturnLine | 1 : 1..n | An authorisation has at least one return line. |
| ReturnAuthorization → CreditNoteRequest | 0..1 : 1 | A return may produce one active credit-note request. |
| SalesOrder → ApprovalRecord | 1 : 0..n | An order accumulates one record per approval level. |
| SalesOrder → SalesOrderChange | 1 : 0..n | Every applied change is retained. |
| SalesAgreement → SalesOrder | 1 : 0..n | Call-off orders consume the agreement. |
| PriceList → PriceListEntry | 1 : 1..n | A price list has at least one item price. |
| Promotion → SalesOrderLine | 1 : 0..n | A line records the promotion that was applied, if any. |
| SalesOrderLine → CommissionInput | 1 : 0..n | A line may produce one or more commission inputs for split attribution. |

### 2.4 State Machines and Lifecycles

#### SAL-SM-001 — Quotation lifecycle

| State | Meaning |
|---|---|
| Draft | The offer is being prepared and may change freely. |
| Issued | The offer has been sent to the customer and is valid until its expiry date. |
| Accepted | The customer has accepted the offer; no further price or term change is allowed. |
| Converted | A sales order has been created from the accepted offer; terminal. |
| Expired | The validity date passed before acceptance; terminal. |
| Cancelled | The offer was withdrawn by the seller; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Issue | At least one priced line; validity date present | Issued | Issue timestamp and version stored |
| Issued | Record acceptance | Acceptance evidence present; not expired | Accepted | Acceptance evidence stored |
| Issued | Expire | Validity date passed | Expired | Expiry recorded |
| Issued | Cancel | No acceptance | Cancelled | Reason stored |
| Accepted | Convert | Approval not required or already approved | Converted | Order created; quotation linked |
| Accepted | Cancel | No order created | Cancelled | Reason stored |
| Draft | Cancel | None | Cancelled | Reason stored |

#### SAL-SM-002 — Sales order lifecycle

| State | Meaning |
|---|---|
| Draft | The order is being prepared and is not a commitment. |
| PendingApproval | The order is submitted and awaits approval or credit clearance. |
| Approved | The order is a commitment and may be reserved, delivered, and billed. |
| OnHold | Fulfilment and billing are paused by an authorised actor. |
| PartiallyDelivered | At least one delivery is confirmed and an open quantity remains. |
| Delivered | All ordered quantities are delivered or accepted; billing may remain open. |
| Closed | The order is complete or its remainder was formally waived; terminal. |
| Cancelled | The order was cancelled before delivery; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Mandatory fields, pricing, tax, and credit preconditions pass | PendingApproval | Approval request raised |
| Draft | Submit with no approval or credit requirement | Mandatory fields and pricing pass; approval and credit checks are not required | Approved | Price, tax, and term snapshots fixed; reservation may start |
| PendingApproval | Approve | Required approval levels complete; credit cleared | Approved | Approval evidence stored; reservation may start |
| PendingApproval | Reject | Approver rejects | Draft | Rejection reason stored |
| PendingApproval | Cancel | No delivery or invoice exists | Cancelled | Reason stored |
| Approved | First delivery confirmed | Delivery confirmed by INV | PartiallyDelivered | Delivered quantity updated |
| Approved | Full delivery confirmed | All quantities delivered in one delivery | Delivered | Delivery status complete |
| PartiallyDelivered | Further delivery confirmed | Delivery confirmed and an open quantity remains | PartiallyDelivered | Progress updated |
| PartiallyDelivered | Final delivery confirmed | No open delivery quantity remains | Delivered | Delivery status complete |
| Approved, PartiallyDelivered | Place on hold | Authorised actor and reason | OnHold | Reservation and fulfilment paused |
| OnHold | Resume | Hold reason resolved | Approved or PartiallyDelivered | Prior progress restored |
| Delivered | Close | Billing complete or remainder waived with approval | Closed | Closure evidence stored |
| Approved | Close | Remainder waived with approval; no delivery exists | Closed | Waiver evidence stored |
| Approved | Cancel | No delivery or invoice exists | Cancelled | Cancellation evidence stored |

#### SAL-SM-003 — Delivery lifecycle

| State | Meaning |
|---|---|
| Draft | The delivery is being prepared from open order lines. |
| Ready | Quantities, warehouse, address, and dates are complete. |
| Released | The release request has been sent to INV and is awaiting confirmation. |
| Confirmed | INV confirmed the stock issue or service acceptance; terminal for the delivery. |
| Failed | INV rejected the release or confirmation; the delivery may be corrected and retried. |
| Cancelled | The delivery was cancelled before confirmation; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Mark ready | All lines have a quantity and warehouse | Ready | Readiness evidence stored |
| Ready | Release | Order approved; reservation available or override approved | Released | Release request emitted |
| Released | Confirm | INV confirms stock issue | Confirmed | Order quantities updated; delivery event published |
| Released | Fail | INV rejects the release | Failed | Failure reason stored; quantities unchanged |
| Failed | Retry | Cause corrected | Released | New release attempt reference stored |
| Draft, Ready | Cancel | No confirmation exists | Cancelled | Reason stored |

#### SAL-SM-004 — Return authorisation lifecycle

| State | Meaning |
|---|---|
| Requested | The customer return request is recorded and awaits a decision. |
| Approved | The return is authorised but goods are not yet received. |
| Rejected | The return was refused; terminal. |
| Received | Goods are received and inspected; disposition is recorded. |
| Credited | A credit-note request has been issued; terminal after closure. |
| Closed | The return is complete with no further credit; terminal. |
| Cancelled | The authorisation was withdrawn before receipt; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Approve | Quantity within returnable balance and return window | Approved | Approval evidence stored |
| Requested | Reject | Reason recorded | Rejected | Rejection evidence stored |
| Approved | Receive | INV confirms receipt | Received | Received quantity and disposition stored |
| Approved | Cancel | Nothing received | Cancelled | Reason stored |
| Received | Request credit | Credit amount and tax determined | Credited | Credit-note request raised |
| Received | Close | No credit is due | Closed | Closure reason stored |

#### SAL-SM-005 — Credit-note request lifecycle

| State | Meaning |
|---|---|
| Requested | The request is prepared. |
| Submitted | The request has been sent to ACR and awaits a result. |
| Issued | ACR issued the credit note; terminal. |
| Failed | ACR rejected the request; a corrected retry is allowed. |
| Cancelled | The request was withdrawn before issue; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Submit | Amounts and source document complete | Submitted | Request sent with idempotency key |
| Submitted | Confirm issue | ACR returns a credit-note reference | Issued | Credit-note reference and posting date stored |
| Submitted | Fail | ACR returns a business rejection | Failed | Failure reason stored |
| Failed | Retry | Cause corrected | Submitted | Same document number, new attempt reference |
| Requested, Failed | Cancel | No credit note issued | Cancelled | Reason stored |

#### SAL-SM-006 — Sales agreement lifecycle

| State | Meaning |
|---|---|
| Draft | The agreement is being negotiated. |
| Active | Call-off orders may consume the commitment. |
| Suspended | Call-off orders are blocked temporarily. |
| Expired | The end date passed; terminal. |
| Terminated | The agreement was ended early; terminal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Activate | Committed quantity or value, period, and price basis present | Active | Activation evidence stored |
| Active | Suspend | Authorised reason | Suspended | Suspension reason stored |
| Suspended | Reinstate | Cause resolved and still in period | Active | Reinstatement evidence stored |
| Active, Suspended | Expire | End date passed | Expired | Expiry recorded |
| Active, Suspended | Terminate | Authorised termination | Terminated | Termination evidence stored |

#### SAL-SM-007 — Approval record lifecycle

| State | Meaning |
|---|---|
| Pending | The approval is requested and awaiting a decision. |
| Approved | The required authority approved the item. |
| Rejected | The required authority rejected the item. |
| Withdrawn | The requester withdrew the approval before a decision. |
| Expired | The approval request expired without a decision. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Pending | Approve | Actor holds the required role and is not the requester | Approved | Decision evidence stored |
| Pending | Reject | Actor holds the required role | Rejected | Reason stored |
| Pending | Withdraw | Requester withdraws | Withdrawn | Withdrawal stored |
| Pending | Expire | Expiry time passed | Expired | Expiry stored |

### 2.5 Key Invariants

1. Every tenant-scoped record has an immutable `tenant_id` as the leading key component; a record from
   one tenant is never visible to another tenant.
2. `net_total = subtotal - discount_total` and `gross_total = net_total + tax_total` on every quotation
   and order.
3. A line's `net_amount + tax_amount = gross_amount` and the sum of line amounts equals the document
   totals, subject only to the stated rounding residual rule.
4. Delivered quantity plus cancelled quantity never exceeds ordered quantity on an order line.
5. Returned quantity never exceeds delivered quantity; credited quantity never exceeds invoiced quantity.
6. Invoiced quantity never exceeds delivered quantity for a stock line, and never exceeds ordered
   quantity for a service or milestone line.
7. A confirmed order has an approved approval record when policy requires approval, and a cleared
   credit check when policy requires a credit check.
8. A confirmed delivery has an inventory movement reference for every stock line.
9. A reservation never exceeds ATP and never exceeds the order line's open quantity.
10. A price snapshot and a tax determination snapshot are immutable once the order is confirmed; changes
    create a new version or a credit note.
11. A return is always traceable to a delivery line and a return authorisation.
12. A credit-note request is always traceable to an invoice or a return, never to an unrelated balance.
13. Sum of call-off consumption never exceeds the sales agreement's committed quantity or value.
14. Commission inputs never use tax, freight, or unapproved revenue as their basis.
15. Approval, change, return, delivery, and credit evidence is append-only; corrections create new
    records with a reference to the corrected record.

---

## 3. Functional Requirements

### 3.1 Quotations and Conversion

#### SAL-FR-001 — Create a quotation

- **Priority:** Must
- **Actors:** Sales Representative
- **Statement:** The module shall create a quotation for an active customer with a legal entity,
  transaction currency, quotation date, validity date, price list, sales representative, and at least
  one priced line before the quotation can be issued.
- **Preconditions:** The customer is active; the item or service exists; the selling price list is
  available for the currency and date.
- **Trigger:** A customer requests an offer for identified items or services.
- **Outcome:** A `Quotation` exists in status `Draft` with a unique document number, a computed
  validity date, and line and document totals.
- **Rules:** SAL-BR-001, SAL-BR-003, SAL-CALC-001
- **Interfaces:** EXT-SAL-MDM-01, EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given an active customer and a valid item, when a quotation is created with quantity 12 at
     AED 250.00 and a 10% line discount, then the line net is AED 2,700.00, tax at 5% is AED 135.00,
     and the gross total is AED 2,835.00.
  2. Given a quotation date of 2026-12-09 and a configured validity of 30 days, when the quotation is
     saved, then `valid_until` is 2027-01-08.
  3. Given a blocked customer, when quotation creation is attempted, then the module rejects it with
     SAL-E-002 and creates no quotation.

#### SAL-FR-002 — Price a quotation

- **Priority:** Must
- **Actors:** Sales Representative, Pricing Manager
- **Statement:** The module shall resolve the unit price for each quotation line from the applicable
  price list, quantity break, currency, unit of measure, and effective date, and shall record the price
  source and the list price used.
- **Preconditions:** The quotation is `Draft`; at least one active price list exists for the customer
  scope or the general scope.
- **Trigger:** A line is added or its item, quantity, unit of measure, or date changes.
- **Outcome:** Each line has a `list_price`, a `unit_price`, a `price_source`, and a
  `discount_amount`.
- **Rules:** SAL-BR-007, SAL-CALC-001, SAL-BR-039
- **Interfaces:** EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given a customer-specific price of AED 240.00 and a general price of AED 250.00 for the same
     item, when a quotation line is priced, then the customer-specific price of AED 240.00 is used and
     `price_source` is `PRICE_LIST`.
  2. Given quantity breaks of AED 250.00 from 1 unit and AED 235.00 from 10 units, when 12 units are
     quoted, then the line uses AED 235.00.
  3. Given no applicable price and no manual override authority, when the line is priced, then the
     module rejects it with SAL-E-005.

#### SAL-FR-003 — Issue a quotation and record acceptance

- **Priority:** Must
- **Actors:** Sales Representative, Customer
- **Statement:** The module shall issue a valid quotation to the customer, record the issue event, and
  record the customer's acceptance or rejection before the quotation can be converted to a sales order.
- **Preconditions:** The quotation is `Draft` and complete; the validity date has not passed.
- **Trigger:** The offer is sent to the customer or the customer responds to the offer.
- **Outcome:** The quotation becomes `Issued`, then `Accepted`, `Expired`, or `Cancelled`, with the
  issue timestamp, acceptance evidence, and actor retained.
- **Rules:** SAL-BR-001, SAL-BR-002
- **Acceptance criteria:**
  1. Given a complete draft quotation valid until 2027-01-08, when it is issued on 2026-12-09, then
     its status is `Issued` and the issue timestamp is recorded.
  2. Given an issued quotation whose validity ended on 2026-12-08, when acceptance is recorded on
     2026-12-09, then the module rejects it with SAL-E-003 and leaves the quotation `Issued`.
  3. Given written customer acceptance, when acceptance is recorded, then the status becomes
     `Accepted` and the acceptance evidence is attached.

#### SAL-FR-004 — Convert a quotation to a sales order

- **Priority:** Must
- **Actors:** Sales Representative, Order Administrator
- **Statement:** The module shall convert an accepted quotation into exactly one sales order, copying
  the customer, legal entity, currency, payment terms, price list, lines, prices, discounts, and tax
  determinations, and shall link the quotation and the order.
- **Preconditions:** The quotation is `Accepted`; the customer is active; no order already exists for
  the quotation.
- **Trigger:** The customer confirms the order or the sales representative converts the accepted offer.
- **Outcome:** A `SalesOrder` exists in status `Draft` or `PendingApproval`; the quotation is
  `Converted` and references the order.
- **Rules:** SAL-BR-002, SAL-BR-003, SAL-BR-005
- **Interfaces:** EXT-SAL-MDM-01
- **Acceptance criteria:**
  1. Given an accepted quotation with 12 units at AED 213.75 net per unit, when it is converted, then
     one order is created with the same lines and the quotation becomes `Converted`.
  2. Given an already converted quotation, when a second conversion is attempted, then the module
     rejects it with SAL-E-027.
  3. Given an accepted quotation whose customer was blocked after acceptance, when conversion is
     attempted, then the module rejects it with SAL-E-002.

#### SAL-FR-005 — Revise or cancel a quotation

- **Priority:** Should
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall create a new quotation version when an issued or accepted offer must
  change, shall supersede the prior version without deleting it, and shall cancel a quotation only
  when no order has been created from it.
- **Preconditions:** The quotation is `Draft`, `Issued`, or `Accepted`; no conversion exists for the
  cancellation case.
- **Trigger:** A price, quantity, term, or validity change is agreed, or the customer declines.
- **Outcome:** A new `Draft` version with an incremented version number exists, and the prior version
  is `Cancelled` with reason `SUPERSEDED`; or the quotation is `Cancelled` with the recorded reason.
- **Rules:** SAL-BR-001, SAL-BR-002
- **Acceptance criteria:**
  1. Given an issued quotation at version 1, when a revision is created, then version 2 is `Draft`,
     version 1 is `Cancelled` with reason `SUPERSEDED`, and both versions remain readable.
  2. Given a converted quotation, when cancellation is attempted, then the module rejects it with
     SAL-E-027 and leaves the order and quotation unchanged.
  3. Given a draft quotation, when it is cancelled with a reason, then the status is `Cancelled` and
     the reason is retained.

### 3.2 Sales Orders

#### SAL-FR-006 — Capture a sales order

- **Priority:** Must
- **Actors:** Sales Representative, Order Administrator
- **Statement:** The module shall record a sales order with customer, legal entity, currency, order
  date, requested delivery date, payment terms, ship-to address, sales representative, and one or more
  order lines, and shall compute the document totals before submission.
- **Preconditions:** The customer and item master data are available; the selling currency is
  permitted for the legal entity; payment terms exist.
- **Trigger:** A customer places an order, or an accepted quotation is converted.
- **Outcome:** A `SalesOrder` exists in status `Draft` with a unique document number and one
  `SalesOrderLine` per ordered item, service, or milestone.
- **Rules:** SAL-BR-003, SAL-BR-039, SAL-CALC-001
- **Interfaces:** EXT-SAL-MDM-01, EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given an active customer and two valid lines, when the order is captured, then the order totals
     equal the sum of the line net and tax amounts and the order is `Draft`.
  2. Given a line with quantity zero, when the order is submitted, then the module rejects it with
     SAL-E-004.
  3. Given a transaction currency different from the functional currency, when the order is captured,
     then the order stores the transaction currency and does not add amounts across currencies.

#### SAL-FR-007 — Record the customer purchase-order reference

- **Priority:** Must
- **Actors:** Sales Representative, Order Administrator
- **Statement:** The module shall record the customer's purchase-order reference and date on the sales
  order, shall require the reference when the customer or legal entity policy requires it, and shall
  reject a duplicate reference for the same customer and legal entity.
- **Preconditions:** The order is `Draft` or `PendingApproval`; the customer policy for a purchase-order
  reference is known.
- **Trigger:** The customer issues or changes a purchase order.
- **Outcome:** The order stores `customer_po_reference` and `customer_po_date`, and the reference is
  included in the invoice handoff and delivery evidence.
- **Rules:** SAL-BR-004, SAL-BR-039
- **Interfaces:** EXT-SAL-ACR-01
- **Acceptance criteria:**
  1. Given a customer policy that requires a purchase-order reference, when an order is submitted
     without one, then the module rejects it with SAL-E-033 and keeps the order in `Draft`.
  2. Given an order with customer reference `PO-2026-0042`, when the same customer and legal entity
     submits another order with `PO-2026-0042`, then the module rejects the second order with
     SAL-E-033.
  3. Given a valid reference, when the order is invoiced, then the reference is present on the invoice
     request.

#### SAL-FR-008 — Confirm a sales order

- **Priority:** Must
- **Actors:** Sales Manager, Sales Director, Finance Director
- **Statement:** The module shall confirm a submitted order only when mandatory data is complete, all
  prices and discounts are valid, every taxable line has a VAT determination, the required approval
  levels are complete, and the credit check has passed or a credit exception is approved.
- **Preconditions:** The order is `Draft` or `PendingApproval`; approval routing and credit policy have
  been evaluated.
- **Trigger:** The order is submitted and every required approval and credit decision is complete, or
  the order is confirmed directly when none is required.
- **Outcome:** The order becomes `Approved`; the price, discount, tax, customer, and term snapshots are
  fixed; reservation and delivery may begin.
- **Rules:** SAL-BR-005, SAL-BR-011, SAL-BR-018, SAL-BR-020
- **Interfaces:** EXT-SAL-VAT-01, EXT-SAL-ACR-02, EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given a complete order whose net total is AED 2,565.00, effective discount is 14.50%, required
     approval is level 1, and the credit check passes, when the Sales Manager approves, then the order
     becomes `Approved`.
  2. Given an order with a missing tax determination, when confirmation is attempted, then the module
     rejects it with SAL-E-009 and leaves it `PendingApproval`.
  3. Given an order with an expired credit check and a policy that requires a check, when confirmation
     is attempted, then the module rejects it with SAL-E-012.

#### SAL-FR-009 — Place an order on hold and resume it

- **Priority:** Should
- **Actors:** Sales Manager, Order Administrator
- **Statement:** The module shall place an approved or partially delivered order on hold with a reason,
  shall suspend new reservations and delivery releases while the hold is active, and shall resume the
  order to its prior progress state when the hold is released.
- **Preconditions:** The order is `Approved`, `PartiallyDelivered`, or `OnHold`; the actor is authorised.
- **Trigger:** A commercial, credit, or customer dispute requires a pause.
- **Outcome:** The order becomes `OnHold` with the reason, actor, and timestamp; on resume it returns
  to `Approved` or `PartiallyDelivered` with progress preserved.
- **Rules:** SAL-BR-006, SAL-BR-017, SAL-BR-042
- **Acceptance criteria:**
  1. Given an approved order, when it is placed on hold, then its status is `OnHold` and no new
     delivery can be released.
  2. Given an `OnHold` order with 60 of 100 units delivered, when it is resumed, then its status is
     `PartiallyDelivered` and the delivered quantity remains 60.
  3. Given an `OnHold` order, when an actor without hold authority attempts to resume it, then the
     module rejects the action with SAL-E-015.

#### SAL-FR-010 — Change a confirmed order

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, Sales Director
- **Statement:** The module shall apply a change to a confirmed order only through a recorded change
  request, shall require approval when the change exceeds the configured change threshold, and shall
  retain the before and after values, actor, reason, and approval in an append-only change history.
- **Preconditions:** The order is `Approved`, `PartiallyDelivered`, or `OnHold`; the proposed change does
  not reduce a quantity below the delivered or invoiced quantity.
- **Trigger:** The customer and seller agree to a quantity, price, discount, date, address, or
  purchase-order change.
- **Outcome:** The order is updated with a new version, a `SalesOrderChange` record is `applied`, and
  any required reapproval is completed before further delivery or billing.
- **Rules:** SAL-BR-006, SAL-BR-018, SAL-BR-042
- **Acceptance criteria:**
  1. Given an order for 100 units with 60 delivered, when the quantity is reduced to 90, then the
     change is recorded and the open quantity becomes 30.
  2. Given the same order, when the quantity is reduced to 50, then the module rejects the change with
     SAL-E-027 because it is below the delivered quantity.
  3. Given a price change that increases the order net by 6% and a configured change threshold of 5%,
     when the change is requested, then reapproval is required before it is applied.

#### SAL-FR-011 — Cancel or close a sales order

- **Priority:** Must
- **Actors:** Sales Manager, Sales Director, Order Administrator
- **Statement:** The module shall cancel an order only when no delivery or invoice exists, shall close
  an order when its remaining quantity is formally waived or its delivery and billing are complete, and
  shall record the reason, authority, and effective date in both cases.
- **Preconditions:** The order is `Draft`, `PendingApproval`, `Approved`, `PartiallyDelivered`, or
  `Delivered`; cancellation and closure policy has been evaluated.
- **Trigger:** The customer cancels, the company withdraws the commitment, or the remaining balance is
  waived.
- **Outcome:** The order becomes `Cancelled` or `Closed`; open reservations and backorders are released;
  no further delivery or invoice can be created except a permitted return credit.
- **Rules:** SAL-BR-040, SAL-BR-041, SAL-BR-017
- **Interfaces:** EXT-SAL-INV-01, EXT-SAL-ACR-01
- **Acceptance criteria:**
  1. Given an approved order with no delivery and no invoice, when it is cancelled with a reason, then
     its status is `Cancelled` and its reservation is released.
  2. Given an order with a confirmed delivery, when full cancellation is attempted, then the module
     rejects it with SAL-E-028 and requires a return or a closure of the remainder instead.
  3. Given an order with 60 of 100 units delivered and 40 units waived, when it is closed, then the
     status is `Closed`, the 40 units are recorded as waived, and no backorder remains.

### 3.3 Pricing, Discounts, and Promotions

#### SAL-FR-012 — Resolve a price from a price list

- **Priority:** Must
- **Actors:** Sales Representative, Pricing Manager
- **Statement:** The module shall select the applicable price list for a line using the configured
  priority of customer, customer group, channel, and general scope, the transaction currency, the
  effective date, the unit of measure, and the quantity break, and shall record the selected list and
  entry.
- **Preconditions:** The order or quotation is editable; at least one active price list applies.
- **Trigger:** A line is added or its pricing inputs change.
- **Outcome:** The line stores `list_price`, `unit_price`, `price_source`, `price_list_id`, and the
  quantity-break basis used.
- **Rules:** SAL-BR-007, SAL-BR-011, SAL-CALC-001
- **Acceptance criteria:**
  1. Given a customer list at AED 240.00 and a general list at AED 250.00, when the line is priced,
     then AED 240.00 is used and the customer list is recorded.
  2. Given a price list effective from 2027-01-01, when an order dated 2026-12-09 is priced, then that
     list is not used.
  3. Given two active lists with the same scope and priority but overlapping dates, when the line is
     priced, then the module rejects the pricing with SAL-E-005 and requires the list conflict to be
     corrected.

#### SAL-FR-013 — Apply line and order discounts

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, Sales Director, Finance Director
- **Statement:** The module shall apply a line discount before an order-level discount, shall calculate
  each discount on its stated base, shall enforce the configured maximum discount, and shall route a
  discount above the actor's authority to the next approval level.
- **Preconditions:** The line has a positive quantity and a resolved unit price; the actor has a
  discount authority.
- **Trigger:** A line or order discount is entered.
- **Outcome:** The line and document net amounts reflect the discount cascade; the discount percentage,
  amount, authority, and approval are recorded.
- **Rules:** SAL-BR-008, SAL-CALC-002, SAL-BR-018
- **Acceptance criteria:**
  1. Given a line of 12 units at AED 250.00 with a 10% line discount and a 5% order discount, when the
     order is priced, then the line net before the order discount is AED 2,700.00, the order discount is
     AED 135.00, and the final order net is AED 2,565.00.
  2. Given a Sales Representative with a 10% authority, when a 15% discount is entered, then the order
     requires Sales Manager approval at level 1 and remains `Draft` or `PendingApproval`.
  3. Given a configured maximum discount of 30%, when a 35% discount is entered, then the module
     rejects it with SAL-E-006.

#### SAL-FR-014 — Apply a promotion

- **Priority:** Should
- **Actors:** Sales Representative, Pricing Manager
- **Statement:** The module shall evaluate active promotions against the configured eligibility
  condition, dates, scope, and minimum order amount, shall apply the permitted promotion or promotions
  according to the stacking policy, and shall record the promotion and the allocated discount on each
  affected line.
- **Preconditions:** The order or quotation is editable; at least one active promotion matches the
  line scope and date.
- **Trigger:** A line or order is priced, or a promotion is selected or removed.
- **Outcome:** The affected lines carry a `promotion_id` and an allocated promotion discount; the order
  records whether promotions were stacked or exclusive.
- **Rules:** SAL-BR-009, SAL-CALC-003, SAL-BR-008
- **Acceptance criteria:**
  1. Given a 10% promotion on two lines with net amounts of AED 2,700.00 and AED 1,800.00, when the
     promotion is applied, then the promotion discount is AED 450.00, allocated as AED 270.00 and
     AED 180.00.
  2. Given an expired promotion, when it is selected, then the module rejects it with SAL-E-007.
  3. Given an `EXCLUSIVE` promotion and a second promotion on the same line, when both are selected,
     then the module rejects the combination with SAL-E-007 and applies neither until one is removed.

#### SAL-FR-015 — Validate margin and price override

- **Priority:** Must
- **Actors:** Pricing Manager, Sales Director, Finance Director
- **Statement:** The module shall calculate the line margin from the resolved selling price and the
  standard cost, shall reject a price below the configured margin floor unless an authorised override
  with a reason is recorded, and shall retain the margin and override evidence on the line.
- **Preconditions:** The item has a standard cost or an approved cost estimate; the line price is
  resolved.
- **Trigger:** A manual price override or a discount changes the selling price.
- **Outcome:** The line records `margin_percent`, `margin_floor`, override authority, override reason,
  and approval; a below-floor price is blocked or approved with evidence.
- **Rules:** SAL-BR-010, SAL-BR-008, SAL-CALC-006
- **Acceptance criteria:**
  1. Given a price of AED 100.00 and a standard cost of AED 70.00, when margin is calculated, then the
     margin is 30.00% and the 25% floor is met.
  2. Given the same cost and a price override to AED 90.00, when margin is calculated, then the margin
     is 22.22%, below the floor, and the module requires an authorised override.
  3. Given an override approved by the Pricing Manager with a reason, when the order is confirmed,
     then the override evidence is retained and the order may proceed.

### 3.4 Tax Determination

#### SAL-FR-016 — Request VAT determination for an order line

- **Priority:** Must
- **Actors:** Sales Representative, Order Administrator
- **Statement:** The module shall request a VAT determination from VAT for every taxable line using the
  customer tax status, item tax category, place of supply, transaction date, delivery address, and
  currency, and shall record the returned treatment, rate, amount, and rule version.
- **Preconditions:** The customer tax status and item tax category are available; the VAT interface is
  reachable or its stub is installed.
- **Trigger:** A line is priced or the order is submitted for confirmation.
- **Outcome:** The line stores `tax_determination_id`, `tax_amount`, and a tax snapshot; the document
  tax total equals the sum of line tax amounts.
- **Rules:** SAL-BR-012, SAL-BR-011, SAL-CALC-001
- **Interfaces:** EXT-SAL-VAT-01, EXT-SAL-MDM-01, EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given a UAE customer, a standard-rated item, and a net line of AED 2,700.00, when VAT determines
     5%, then the line tax is AED 135.00 and the total is AED 2,835.00.
  2. Given a zero-rated export with the required evidence, when the determination is returned, then
     the tax is AED 0.00 and the zero-rated treatment is recorded.
  3. Given an unavailable VAT interface and no installed stub, when a taxable line is confirmed, then
     the module rejects the confirmation with SAL-E-009.

#### SAL-FR-017 — Snapshot and refresh a tax determination

- **Priority:** Must
- **Actors:** Order Administrator, Finance Director
- **Statement:** The module shall snapshot the tax determination at order confirmation, shall refresh
  it before an invoice request when the customer tax status, delivery address, item tax category, or
  invoice date changed, and shall never overwrite a tax amount already invoiced without a credit note.
- **Preconditions:** The order is confirmed; the line has a recorded tax determination.
- **Trigger:** A relevant tax input changes before invoicing, or an invoice request is prepared.
- **Outcome:** A refreshed determination replaces the pre-invoice snapshot with a new determination
  reference; an already invoiced difference becomes a credit-note request.
- **Rules:** SAL-BR-011, SAL-BR-013, SAL-BR-030
- **Interfaces:** EXT-SAL-VAT-01, EXT-SAL-ACR-01, EXT-SAL-ACR-03
- **Acceptance criteria:**
  1. Given an order confirmed with 5% VAT, when the ship-to address changes to an export destination
     before invoicing, then the module requests a new determination and records zero-rated tax.
  2. Given an order whose tax was snapshotted at confirmation, when the VAT rule version changes but
     the line facts do not, then the confirmed snapshot remains in force for that order.
  3. Given an already invoiced line with a tax difference, when a correction is requested, then the
     module records the tax-correction reason, creates a credit-note request, and does not edit the
     invoice.

### 3.5 Availability and Reservation

#### SAL-FR-018 — Check availability and ATP

- **Priority:** Must
- **Actors:** Sales Representative, Fulfilment Coordinator
- **Statement:** The module shall calculate available-to-promise for every stock line from the
  inventory on-hand, reserved, safety-stock, and incoming quantities within the configured ATP horizon,
  and shall present the ATP quantity and the earliest credible promise date.
- **Preconditions:** The line is a stock item with a warehouse; the inventory availability view is
  available.
- **Trigger:** A stock line is added, its quantity or warehouse changes, or the order is submitted.
- **Outcome:** The line records the ATP quantity, the check timestamp, the warehouse, and a promised
  date derived from the ATP result.
- **Rules:** SAL-BR-014, SAL-CALC-005
- **Interfaces:** EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given on-hand 500, reserved 120, safety stock 50, and incoming 200 within the 30-day horizon, when
     ATP is checked, then the ATP quantity is 530.
  2. Given incoming 200 dated beyond the configured horizon, when ATP is checked, then the incoming
     quantity is excluded and the ATP is 330.
  3. Given an unavailable inventory view, when a stock line is submitted, then the module rejects the
     submission with SAL-E-016 and keeps the line unconfirmed.

#### SAL-FR-019 — Request a stock reservation

- **Priority:** Must
- **Actors:** Fulfilment Coordinator
- **Statement:** The module shall request a reservation from INV for an approved order line, shall
  accept a partial reservation when the full quantity is not available, and shall record the reserved
  quantity, reservation reference, need date, and expiry.
- **Preconditions:** The order is `Approved` or `PartiallyDelivered`; the line is a stock line; the
  reservation method requires a reservation.
- **Trigger:** Order approval, a manual reservation request, or the configured reservation lead time.
- **Outcome:** INV returns a reservation reference and a reserved quantity; the line and order status
  reflect `RESERVED` or `PARTIAL`.
- **Rules:** SAL-BR-015, SAL-BR-016, SAL-CALC-005
- **Interfaces:** EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given an approved line for 600 units and an ATP of 530, when reservation is requested, then 530
     units are reserved and 70 units remain a shortage.
  2. Given an ATP of 100 and a request for 100, when INV confirms, then the reservation reference is
     stored and the line is `RESERVED`.
  3. Given an order that is not approved, when reservation is requested, then the module rejects it with
     SAL-E-017.

#### SAL-FR-020 — Release a reservation

- **Priority:** Must
- **Actors:** Fulfilment Coordinator, Order Administrator
- **Statement:** The module shall release an unused reservation when the order is cancelled, closed,
  placed on hold, amended below the reserved quantity, or reaches its reservation expiry, and shall
  record the released quantity and reason.
- **Preconditions:** A reservation exists for the line; the released quantity does not exceed the
  currently reserved quantity.
- **Trigger:** Cancellation, closure, hold, quantity reduction, or reservation expiry.
- **Outcome:** INV releases the quantity; the line's reserved quantity is reduced; the release evidence
  is stored.
- **Rules:** SAL-BR-017, SAL-BR-040, SAL-BR-041
- **Interfaces:** EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given a line with 100 units reserved, when the order is cancelled, then all 100 units are released
     and the line reservation status is `RELEASED`.
  2. Given 100 units reserved and 60 already consumed by a confirmed delivery, when the residual is
     released, then only 40 units are released.
  3. Given an expired reservation, when a delivery release is attempted, then the module rejects it with
     SAL-E-018 and requires a new reservation.

### 3.6 Approval and Credit Control

#### SAL-FR-021 — Route an order for approval

- **Priority:** Must
- **Actors:** Sales Representative, Sales Manager, Sales Director, Finance Director
- **Statement:** The module shall determine the required approval level from the order value, the
  effective discount, the margin result, and the configured thresholds, and shall route the order to
  the lowest required authority and then upward until every required level is complete.
- **Preconditions:** The order is complete enough to price; the approval matrix is configured; the
  functional-currency amount is available.
- **Trigger:** The order is submitted for confirmation.
- **Outcome:** Zero or more `ApprovalRecord` entries exist at the required levels; the order is
  `PendingApproval` when approval is required, otherwise it may be confirmed directly.
- **Rules:** SAL-BR-018, SAL-BR-019, SAL-CALC-007, SAL-CALC-006
- **Interfaces:** EXT-SAL-MCR-01 when currency conversion is required
- **Acceptance criteria:**
  1. Given an order net of AED 2,565.00 and an effective discount of 14.50%, when the order is submitted,
     then level 1 approval is required because the discount exceeds the 10% threshold.
  2. Given an order net of AED 300,000.00, a 5% discount, and a 30% margin, when the order is submitted,
     then level 2 approval is required because the net amount exceeds the AED 250,000.00 threshold.
  3. Given an order net of AED 10,000.00, a 5% discount, and a 30% margin, when it is submitted, then
     no approval is required and it may be confirmed directly.

#### SAL-FR-022 — Record an approval decision

- **Priority:** Must
- **Actors:** Sales Manager, Sales Director, Finance Director, Credit Controller
- **Statement:** The module shall record each approval decision with the actor, role, level, amount
  basis, currency, timestamp, decision, and reason, and shall reject an approval by the actor who
  prepared or requested the same item.
- **Preconditions:** A `Pending` approval record exists; the actor holds the required role.
- **Trigger:** An approver approves, rejects, or withdraws an approval request.
- **Outcome:** The approval record becomes `Approved`, `Rejected`, `Withdrawn`, or `Expired`; the order
  advances or returns to `Draft`; the decision is immutable.
- **Rules:** SAL-BR-019, SAL-BR-018
- **Acceptance criteria:**
  1. Given a Sales Director approval request for an order prepared by the same Sales Director, when the
     director attempts to approve, then the module rejects it with SAL-E-014.
  2. Given a level-1 approval and a required level-2 approval, when only level 1 is approved, then the
     order remains `PendingApproval`.
  3. Given a rejected approval, when the rejection is recorded, then the order returns to `Draft` with
     the rejection reason and no delivery can be released.

#### SAL-FR-023 — Request a credit-limit check

- **Priority:** Must
- **Actors:** Credit Controller, Sales Representative
- **Statement:** The module shall request a credit-limit check from ACR before order confirmation when
  the configured credit policy requires it, using the customer, legal entity, order amount, currency,
  open-order exposure, and overdue amount, and shall record the decision and exposure snapshot.
- **Preconditions:** The order is `PendingApproval`; a credit profile exists; the credit policy is
  configured.
- **Trigger:** Order submission or the configured credit-check step.
- **Outcome:** A credit decision `PASS`, `WATCH`, `BLOCK`, or `UNKNOWN` is recorded with available
  credit, exposure, and reasons; a block prevents confirmation.
- **Rules:** SAL-BR-020, SAL-CALC-007
- **Interfaces:** EXT-SAL-ACR-02
- **Acceptance criteria:**
  1. Given a limit of AED 50,000.00, exposure of AED 42,000.00, and an order of AED 10,000.00, when the
     check is requested, then available credit is AED 8,000.00 and the order is blocked with
     SAL-E-011.
  2. Given the same limit, exposure of AED 30,000.00, and an order of AED 10,000.00, when the check is
     requested, then available credit is AED 20,000.00 and the check passes.
  3. Given an unavailable ACR interface and a policy that requires a check, when the check is
     requested, then the decision is `UNKNOWN` and confirmation is blocked with SAL-E-012.

#### SAL-FR-024 — Approve a credit exception

- **Priority:** Must
- **Actors:** Credit Controller, Finance Director
- **Statement:** The module shall allow a blocked credit decision to be overridden only by the
  configured credit authority, shall record the excess amount, the reason, the expiry, and the
  approver, and shall expire the exception without a new decision.
- **Preconditions:** The credit decision is `BLOCK` or `UNKNOWN`; the actor holds credit-exception
  authority.
- **Trigger:** The customer requests an exception or the sales team requests a controlled override.
- **Outcome:** An approved credit exception with an expiry is recorded; the order may proceed within
  the approved excess; the exception is visible in the order evidence.
- **Rules:** SAL-BR-021, SAL-BR-019
- **Interfaces:** EXT-SAL-ACR-02
- **Acceptance criteria:**
  1. Given an excess of AED 2,000.00, when the Credit Controller approves an exception with a reason
     and a 7-day expiry, then the order may be confirmed within that excess.
  2. Given an excess of AED 30,000.00 and a Credit Controller limit of AED 25,000.00, when the Credit
     Controller attempts approval, then Finance Director approval is required.
  3. Given an exception that expired before confirmation, when confirmation is attempted, then the
     module rejects it with SAL-E-011 and requires a new check.

### 3.7 Fulfilment and Delivery

#### SAL-FR-025 — Create a delivery

- **Priority:** Must
- **Actors:** Fulfilment Coordinator
- **Statement:** The module shall create a delivery from selected open order lines with the quantity to
  deliver, warehouse, delivery date, ship-to address, and delivery lines, and shall not include a
  quantity greater than the line's open quantity plus the configured over-delivery tolerance.
- **Preconditions:** The order is `Approved` or `PartiallyDelivered`; the selected lines have an open
  quantity.
- **Trigger:** Goods are ready to ship or a service milestone is accepted.
- **Outcome:** A `Delivery` exists in status `Draft` with delivery lines that reference the order lines
  and a total quantity within the permitted limit.
- **Rules:** SAL-BR-022, SAL-BR-023, SAL-BR-027, SAL-CALC-010
- **Interfaces:** EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given an order line for 100 units with 0 delivered, when a delivery for 60 units is created, then
     the delivery has one line of 60 and the order's open quantity becomes 40.
  2. Given the same line with 60 delivered, when a second delivery for 50 units is created, then the
     module rejects it with SAL-E-019 because it exceeds the open 40 units plus tolerance.
  3. Given a 2% over-delivery tolerance and an open quantity of 100, when 102 units are delivered, then
     the delivery is accepted and the excess is recorded.

#### SAL-FR-026 — Release a delivery to inventory

- **Priority:** Must
- **Actors:** Fulfilment Coordinator
- **Statement:** The module shall release a ready delivery to INV as a stock-issue or service-acceptance
  request, shall send the order line, item, quantity, warehouse, delivery date, and reservation
  reference, and shall keep the delivery `Released` until INV confirms or rejects it.
- **Preconditions:** The delivery is `Ready`; the order is approved; a reservation exists or an
  approved release override is recorded.
- **Trigger:** The delivery is released for execution.
- **Outcome:** A release request with an idempotency key is sent; the delivery becomes `Released` and
  stores the release reference.
- **Rules:** SAL-BR-022, SAL-BR-024, SAL-BR-029
- **Interfaces:** EXT-SAL-INV-02
- **Acceptance criteria:**
  1. Given a ready delivery for 60 units with a reservation, when it is released, then the delivery
     status is `Released` and a release reference is stored.
  2. Given the same release request replayed with the same idempotency key, when INV receives it, then
     no second stock issue is created and the original release reference is returned.
  3. Given a released delivery, when it is released again without a new attempt reference, then the
     module rejects it with SAL-E-021.

#### SAL-FR-027 — Confirm a delivery

- **Priority:** Must
- **Actors:** Fulfilment Coordinator, Inventory system actor
- **Statement:** The module shall confirm a delivery only when INV returns a successful stock-issue or
  service-acceptance result, shall update the delivered quantity on each order line, and shall publish
  the delivery-confirmed event.
- **Preconditions:** The delivery is `Released`; the INV response carries a movement or acceptance
  reference and confirmed quantities.
- **Trigger:** INV confirms the stock issue or service acceptance.
- **Outcome:** The delivery becomes `Confirmed`; order lines and order status are updated; the delivery
  event is published; billing may begin.
- **Rules:** SAL-BR-024, SAL-CALC-010, SAL-BR-038
- **Interfaces:** EXT-SAL-INV-02
- **Acceptance criteria:**
  1. Given a released delivery for 60 units, when INV confirms movement `MOV-1007`, then the delivery
     is `Confirmed`, the order line delivered quantity is 60, and the order is `PartiallyDelivered`.
  2. Given a confirmed delivery, when the same confirmation is replayed with the same event ID, then the
     delivered quantity remains 60 and no duplicate is recorded.
  3. Given an INV rejection with a stock shortage, when it is received, then the delivery becomes
     `Failed`, the order quantity is unchanged, and SAL-E-020 is raised.

#### SAL-FR-028 — Deliver partially

- **Priority:** Must
- **Actors:** Fulfilment Coordinator, Sales Manager
- **Statement:** The module shall allow a partial delivery when the configured policy permits it, shall
  keep the undelivered quantity open, and shall set the order to `PartiallyDelivered` until the open
  quantity is delivered, closed, or waived.
- **Preconditions:** The order is approved; the partial delivery policy is enabled; the delivered
  quantity is at least one unit and less than the open quantity.
- **Trigger:** Only part of the ordered quantity is available or the customer accepts a split shipment.
- **Outcome:** The delivery is confirmed for the partial quantity; the order remains open for the
  remainder; the customer and order evidence show the delivered and open percentages.
- **Rules:** SAL-BR-025, SAL-CALC-010, SAL-BR-026
- **Acceptance criteria:**
  1. Given 100 ordered units and 60 delivered, when the delivery is confirmed, then the order is
     `PartiallyDelivered`, 40 units remain open, and the delivered percentage is 60.00%.
  2. Given a configured policy that does not allow partial delivery, when 60 of 100 units are released,
     then the module rejects the release with SAL-E-022.
  3. Given 60 delivered and 5 returned for replacement, when progress is recalculated, then the net
     delivered quantity is 55 and the open quantity is 45.

#### SAL-FR-029 — Manage a backorder

- **Priority:** Must
- **Actors:** Fulfilment Coordinator, Sales Manager
- **Statement:** The module shall create a backorder for the undelivered remainder when backorders are
  enabled, shall carry the original price, discount, tax treatment, and terms, shall record a promised
  date and an expiry date, and shall close the remainder when the backorder expires or is waived.
- **Preconditions:** A partial delivery has left an open quantity; backorders are enabled; the order is
  not closed or cancelled.
- **Trigger:** A partial delivery is confirmed, or a stock shortage is recorded.
- **Outcome:** The order line has a backorder quantity, a promised date, and an expiry date; the
  backorder is visible in the order book and shortage report.
- **Rules:** SAL-BR-026, SAL-BR-025, SAL-CALC-010
- **Interfaces:** EXT-SAL-INV-01
- **Acceptance criteria:**
  1. Given 100 ordered and 60 delivered, when the backorder is created with a 30-day expiry, then the
     backorder quantity is 40 and the expiry date is 30 days after the delivery date.
  2. Given a backorder that expires on 2027-01-08, when it is still open on 2027-01-09, then the module
     closes the 40 units with reason `BACKORDER_EXPIRED` and creates no invoice.
  3. Given backorders disabled, when a partial delivery is confirmed, then the remainder is closed with
     the customer's written waiver and no backorder is created.

#### SAL-FR-030 — Cancel a delivery

- **Priority:** Should
- **Actors:** Fulfilment Coordinator, Sales Manager
- **Statement:** The module shall cancel a delivery only before INV confirms it, shall release any
  reservation held for the cancelled delivery, and shall record the reason and actor.
- **Preconditions:** The delivery is `Draft`, `Ready`, `Released`, or `Failed`; no stock issue is
  confirmed.
- **Trigger:** The shipment is stopped, the customer changes the destination, or the delivery was
  created in error.
- **Outcome:** The delivery becomes `Cancelled`; the order's open quantity is unchanged; the reservation
  is released.
- **Rules:** SAL-BR-023, SAL-BR-017, SAL-BR-040
- **Interfaces:** EXT-SAL-INV-01, EXT-SAL-INV-02
- **Acceptance criteria:**
  1. Given a `Ready` delivery for 60 units, when it is cancelled, then the delivery is `Cancelled` and
     the order still shows 100 units open.
  2. Given a `Released` delivery that INV has not confirmed, when it is cancelled, then the release is
     withdrawn and the reservation is released.
  3. Given a `Confirmed` delivery, when cancellation is attempted, then the module rejects it with
     SAL-E-028 and requires a return.

### 3.8 Invoicing Handoff

#### SAL-FR-031 — Request a customer invoice

- **Priority:** Must
- **Actors:** Order Administrator, Finance Director
- **Statement:** The module shall request a customer invoice from ACR for delivered stock quantities or
  accepted service or milestone quantities, shall send the order, delivery, customer, currency, price,
  discount, tax, revenue account purpose, cost centre, and customer purchase-order reference, and shall
  not exceed the billable quantity.
- **Preconditions:** The order is `Approved`, `PartiallyDelivered`, or `Delivered`; the billing quantity
  is delivered or accepted; the tax determination is current.
- **Trigger:** Delivery confirmation, milestone acceptance, or an authorised advance-invoice request.
- **Outcome:** An idempotent invoice request is sent; ACR returns an invoice reference and posting date;
  the order billing status is updated.
- **Rules:** SAL-BR-028, SAL-BR-029, SAL-BR-013, SAL-BR-039
- **Interfaces:** EXT-SAL-ACR-01, EXT-SAL-VAT-01
- **Acceptance criteria:**
  1. Given 60 delivered units at AED 213.75 net, when an invoice is requested, then the request net is
     AED 12,825.00, tax at 5% is AED 641.25, and the gross is AED 13,466.25.
  2. Given the same delivery, when the invoice request is replayed with the same idempotency key, then
     ACR returns the original invoice and no second invoice is created.
  3. Given 60 delivered units, when an invoice for 70 units is requested, then the module rejects it
     with SAL-E-034.

#### SAL-FR-032 — Track and reconcile invoiced quantities

- **Priority:** Must
- **Actors:** Order Administrator, Credit Controller
- **Statement:** The module shall record each invoice reference, invoice date, invoiced quantity, and
  invoiced amount returned by ACR, shall update the order billing status, and shall reconcile the
  cumulative invoiced quantity to the delivered or accepted quantity.
- **Preconditions:** At least one invoice request has been issued; the ACR result is available.
- **Trigger:** An invoice is issued, cancelled, or corrected by ACR.
- **Outcome:** The order line `invoiced_quantity` and `credited_quantity` are current; the order billing
  status is `PartiallyBilled` or `Billed`; any variance is an open reconciliation case.
- **Rules:** SAL-BR-028, SAL-BR-030, SAL-CALC-010
- **Interfaces:** EXT-SAL-ACR-01, EXT-SAL-ACR-03
- **Acceptance criteria:**
  1. Given 60 delivered units and one invoice for 60, when the invoice is recorded, then the line
     `invoiced_quantity` is 60 and the order billing status is `PartiallyBilled` while 40 units remain
     undelivered.
  2. Given an invoice for 60 and a credit note for 4, when the credit is recorded, then the net invoiced
     quantity is 56 and the credited quantity is 4.
  3. Given an invoice quantity greater than the delivered quantity, when the result is recorded, then
     the module opens a reconciliation case with SAL-E-034 and does not increase the billed quantity.

#### SAL-FR-033 — Request a credit note

- **Priority:** Must
- **Actors:** Returns Clerk, Credit Controller, Finance Director
- **Statement:** The module shall request a credit note from ACR for a return, a price correction, a
  commercial credit, or a tax correction, shall send the original invoice reference, the credit reason,
  the net, tax, and gross amounts, and shall not exceed the invoiced amount less prior credits.
- **Preconditions:** The original invoice is known; the credit reason and amount are approved; the
  cumulative credit does not exceed the invoice balance.
- **Trigger:** An approved return is received, a price correction is approved, or a tax correction is
  required.
- **Outcome:** A `CreditNoteRequest` is sent with an idempotency key; ACR returns a credit-note
  reference; the request is `Issued`.
- **Rules:** SAL-BR-030, SAL-BR-034, SAL-BR-013
- **Interfaces:** EXT-SAL-ACR-03, EXT-SAL-ACR-01
- **Acceptance criteria:**
  1. Given 4 returned units at AED 250.00, a 10% restocking fee, and 5% VAT, when the credit is
     requested, then the net credit is AED 900.00, tax is AED 45.00, and the gross credit is
     AED 945.00.
  2. Given an invoice of AED 1,050.00 and a prior credit of AED 945.00, when another credit of
     AED 200.00 is requested, then the module rejects it with SAL-E-026.
  3. Given a credit request already `Issued`, when the same request is replayed, then ACR returns the
     original credit note and no second credit is created.

### 3.9 Sales Returns

#### SAL-FR-034 — Authorise a sales return

- **Priority:** Must
- **Actors:** Returns Clerk, Sales Manager, Finance Director
- **Statement:** The module shall authorise a return only within the configured return window, for a
  quantity not exceeding the delivered quantity less prior returns, with a reason code, disposition,
  and inspection warehouse, and shall record the approving actor.
- **Preconditions:** The delivery is `Confirmed`; the return window has not expired; the quantity is
  returnable; the reason code is valid.
- **Trigger:** The customer requests a return or reports damaged, defective, or incorrect goods.
- **Outcome:** A `ReturnAuthorization` exists in status `Approved` with return lines and an approval
  record.
- **Rules:** SAL-BR-031, SAL-BR-032, SAL-BR-033
- **Interfaces:** EXT-SAL-MDM-01
- **Acceptance criteria:**
  1. Given a delivery of 60 units on 2026-12-01 and a 30-day window, when 4 units are returned on
     2026-12-09, then the return is approved for 4 units and 56 units remain returnable.
  2. Given the same delivery and 4 units already returned, when 57 units are requested, then the module
     rejects it with SAL-E-024 because only 56 units remain returnable.
  3. Given a request on 2027-01-05, when the window ended on 2026-12-31, then the module rejects it with
     SAL-E-023.

#### SAL-FR-035 — Receive and dispose of returned goods

- **Priority:** Must
- **Actors:** Returns Clerk, Inventory system actor
- **Statement:** The module shall record the receipt of returned goods through INV, shall capture the
  received quantity, condition, and disposition, and shall not credit a return before its receipt is
  confirmed.
- **Preconditions:** The return is `Approved`; the inspection warehouse is available; the goods arrive.
- **Trigger:** The returned goods are received and inspected.
- **Outcome:** The return becomes `Received`; each return line has `quantity_received` and a disposition;
  a stock receipt reference is stored for restocked goods.
- **Rules:** SAL-BR-033, SAL-CALC-008
- **Interfaces:** EXT-SAL-INV-03
- **Acceptance criteria:**
  1. Given an approved return of 4 units, when 4 units are received and marked `RESTOCK`, then the
     return is `Received` and the stock receipt reference is stored.
  2. Given 4 approved units, when only 3 arrive, then 3 are received and the return line remains open
     for the fourth unit or is closed with a reason.
  3. Given an approved return with no confirmed receipt, when a credit is requested, then the module
     rejects it with SAL-E-025.

#### SAL-FR-036 — Issue a return credit

- **Priority:** Must
- **Actors:** Returns Clerk, Credit Controller
- **Statement:** The module shall calculate the return credit from the original invoiced net unit
  price, the received quantity, the configured restocking fee, and the original tax treatment, and shall
  request the credit note from ACR.
- **Preconditions:** The return is `Received`; the original invoice is identified; the credit amount is
  approved.
- **Trigger:** The return is received and the credit is due.
- **Outcome:** A `CreditNoteRequest` is `Issued`; the return becomes `Credited`; the return line records
  the net, tax, and gross credit.
- **Rules:** SAL-BR-034, SAL-BR-030, SAL-CALC-008
- **Interfaces:** EXT-SAL-ACR-03
- **Acceptance criteria:**
  1. Given 4 received units at AED 250.00 with a 10% restocking fee and 5% VAT, when the credit is
     issued, then the return line net credit is AED 900.00, tax is AED 45.00, and gross is AED 945.00.
  2. Given a return quantity greater than the received quantity, when the credit is requested, then the
     module rejects it with SAL-E-024.
  3. Given a credit note returned by ACR with a different amount, when it is recorded, then the module
     opens a reconciliation case and does not silently accept the difference.

#### SAL-FR-037 — Record an exchange or commercial credit

- **Priority:** Should
- **Actors:** Returns Clerk, Sales Manager, Finance Director
- **Statement:** The module shall support a replacement order for returned goods and a commercial credit
  without goods, shall use the original price and tax snapshot unless a documented repricing is
  approved, and shall link the replacement or credit to the original order and return.
- **Preconditions:** The original return is `Received` or the commercial credit is approved; the
  replacement item is available.
- **Trigger:** The customer requests a replacement or a credit without returning goods.
- **Outcome:** A replacement `SalesOrder` linked to the return, or a `CreditNoteRequest` with reason
  `COMMERCIAL_CREDIT`, is created; the original order remains unchanged.
- **Rules:** SAL-BR-034, SAL-BR-030, SAL-BR-006
- **Interfaces:** EXT-SAL-ACR-03
- **Acceptance criteria:**
  1. Given a received return of 4 units and a replacement request, when the replacement order is
     created, then it references the return, uses the original price, and does not duplicate the
     original delivery.
  2. Given a commercial credit without goods of AED 500.00 net, when it is approved by the Finance
     Director, then a credit-note request is created with reason `COMMERCIAL_CREDIT`.
  3. Given a repricing below the original price without approval, when the credit is requested, then
     the module rejects it with SAL-E-026.

### 3.10 Sales Agreements

#### SAL-FR-038 — Maintain a sales agreement

- **Priority:** Should
- **Actors:** Sales Manager, Sales Director
- **Statement:** The module shall record a sales agreement with the customer, legal entity, currency,
  validity period, committed quantity or value, agreed items and prices, and status, and shall track
  consumption from linked call-off orders.
- **Preconditions:** The customer is active; the items and agreed prices are known; the agreement
  approver is authorised.
- **Trigger:** A framework contract or annual volume commitment is negotiated.
- **Outcome:** A `SalesAgreement` exists in status `Draft` or `Active` with committed and consumed
  quantities and values.
- **Rules:** SAL-BR-035, SAL-BR-036
- **Interfaces:** EXT-SAL-MDM-01, EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given a commitment of 1,000 units and call-offs totalling 600 units, when consumption is
     calculated, then 600 units are consumed and 400 remain.
  2. Given a committed value of AED 250,000.00 and consumed value of AED 150,000.00, when a call-off
     of AED 120,000.00 is requested, then the module rejects it with SAL-E-029.
  3. Given an agreement whose end date has passed, when a call-off is attempted, then the module
     rejects it with SAL-E-029 and requires a renewal.

#### SAL-FR-039 — Release a call-off order against an agreement

- **Priority:** Should
- **Actors:** Sales Representative, Sales Manager
- **Statement:** The module shall create a call-off order that references an active sales agreement,
  shall apply the agreed price basis, and shall consume the agreement only when the call-off is
  confirmed, not when it is drafted.
- **Preconditions:** The agreement is `Active`; the call-off date is within the agreement period; the
  requested quantity or value is within the remaining commitment.
- **Trigger:** The customer releases an order under the agreement.
- **Outcome:** A `SalesOrder` with `agreement_id` exists; on confirmation, the agreement consumed
  quantity and value increase by the call-off amount.
- **Rules:** SAL-BR-035, SAL-BR-036, SAL-BR-018
- **Interfaces:** EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given an agreement with 400 units remaining, when a 150-unit call-off is confirmed, then the
     remaining commitment is 250 units.
  2. Given an agreement with 400 units remaining, when a 500-unit call-off is requested, then the
     module rejects it with SAL-E-029.
  3. Given a draft call-off that is cancelled before confirmation, when consumption is recalculated,
     then the agreement commitment is unchanged.

### 3.11 Commission Inputs

#### SAL-FR-040 — Calculate commission inputs

- **Priority:** Could
- **Actors:** Sales Manager, Finance Director
- **Statement:** The module shall calculate an optional commission input for each attributed order line
  from the configured basis, commission rate, and split percentage, excluding tax, freight, and
  unapproved revenue, and shall record the basis and calculation evidence.
- **Preconditions:** The order line has a sales representative; the commission basis and rate are
  configured; the line is invoiced or collected according to the configured basis.
- **Trigger:** An invoice is issued, a receipt is applied, or a commission run is requested.
- **Outcome:** A `CommissionInput` exists in status `Calculated` with basis, rate, amount, split, and
  calculation date.
- **Rules:** SAL-BR-037, SAL-CALC-009
- **Acceptance criteria:**
  1. Given a net revenue of AED 2,565.00, a 2% rate, and a 60/40 split, when commission is calculated,
     then the total commission is AED 51.30, split as AED 30.78 and AED 20.52.
  2. Given a returned credit of AED 900.00 net, when the commission is reversed, then a negative
     commission input of AED 18.00 is created.
  3. Given a line with no commission basis, when calculation is requested, then the module rejects it
     with SAL-E-031.

#### SAL-FR-041 — Export commission inputs

- **Priority:** Could
- **Actors:** Sales Manager, Finance Director
- **Statement:** The module shall export approved commission inputs to the configured external payout
  process with a unique export reference, shall mark them `Exported`, and shall never pay, post, or
  settle commission itself.
- **Preconditions:** Commission inputs are `Calculated` and approved; the export target is configured.
- **Trigger:** A commission period is closed or an export is requested.
- **Outcome:** An export file or message with an export reference is produced; the inputs become
  `Exported`; a replay returns the same export reference.
- **Rules:** SAL-BR-037, SAL-BR-038
- **Interfaces:** None; the export is to an external payout process outside SAL.
- **Acceptance criteria:**
  1. Given 10 approved commission inputs, when the export is produced, then all 10 are `Exported` with
     one export reference.
  2. Given the same export request replayed, when the export reference exists, then the original
     reference is returned and no duplicate lines are produced.
  3. Given an exported input, when a correction is required, then a new reversing input is created and
     the exported input remains unchanged.

### 3.12 Interfaces and Standalone Operation

#### SAL-FR-042 — Consume customer and item master data

- **Priority:** Must
- **Actors:** Order Administrator, Data Steward
- **Statement:** The module shall read the customer and item master data required for selling, shall
  snapshot the legal name, tax registration number, tax category, currency, payment terms, addresses,
  item description, unit of measure, fulfilment type, and tax category onto the transaction, and shall
  reject a blocked customer or item.
- **Preconditions:** The customer and item identifiers are known; MDM is available or an approved
  snapshot exists.
- **Trigger:** A quotation, order, delivery, or return is created.
- **Outcome:** The transaction stores the required master-data snapshot and the master-data reference;
  an unavailable field is marked `UNVERIFIED` and blocks confirmation where policy requires it.
- **Rules:** SAL-BR-003, SAL-BR-039
- **Interfaces:** EXT-SAL-MDM-01, EXT-SAL-MDM-02
- **Acceptance criteria:**
  1. Given an active customer with tax number `100123456700003`, when an order is confirmed, then the
     tax number and tax category are stored on the order snapshot.
  2. Given a customer whose master record changes after confirmation, when the order is read, then the
     confirmed snapshot is unchanged.
  3. Given a blocked item, when it is added to an order, then the module rejects it with SAL-E-002.

#### SAL-FR-043 — Operate in standalone and degraded mode

- **Priority:** Must
- **Actors:** Order Administrator, Finance Director
- **Statement:** The module shall remain usable when an optional peer is absent and shall apply the
  defined degraded mode when a required peer is absent, including service-only selling without
  inventory, queued invoice and credit requests without ACR, a verified manual snapshot without
  MDM, and a documented manual exchange rate without MCR.
- **Preconditions:** A peer interface is unavailable or its stub is installed; the degraded-mode policy
  is configured.
- **Trigger:** A peer call fails, times out, or is not installed.
- **Outcome:** The affected capability is either completed with retained data for later replay or
  blocked with a business error; every degraded result is visibly marked.
- **Rules:** SAL-BR-005, SAL-BR-020, SAL-BR-029
- **Interfaces:** EXT-SAL-MDM-01, EXT-SAL-VAT-01, EXT-SAL-INV-01, EXT-SAL-ACR-01, EXT-SAL-ACR-02,
  EXT-SAL-ACR-03
- **Acceptance criteria:**
  1. Given an absent INV interface and a service-only order, when the order is confirmed, then it is
     approved without a reservation and the delivery is recorded as service acceptance.
  2. Given an absent INV interface and a stock order, when confirmation is attempted, then the module
     blocks confirmation with SAL-E-016 and retains the order as `PendingApproval`.
  3. Given a failed invoice request after delivery, when ACR becomes available, then the queued request
     is replayed with the original idempotency key and exactly one invoice is created.

#### SAL-FR-044 — Publish sales events

- **Priority:** Must
- **Actors:** Order Administrator, Internal Auditor
- **Statement:** The module shall publish a versioned business event for each quotation acceptance,
  order confirmation, order approval, order change, delivery confirmation, return, credit request, and
  commission calculation, with a tenant, ordering key, idempotency key, and payload, and shall retain
  unpublished events for replay.
- **Preconditions:** The business transaction is committed; the event payload is complete.
- **Trigger:** A committed state transition with an external business meaning.
- **Outcome:** An `evt.sal.*` event is available to consumers exactly once in business effect; a replay
  with the same event ID does not create a duplicate effect.
- **Rules:** SAL-BR-038
- **Acceptance criteria:**
  1. Given a confirmed order, when the transaction commits, then one `evt.sal.order.confirmed` event
     with the order ID and totals is available.
  2. Given a consumer replay of the same event ID, when the event is processed, then the consumer
     receives the original result and no second order effect is created.
  3. Given an event that cannot be delivered, when the retained event record is retried, then the event
     is delivered once and its ordering key preserves the order sequence.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| SAL-BR-001 | A quotation is valid from its quotation date to its validity date inclusive; an expired quotation cannot be accepted or converted. | Quotation | Issue, accept, convert | SAL-E-003 |
| SAL-BR-002 | An accepted quotation converts at most once; a converted or accepted quotation is not edited, and a revision creates a new version. | Quotation | Convert, revise | SAL-E-027 |
| SAL-BR-003 | A quotation or order requires an active customer, a legal entity, a currency, valid dates, and at least one line with a positive quantity and a resolved price. | Order | Submit | SAL-E-004 |
| SAL-BR-004 | A customer purchase-order reference is mandatory when the customer or legal-entity policy requires it and is unique per customer and legal entity. | Order | Submit | SAL-E-033 |
| SAL-BR-005 | Confirmation requires complete pricing, a VAT determination for every taxable line, all required approvals, and a passed or approved credit decision. | Order | Confirm | SAL-E-013 |
| SAL-BR-006 | An approved order is changed only through a recorded change; the prior values remain in the change history. | Order | Change | SAL-E-027 |
| SAL-BR-007 | Price resolution follows the configured scope priority, then currency, effective date, unit of measure, and the most specific quantity break. | Pricing | Price | SAL-E-005 |
| SAL-BR-008 | A discount is applied at line level before order level; the effective discount and the actor's authority determine the required approval, and the configured maximum is never exceeded. | Pricing | Discount | SAL-E-006 |
| SAL-BR-009 | A promotion applies only within its dates and eligibility condition; the stacking policy decides whether promotions combine, compete, or exclude each other. | Pricing | Promotion | SAL-E-007 |
| SAL-BR-010 | A selling price below the configured margin floor requires an authorised override with a reason. | Pricing | Override | SAL-E-008 |
| SAL-BR-011 | The price, discount, tax determination, customer, and term snapshots used at confirmation are immutable for that order version. | Pricing | Confirm | SAL-E-010 |
| SAL-BR-012 | VAT owns the tax rate and the determination; SAL records the returned treatment, rate, amount, and rule version and never derives a rate itself. | Tax | Determine | SAL-E-009 |
| SAL-BR-013 | A tax determination is refreshed before an invoice request when a relevant tax input changed; an already invoiced difference is corrected by a credit note, not by editing the invoice. | Tax | Invoice | SAL-E-010 |
| SAL-BR-014 | ATP = MAX(0, on-hand - reserved - safety stock + incoming within the configured horizon); quantities outside the horizon are excluded. | Availability | Check | SAL-E-016 |
| SAL-BR-015 | A stock reservation is requested only for an approved or partially delivered order. | Reservation | Reserve | SAL-E-017 |
| SAL-BR-016 | A partial reservation is accepted when INV confirms less than the requested quantity; the unreserved remainder stays open and visible. | Reservation | Reserve | SAL-E-017 |
| SAL-BR-017 | A reservation is released on cancellation, closure, hold, quantity reduction, or expiry, and the released quantity cannot exceed the reserved quantity. | Reservation | Release | SAL-E-018 |
| SAL-BR-018 | Approval routing uses the configured value, discount, and margin thresholds; the highest required level determines the approval chain. | Approval | Submit | SAL-E-013 |
| SAL-BR-019 | The actor who prepared or requested an item cannot approve it, and an approver must hold the required role. | Approval | Decide | SAL-E-014 |
| SAL-BR-020 | A credit check is performed at the configured step; a blocked check prevents confirmation unless an approved credit exception exists. | Credit | Confirm | SAL-E-011 |
| SAL-BR-021 | A credit exception is approved only by the configured credit authority, within the delegated excess, with a reason and an expiry. | Credit | Override | SAL-E-011 |
| SAL-BR-022 | A delivery is created and released only for an approved order and only for a line with an open quantity. | Delivery | Create, release | SAL-E-020 |
| SAL-BR-023 | A delivery quantity cannot exceed the line's open quantity plus the configured over-delivery tolerance. | Delivery | Create | SAL-E-019 |
| SAL-BR-024 | INV is authoritative for the stock issue or service acceptance; SAL confirms a delivery only on a successful INV confirmation and records its reference. | Delivery | Confirm | SAL-E-021 |
| SAL-BR-025 | A partial delivery is permitted only when configured; the remainder becomes a backorder when backorders are enabled, otherwise it is closed with a waiver. | Delivery | Confirm | SAL-E-022 |
| SAL-BR-026 | A backorder inherits the original price, discount, tax treatment, and terms, and expires on the configured date unless extended by an authorised change. | Backorder | Manage | SAL-E-022 |
| SAL-BR-027 | An over-delivery up to the configured tolerance is accepted and recorded; a quantity beyond the tolerance is rejected. | Delivery | Create | SAL-E-019 |
| SAL-BR-028 | An invoice request cannot exceed the delivered quantity for a stock line or the accepted quantity for a service or milestone line, less prior invoices and credits. | Billing | Request | SAL-E-034 |
| SAL-BR-029 | Every invoice and credit-note request carries an idempotency key; a replay returns the original result and never creates a duplicate. | Billing | Request | SAL-E-032 |
| SAL-BR-030 | A credit note cannot exceed the invoiced amount less prior credits for the same invoice and reason. | Billing | Credit | SAL-E-026 |
| SAL-BR-031 | A return is authorised only within the configured return window measured from the confirmed delivery date. | Return | Authorize | SAL-E-023 |
| SAL-BR-032 | A return quantity cannot exceed the delivered quantity less prior returns for the same delivery line. | Return | Authorize | SAL-E-024 |
| SAL-BR-033 | Returned goods are received and inspected through INV before any credit is requested; the disposition is recorded. | Return | Receive | SAL-E-025 |
| SAL-BR-034 | A return credit uses the original invoiced net unit price and tax treatment, less the configured restocking fee, unless a documented repricing is approved. | Return | Credit | SAL-E-026 |
| SAL-BR-035 | A call-off consumes the sales agreement only when the order is confirmed; consumption cannot exceed the committed quantity or value. | Agreement | Call-off | SAL-E-029 |
| SAL-BR-036 | A call-off is accepted only when the agreement is active and the call-off date is within the agreement period. | Agreement | Call-off | SAL-E-029 |
| SAL-BR-037 | Commission is calculated only on the configured basis, excluding tax, freight, and unapproved revenue; a return creates a reversing commission input. | Commission | Calculate | SAL-E-031 |
| SAL-BR-038 | Every published event has a unique event ID, a version, a tenant, an ordering key, and an idempotency key; a replay has no second business effect. | Events | Publish | SAL-E-032 |
| SAL-BR-039 | Amounts are added only within one currency; a cross-currency comparison uses the functional-currency conversion with a recorded rate and date. | All | Any | SAL-E-030 |
| SAL-BR-040 | An order is cancelled only when no confirmed delivery or invoice exists; after delivery, the remainder is closed or returned instead. | Order | Cancel | SAL-E-028 |
| SAL-BR-041 | An order is closed only when delivery and billing are complete or the remainder is formally waived with the required authority. | Order | Close | SAL-E-028 |
| SAL-BR-042 | Order changes, approvals, delivery confirmations, returns, and credit requests are append-only; corrections create a new record that references the corrected one. | Audit | Any | SAL-E-027 |

### 4.2 Calculation Rules

#### SAL-CALC-001 — Line net, tax, and document totals

**Formula:**

```text
list_amount      = ROUND_HALF_UP(quantity * list_price, currency_scale)
price_adjustment = ROUND_HALF_UP((list_price - unit_price) * quantity, currency_scale)
line_discount    = ROUND_HALF_UP(quantity * unit_price * discount_percent / 100, currency_scale)
discount_amount  = price_adjustment + line_discount + promotion_discount_amount
                   + order_discount_allocated
net_amount       = list_amount - discount_amount
tax_amount       = VAT determination for the line
gross_amount     = net_amount + tax_amount
subtotal         = SUM(lines.list_amount)
discount_total   = SUM(lines.discount_amount)
net_total        = subtotal - discount_total
tax_total        = SUM(lines.tax_amount)
gross_total      = net_total + tax_total
```

**Rounding:** Each line to the transaction-currency scale; the document totals are the sum of rounded
lines. A rounding residual on a document-level allocation is assigned to the largest line and recorded.

**Example:** 12 units × AED 250.00 = AED 3,000.00; 10% discount = AED 300.00; net = AED 2,700.00; VAT
5% = AED 135.00; gross = AED 2,835.00.

**Edge cases:** A zero-price sample line is permitted with approval and produces zero tax. A 100%
discount requires Finance Director approval. A one-cent residual from a document-level discount is
assigned to the largest line, never omitted.

#### SAL-CALC-002 — Discount cascade

**Formula:**

```text
FOR EACH line:
    price_adjustment      = ROUND_HALF_UP((list_price - unit_price) * quantity, currency_scale)
    line_discount         = ROUND_HALF_UP(quantity * unit_price * discount_percent / 100,
                                          currency_scale)
    line_net_before_order = list_amount - price_adjustment - line_discount
                            - promotion_discount_amount
order_discount = ROUND_HALF_UP(SUM(line_net_before_order) * order_discount_percent / 100,
                               currency_scale)
FOR EACH line:
    order_discount_allocated = ROUND_HALF_UP(order_discount * line_net_before_order
                                             / SUM(line_net_before_order), currency_scale)
    discount_amount = price_adjustment + line_discount + promotion_discount_amount
                      + order_discount_allocated
    net_amount      = list_amount - discount_amount
order_net = SUM(lines.net_amount)
```

**Rounding:** Each discount at the currency scale; the order discount is allocated across lines in
proportion to line net, with the residual to the largest line.

**Example:** One line of AED 2,700.00 net after its 10% line discount; order discount 5% = AED 135.00
allocated to the line; final line net AED 2,565.00; VAT 5% = AED 128.25; gross AED 2,693.25. With two
lines of AED 2,700.00 and AED 1,800.00, the 5% order discount of AED 225.00 is allocated as AED 135.00
and AED 90.00, and the final line nets are AED 2,565.00 and AED 1,710.00.

**Edge cases:** The order discount base is the net after line discounts, price adjustments, and promotions, never
the list amount. A discount that produces a negative line net is rejected. The combined effective discount is
`1 - (net_total / subtotal)`.

#### SAL-CALC-003 — Promotion allocation

**Formula:**

```text
promotion_total = ROUND_HALF_UP(SUM(eligible_line_net) * promotion_percent / 100, currency_scale)
line_share      = ROUND_HALF_UP(promotion_total * line_net / SUM(eligible_line_net), currency_scale)
residual        = promotion_total - SUM(line_share)
```

**Rounding:** Currency scale; each share is stored in the line's `promotion_discount_amount`, and the
residual is applied to the largest eligible line.

**Example:** Eligible lines AED 2,700.00 and AED 1,800.00; 10% promotion = AED 450.00; shares
AED 270.00 and AED 180.00; residual AED 0.00.

**Edge cases:** A fixed-amount promotion of AED 100.00 across three equal lines allocates AED 33.33,
AED 33.33, and AED 33.34. A free-goods promotion values the free quantity at the current list price and
reduces net revenue, not tax. An exclusive promotion cannot share a line with another promotion.

#### SAL-CALC-004 — Tax-inclusive price decomposition

**Formula:**

```text
net_amount = ROUND_HALF_UP(gross_amount / (1 + tax_rate / 100), currency_scale)
tax_amount = gross_amount - net_amount
```

**Rounding:** Currency scale at the final net; the tax is the difference so that net plus tax equals the
stated gross exactly.

**Example:** Gross AED 1,050.00 at 5% → net AED 1,000.00; tax AED 50.00.

**Edge cases:** A zero rate returns the gross as net and zero tax. A negative gross is invalid for a
sale. The rate is always the rate returned by VAT, never a rate stored in SAL.

#### SAL-CALC-005 — Available-to-promise

**Formula:**

```text
incoming_in_horizon = SUM(incoming_quantity WHERE incoming_date <= as_of + horizon_days)
ATP = MAX(0, on_hand_quantity - reserved_quantity - safety_stock_quantity + incoming_in_horizon)
```

**Rounding:** Quantity scale; ATP is a quantity, never a monetary amount.

**Example:** On hand 500; reserved 120; safety stock 50; incoming 200 within 30 days → ATP 530.

**Edge cases:** Incoming beyond the horizon is excluded. A negative result is reported as zero and a
shortage. Safety stock is excluded only when the configured policy permits selling into safety stock.

#### SAL-CALC-006 — Margin percentage

**Formula:**

```text
net_unit_price = net_amount / quantity
margin_percent = ROUND_HALF_UP((net_unit_price - standard_cost) / net_unit_price * 100, 2)
```

**Rounding:** Two decimals.

**Example:** Net price AED 100.00; standard cost AED 70.00 → margin 30.00%. Net price AED 90.00 →
margin 22.22%, below a 25% floor.

**Edge cases:** A zero price makes margin undefined and requires an override. A zero cost gives 100%.
A negative margin is always below the floor and requires Finance Director approval.

#### SAL-CALC-007 — Approval and credit basis in functional currency

**Formula:**

```text
functional_amount = ROUND_HALF_UP(transaction_amount * rate, functional_currency_scale)
available_credit  = credit_limit - current_exposure - open_order_exposure_when_configured
shortfall         = MAX(0, order_amount - available_credit)
```

**Rounding:** Functional-currency scale; the rate carries at least 12 significant digits.

**Example:** USD 10,000.00 at 3.6725 AED/USD = AED 36,725.00, below the AED 50,000.00 level-1
threshold. Credit limit AED 50,000.00, exposure AED 42,000.00, order AED 10,000.00 → available
AED 8,000.00; shortfall AED 2,000.00.

**Edge cases:** A missing rate raises SAL-E-035. The same currency uses rate 1. A credit decision uses
the functional-currency amount, not the transaction amount.

#### SAL-CALC-008 — Return credit

**Formula:**

```text
gross_line_value = ROUND_HALF_UP(quantity_received * original_net_unit_price, currency_scale)
restocking_fee   = ROUND_HALF_UP(gross_line_value * fee_percent / 100, currency_scale)
net_credit       = gross_line_value - restocking_fee
tax_credit       = ROUND_HALF_UP(net_credit * original_tax_rate / 100, currency_scale)
gross_credit     = net_credit + tax_credit
```

**Rounding:** Currency scale; the fee is rounded before subtraction. The original net unit price is
the invoiced net amount divided by the invoiced quantity, not the current list price.

**Example:** 4 units × AED 250.00 = AED 1,000.00; 10% fee = AED 100.00; net credit AED 900.00; VAT 5% =
AED 45.00; gross credit AED 945.00.

**Edge cases:** The fee cannot exceed the line value. A tax-exempt return has zero tax. A partially
received return credits only the received quantity.

#### SAL-CALC-009 — Commission input

**Formula:**

```text
commission_amount = ROUND_HALF_UP(basis_amount * commission_rate / 100, currency_scale)
primary_share     = ROUND_HALF_UP(commission_amount * split_percent / 100, currency_scale)
secondary_share   = commission_amount - primary_share
```

**Rounding:** Currency scale; the residual stays with the primary representative so the shares equal the
total.

**Example:** Basis AED 2,565.00; rate 2% → AED 51.30; 60/40 split → AED 30.78 and AED 20.52.

**Edge cases:** A return basis is negative and creates a reversing input. A 100/0 split assigns the whole
amount to the primary representative. Tax and freight are excluded from the basis.

#### SAL-CALC-010 — Fulfilment percentage and backorder quantity

**Formula:**

```text
net_delivered = delivered_quantity - replacement_return_quantity
open_quantity = MAX(0, quantity - cancelled_quantity - net_delivered)
fulfilment_pct = MIN(100, ROUND_HALF_UP(net_delivered / (quantity - cancelled_quantity) * 100, 2))
backorder_quantity = open_quantity when backorders are enabled and the order is open
```

**Rounding:** Quantity scale for quantities; two decimals for the percentage.

**Example:** Ordered 100; delivered 60; 5 returned for replacement; cancelled 0 → net delivered 55;
open 45; fulfilment 55.00%.

**Edge cases:** A credit-only return is handled by an approved change that reduces the ordered and
delivered quantities by the same amount, so no backorder is created. A fully waived remainder makes the
open quantity zero. An over-delivery above the ordered quantity is capped at the tolerance and does not
increase the open quantity. A fully cancelled order has no fulfilment percentage and is reported as
cancelled.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| SAL-VR-001 | Quotation validity date is on or after the quotation date. | SAL-E-003 |
| SAL-VR-002 | Every order and quotation line has a positive quantity and a valid unit of measure. | SAL-E-004 |
| SAL-VR-003 | Discount percentages are between 0 and 100 and discount amounts do not exceed the base. | SAL-E-006 |
| SAL-VR-004 | Unit prices and standard costs are zero or positive. | SAL-E-005 |
| SAL-VR-005 | All line amounts use the document currency. | SAL-E-030 |
| SAL-VR-006 | A tax determination currency equals the line currency and its reference is present. | SAL-E-009 |
| SAL-VR-007 | Delivery quantity is positive and within the open quantity plus tolerance. | SAL-E-019 |
| SAL-VR-008 | Return quantity is within the delivered quantity less prior returns. | SAL-E-024 |
| SAL-VR-009 | Credit note amount is within the invoice amount less prior credits. | SAL-E-026 |
| SAL-VR-010 | An approver is not the requester or preparer of the same item. | SAL-E-014 |
| SAL-VR-011 | Reserved quantity does not exceed ATP or the line's open quantity. | SAL-E-017 |
| SAL-VR-012 | Call-off quantity and value are within the agreement's remaining commitment. | SAL-E-029 |
| SAL-VR-013 | Commission rate and split percentages are between 0 and 100. | SAL-E-031 |
| SAL-VR-014 | Split percentages for multiple representatives sum to 100.00%. | SAL-E-031 |
| SAL-VR-015 | Document numbers are unique per tenant, legal entity, and document type. | SAL-E-001 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| SAL-E-001 | Duplicate document number. | The generated or supplied document number already exists for the tenant, legal entity, and document type. | Use the next sequence number or open the existing document. |
| SAL-E-002 | Customer or item unavailable or blocked. | The customer or item is inactive or blocked, or master data is missing. | Correct the master record or select another customer or item. |
| SAL-E-003 | Invalid or expired date. | Validity is before the quotation date, or acceptance or conversion occurs after expiry. | Correct the date or create a new quotation version. |
| SAL-E-004 | Invalid line data. | Quantity, unit of measure, price, or line completeness is invalid. | Correct the line and resubmit. |
| SAL-E-005 | No applicable price or conflicting price list. | No active price list or entry matches, or two lists conflict at the same priority. | Maintain or correct the price list, or use an approved override. |
| SAL-E-006 | Discount exceeds authority or maximum. | The discount is above the actor's authority or the configured maximum. | Route to the next approver or reduce the discount. |
| SAL-E-007 | Promotion not applicable or incompatible. | The promotion is expired, ineligible, or conflicts with another promotion's stacking policy. | Remove the promotion or choose a compatible one. |
| SAL-E-008 | Margin below the configured floor. | The selling price produces a margin below the floor without an approved override. | Obtain a Pricing Manager or Finance Director override with a reason. |
| SAL-E-009 | VAT determination unavailable. | VAT is unreachable or returns no determination for a taxable line. | Retry, install the stub, or correct the customer or item tax data. |
| SAL-E-010 | Tax result stale or mismatched. | A relevant tax input changed after confirmation, or the returned tax differs from the snapshot. | Refresh before invoicing; after invoicing, raise a credit-note request. |
| SAL-E-011 | Credit limit exceeded. | The order amount exceeds available credit and no valid exception exists. | Collect payment, reduce the order, or obtain a credit exception. |
| SAL-E-012 | Credit check unavailable or expired. | ACR is unavailable or the credit decision is older than the configured validity. | Retry, or obtain a recorded Finance Director override. |
| SAL-E-013 | Required approval not obtained. | The order is confirmed before all required approval levels are complete. | Complete the approval chain. |
| SAL-E-014 | Self-approval prohibited. | The approver is the requester or preparer of the same item. | Route to an independent approver. |
| SAL-E-015 | Action not permitted in the current state or role. | The actor lacks the role, or the order or quotation is not in a state that permits the action. | Use an authorised actor or correct the state. |
| SAL-E-016 | Insufficient availability. | ATP or reservation is insufficient for the requested stock quantity. | Reduce the quantity, change the date, or record a backorder. |
| SAL-E-017 | Reservation rejected. | INV rejects the reservation, or the order is not approved. | Correct the order or stock data and retry. |
| SAL-E-018 | Reservation expired or consumed. | The reservation expired or was consumed by another delivery. | Request a new reservation before delivery. |
| SAL-E-019 | Delivery exceeds the open quantity. | The delivery quantity is above the open quantity plus tolerance. | Reduce the quantity or create a new order line. |
| SAL-E-020 | Delivery not releasable. | The order is not approved, the delivery is not ready, or INV rejects the release. | Correct the order or delivery and retry. |
| SAL-E-021 | Duplicate or conflicting delivery confirmation. | The same delivery or movement is confirmed twice, or the delivery is already terminal. | Return the original confirmation; do not create a second movement. |
| SAL-E-022 | Partial delivery or backorder not permitted or expired. | Partial delivery is disabled, backorders are disabled, the backorder expired, or the promised date is invalid. | Enable the policy, close the remainder with a waiver, or create a new order. |
| SAL-E-023 | Return window expired. | The request date is after the delivery date plus the configured return window. | Reject the return or obtain a Finance Director exception. |
| SAL-E-024 | Return quantity exceeds the returnable balance. | The requested quantity exceeds delivered less prior returns. | Reduce the quantity or correct the delivery reference. |
| SAL-E-025 | Return not authorised or not received. | The return is not approved, or the goods are not received before a credit request. | Complete the approval and receipt steps. |
| SAL-E-026 | Credit note rejected or exceeds the balance. | ACR rejects the request, or the credit exceeds the invoice less prior credits. | Correct the amount, reason, or invoice reference, or obtain approval. |
| SAL-E-027 | Immutable record or invalid change. | An edit targets an approved, delivered, invoiced, or converted record, or a change reduces below delivered quantity. | Create a new version, a change request, or a credit note. |
| SAL-E-028 | Cancellation or closure not allowed. | A delivery or invoice exists, or the remainder is not properly waived. | Use a return or an approved closure of the remainder. |
| SAL-E-029 | Sales agreement exhausted or not valid. | The call-off exceeds the remaining commitment, or the agreement is expired, suspended, or terminated. | Reduce the call-off, renew, or use a standard order. |
| SAL-E-030 | Currency mismatch. | Amounts from different currencies are added or compared without conversion. | Convert with a recorded rate and date, or correct the currency. |
| SAL-E-031 | Commission basis or split invalid. | The basis is missing, or the rate or split is outside 0–100%. | Correct the commission configuration or attribution. |
| SAL-E-032 | Idempotency conflict. | The same idempotency key is reused with a different payload, or the event ID already exists with different content. | Use a new key for a new request; replay the original payload for a retry. |
| SAL-E-033 | Customer purchase-order reference missing or duplicated. | The reference is required but absent, or it already exists for the customer and legal entity. | Enter the correct reference or open the existing order. |
| SAL-E-034 | Invoice exceeds the billable quantity. | The requested invoice quantity exceeds delivered or accepted less prior invoices and credits. | Reduce the quantity or deliver the remaining goods first. |
| SAL-E-035 | Exchange rate unavailable. | No rate exists for the currency pair and date, and no manual rate is recorded. | Enter a documented manual rate or obtain the rate from MCR. |

---

## 5. Algorithms

### 5.1 SAL-ALG-001 — Price an order line

**Inputs:** Customer, legal entity, item, quantity, unit of measure, transaction date, currency, price
lists, promotions, an approved price override when present, discount authority, cost, and
configuration.

**Outputs:** A price snapshot with list price, unit price, discount, promotion, margin, and price
source.

**Preconditions:** The customer and item are active; the transaction date is inside the document
period.

**Postconditions:** The selected price list and entry are recorded; the line net and margin are
calculated; no price below the floor is accepted without an override.

```text
STEPS:
  1. LET candidates := ACTIVE price lists FOR customer, customer group, channel, and GENERAL
       WHERE currency = line.currency AND valid_from <= line.date AND
             (valid_to IS NULL OR valid_to >= line.date)
  2. ORDER candidates BY configured scope priority, priority DESC, valid_from DESC
  3. LET list := first candidate with an entry FOR item, uom
       WHERE min_quantity <= line.quantity AND entry is ACTIVE
  4. IF no list THEN RAISE SAL-E-005
  5. LET entry := eligible entry with the greatest min_quantity
  6. LET list_price := entry.unit_price
  7. LET unit_price := price_override WHEN present ELSE list_price
  8. LET promotion_discount := 0
  9. FOR EACH promotion IN eligible promotions FOR the line, ORDER BY priority DESC:
       IF stacking policy permits THEN
         promotion_discount := promotion_discount + promotion_amount(promotion, line)
 10. LET price_adjustment := ROUND_HALF_UP((list_price - unit_price) * quantity, currency_scale)
 11. LET line_discount := ROUND_HALF_UP(quantity * unit_price * discount_pct / 100, currency_scale)
 12. LET net := ROUND_HALF_UP(quantity * list_price, currency_scale)
                - price_adjustment - line_discount - promotion_discount
 13. LET margin := margin_percent(net / quantity, standard_cost)
 14. IF margin IS UNDEFINED OR margin < floor THEN RAISE SAL-E-008 unless an override is present
 15. RETURN price snapshot {list_price, unit_price, price_adjustment, line_discount,
                            promotion_discount, net, promotion_ids, margin, source}
```

**Errors:** SAL-E-005, SAL-E-007, SAL-E-008, SAL-E-030.

**Example:** Customer list AED 240.00, general list AED 250.00, quantity 12, quantity break at 10 units
AED 235.00 → the customer list and the 10-unit break apply at AED 235.00; a 10% line discount gives
AED 2,538.00 net before order discount.

### 5.2 SAL-ALG-002 — Route and record approval

**Inputs:** Order net total, effective discount, margin, transaction currency, functional currency,
exchange rate, approval matrix, and actor roles.

**Outputs:** The required approval chain and one approval record per level.

**Preconditions:** The order is complete enough to price; the approval matrix is effective.

**Postconditions:** The order is `PendingApproval` until every required level is approved; the basis
amount, currency, rate, and approver are recorded.

```text
STEPS:
  1. LET basis := convert_to_functional(order.net_total, order.currency, order.date)
  2. LET level := 0
  3. IF margin IS UNDEFINED OR margin < floor OR discount >= 100 THEN level := 3
     ELSE IF basis >= CFG-002 OR discount > 20% THEN level := 2
     ELSE IF basis >= CFG-001 OR discount > CFG-003 THEN level := 1
  4. IF level = 0 THEN RETURN {required: false, chain: []}
  5. LET chain := approval roles FROM level 1 TO level
  6. FOR EACH role IN chain:
       CREATE ApprovalRecord{document_type: SALES_ORDER, document_id: order.id,
         level: role.level, required_role: role.name, basis_amount: basis,
         currency: functional_currency, status: Pending}
  7. IF actor(requested_by) = any approver in chain THEN RAISE SAL-E-014 on decision
  8. WHEN the lowest pending level is approved THEN advance to the next level
  9. WHEN all levels are Approved THEN order.status := Approved
 10. RETURN chain
```

**Errors:** SAL-E-013, SAL-E-014, SAL-E-035.

**Example:** Order net AED 2,565.00 and effective discount 14.50% → level 1 because 14.50% exceeds the
10% level-1 discount threshold but not the 20% level-2 threshold; the Sales Manager record is created,
and the order becomes `Approved` when that approval is recorded.

### 5.3 SAL-ALG-003 — Check ATP and reserve

**Inputs:** Approved order lines, warehouse, item, need date, ATP horizon, reservation method, and
inventory availability.

**Outputs:** ATP per line, a reservation request, reserved quantity, shortage, and reservation status.

**Preconditions:** The order is approved; every stock line has a warehouse and a need date.

**Postconditions:** Reserved quantity never exceeds ATP or the line's open quantity; the shortage is
visible and may become a backorder.

```text
STEPS:
  1. FOR EACH stock line IN order:
       LET view := availability(item, warehouse, as_of)
       LET incoming := SUM(view.incoming WHERE incoming_date <= as_of + CFG-012)
       LET atp := MAX(0, view.on_hand - view.reserved - view.safety + incoming)
       LET request := MIN(line.open_quantity, atp)
       IF request = 0 THEN CONTINUE
       LET result := INV.request_reservation(item, warehouse, request, line.need_date,
                                             order.id, idempotency_key)
       IF result.status = REJECTED THEN RAISE SAL-E-017
       line.reserved_quantity := result.reserved_quantity
       line.reservation_id := result.reservation_id
       line.shortage := line.open_quantity - result.reserved_quantity
  2. SET order.reservation_status := RESERVED, PARTIAL, or NONE
  3. RETURN reservation results and shortages
```

**Errors:** SAL-E-016, SAL-E-017, SAL-E-018.

**Example:** Requested 600 units; on hand 500, reserved 120, safety 50, incoming 200 within 30 days →
ATP 530; INV reserves 530; shortage 70 remains open.

### 5.4 SAL-ALG-004 — Plan delivery and backorder

**Inputs:** Order lines, open quantities, selected delivery quantities, partial-delivery policy,
backorder policy, over-delivery tolerance, and delivery date.

**Outputs:** A delivery plan, confirmed delivery quantities, open quantities, backorder quantities, and
order progress.

**Preconditions:** The order is approved; the delivery date is not before the order date.

**Postconditions:** Delivered plus cancelled never exceeds ordered; a backorder quantity has a promised
and expiry date; the order status reflects delivery progress.

```text
STEPS:
  1. FOR EACH selected line:
       LET limit := line.open_quantity * (1 + tolerance)
       IF line.delivery_quantity > limit THEN RAISE SAL-E-019
       APPEND DeliveryLine{order_line, quantity: line.delivery_quantity}
  2. CREATE Delivery{status: Draft}; SET status := Ready
  3. RELEASE delivery TO INV; WAIT FOR confirmation
  4. IF confirmation fails THEN SET status := Failed; RAISE SAL-E-020
  5. FOR EACH confirmed line:
       line.delivered_quantity := line.delivered_quantity + confirmed_quantity
       line.open_quantity := line.quantity - line.cancelled - line.delivered
         + line.replacement_return_quantity
  6. IF any open_quantity > 0:
       IF partial delivery allowed AND backorders enabled THEN
         line.backorder_quantity := open_quantity
         line.backorder_expiry := delivery_date + CFG-016
       ELSE
         close remainder with waiver evidence
  7. SET order.delivery_status := PARTIALLY_DELIVERED or DELIVERED
  8. SET order.status := PartiallyDelivered or Delivered
  9. RETURN delivery plan and backorders
```

**Errors:** SAL-E-019, SAL-E-020, SAL-E-021, SAL-E-022.

**Example:** Ordered 100; delivered 60; 5 returned for replacement → net delivered 55, open 45,
fulfilment 55.00%; if backorders are enabled the 45 units are the backorder quantity.

### 5.5 SAL-ALG-005 — Authorise and process a return

**Inputs:** Delivery, original invoice, return request lines, reason, return window, prior returns,
inspection warehouse, and disposition.

**Outputs:** A return authorisation, received quantities, dispositions, credit amounts, and a
credit-note request.

**Preconditions:** The delivery is confirmed; the original invoice is known when a credit is expected.

**Postconditions:** Returned quantity never exceeds delivered less prior returns; credit is requested
only after receipt; the credit matches the received quantity and approved fee.

```text
STEPS:
  1. LET window_end := delivery.confirmed_date + CFG-018
  2. IF request.date > window_end THEN RAISE SAL-E-023
  3. FOR EACH request line:
       LET returnable := delivery_line.quantity - SUM(prior returns for delivery_line)
       IF request.quantity > returnable THEN RAISE SAL-E-024
  4. CREATE ReturnAuthorization{status: Requested}
  5. IF approval required THEN route to Sales Manager or Finance Director
  6. SET status := Approved; RECEIVE goods THROUGH INV
  7. FOR EACH received line:
       line.quantity_received := confirmed receipt
       line.disposition := RESTOCK, SCRAP, REPAIR, or QUARANTINE
  8. SET status := Received
  9. FOR EACH received line:
       LET gross := quantity_received * original_unit_price
       LET fee := ROUND_HALF_UP(gross * CFG-019 / 100, currency_scale)
       LET net := gross - fee
       LET tax := ROUND_HALF_UP(net * original_tax_rate / 100, currency_scale)
       APPEND credit line {net, tax, gross: net + tax}
 10. CREATE CreditNoteRequest{status: Requested}; SUBMIT TO ACR
 11. WHEN ACR issues THEN SET return.status := Credited
 12. RETURN authorisation and credit evidence
```

**Errors:** SAL-E-023, SAL-E-024, SAL-E-025, SAL-E-026.

**Example:** 4 units at AED 250.00; 10% restocking fee; 5% VAT → gross value AED 1,000.00, fee
AED 100.00, net credit AED 900.00, tax AED 45.00, gross credit AED 945.00.

### 5.6 SAL-ALG-006 — Compute commission inputs

**Inputs:** Confirmed order lines, invoices, credits, sales representatives, commission basis, rate,
split percentages, and returns.

**Outputs:** Commission inputs per representative and line, including reversals.

**Preconditions:** The commission basis is configured; the line is attributed to at least one
representative.

**Postconditions:** The sum of representative shares equals the commission amount; tax, freight, and
unapproved revenue are excluded; a return creates a reversing input.

```text
STEPS:
  1. FOR EACH eligible order line:
       LET basis := invoiced_net OR collected_net OR booked_net per CFG-023
       LET basis := basis - tax - freight - unapproved_revenue
       IF basis IS NULL THEN RAISE SAL-E-031
       LET amount := ROUND_HALF_UP(basis * CFG-022 / 100, currency_scale)
       LET primary := ROUND_HALF_UP(amount * primary_split / 100, currency_scale)
       LET secondary := amount - primary
       CREATE CommissionInput{status: Calculated, basis, amount, splits}
  2. FOR EACH received return line:
       LET reversal := ROUND_HALF_UP(credit_net * CFG-022 / 100, currency_scale)
       CREATE CommissionInput{status: Calculated, basis: -credit_net, amount: -reversal}
  3. RETURN commission inputs
```

**Errors:** SAL-E-031.

**Example:** Net revenue AED 2,565.00 at 2% → AED 51.30; 60/40 split → AED 30.78 and AED 20.52.

### 5.7 SAL-ALG-007 — Reconcile order fulfilment and billing

**Inputs:** Order, order lines, confirmed deliveries, returns, invoices, credits, and configuration.

**Outputs:** Delivered, returned, open, invoiced, credited, billable, and fulfilment percentages, with
reconciliation exceptions.

**Preconditions:** The order is approved or later; delivery and invoice references are available.

**Postconditions:** Every line reconciles to its deliveries, returns, invoices, and credits; a variance
opens an exception and never silently changes a confirmed quantity.

```text
STEPS:
  1. FOR EACH order line:
       LET delivered := SUM(confirmed delivery lines)
       LET returned := SUM(received return lines)
       LET replacement_returns := SUM(received return lines WHERE replacement is required)
       LET net_delivered := delivered - replacement_returns
       LET open := quantity - cancelled - net_delivered
       LET invoiced := SUM(issued invoice lines)
       LET credited := SUM(issued credit lines)
       LET billable := net_delivered - invoiced + credited
       LET fulfilment := ROUND_HALF_UP(net_delivered / (quantity - cancelled) * 100, 2)
       IF invoiced - credited > net_delivered THEN
         OPEN exception{type: OVER_BILLED, amount: invoice_gap}
       IF billable < 0 THEN OPEN exception{type: BILLING_EXCEEDS_FULFILMENT}
  2. SET order.delivery_status and order.billing_status FROM the line results
  3. RETURN reconciliation with exceptions
```

**Errors:** SAL-E-034.

**Example:** Ordered 100; delivered 60; returned 0; invoiced 60; credited 0 → open 40, fulfilment
60.00%, billable 0.00. If 70 units had been invoiced, the reconciliation would open an over-billing
exception of 10 units.

---

## 6. End-to-End Processes

### 6.1 SAL-PROC-001 — Quotation to sales order

**Purpose:** Turn a customer request into an accepted offer and one confirmed sales order.

**Actors:** Sales Representative, Pricing Manager, Sales Manager, Customer.

**Trigger:** A customer requests an offer.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Sales Representative | Create the quotation with customer, validity, and lines. | SAL-FR-001, SAL-FR-042 | Draft quotation |
| 2 | Sales Representative | Price the lines and apply permitted discounts. | SAL-FR-002, SAL-FR-012, SAL-FR-013 | Priced lines |
| 3 | Pricing Manager | Approve any price override below the published list. | SAL-FR-015, SAL-BR-010 | Override evidence |
| 4 | Sales Representative | Request VAT determination for every taxable line. | SAL-FR-016, SAL-BR-012 | Tax snapshot |
| 5 | Sales Representative | Issue the quotation and record acceptance. | SAL-FR-003, SAL-BR-001 | Issued or Accepted quotation |
| 6 | Sales Representative | Convert the accepted quotation to an order. | SAL-FR-004, SAL-BR-002 | Draft order |
| 7 | Sales Representative | Submit the order for approval and credit. | SAL-FR-021, SAL-FR-023 | PendingApproval order |

**Outputs:** An accepted quotation, a linked order, a price and tax snapshot, and approval evidence.

**Exceptions:** An expired quotation requires a new version. A blocked customer stops conversion. A price
below the floor requires an override before issue.

### 6.2 SAL-PROC-002 — Order approval and credit clearance

**Purpose:** Approve the commercial terms and clear the customer's credit before the commitment is
confirmed.

**Actors:** Sales Manager, Sales Director, Finance Director, Credit Controller.

**Trigger:** The order is submitted or a change requires reapproval.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Sales Representative | Submit the complete order. | SAL-FR-008, SAL-BR-005 | PendingApproval order |
| 2 | System actor | Convert the value to functional currency and route the approval chain. | SAL-FR-021, SAL-CALC-007 | Approval records |
| 3 | Sales Manager or Sales Director | Approve the commercial terms within authority. | SAL-FR-022, SAL-BR-019 | Approved levels |
| 4 | Credit Controller | Request and evaluate the credit check. | SAL-FR-023, SAL-BR-020 | Credit decision |
| 5 | Credit Controller or Finance Director | Approve a credit exception where required. | SAL-FR-024, SAL-BR-021 | Exception evidence |
| 6 | System actor | Confirm the order when every condition passes. | SAL-FR-008, SAL-BR-005 | Approved order |

**Outputs:** A confirmed order with approval and credit evidence, or a rejected order returned to Draft.

**Exceptions:** A self-approval is blocked. A credit block without an exception keeps the order pending.
An expired credit check requires a new check.

### 6.3 SAL-PROC-003 — Reservation and partial delivery

**Purpose:** Promise, reserve, deliver, and backorder the ordered quantity without overcommitting stock.

**Actors:** Fulfilment Coordinator, Sales Manager, Inventory system actor.

**Trigger:** The order is approved and the reservation method or delivery date requires action.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Fulfilment Coordinator | Check ATP for every stock line. | SAL-FR-018, SAL-BR-014 | ATP and promise date |
| 2 | Fulfilment Coordinator | Request the reservation and accept a partial result. | SAL-FR-019, SAL-BR-016 | Reservation and shortage |
| 3 | Fulfilment Coordinator | Create a delivery for the available quantity. | SAL-FR-025, SAL-BR-023 | Draft delivery |
| 4 | Fulfilment Coordinator | Release the delivery to INV. | SAL-FR-026, SAL-BR-024 | Released delivery |
| 5 | Inventory system actor | Confirm the stock issue. | SAL-FR-027, SAL-BR-024 | Confirmed delivery |
| 6 | Fulfilment Coordinator | Record the partial delivery and create the backorder. | SAL-FR-028, SAL-FR-029, SAL-BR-025 | PartiallyDelivered order |
| 7 | Sales Manager | Close or extend an expiring backorder. | SAL-FR-029, SAL-BR-026 | Closed or extended remainder |

**Outputs:** Confirmed delivery, reservation evidence, open quantity, and backorder register.

**Exceptions:** A stock shortage keeps the delivery Failed and the order unchanged. A delivery beyond
tolerance is rejected. An expired backorder is closed without an invoice.

### 6.4 SAL-PROC-004 — Delivery to invoice

**Purpose:** Bill delivered or accepted quantities and reconcile the invoice to the order.

**Actors:** Fulfilment Coordinator, Order Administrator, Credit Controller.

**Trigger:** A delivery is confirmed or a service milestone is accepted.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Fulfilment Coordinator | Confirm the delivery and the delivered quantity. | SAL-FR-027, SAL-CALC-010 | Confirmed delivery |
| 2 | Order Administrator | Select the billable quantity and prepare the invoice request. | SAL-FR-031, SAL-BR-028 | Invoice request |
| 3 | System actor | Send the revenue, tax, and accounting handoff to ACR. | SAL-FR-031, EXT-SAL-ACR-01 | Invoice result |
| 4 | Order Administrator | Record the invoice reference and update billing progress. | SAL-FR-032, SAL-BR-028 | Billed quantity |
| 5 | Credit Controller | Reconcile invoiced, credited, and delivered quantities. | SAL-FR-032, SAL-ALG-007 | Reconciliation |
| 6 | Order Administrator | Close the order when delivery and billing are complete. | SAL-FR-011, SAL-BR-041 | Closed order |

**Outputs:** Issued invoice reference, billing status, and a reconciled order.

**Exceptions:** A rejected invoice request stays queued and is retried with the same key. An invoice
above the billable quantity is rejected. A tax change after invoicing becomes a credit note.

### 6.5 SAL-PROC-005 — Return to credit note

**Purpose:** Authorise, receive, and credit a customer return without breaking the original sale's
evidence.

**Actors:** Returns Clerk, Sales Manager, Finance Director, Inventory system actor.

**Trigger:** The customer requests a return or reports a problem with delivered goods.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Returns Clerk | Record the return request and validate the window and quantity. | SAL-FR-034, SAL-BR-031, SAL-BR-032 | Return request |
| 2 | Sales Manager or Finance Director | Approve the return. | SAL-FR-034, SAL-BR-033 | Approved return |
| 3 | Inventory system actor | Receive the goods into the inspection warehouse. | SAL-FR-035, EXT-SAL-INV-03 | Receipt |
| 4 | Returns Clerk | Record the disposition and received quantity. | SAL-FR-035, SAL-BR-033 | Received return |
| 5 | Returns Clerk | Calculate the credit and request the credit note. | SAL-FR-036, SAL-CALC-008 | CreditNoteRequest |
| 6 | Credit Controller | Confirm the ACR credit-note result and reconcile. | SAL-FR-036, SAL-BR-030 | Credited return |
| 7 | Returns Clerk | Close the return or create a replacement order. | SAL-FR-037, SAL-BR-034 | Closed or replaced |

**Outputs:** Return authorisation, receipt, disposition, credit note, and reconciliation.

**Exceptions:** An expired window is rejected unless a Finance Director exception is recorded. A credit
above the invoice balance is rejected. Goods received twice create a duplicate-receipt case.

### 6.6 SAL-PROC-006 — Sales agreement call-off

**Purpose:** Release committed volume or value under a framework agreement without exceeding the
commitment.

**Actors:** Sales Representative, Sales Manager, Sales Director.

**Trigger:** The customer releases an order under an active agreement.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Sales Manager | Activate the agreement with committed quantity, value, period, and price basis. | SAL-FR-038, SAL-BR-036 | Active agreement |
| 2 | Sales Representative | Create the call-off order and link the agreement. | SAL-FR-039, SAL-BR-035 | Draft call-off |
| 3 | System actor | Validate the remaining commitment and agreed price. | SAL-FR-039, SAL-CALC-007 | Validated call-off |
| 4 | Sales Manager | Approve and confirm the call-off. | SAL-FR-008, SAL-FR-022 | Confirmed call-off |
| 5 | System actor | Consume the agreement quantity and value. | SAL-FR-039, SAL-BR-035 | Updated consumption |
| 6 | Sales Manager | Suspend, renew, or terminate the agreement at period end. | SAL-FR-038, SAL-BR-036 | Agreement status |

**Outputs:** Confirmed call-off and updated agreement consumption.

**Exceptions:** A call-off above the remainder is rejected. An expired or suspended agreement blocks
call-offs. A cancelled draft call-off consumes nothing.

### 6.7 SAL-PROC-007 — Order change and cancellation

**Purpose:** Change or cancel a commitment without losing the audit trail or breaking downstream
documents.

**Actors:** Sales Representative, Sales Manager, Sales Director, Order Administrator.

**Trigger:** The customer changes or cancels, or the company withdraws the commitment.

| Step | Actor | Action | Control | Output |
|---|---|---|---|---|
| 1 | Sales Representative | Record the change request with before and after values. | SAL-FR-010, SAL-BR-042 | Pending change |
| 2 | System actor | Check the change against delivered and invoiced quantities and the change threshold. | SAL-FR-010, SAL-BR-006 | Change decision |
| 3 | Sales Manager or Sales Director | Approve a change above the configured threshold. | SAL-FR-022, SAL-BR-018 | Approved change |
| 4 | Order Administrator | Apply the change and adjust reservations. | SAL-FR-010, SAL-FR-020 | Updated order |
| 5 | Sales Manager | Cancel before delivery, or close the remainder after delivery. | SAL-FR-011, SAL-BR-040, SAL-BR-041 | Cancelled or Closed order |
| 6 | Order Administrator | Confirm that no open delivery, backorder, or invoice remains. | SAL-FR-032, SAL-ALG-007 | Closure evidence |

**Outputs:** Append-only change history, updated order, released reservations, and closure evidence.

**Exceptions:** A reduction below delivered quantity is rejected. A cancellation after a confirmed
delivery is rejected and converted to a return or a closure of the remainder.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers are MDM (customer and item master), VAT (tax determination), INV
(availability, reservation, delivery, and return receipt), and ACR (credit check, invoice, and credit
note); their local contracts are defined in §7.2 and §7.3, and their stubs in the interface blocks.
The optional peer is MCR (exchange rates); its degraded mode is defined in §7.7. GNL is not an
interface of this module: SAL posts no journals, and ACR performs the posting.

| Data | Owner | SAL access |
|---|---|---|
| Customer master, tax registration, tax category, payment terms, addresses | MDM | Read and snapshot; never write. |
| Item master, unit of measure, fulfilment type, standard cost | MDM | Read and snapshot; never write. |
| On-hand, reserved, safety-stock, incoming stock, stock movements | INV | Request availability, reservation, delivery release, and return receipt; read results. |
| Customer invoice, credit note, receivable, credit limit, exposure | ACR | Request invoice, credit note, and credit check; read results. |
| VAT rate, tax category rules, place of supply, tax determination | VAT | Request determination; store the returned result. |
| Chart of accounts, journals, posting periods | GNL | No access. SAL posts nothing; ACR posts. |
| Quotation, order, delivery, return, price list, promotion, agreement, commission input | SAL | Own, version, and retain. |
| Commission payout, payroll, bank payment | External payout process | Provide commission inputs only. |

**Boundary rules.** SAL never writes stock, receivables, journals, tax rates, customer records, or item
records. A quantity, amount, or status owned by a peer is changed only through the peer's interface.
When a peer rejects a request, SAL records the rejection, keeps its own commercial state consistent,
and retries or escalates through the business process.

### 7.2 Required Inbound Interfaces

This section defines the required inbound data contracts and the optional MCR exchange-rate query used
only when a transaction currency differs from the functional currency.

#### EXT-SAL-MDM-01 — Read customer master (v1.0.0)

- **Direction:** Inbound response to an outbound query (this module → MDM → this module)
- **Dependency:** Required
- **Owner:** MDM
- **Purpose:** Obtain the customer identity, status, currency, payment terms, tax registration, tax
  category, selling scope, sales representative, and addresses needed to quote and sell.
- **Trigger:** A quotation, order, delivery, return, or credit-note request is created or refreshed.
- **Request:** `customer_id`, `legal_entity_id`, `as_of`.
- **Success result:** A `CustomerView` with `status`, `default_currency`, `payment_term_id`,
  `price_list_id`, `tax_registration_number`, `tax_category`, `sales_rep_id`, and addresses.
- **Business errors:** `CUSTOMER_NOT_FOUND`; `CUSTOMER_BLOCKED`; `CUSTOMER_TAX_DATA_MISSING`.
- **Idempotency:** The query key is `customer_id + legal_entity_id + as_of`; a replay returns the same
  snapshot and causes no side effect.
- **Timing:** Before a customer is attached to a document; again before confirmation when the cached
  snapshot is older than the configured freshness.
- **Data ownership:** SAL stores only the snapshot and the `customer_id`; MDM remains the source of
  truth and is never updated by SAL.
- **Standalone stub:** A fixture customer register with an active UAE customer, a blocked customer, an
  export customer, and a customer with missing tax data. The stub returns deterministic records and
  rejects unknown identifiers.
- **Conformance scenarios:**
  1. Active customer `C-100` returns all required fields and can be attached to a quotation.
  2. Blocked customer `C-200` returns `CUSTOMER_BLOCKED`; SAL raises SAL-E-002 and creates no
     document.
  3. A replay of the same query returns the same snapshot values and does not create a second customer
     read record.

#### EXT-SAL-MDM-02 — Read item and service master (v1.0.0)

- **Direction:** Inbound response to an outbound query (this module → MDM → this module)
- **Dependency:** Required
- **Owner:** MDM
- **Purpose:** Obtain the item identity, description, unit of measure, fulfilment type, tax category,
  status, default price, and standard cost.
- **Trigger:** A line is added or its item, unit of measure, or date changes.
- **Request:** `item_id`, `uom`, `as_of`.
- **Success result:** An `ItemView` with `sku`, `description`, `uom`, `item_type`, `tax_category`,
  `default_price`, `standard_cost`, and `status`.
- **Business errors:** `ITEM_NOT_FOUND`; `ITEM_BLOCKED`; `UOM_UNSUPPORTED`.
- **Idempotency:** The query key is `item_id + uom + as_of`; a replay returns the same record without a
  side effect.
- **Timing:** At line entry and again at confirmation when the line facts changed.
- **Data ownership:** SAL snapshots the description, unit of measure, fulfilment type, tax category,
  and cost used; it never changes the item master.
- **Standalone stub:** A fixture item register with a stocked item, a service item, a blocked item, and
  a non-sellable item. The stub returns a standard cost for margin checks.
- **Conformance scenarios:**
  1. Stock item `STK-100` returns `item_type = STOCK`, a valid unit of measure, and a standard cost.
  2. Service item `SVC-100` returns `item_type = SERVICE` and can be confirmed without a stock
     reservation.
  3. Blocked item `STK-900` returns `ITEM_BLOCKED`; SAL raises SAL-E-002.

#### EXT-SAL-VAT-01 — Determine VAT for a sales line (v1.0.0)

- **Direction:** Inbound determination response to an outbound request (this module → VAT → this
  module)
- **Dependency:** Required
- **Owner:** VAT
- **Purpose:** Obtain the tax treatment, tax category, place of supply, rate, tax amount, and rule
  version for a sales line without SAL owning any tax rate.
- **Trigger:** A line is priced or the order is prepared for confirmation or invoicing.
- **Request:** `line_id`, `legal_entity_id`, `customer_id`, `customer_tax_status`,
  `item_tax_category`, `place_of_supply`, `delivery_address`, `document_date`, `net_amount`,
  `currency`.
- **Success result:** `determination_id`, `tax_treatment`, `place_of_supply`, `tax_rate`,
  `tax_amount`, `currency`, `rule_version`, `determined_at`.
- **Business errors:** `TAX_DATA_MISSING`; `PLACE_OF_SUPPLY_UNKNOWN`; `RATE_NOT_FOUND`;
  `DETERMINATION_CONFLICT`.
- **Idempotency:** The request key is a hash of the line facts; the same facts return the same
  determination ID and amount.
- **Timing:** Before confirmation and again before an invoice request when a relevant tax input
  changed; an invoiced amount is never recalculated in place.
- **Data ownership:** SAL stores the returned determination and amount only. The tax rate, tax code,
  and place-of-supply rule remain owned by VAT.
- **Standalone stub:** A stub tax table with a standard 5% treatment, a zero-rated export treatment,
  an exempt treatment, and a deliberately incomplete customer profile for failure testing. The stub
  contains no statutory rate logic beyond the fixture values.
- **Conformance scenarios:**
  1. A standard UAE line with net AED 2,700.00 returns 5% and tax AED 135.00.
  2. An export line with valid evidence returns zero-rated tax and the export treatment.
  3. A line with missing customer tax status returns `TAX_DATA_MISSING`; SAL raises SAL-E-009 and does
     not confirm the order.

#### EXT-SAL-INV-01 — Check availability and request reservation (v1.0.0)

- **Direction:** Inbound availability and reservation result to an outbound request (this module →
  INV → this module)
- **Dependency:** Required for stock-bearing lines; a service-only order does not call this interface.
- **Owner:** INV
- **Purpose:** Obtain ATP for a stock line and ask INV to reserve the quantity for the order line and
  need date.
- **Trigger:** A stock line is added or submitted, or the reservation method reaches its trigger point.
- **Request:** `order_line_id`, `item_id`, `warehouse_id`, `requested_quantity`, `need_date`,
  `reservation_method`, `attempt_reference`.
- **Success result:** `as_of`, `on_hand_quantity`, `reserved_quantity`, `safety_stock_quantity`,
  `incoming_quantity`, `incoming_date`, `reservation_id`, `reserved_quantity`, `expires_at`.
- **Business errors:** `ITEM_NOT_STOCKED`; `WAREHOUSE_CLOSED`; `RESERVATION_REJECTED`;
  `RESERVATION_EXPIRED`.
- **Idempotency:** The reservation key is `order_line_id + attempt_reference`; a replay returns the
  original reservation and never reserves twice.
- **Timing:** At the configured reservation step; before a delivery release and at order confirmation
  when the method is `AT_CONFIRMATION`.
- **Data ownership:** INV owns the stock balance, reservation, and expiry. SAL stores the reservation
  ID and the returned quantities only.
- **Standalone stub:** A fixture stock table with configurable on-hand, reserved, safety-stock, and
  incoming quantities; the stub reserves `MIN(request, ATP)` and records one reservation per attempt
  key.
- **Conformance scenarios:**
  1. On hand 500, reserved 120, safety 50, incoming 200 within the horizon → the stub returns ATP 530.
  2. A request for 600 units returns a reservation of 530 and a shortage of 70.
  3. A replay of the same attempt key returns reservation `RES-1001` and does not increase the
     reserved quantity.

#### EXT-SAL-ACR-02 — Check credit limit and exposure (v1.0.0)

- **Direction:** Inbound credit decision to an outbound request (this module → ACR → this module)
- **Dependency:** Required when the configured credit policy requires a check; optional for a
  prepayment-only customer.
- **Owner:** ACR
- **Purpose:** Compare the customer's credit limit with receivables, overdue amounts, and open order
  exposure before the order becomes a commitment.
- **Trigger:** Order submission, or a change that increases the order value or extends payment terms.
- **Request:** `customer_id`, `legal_entity_id`, `order_amount`, `currency`,
  `include_open_orders`, `as_of`, `order_version`.
- **Success result:** `check_id`, `decision` (`PASS`, `WATCH`, `BLOCK`, `UNKNOWN`), `credit_limit`,
  `current_exposure`, `open_order_exposure`, `available_credit`, `overdue_amount`, `reasons`,
  `checked_at`.
- **Business errors:** `NO_CREDIT_PROFILE`; `CUSTOMER_BLOCKED`; `CHECK_UNAVAILABLE`.
- **Idempotency:** The key is `check_id` derived from the order, version, amount, and customer; a replay
  returns the same decision and exposure snapshot.
- **Timing:** Before confirmation and before a change that increases exposure; a decision older than
  the configured validity is treated as expired.
- **Data ownership:** ACR owns the limit, exposure, and decision. SAL stores the check ID, decision,
  amount, and timestamp; it never changes a credit limit.
- **Standalone stub:** A fixture credit profile with a configurable limit, exposure, overdue amount,
  and status; the stub returns `PASS` when the order fits, `BLOCK` when it does not, and `UNKNOWN` when
  unavailable.
- **Conformance scenarios:**
  1. Limit AED 50,000.00, exposure AED 42,000.00, order AED 10,000.00 → available AED 8,000.00 and
     `BLOCK`.
  2. Limit AED 50,000.00, exposure AED 30,000.00, order AED 10,000.00 → `PASS`.
  3. An unavailable ACR stub returns `UNKNOWN`; a required-check order stays `PendingApproval` with
     SAL-E-012.

#### EXT-SAL-MCR-01 — Read an exchange rate (v1.0.0)

- **Direction:** Inbound rate response to an outbound query (this module → MCR → this module)
- **Dependency:** Optional
- **Owner:** MCR
- **Purpose:** Convert a transaction-currency order or credit amount to the functional currency for
  approval and credit thresholds.
- **Trigger:** An approval, credit check, or report needs a functional-currency amount and the currency
  differs from the functional currency.
- **Request:** `from_currency`, `to_currency`, `rate_type`, `effective_date`.
- **Success result:** `rate` as a decimal with at least 12 significant digits, `rate_type`,
  `effective_date`, `source`.
- **Business errors:** `RATE_NOT_FOUND`; `RATE_EXPIRED`; `CURRENCY_NOT_SUPPORTED`.
- **Idempotency:** The query key is `from + to + rate_type + effective_date`; a replay returns the same
  rate and creates no side effect.
- **Timing:** Before an approval or credit threshold is evaluated; the rate and date are stored on the
  decision.
- **Data ownership:** MCR owns the rate. SAL stores the rate, rate type, date, and source used for the
  decision; it never publishes or changes a rate.
- **Standalone stub:** A fixture rate table with AED/USD, AED/SAR, and AED/QAR rates for the current
  period, plus an expired and an unknown pair for failure tests.
- **Conformance scenarios:**
  1. USD 10,000.00 at 3.6725 AED/USD returns AED 36,725.00 for the approval basis.
  2. An unknown currency pair returns `RATE_NOT_FOUND`; SAL raises SAL-E-035 and requests a manual
     rate.
  3. A replay of the same rate query returns the same rate and does not change the approval basis.

### 7.3 Provided Outbound Interfaces

#### EXT-SAL-INV-02 — Release and confirm a delivery (v1.0.0)

- **Direction:** Outbound release request with an inbound confirmation (this module → INV → this
  module)
- **Dependency:** Required
- **Owner:** INV
- **Purpose:** Ask INV to issue stock or accept a service delivery, and receive the movement reference
  and confirmed quantities.
- **Trigger:** A delivery is released by the Fulfilment Coordinator.
- **Request:** `delivery_id`, `order_id`, `warehouse_id`, `delivery_date`, `lines` (order line, item,
  quantity, unit of measure, reservation ID, serial or batch reference), `attempt_reference`.
- **Success result:** `release_id`, `status` (`CONFIRMED` or `REJECTED`), `movement_id`, confirmed
  line quantities, `confirmed_at`, `rejection_reason`.
- **Business errors:** `RESERVATION_EXPIRED`; `STOCK_SHORTAGE`; `WAREHOUSE_CLOSED`;
  `DUPLICATE_RELEASE`; `SERIAL_NOT_AVAILABLE`.
- **Idempotency:** The release key is `delivery_id + attempt_reference`; a replay returns the original
  movement and never creates a second stock issue.
- **Timing:** After the delivery is `Ready` and the order is approved; confirmation is required before
  an invoice request for stock goods.
- **Data ownership:** INV owns the stock movement and valuation. SAL stores the movement reference and
  confirmed quantity; it never writes a stock balance.
- **Standalone stub:** A fixture stock-issue service that accepts a release once, records one movement
  per delivery attempt key, and returns `STOCK_SHORTAGE` for a configurable item.
- **Conformance scenarios:**
  1. A release for 60 units returns movement `MOV-1007`, and the delivery becomes `Confirmed`.
  2. A replay with the same attempt key returns `MOV-1007` and does not create `MOV-1008`.
  3. A shortage response leaves the delivery `Failed` and the order delivered quantity unchanged, with
     SAL-E-020 raised.

#### EXT-SAL-INV-03 — Receive returned goods (v1.0.0)

- **Direction:** Outbound receipt request with an inbound receipt confirmation (this module → INV →
  this module)
- **Dependency:** Required for physical returns
- **Owner:** INV
- **Purpose:** Ask INV to receive returned goods into an inspection warehouse and return the receipt
  reference, received quantity, and condition.
- **Trigger:** An authorised return arrives at the inspection warehouse.
- **Request:** `return_id`, `delivery_line_id`, `item_id`, `quantity`, `warehouse_id`, `disposition`,
  `serial_batch_reference`.
- **Success result:** `receipt_id`, `received_quantity`, `condition`, `status` (`RECEIVED` or
  `REJECTED`), `received_at`.
- **Business errors:** `RETURN_NOT_AUTHORIZED`; `QUANTITY_MISMATCH`; `SERIAL_UNKNOWN`;
  `WAREHOUSE_CLOSED`.
- **Idempotency:** The receipt key is `return_id + delivery_line_id`; a replay returns the original
  receipt and never doubles the received quantity.
- **Timing:** After return approval and before the return credit request.
- **Data ownership:** INV owns the stock receipt and disposition movement. SAL stores the receipt
  reference and received quantity; it never credits before the receipt.
- **Standalone stub:** A fixture return-receipt service that accepts one receipt per return line,
  validates the quantity against the authorisation, and returns a deterministic receipt ID.
- **Conformance scenarios:**
  1. An authorised return of 4 units returns receipt `RET-2001` with 4 units received.
  2. A replay of the same return line returns `RET-2001` and keeps the received quantity at 4.
  3. A receipt for 5 units against an authorised 4 returns `QUANTITY_MISMATCH`; SAL raises SAL-E-024.

#### EXT-SAL-ACR-01 — Request a customer invoice (v1.0.0)

- **Direction:** Outbound invoice request with an inbound invoice result (this module → ACR → this
  module)
- **Dependency:** Required
- **Owner:** ACR
- **Purpose:** Ask ACR to issue the customer invoice for delivered or accepted quantities and return
  the invoice reference used by SAL for billing progress.
- **Trigger:** Delivery confirmation, service or milestone acceptance, or an authorised advance
  invoice.
- **Request:** `invoice_request_id`, `order_id`, `delivery_ids`, `customer_id`, `legal_entity_id`,
  `currency`, `lines` (item, quantity, unit price, discount, net, tax determination, tax amount,
  revenue account purpose, cost centre, project), `net_total`, `tax_total`, `gross_total`,
  `customer_po_reference`, `payment_term_id`, `tax_category`, `place_of_supply`, `invoice_date`.
- **Success result:** `invoice_id`, `invoice_number`, `posting_date`, `total`, `status`,
  `gl_journal_reference` (informative, read-only), `due_date`.
- **Business errors:** `CUSTOMER_BLOCKED`; `PERIOD_CLOSED`; `TAX_DATA_INVALID`;
  `INVOICE_EXCEEDS_BILLABLE`; `DUPLICATE_REQUEST`.
- **Idempotency:** The key is `invoice_request_id` derived from the delivery confirmation event and the
  invoice sequence; a replay returns the original invoice and never posts a second one.
- **Timing:** After delivery confirmation or service acceptance; before the order billing status is
  updated.
- **Data ownership:** ACR owns the invoice, receivable, due date, and journal. SAL stores the invoice
  reference, amount, and posting date; it does not post and does not change an invoice.
- **Standalone stub:** A fixture invoice service that accepts one invoice per request key, returns a
  deterministic invoice number, and rejects a configured closed period or blocked customer.
- **Conformance scenarios:**
  1. 60 delivered units at AED 213.75 net return an invoice for net AED 12,825.00, tax AED 641.25, and
     gross AED 13,466.25.
  2. A replay with the same request key returns the original invoice number and does not create a
     second invoice.
  3. A closed-period response keeps the delivery `Confirmed`, the order billing status unchanged, and
     retains the request for retry with the `PERIOD_CLOSED` business reason.

#### EXT-SAL-ACR-03 — Request a credit note (v1.0.0)

- **Direction:** Outbound credit request with an inbound credit result (this module → ACR → this
  module)
- **Dependency:** Required
- **Owner:** ACR
- **Purpose:** Ask ACR to issue a customer credit note for a received return, a price correction, a
  commercial credit, or a tax correction, and return the credit reference.
- **Trigger:** A return is received, or an approved price, commercial, or tax correction is recorded.
- **Request:** `credit_request_id`, `invoice_id`, `return_id` (when applicable), `customer_id`,
  `legal_entity_id`, `currency`, `reason`, `lines` (item, quantity, unit price, net, tax determination,
  tax amount), `net_amount`, `tax_amount`, `gross_amount`, `original_invoice_reference`.
- **Success result:** `credit_note_id`, `credit_note_number`, `posting_date`, `total`,
  `gl_journal_reference` (informative, read-only), `status`.
- **Business errors:** `INVOICE_NOT_FOUND`; `CREDIT_EXCEEDS_BALANCE`; `PERIOD_CLOSED`;
  `DUPLICATE_REQUEST`.
- **Idempotency:** The key is `credit_request_id` derived from the return or correction and the
  original invoice; a replay returns the original credit note and never posts twice.
- **Timing:** After the return is received and the credit is approved; before the return is `Credited`.
- **Data ownership:** ACR owns the credit note, receivable reduction, and journal. SAL stores the
  credit reference and amount; it never edits an issued credit note.
- **Standalone stub:** A fixture credit service that accepts one credit per request key, validates the
  amount against the original invoice fixture, and rejects a configured excess.
- **Conformance scenarios:**
  1. A return credit of net AED 900.00 and tax AED 45.00 returns a credit note of AED 945.00.
  2. A replay with the same credit request key returns the original credit note and does not create a
     second credit.
  3. A credit above the original invoice balance returns `CREDIT_EXCEEDS_BALANCE`; SAL raises
     SAL-E-026 and keeps the return `Received`.

### 7.4 Published Events

Every event is a business fact in the past tense, carries the tenant, and is published only after the
business transaction commits. The common envelope is:

```json
{
  "event_id": "uuid",
  "event_type": "evt.sal.<object>.<action>",
  "version": "1.0.0",
  "tenant_id": "uuid",
  "occurred_at": "datetime",
  "ordering_key": "tenant_id + legal_entity_id + business_object_id",
  "idempotency_key": "event_id",
  "producer": "SAL",
  "payload": {}
}
```

| Event | Trigger | Payload fields | Ordering key | Consumers |
|---|---|---|---|---|
| `evt.sal.quotation.created` | A quotation is first saved. | `quotation_id`, `customer_id`, `currency`, `net_total`, `status` | `legal_entity_id + quotation_id` | Reporting, audit |
| `evt.sal.quotation.accepted` | Customer acceptance is recorded. | `quotation_id`, `customer_id`, `accepted_at`, `gross_total` | `legal_entity_id + quotation_id` | Reporting, sales management |
| `evt.sal.order.approved` | All required approval levels are complete. | `order_id`, `customer_id`, `net_total`, `discount_total`, `levels[]` | `legal_entity_id + order_id` | Reporting, audit |
| `evt.sal.order.confirmed` | The order is confirmed and snapshots are fixed. | `order_id`, `customer_id`, `currency`, `net_total`, `tax_total`, `gross_total`, `requested_delivery_date`, `lines[]` | `legal_entity_id + order_id` | INV, ACR, reporting |
| `evt.sal.order.changed` | An approved change is applied. | `order_id`, `version`, `change_type`, `net_delta`, `changed_fields[]` | `legal_entity_id + order_id` | INV, ACR, audit |
| `evt.sal.order.cancelled` | An order is cancelled. | `order_id`, `reason`, `released_quantity`, `cancelled_at` | `legal_entity_id + order_id` | INV, ACR, reporting |
| `evt.sal.order.closed` | An order is closed or its remainder is waived. | `order_id`, `reason`, `waived_quantity`, `closed_at` | `legal_entity_id + order_id` | ACR, reporting |
| `evt.sal.delivery.confirmed` | INV confirms a delivery. | `delivery_id`, `order_id`, `movement_id`, `delivery_date`, `lines[]` | `legal_entity_id + delivery_id` | ACR, INV, reporting |
| `evt.sal.delivery.failed` | INV rejects a delivery release. | `delivery_id`, `order_id`, `reason`, `attempt_reference` | `legal_entity_id + delivery_id` | Fulfilment, reporting |
| `evt.sal.backorder.created` | A partial delivery leaves a backorder. | `order_id`, `order_line_id`, `backorder_quantity`, `promised_date`, `expiry_date` | `legal_entity_id + order_line_id` | INV, reporting |
| `evt.sal.return.authorised` | A return is approved. | `return_id`, `delivery_id`, `customer_id`, `quantity`, `reason_code` | `legal_entity_id + return_id` | INV, audit |
| `evt.sal.return.received` | Returned goods are received. | `return_id`, `receipt_id`, `received_quantity`, `disposition` | `legal_entity_id + return_id` | ACR, reporting |
| `evt.sal.credit_note.requested` | A credit note is requested from ACR. | `credit_request_id`, `invoice_id`, `return_id`, `reason`, `currency`, `net_amount`, `tax_amount`, `gross_amount` | `legal_entity_id + credit_request_id` | ACR, reporting |
| `evt.sal.agreement.activated` | A sales agreement becomes active. | `agreement_id`, `customer_id`, `committed_quantity`, `committed_value`, `period` | `legal_entity_id + agreement_id` | Reporting, sales management |
| `evt.sal.commission.calculated` | Commission inputs are calculated. | `run_id`, `order_ids[]`, `sales_rep_ids[]`, `total_commission`, `currency` | `legal_entity_id + run_id` | External payout, finance |

Payload examples:

```json
{
  "event_id": "5b1e9f10-6a4e-4c31-8a2e-1d0f7c9b2a11",
  "event_type": "evt.sal.order.confirmed",
  "version": "1.0.0",
  "tenant_id": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21",
  "occurred_at": "2026-12-09T08:15:00+04:00",
  "ordering_key": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21:LE-01:ORD-2026-00421",
  "idempotency_key": "5b1e9f10-6a4e-4c31-8a2e-1d0f7c9b2a11",
  "producer": "SAL",
  "payload": {
    "order_id": "ORD-2026-00421",
    "document_number": "SO-2026-00421",
    "customer_id": "C-100",
    "currency": "AED",
    "net_total": "2565.00",
    "tax_total": "128.25",
    "gross_total": "2693.25",
    "requested_delivery_date": "2026-12-20",
    "lines": [
      {"order_line_id": "OL-1", "item_id": "STK-100", "quantity": "12.0000",
       "net_amount": "2565.00"}
    ]
  }
}
```

```json
{
  "event_id": "7c2a8e11-9b3d-4e6f-a1c2-3d4e5f6a7b8c",
  "event_type": "evt.sal.delivery.confirmed",
  "version": "1.0.0",
  "tenant_id": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21",
  "occurred_at": "2026-12-12T14:40:00+04:00",
  "ordering_key": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21:LE-01:DEL-2026-00088",
  "idempotency_key": "7c2a8e11-9b3d-4e6f-a1c2-3d4e5f6a7b8c",
  "payload": {
    "delivery_id": "DEL-2026-00088",
    "order_id": "ORD-2026-00421",
    "movement_id": "MOV-1007",
    "delivery_date": "2026-12-12",
    "lines": [
      {"order_line_id": "OL-1", "quantity": "60.0000", "confirmed_quantity": "60.0000"}
    ]
  }
}
```

```json
{
  "event_id": "9d4b2c31-7e5f-4a8b-9c0d-1e2f3a4b5c6d",
  "event_type": "evt.sal.credit_note.requested",
  "version": "1.0.0",
  "tenant_id": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21",
  "occurred_at": "2026-12-15T10:05:00+04:00",
  "ordering_key": "8f2d6a70-3c1e-4f5a-9b0d-7e6c5a4b3d21:LE-01:CRQ-2026-00014",
  "idempotency_key": "9d4b2c31-7e5f-4a8b-9c0d-1e2f3a4b5c6d",
  "payload": {
    "credit_request_id": "CRQ-2026-00014",
    "invoice_id": "INV-2026-00121",
    "return_id": "RET-2026-00007",
    "reason": "RETURN",
    "currency": "AED",
    "net_amount": "900.00",
    "tax_amount": "45.00",
    "gross_amount": "945.00"
  }
}
```

**Duplicate and ordering behavior.** A consumer deduplicates by `event_id`; a replay returns the
original result and has no second business effect. Events for the same ordering key are applied in the
order of `occurred_at`; an event older than the last applied version for that key is ignored. An unknown
event type is recorded and ignored; it never blocks another event.

### 7.5 Consumed Events

| Event | Source | Reaction | Duplicate or out-of-order behavior |
|---|---|---|---|
| `evt.inv.reservation.confirmed` | INV | Update the order line reserved quantity and reservation status; clear the matching shortage. | Same reservation ID is a no-op; an older confirmation for an already released reservation is ignored. |
| `evt.inv.reservation.released` | INV | Mark the reservation released and reduce the line reserved quantity. | A release for an already released reservation is a no-op. |
| `evt.inv.delivery.confirmed` | INV | Confirm the delivery if SAL has not already done so, and update delivered quantities. | Same movement ID is a no-op; a later duplicate never increments delivered quantity twice. |
| `evt.inv.delivery.failed` | INV | Set the delivery `Failed` and record the reason. | A failure after confirmation is ignored and raised as a reconciliation case. |
| `evt.inv.return.received` | INV | Mark the return `Received` and store the receipt. | Same receipt ID is a no-op; a receipt for a cancelled return is rejected. |
| `evt.acr.invoice.posted` | ACR | Record the invoice reference, posting date, and amount; update billing status. | Same invoice ID is a no-op; a later credit is applied to the invoice balance. |
| `evt.acr.credit_note.posted` | ACR | Record the credit reference and amount; update credited quantity. | Same credit ID is a no-op; a duplicate never increases credited quantity. |
| `evt.acr.credit_limit.changed` | ACR | Invalidate the cached credit decision for the customer and identify orders needing recheck. | The latest change by effective time wins; older changes are ignored. |
| `evt.vat.determination.changed` | VAT | Mark affected unconfirmed or uninvoiced lines for tax refresh. | A change older than the line's current determination is ignored. |
| `evt.mdm.customer.changed` | MDM | Mark future quotations and orders as requiring a fresh snapshot; never edit a confirmed order. | The latest change by effective time wins; older changes are ignored. |
| `evt.mcr.rate.published` | MCR | Refresh the rate used for new approval and credit evaluations. | The latest effective rate wins; a rate for an older date is ignored. |

**Unknown events.** An unknown event type is recorded in the integration log and ignored. It does not
change a commercial document and does not block the processing of later events.

### 7.6 General Ledger Posting Contract

**SAL posts no journal entries.** It owns no ledger account, journal, posting period, or accounting
balance. The accounting consequence of a sale is posted by ACR: ACR creates the customer invoice or
credit note, determines the receivable and revenue accounts, and posts to GNL. GNL owns the ledger.
SAL's accounting output is a complete handoff inside the invoice or credit-note request
(`EXT-SAL-ACR-01`, `EXT-SAL-ACR-03`); SAL never calls GNL and never sends a journal.

**Accounting handoff object.** SAL sends the following business content with each invoice or credit
request:

```json
{
  "source_module": "SAL",
  "source_document_type": "DELIVERY",
  "source_document_id": "DEL-2026-00088",
  "source_event_id": "7c2a8e11-9b3d-4e6f-a1c2-3d4e5f6a7b8c",
  "legal_entity_id": "LE-01",
  "customer_id": "C-100",
  "invoice_type": "STANDARD",
  "currency": "AED",
  "exchange_rate": "1.000000",
  "customer_po_reference": "PO-2026-0042",
  "payment_term_id": "PT-30",
  "lines": [
    {
      "item_id": "STK-100",
      "quantity": "60.0000",
      "net_amount": "12825.00",
      "tax_amount": "641.25",
      "revenue_account_purpose": "SALES_REVENUE",
      "tax_account_purpose": "VAT_OUTPUT",
      "cost_center": "CC-100",
      "project_id": null,
      "tax_determination_id": "VAT-DET-7781"
    }
  ],
  "net_total": "12825.00",
  "tax_total": "641.25",
  "gross_total": "13466.25"
}
```

| Account purpose | Owner of the mapping | Meaning |
|---|---|---|
| `AR_TRADE` | ACR | Trade receivable control for the customer. |
| `SALES_REVENUE` | ACR | Revenue from delivered goods or accepted services, net of discount. |
| `SALES_DISCOUNT` | ACR | Optional contra-revenue presentation of an order-level discount. |
| `SALES_FREIGHT` | ACR | Freight or delivery revenue billed with the sale. |
| `SALES_RETURNS` | ACR | Sales return or credit-note contra-revenue. |
| `VAT_OUTPUT` | ACR | Output VAT determined by VAT. |
| `SALES_ROUNDING` | ACR | Rounding residual on a document allocation. |

**Posting templates applied by ACR.** The amounts are the rounded SAL handoff amounts; the journal
must balance exactly in functional currency.

| Document | Debit | Credit | Amount basis |
|---|---|---|---|
| Standard customer invoice | `AR_TRADE` | `SALES_REVENUE`; `VAT_OUTPUT` | Gross receivable; net revenue; tax. |
| Invoice with freight | `AR_TRADE` | `SALES_REVENUE`; `SALES_FREIGHT`; `VAT_OUTPUT` | Gross receivable; net goods revenue; freight; tax. |
| Customer credit note | `SALES_RETURNS`; `VAT_OUTPUT` | `AR_TRADE` | Net credit; tax credit; gross credit. |
| Rounding residual | `SALES_ROUNDING` or the largest revenue line | The balancing side | The one-cent residual, never omitted. |
| Cost of goods sold and stock issue | No SAL leg | No SAL leg | INV owns the stock movement and any perpetual-inventory COGS entry. |

**Worked invoice example.** Net AED 12,825.00, VAT 5% = AED 641.25, gross AED 13,466.25:

- Debit `AR_TRADE` AED 13,466.25.
- Credit `SALES_REVENUE` AED 12,825.00.
- Credit `VAT_OUTPUT` AED 641.25.

Debits equal credits at AED 13,466.25.

**Worked credit example.** Net credit AED 900.00, VAT AED 45.00, gross credit AED 945.00:

- Debit `SALES_RETURNS` AED 900.00.
- Debit `VAT_OUTPUT` AED 45.00.
- Credit `AR_TRADE` AED 945.00.

Debits equal credits at AED 945.00.

**Period, reversal, and rejection rules.**

1. ACR applies the posting period and posting date from the invoice or credit request; SAL owns no
   period and cannot reopen one.
2. A credit note references the original invoice and is the only permitted correction after posting;
   SAL never asks for a journal reversal or deletion.
3. Rounding follows SAL-CALC-001 and SAL-CALC-002; the residual is sent explicitly so ACR never
   creates an unexplained balance.
4. If ACR rejects an invoice or credit request, the delivery or return remains in its commercial state,
   the billing or credit status stays pending, and SAL retries with the same idempotency key.
5. SAL stores the returned invoice number, credit-note number, and optional GNL journal reference as
   read-only evidence; it never changes an ACR document.

### 7.7 Standalone and Degraded Modes

| Missing peer | Lost capability | What still works | Actor message in business terms | Retained data | Production permission |
|---|---|---|---|---|---|
| MDM | Verified customer and item master, tax status, standard cost, and selling scope. | An approved manual snapshot can be entered for a quotation; confirmation is blocked while the snapshot is `UNVERIFIED`, unless a Finance Director override is recorded. | "Customer or item data is unverified; confirm the master record or obtain an override." | Manual snapshot, actor, reason, and verification state. | Allowed with dual control for a new customer; not allowed for a blocked master record. |
| VAT | Tax treatment, rate, and tax amount. | Quotations can be prepared with a `PENDING` tax marker and zero tax; orders cannot be confirmed, delivered, or invoiced. | "Tax determination is unavailable; the order cannot be confirmed." | Line facts and the pending determination request. | Not allowed for taxable sales; zero-rated sales with an approved exemption certificate may proceed with Finance Director approval. |
| INV | ATP, reservation, stock issue, and return receipt. | Service and milestone lines can be sold, delivered, and invoiced; stock lines remain `PendingApproval` or `Failed`. | "Inventory is unavailable; stock cannot be reserved or delivered." | Order, delivery draft, and the queued release request. | Allowed for a service-only tenant; not allowed for stock sales. |
| ACR credit check | Credit decision and exposure. | Orders that do not require a check proceed; orders that require one stay `PendingApproval` until a decision or a recorded Finance Director override. | "Credit status is unavailable; the order awaits a credit decision." | Credit request, amount, and retry reference. | Allowed with a recorded Finance Director override; not allowed for a blocked customer. |
| ACR invoice or credit note | Invoice and credit-note issue. | Order capture, approval, delivery, and return receipt continue; billing and credit requests queue for replay. | "Billing is temporarily unavailable; the request is queued." | Invoice or credit request with its idempotency key and amounts. | Allowed for order-to-delivery only; billing must be completed before period close. |
| MCR | Published exchange rate. | A documented manual rate can be entered for approval and credit thresholds. | "No published rate; enter a documented rate or wait for the rate feed." | Manual rate, source, date, and approver. | Allowed with a documented rate and Finance Director approval. |

Every degraded result is visible on the document with the missing peer, the retained request, and the
recovery action. A stub is installed for each required peer so the module can be built and accepted
before the peer exists.

### 7.8 Contract Test Scenarios

1. **Quotation to order:** 12 units at AED 250.00, 10% line discount, 5% VAT → net AED 2,700.00, tax
   AED 135.00, gross AED 2,835.00; conversion creates one order.
2. **Approval routing:** net AED 2,565.00 with a 14.50% effective discount → level 1 because the
   discount exceeds the 10% threshold but not the 20% level-2 threshold.
3. **Credit check:** limit AED 50,000.00, exposure AED 42,000.00, order AED 10,000.00 → available
   AED 8,000.00 and a block with a AED 2,000.00 shortfall.
4. **ATP and reservation:** on hand 500, reserved 120, safety 50, incoming 200 → ATP 530; a request for
   600 reserves 530 and leaves 70 short.
5. **Partial delivery and backorder:** order 100, deliver 60 → `PartiallyDelivered`, 40 open, 60.00%
   delivered; with a 30-day expiry the backorder expires on the expected date.
6. **Over-delivery tolerance:** 100 open, 2% tolerance, deliver 102 → accepted; deliver 103 → rejected
   with SAL-E-019.
7. **Invoice handoff:** 60 delivered at AED 213.75 net → net AED 12,825.00, tax AED 641.25, gross
   AED 13,466.25; ACR posts Dr ACR AED 13,466.25, Cr revenue AED 12,825.00, Cr VAT AED 641.25.
8. **Idempotent invoice:** replay the same `invoice_request_id` → the original invoice is returned and
   no second receivable is created.
9. **Return credit:** 4 units at AED 250.00, 10% restocking fee, 5% VAT → net AED 900.00, tax
   AED 45.00, gross AED 945.00; ACR posts Dr returns AED 900.00 and Dr VAT AED 45.00, Cr ACR
   AED 945.00.
10. **Tax refresh:** an order confirmed at 5% VAT changes to an export destination before invoicing →
     a new zero-rated determination is used; after invoicing the same change becomes a credit note.
11. **Agreement call-off:** 1,000 committed, 600 consumed, 150 call-off → 250 remaining; a 500
     call-off is rejected with SAL-E-029.
12. **Degraded mode:** without INV, a service order confirms and invoices; a stock order is blocked
     with SAL-E-016 and no reservation is recorded.
13. **Commission:** net AED 2,565.00 at 2% with a 60/40 split → AED 51.30, split AED 30.78 and
     AED 20.52; a return of AED 900.00 net creates a reversing AED 18.00 input.

---

## 8. Reports and Inquiries

| ID | Report | Business question | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|---|
| SAL-RPT-001 | Quotation register | Which offers are open, accepted, expired, or converted? | One row per quotation | Date range, sales representative, status, customer | Quotation, customer, date, valid until, currency, net, gross, status, order | Reconciles accepted quotations to created orders. |
| SAL-RPT-002 | Order book | What have we committed to deliver and bill? | One row per open order line | Legal entity, date range, customer, item, status | Order, customer, item, ordered, delivered, open, backorder, net, promised date | Reconciles open commitments to the delivery and billing registers. |
| SAL-RPT-003 | Order fulfilment status | Which orders are delivered, invoiced, or still open? | One row per order | Date range, status, sales representative | Ordered, delivered, returned, open, delivered %, billed %, status | Reconciles order progress to delivery and invoice documents. |
| SAL-RPT-004 | Backorder and shortage | What is late, short, or about to expire? | One row per backorder or shortage line | Horizon, warehouse, customer, age | Order, item, quantity, promised date, expiry date, age, shortage reason | Reconciles the backorder register to the open order book. |
| SAL-RPT-005 | Price and discount exception | Where did we sell outside the list price or the standard discount? | One row per exception line | Period, approver, customer, item group | List price, unit price, discount %, margin %, override reason, approver | Reconciles exceptions to approval evidence. |
| SAL-RPT-006 | Margin analysis | Which products, customers, or orders earn or lose margin? | One row per order line or item/customer group | Period, item group, customer, sales representative | Revenue, standard cost, margin amount, margin %, floor, variance | Reconciles to invoiced net revenue and standard cost. |
| SAL-RPT-007 | Reservation and ATP exposure | Where are we over-reserved or unable to promise? | One row per item and warehouse | Date, warehouse, item group | On hand, reserved, safety stock, incoming, ATP, over-reserved quantity | Reconciles SAL reservations to INV availability. |
| SAL-RPT-008 | Delivery register | What was delivered, when, and against which order? | One row per delivery | Period, warehouse, customer, status | Delivery, order, customer, quantity, movement reference, delivery date, status | Reconciles confirmed deliveries to order quantities and invoice requests. |
| SAL-RPT-009 | Return and credit register | What came back, why, and what did we credit? | One row per return line | Period, reason, disposition, status | Return, delivery, item, received, disposition, net credit, tax credit, credit note | Reconciles received returns to issued credit notes. |
| SAL-RPT-010 | Sales agreement consumption | Which commitments are exhausted, idle, or expiring? | One row per agreement | Period, customer, status, expiry horizon | Committed, consumed, remaining, committed value, consumed value, expiry, call-offs | Reconciles agreement consumption to confirmed call-off orders. |
| SAL-RPT-011 | Commission input register | What commission is due, reversed, or exported? | One row per representative and order line | Period, representative, status, basis | Basis, rate, commission, split, status, export reference, reversal | Reconciles commission inputs to invoiced revenue and credits. |
| SAL-RPT-012 | Order change audit | Who changed what on a confirmed order, and was it approved? | One row per change | Period, order, change type, approver | Change number, before, after, delta, reason, requester, approver, applied | Reconciles the current order version to its append-only change records. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and by the legal entity or entities the viewer is authorised
   to see.
2. A report total reconciles to the underlying documents; a mismatch is shown as an exception and is
   never rounded away.
3. Historical reports use the price, tax, and agreement snapshots effective on the document date, not
   the current master data.
4. A report never discloses another customer's prices, credit limit, or margin to an unauthorised
   viewer.
5. The order book and backorder report distinguish a live commitment, a waived remainder, and a
   cancelled order.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Quotation and price override | Sales Representative | Pricing Manager for a below-list override | Sales Representative | Internal Auditor |
| Sales order confirmation | Sales Representative | Sales Manager, Sales Director, or Finance Director by threshold | Order Administrator | Internal Auditor |
| Credit exception | Sales Representative or Credit Controller | Credit Controller within delegated excess; Finance Director above it | Order Administrator | Internal Auditor |
| Delivery release | Fulfilment Coordinator | Sales Manager for a release override | Fulfilment Coordinator | Internal Auditor |
| Return authorisation | Returns Clerk | Sales Manager within threshold; Finance Director above it | Returns Clerk | Internal Auditor |
| Return credit | Returns Clerk | Credit Controller | ACR system actor | Internal Auditor |
| Sales agreement | Sales Manager | Sales Director | Sales Representative | Internal Auditor |
| Commission input | Sales Representative attribution | Sales Manager | Finance Director export | Internal Auditor |

No actor may prepare and approve the same order, discount, credit exception, return, price override, or
credit note. A delegation must be written, time-bound, to a named role, and recorded on the approval
evidence; a delegation to the requester is invalid.

### 9.2 Approval Matrix

| Condition | Level 1 | Level 2 | Level 3 | Evidence |
|---|---|---|---|---|
| Net < AED 50,000.00, discount ≤ 10%, margin ≥ floor | Not required | Not required | Not required | No approval record; standard terms |
| Net ≥ AED 50,000.00 and ≤ AED 250,000.00, or discount > 10% and ≤ 20%, with margin ≥ floor | Sales Manager | Not required | Not required | One approval record |
| Net > AED 250,000.00 or discount > 20%, with margin ≥ floor | Sales Manager | Sales Director | Not required | Two approval records |
| Margin < floor, zero price, or 100% discount | Sales Manager | Sales Director | Finance Director | Three approval records |
| Credit exception ≤ AED 25,000.00 over limit | Credit Controller | Not required | Not required | Credit exception record |
| Credit exception > AED 25,000.00 over limit | Credit Controller | Finance Director | Not required | Two approval records |
| Return credit ≤ AED 10,000.00 | Sales Manager | Not required | Not required | Return approval |
| Return credit > AED 10,000.00 | Sales Manager | Finance Director | Not required | Two approval records |
| Price override more than 15% below list | Pricing Manager | Sales Director | Not required | Override and margin evidence |

Thresholds are functional-currency amounts and are evaluated with the rate recorded on the approval.
When more than one row applies, the highest required level applies. A change that increases the order
value or discount above a threshold restarts the approval chain at the new level.

### 9.3 Audit Trail

Every quotation, order, line, price snapshot, tax determination, approval, change, delivery, return,
credit request, agreement consumption, and commission input records the actor, role, timestamp,
`tenant_id`, object, prior and new values, reason, correlation ID, and the peer reference where one
exists. The trail is append-only. A confirmed order, an issued invoice request, a confirmed delivery, a
received return, and an issued credit note are immutable; a correction creates a new version, a change
record, or a credit note. Audit evidence is retained for the periods in §9.5 and is available to the
Internal Auditor and the external auditor.

### 9.4 Reconciliation and Period Controls

1. **Order totals:** document net, tax, and gross equal the sum of line amounts.
2. **Order quantity:** ordered = delivered + open + cancelled, adjusted for replacement returns.
3. **Delivery:** confirmed delivery quantity equals the sum of confirmed delivery lines and each stock
   line has an INV movement reference.
4. **Billing:** invoiced quantity never exceeds delivered quantity for stock and accepted quantity for
   services; credited quantity never exceeds invoiced quantity.
5. **Returns:** received quantity never exceeds authorised quantity, and credited quantity never
   exceeds received quantity.
6. **Reservations:** SAL reserved quantities reconcile to INV reservation records; a difference opens
   a reservation reconciliation case.
7. **Backorders:** the backorder register reconciles to the open order book; an expired backorder is
   closed, not silently deleted.
8. **Agreements:** consumed quantity and value reconcile to confirmed call-off orders.
9. **Commission:** commission inputs reconcile to invoiced net revenue and issued credits.
10. **Period control:** SAL owns no accounting period. It respects the ACR invoice date and the INV
    delivery date; a month-end cut-off is a business policy, and a backdated document outside the
    configured window requires Finance Director approval. Orders and backorders roll forward until
    delivered, closed, or cancelled.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Quotation and acceptance evidence | 5 years after expiry or conversion | Yes | Includes price, tax, and terms snapshots. |
| Sales order, change history, approval evidence | 10 years after closure or cancellation | Yes | Retained as commercial and audit evidence. |
| Delivery and proof of delivery | 10 years after confirmation | Yes | Inventory movement reference is part of the evidence. |
| Return authorisation and receipt | 10 years after closure | Yes | Disposition and inspection evidence retained. |
| Credit-note request and result | 10 years after issue | Yes | Reconciled to the ACR credit note. |
| Price list and promotion | 7 years after the end date | Yes | Historical prices remain reconstructable. |
| Sales agreement and call-offs | 10 years after termination or expiry | Yes | Consumption evidence retained. |
| Commission input and export | 7 years after export | Yes | Payout remains external to SAL. |
| Tax determination snapshot | Per the applicable VAT retention rule, not less than 5 years | Yes | Jurisdiction-specific; UAE baseline, review with local counsel. |

Retention periods are business policy and may be extended by a jurisdiction, a legal hold, or an audit
request. A record under legal hold is never deleted, even after its normal retention date.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect |
|---|---|---|---|---|---|---|
| SAL-CFG-001 | Approval threshold level 1 | money | AED 50,000.00 | 0..100,000,000 | Legal entity | Orders at or above this net amount require level 1 and above. |
| SAL-CFG-002 | Approval threshold level 2 | money | AED 250,000.00 | 0..1,000,000,000 | Legal entity | Orders at or above this net amount require level 2 and above. |
| SAL-CFG-003 | Discount approval threshold | percentage | 10.00% | 0..100 | Legal entity | An effective discount above this value requires level 1 and above. |
| SAL-CFG-004 | Maximum discount | percentage | 30.00% | 0..100 | Legal entity | A discount above this value is rejected. |
| SAL-CFG-005 | Margin floor | percentage | 25.00% | 0..100 | Legal entity or item group | A line below this margin requires an override. |
| SAL-CFG-006 | Quotation validity days | int | 30 | 1..365 | Legal entity | Sets `valid_until` from the quotation date. |
| SAL-CFG-007 | Customer purchase order required | bool | false | true, false | Customer or legal entity | Requires a unique customer PO reference at submission. |
| SAL-CFG-008 | Credit check timing | enum | CONFIRMATION | NONE, CONFIRMATION, INVOICE, BOTH | Legal entity or customer group | Determines when the ACR credit check is required. |
| SAL-CFG-009 | Credit check includes open orders | bool | true | true, false | Legal entity | Includes open order exposure in available credit. |
| SAL-CFG-010 | Reservation method | enum | AT_CONFIRMATION | AT_CONFIRMATION, MANUAL, BEFORE_DELIVERY_DATE | Legal entity or warehouse | Determines when INV reservation is requested. |
| SAL-CFG-011 | Reservation lead days | int | 3 | 0..90 | Warehouse | Days before the delivery date for a timed reservation. |
| SAL-CFG-012 | ATP horizon days | int | 30 | 0..365 | Legal entity | Incoming supply beyond this horizon is excluded from ATP. |
| SAL-CFG-013 | ATP includes safety stock | bool | true | true, false | Item group | When true, safety stock is subtracted from ATP. |
| SAL-CFG-014 | Partial delivery allowed | bool | true | true, false | Legal entity or customer | Permits a delivery below the open quantity. |
| SAL-CFG-015 | Backorder allowed | bool | true | true, false | Legal entity or customer | Keeps the undelivered remainder open after a partial delivery. |
| SAL-CFG-016 | Backorder expiry days | int | 30 | 1..365 | Legal entity | Sets the backorder expiry from the delivery date. |
| SAL-CFG-017 | Over-delivery tolerance | percentage | 2.00% | 0..20 | Item group | Permits a delivery above the open quantity within the tolerance. |
| SAL-CFG-018 | Return window days | int | 30 | 0..365 | Legal entity or item group | Maximum days after delivery for a return request. |
| SAL-CFG-019 | Restocking fee | percentage | 10.00% | 0..100 | Item group or reason code | Deducted from the return net credit. |
| SAL-CFG-020 | Promotion stacking policy | enum | BEST_ONLY | BEST_ONLY, STACKABLE, EXCLUSIVE | Legal entity | Determines whether promotions combine, compete, or exclude. |
| SAL-CFG-021 | Price list priority | enum | CUSTOMER_FIRST | CUSTOMER_FIRST, GROUP_FIRST, CHANNEL_FIRST | Legal entity | Determines price-list scope precedence. |
| SAL-CFG-022 | Commission default rate | percentage | 2.00% | 0..100 | Sales representative or sales team | Default rate when no individual rate exists. |
| SAL-CFG-023 | Commission basis | enum | INVOICED | BOOKED, INVOICED, COLLECTED | Legal entity | Revenue basis used for commission inputs. |
| SAL-CFG-024 | Change approval threshold | percentage | 5.00% | 0..100 | Legal entity | A change above this share of order value requires reapproval. |

Configuration is business policy. A change applies from its effective date; a document already
confirmed keeps the configuration snapshot used at confirmation. Thresholds expressed in money use the
functional currency of the legal entity and are evaluated with the rate recorded on the approval.

---

## 11. Edge Cases and Error Handling

1. **Zero-price sample.** A sample or warranty replacement may be ordered at zero price only with a
   Pricing Manager approval and a reason; the line still requires a tax determination and appears in the
   margin exception report.
2. **100% discount.** A 100% discount is treated as a zero-price sale, requires Finance Director
   approval, and produces zero revenue but the correct tax treatment determined by VAT.
3. **Negative quantity.** A negative order quantity is rejected; a return or a credit note is the only
   permitted negative movement.
4. **Unit-of-measure conversion.** A price list in a different unit of measure is converted using the
   item conversion factor before pricing; a missing conversion raises SAL-E-004.
5. **Overlapping price lists.** Two active lists at the same scope and priority with overlapping dates
   are a configuration error; the line is blocked with SAL-E-005 until one list is suspended.
6. **Duplicate customer purchase order.** The same reference for the same customer and legal entity is
   rejected with SAL-E-033; the existing order is opened instead of creating a duplicate commitment.
7. **Currency change after quotation.** A quotation in one currency is not silently re-denominated; a
   new version is created, or a new order is raised in the new currency with a new approval.
8. **Customer cancellation during delivery.** A delivery already `Released` may be cancelled before
   INV confirms; after confirmation, the cancellation becomes a return, not a delivery cancellation.
9. **Multiple warehouses.** A delivery is created from one warehouse; a multi-warehouse order produces
   several deliveries, each with its own reservation and movement reference.
10. **Invoice request failure after delivery.** The delivery stays `Confirmed` and the billing status
    stays pending; the request is queued and retried with the same key. The customer is not invoiced
    twice.
11. **Tax change after invoice.** An issued invoice is never edited; a tax correction creates a
    credit-note request referencing the original invoice and the corrected determination.
12. **Serialised or batched return.** The return line carries the serial or batch reference from the
    original delivery; INV validates it, and an unknown or already-returned serial raises SAL-E-024.
13. **Return after payment.** The credit note is issued to the customer account; any refund is an ACR
    and cash process, not a SAL payment.
14. **Backorder expiry with continuing demand.** The expired remainder is closed and reported; a new
    order is required, and the old price is not automatically honoured unless the agreement or a
    manager approved an extension.
15. **Commission clawback.** A return or credit creates a reversing commission input in the same or the
    next commission period; an exported input is never edited.
16. **Leap day and month end.** Validity and return windows use calendar days; a window ending on
    29 February is valid, and a month-end delivery does not shift the invoice date without an
    authorised change.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. Dates are calendar dates; validity, return, backorder, and reservation windows are counted in
   calendar days and include the end date.
2. One sales order belongs to one legal entity and one transaction currency; a multi-entity sale is
   represented by separate orders.
3. Selling prices are tax-exclusive unless the price list explicitly states `includes_tax`; the tax
   amount is always the VAT determination.
4. The item master provides a standard cost for margin checks; when it does not, a documented manual
   cost estimate is used and marked as an estimate.
5. Commission payout, payroll, and bank payment are outside SAL; SAL provides inputs and never pays.
6. The customer master is the source of the legal name, tax number, tax category, and payment terms;
   SAL snapshots them but never corrects them.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| SAL-OQ-001 | Should open sales orders consume credit at confirmation, or only invoices at posting? | Changes the credit block and the order approval flow. | Make the behaviour configurable per legal entity with `CONFIRMATION`, `INVOICE`, or `BOTH`. |
| SAL-OQ-002 | Are approval thresholds group-wide or per legal entity and currency? | Affects authority and reporting consistency. | Default to legal entity in functional currency; allow a group override. |
| SAL-OQ-003 | Should the default over-delivery tolerance be zero for serialised or regulated goods? | Prevents unexplained excess stock and tax differences. | Default zero at item-group level, with a documented exception. |
| SAL-OQ-004 | Who owns commission payout and clawback after an export? | Avoids SAL becoming a payroll or payment module. | External payout owns payment; SAL owns the input and the reversal evidence. |
| SAL-OQ-005 | Are service milestones billed on acceptance, on elapsed time, or on a certified percentage? | Changes the billable quantity rule. | Use acceptance as the default and allow a milestone billing rule per agreement. |
| SAL-OQ-006 | Is a restocking fee taxable at the original tax rate? | Changes the credit tax amount. | Follow the original treatment; confirm with local tax counsel. |
| SAL-OQ-007 | Are intercompany sales orders in scope? | Requires a paired purchase order and elimination. | Exclude from this release; represent as separate legal-entity orders. |
| SAL-OQ-008 | Should ATP aggregate across warehouses or remain per warehouse? | Changes the promise date and reservation request. | Keep per warehouse; offer an optional aggregate view without changing the reservation. |
| SAL-OQ-009 | Does a customer price list or an active sales agreement prevail? | Changes the unit price and margin. | The agreement prevails within its scope and period; the price list applies otherwise. |
| SAL-OQ-010 | Can an order be changed after an invoice has been issued? | Changes the change-history and credit-note flow. | Do not edit the order; use a credit note and a new order or change order. |
| SAL-OQ-011 | Is the customer PO reference unique per customer, per legal entity, or per contract? | Changes duplicate detection. | Default to customer plus legal entity; allow a contract scope. |
| SAL-OQ-012 | Which promotion wins when several `BEST_ONLY` promotions apply? | Changes the discount and margin. | Highest priority, then the lowest net result for the customer; record the comparison. |
| SAL-OQ-013 | Does the return window start at delivery or at invoice date? | Changes return eligibility. | Start at the confirmed delivery date; allow an item-group override. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| # | Title | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| 1 | Sales Order | ERPNext documentation (Frappe) | https://docs.frappe.io/erpnext/sales-order | 2026-12-09 | Order fields, customer purchase-order reference, delivery and billing progress, hold, close, cancel, and amend concepts. |
| 2 | Partial Fulfilment of Sales Order | ERPNext documentation (Frappe) | https://docs.frappe.io/erpnext/partial-fulfilment-of-sales-order | 2026-12-09 | Partial delivery, backorder, delivered and billed percentages, and the distinction between closing a balance and cancelling an order. |
| 3 | Credit Limit | ERPNext documentation (Frappe) | https://docs.frappe.io/erpnext/credit-limit | 2026-12-09 | Credit exposure at order confirmation, available credit, and the authorised override role. |
| 4 | Quotation | ERPNext documentation (Frappe) | https://docs.frappe.io/erpnext/quotation | 2026-12-09 | Quotation validity, draft and issued states, acceptance, expiry, and conversion to a sales order. |
| 5 | Sales Return | ERPNext documentation (Frappe) | https://docs.frappe.io/erpnext/sales-return | 2026-12-09 | Separation of stock return from financial credit, return against delivery or invoice, and partial return quantities. |
| 6 | Create quotations | Odoo 17.0 documentation | https://www.odoo.com/documentation/17.0/applications/sales/sales/send_quotations/create_quotations.html | 2026-12-09 | Quotation-to-order confirmation and the commercial fields of an offer. |
| 7 | Pricelists, discounts, and formulas | Odoo 17.0 documentation | https://www.odoo.com/documentation/17.0/applications/sales/sales/products_prices/prices/pricing.html | 2026-12-09 | Price-list scope, percentage discounts, rounding, and customer-specific pricing concepts. |
| 8 | Reservation methods | Odoo 17.0 documentation | https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/inventory/shipping_receiving/reservation_methods.html | 2026-12-09 | Reservation at confirmation, manual reservation, and reservation before the scheduled delivery date. |

### 13.2 Derivation Notes

1. **(S)** The order states, customer purchase-order reference, delivery and billing progress, and the
   close-versus-cancel distinction are informed by the public ERPNext Sales Order and Partial
   Fulfilment documentation. SAL's own state names, guards, and transition rules are derived.
2. **(S)** The distinction between a stock return and a financial credit, and the use of the original
   delivery or invoice as the return reference, are informed by the public ERPNext Sales Return
   documentation. The restocking fee, disposition, and return-window rules are derived.
3. **(S)** Credit exposure at order confirmation and the need for an authorised override are informed
   by the public ERPNext Credit Limit documentation. The available-credit formula, exception expiry,
   and approval matrix are derived.
4. **(S)** Quotation validity, acceptance, expiry, and conversion are informed by the public ERPNext
   Quotation and Odoo Create Quotations documentation. Versioning and supersession are derived.
5. **(S)** Price-list scope, percentage discount, and rounding concepts are informed by the public Odoo
   Pricelists documentation. Precedence, margin floor, promotion stacking, and the allocation residual
   rule are derived.
6. **(S)** Reservation timing concepts are informed by the public Odoo Reservation Methods
   documentation. The ATP formula, partial reservation, expiry, and release rules are derived.
7. **(D)** The order totals, discount cascade, approval thresholds, commission inputs, agreement
   consumption, return credit, and error catalog are the project's own business analysis and carry no
   third-party claim.
8. **(D)** No vendor source code, repository, database schema, private API, or internal design
   documentation was used. The public pages above are user documentation; their wording and examples
   were paraphrased, not copied.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| SAL-FR-001 | Create a quotation | Must | 3.1 |
| SAL-FR-002 | Price a quotation | Must | 3.1 |
| SAL-FR-003 | Issue a quotation and record acceptance | Must | 3.1 |
| SAL-FR-004 | Convert a quotation to a sales order | Must | 3.1 |
| SAL-FR-005 | Revise or cancel a quotation | Should | 3.1 |
| SAL-FR-006 | Capture a sales order | Must | 3.2 |
| SAL-FR-007 | Record the customer purchase-order reference | Must | 3.2 |
| SAL-FR-008 | Confirm a sales order | Must | 3.2 |
| SAL-FR-009 | Place an order on hold and resume it | Should | 3.2 |
| SAL-FR-010 | Change a confirmed order | Must | 3.2 |
| SAL-FR-011 | Cancel or close a sales order | Must | 3.2 |
| SAL-FR-012 | Resolve a price from a price list | Must | 3.3 |
| SAL-FR-013 | Apply line and order discounts | Must | 3.3 |
| SAL-FR-014 | Apply a promotion | Should | 3.3 |
| SAL-FR-015 | Validate margin and price override | Must | 3.3 |
| SAL-FR-016 | Request VAT determination for an order line | Must | 3.4 |
| SAL-FR-017 | Snapshot and refresh a tax determination | Must | 3.4 |
| SAL-FR-018 | Check availability and ATP | Must | 3.5 |
| SAL-FR-019 | Request a stock reservation | Must | 3.5 |
| SAL-FR-020 | Release a reservation | Must | 3.5 |
| SAL-FR-021 | Route an order for approval | Must | 3.6 |
| SAL-FR-022 | Record an approval decision | Must | 3.6 |
| SAL-FR-023 | Request a credit-limit check | Must | 3.6 |
| SAL-FR-024 | Approve a credit exception | Must | 3.6 |
| SAL-FR-025 | Create a delivery | Must | 3.7 |
| SAL-FR-026 | Release a delivery to inventory | Must | 3.7 |
| SAL-FR-027 | Confirm a delivery | Must | 3.7 |
| SAL-FR-028 | Deliver partially | Must | 3.7 |
| SAL-FR-029 | Manage a backorder | Must | 3.7 |
| SAL-FR-030 | Cancel a delivery | Should | 3.7 |
| SAL-FR-031 | Request a customer invoice | Must | 3.8 |
| SAL-FR-032 | Track and reconcile invoiced quantities | Must | 3.8 |
| SAL-FR-033 | Request a credit note | Must | 3.8 |
| SAL-FR-034 | Authorise a sales return | Must | 3.9 |
| SAL-FR-035 | Receive and dispose of returned goods | Must | 3.9 |
| SAL-FR-036 | Issue a return credit | Must | 3.9 |
| SAL-FR-037 | Record an exchange or commercial credit | Should | 3.9 |
| SAL-FR-038 | Maintain a sales agreement | Should | 3.10 |
| SAL-FR-039 | Release a call-off order against an agreement | Should | 3.10 |
| SAL-FR-040 | Calculate commission inputs | Could | 3.11 |
| SAL-FR-041 | Export commission inputs | Could | 3.11 |
| SAL-FR-042 | Consume customer and item master data | Must | 3.12 |
| SAL-FR-043 | Operate in standalone and degraded mode | Must | 3.12 |
| SAL-FR-044 | Publish sales events | Must | 3.12 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **ATP** | Available-to-promise: the quantity that can be committed after reservations, safety stock, and incoming supply within the horizon. |
| **Approval level** | The authority tier required by the order value, discount, or margin thresholds. |
| **Backorder** | The undelivered remainder of an order line kept open with a promised date and an expiry. |
| **Call-off** | An order released against a sales agreement, consuming its committed quantity or value. |
| **Change history** | The append-only record of an order change with before and after values, actor, reason, and approval. |
| **Commission input** | The calculated commission basis, rate, amount, and split handed to an external payout process. |
| **Credit exposure** | The customer's receivables plus open order commitments, compared with the credit limit. |
| **Credit note request** | A request to ACR to issue a customer credit note for a return or correction. |
| **Delivery** | The commercial record of goods or services handed to the customer. |
| **Discount** | A reduction from list price or from the line or order net amount. |
| **Fulfilment type** | Whether a line is a stocked good, a service, or a project milestone. |
| **Gross amount** | Net amount plus tax. |
| **Net amount** | Line or document value after quantity, price, and discounts, excluding tax. |
| **Order line** | One item, service, or milestone on a quotation or order. |
| **Partial delivery** | A delivery of less than the open order quantity, leaving a remainder. |
| **Price list** | An effective-dated set of selling prices for a scope. |
| **Price list entry** | One item price within a price list, optionally with a quantity break and period. |
| **Price snapshot** | The immutable price, discount, promotion, and price-source values used at confirmation. |
| **Promotion** | A time-bound rule granting a discount or free goods under an eligibility condition. |
| **Quotation** | A time-limited commercial offer to a customer. |
| **Reservation** | A request to INV to hold stock for a specific order line and need date. |
| **Return authorisation** | The approved permission for a customer to return identified quantities. |
| **Sales agreement** | A framework contract for committed quantity or value, released through call-offs. |
| **Sales order** | The customer's confirmed commitment and the company's obligation to deliver and bill. |
| **Tax determination** | The VAT result for a line: treatment, category, rate, amount, place of supply, and rule version. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create customer and item import or fixture data with active, blocked, and incomplete records.
- [ ] Create price lists, entries, promotions, and the price-resolution algorithm.
- [ ] Implement quotation creation, pricing, issue, acceptance, expiry, revision, and conversion.
- [ ] Implement order capture, customer purchase-order reference, hold, change, cancellation, and closure.
- [ ] Implement discount authority, margin floor, and approval routing with segregation of duties.
- [ ] Implement the VAT stub, tax determination snapshot, and pre-invoice refresh.
- [ ] Implement ATP, reservation request, partial reservation, release, and expiry.
- [ ] Implement delivery creation, release, confirmation, partial delivery, backorder, and cancellation.
- [ ] Implement the ACR invoice and credit-note stubs with idempotency and the accounting handoff.
- [ ] Implement return authorisation, INV receipt, disposition, restocking fee, and return credit.
- [ ] Implement sales agreements, call-off validation, and consumption tracking.
- [ ] Implement optional commission inputs and the external export reference.
- [ ] Implement the published and consumed events with duplicate and out-of-order behavior.
- [ ] Implement the reports, controls, configuration parameters, and degraded modes.
- [ ] Recompute the worked examples in §4, §5, §7.6, and §7.8.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All SAL tables use `NUMERIC` for money, rates, percentages, and
   quantities. No `money`, `real`, `double precision`, `float4`, or `float8` is used for a business
   numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Prices, discounts, totals, ATP quantities,
   margins, credits, and commission amounts use exact decimal arithmetic; binary floating point is not
   used. JSON payloads carry decimals as strings.
3. **Tenant leading keys.** Every tenant-scoped SAL record has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index.
4. **Immutability.** Confirmed orders, price and tax snapshots, approved approvals, confirmed
   deliveries, received returns, and issued credit requests are immutable; corrections create a new
   version, a change record, or a credit note.
5. **Document numbers.** A quotation, order, delivery, return, credit request, and agreement number is
   unique per tenant, legal entity, and document type, and is never reused after cancellation.
6. **Dates and time.** Business dates are ISO 8601 Gregorian dates; timestamps carry an offset. Validity
   and return windows use calendar days and include the end date.
7. **Currency.** Every document records its transaction currency and the legal entity's functional
   currency. A cross-currency comparison uses an exact decimal rate, rate type, and effective date;
   amounts are never added across currencies.
8. **Conformance checks.** A build is accepted when it passes the structural check, the contract
   scenarios in §7.8, the report reconciliation in §9.4, and the rule that SAL emits no journal and no
   stock movement of its own.

---

*This specification is normative for the Sales and Order Management module. It is self-contained and
does not require another module specification to build or accept the module.*
