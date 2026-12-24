---
module_id: SUB
module_name: Subscription and Recurring Billing
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [ACR, VAT, GNL, MDM]
  optional: [SAL, DOC]
provides_to: [ACR, GNL, DOC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Subscription and Recurring Billing — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Initial specification of the Subscription and Recurring Billing module (SUB): plans and price lists, billing cycles and schedules, subscriptions and contract terms, trial and activation, suspension, reactivation, cancellation, renewal, plan changes and quantity changes with proration, usage metering and rating, recurring invoice generation and idempotency, credit notes, dunning handoff, deferred revenue and revenue recognition handoff, tax through VAT, customer and item data through MDM, sales order context through SAL, contract documents through DOC, audit, and retention. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Subscription and Recurring Billing module (SUB) turns a commercial recurring offer into a governed
stream of service periods, billing events, invoice instructions, usage charges, and revenue schedules.
It owns the subscription contract record: which customer, which plan, which price, which billing cycle,
which service period, which quantity, and which lifecycle state apply at each moment. It decides **what
must be billed and when**, and it hands that decision to the invoice-owning module and the
revenue-owning ledger.

SUB is a **lifecycle, pricing, scheduling, rating, and billing-instruction** module. It does not issue
the customer invoice, calculate tax, post a journal, recognize revenue in the ledger, hold the customer
master, hold the item master, or store the signed contract file. Accounts Receivable (ACR) owns
customer invoices, credit notes, receivables, dunning execution, and their journals. The VAT module owns
tax determination, tax rates, place of supply, and tax evidence. General Ledger (GNL) owns journals,
deferred revenue balances, revenue accounts, and accounting periods. Master Data Management (MDM) owns
the customer and item master. Sales Order Management (SAL) owns the initial sales order. Document
Management (DOC) owns contract documents and their versions.

The module is deliberately **billing-model neutral**. It supports fixed recurring charges, per-unit
recurring charges, tiered usage charges, and combinations of them, without prescribing a vendor product
or a technology. Every monetary, quantity, percentage, and rate value is an exact decimal equivalent to
Java `BigDecimal`, represented as PostgreSQL `NUMERIC`; binary floating point is not used anywhere in
the billing path.

### 1.2 Business Outcomes

| Outcome | Business measure |
|---|---|
| Every recurring charge has a traceable plan and price | Each subscription cites a published plan version, a price list entry, a currency, and an effective date. |
| Every subscription has a complete billing schedule | Every active subscription has contiguous, non-overlapping service periods covering its term. |
| Lifecycle changes are reflected in billing | Every suspension, reactivation, upgrade, downgrade, quantity change, cancellation, and renewal has an effective date, a proration result, and an audit record. |
| Usage is measured, rated, and billed once | Every usage record has a meter, a period, an external reference, a rating result, and a single charge. |
| Invoice generation is idempotent | Re-running a billing run never creates a second invoice instruction for the same schedule line and version. |
| Tax is determined by the tax owner | Every taxable instruction carries a VAT response reference, a tax category, a rate, and a tax amount. |
| Revenue is recognized on a defensible schedule | Every accepted invoice has a revenue schedule whose lines sum to the invoice net and whose recognition dates fall in the service period. |
| Collections are coordinated, not duplicated | Every overdue subscription invoice is handed to ACR once, with a grace period and a suspension date. |
| The module works before its peers exist | Local stubs for MDM, ACR, VAT, GNL, SAL, and DOC allow standalone acceptance of plans, schedules, invoices, and revenue schedules. |

### 1.3 In Scope

1. **Plans and plan versions.** Plan catalogue, plan families, versioning, publication, retirement,
   entitlements, and eligibility rules.
2. **Price lists.** Currency-specific price lists, effective dates, plan and item prices, tier tables,
   and discount references.
3. **Billing cycles.** Monthly, quarterly, semi-annual, annual, and every-N-month cycles; advance and
   arrears timing; anchor days; cut-off offsets; short periods.
4. **Subscriptions and contract terms.** Customer, plan version, quantity, start and end, term number,
   renewal option, notice period, contract document reference, and sales order reference.
5. **Trial and activation.** Trial duration, conversion, expiry, activation prerequisites, and the first
   billing period.
6. **Lifecycle changes.** Suspension, reactivation, cancellation at period end, immediate cancellation,
   renewal, upgrade, downgrade, quantity change, and proration.
7. **Usage and metering.** Meter definitions, usage capture, duplicate protection, correction,
   included allowance, overage, tiered rating, and usage-period close.
8. **Recurring billing.** Billing runs, schedule-line readiness, invoice instruction generation,
   grouping, minimum amounts, and idempotency.
9. **Credit notes.** Cancellation credits, downgrade credits, billing-error credits, goodwill credits,
   and tax-adjusted credit note instructions.
10. **Tax handoff.** Supply facts to VAT, consume the tax determination, and reconcile the tax on every
    instruction.
11. **Dunning handoff.** Overdue invoice referral to ACR, grace period, suspension date, and payment
    clearing.
12. **Deferred revenue and revenue recognition handoff.** Revenue schedules, straight-line and daily
    recognition, residual handling, and handoff to GNL.
13. **Master data and documents.** Customer and item views from MDM; order context from SAL; contract
    document references from DOC.
14. **Controls, audit, retention, and reporting.** Segregation of duties, approvals, evidence,
    reconciliation, retention, legal hold, and subscription reports.

### 1.4 Out of Scope

| Excluded | Rationale |
|---|---|
| Customer invoice issuance, numbering, receivables, and invoice journals | Owned by ACR. SUB issues an invoice instruction only. |
| Credit note issuance and numbering | Owned by ACR. SUB issues a credit note instruction only. |
| Tax rates, place of supply, tax treatment, and tax returns | Owned by VAT. SUB supplies facts and consumes the determination. |
| Journal entries, deferred revenue balances, revenue accounts, and period close | Owned by GNL. SUB posts nothing. |
| Customer master, item master, billing contact, and tax registration data | Owned by MDM. SUB keeps snapshots for evidence. |
| Sales orders, quotations, and order approval | Owned by SAL. SUB may consume an order reference. |
| Contract document storage, e-signature evidence, and document retention | Owned by DOC. SUB stores the document reference and hash. |
| Inventory, stock movement, goods delivery, and fulfilment | Not in scope. SUB bills services and non-stock items only. |
| Payroll, gross-to-net pay, and payroll postings | Owned by PYR. Not in scope. |
| Payment execution, bank reconciliation, and cash application | Owned by Cash and Bank (CSB) and ACR; SUB consumes the resulting events. |
| Dunning letter content, collection agency work, and litigation | Owned by ACR. SUB defines when a case is handed off and when service is suspended. |
| Pricing strategy, discount approval policy, and revenue policy design | Business policy outside the module; SUB records the approved values. |
| User interface, database schema, API protocol, and infrastructure | Project-wide exclusion. SUB defines business fields, rules, statuses, and evidence. |

### 1.5 Actors and Roles

| Actor | Responsibility in this module |
|---|---|
| **Subscription Manager** | Owns the subscription portfolio, plan changes, renewals, and lifecycle decisions. |
| **Billing Specialist** | Maintains billing schedules, runs recurring billing, resolves billing exceptions, and issues credit note instructions. |
| **Revenue Accountant** | Reviews revenue schedules, deferred revenue handoffs, and the reconciliation of billed to recognized revenue. |
| **Sales Representative** | Creates the initial order context and requests a subscription for a customer. |
| **Customer** | Receives the service, is billed, requests changes, and disputes charges through the responsible actor. |
| **Credit Controller** | Monitors overdue subscription invoices, approves dunning handoff, and approves suspension for non-payment. |
| **Tax Specialist** | Confirms tax categories and reviews exceptions returned by VAT. |
| **Master Data Steward** | Maintains customer and item master data and resolves blocked or incomplete records. |
| **Contract Administrator** | Confirms contract terms, signed documents, notice periods, and renewal options. |
| **Financial Controller** | Approves material proration, credit note, and revenue schedule decisions. |
| **Internal Auditor** | Samples plans, prices, lifecycle changes, billing runs, credits, and revenue schedules. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **SUB** | The Subscription and Recurring Billing module. |
| **Plan** | A sellable recurring offering with a billing cycle, a pricing model, and an entitlement set. |
| **Plan version** | An immutable published revision of a plan; subscriptions cite one version. |
| **Price list** | A currency-specific set of effective-dated prices for plans and items. |
| **Billing cycle** | The interval and timing convention used to divide a subscription paid term into service periods; the anchor day is the day of the month on which a period starts. |
| **Billing schedule** | The ordered set of service periods and planned billing dates for a subscription. |
| **Schedule line** | One service period on a billing schedule, with a planned billing date and a status. |
| **Subscription** | The customer-specific contract record that binds a plan version, price, quantity, term, and billing cycle. |
| **Contract term** | One renewal-bounded period of a subscription with its own start, end, price, and quantity. |
| **Trial** | A period before activation during which no recurring charge is raised. |
| **Activation** | The business event that makes a subscription billable and starts its billing schedule. |
| **Suspension** | A temporary stop of service and billing, usually for non-payment or a customer request. |
| **Reactivation** | The resumption of a suspended subscription with a regenerated future schedule. |
| **Cancellation** | The ending of a subscription at period end or immediately, with a final settlement. |
| **Renewal** | The creation of a new contract term for an existing subscription. |
| **Upgrade / downgrade** | A change to a higher or lower plan version, effective immediately or at the next period. |
| **Proration** | The proportional allocation of a price to the part of a service period that is used. |
| **Usage record** | A measured quantity for a meter and a subscription, with a period and an external reference. |
| **Meter** | A defined usage dimension with a unit of measure, an allowance, and a rating method. |
| **Rating** | The conversion of measured usage into a monetary charge using a plan version's tiers. |
| **Invoice instruction** | The business request from SUB to ACR to issue one customer invoice. |
| **Credit note instruction** | The business request from SUB to ACR to issue one credit note. |
| **Billing run** | A controlled execution that selects ready schedule lines and produces invoice instructions. |
| **Revenue schedule** | The dated allocation of an invoice net amount to recognition periods. |
| **Deferred revenue** | Consideration billed or received before the related service is recognized. |
| **Dunning** | The collections process for an overdue invoice, executed by ACR. |
| **Grace period** | The configured days after the due date before service may be suspended. |
| **Snapshot** | An immutable copy of master or contract data retained as business evidence. |
| **Degraded mode** | A visible manual mode used when an external peer is absent. |

---

## 2. Domain Model

### 2.1 Owned Entities

SUB owns plans, plan versions, price lists, billing cycles, subscriptions, contract terms, schedule
lines, subscription changes, usage periods, usage records, rated usage, billing runs, invoice
instructions, credit note instructions, revenue schedules, and dunning cases. It does not own the
customer master, item master, tax determination, invoices, credit notes, journals, or contract
documents.

**Tenancy rule.** Every tenant-scoped entity carries an immutable `tenant_id` as the leading component
of its primary key and every tenant-scoped unique key, foreign key, and index. Global reference
entities are listed in Appendix D. Every money, rate, percentage, quantity, and duration is an exact
decimal equivalent to Java `BigDecimal`, stored as PostgreSQL `NUMERIC`; binary floating point is not
used.

#### 2.1.1 Plan

```json
{
  "name": "Plan",
  "kind": "aggregate_root",
  "description": "A sellable recurring offering with a billing cycle and an entitlement set.",
  "identity": ["tenant_id", "plan_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plan_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plan_code", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "plan_family", "type": "string(40)", "required": false},
    {"name": "description", "type": "string(500)", "required": false},
    {"name": "default_billing_cycle_id", "type": "ref(BillingCycle)", "required": true},
    {"name": "pricing_model", "type": "enum(FIXED|PER_UNIT|TIERED|FIXED_PLUS_USAGE)", "required": true},
    {"name": "entitlements", "type": "array(Entitlement)", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|RETIRED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "current_version_id", "type": "ref(PlanVersion)", "required": false}
  ],
  "invariants": [
    "plan_code is unique within the tenant",
    "a RETIRED plan cannot be used for a new subscription",
    "an ACTIVE plan has exactly one current published version at a date",
    "effective_to is later than effective_from when present"
  ],
  "lifecycle": "SUB-SM-001"
}
```

#### 2.1.2 PlanVersion

```json
{
  "name": "PlanVersion",
  "kind": "entity",
  "description": "An immutable published revision of a plan with its price and revenue treatment.",
  "identity": ["tenant_id", "plan_version_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plan_version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "plan_id", "type": "ref(Plan)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true, "immutable": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": true},
    {"name": "unit_price", "type": "money", "required": true,
     "description": "Monthly price for one unit; a schedule line multiplies it by calendar-month portions."},
    {"name": "pricing_model", "type": "enum(FIXED|PER_UNIT|TIERED|FIXED_PLUS_USAGE)", "required": true},
    {"name": "tiers", "type": "array(PriceTier)", "required": false},
    {"name": "revenue_treatment", "type": "enum(RECURRING_SERVICE|USAGE_SERVICE|ONE_TIME)", "required": true},
    {"name": "status", "type": "enum(DRAFT|PUBLISHED|SUPERSEDED)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "version_number is unique per plan",
    "a PUBLISHED version is immutable; a change creates a new version",
    "unit_price.currency equals price_list_id.currency",
    "tiers are contiguous, ascending, and non-overlapping"
  ],
  "lifecycle": "SUB-SM-001"
}
```

#### 2.1.3 PriceList

```json
{
  "name": "PriceList",
  "kind": "aggregate_root",
  "description": "A currency-specific set of effective-dated prices for plans and billable items.",
  "identity": ["tenant_id", "price_list_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "price_list_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|EXPIRED)", "required": true},
    {"name": "entries", "type": "array(PriceListEntry)", "required": true, "min_items": 0}
  ],
  "invariants": [
    "code is unique within the tenant",
    "one price entry per plan version, item, and effective date range",
    "an ACTIVE price list has at least one effective entry",
    "price entry currency equals price list currency",
    "effective_to is later than effective_from when present"
  ],
  "lifecycle": "SUB-SM-001"
}
```

#### 2.1.4 BillingCycle

```json
{
  "name": "BillingCycle",
  "kind": "entity",
  "description": "The interval and timing convention used to divide a subscription term into periods.",
  "identity": ["tenant_id", "billing_cycle_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "billing_cycle_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "interval_months", "type": "int", "required": true},
    {"name": "timing", "type": "enum(ADVANCE|ARREARS)", "required": true},
    {"name": "anchor_day", "type": "int", "required": true,
     "description": "Day of month on which a service period starts; clamped to the last day of a shorter month."},
    {"name": "cut_off_offset_days", "type": "int", "required": true},
    {"name": "status", "type": "enum(ACTIVE|INACTIVE)", "required": true}
  ],
  "invariants": [
    "interval_months is between 1 and 12 inclusive",
    "anchor_day is between 1 and 31 inclusive and clamps to the last day of a shorter month",
    "cut_off_offset_days is greater than or equal to zero",
    "code is unique within the tenant"
  ],
  "lifecycle": "SUB-SM-001"
}
```

#### 2.1.5 Subscription

```json
{
  "name": "Subscription",
  "kind": "aggregate_root",
  "description": "The customer-specific recurring contract record that drives billing and revenue.",
  "identity": ["tenant_id", "subscription_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "document_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "customer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "customer_snapshot", "type": "object", "required": true},
    {"name": "plan_version_id", "type": "ref(PlanVersion)", "required": true},
    {"name": "price_list_id", "type": "ref(PriceList)", "required": true},
    {"name": "billing_cycle_id", "type": "ref(BillingCycle)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "quantity", "type": "decimal(18,4)", "required": true},
    {"name": "unit_price_snapshot", "type": "money", "required": true,
     "description": "Monthly price per unit resolved at activation."},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": false},
    {"name": "trial_end_date", "type": "date", "required": false},
    {"name": "activation_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(DRAFT|TRIAL|ACTIVE|SUSPENDED|PENDING_CANCELLATION|CANCELLED|EXPIRED)", "required": true},
    {"name": "current_term_number", "type": "int", "required": true},
    {"name": "auto_renew", "type": "bool", "required": true},
    {"name": "sales_order_ref", "type": "string(64)", "required": false},
    {"name": "contract_document_ref", "type": "string(64)", "required": false},
    {"name": "carry_forward_amount", "type": "money", "required": false},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "end_date is later than start_date when present",
    "customer_id is ACTIVE in the MDM view at activation",
    "currency is immutable after the first accepted invoice instruction",
    "an ACTIVE subscription has a billing schedule covering its paid term from activation to end",
    "status transitions follow SUB-SM-002",
    "unit_price_snapshot equals the resolved price list entry at activation",
    "carry_forward_amount.currency equals the subscription currency when present"
  ],
  "lifecycle": "SUB-SM-002"
}
```

#### 2.1.6 ContractTerm

```json
{
  "name": "ContractTerm",
  "kind": "entity",
  "description": "One renewal-bounded period of a subscription with its own price, quantity, and options.",
  "identity": ["tenant_id", "contract_term_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "contract_term_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true, "immutable": true},
    {"name": "term_number", "type": "int", "required": true},
    {"name": "term_start", "type": "date", "required": true},
    {"name": "term_end", "type": "date", "required": true},
    {"name": "plan_version_id", "type": "ref(PlanVersion)", "required": true},
    {"name": "quantity", "type": "decimal(18,4)", "required": true},
    {"name": "unit_price", "type": "money", "required": true,
     "description": "Monthly price per unit for the term."},
    {"name": "discount_amount", "type": "money", "required": false},
    {"name": "renewal_option", "type": "enum(AUTO|MANUAL|NONE)", "required": true},
    {"name": "notice_days", "type": "int", "required": true},
    {"name": "signed_document_ref", "type": "string(64)", "required": false},
    {"name": "status", "type": "enum(DRAFT|ACTIVE|COMPLETED|TERMINATED)", "required": true}
  ],
  "invariants": [
    "term_end is later than term_start",
    "term_number is unique per subscription",
    "one ACTIVE term per subscription at a date",
    "discount_amount does not exceed the term's gross recurring value"
  ],
  "lifecycle": "SUB-SM-002"
}
```

#### 2.1.7 SubscriptionChange

```json
{
  "name": "SubscriptionChange",
  "kind": "entity",
  "description": "A requested or applied lifecycle, plan, quantity, or term change with its proration result.",
  "identity": ["tenant_id", "change_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "change_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true, "immutable": true},
    {"name": "change_type", "type": "enum(UPGRADE|DOWNGRADE|QUANTITY|SUSPEND|REACTIVATE|CANCEL|RENEW|TRIAL_CONVERT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "from_plan_version_id", "type": "ref(PlanVersion)", "required": false},
    {"name": "to_plan_version_id", "type": "ref(PlanVersion)", "required": false},
    {"name": "from_quantity", "type": "decimal(18,4)", "required": false},
    {"name": "to_quantity", "type": "decimal(18,4)", "required": false},
    {"name": "proration_factor", "type": "decimal(18,12)", "required": false},
    {"name": "net_amount", "type": "money", "required": false},
    {"name": "credit_amount", "type": "money", "required": false},
    {"name": "reason", "type": "string(500)", "required": true},
    {"name": "approval_ref", "type": "string(64)", "required": false},
    {"name": "status", "type": "enum(DRAFT|APPROVED|APPLIED|REVERSED)", "required": true}
  ],
  "invariants": [
    "effective_date is not earlier than the subscription start date",
    "exactly one of net_amount and credit_amount is non-zero when the change is financial",
    "proration_factor is between 0 and 1 inclusive",
    "an APPLIED change is immutable; a reversal creates a new change"
  ],
  "lifecycle": "SUB-SM-002"
}
```

#### 2.1.8 UsagePeriod

```json
{
  "name": "UsagePeriod",
  "kind": "entity",
  "description": "The open, closed, and locked window in which usage is measured and rated for a subscription.",
  "identity": ["tenant_id", "usage_period_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "usage_period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "cut_off_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(OPEN|CLOSED|LOCKED)", "required": true},
    {"name": "closed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "period_start and period_end are within the subscription term",
    "usage periods for one subscription do not overlap",
    "cut_off_date is on or after period_end",
    "a LOCKED period accepts no new usage record"
  ],
  "lifecycle": "SUB-SM-007"
}
```

#### 2.1.9 UsageRecord

```json
{
  "name": "UsageRecord",
  "kind": "entity",
  "description": "A measured quantity for a meter and subscription, with its period and external reference.",
  "identity": ["tenant_id", "usage_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "usage_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true, "immutable": true},
    {"name": "usage_period_id", "type": "ref(UsagePeriod)", "required": true},
    {"name": "meter_code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "quantity", "type": "decimal(24,6)", "required": true},
    {"name": "unit_of_measure", "type": "string(16)", "required": true},
    {"name": "usage_at", "type": "datetime", "required": true},
    {"name": "external_reference", "type": "string(80)", "required": true, "immutable": true},
    {"name": "source", "type": "enum(METER|IMPORT|MANUAL)", "required": true},
    {"name": "status", "type": "enum(RECEIVED|VALIDATED|RATED|REJECTED|CORRECTED)", "required": true},
    {"name": "correction_of_id", "type": "ref(UsageRecord)", "required": false}
  ],
  "invariants": [
    "quantity is greater than or equal to zero",
    "external_reference is unique per tenant and meter",
    "usage_at falls within the usage period",
    "a corrected record keeps the original and points to it"
  ],
  "lifecycle": "SUB-SM-007"
}
```

#### 2.1.10 RatedUsage

```json
{
  "name": "RatedUsage",
  "kind": "entity",
  "description": "The finalized rating result for one meter and usage period.",
  "identity": ["tenant_id", "rated_usage_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rated_usage_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true},
    {"name": "usage_period_id", "type": "ref(UsagePeriod)", "required": true},
    {"name": "meter_code", "type": "string(40)", "required": true},
    {"name": "measured_quantity", "type": "decimal(24,6)", "required": true},
    {"name": "included_quantity", "type": "decimal(24,6)", "required": true},
    {"name": "billable_quantity", "type": "decimal(24,6)", "required": true},
    {"name": "rating_method", "type": "enum(GRADUATED|VOLUME|FLAT)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "rating_version", "type": "int", "required": true},
    {"name": "status", "type": "enum(DRAFT|FINAL|SUPERSEDED)", "required": true}
  ],
  "invariants": [
    "billable_quantity equals MAX(0, measured_quantity minus included_quantity)",
    "amount.currency equals the subscription currency",
    "one FINAL rating per subscription, meter, and usage period",
    "a re-rating creates a new version and supersedes the prior one"
  ],
  "lifecycle": "SUB-SM-007"
}
```

#### 2.1.11 BillingRun

```json
{
  "name": "BillingRun",
  "kind": "aggregate_root",
  "description": "A controlled execution that selects ready schedule lines and produces invoice instructions.",
  "identity": ["tenant_id", "billing_run_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "billing_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "run_date", "type": "date", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "status", "type": "enum(DRAFT|RUNNING|COMPLETED|FAILED|REVERSED)", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "instruction_count", "type": "int", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_net", "type": "money", "required": true},
    {"name": "total_tax", "type": "money", "required": true},
    {"name": "started_at", "type": "datetime", "required": true},
    {"name": "finished_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "run_number is unique per tenant and fiscal year",
    "a COMPLETED run is immutable",
    "instruction_count equals the number of instructions created by the run, including rejected ones",
    "total_net and total_tax use one currency per run"
  ],
  "lifecycle": "SUB-SM-003"
}
```

#### 2.1.12 InvoiceInstruction

```json
{
  "name": "InvoiceInstruction",
  "kind": "aggregate_root",
  "description": "The business request from SUB to ACR to issue one customer invoice.",
  "identity": ["tenant_id", "invoice_instruction_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_instruction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "instruction_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true, "immutable": true},
    {"name": "schedule_line_ids", "type": "array(ref(ScheduleLine))", "required": true, "immutable": true, "min_items": 1},
    {"name": "customer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "service_period_start", "type": "date", "required": true},
    {"name": "service_period_end", "type": "date", "required": true},
    {"name": "lines", "type": "array(InstructionLine)", "required": true, "min_items": 1},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "tax_response_ref", "type": "string(64)", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|ACCEPTED|REJECTED|CANCELLED)", "required": true},
    {"name": "acr_invoice_id", "type": "uuid", "required": false},
    {"name": "idempotency_key", "type": "string(120)", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true}
  ],
  "invariants": [
    "net_amount.amount = SUM(lines.net_amount.amount)",
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "all monetary values use the instruction currency",
    "every instruction line shares the instruction service period",
    "idempotency_key is unique within the tenant",
    "an ACCEPTED instruction has an acr_invoice_id",
    "a REJECTED instruction preserves the ACR reason and creates no receivable"
  ],
  "lifecycle": "SUB-SM-004"
}
```

#### 2.1.13 CreditNoteInstruction

```json
{
  "name": "CreditNoteInstruction",
  "kind": "aggregate_root",
  "description": "The business request from SUB to ACR to issue one credit note against a subscription invoice.",
  "identity": ["tenant_id", "credit_note_instruction_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "credit_note_instruction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "instruction_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "invoice_instruction_id", "type": "ref(InvoiceInstruction)", "required": true},
    {"name": "acr_invoice_id", "type": "uuid", "required": true},
    {"name": "reason", "type": "enum(CANCELLATION|DOWNGRADE|BILLING_ERROR|GOODWILL)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "tax_amount", "type": "money", "required": true},
    {"name": "gross_amount", "type": "money", "required": true},
    {"name": "tax_response_ref", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(DRAFT|SUBMITTED|ACCEPTED|REJECTED|CANCELLED)", "required": true},
    {"name": "acr_credit_note_id", "type": "uuid", "required": false},
    {"name": "idempotency_key", "type": "string(120)", "required": true, "immutable": true}
  ],
  "invariants": [
    "gross_amount.amount = net_amount.amount + tax_amount.amount",
    "gross_amount does not exceed the referenced invoice gross amount less prior credits",
    "currency equals the referenced invoice currency",
    "a credit note instruction cites a tax response"
  ],
  "lifecycle": "SUB-SM-004"
}
```

#### 2.1.14 RevenueSchedule

```json
{
  "name": "RevenueSchedule",
  "kind": "aggregate_root",
  "description": "The dated allocation of an invoice net amount to revenue recognition periods.",
  "identity": ["tenant_id", "revenue_schedule_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "revenue_schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "invoice_instruction_id", "type": "ref(InvoiceInstruction)", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "service_period_start", "type": "date", "required": true},
    {"name": "service_period_end", "type": "date", "required": true},
    {"name": "recognition_method", "type": "enum(DAILY|STRAIGHT_LINE)", "required": true},
    {"name": "lines", "type": "array(RevenueScheduleLine)", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(DRAFT|APPROVED|HANDED_OFF|COMPLETED|SUPERSEDED)", "required": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "gnl_reference", "type": "string(64)", "required": false},
    {"name": "content_hash", "type": "string(64)", "required": true}
  ],
  "invariants": [
    "SUM(lines.amount.amount) = total_amount.amount",
    "total_amount equals the referenced invoice net amount",
    "lines are contiguous and cover the service period without gaps",
    "the final line absorbs the rounding residual",
    "a HANDED_OFF schedule is immutable; a correction creates a new version"
  ],
  "lifecycle": "SUB-SM-005"
}
```

#### 2.1.15 DunningCase

```json
{
  "name": "DunningCase",
  "kind": "aggregate_root",
  "description": "The collections referral for one overdue subscription invoice, with grace and suspension dates.",
  "identity": ["tenant_id", "dunning_case_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "dunning_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true},
    {"name": "customer_id", "type": "uuid", "required": true},
    {"name": "invoice_instruction_id", "type": "ref(InvoiceInstruction)", "required": true},
    {"name": "acr_invoice_id", "type": "uuid", "required": true},
    {"name": "overdue_amount", "type": "money", "required": true},
    {"name": "due_date", "type": "date", "required": true},
    {"name": "days_overdue", "type": "int", "required": true},
    {"name": "grace_days", "type": "int", "required": true},
    {"name": "suspension_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(OPEN|HANDED_OFF|RESOLVED|CLOSED)", "required": true},
    {"name": "handed_off_at", "type": "datetime", "required": false},
    {"name": "resolution", "type": "string(200)", "required": false}
  ],
  "invariants": [
    "days_overdue is greater than zero at handoff",
    "overdue_amount is positive and in the invoice currency",
    "one open dunning case per invoice",
    "a RESOLVED case records the payment or write-off reference",
    "suspension_date is later than the due date plus grace_days"
  ],
  "lifecycle": "SUB-SM-006"
}
```

#### 2.1.16 ScheduleLine

```json
{
  "name": "ScheduleLine",
  "kind": "entity",
  "description": "One service period on a subscription billing schedule with its planned billing date.",
  "identity": ["tenant_id", "schedule_line_id"],
  "fields": [
    {"name": "tenant_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "subscription_id", "type": "ref(Subscription)", "required": true, "immutable": true},
    {"name": "schedule_version", "type": "int", "required": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "planned_billing_date", "type": "date", "required": true},
    {"name": "service_days", "type": "int", "required": true},
    {"name": "planned_amount", "type": "money", "required": true,
     "description": "Amount for this service period, computed from monthly price portions."},
    {"name": "status", "type": "enum(PLANNED|READY|BILLED|SKIPPED|FAILED|SUPERSEDED)", "required": true},
    {"name": "invoice_instruction_id", "type": "ref(InvoiceInstruction)", "required": false},
    {"name": "superseded_by_id", "type": "ref(ScheduleLine)", "required": false}
  ],
  "invariants": [
    "period_end is later than period_start",
    "line_number is unique per subscription and schedule version",
    "lines for one schedule version are contiguous and non-overlapping",
    "a BILLED line has an invoice_instruction_id",
    "planned_amount.currency equals the subscription currency"
  ],
  "lifecycle": "SUB-SM-003"
}
```

#### 2.1.17 Inline business structures

```json
[
  {
    "name": "Entitlement",
    "fields": [
      {"name": "feature_code", "type": "string(40)", "required": true},
      {"name": "limit_quantity", "type": "decimal(24,6)", "required": false},
      {"name": "unit_of_measure", "type": "string(16)", "required": false},
      {"name": "enforcement", "type": "enum(ADVISORY|HARD)", "required": true}
    ],
    "invariants": ["feature_code is unique within a plan", "a HARD limit blocks activation above the limit"]
  },
  {
    "name": "CustomerSnapshot",
    "fields": [
      {"name": "legal_name", "type": "string(200)", "required": true},
      {"name": "tax_registration_number", "type": "string(40)", "required": false},
      {"name": "billing_contact_name", "type": "string(120)", "required": true},
      {"name": "billing_contact_email", "type": "string(160)", "required": true},
      {"name": "currency", "type": "string(3)", "required": true},
      {"name": "tax_category", "type": "string(40)", "required": true},
      {"name": "view_hash", "type": "string(64)", "required": true}
    ],
    "invariants": ["the snapshot is immutable after activation", "the snapshot currency equals the subscription currency"]
  },
  {
    "name": "PriceTier",
    "fields": [
      {"name": "from_quantity", "type": "decimal(24,6)", "required": true},
      {"name": "to_quantity", "type": "decimal(24,6)", "required": false},
      {"name": "unit_price", "type": "money", "required": true}
    ],
    "invariants": ["tiers are ascending and contiguous", "the last tier has no upper bound"]
  },
  {
    "name": "PriceListEntry",
    "fields": [
      {"name": "entry_id", "type": "uuid", "required": true},
      {"name": "plan_version_id", "type": "ref(PlanVersion)", "required": false},
      {"name": "item_id", "type": "uuid", "required": false},
      {"name": "unit_price", "type": "money", "required": true},
      {"name": "pricing_model", "type": "enum(FIXED|PER_UNIT|TIERED|FIXED_PLUS_USAGE)", "required": true},
      {"name": "tiers", "type": "array(PriceTier)", "required": false},
      {"name": "effective_from", "type": "date", "required": true},
      {"name": "effective_to", "type": "date", "required": false}
    ],
    "invariants": ["exactly one of plan_version_id and item_id is present", "unit_price.currency equals the price list currency"]
  },
  {
    "name": "InstructionLine",
    "fields": [
      {"name": "line_id", "type": "uuid", "required": true},
      {"name": "item_id", "type": "uuid", "required": true},
      {"name": "description", "type": "string(200)", "required": true},
      {"name": "quantity", "type": "decimal(18,4)", "required": true},
      {"name": "unit_price", "type": "money", "required": true},
      {"name": "net_amount", "type": "money", "required": true},
      {"name": "tax_category", "type": "string(40)", "required": true},
      {"name": "service_period_start", "type": "date", "required": true},
      {"name": "service_period_end", "type": "date", "required": true},
      {"name": "revenue_account_purpose", "type": "string(40)", "required": true},
      {"name": "deferred_revenue_account_purpose", "type": "string(40)", "required": true}
    ],
    "invariants": ["net_amount.amount = ROUND(quantity * unit_price.amount, currency scale)"]
  },
  {
    "name": "RevenueScheduleLine",
    "fields": [
      {"name": "line_id", "type": "uuid", "required": true},
      {"name": "recognition_date", "type": "date", "required": true},
      {"name": "period_start", "type": "date", "required": true},
      {"name": "period_end", "type": "date", "required": true},
      {"name": "amount", "type": "money", "required": true},
      {"name": "deferred_account_purpose", "type": "string(40)", "required": true},
      {"name": "revenue_account_purpose", "type": "string(40)", "required": true},
      {"name": "status", "type": "enum(PLANNED|RECOGNIZED|FAILED)", "required": true}
    ],
    "invariants": ["one line per recognition period", "amount is positive or zero"]
  }
]
```

### 2.2 External Entity Views

| Entity | Owner | Fields used by SUB | Freshness | Fallback |
|---|---|---|---|---|
| CustomerView | MDM | customer_id, legal_name, status, currency, tax_registration_number, billing_contact, payment_term, tax_category | At activation and instruction | Manual customer import; activation blocked without a valid customer |
| ItemView | MDM | item_id, name, type (SERVICE or NON_STOCK), status, unit_of_measure, tax_category, revenue_account_purpose, deferred_revenue_account_purpose | At plan publication and instruction | Manual item register; billing blocked for an unknown item |
| TaxDeterminationView | VAT | tax_category, jurisdiction, rate, taxable_amount, tax_amount, treatment_code, exemption_reason, response_ref | At each invoice or credit instruction | Manual tax table marked degraded; production use requires approval |
| SalesOrderView | SAL | sales_order_id, customer_id, status, lines, net_amount, currency, requested_start_date, contract_reference | At subscription creation | Manual subscription entry with the order reference recorded as absent |
| ContractDocumentView | DOC | document_id, document_type, version, status, signed_at, content_hash, retention_class | At contract term creation and change | Manual document reference and hash register |
| InvoiceStatusView | ACR | invoice_id, document_number, status, posted_at, due_date, outstanding_amount, currency | After instruction submission and on events | Synchronous response retained; reconciliation report shows unconfirmed instructions |
| PaymentView | ACR and CSB | receipt_id, invoice_id, applied_amount, currency, applied_at, status | On payment event | Manual receipt register; the dunning case stays open until confirmed |
| PeriodView | GNL | period_id, legal_entity_id, period_start, period_end, status | Before every revenue handoff | Manual period confirmation by the Revenue Accountant |

### 2.3 Entity Relationships

| Relationship | Cardinality | Rule |
|---|---|---|
| `Plan` → `PlanVersion` | one to many | A plan has versions; at most one is current at a date. |
| `PriceList` → `PriceListEntry` | one to many | Entries are effective-dated and currency-specific. |
| `PlanVersion` → `PriceList` | many to one | A published version cites one price list. |
| `BillingCycle` → `Plan` | one to many | A plan has a default cycle; a subscription may use another permitted cycle. |
| `Subscription` → `ContractTerm` | one to many | Each renewal creates a new term; one term is active at a time. |
| `Subscription` → `ScheduleLine` | one to many | The billing schedule covers the active term. |
| `Subscription` → `SubscriptionChange` | one to many | Every lifecycle or financial change is recorded. |
| `Subscription` → `UsagePeriod` | one to many | Usage periods follow the billing periods. |
| `UsagePeriod` → `UsageRecord` | one to many | Records are measured within the open period. |
| `UsagePeriod` → `RatedUsage` | one to many | One final rating per meter and period. |
| `BillingRun` → `InvoiceInstruction` | one to many | A run creates instructions for ready schedule lines. |
| `InvoiceInstruction` → `CreditNoteInstruction` | one to many | Credits reference the invoice they reduce. |
| `InvoiceInstruction` → `RevenueSchedule` | one to one | Each accepted invoice has one current revenue schedule. |
| `InvoiceInstruction` → `DunningCase` | one to one | An overdue invoice has at most one open case. |

### 2.4 State Machines and Lifecycles

#### 2.4.1 SUB-SM-001 — Plan, plan version, price list, and billing cycle

A successful publication moves the plan to `ACTIVE` and its version to `PUBLISHED` in one business
decision. The same table records price-list and billing-cycle expiry because those objects follow the
same effective-dated publication discipline.

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft plan | Plan code unique and cycle active | `DRAFT` | Plan and first version created |
| `DRAFT` | Publish version | Price entry effective, tiers valid, revenue treatment set | `ACTIVE` / `PUBLISHED` | Version immutable; content hash stored |
| `ACTIVE` | Supersede version | A newer version is published | `ACTIVE` / `SUPERSEDED` | New subscriptions use the newer version |
| `ACTIVE` | Retire plan | No active subscription depends on the current version | `RETIRED` | Plan closed to new business |
| `ACTIVE` | Expire price list | Effective end date reached | `EXPIRED` | No new subscription resolves a price |

#### 2.4.2 SUB-SM-002 — Subscription and contract term

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create draft | Customer active, plan version published, start date set | `DRAFT` | Subscription and first term drafted |
| `DRAFT` | Start trial | Trial duration configured and not previously used | `TRIAL` | Trial end set; no recurring instruction |
| `DRAFT` or `TRIAL` | Activate | Activation prerequisites satisfied | `ACTIVE` | Schedule generated; activation event published |
| `ACTIVE` | Suspend | Approved reason and effective date | `SUSPENDED` | Future schedule lines skipped; billing paused |
| `SUSPENDED` | Reactivate | Blocking condition cleared and approval recorded | `ACTIVE` | Future schedule regenerated; reactivation event |
| `ACTIVE` | Request cancellation | Notice period satisfied | `PENDING_CANCELLATION` | Cancellation date recorded; renewal stopped |
| `TRIAL` | Cancel | Trial cancelled before conversion | `CANCELLED` | No billing; terminal state |
| `SUSPENDED` | Cancel | Approved final settlement | `CANCELLED` | Final credit or write-off assessed |
| `PENDING_CANCELLATION` | Revoke cancellation | Customer requests continuation before the date | `ACTIVE` | Renewal option restored |
| `ACTIVE` or `PENDING_CANCELLATION` | Cancel at period end | Cancellation date reached | `CANCELLED` | Final bill or credit; terminal state |
| `ACTIVE` | Cancel immediately | Approved immediate cancellation | `CANCELLED` | Credit note instruction for unused service |
| `ACTIVE` | Term end without renewal | End date reached and auto-renew off | `EXPIRED` | Terminal state; no further billing |
| `ACTIVE` | Renew | Renewal window open and no cancellation | `ACTIVE` | New contract term; renewal event |

#### 2.4.3 SUB-SM-003 — Billing schedule line and billing run

The `Start run` row and the two rows whose From state is `RUNNING` describe the `BillingRun`; the
remaining rows describe a `ScheduleLine` produced or updated by that run.

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Start run | No completed run for the tenant and date | `RUNNING` | Schedule lines selected and locked |
| `RUNNING` | Complete run | All groups processed and totals reconciled | `COMPLETED` | Totals and exceptions stored |
| `RUNNING` | Fail run | Unrecoverable run-level error | `FAILED` | Exception opened; no partial acceptance reported |
| `COMPLETED` | Reverse run | Approved reversal before any instruction is accepted | `REVERSED` | Instructions cancelled; schedule lines released |
| — | Plan period | Schedule generated for an active term | `PLANNED` | Period and planned billing date recorded |
| `PLANNED` | Become ready | Planned date reached and prerequisites satisfied | `READY` | Line selectable by a billing run |
| `READY` | Bill | Run selects the line and creates an instruction | `BILLED` | Instruction links to the line; line immutable |
| `PLANNED` or `READY` | Skip | Suspension or cancellation covers the period | `SKIPPED` | Reason recorded; no instruction |
| `READY` | Fail | Instruction rejected and retry limit reached | `FAILED` | Exception opened for the Billing Specialist |
| `BILLED` | Credit | A credit note instruction is accepted | `BILLED` | Credit reference recorded; original remains |
| `BILLED` | Reject | ACR rejects the instruction | `READY` | Exception opened; line becomes billable again |
| `PLANNED` or `READY` | Supersede | A change regenerates the future schedule | `SUPERSEDED` | Replacement line cites the prior line |

#### 2.4.4 SUB-SM-004 — Invoice and credit note instruction

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Draft instruction | Schedule line ready and tax response valid | `DRAFT` | Totals computed and reconciled |
| `DRAFT` | Submit to ACR | Idempotency key unused and customer active | `SUBMITTED` | ACR receives the instruction |
| `SUBMITTED` | Accept | ACR returns an invoice identifier | `ACCEPTED` | Invoice reference stored; revenue schedule built |
| `SUBMITTED` | Reject | ACR returns a business rejection | `REJECTED` | Reason stored; schedule line returns to ready |
| `DRAFT` or `SUBMITTED` | Cancel | Run reversed or instruction withdrawn before acceptance | `CANCELLED` | No receivable created |

#### 2.4.5 SUB-SM-005 — Revenue schedule

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Build | Invoice accepted and service period known | `DRAFT` | Lines computed and residual assigned |
| `DRAFT` | Approve | Sum equals invoice net and period is open | `APPROVED` | Schedule locked for handoff |
| `APPROVED` | Hand off | GNL accepts the schedule | `HANDED_OFF` | GNL reference stored |
| `HANDED_OFF` | Complete | All lines recognized | `COMPLETED` | Terminal state |
| `APPROVED` or `HANDED_OFF` | Supersede | Correction approved | `SUPERSEDED` | New version cites the prior schedule |

#### 2.4.6 SUB-SM-006 — Dunning case

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open | Invoice accepted, past due, and unpaid | `OPEN` | Case created with grace and suspension dates |
| `OPEN` | Hand off | Credit Controller approves referral | `HANDED_OFF` | ACR receives the case; dunning event published |
| `HANDED_OFF` | Resolve | Payment applied or write-off recorded | `RESOLVED` | Subscription restored or closure assessed |
| `OPEN` or `HANDED_OFF` | Close | Invoice settled or subscription cancelled | `CLOSED` | Terminal state; evidence retained |

#### 2.4.7 SUB-SM-007 — Usage period, usage record, and rating

| From | Event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Open period | Subscription active and period within term | `OPEN` | Usage accepted |
| `OPEN` | Validate record | Meter known, quantity non-negative, reference unique | `VALIDATED` | Record eligible for rating |
| `VALIDATED` | Rate | Plan version and allowance resolved | `RATED` | Rated usage created |
| `OPEN` | Close period | Cut-off date reached | `CLOSED` | Late usage routed to the next period |
| `CLOSED` | Lock period | Rating final and billing instruction created | `LOCKED` | No further usage accepted |
| `VALIDATED` or `RATED` | Correct | Approved correction | `CORRECTED` | Original retained; adjustment record created |

### 2.5 Key Invariants

| ID | Invariant |
|---|---|
| SUB-INV-001 | Every tenant-scoped entity has an immutable `tenant_id` as the leading key component. |
| SUB-INV-002 | Every money, quantity, rate, percentage, and duration value is an exact decimal represented as PostgreSQL `NUMERIC` and equivalent to Java `BigDecimal`. |
| SUB-INV-003 | A subscription cites exactly one published plan version and one price list entry at a time. |
| SUB-INV-004 | The currency of a subscription, its price list, its instructions, and its revenue schedule is identical. |
| SUB-INV-005 | Every ACTIVE subscription has a contiguous billing schedule covering its paid term from activation to its end date, with no gaps or overlaps. |
| SUB-INV-006 | A BILLED schedule line's service period and amount are immutable; corrections are made through credit note instructions. |
| SUB-INV-007 | At most one invoice instruction exists for a schedule line and version. |
| SUB-INV-008 | For every accepted instruction: `gross_amount = net_amount + tax_amount` and `net_amount = SUM(lines.net_amount)`. |
| SUB-INV-009 | For every revenue schedule: `SUM(lines.amount) = invoice.net_amount`, and the final line absorbs the residual. |
| SUB-INV-010 | A credit note instruction never exceeds the referenced invoice gross amount less prior credits. |
| SUB-INV-011 | A usage record is rated at most once per meter and usage period; a re-rating supersedes the prior result. |
| SUB-INV-012 | A suspended subscription has no invoice instructions for periods that begin after the suspension date. |
| SUB-INV-013 | Every lifecycle or financial change records the actor, reason, effective date, prior state, and new state. |
| SUB-INV-014 | SUB posts no journal entries; ACR posts invoices and credit notes, and GNL posts revenue recognition. |

---

## 3. Functional Requirements

The requirements are grouped by business capability. Every requirement has a priority, actors, a
normative statement, preconditions, a trigger, an outcome, the rules it enforces, and testable
acceptance criteria. Monetary examples use the currency minor units stated in the example.

### 3.1 Plans, Price Lists, and Entitlements

#### SUB-FR-001 — Create a plan

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall record a recurring plan with a unique plan code, a name, a default
  billing cycle, a pricing model, an optional plan family, an effective date, and an entitlement set,
  and shall hold it in `DRAFT` until a version is published.
- **Preconditions:** The billing cycle is `ACTIVE`; the plan code is not already used in the tenant.
- **Trigger:** A new recurring offer is approved for sale.
- **Outcome:** A `Plan` exists in `DRAFT`; no subscription can cite it and no billing can occur.
- **Rules:** SUB-BR-001, SUB-BR-005
- **Acceptance criteria:**
  1. Given an unused plan code and an active monthly cycle, when a plan is created, then a `DRAFT`
     plan exists with the cycle and pricing model recorded and no published version.
  2. Given an existing plan code in the same tenant, when creation is attempted, then the module
     rejects it with SUB-E-001 and preserves the existing plan.
  3. Given an inactive billing cycle, when creation is attempted, then the module rejects it with
     SUB-E-005.

#### SUB-FR-002 — Publish a plan version

- **Priority:** Must
- **Actors:** Subscription Manager, Financial Controller
- **Statement:** The module shall publish an immutable plan version with a price list, a unit price,
  a pricing model, optional contiguous price tiers, a revenue treatment, an effective date, and a
  content hash, and shall supersede the prior published version from that date.
- **Preconditions:** The plan is `DRAFT` or `ACTIVE`; a price list entry exists for the version; tiers
  are contiguous and ascending.
- **Trigger:** A new price or plan definition is approved.
- **Outcome:** The version is `PUBLISHED`; the prior version becomes `SUPERSEDED`; subscriptions cite
  the version effective on their billing date.
- **Rules:** SUB-BR-002, SUB-BR-003
- **Acceptance criteria:**
  1. Given a valid price entry of USD 500.00 and a monthly cycle, when the version is published, then
     the version is `PUBLISHED`, the prior version is `SUPERSEDED`, and the content hash is stored.
  2. Given a published version, when its price is edited, then the module rejects the edit with
     SUB-E-002 and requires a new version.
  3. Given tiers 0–1,000 at USD 0.0200 and 900–5,000 at USD 0.0100, when publication is attempted,
     then the module rejects the overlap with SUB-E-002.

#### SUB-FR-003 — Maintain a price list

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall maintain currency-specific price lists with a unique code and
  effective-dated entries for plan versions and billable items, reject overlapping entries for the same
  object and date range, and reject an entry whose currency differs from the price list currency.
- **Preconditions:** The price list is `DRAFT` or `ACTIVE`; the referenced plan version or item exists.
- **Trigger:** A price is added, changed, or ended.
- **Outcome:** A `PriceList` with effective-dated `PriceListEntry` records; published versions keep
  their historical price.
- **Rules:** SUB-BR-003, SUB-BR-004, SUB-BR-050
- **Acceptance criteria:**
  1. Given a USD price list effective 2026-01-01, when a USD 500.00 entry effective 2026-01-01 is
     added for a plan version, then the entry is stored and resolvable on 2026-01-01.
  2. Given an entry effective 2026-01-01 to 2026-06-30, when a second entry for the same version
     effective 2026-03-01 is added, then the module rejects it with SUB-E-003.
  3. Given a price list in USD, when a EUR entry is added, then the module rejects it with SUB-E-029.

#### SUB-FR-004 — Resolve the price for a subscription

- **Priority:** Must
- **Actors:** Billing Specialist, Subscription Manager
- **Statement:** The module shall resolve the subscription price from the price list entry effective on
  the subscription start date, and shall record the resolved price and currency as an immutable
  snapshot on the subscription.
- **Preconditions:** The plan version is `PUBLISHED`; a price list entry exists for the date.
- **Trigger:** Subscription creation, activation, or renewal.
- **Outcome:** The subscription has a unit price snapshot, a currency, and a price-list reference; the
  resolution basis is recorded.
- **Rules:** SUB-BR-003, SUB-BR-004, SUB-BR-046
- **Acceptance criteria:**
  1. Given an entry of USD 500.00 effective 2026-01-01 and a subscription starting 2026-02-01, when the
     price is resolved, then the snapshot is USD 500.00 and the currency is USD.
  2. Given no effective entry on the start date, when resolution is attempted, then the module rejects
     it with SUB-E-003.
  3. Given a resolved price, when the source price list changes later, then the subscription snapshot
     remains unchanged.

#### SUB-FR-005 — Define plan entitlements

- **Priority:** Should
- **Actors:** Subscription Manager
- **Statement:** The module shall record entitlement limits per plan version, with a feature code, an
  optional limit quantity, a unit of measure, and an enforcement mode of `ADVISORY` or `HARD`.
- **Preconditions:** The plan version is in `DRAFT`; feature codes are unique within the plan.
- **Trigger:** A plan's included features or limits are defined or revised.
- **Outcome:** The plan version carries an entitlement set used at activation and quantity change.
- **Rules:** SUB-BR-002, SUB-BR-025
- **Acceptance criteria:**
  1. Given a `HARD` limit of 25 seats, when a subscription for 30 seats is activated, then the module
     rejects it with SUB-E-014.
  2. Given an `ADVISORY` limit of 25 seats, when a subscription for 30 seats is activated, then the
     module activates it and records an advisory breach.
  3. Given two entitlements with the same feature code, when the version is saved, then the module
     rejects it with SUB-E-002.

### 3.2 Billing Cycles and Schedules

#### SUB-FR-006 — Define a billing cycle

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall define a billing cycle with an interval of one to twelve months, a
  timing of `ADVANCE` or `ARREARS`, an anchor day of one to thirty-one, and a cut-off offset in days.
- **Preconditions:** The cycle code is unique in the tenant; the interval and anchor are within range.
- **Trigger:** A billing frequency is introduced or revised.
- **Outcome:** An `ACTIVE` billing cycle selectable by plans and subscriptions.
- **Rules:** SUB-BR-006, SUB-BR-007
- **Acceptance criteria:**
  1. Given an interval of 3 months, `ADVANCE` timing, and anchor day 1, when the cycle is saved, then
     it is `ACTIVE` and selectable by a quarterly plan.
  2. Given an interval of 13 months, when the cycle is saved, then the module rejects it with SUB-E-005.
  3. Given anchor day 31 and a February 2027 period, when the anchor is resolved, then the clamped anchor
     date is 2027-02-28 and the clamp is recorded.

#### SUB-FR-007 — Generate a billing schedule

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall generate a billing schedule that divides the subscription paid term
  into contiguous service periods aligned to the billing cycle and anchor, with a planned billing date
  per period, and shall reject a schedule that has a gap, an overlap, or a period outside the paid term.
- **Preconditions:** The subscription is `ACTIVE`; the paid term and cycle are set.
- **Trigger:** Activation, renewal, reactivation, or an approved schedule regeneration.
- **Outcome:** `ScheduleLine` records in `PLANNED` status covering the term in order.
- **Rules:** SUB-BR-007, SUB-BR-008, SUB-BR-009
- **Interfaces:** EXT-SUB-MDM-01
- **Acceptance criteria:**
  1. Given a 14-month term starting 2026-01-01 on a quarterly cycle, when the schedule is generated,
     then five lines exist with periods of 3, 3, 3, 3, and 2 months and the last line ends 2027-02-28.
  2. Given a monthly cycle and a start date of 2026-01-31, when the schedule is generated, then each
     following period ends on the last day of its month and no gap or overlap exists.
  3. Given a proposed schedule with two overlapping periods, when it is accepted, then the module
     rejects it with SUB-E-006.

#### SUB-FR-008 — Handle short and odd periods

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall prorate a first or last service period that is shorter than the
  billing cycle using the configured day-count basis, and shall record the factor, the days used, and
  the prorated amount on the schedule line.
- **Preconditions:** The subscription start or end falls inside a cycle.
- **Trigger:** Schedule generation or termination.
- **Outcome:** A short `ScheduleLine` with a prorated `planned_amount` and a recorded factor.
- **Rules:** SUB-BR-009, SUB-BR-026
- **Interfaces:** EXT-SUB-MDM-01
- **Acceptance criteria:**
  1. Given a monthly plan at USD 310.00, a period of 2026-01-01 to 2026-01-31, and a start date of
     2026-01-16, when the schedule is generated, then the first line covers 16 days at USD 160.00.
  2. Given a factor of 16/31, when the amount is calculated, then the factor is stored as 0.516129032258
     and the amount is rounded half-up to USD 160.00.
  3. Given a start date equal to the period start, when the schedule is generated, then the full amount
     is billed and the factor is 1.

#### SUB-FR-009 — Maintain the billing schedule after a change

- **Priority:** Must
- **Actors:** Billing Specialist, Subscription Manager
- **Statement:** The module shall regenerate only `PLANNED` and `READY` schedule lines after an
  approved lifecycle, plan, quantity, or term change, shall preserve every `BILLED` line unchanged, and
  shall link each replaced line to its successor.
- **Preconditions:** The change is `APPROVED`; the schedule version is not locked by a running billing
  run.
- **Trigger:** An applied change with a future effective date.
- **Outcome:** Future lines are `SUPERSEDED` or replaced; billed history is unchanged; the new schedule
  version is recorded.
- **Rules:** SUB-BR-010, SUB-BR-045
- **Acceptance criteria:**
  1. Given three future `READY` lines and two `BILLED` lines, when a quantity change is applied, then
     only the three future lines are replaced and both billed lines remain unchanged.
  2. Given a change that would alter a `BILLED` line, when it is applied, then the module rejects it
     with SUB-E-031.
  3. Given a running billing run on the same subscription, when regeneration is attempted, then the
     module rejects it with SUB-E-019.

### 3.3 Subscriptions and Contract Terms

#### SUB-FR-010 — Create a subscription

- **Priority:** Must
- **Actors:** Sales Representative, Subscription Manager
- **Statement:** The module shall create a subscription with a customer, a published plan version, a
  quantity, a start date, a billing cycle, a currency, and a billing contact snapshot, and shall hold
  it in `DRAFT` until activation.
- **Preconditions:** The customer is `ACTIVE` in the MDM view; the plan version is `PUBLISHED`; a price
  is resolvable; the start date is not in a closed billing period.
- **Trigger:** A customer accepts a recurring offer.
- **Outcome:** A `DRAFT` subscription with a document number, a price snapshot, and a contract term
  draft.
- **Rules:** SUB-BR-011, SUB-BR-012, SUB-BR-046
- **Interfaces:** EXT-SUB-MDM-01
- **Acceptance criteria:**
  1. Given an active customer and a published plan at USD 500.00 per month, when a subscription starts
     2026-01-01, then a `DRAFT` subscription exists with a USD 500.00 snapshot.
  2. Given an inactive customer, when creation is attempted, then the module rejects it with SUB-E-028.
  3. Given an end date earlier than the start date, when creation is attempted, then the module rejects
     it with SUB-E-007.

#### SUB-FR-011 — Record contract terms

- **Priority:** Must
- **Actors:** Contract Administrator, Subscription Manager
- **Statement:** The module shall record the contract term number, term start and end, plan version,
  quantity, unit price, optional discount, renewal option, notice days, and signed document reference,
  and shall keep one `ACTIVE` term per subscription at a time.
- **Preconditions:** The subscription exists; the term dates are valid; the notice period is
  non-negative.
- **Trigger:** Contract signature or renewal.
- **Outcome:** A `ContractTerm` record; the subscription's current term number and renewal behaviour
  reflect it.
- **Rules:** SUB-BR-015, SUB-BR-016
- **Interfaces:** EXT-SUB-DOC-01
- **Acceptance criteria:**
  1. Given a 12-month term with `AUTO` renewal and 30 notice days, when the term is recorded, then it
     is `ACTIVE` and the subscription auto-renews unless cancelled before the notice date.
  2. Given a second term for the same subscription with the same term number, when it is recorded, then
     the module rejects it with SUB-E-007.
  3. Given a discount of USD 1,200.00 on a term gross value of USD 6,000.00, when the term is saved,
     then the discount is accepted and the net recurring value is USD 4,800.00.

#### SUB-FR-012 — Set the subscription start and end

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall require an end date later than the start date, shall permit an
  open-ended subscription only when the plan and contract term allow evergreen renewal, and shall
  derive the term from the contract term when a term end is recorded.
- **Preconditions:** The subscription is `DRAFT`; the plan's renewal policy is known.
- **Trigger:** Subscription creation or a contract amendment.
- **Outcome:** The subscription carries a start date and either an end date or an evergreen flag.
- **Rules:** SUB-BR-012, SUB-BR-016
- **Acceptance criteria:**
  1. Given a start date of 2026-01-01 and an end date of 2026-12-31, when the subscription is saved,
     then it is valid and the term is 365 days.
  2. Given an end date equal to the start date, when the subscription is saved, then the module rejects
     it with SUB-E-007.
  3. Given an open-ended subscription on a plan that does not allow evergreen renewal, when it is
     saved, then the module rejects it with SUB-E-007.

#### SUB-FR-013 — Manage a trial period

- **Priority:** Should
- **Actors:** Subscription Manager, Sales Representative
- **Statement:** The module shall start a trial of a configured duration, raise no recurring invoice
  instruction during the trial, convert the trial to `ACTIVE` on the conversion date, and expire an
  unconverted trial without billing.
- **Preconditions:** The plan allows a trial; the customer and plan combination has not already used a
  trial; the trial end is within the subscription term.
- **Trigger:** Trial start, conversion, or expiry.
- **Outcome:** A `TRIAL` subscription with trial dates; after conversion the first billing period starts
  on the conversion date; after expiry the subscription is `CANCELLED`.
- **Rules:** SUB-BR-013, SUB-BR-019
- **Acceptance criteria:**
  1. Given a 14-day trial starting 2026-01-01, when the trial starts, then no invoice instruction is
     created before 2026-01-15.
  2. Given a conversion on 2026-01-12, when the subscription is activated, then the first service
     period starts 2026-01-12 and is prorated to the cycle end.
  3. Given a second trial for the same customer and plan, when it is requested, then the module rejects
     it with SUB-E-009.

#### SUB-FR-014 — Activate a subscription

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall activate a subscription only when the customer is active, the plan
  version is published, the price and currency are resolved, the billing contact is present, and the
  tax category is known, and shall generate the billing schedule and publish the activation event.
- **Preconditions:** The subscription is `DRAFT` or `TRIAL`; all activation prerequisites hold.
- **Trigger:** Service start is confirmed.
- **Outcome:** The subscription is `ACTIVE` with an activation date, a schedule starting on the
  activation date, and a published `evt.sub.subscription.activated`.
- **Rules:** SUB-BR-014, SUB-BR-018
- **Interfaces:** EXT-SUB-MDM-01, EXT-SUB-VAT-01
- **Acceptance criteria:**
  1. Given all prerequisites, when activation occurs on 2026-01-01, then the schedule starts
     2026-01-01 and one activation event is published.
  2. Given a missing tax category, when activation is attempted, then the module rejects it with
     SUB-E-008.
  3. Given an activation replay with the same key, when it is received again, then no second schedule
     or event is created.

#### SUB-FR-015 — Link the initial order and contract document

- **Priority:** Should
- **Actors:** Sales Representative, Contract Administrator
- **Statement:** The module shall record the SAL sales order reference and the DOC contract document
  reference on the subscription, shall verify that the referenced order and document belong to the
  same customer, and shall require a document reference when the configured contract threshold is met.
- **Preconditions:** The order or document reference is available; the customer matches.
- **Trigger:** Subscription creation from an order or contract signature.
- **Outcome:** The subscription stores the references and the document hash; missing references are
  visible as exceptions.
- **Rules:** SUB-BR-016, SUB-BR-046
- **Interfaces:** EXT-SUB-SAL-01, EXT-SUB-DOC-01
- **Acceptance criteria:**
  1. Given a confirmed order for the same customer, when the subscription is created, then the order
     reference is stored and shown in the subscription evidence.
  2. Given a document reference for a different customer, when it is linked, then the module rejects
     it with SUB-E-028.
  3. Given a contract term longer than the configured document threshold and no document reference,
     when activation is attempted, then the module rejects it with SUB-E-008.

### 3.4 Lifecycle Changes

#### SUB-FR-016 — Suspend a subscription

- **Priority:** Must
- **Actors:** Subscription Manager, Credit Controller
- **Statement:** The module shall suspend an active subscription from an approved effective date,
  record the reason, skip every schedule line whose service period begins on or after that date, and
  create no invoice instruction for a skipped period.
- **Preconditions:** The subscription is `ACTIVE` or `PENDING_CANCELLATION`; the reason is recorded;
  any required approval is present.
- **Trigger:** A customer request or an approved non-payment decision.
- **Outcome:** The subscription is `SUSPENDED`; future lines are `SKIPPED`; billing stops from the
  effective date; the suspension is audited.
- **Rules:** SUB-BR-017, SUB-BR-045
- **Acceptance criteria:**
  1. Given a monthly subscription billed through 2026-03-31 and a suspension effective 2026-04-01,
     when the suspension is applied, then the 2026-04 line is `SKIPPED` and no instruction is created.
  2. Given a suspension effective 2026-04-16 in the middle of a billed period, when it is applied, then
     the 2026-04-01 to 2026-04-30 line remains `BILLED` and the 2026-05 line is skipped.
  3. Given a suspension without a reason, when it is submitted, then the module rejects it with
     SUB-E-010.

#### SUB-FR-017 — Reactivate a subscription

- **Priority:** Must
- **Actors:** Subscription Manager, Credit Controller
- **Statement:** The module shall reactivate a suspended subscription only when the blocking condition
  is cleared or an approved override exists, shall regenerate the schedule from the reactivation date,
  and shall add any configured reactivation fee as a one-time instruction line.
- **Preconditions:** The subscription is `SUSPENDED`; the blocking condition is cleared or overridden
  with approval; the customer is active.
- **Trigger:** Payment received, dispute resolved, or a manager override.
- **Outcome:** The subscription is `ACTIVE`; a prorated first period starts on the reactivation date; a
  reactivation fee instruction is created when configured.
- **Rules:** SUB-BR-018, SUB-BR-026
- **Acceptance criteria:**
  1. Given a suspension effective 2026-04-01 and reactivation on 2026-05-01, when the subscription is
     reactivated, then the new schedule starts 2026-05-01 and no April instruction exists.
  2. Given an unpaid balance and no override, when reactivation is attempted, then the module rejects it
     with SUB-E-010.
  3. Given a configured reactivation fee of USD 25.00, when reactivation occurs, then one instruction
     line for USD 25.00 is created and the fee is not repeated for the same reactivation.

#### SUB-FR-018 — Request cancellation at period end

- **Priority:** Must
- **Actors:** Subscription Manager, Customer
- **Statement:** The module shall record a cancellation request with an effective date at the end of
  the current paid period, verify the contractual notice period, stop renewal, and cancel the
  subscription on that date.
- **Preconditions:** The subscription is `ACTIVE`; the notice period is known; the cancellation date is
  not earlier than the current period end.
- **Trigger:** Customer cancellation request or non-renewal notice.
- **Outcome:** The subscription is `PENDING_CANCELLATION` until the date, then `CANCELLED`; no
  instruction is created for a period after the cancellation date.
- **Rules:** SUB-BR-019, SUB-BR-020
- **Acceptance criteria:**
  1. Given a 30-day notice period, a request on 2026-03-01, and a current period ending 2026-03-31,
     when cancellation is requested, then it is accepted and the cancellation date is 2026-03-31.
  2. Given a 30-day notice period and a request on 2026-03-15 for 2026-03-31, when it is submitted,
     then the module rejects it with SUB-E-011 and records the shortfall of 14 days.
  3. Given a pending cancellation revoked on 2026-03-20, when revocation is approved, then the
     subscription returns to `ACTIVE` and renewal continues.

#### SUB-FR-019 — Cancel immediately with a credit note

- **Priority:** Must
- **Actors:** Subscription Manager, Financial Controller
- **Statement:** The module shall cancel a subscription immediately only with approval, shall stop
  billing at the cancellation date, and shall issue a credit note instruction for the unused service
  and its tax when the customer has been billed in advance.
- **Preconditions:** The subscription is `ACTIVE`; immediate cancellation is approved; the related
  invoice is accepted.
- **Trigger:** Approved immediate termination or customer termination for cause.
- **Outcome:** The subscription is `CANCELLED`; a `CreditNoteInstruction` covers the unused net service
  and tax; future lines are `SKIPPED` or `SUPERSEDED`.
- **Rules:** SUB-BR-020, SUB-BR-025, SUB-BR-037
- **Interfaces:** EXT-SUB-ACR-02, EXT-SUB-VAT-01
- **Acceptance criteria:**
  1. Given an annual invoice of USD 1,200.00 net covering 2026, cancellation on 2026-05-01, and 245
     unused days, when the credit is calculated, then net is USD 805.48 and tax at 5% is USD 40.27,
     for a gross credit of USD 845.75.
  2. Given a credit that exceeds the invoice net plus tax less prior credits, when it is submitted,
     then the module rejects it with SUB-E-023.
  3. Given an accepted credit note, when the next billing run executes, then no new instruction is
     created for the cancelled subscription.

#### SUB-FR-020 — Renew a subscription

- **Priority:** Must
- **Actors:** Subscription Manager, Sales Representative
- **Statement:** The module shall renew a subscription at the end of its term when the renewal option
  is `AUTO` and no cancellation is pending, shall create a new contract term with the configured price
  uplift, and shall generate a new billing schedule.
- **Preconditions:** The term end is reached or the renewal window is open; the subscription is
  `ACTIVE`; the customer is active.
- **Trigger:** Automatic renewal date or an approved manual renewal.
- **Outcome:** A new `ContractTerm` and schedule; the prior term is `COMPLETED`; a
  `evt.sub.subscription.renewed` event is published.
- **Rules:** SUB-BR-021, SUB-BR-022, SUB-CALC-007
- **Acceptance criteria:**
  1. Given a term price of USD 500.00 and a 5% uplift, when the subscription renews for 12 months from
     2027-01-01, then the new term price is USD 525.00 and the new schedule starts 2027-01-01.
  2. Given a pending cancellation before the renewal window, when the renewal date is reached, then
     the subscription is `CANCELLED` and no new term is created.
  3. Given a manual renewal option and no renewal approval, when the term end is reached, then the
     subscription expires and no renewal instruction is created.

#### SUB-FR-021 — Upgrade or downgrade a plan

- **Priority:** Must
- **Actors:** Subscription Manager, Financial Controller
- **Statement:** The module shall apply a plan change on the approved effective date, shall prorate the
  difference between the old and new plan for the remainder of the current period when the change is
  immediate, and shall charge or credit the net difference through the next invoice or a credit note.
- **Preconditions:** The subscription is `ACTIVE`; the target plan version is published and available
  in the same currency; the change is permitted by the contract.
- **Trigger:** An approved upgrade or downgrade request.
- **Outcome:** A `SubscriptionChange` in `APPLIED`; a prorated charge or credit; future schedule lines
  use the new plan version.
- **Rules:** SUB-BR-023, SUB-BR-025, SUB-CALC-002
- **Acceptance criteria:**
  1. Given an old price of USD 310.00, a new price of USD 620.00, and 16 of 31 days remaining, when the
     upgrade is applied, then the net charge is USD 160.00.
  2. Given the same change in reverse, when the downgrade is applied, then the net credit is USD 160.00
     and it is applied to the next instruction or a credit note.
  3. Given a change effective at the next period start, when it is applied, then no proration is
     calculated and the new price applies from that period.

#### SUB-FR-022 — Change quantity

- **Priority:** Must
- **Actors:** Subscription Manager
- **Statement:** The module shall change the subscribed quantity from an approved effective date,
  prorate the price difference for the remainder of the current period, enforce plan minimum and
  maximum quantities, and record the change on the subscription.
- **Preconditions:** The subscription is `ACTIVE`; the new quantity is within the plan and entitlement
  limits; the change is approved where required.
- **Trigger:** A seat, unit, or volume change request.
- **Outcome:** A `SubscriptionChange` in `APPLIED`; a prorated charge or credit; the subscription
  quantity reflects the change.
- **Rules:** SUB-BR-024, SUB-BR-025, SUB-CALC-001
- **Acceptance criteria:**
  1. Given an increase from 10 to 15 seats at USD 30.00 per seat with 16 of 31 days remaining, when the
     change is applied, then the charge is USD 77.42.
  2. Given a decrease from 15 to 10 seats under the same terms, when the change is applied, then the
     credit is USD 77.42.
  3. Given a new quantity above a `HARD` entitlement limit of 25 seats, when the change is submitted,
     then the module rejects it with SUB-E-014.

### 3.5 Usage and Metering

#### SUB-FR-023 — Capture usage

- **Priority:** Must
- **Actors:** Subscription Manager, Billing Specialist, external meter
- **Statement:** The module shall record a usage quantity for a subscription and meter with a unit of
  measure, a usage timestamp, an external reference, and a source of `METER`, `IMPORT`, or `MANUAL`,
  and shall reject a record outside an open usage period or with a duplicate reference.
- **Preconditions:** The subscription is `ACTIVE`; the usage period is `OPEN`; the meter is
  defined for the plan.
- **Trigger:** A meter reading, a usage file import, or a manual entry.
- **Outcome:** A `UsageRecord` in `RECEIVED` or `VALIDATED`; the reference is registered for duplicate
  protection.
- **Rules:** SUB-BR-027, SUB-BR-028
- **Acceptance criteria:**
  1. Given an open January usage period and a reading of 500 units, when usage is captured, then the
     record is `VALIDATED` and available for rating.
  2. Given an existing reference `METER-0001`, when the same reference is captured again, then the
     module rejects it with SUB-E-016 and keeps one record.
  3. Given a reading dated 2026-02-10 for a January period, when it is captured, then the module
     rejects it with SUB-E-015 and routes the date to the next period review.

#### SUB-FR-024 — Correct usage

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall correct a usage record by adding a linked adjustment record that
  states the corrected quantity and reason, shall retain the original record unchanged, and shall
  re-rate the affected period.
- **Preconditions:** The original record exists; the correction is approved; the period is not `LOCKED`.
- **Trigger:** A meter error, a dispute, or an audit finding.
- **Outcome:** A `CORRECTED` record linked to the original; a new rating version if the period was
  already rated.
- **Rules:** SUB-BR-029, SUB-BR-045
- **Acceptance criteria:**
  1. Given a record of 500 units, when it is corrected to 450, then an adjustment of −50 units is
     created, the original remains 500, and the net is 450.
  2. Given a `LOCKED` period, when a correction is attempted, then the module rejects it with SUB-E-017.
  3. Given a rated period, when the correction is approved, then rating version 2 is created and
     version 1 is `SUPERSEDED`.

#### SUB-FR-025 — Rate usage

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall rate usage for an open or closed usage period at the plan version
  effective in that period, applying the configured rating method and tiers, and shall produce one
  final rated amount per meter and period.
- **Preconditions:** The usage period is `CLOSED`; all included usage records are `VALIDATED` or
  `CORRECTED`; the plan version has a tier table.
- **Trigger:** Usage-period close or a re-rating request.
- **Outcome:** A `RatedUsage` in `FINAL` with measured, included, billable, and rated amounts.
- **Rules:** SUB-BR-030, SUB-BR-031, SUB-CALC-003
- **Acceptance criteria:**
  1. Given 6,200 units, a 1,000-unit allowance, and tiers of USD 0.0200 for the next 4,000 units and
     USD 0.0100 thereafter, when rating runs, then 5,200 billable units rate to USD 92.00.
  2. Given a period with no usage, when rating runs, then a zero-value `FINAL` rating is created and no
     invoice instruction line is added.
  3. Given a plan version change during the period, when rating runs, then the version effective at the
     period start is used and the basis is recorded.

#### SUB-FR-026 — Apply included allowance and overage

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall apply each meter's included allowance once per usage period, shall
  rate only the quantity above the allowance, and shall never produce a negative billable quantity.
- **Preconditions:** The plan version defines the allowance and the overage tiers for the meter.
- **Trigger:** Usage rating.
- **Outcome:** `included_quantity`, `billable_quantity`, and the overage amount on the rating.
- **Rules:** SUB-BR-031, SUB-CALC-003
- **Acceptance criteria:**
  1. Given 800 units against a 1,000-unit allowance, when rated, then billable quantity is 0 and the
     amount is USD 0.00.
  2. Given 1,200 units against a 1,000-unit allowance at USD 0.0200, when rated, then the billable
     quantity is 200 and the amount is USD 4.00.
  3. Given two meters each with a 1,000-unit allowance, when 1,500 units are recorded on each, then
     each meter has 500 billable units and neither allowance is netted against the other.

#### SUB-FR-027 — Close a usage period

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall close a usage period at its cut-off date, route later usage to the
  next open period, lock the period after its final rating is billed, and reject new or corrected usage
  in a locked period.
- **Preconditions:** The usage period is `OPEN`; the cut-off date has been reached or is approved.
- **Trigger:** Billing cut-off or an approved early close.
- **Outcome:** The period is `CLOSED`, then `LOCKED`; late usage cites the next period; the close is
  audited.
- **Rules:** SUB-BR-032, SUB-BR-045
- **Acceptance criteria:**
  1. Given a cut-off of 2026-02-05, when a reading dated 2026-02-06 arrives, then it is assigned to the
     March usage period and the February rating is unchanged.
  2. Given a period with a final rating and a billed instruction, when the period is locked, then new
     usage is rejected with SUB-E-017.
  3. Given an early close request without approval, when it is submitted, then the module rejects it
     with SUB-E-017.

### 3.6 Recurring Billing and Invoicing

#### SUB-FR-028 — Run recurring billing

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall run recurring billing for a billing date, select `READY` schedule
  lines due on or before that date, group the lines of each subscription and service period according to
  the configured grouping, create invoice instructions, and complete the run with reconciled control
  totals.
- **Preconditions:** The billing date is not in a closed billing period; no other run for the same
  tenant and date is `RUNNING`; ready lines have valid tax responses.
- **Trigger:** Scheduled billing date or an authorized manual run.
- **Outcome:** A `BillingRun` in `COMPLETED` with line and instruction counts and net and tax totals.
- **Rules:** SUB-BR-033, SUB-BR-034, SUB-BR-039
- **Acceptance criteria:**
  1. Given three ready lines for one subscription and one service period with net amounts of
     USD 500.00, USD 300.00, and USD 200.00, when a one-instruction-per-subscription run executes,
     then one instruction for USD 1,000.00 net is created and the run total is USD 1,000.00.
  2. Given a run already `COMPLETED` for the same tenant and date, when a second run is requested, then
     the module rejects it with SUB-E-019.
  3. Given one line whose tax response is missing, when the run executes, then that line is excluded,
     the run completes with an exception, and no instruction is created for the line.

#### SUB-FR-029 — Generate an invoice instruction

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall generate an invoice instruction with customer, currency, service
  period, one or more instruction lines, net, tax, gross, a due date taken from the customer payment term
  when available or otherwise from the configured invoice due days, revenue and deferred revenue account
  purposes, a VAT response reference, and a stable idempotency key.
- **Preconditions:** The schedule line is `READY`; the customer is billable; a VAT determination exists;
  the instruction totals reconcile.
- **Trigger:** Billing run selection or an approved manual instruction.
- **Outcome:** An `InvoiceInstruction` in `DRAFT` or `SUBMITTED`; the schedule line becomes `BILLED`.
- **Rules:** SUB-BR-034, SUB-BR-035, SUB-CALC-004
- **Interfaces:** EXT-SUB-VAT-01, EXT-SUB-ACR-01
- **Acceptance criteria:**
  1. Given lines of USD 500.00 and USD 300.00 and a 5% VAT determination, when the instruction is
     generated, then net is USD 800.00, tax is USD 40.00, gross is USD 840.00, and the due date is 30
     days after the invoice date.
  2. Given a tax amount that differs from the validated rate by USD 0.02, when the instruction is
     generated, then the module rejects it with SUB-E-021.
  3. Given a line with no revenue account purpose, when generation is attempted, then the module
     rejects it with SUB-E-021.

#### SUB-FR-030 — Guarantee invoice generation idempotency

- **Priority:** Must
- **Actors:** Billing Specialist, Internal Auditor
- **Statement:** The module shall derive the invoice instruction idempotency key from the tenant, the
  subscription, the ordered schedule line identifiers, and their schedule versions, shall return the
  existing instruction on a replay, and shall reject a key reuse with a different payload.
- **Preconditions:** The schedule line and version are known; the instruction key has been generated.
- **Trigger:** Billing run retry, manual resubmission, or duplicate message.
- **Outcome:** At most one invoice instruction and one ACR invoice per schedule line and version.
- **Rules:** SUB-BR-034, SUB-BR-042
- **Acceptance criteria:**
  1. Given a submitted instruction for line L and version 3, when the same key is submitted again,
     then the original instruction is returned and no second ACR invoice is requested.
  2. Given a retry after a timeout with the same payload, when the retry arrives, then the module
     returns the original instruction with the same ACR reference.
  3. Given the same key with a different net amount, when it is submitted, then the module rejects it
     with SUB-E-020.

#### SUB-FR-031 — Handle an invoice instruction rejection

- **Priority:** Must
- **Actors:** Billing Specialist
- **Statement:** The module shall record the ACR rejection reason on the instruction, return the
  schedule line to `READY`, open a billing exception with an owner, and stop after the configured retry
  limit until a manager resolves the cause.
- **Preconditions:** The instruction is `SUBMITTED`; ACR returned a business rejection.
- **Trigger:** ACR rejection response.
- **Outcome:** The instruction is `REJECTED`; no receivable and no revenue schedule exist; the exception
  is visible on the billing run and the subscription.
- **Rules:** SUB-BR-036, SUB-BR-033
- **Interfaces:** EXT-SUB-ACR-01
- **Acceptance criteria:**
  1. Given a rejection for a blocked customer, when the response is recorded, then the instruction is
     `REJECTED` with SUB-E-022 and the schedule line is `READY`.
  2. Given three failed attempts on the same line, when the retry limit is reached, then the line
     becomes `FAILED` and requires manager approval before another attempt.
  3. Given a corrected instruction after the cause is resolved, when it is submitted, then it uses a
     new version and the prior rejected instruction remains as evidence.

#### SUB-FR-032 — Issue a credit note instruction

- **Priority:** Must
- **Actors:** Billing Specialist, Financial Controller
- **Statement:** The module shall create a credit note instruction for an accepted invoice with a
  reason, net credit, tax credit, gross credit, and a VAT response reference, and shall reject a credit
  that exceeds the invoice gross amount less prior credits.
- **Preconditions:** The referenced invoice instruction is `ACCEPTED`; the reason is one of
  `CANCELLATION`, `DOWNGRADE`, `BILLING_ERROR`, or `GOODWILL`; approval is present where required.
- **Trigger:** Cancellation, downgrade, billing correction, or approved goodwill.
- **Outcome:** A `CreditNoteInstruction` in `SUBMITTED` or `ACCEPTED`; ACR issues the credit note.
- **Rules:** SUB-BR-037, SUB-BR-020, SUB-CALC-006
- **Interfaces:** EXT-SUB-ACR-02, EXT-SUB-VAT-01
- **Acceptance criteria:**
  1. Given an invoice of USD 1,200.00 net with USD 60.00 tax, when a cancellation credit of USD 805.48
     net is issued, then tax is USD 40.27 and the gross credit is USD 845.75.
  2. Given a second credit for the same invoice that would exceed the remaining gross, when it is
     submitted, then the module rejects it with SUB-E-023.
  3. Given the same credit instruction replay, when ACR receives it again, then the original credit
     note is returned and no second credit is issued.

#### SUB-FR-033 — Determine tax through VAT

- **Priority:** Must
- **Actors:** Tax Specialist, Billing Specialist
- **Statement:** The module shall request a tax determination from VAT for each invoice and credit
  instruction, using the customer jurisdiction, tax registration, tax category, supply date, net
  amount, and currency, and shall apply only the returned tax lines and treatment code.
- **Preconditions:** The customer and item tax categories are known; the supply date is set.
- **Trigger:** Invoice or credit instruction generation.
- **Outcome:** A tax response reference, tax lines, total tax, and treatment code stored on the
  instruction; no SUB-owned tax rate is applied.
- **Rules:** SUB-BR-038, SUB-CALC-004
- **Interfaces:** EXT-SUB-VAT-01
- **Acceptance criteria:**
  1. Given a taxable supply of USD 1,000.00 and a VAT response rate of 5.0000%, when the instruction is
     generated, then tax is USD 50.00 and the response reference is stored.
  2. Given a VAT response tax of USD 60.00 for a 5% rate on USD 1,000.00, when it is validated, then
     the module rejects it with SUB-E-024.
  3. Given a zero-rated supply, when the response returns a zero rate and an exemption reason, then
     tax is USD 0.00 and the treatment code and reason are retained.

### 3.7 Dunning and Collections Handoff

#### SUB-FR-034 — Hand off a dunning case

- **Priority:** Must
- **Actors:** Credit Controller
- **Statement:** The module shall open a dunning case for an accepted subscription invoice that is
  unpaid after its due date and grace period, and shall hand the case to ACR once with the overdue
  amount, due date, grace days, and a suspension date equal to the due date plus grace days plus the
  configured suspension delay; when ACR dunning is unavailable, it shall retain the case and apply the
  suspension policy without issuing dunning letters.
- **Preconditions:** The invoice is `ACCEPTED`; the outstanding amount is positive; the grace period has
  elapsed; no open case exists for the invoice.
- **Trigger:** Daily overdue review or an ACR overdue event.
- **Outcome:** A `DunningCase` in `HANDED_OFF`, or in `OPEN` with a visible degraded marker when ACR
  dunning is unavailable; the suspension date is recorded.
- **Rules:** SUB-BR-043, SUB-BR-044
- **Interfaces:** EXT-SUB-ACR-03
- **Acceptance criteria:**
  1. Given an invoice due 2026-02-01, a 15-day grace period, and a 16-day suspension delay, when the
     review runs on 2026-02-17, then a case is opened and handed off with a suspension date of
     2026-03-04.
  2. Given the same invoice already handed off, when the review runs again, then no second case or
     handoff is created.
  3. Given payment in full on 2026-02-10, when the review runs on 2026-02-17, then no dunning case is
     opened.

#### SUB-FR-035 — Clear dunning on payment

- **Priority:** Must
- **Actors:** Credit Controller, Billing Specialist
- **Statement:** The module shall consume the ACR payment event, reduce the dunning case by the applied
  amount, resolve the case when the invoice is fully paid, and lift a non-payment suspension when the
  blocking balance is cleared.
- **Preconditions:** An open or handed-off dunning case exists; the payment event names the invoice.
- **Trigger:** `evt.acr.receipt.applied`.
- **Outcome:** A partially paid case remains `OPEN` with the reduced balance; a fully paid case is
  `RESOLVED`; a suspended subscription is reactivated with approval.
- **Rules:** SUB-BR-044, SUB-BR-018
- **Acceptance criteria:**
  1. Given an overdue case of USD 840.00 and an applied payment of USD 400.00, when the event is
     consumed, then the case remains open with USD 440.00 outstanding.
  2. Given an applied payment of USD 840.00, when the event is consumed, then the case is `RESOLVED`
     and a suspended subscription becomes eligible for reactivation.
  3. Given the same payment event delivered twice, when the second delivery arrives, then the case
     balance is unchanged and the event is recorded as a duplicate.

### 3.8 Revenue Recognition

#### SUB-FR-036 — Build a revenue schedule

- **Priority:** Must
- **Actors:** Revenue Accountant
- **Statement:** The module shall build a revenue schedule from an accepted invoice instruction, spread
  the invoice net amount over the service period using the configured recognition method, assign the
  rounding residual to the final line, and require the line sum to equal the invoice net.
- **Preconditions:** The invoice instruction is `ACCEPTED`; the service period is known; the revenue
  account purposes are present.
- **Trigger:** Invoice acceptance or an approved revenue correction.
- **Outcome:** A `RevenueSchedule` in `DRAFT` or `APPROVED` with contiguous recognition lines and a
  content hash.
- **Rules:** SUB-BR-040, SUB-BR-041, SUB-CALC-005
- **Acceptance criteria:**
  1. Given an annual invoice of USD 1,200.00 net for 2026 and daily recognition, when the schedule is
     built, then January recognizes USD 101.92 and the twelve monthly lines sum to USD 1,200.00.
  2. Given monthly rounded lines that sum to USD 1,200.01 before the residual, when the schedule is
     approved, then the final line is USD 101.91 and the sum is exactly USD 1,200.00.
  3. Given an invoice instruction that is not accepted, when a schedule is requested, then the module
     rejects it with SUB-E-025.

#### SUB-FR-037 — Hand off deferred revenue and recognition

- **Priority:** Must
- **Actors:** Revenue Accountant
- **Statement:** The module shall hand an approved revenue schedule to GNL with the invoice reference,
  total net, recognition lines, account purposes, and a schedule version, and shall store the GNL
  reference and status; it shall not post any journal.
- **Preconditions:** The revenue schedule is `APPROVED`; the invoice is `ACCEPTED`; the period is open
  or the next open period is approved.
- **Trigger:** Revenue close or schedule approval.
- **Outcome:** The schedule is `HANDED_OFF`; GNL owns the deferred revenue and revenue journals.
- **Rules:** SUB-BR-042, SUB-BR-041
- **Interfaces:** EXT-SUB-GNL-01
- **Acceptance criteria:**
  1. Given an approved schedule of USD 1,200.00 and an open GNL period, when the handoff succeeds, then
     the GNL reference is stored and the status is `HANDED_OFF`.
  2. Given the same schedule version replayed, when the handoff is retried, then GNL returns the same
     reference and no duplicate recognition is created.
  3. Given a closed GNL period, when the handoff is attempted, then GNL rejects it with SUB-E-026 and
     the Revenue Accountant routes the start to the next open period.

#### SUB-FR-038 — Reconcile billed and recognized revenue

- **Priority:** Must
- **Actors:** Revenue Accountant, Internal Auditor
- **Statement:** The module shall reconcile, per subscription and period, the accepted invoice net, the
  revenue schedule total, the revenue recognized to date, and the deferred balance, and shall open an
  exception when the difference exceeds the configured tolerance.
- **Preconditions:** Accepted instructions and approved schedules exist for the period.
- **Trigger:** Period close or an on-demand reconciliation.
- **Outcome:** A reconciliation result with a zero or explained difference; unresolved differences are
  exceptions with an owner.
- **Rules:** SUB-BR-041
- **Interfaces:** EXT-SUB-GNL-01
- **Acceptance criteria:**
  1. Given an invoice net of USD 1,200.00, recognized revenue of USD 1,098.09, and deferred revenue of
     USD 101.91, when the reconciliation runs, then the difference is USD 0.00.
  2. Given a schedule total that differs from the invoice net by USD 0.02 and a tolerance of USD 0.01,
     when the reconciliation runs, then an exception is opened with SUB-E-025.
  3. Given a fully recognized schedule, when the reconciliation runs, then the deferred balance is
     USD 0.00 and the schedule is `COMPLETED`.

### 3.9 Master Data, Audit, and Reporting

#### SUB-FR-039 — Consume customer and item master data

- **Priority:** Must
- **Actors:** Master Data Steward, Billing Specialist
- **Statement:** The module shall read the customer and item views from MDM at activation and at every
  invoice or credit instruction, shall reject an inactive customer, an inactive item, a stock-tracked
  item, a currency mismatch, or a missing tax category, and shall record the view hash used.
- **Preconditions:** The customer and item identifiers exist; MDM is available or a degraded import is
  approved.
- **Trigger:** Subscription creation, activation, or instruction generation.
- **Outcome:** A validated `CustomerView` and `ItemView` snapshot with a hash; invalid master data blocks
  the transaction with a business error.
- **Rules:** SUB-BR-046, SUB-BR-038
- **Interfaces:** EXT-SUB-MDM-01
- **Acceptance criteria:**
  1. Given an active customer and a `SERVICE` item, when an instruction is generated, then the view is
     accepted and its hash is stored.
  2. Given a `BLOCKED` customer, when activation is attempted, then the module rejects it with
     SUB-E-028.
  3. Given a stock-tracked item, when it is added to a plan, then the module rejects it with SUB-E-028
     because SUB does not bill stock.

#### SUB-FR-040 — Snapshot subscription and billing data

- **Priority:** Must
- **Actors:** Subscription Manager, Internal Auditor
- **Statement:** The module shall snapshot the customer legal name, tax registration, billing contact,
  item description, plan version, price, currency, and tax category at activation and at each
  instruction, and shall retain the snapshot unchanged when master data later changes.
- **Preconditions:** The subscription or instruction exists; the source view is available.
- **Trigger:** Activation, instruction generation, or contract amendment.
- **Outcome:** An immutable snapshot with a content hash on the subscription and instruction evidence.
- **Rules:** SUB-BR-046, SUB-BR-045
- **Acceptance criteria:**
  1. Given a customer renamed after activation, when a new invoice instruction is generated, then the
     activation snapshot keeps the old legal name and the instruction records the new view.
  2. Given a snapshot, when the same source data is read again, then the content hash is unchanged.
  3. Given a missing billing contact, when an instruction is generated, then the module rejects it with
     SUB-E-028.

#### SUB-FR-041 — Audit subscription changes

- **Priority:** Must
- **Actors:** Internal Auditor
- **Statement:** The module shall record an append-only audit entry for every plan, price, subscription,
  term, schedule, usage, rating, instruction, credit, dunning, and revenue-schedule change, with actor,
  role, timestamp, object, prior and new state, reason, effective date, approval, and evidence hash.
- **Preconditions:** The change is committed or rejected.
- **Trigger:** Any business change.
- **Outcome:** An immutable audit trail from which the change can be reconstructed.
- **Rules:** SUB-BR-045, SUB-BR-046
- **Acceptance criteria:**
  1. Given an approved upgrade, when it is applied, then exactly one audit entry records the before and
     after plan versions, the factor, the amount, the approver, and the effective date.
  2. Given a `BILLED` schedule line, when an edit is attempted, then the module rejects it with SUB-E-031
     and records the failed attempt.
  3. Given a rejected instruction, when the reason is recorded, then the audit entry includes the
     rejection reason and the retry count.

#### SUB-FR-042 — Retain and purge subscription records

- **Priority:** Must
- **Actors:** Internal Auditor, Financial Controller
- **Statement:** The module shall retain plans, prices, subscriptions, terms, schedules, usage, ratings,
  instructions, credits, dunning, revenue schedules, and audit evidence for the configured retention
  period, shall block purge while a legal hold or an open financial item exists, and shall record the
  purge of an eligible record.
- **Preconditions:** The retention period has expired; no legal hold applies; no open invoice, credit,
  dunning case, or revenue line references the record.
- **Trigger:** Retention review or legal-hold release.
- **Outcome:** The record is retained or purged with evidence; financial history remains reconstructable
  for its full period.
- **Rules:** SUB-BR-047
- **Acceptance criteria:**
  1. Given a record inside the 10-year retention period, when purge is requested, then the module
     rejects it with SUB-E-032.
  2. Given a legal hold on a subscription, when purge is requested after expiry, then the record is
     retained and the hold is shown.
  3. Given an expired record with no hold and no open item, when purge is approved, then the record is
     removed and the purge evidence is retained.

#### SUB-FR-043 — Produce subscription reports

- **Priority:** Must
- **Actors:** Subscription Manager, Revenue Accountant, Internal Auditor
- **Statement:** The module shall produce the reports in §8 with tenant, period, currency, and status
  filters, and shall reconcile every report total to its source instructions, schedules, or ratings.
- **Preconditions:** The reporting period is defined; the source records exist.
- **Trigger:** Management review, billing close, revenue close, or audit request.
- **Outcome:** A report whose totals reconcile to the underlying records and whose historical values use
  the subscription snapshot in force for the period.
- **Rules:** SUB-BR-041, SUB-BR-046
- **Acceptance criteria:**
  1. Given a billing register for January, when the report runs, then its net total equals the sum of
     the January accepted instruction nets.
  2. Given a report whose total differs from its source by more than USD 0.01, when it is produced,
     then the module flags the difference with SUB-E-025.
  3. Given a plan change in March, when a February report is produced, then it uses the February plan
     version and price snapshot.

#### SUB-FR-044 — Operate in degraded mode

- **Priority:** Must
- **Actors:** Billing Specialist, Financial Controller
- **Statement:** The module shall operate with a documented stub when an optional peer is absent or a
  required peer is temporarily unavailable, shall mark every result and evidence record as degraded,
  and shall retain the data needed to complete the interaction later.
- **Preconditions:** The peer is unavailable or the stub is enabled for standalone acceptance; the
  degraded mode is permitted by §7.7.
- **Trigger:** Peer outage, standalone build, or a configured test mode.
- **Outcome:** The business process continues within the permitted scope; degraded results are visible
  and cannot be silently presented as normal.
- **Rules:** SUB-BR-048, SUB-BR-045
- **Interfaces:** EXT-SUB-ACR-01, EXT-SUB-VAT-01, EXT-SUB-MDM-01, EXT-SUB-GNL-01
- **Acceptance criteria:**
  1. Given the ACR stub, when an instruction is submitted, then a deterministic stub invoice reference
     is returned with a `DEGRADED` marker and the instruction is not reported as a real receivable.
  2. Given VAT unavailable and no approved manual tax table, when an instruction is generated, then the
     module blocks it with SUB-E-024.
  3. Given MDM unavailable, when a manual customer import is approved, then activation proceeds with a
     visible degraded flag and the imported view hash.

#### SUB-FR-045 — Publish subscription events

- **Priority:** Should
- **Actors:** Billing Specialist, Internal Auditor
- **Statement:** The module shall publish the events in §7.4 with the tenant, business key, version,
  occurrence time, and payload, shall preserve ordering per subscription key, and shall not publish a
  duplicate for a replay of the same business fact.
- **Preconditions:** The business fact is committed; the event payload is complete.
- **Trigger:** Activation, change, suspension, cancellation, renewal, usage rating, instruction request,
  revenue schedule, or dunning handoff.
- **Outcome:** An idempotent event stream consumed by the listed consumers.
- **Rules:** SUB-BR-049
- **Acceptance criteria:**
  1. Given a committed activation, when the event is published, then exactly one
     `evt.sub.subscription.activated` exists for the subscription and version.
  2. Given a replay of the same activation event, when it is published again, then the event ID is the
     same and no duplicate business effect occurs.
  3. Given an out-of-order `evt.sub.subscription.changed` that precedes activation delivery, when the
     consumer receives it, then the event carries the activation key and the consumer can order by
     sequence.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Area | Enforcement | Error |
|---|---|---|---|---|
| SUB-BR-001 | A plan code is unique within the tenant and is never reused after retirement. | Plans | Save | SUB-E-001 |
| SUB-BR-002 | A published plan version is immutable; a change creates a new version and supersedes the prior one. | Plans | Publish | SUB-E-002 |
| SUB-BR-003 | A subscription price is resolved from a price list entry effective on the resolution date; an expired or missing entry blocks billing. | Pricing | Resolution | SUB-E-003 |
| SUB-BR-004 | The price list, subscription, instruction, and revenue schedule use one currency. | Pricing | Save and instruction | SUB-E-029 |
| SUB-BR-005 | Every plan has a default billing cycle, and every subscription cites a cycle that is active for its term. | Plans | Save | SUB-E-005 |
| SUB-BR-006 | A billing cycle interval is between 1 and 12 months, with timing `ADVANCE` or `ARREARS`. | Billing cycle | Save | SUB-E-005 |
| SUB-BR-007 | An active subscription has a billing schedule that covers its current term with contiguous service periods. | Scheduling | Activation and change | SUB-E-006 |
| SUB-BR-008 | The anchor day clamps to the last day of a shorter month and the clamped date is recorded. | Scheduling | Generation | SUB-E-006 |
| SUB-BR-009 | A short first or last period is prorated on the configured day-count basis and the factor is recorded. | Scheduling | Generation | SUB-E-013 |
| SUB-BR-010 | A schedule change regenerates only `PLANNED` and `READY` lines; `BILLED` lines are never rewritten. | Scheduling | Change | SUB-E-031 |
| SUB-BR-011 | A subscription requires an active customer, a published plan version, a resolvable price, a quantity, and a valid start date. | Subscriptions | Create | SUB-E-007 |
| SUB-BR-012 | A subscription end date is later than its start date; open-ended subscriptions are permitted only under an evergreen policy. | Subscriptions | Save | SUB-E-007 |
| SUB-BR-013 | A trial has a configured duration, raises no recurring charge, and is available once per customer and plan. | Trial | Start and convert | SUB-E-009 |
| SUB-BR-014 | Activation requires active customer and item, a published plan version, a resolved price, a billing contact, and a tax category. | Activation | Activate | SUB-E-008 |
| SUB-BR-015 | Contract terms are numbered, versioned, and never overwritten; a change creates a new term version or a change record. | Contracts | Save | SUB-E-007 |
| SUB-BR-016 | A contract document reference is required when the term exceeds the configured document threshold. | Contracts | Activation | SUB-E-008 |
| SUB-BR-017 | Suspension stops billing from the effective date; periods beginning on or after that date are skipped. | Lifecycle | Suspend | SUB-E-010 |
| SUB-BR-018 | Reactivation requires the blocking condition to be cleared or an approved override, and regenerates the future schedule. | Lifecycle | Reactivate | SUB-E-010 |
| SUB-BR-019 | Cancellation at period end requires the contractual notice period and stops renewal. | Lifecycle | Cancel | SUB-E-011 |
| SUB-BR-020 | Immediate cancellation requires approval and creates a credit note instruction for unused service. | Lifecycle | Cancel | SUB-E-011 |
| SUB-BR-021 | Renewal creates a new contract term and schedule; auto-renewal applies unless cancellation is pending before the renewal window. | Renewal | Renew | SUB-E-010 |
| SUB-BR-022 | A renewal price equals the prior price adjusted by the configured uplift, within any contractual cap. | Renewal | Renew | SUB-E-010 |
| SUB-BR-023 | An immediate plan change prorates the price difference for the remainder of the current period. | Changes | Apply | SUB-E-012 |
| SUB-BR-024 | A quantity change prorates the price difference for the remainder of the current period. | Changes | Apply | SUB-E-014 |
| SUB-BR-025 | Proration uses the configured day-count basis and half-up rounding at the currency scale. | Changes | Calculation | SUB-E-013 |
| SUB-BR-026 | A proration credit never exceeds the remaining unbilled value of the current period. | Changes | Apply | SUB-E-023 |
| SUB-BR-027 | A usage record requires a known meter, a non-negative quantity, a timestamp inside an open period, and an external reference. | Usage | Capture | SUB-E-015 |
| SUB-BR-028 | An external usage reference is unique per tenant and meter; a duplicate is rejected. | Usage | Capture | SUB-E-016 |
| SUB-BR-029 | A usage correction creates a linked adjustment and retains the original record unchanged. | Usage | Correct | SUB-E-017 |
| SUB-BR-030 | Usage is rated at the plan version effective at the usage-period start; a re-rating creates a new version. | Usage | Rate | SUB-E-018 |
| SUB-BR-031 | Each meter applies its included allowance once per period and rates only the excess. | Usage | Rate | SUB-E-018 |
| SUB-BR-032 | A usage period closes at its cut-off date; late usage is assigned to the next open period; a locked period accepts no usage. | Usage | Close | SUB-E-017 |
| SUB-BR-033 | A billing run processes `READY` lines only and records an exception for every excluded line. | Billing | Run | SUB-E-019 |
| SUB-BR-034 | There is at most one invoice instruction per schedule line and schedule version. | Billing | Run | SUB-E-020 |
| SUB-BR-035 | An instruction's net equals the sum of its lines and its gross equals net plus tax. | Billing | Generate | SUB-E-021 |
| SUB-BR-036 | An ACR rejection keeps the instruction as evidence, returns the line to `READY`, and opens an exception. | Billing | Rejection | SUB-E-022 |
| SUB-BR-037 | A credit note never exceeds the invoice gross amount less prior credits for that invoice. | Credits | Issue | SUB-E-023 |
| SUB-BR-038 | Tax is taken only from a VAT determination; SUB applies no independently maintained tax rate. | Tax | Instruction | SUB-E-024 |
| SUB-BR-039 | An instruction below the configured minimum invoice amount is not issued and the amount is carried to the next instruction. | Billing | Run | None |
| SUB-BR-040 | A revenue schedule is built only from an accepted invoice instruction. | Revenue | Build | SUB-E-025 |
| SUB-BR-041 | A revenue schedule total equals the invoice net, its lines are contiguous, and its final line absorbs the residual. | Revenue | Build and reconcile | SUB-E-025 |
| SUB-BR-042 | A revenue schedule handoff is idempotent by schedule version and returns the original GNL reference on replay. | Revenue | Handoff | SUB-E-026 |
| SUB-BR-043 | Dunning is handed off only for an accepted, unpaid invoice past its due date and grace period; the suspension date is the due date plus grace days plus the configured suspension delay. | Dunning | Handoff | SUB-E-027 |
| SUB-BR-044 | A dunning case is reduced by applied payments and resolved when the invoice balance is zero. | Dunning | Payment | SUB-E-027 |
| SUB-BR-045 | Billed, cancelled, renewed, handed-off, and audited records are immutable; corrections create new versions. | Controls | Any change | SUB-E-031 |
| SUB-BR-046 | Customer, item, plan, price, and tax-category data are snapshotted at activation and at each instruction. | Controls | Activation and instruction | SUB-E-028 |
| SUB-BR-047 | Records are retained for the configured period and are not purged during a legal hold or while a financial item is open. | Controls | Purge | SUB-E-032 |
| SUB-BR-048 | A degraded result is visibly marked and is never presented as a normal peer-confirmed result. | Controls | Degraded mode | SUB-E-008 |
| SUB-BR-049 | Published events are idempotent by business key and ordered per subscription. | Controls | Publish | SUB-E-020 |
| SUB-BR-050 | A price list code is unique within the tenant and is never reused after expiry. | Pricing | Save | SUB-E-004 |

### 4.2 Calculation Rules

#### SUB-CALC-001 — Proration of a service period

**Inputs:** monthly price `P` in the subscription currency; quantity `Q`; service period
`[period_start, period_end]`; day-count basis `basis` (`SUB-CFG-004`); currency scale `s`.

**Formula:** The monthly price is the price of one unit for one calendar month. Each calendar month that
overlaps the service period contributes its used days proportionally.

```text
amount = 0
FOR EACH calendar month M overlapping [period_start, period_end]:
  days_in_M  = IF basis = THIRTY_DAY THEN 30 ELSE last_day(M) − first_day(M) + 1
  days_used  = BILLABLE_DAYS(M, service period, basis)
  amount     = amount + (P × Q × days_used / days_in_M)     // 6 decimal places
amount = ROUND_HALF_UP(amount, s)
factor = days_used_in_partial_month / days_in_partial_month   // one partial month
```

`BILLABLE_DAYS` returns the days of month `M` inside the service period. Under `ACTUAL_DAYS` it is the
actual overlap. Under `THIRTY_DAY` it is 30 when the period covers the whole month, otherwise
`MIN(30, actual overlap)`. The basis is `SUB-CFG-004`; the default is `ACTUAL_DAYS`.

**Rounding:** Each monthly portion is kept at 6 decimal places; the line total is rounded half-up once at
the currency scale. The factor is stored for a partial month, not recomputed from the rounded amount.

**Worked example:** Monthly price USD 310.00; service period 2026-01-16 to 2026-01-31. The period
covers 16 of January's 31 days. Factor = 16/31 = 0.516129032258; amount = USD 310.00 ×
0.516129032258 = USD 160.00. A full quarter at the same monthly price bills USD 930.00, and a full
two-month period bills USD 620.00.

**Edge cases:** A period covering whole months bills the monthly price for each month. Under
`ACTUAL_DAYS`, a leap February uses 29 days. A period that starts and ends mid-month prorates both partial months and adds any whole
months between them. A period with zero days yields zero. A quantity other than one multiplies each
monthly portion.

#### SUB-CALC-002 — Proration difference for a plan or quantity change

**Inputs:** old monthly price `P_old`; new monthly price `P_new`; quantity; effective date `E`; current
service period `[period_start, period_end]`; sign convention `charge` or `credit`.

**Formula:** The factor records the remaining share of the calendar month that contains `E`. The amount
uses the monthly-overlap sum from SUB-CALC-001, so whole months are valued at the full monthly price.

```text
factor = ROUND_HALF_UP(days_remaining_in_month(E) / days_in_month(E), 12)
old_remaining = MONTHLY_OVERLAP_AMOUNT(P_old × quantity, E, period_end)
new_remaining = MONTHLY_OVERLAP_AMOUNT(P_new × quantity, E, period_end)
net = new_remaining − old_remaining
```

`MONTHLY_OVERLAP_AMOUNT` uses the same day-count basis as SUB-CALC-001.

**Rounding:** Each remaining amount is rounded to the currency scale; the net is the difference of the
two rounded amounts, so the charge and credit are symmetric.

**Worked example:** Old price USD 310.00 per month; new price USD 620.00 per month; effective date
2026-01-16; current period 2026-01-01 to 2026-01-31. Factor 16/31 = 0.516129032258; old remaining
USD 160.00; new remaining USD 320.00; net charge USD 160.00. The reverse change credits USD 160.00.

**Edge cases:** A change on the first day of a month uses factor 1 and any whole months to the period end.
A change in a quarterly period values the current partial month and each following whole month at the
monthly price. A net of zero creates no instruction line. A negative net is a credit and is applied to
the next instruction or issued as a credit note.

#### SUB-CALC-003 — Usage rating with allowance and tiers

**Inputs:** measured quantity `Q`; included allowance `A`; ordered tiers `[from, to)` with unit price
`u`; rating method; currency scale `s`.

**Formula:**

```text
billable  = MAX(0, Q − A)
remaining = billable
amount    = 0
FOR EACH tier IN ascending order:
  capacity = tier.to − tier.from          // open-ended last tier uses remaining
  units    = MIN(remaining, capacity)
  amount   = amount + units × tier.unit_price
  remaining = remaining − units
amount = ROUND_HALF_UP(amount, s)
```

For `VOLUME`, the single rate of the tier containing `billable` applies to the whole billable
quantity. For `FLAT`, the flat fee applies once when `billable` is greater than zero.

**Rounding:** Tier arithmetic keeps at least 6 decimal places; the final amount rounds half-up to the
currency scale.

**Worked example:** Measured 6,200 units; allowance 1,000; billable 5,200. First tier 0–4,000 at
USD 0.0200 = USD 80.00; second tier 4,000 and above at USD 0.0100 for 1,200 units = USD 12.00; total
USD 92.00.

**Edge cases:** Usage below the allowance yields zero. A zero measured quantity yields zero. A decimal
quantity is rated with the same tier arithmetic. Tiers must be contiguous; an overlap is a plan-version
error, not a rating error.

#### SUB-CALC-004 — Validate a VAT determination

**Inputs:** net taxable amount `N`; returned rate `r`; returned tax `T`; currency scale `s`;
tolerance `tol` (default USD 0.01 equivalent).

**Formula:**

```text
expected = ROUND_HALF_UP(N × r, s)
difference = ABS(T − expected)
valid = difference <= tol
```

**Rounding:** Each tax line is validated separately; the sum of validated tax lines becomes the
instruction tax.

**Worked example:** Net USD 1,000.00; rate 5.0000%; expected tax USD 50.00; returned tax USD 50.00;
difference USD 0.00; valid.

**Edge cases:** A zero-rated or exempt supply returns rate 0 and a treatment code; `expected` is 0. A
returned tax that differs by more than the tolerance is rejected as a tax mismatch. A jurisdiction with
line-level rounding may return a one-cent difference per line, which is accepted within tolerance but
must be explained in the tax response.

#### SUB-CALC-005 — Revenue recognition

**Inputs:** invoice net `N`; service period `[period_start, period_end]`; recognition lines; currency
scale `s`.

**Formula:**

```text
total_days = period_end − period_start + 1
daily      = ROUND_HALF_UP(N / total_days, 12)
line       = ROUND_HALF_UP(daily × days_in_line, s)
final_line = N − SUM(all prior lines)
```

**Rounding:** Daily rate to 12 decimal places; each line to the currency scale; the final line absorbs
the residual and is never negative unless the invoice is a credit.

**Worked example:** Annual invoice net USD 1,200.00 for 2026 (365 days). Daily = USD 3.287671232877.
January (31 days) = USD 101.92; February (28 days) = USD 92.05. The twelve rounded monthly lines sum to
USD 1,200.01, so the final December line is USD 101.91 and the schedule sums to USD 1,200.00.

**Edge cases:** A leap year has 366 days. A one-day service period recognizes the full amount. A
mid-period start recognizes only the remaining days. A zero-net invoice produces a zero schedule. If
the rounding residual would make the final line negative, the schedule is replaced by one line for the
full net on the first recognition date.

#### SUB-CALC-006 — Credit note for unused service

**Inputs:** invoice net `N`; total service days `D`; cancellation date `C`; service end `E`; currency
scale `s`; tax determination.

**Formula:**

```text
unused_days = MIN(D, MAX(0, E − C + 1))
net_credit  = ROUND_HALF_UP(N × unused_days / D, s)
tax_credit  = VAT determined on net_credit
gross       = net_credit + tax_credit
cap         = invoice_gross − prior_credits
```

**Rounding:** Net credit to the currency scale with half-up; tax from VAT; gross is the exact sum.

**Worked example:** Invoice net USD 1,200.00 for 2026; cancellation 2026-05-01; 245 unused days.
Net credit = USD 1,200.00 × 245/365 = USD 805.48; tax at 5% = USD 40.27; gross USD 845.75.

**Edge cases:** A cancellation on the last service day credits one day. A cancellation before the
service start credits the full net. A cancellation after the service end credits zero and no credit note
is issued. A credit above the cap is rejected.

#### SUB-CALC-007 — Renewal price

**Inputs:** current term price `P`; uplift rate `u`; contractual cap `cap` when present; currency scale
`s`.

**Formula:**

```text
proposed = ROUND_HALF_UP(P × (1 + u), s)
new_price = MIN(proposed, cap) when cap is present
```

**Rounding:** Half-up to the currency scale.

**Worked example:** Current price USD 500.00; uplift 5.00%; proposed USD 525.00; no cap; renewal price
USD 525.00.

**Edge cases:** An uplift of zero keeps the price. A negative uplift is rejected. A cap below the current
price keeps the cap. A renewed term in another currency is rejected because the subscription currency is
immutable.

#### SUB-CALC-008 — Billing schedule period count

**Inputs:** term length in months `M`; billing interval in months `I`; anchor day.

**Formula:**

```text
period_count = CEILING(M / I)
last_months  = M − (period_count − 1) × I
```

**Worked example:** M = 14, I = 3 → period_count 5, last period 2 months. Starting 2026-01-01, the last
period is 2027-01-01 to 2027-02-28.

**Edge cases:** M = 12, I = 3 → 4 full periods. M = 1 → one period. A term ending on a leap day keeps
2028-02-29 as the last period end. An anchor of 31 in February clamps to 28 or 29.

### 4.3 Validation Rules

| ID | Validation | Failure |
|---|---|---|
| SUB-VR-001 | Plan code is unique in the tenant and not reused after retirement. | SUB-E-001 |
| SUB-VR-002 | A published version is not edited; a new version is required. | SUB-E-002 |
| SUB-VR-003 | A price entry exists, is effective, and uses the price list currency. | SUB-E-003, SUB-E-029 |
| SUB-VR-004 | Schedule lines are contiguous, ordered, and inside the term. | SUB-E-006 |
| SUB-VR-005 | The subscription end is later than the start; the term length is positive. | SUB-E-007 |
| SUB-VR-006 | Activation prerequisites are complete at the activation date. | SUB-E-008 |
| SUB-VR-007 | The trial combination has not been used and the trial end is inside the term. | SUB-E-009 |
| SUB-VR-008 | The cancellation request meets the contractual notice period. | SUB-E-011 |
| SUB-VR-009 | The proration factor is between 0 and 1 and the basis is configured. | SUB-E-013 |
| SUB-VR-010 | Usage is inside an open period and the external reference is unique. | SUB-E-015, SUB-E-016 |
| SUB-VR-011 | One final rating exists per subscription, meter, and usage period. | SUB-E-018 |
| SUB-VR-012 | Instruction net equals line sum and gross equals net plus tax. | SUB-E-021 |
| SUB-VR-013 | Credit note gross does not exceed the invoice gross less prior credits. | SUB-E-023 |
| SUB-VR-014 | A VAT response reference and validated tax lines exist for every taxable instruction. | SUB-E-024 |
| SUB-VR-015 | Revenue schedule lines are contiguous and sum to the invoice net. | SUB-E-025 |
| SUB-VR-016 | Retention has expired and no legal hold or open item exists before purge. | SUB-E-032 |

### 4.4 Error Catalog

| ID | Meaning | Trigger | Recovery |
|---|---|---|---|
| SUB-E-001 | Duplicate or invalid plan code. | A plan code already exists or fails the code format. | Correct the code or open the existing plan. |
| SUB-E-002 | Invalid or immutable plan version. | A published version is edited, tiers overlap, or a feature code is duplicated. | Create a new version with valid tiers and keys. |
| SUB-E-003 | Price missing, expired, or overlapping. | No effective entry, a gap, or an overlapping entry for the date. | Add or correct the effective-dated price entry. |
| SUB-E-004 | Duplicate or invalid price list. | A price list code exists or the currency is invalid. | Correct the code or currency. |
| SUB-E-005 | Invalid billing cycle. | Interval outside 1–12, missing timing, or an inactive cycle. | Correct the cycle definition. |
| SUB-E-006 | Invalid schedule or anchor. | A gap, overlap, out-of-term period, or invalid anchor. | Regenerate the schedule with a valid cycle and anchor. |
| SUB-E-007 | Invalid subscription dates or term. | End not after start, duplicate term number, or an invalid evergreen combination. | Correct the dates or contract term. |
| SUB-E-008 | Activation prerequisite not met. | Inactive customer or item, missing price, contact, tax category, or required document. | Complete the prerequisite and retry activation. |
| SUB-E-009 | Trial not permitted or already used. | The plan disallows a trial, the trial is outside the term, or the combination was already trialled. | Convert the subscription directly or use a different plan. |
| SUB-E-010 | Invalid lifecycle transition. | Suspension, reactivation, or renewal in a state that does not permit it, or a missing override. | Clear the blocking condition or obtain approval. |
| SUB-E-011 | Cancellation notice not satisfied. | The requested date is earlier than the notice period allows. | Move the date or obtain an approved waiver. |
| SUB-E-012 | Change not permitted in the current status. | A plan change on a suspended, cancelled, or expired subscription. | Reactivate first or apply the change at renewal. |
| SUB-E-013 | Proration basis or factor invalid. | No day-count basis, factor outside 0–1, or an unapproved rounding mode. | Configure the basis and recompute. |
| SUB-E-014 | Quantity outside the permitted range. | Quantity below the plan minimum or above a hard entitlement limit. | Correct the quantity or approve an exception. |
| SUB-E-015 | Usage record invalid or outside the period. | Unknown meter, negative quantity, or a timestamp outside the open period. | Correct the record or route it to the right period. |
| SUB-E-016 | Duplicate usage reference. | The external reference already exists for the meter. | Reuse the original record or issue a correction. |
| SUB-E-017 | Usage period closed or locked. | New or corrected usage in a closed or locked period, or an unapproved early close. | Route to the next open period or obtain a reopen approval. |
| SUB-E-018 | Usage not rated or rating incomplete. | Missing plan version, invalid tiers, or no final rating at billing time. | Complete rating before billing. |
| SUB-E-019 | Billing run already completed or overlapping. | A completed run for the same tenant and date or a concurrent run. | Use the existing run or choose another date. |
| SUB-E-020 | Invoice instruction duplicate or invalid. | Key reuse with a different payload, duplicate schedule billing, or an invalid instruction. | Reuse the original or correct the payload and version. |
| SUB-E-021 | Instruction totals do not reconcile. | Net differs from line sum, gross differs from net plus tax, or a missing account purpose. | Correct the lines, tax, or account purposes. |
| SUB-E-022 | ACR rejected the invoice instruction. | Customer blocked, invalid reference, or ACR business rejection. | Resolve the ACR reason and resubmit a new version. |
| SUB-E-023 | Credit note exceeds the available amount. | Gross credit above the invoice gross less prior credits, or above the remaining unbilled value. | Reduce the credit or reference the correct invoice. |
| SUB-E-024 | Tax determination missing or mismatched. | No VAT response, a rate or amount outside tolerance, or VAT unavailable without an approved manual table. | Obtain a valid determination or correct the supply facts. |
| SUB-E-025 | Revenue schedule does not reconcile. | Lines do not sum to the invoice net, a gap exists, or the invoice is not accepted. | Rebuild the schedule from the accepted invoice. |
| SUB-E-026 | Revenue handoff rejected by GNL. | Closed period, unknown account purpose, or duplicate schedule version with a different payload. | Route to the next open period or correct the purpose. |
| SUB-E-027 | Dunning handoff invalid. | Invoice not accepted, not past due, already handed off, or no grace period configured. | Correct the invoice state or the case. |
| SUB-E-028 | Customer or item not valid for billing. | Inactive or blocked customer, inactive item, stock-tracked item, currency mismatch, or missing contact. | Correct the master data and retry. |
| SUB-E-029 | Currency or unit of measure mismatch. | Price list, subscription, instruction, or revenue schedule currencies differ; units are incompatible. | Align the currency or unit before billing. |
| SUB-E-030 | Billing schedule line blocked by an open exception. | A `FAILED` line or an open billing exception prevents the run. | Resolve the exception and release the line. |
| SUB-E-031 | Record is immutable or already billed. | An edit to a billed, cancelled, renewed, or handed-off record. | Create a correction, credit, or new version. |
| SUB-E-032 | Retention or legal hold conflict. | Purge inside the retention period or during a legal hold. | Retain the record until the hold is released and retention expires. |

---

## 5. Algorithms

### 5.1 SUB-ALG-001 — Build a billing schedule

**Inputs:** Subscription `S`; current paid term `[T_start, T_end]`, where `T_start` is the activation
date and `T_end` is the subscription end date; billing cycle `C`; anchor day `A`; the configured
proration day-count basis.

**Outputs:** Ordered `ScheduleLine` list covering the term.

**Preconditions:** `S` is `ACTIVE`; `T_end` is later than `T_start`; `C.interval_months` is
between 1 and 12.

**Postconditions:** The first line starts on `T_start`; the last line ends on `T_end`; consecutive lines
share a boundary; every line has a planned billing date and a prorated amount where needed.

```text
STEPS:
  1. LET boundary := last_anchor_on_or_before(T_start, A, C.interval_months)
  2. LET period_start := T_start
  3. LET lines := empty list
  4. WHILE period_start <= T_end:
       LET next_boundary := anchor_date(add_months(boundary, C.interval_months), A)
       LET period_end := MIN(next_boundary − 1 day, T_end)
       LET days := period_end − period_start + 1
       LET amount := 0
       LET basis := CONFIG(SUB-CFG-004)
       FOR EACH calendar month M overlapping [period_start, period_end]:
          LET days_in_M := IF basis = THIRTY_DAY THEN 30 ELSE last_day(M) − first_day(M) + 1
          LET days_used := BILLABLE_DAYS(M, [period_start, period_end], basis)
          LET amount := amount + (S.unit_price × S.quantity × days_used / days_in_M)
       LET amount := ROUND_HALF_UP(amount, currency_scale(S.currency))
       LET billing_date := IF C.timing = ADVANCE
                           THEN period_start − CONFIG(SUB-CFG-003)
                           ELSE period_end + C.cut_off_offset_days
       APPEND ScheduleLine{period_start, period_end, billing_date, days, amount, PLANNED} TO lines
       LET period_start := period_end + 1 day
       LET boundary := next_boundary
  5. IF lines is empty OR lines[1].start <> T_start OR lines[last].end <> T_end THEN
       RAISE SUB-E-006
  6. FOR i := 2 TO COUNT(lines):
       IF lines[i].start <> lines[i−1].end + 1 day THEN RAISE SUB-E-006
  7. RETURN lines
```

`anchor_date(month, A)` returns day `A` of that month, clamped to the last day when the month is
shorter. `last_anchor_on_or_before(T_start, A, I)` returns the most recent anchor boundary on or before
`T_start`, stepping back by `I` months when the anchor date of `T_start`'s month is later than
`T_start`.

**Errors:** SUB-E-006 invalid schedule; SUB-E-013 invalid proration basis.

**Example:** Term 2026-01-01 to 2027-02-28 (14 months), quarterly cycle, anchor day 1, monthly price
USD 310.00. Periods: Jan–Mar, Apr–Jun, Jul–Sep, Oct–Dec (three months each at USD 930.00), and Jan–Feb
2027 (two months at USD 620.00). Five lines, and the final line ends on 2027-02-28. A monthly cycle with
anchor day 1 starting 2026-01-16 produces a first line of 2026-01-16 to 2026-01-31 at USD 160.00 and
then full monthly lines from 2026-02-01.

### 5.2 SUB-ALG-002 — Prorate a mid-cycle change

**Inputs:** Subscription `S`; change type; old and new plan version or quantity; effective date `E`;
current service period `[P_start, P_end]`.

**Outputs:** `SubscriptionChange` with factor and net amount; an instruction line or a credit line.

**Preconditions:** `E` is within `[P_start, P_end]`; the target plan version is published; the change
is permitted by the contract.

**Postconditions:** The factor is between 0 and 1; the net is the difference of two rounded monthly
overlap amounts; future schedule lines use the new plan or quantity.

```text
STEPS:
  1. LET factor := ROUND_HALF_UP(days_remaining_in_month(E) / days_in_month(E), 12)
  2. LET old_price := S.unit_price × S.quantity
  3. IF change_type = QUANTITY THEN
       LET new_price := S.unit_price × change.to_quantity
     ELSE
       LET new_price := change.to_unit_price × S.quantity
  4. LET old_remaining := MONTHLY_OVERLAP_AMOUNT(old_price, E, P_end)
  5. LET new_remaining := MONTHLY_OVERLAP_AMOUNT(new_price, E, P_end)
  6. LET net := new_remaining − old_remaining
  7. IF net > 0 THEN create a charge line for net
     ELSE IF net < 0 THEN create a credit line for ABS(net)
     ELSE create no financial line
  8. Apply the new price or quantity from E to future schedule lines
  9. RETURN SubscriptionChange{factor, net, APPLIED}
```

**Errors:** SUB-E-012 change not permitted; SUB-E-013 invalid factor; SUB-E-014 invalid quantity;
SUB-E-023 credit above the remaining value.

**Example:** Old monthly price USD 310.00; new monthly price USD 620.00; effective date 2026-01-16 in
a period ending 2026-01-31. Factor 0.516129032258; old remaining USD 160.00; new remaining USD 320.00;
net charge USD 160.00. A downgrade from USD 620.00 to USD 310.00 produces a USD 160.00 credit. In a
quarterly period ending 2026-03-31, the same change charges USD 780.00 because the rest of January,
February, and March are each valued at the monthly price.

### 5.3 SUB-ALG-003 — Rate usage for a period

**Inputs:** Usage period `U`; validated usage records; plan version effective at `U.start`; meter
allowance `A`; tiers; rating method.

**Outputs:** One `RatedUsage` per meter, either `FINAL` or `DRAFT`.

**Preconditions:** `U` is `CLOSED`; no conflicting rating version exists; tiers are contiguous.

**Postconditions:** `billable = MAX(0, measured − A)`; the amount is rounded once at the currency scale;
a prior final rating is `SUPERSEDED` by a re-rating.

```text
STEPS:
  1. LET meters := DISTINCT meter_code IN usage records FOR U
  2. FOR EACH meter IN meters:
       LET measured := SUM(record.quantity) FOR validated and corrected records
       LET included := allowance(meter, plan_version)
       LET billable := MAX(0, measured − included)
       LET amount := 0
       LET remaining := billable
       IF method = FLAT THEN
          LET amount := flat_fee(meter) WHEN billable > 0 ELSE 0
       ELSE IF method = VOLUME THEN
          LET tier := tier_containing(billable)
          LET amount := billable × tier.unit_price
       ELSE
          FOR EACH tier IN ascending order:
             LET capacity := tier.to − tier.from
             LET units := MIN(remaining, capacity)
             LET amount := amount + units × tier.unit_price
             LET remaining := remaining − units
             IF remaining = 0 THEN BREAK
       LET amount := ROUND_HALF_UP(amount, currency_scale(subscription.currency))
       IF a FINAL rating exists THEN mark it SUPERSEDED
       CREATE RatedUsage{measured, included, billable, amount, FINAL}
  3. RETURN all ratings for U
```

**Errors:** SUB-E-018 rating incomplete; SUB-E-013 invalid rate; SUB-E-029 unit mismatch.

**Example:** Measured 6,200 units; allowance 1,000; billable 5,200. Tier 0–4,000 at USD 0.0200 gives
USD 80.00; tier 4,000 and above at USD 0.0100 gives USD 12.00; total USD 92.00.

### 5.4 SUB-ALG-004 — Execute a billing run

**Inputs:** Billing date `D`; tenant; ready schedule lines; grouping policy; minimum invoice amount;
VAT availability.

**Outputs:** A `BillingRun` with instructions, counts, and control totals.

**Preconditions:** No `RUNNING` or `COMPLETED` run for the tenant and `D`; every ready line has a valid
customer, price, and service period.

**Postconditions:** Every selected line is `BILLED` or has an exception; totals equal the sum of
instructions; a replay returns the same instructions.

```text
STEPS:
  1. IF a COMPLETED run exists FOR tenant AND run_date = D THEN RAISE SUB-E-019
  2. LET run := CREATE BillingRun{D, RUNNING}
  3. LET candidates := ScheduleLine WHERE status = READY AND planned_billing_date <= D
  4. FOR EACH line IN candidates:
       IF line.customer is blocked OR line has no price THEN
          mark line FAILED; OPEN exception SUB-E-028; CONTINUE
       LET group := IF policy = ONE_PER_SUBSCRIPTION
                    THEN (line.subscription_id, line.period_start, line.period_end)
                    ELSE line.schedule_line_id
       APPEND line TO groups[group]
  5. FOR EACH group IN groups:
       LET instruction := build_instruction(group, schedule_line_ids(group))
       IF subscription(group).carry_forward_amount > 0 THEN
          add a carry-forward line for that amount and recompute instruction.net_amount
       LET tax := VAT_DETERMINE(instruction)
       IF tax is invalid THEN mark group lines FAILED; OPEN exception SUB-E-024; CONTINUE
       LET instruction.tax_amount := tax.total_tax
       LET instruction.gross_amount := instruction.net_amount + tax.total_tax
       IF instruction.gross_amount < minimum_invoice_amount THEN
          SET subscription(group).carry_forward_amount :=
              subscription(group).carry_forward_amount + instruction.gross_amount
          mark lines SKIPPED; CONTINUE
       SUBMIT instruction TO ACR WITH idempotency_key(group)
       mark lines BILLED
       IF ACR accepts THEN
          SET subscription(group).carry_forward_amount := 0
          CREATE RevenueSchedule
       ELSE mark lines READY; OPEN exception SUB-E-022
  6. LET run.total_net := SUM(accepted instruction.net_amount)
  7. LET run.total_tax := SUM(accepted instruction.tax_amount)
  8. LET run.status := COMPLETED
  9. RETURN run
```

**Errors:** SUB-E-019 duplicate run; SUB-E-020 duplicate instruction; SUB-E-021 totals; SUB-E-022 ACR
rejection; SUB-E-024 tax; SUB-E-028 master data; SUB-E-030 blocked line.

**Example:** Three ready lines for one customer with net USD 500.00, USD 300.00, and USD 200.00 and a
5% VAT rate. One grouped instruction has net USD 1,000.00, tax USD 50.00, and gross USD 1,050.00; the
run reports three billed lines and one instruction.

### 5.5 SUB-ALG-005 — Cancel and credit unused service

**Inputs:** Subscription `S`; cancellation date `C`; accepted invoice `I`; service period; approval.

**Outputs:** Cancellation result and a `CreditNoteInstruction` when a credit is due.

**Preconditions:** `S` is `ACTIVE`; immediate cancellation is approved; `I` is accepted; the cancellation
date is within the invoiced service period.

**Postconditions:** `S` is `CANCELLED`; future lines are `SKIPPED`; the credit is capped at the invoice
gross less prior credits; the credit cites a VAT response.

```text
STEPS:
  1. LET total_days := I.service_end − I.service_start + 1
  2. LET unused_days := MIN(total_days, MAX(0, I.service_end − C + 1))
  3. IF unused_days = 0 THEN
       SET S.status := CANCELLED; RETURN no credit
  4. LET net_credit := ROUND_HALF_UP(I.net_amount × unused_days / total_days, currency_scale)
  5. LET tax := VAT_DETERMINE(credit facts for net_credit)
  6. LET gross := net_credit + tax.total_tax
  7. LET available := I.gross_amount − SUM(prior credits.gross_amount)
  8. IF gross > available THEN RAISE SUB-E-023
  9. CREATE CreditNoteInstruction{CANCELLATION, net_credit, tax.total_tax, gross, SUBMITTED}
 10. SET S.status := CANCELLED
 11. FOR EACH future ScheduleLine OF S: SET status := SKIPPED
 12. PUBLISH evt.sub.subscription.cancelled
 13. RETURN credit instruction
```

**Errors:** SUB-E-011 notice; SUB-E-023 cap; SUB-E-024 tax; SUB-E-031 immutable invoice.

**Example:** Invoice net USD 1,200.00 for 2026; cancellation 2026-05-01; unused 245 of 365 days; net
credit USD 805.48; tax at 5% USD 40.27; gross USD 845.75; the subscription is cancelled and May–December
lines are skipped.

### 5.6 SUB-ALG-006 — Renew a subscription

**Inputs:** Subscription `S`; current term `T`; renewal window; uplift `u`; cap; customer status.

**Outputs:** New contract term, new schedule, renewal event, or expiry.

**Preconditions:** `S` is `ACTIVE`; the term end is reached or the renewal window is open.

**Postconditions:** A renewed subscription has a new term and schedule; an expired subscription has no
future billing.

```text
STEPS:
  1. IF a cancellation is pending for a date <= T.end THEN
       SET S.status := CANCELLED; RETURN no renewal
  2. LET customer := MDM_READ(S.customer_id)
  3. IF customer.status <> ACTIVE THEN
       OPEN exception SUB-E-028; SET S.status := EXPIRED; RETURN
  4. IF T.renewal_option = AUTO OR manual renewal is approved THEN
       LET new_start := T.end + 1 day
       LET new_price := renew_price(T.unit_price, u, T.price_cap)
       CREATE ContractTerm{term_number + 1, new_start, new_start + T.length − 1 day, new_price, ACTIVE}
       SET S.current_term_number := S.current_term_number + 1
       SET S.status := ACTIVE
       LET schedule := SUB-ALG-001(S, new term)
       PUBLISH evt.sub.subscription.renewed
       RETURN term, schedule
     ELSE
       SET S.status := EXPIRED
       RETURN expired
```

**Errors:** SUB-E-010 invalid transition; SUB-E-028 customer invalid; SUB-E-003 price missing.

**Example:** Term price USD 500.00; uplift 5.00%; new term 2027-01-01 to 2027-12-31 at USD 525.00; the
new schedule has four quarterly lines of USD 1,575.00 each (525.00 × 3), subject to the plan quantity.

### 5.7 SUB-ALG-007 — Build and hand off a revenue schedule

**Inputs:** Accepted invoice instruction `I`; service period; recognition method; account purposes;
schedule version.

**Outputs:** Approved `RevenueSchedule` and a GNL handoff reference.

**Preconditions:** `I` is `ACCEPTED`; `I.net_amount` equals the sum of its instruction lines; the
recognition dates are in an open or approved GNL period.

**Postconditions:** Lines are contiguous and sum to the invoice net; the final line absorbs the residual;
the handoff is idempotent by schedule version.

```text
STEPS:
  1. IF I.status <> ACCEPTED THEN RAISE SUB-E-025
  2. LET total_days := I.service_period_end − I.service_period_start + 1
  3. LET daily := ROUND_HALF_UP(I.net_amount / total_days, 12)
  4. LET lines := empty list
  5. LET allocated := 0
  6. FOR EACH recognition period RP IN service period:
       LET days := RP.end − RP.start + 1
       LET amount := ROUND_HALF_UP(daily × days, currency_scale(I.currency))
       LET allocated := allocated + amount
       APPEND RevenueScheduleLine{RP, amount, PLANNED} TO lines
  7. LET residual := I.net_amount − allocated
  8. SET lines[last].amount := lines[last].amount + residual
  9. IF SUM(lines.amount) <> I.net_amount THEN RAISE SUB-E-025
 10. LET schedule := RevenueSchedule{I, lines, APPROVED, hash(lines)}
 11. LET result := GNL_HANDOFF(schedule)
 12. IF result.status <> ACCEPTED THEN OPEN exception SUB-E-026; RETURN schedule
 13. SET schedule.status := HANDED_OFF; STORE result.reference
 14. RETURN schedule
```

**Errors:** SUB-E-025 schedule mismatch; SUB-E-026 handoff rejected.

**Example:** Invoice net USD 1,200.00 for 2026; daily USD 3.287671232877. January USD 101.92, February
USD 92.05, and the remaining months produce a pre-residual total of USD 1,200.01; the final December
line becomes USD 101.91, so the schedule sums to USD 1,200.00.

---

## 6. End-to-End Processes

### 6.1 SUB-PROC-001 — Plan and price setup

**Purpose:** Make a recurring offer sellable with a controlled price and revenue treatment.

**Actors:** Subscription Manager, Financial Controller.

**Trigger:** A new or revised recurring offer is approved.

**Steps:**

1. The Subscription Manager creates the billing cycle and the price list in the billing currency.
2. The Subscription Manager creates the plan and its first draft version, including the pricing model,
   tiers, and entitlements.
3. The Subscription Manager adds the effective-dated price entry for the plan version.
4. The Financial Controller reviews the price, revenue treatment, and effective date.
5. The Subscription Manager publishes the version; the content hash is stored and the prior version is
   superseded.
6. The plan becomes selectable for new subscriptions from the effective date.

**Outcome:** A published plan version with a resolvable price and a recorded revenue treatment.

**Exceptions:** A duplicate plan code, an overlapping price entry, or non-contiguous tiers blocks
publication with SUB-E-001, SUB-E-003, or SUB-E-002. A retired plan is not selectable for new business.

### 6.2 SUB-PROC-002 — Quote-to-subscription activation

**Purpose:** Convert an accepted commercial offer into a billable subscription.

**Actors:** Sales Representative, Subscription Manager, Contract Administrator, Master Data Steward.

**Trigger:** A customer accepts a recurring offer or a confirmed SAL order is received.

**Steps:**

1. The Sales Representative identifies the customer, plan, quantity, start date, and billing cycle.
2. The module reads the MDM customer and item views and records the view hash.
3. The module resolves the price from the effective price list entry and snapshots it.
4. The Contract Administrator records the contract term, renewal option, notice days, and document
   reference.
5. The Subscription Manager starts a trial when configured, or activates the subscription.
6. Activation validates the prerequisites, generates the billing schedule, and publishes
   `evt.sub.subscription.activated`.
7. The first ready schedule line becomes eligible for the next billing run.

**Outcome:** An `ACTIVE` subscription with a contract term, a schedule, a price snapshot, and a first
billing date.

**Exceptions:** An inactive customer, missing tax category, unresolved price, or missing required
document blocks activation with SUB-E-008, SUB-E-003, or SUB-E-028. A trial that is not converted expires
without billing.

### 6.3 SUB-PROC-003 — Recurring billing run

**Purpose:** Issue invoice instructions for all service periods due on a billing date, exactly once.

**Actors:** Billing Specialist, Tax Specialist, Revenue Accountant.

**Trigger:** Scheduled billing date or an authorized manual run.

**Steps:**

1. The Billing Specialist confirms the run date, grouping policy, and cut-off.
2. The module verifies that no completed run exists for the tenant and date.
3. The module selects `READY` schedule lines due on or before the date and groups them.
4. The Billing Specialist reviews exceptions for blocked customers, missing prices, or missing usage
   ratings.
5. The module requests tax from VAT for each instruction and validates the returned tax.
6. The module submits instructions to ACR with stable idempotency keys.
7. ACR issues the invoices; the module stores the invoice references and builds revenue schedules.
8. The Revenue Accountant reviews the run control totals and approves the revenue handoff.

**Outcome:** A `COMPLETED` billing run with reconciled net and tax totals and linked invoices.

**Exceptions:** A duplicate or overlapping run is rejected with SUB-E-019; a rejected instruction returns
its line to `READY` with SUB-E-022; a tax mismatch blocks the instruction with SUB-E-024; a minimum
amount carries forward.

### 6.4 SUB-PROC-004 — Mid-cycle upgrade or downgrade

**Purpose:** Change a plan or quantity during a paid period and bill or credit the difference fairly.

**Actors:** Subscription Manager, Financial Controller, Billing Specialist.

**Trigger:** An approved plan or quantity change request.

**Steps:**

1. The Subscription Manager records the target plan version or quantity and the effective date.
2. The module verifies that the change is permitted in the current status and that the target price and
   currency resolve.
3. The module calculates the proration factor and the old and new remaining amounts.
4. The Financial Controller approves a charge or credit above the configured threshold.
5. The module applies the change, creates a `SubscriptionChange`, and either adds the net to the next
   instruction or creates a credit note instruction.
6. The module regenerates only the future schedule lines.

**Outcome:** An applied change with a symmetric charge or credit and a future schedule on the new terms.

**Exceptions:** A change on a suspended or cancelled subscription is rejected with SUB-E-012; a quantity
above a hard limit is rejected with SUB-E-014; a credit above the remaining value is rejected with
SUB-E-023.

### 6.5 SUB-PROC-005 — Usage metering and rating

**Purpose:** Turn measured usage into a single rated charge per meter and period.

**Actors:** Billing Specialist, Subscription Manager, external meter.

**Trigger:** Meter readings, a usage import, or the usage cut-off.

**Steps:**

1. The module receives usage records with meter, quantity, timestamp, and external reference.
2. Duplicate references and out-of-period records are rejected; valid records become `VALIDATED`.
3. The Billing Specialist reviews exceptions and approves corrections.
4. At the cut-off, the module closes the usage period and routes late usage to the next period.
5. The module rates each meter using the plan version effective at the period start, the allowance, and
   the tiers.
6. The rated amount becomes an instruction line in the next billing run.
7. The period is locked after the final rating is billed.

**Outcome:** Final rated usage per meter, with measured, included, billable, and rated amounts.

**Exceptions:** A duplicate reference is rejected with SUB-E-016; a locked period rejects corrections with
SUB-E-017; missing tiers or no final rating blocks billing with SUB-E-018.

### 6.6 SUB-PROC-006 — Renewal cycle

**Purpose:** Continue service for another term at the correct price, or expire the subscription.

**Actors:** Subscription Manager, Sales Representative, Financial Controller.

**Trigger:** Renewal window opening or the term end.

**Steps:**

1. The module identifies subscriptions whose term ends within the renewal window.
2. Pending cancellations and inactive customers are excluded from renewal.
3. The module calculates the renewal price with the configured uplift and cap.
4. Auto-renewal creates the new term and schedule; manual renewal waits for approval.
5. The prior term is `COMPLETED`; the renewal event is published.
6. The new schedule's first line becomes ready for the next billing run.

**Outcome:** A renewed subscription with a new term and schedule, or an expired subscription with no
future billing.

**Exceptions:** A missing price, an invalid customer, or an unapproved manual renewal blocks renewal and
opens an exception with SUB-E-003, SUB-E-028, or SUB-E-010.

### 6.7 SUB-PROC-007 — Cancellation and final settlement

**Purpose:** End a subscription cleanly and settle the unused service.

**Actors:** Subscription Manager, Financial Controller, Billing Specialist.

**Trigger:** Customer cancellation request, non-renewal notice, or approved immediate termination.

**Steps:**

1. The Subscription Manager records the cancellation date and reason.
2. The module checks the notice period and whether the cancellation is at period end or immediate.
3. For period-end cancellation, the module stops renewal and cancels on the period end date.
4. For immediate cancellation, the Financial Controller approves and the module calculates the unused
   service credit.
5. The module creates a credit note instruction with the VAT response and submits it to ACR.
6. Future schedule lines are skipped; the subscription becomes `CANCELLED`; the event is published.

**Outcome:** A cancelled subscription with no future billing and a credit note for unused service when
applicable.

**Exceptions:** Insufficient notice is rejected with SUB-E-011; a credit above the available amount is
rejected with SUB-E-023; a cancellation on a suspended subscription still requires the final settlement
review.

### 6.8 SUB-PROC-008 — Dunning, suspension, and reactivation

**Purpose:** Recover overdue subscription debt while applying a consistent service policy.

**Actors:** Credit Controller, Subscription Manager, Billing Specialist.

**Trigger:** An accepted invoice becomes overdue beyond its grace period.

**Steps:**

1. The module identifies overdue invoices from ACR status and the due date.
2. After the grace period, it opens a dunning case and hands it to ACR once.
3. ACR executes the dunning process and publishes its dunning events.
4. If the invoice remains unpaid at the suspension date, the Credit Controller approves suspension.
5. The module suspends the subscription and skips future billing.
6. When ACR reports an applied payment, the module reduces or resolves the case.
7. A fully cleared balance makes the subscription eligible for reactivation; the schedule is regenerated
   from the reactivation date.

**Outcome:** A controlled dunning, suspension, and reactivation path with a complete audit trail.

**Exceptions:** A handoff for an invoice that is not overdue is rejected with SUB-E-027; a duplicate
handoff is suppressed; a partial payment leaves the case open with the reduced balance.

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: ACR, VAT, GNL, and MDM, represented by the local views in §2.2 and the
contracts in §7.2 and §7.3. Optional peers: SAL and DOC, with degraded modes in §7.7. Every external
entity used normatively has a local view in §2.2. Every event, status, error, field, and convention used
normatively is defined in this file.

SUB owns plans, plan versions, price lists, billing cycles, subscriptions, contract terms, schedule
lines, subscription changes, usage periods, usage records, rated usage, billing runs, invoice
instructions, credit note instructions, revenue schedules, dunning cases, and their audit evidence. It
does not own invoices, credit notes, tax determination, journals, deferred revenue balances, customer
or item master data, sales orders, contract files, payments, or payroll.

| Data | Owner | SUB access | SUB write behavior |
|---|---|---|---|
| Plans, prices, cycles, subscriptions, terms, schedules, usage, ratings, instructions, credits, revenue schedules, dunning cases | SUB | Read and write | SUB is the sole writer. |
| Customer, billing contact, tax registration, item, tax category, account purposes | MDM | Read-only view | Never written by SUB; snapshotted with a hash. |
| Tax rate, place of supply, tax treatment, tax evidence | VAT | Request and response | SUB stores the determination; never maintains a tax rate. |
| Customer invoice, credit note, receivable, dunning execution | ACR | Request and response, event | SUB stores references; never writes an invoice or credit note. |
| Journal, deferred revenue balance, revenue account, period | GNL | Handoff and response | SUB posts nothing; GNL posts recognition. |
| Sales order and order approval | SAL | Read-only view | Never written by SUB. |
| Contract document and signature evidence | DOC | Request and response | SUB stores the document reference and hash. |
| Payment application and cash settlement | ACR and CSB | Event | SUB consumes the applied amount. |
| Payroll, gross-to-net pay, payroll postings | PYR | None | Not in scope. |

### 7.2 Required Inbound Interfaces

#### EXT-SUB-MDM-01 — Read customer and item master data (v1.0.0)

- **Direction:** Inbound response (MDM → SUB).
- **Dependency:** Required.
- **Owner:** MDM (customer and item master).
- **Consumer:** SUB.
- **Purpose:** Supply the customer and item facts needed to validate a subscription, an invoice
  instruction, and a credit note instruction.
- **Trigger:** Subscription creation, activation, plan publication, or instruction generation.
- **Request:** `{"tenant_id": "uuid", "customer_id": "uuid", "item_ids": ["uuid"], "as_of": "2026-12-09"}`
- **Response:**

```json
{
  "customer": {
    "customer_id": "uuid",
    "legal_name": "string",
    "status": "ACTIVE",
    "currency": "USD",
    "tax_registration_number": "string",
    "billing_contact": {"name": "string", "email": "string"},
    "payment_term": "NET_30",
    "tax_category": "STANDARD",
    "hash": "hex64"
  },
  "items": [
    {
      "item_id": "uuid",
      "name": "string",
      "type": "SERVICE",
      "status": "ACTIVE",
      "unit_of_measure": "SEAT",
      "tax_category": "STANDARD",
      "revenue_account_purpose": "REVENUE",
      "deferred_revenue_account_purpose": "DEFERRED_REVENUE"
    }
  ],
  "hash": "hex64"
}
```

- **Success result:** An active customer and a billable non-stock item, with matching currency and tax
  categories, returned with a stable content hash.
- **Business errors:** SUB-E-028 customer or item invalid; SUB-E-029 currency or unit mismatch.
- **Idempotency:** The key is tenant, customer, item set, and as-of date; a replay returns the same view
  and hash.
- **Timing:** Before activation and before every instruction.
- **Standalone stub:** A manual customer and item import with the same fields, a stored hash, and an
  explicit `DEGRADED` marker.
- **Data ownership:** MDM owns the master data; SUB stores a snapshot and hash as evidence and never
  writes master data.
- **Conformance scenarios:**
  1. An active customer with a `SERVICE` item returns the view and hash; the subscription stores both.
  2. A `BLOCKED` customer returns a rejection that SUB reports as SUB-E-028.
  3. A replay for the same as-of date returns the identical hash and creates no new snapshot.

#### EXT-SUB-SAL-01 — Consume the initial sales order (v1.0.0)

- **Direction:** Inbound response (SAL → SUB).
- **Dependency:** Optional.
- **Owner:** SAL.
- **Consumer:** SUB.
- **Purpose:** Supply the confirmed sales order context for a subscription created from an order.
- **Trigger:** Subscription creation from a confirmed order.
- **Request:** `{"tenant_id": "uuid", "sales_order_id": "uuid", "customer_id": "uuid"}`
- **Response:** `{"sales_order_id": "uuid", "status": "CONFIRMED", "customer_id": "uuid", "currency": "USD", "lines": [{"item_id": "uuid", "quantity": "10.0000", "unit_price": "30.00"}], "net_amount": "300.00", "requested_start_date": "2026-01-01", "contract_reference": "string"}`
- **Success result:** A confirmed order for the same customer that matches the subscription currency and
  plan.
- **Business errors:** SUB-E-028 customer mismatch; SUB-E-029 currency mismatch.
- **Idempotency:** The key is the sales order identifier; a replay returns the same order snapshot.
- **Timing:** Before subscription creation or at the first activation.
- **Standalone stub:** A manual order register containing the same fields and a `MANUAL` source marker.
- **Data ownership:** SAL owns the order; SUB stores the reference and a snapshot of the lines used.
- **Conformance scenarios:**
  1. A confirmed order for the same customer creates a subscription with the order reference recorded.
  2. An order for a different customer is rejected with SUB-E-028.
  3. With SAL absent, a manual subscription is created with no order reference and a visible degraded
     marker.

### 7.3 Provided Outbound Interfaces

#### EXT-SUB-ACR-01 — Submit an invoice instruction (v1.0.0)

- **Direction:** Outbound request/response (SUB → ACR).
- **Dependency:** Required.
- **Owner:** SUB (instruction); ACR (invoice).
- **Consumer:** ACR.
- **Purpose:** Request the issuance of a customer invoice for one or more subscription service periods.
- **Trigger:** A ready schedule line selected by a billing run, or an approved manual instruction.
- **Request:**

```json
{
  "invoice_instruction_id": "uuid",
  "idempotency_key": "sub:tenant:subscription:line:version",
  "subscription_id": "uuid",
  "customer_id": "uuid",
  "currency": "USD",
  "service_period_start": "2026-01-01",
  "service_period_end": "2026-01-31",
  "lines": [
    {
      "item_id": "uuid",
      "description": "Business plan - January 2026",
      "quantity": "1.0000",
      "unit_price": "500.00",
      "net_amount": "500.00",
      "tax_category": "STANDARD",
      "service_period_start": "2026-01-01",
      "service_period_end": "2026-01-31",
      "revenue_account_purpose": "REVENUE",
      "deferred_revenue_account_purpose": "DEFERRED_REVENUE"
    }
  ],
  "net_amount": "500.00",
  "tax_amount": "25.00",
  "gross_amount": "525.00",
  "tax_response_ref": "vat:uuid",
  "due_date": "2026-01-31",
  "contract_reference": "string"
}
```

- **Response:** `{"status": "ACCEPTED", "invoice_id": "uuid", "document_number": "INV-2026-000123", "posted_at": "datetime"}` or `{"status": "REJECTED", "reason_code": "string", "reason": "string"}`
- **Success result:** ACR issues the invoice, posts its journal, and returns the invoice identifier and
  document number.
- **Business errors:** SUB-E-020 duplicate instruction; SUB-E-021 totals do not reconcile; SUB-E-022 ACR
  business rejection; SUB-E-028 customer or item invalid.
- **Idempotency:** The key is the invoice instruction identifier and version; a replay returns the
  original invoice and does not create a second receivable.
- **Timing:** Synchronously during the billing run, before the run is reported complete.
- **Standalone stub:** A deterministic invoice register that accepts a reconciled instruction, returns a
  stub invoice identifier, rejects duplicates and blocked customers, and marks the result `DEGRADED`.
- **Data ownership:** ACR owns the invoice, its number, its receivable, and its journal; SUB stores the
  invoice reference and the submitted instruction.
- **Conformance scenarios:**
  1. A reconciled instruction for USD 525.00 is accepted with an invoice identifier.
  2. A replay of the same key returns the same invoice identifier and no second invoice.
  3. A blocked customer returns a rejection that SUB records as SUB-E-022 and returns the line to
     `READY`.

#### EXT-SUB-ACR-02 — Submit a credit note instruction (v1.0.0)

- **Direction:** Outbound request/response (SUB → ACR).
- **Dependency:** Required.
- **Owner:** SUB (instruction); ACR (credit note).
- **Consumer:** ACR.
- **Purpose:** Request a credit note for unused service, a downgrade, a billing error, or approved
  goodwill.
- **Trigger:** Accepted cancellation, downgrade, correction, or goodwill decision.
- **Request:**

```json
{
  "credit_note_instruction_id": "uuid",
  "idempotency_key": "sub:tenant:credit:version",
  "invoice_instruction_id": "uuid",
  "acr_invoice_id": "uuid",
  "reason": "CANCELLATION",
  "currency": "USD",
  "net_amount": "805.48",
  "tax_amount": "40.27",
  "gross_amount": "845.75",
  "tax_response_ref": "vat:uuid",
  "service_period": {"start": "2026-01-01", "end": "2026-12-31"}
}
```

- **Response:** `{"status": "ACCEPTED", "credit_note_id": "uuid", "document_number": "CN-2026-000045"}` or `{"status": "REJECTED", "reason": "string"}`
- **Success result:** ACR issues the credit note and reduces the receivable and the deferred revenue.
- **Business errors:** SUB-E-023 credit above the available amount; SUB-E-024 tax mismatch; SUB-E-031
  invoice immutable or already credited.
- **Idempotency:** The key is the credit note instruction identifier; a replay returns the original credit
  note.
- **Timing:** After cancellation or correction approval, before the next billing run.
- **Standalone stub:** A deterministic credit register with the same fields and duplicate protection.
- **Data ownership:** ACR owns the credit note, its number, and its journal; SUB stores the reference and
  the reason.
- **Conformance scenarios:**
  1. A credit of USD 845.75 against an invoice of USD 1,260.00 is accepted.
  2. A replay returns the same credit note and does not reduce the receivable twice.
  3. A credit above the remaining invoice gross is rejected with SUB-E-023.

#### EXT-SUB-ACR-03 — Hand off a dunning case (v1.0.0)

- **Direction:** Outbound request/response (SUB → ACR).
- **Dependency:** Optional; without it SUB applies its own suspension policy but issues no dunning.
- **Owner:** SUB (case); ACR (dunning execution).
- **Consumer:** ACR.
- **Purpose:** Refer an overdue subscription invoice for collections with the grace and suspension dates.
- **Trigger:** An accepted invoice remains unpaid after its due date and grace period.
- **Request:** `{"dunning_case_id": "uuid", "subscription_id": "uuid", "customer_id": "uuid", "acr_invoice_id": "uuid", "currency": "USD", "overdue_amount": "840.00", "due_date": "2026-02-01", "grace_days": 15, "suspension_date": "2026-03-04"}`
- **Response:** `{"status": "ACCEPTED", "dunning_reference": "string"}` or `{"status": "REJECTED", "reason": "string"}`
- **Success result:** ACR owns the dunning process and returns a reference; SUB tracks the case and the
  suspension date.
- **Business errors:** SUB-E-027 invoice not overdue, already handed off, or no grace period configured.
- **Idempotency:** The key is the dunning case identifier; a replay returns the original reference.
- **Timing:** After the grace period and before the suspension date.
- **Standalone stub:** A dunning register that records the case and returns a stub reference with a
  `DEGRADED` marker.
- **Data ownership:** ACR owns dunning letters, contact, and collection activity; SUB owns the case, the
  suspension date, and the subscription decision.
- **Conformance scenarios:**
  1. A case for an invoice 16 days overdue with a 15-day grace period is accepted.
  2. A duplicate handoff for the same case returns the original reference and is not executed twice.
  3. An invoice paid before handoff produces no case and no request.

#### EXT-SUB-VAT-01 — Determine tax for an instruction (v1.0.0)

- **Direction:** Outbound request/response (SUB → VAT).
- **Dependency:** Required.
- **Owner:** VAT (determination); SUB (supply facts).
- **Consumer:** VAT.
- **Purpose:** Obtain the tax treatment, rate, taxable amount, tax amount, and evidence reference for an
  invoice or credit note instruction.
- **Trigger:** Instruction generation or credit note creation.
- **Request:**

```json
{
  "request_id": "uuid",
  "transaction_type": "SALE",
  "customer_country": "AE",
  "customer_tax_registration": "string",
  "tax_category": "STANDARD",
  "supply_date": "2026-01-01",
  "currency": "USD",
  "net_amount": "500.00",
  "lines": [
    {"item_id": "uuid", "tax_category": "STANDARD", "net_amount": "500.00"}
  ]
}
```

- **Response:**

```json
{
  "response_ref": "vat:uuid",
  "treatment_code": "STANDARD",
  "lines": [
    {
      "tax_category": "STANDARD",
      "rate": "0.050000",
      "taxable_amount": "500.00",
      "tax_amount": "25.00"
    }
  ],
  "total_tax": "25.00",
  "exemption_reason": null,
  "hash": "hex64"
}
```

- **Success result:** A determination whose tax lines reconcile to the supplied net within the configured
  tolerance.
- **Business errors:** SUB-E-024 missing or mismatched determination; SUB-E-029 currency mismatch.
- **Idempotency:** The key is the request identifier; a replay returns the same determination and hash.
- **Timing:** Before the instruction is submitted to ACR.
- **Standalone stub:** A manual tax table keyed by tax category and country, with a stored response
  reference and a `DEGRADED` marker; production use requires Financial Controller approval.
- **Data ownership:** VAT owns rates, treatment, place of supply, and tax evidence; SUB stores the
  determination and applies it without modification.
- **Conformance scenarios:**
  1. A USD 500.00 standard-rated supply returns USD 25.00 tax at 5.0000%.
  2. A returned tax of USD 30.00 against an expected USD 25.00 is rejected with SUB-E-024.
  3. A zero-rated supply returns a zero tax line, a treatment code, and an exemption reason.

#### EXT-SUB-GNL-01 — Hand off a revenue schedule (v1.0.0)

- **Direction:** Outbound request/response (SUB → GNL).
- **Dependency:** Required.
- **Owner:** SUB (schedule); GNL (recognition journals and deferred balance).
- **Consumer:** GNL.
- **Purpose:** Hand the approved deferred revenue and revenue recognition schedule to the ledger owner.
- **Trigger:** Revenue schedule approval, before the revenue close.
- **Request:**

```json
{
  "revenue_schedule_id": "uuid",
  "schedule_version": 1,
  "invoice_instruction_id": "uuid",
  "acr_invoice_id": "uuid",
  "currency": "USD",
  "total_amount": "1200.00",
  "service_period": {"start": "2026-01-01", "end": "2026-12-31"},
  "recognition_method": "DAILY",
  "lines": [
    {"recognition_date": "2026-01-31", "period_start": "2026-01-01", "period_end": "2026-01-31", "amount": "101.92", "deferred_account_purpose": "DEFERRED_REVENUE", "revenue_account_purpose": "REVENUE"}
  ],
  "content_hash": "hex64"
}
```

- **Response:** `{"status": "ACCEPTED", "gnl_schedule_ref": "string", "period_status": "OPEN"}` or
  `{"status": "REJECTED", "reason": "PERIOD_CLOSED" | "UNKNOWN_ACCOUNT_PURPOSE" | "DUPLICATE_VERSION"}`
- **Success result:** GNL accepts the schedule, stores the version, and recognizes revenue in its own
  journals.
- **Business errors:** SUB-E-025 schedule mismatch; SUB-E-026 handoff rejected.
- **Idempotency:** The key is the revenue schedule identifier and version; a replay returns the original
  GNL reference and posts nothing twice.
- **Timing:** After invoice acceptance and revenue approval, on or before the recognition date.
- **Standalone stub:** A schedule register that accepts a reconciled schedule, rejects a closed period
  and an unknown account purpose, and returns a deterministic reference.
- **Data ownership:** GNL owns journals, deferred revenue balances, revenue accounts, and periods; SUB
  owns the schedule and stores the GNL reference.
- **Conformance scenarios:**
  1. A schedule of USD 1,200.00 with twelve lines is accepted and the reference is stored.
  2. A replay of the same version returns the same reference and creates no second recognition.
  3. A closed GNL period is rejected with SUB-E-026 and the Revenue Accountant routes the schedule to
     the next open period.

#### EXT-SUB-DOC-01 — Register a contract document (v1.0.0)

- **Direction:** Outbound request/response (SUB → DOC).
- **Dependency:** Optional; a manual document reference register is the fallback.
- **Owner:** DOC (document and signature evidence); SUB (reference).
- **Consumer:** DOC.
- **Purpose:** Register the signed contract, its version, and its content hash for the subscription term.
- **Trigger:** Contract term recording or amendment.
- **Request:** `{"document_type": "SUBSCRIPTION_CONTRACT", "subscription_id": "uuid", "customer_id": "uuid", "external_reference": "string", "signed_at": "datetime", "retention_class": "CONTRACT_10Y"}`
- **Response:** `{"document_id": "uuid", "version": 1, "status": "REGISTERED", "content_hash": "hex64"}`
- **Success result:** DOC stores the document and returns the identifier, version, and hash; SUB records
  the reference on the contract term.
- **Business errors:** SUB-E-028 customer or document mismatch; SUB-E-008 missing required document.
- **Idempotency:** The key is the external reference and content hash; a replay returns the same document
  identifier and version.
- **Timing:** At contract recording, before activation when the document is required.
- **Standalone stub:** A manual document register with the same fields and a stored hash.
- **Data ownership:** DOC owns the document file, signature evidence, and retention; SUB stores the
  reference, version, and hash.
- **Conformance scenarios:**
  1. A signed contract is registered and the reference is stored on the term.
  2. A replay with the same hash returns the same document identifier.
  3. A required document that is absent blocks activation with SUB-E-008.

---

### 7.4 Published Events

All events carry `tenant_id`, `event_id`, `event_version`, `occurred_at`, `key`, and `payload`. The
ordering key is the subscription identifier unless stated otherwise. Publishing is idempotent by
`event_id`, which is derived from the business key and version.

| Event | Version | Trigger | Payload | Ordering key | Consumers |
|---|---|---|---|---|---|
| `evt.sub.subscription.activated` | 1.0.0 | A subscription becomes `ACTIVE`. | subscription, customer, plan version, start, currency, quantity, schedule version | subscription_id | ACR, GNL, SAL, audit |
| `evt.sub.subscription.changed` | 1.0.0 | A plan, quantity, term, or schedule change is applied. | subscription, change type, effective date, old and new plan or quantity, factor, net | subscription_id | ACR, GNL, audit |
| `evt.sub.subscription.suspended` | 1.0.0 | A subscription becomes `SUSPENDED`. | subscription, customer, reason, effective date, skipped lines | subscription_id | ACR, audit |
| `evt.sub.subscription.cancelled` | 1.0.0 | A subscription becomes `CANCELLED`. | subscription, customer, cancellation date, reason, credit reference | subscription_id | ACR, GNL, audit |
| `evt.sub.subscription.renewed` | 1.0.0 | A new contract term is created. | subscription, term number, term dates, price, schedule version | subscription_id | ACR, GNL, SAL, audit |
| `evt.sub.invoice.requested` | 1.0.0 | An invoice instruction is submitted to ACR. | instruction, subscription, customer, currency, net, tax, gross, service period, idempotency key | subscription_id | ACR, audit |
| `evt.sub.credit_note.requested` | 1.0.0 | A credit note instruction is submitted to ACR. | credit instruction, invoice, reason, currency, net, tax, gross | subscription_id | ACR, audit |
| `evt.sub.usage.rated` | 1.0.0 | A usage period is rated. | subscription, period, meter, measured, included, billable, amount, rating version | subscription_id | ACR, audit |
| `evt.sub.revenue.scheduled` | 1.0.0 | A revenue schedule is approved for handoff. | schedule, invoice, currency, total, service period, line count, content hash | subscription_id | GNL, audit |
| `evt.sub.dunning.requested` | 1.0.0 | A dunning case is handed to ACR. | case, subscription, invoice, overdue amount, due date, grace days, suspension date | subscription_id | ACR, audit |

Duplicate publication returns the original `event_id`; a consumer that already processed the event
acknowledges it without a second business effect.

### 7.5 Consumed Events

| Event | Source | Reaction | Duplicate and ordering behavior |
|---|---|---|---|
| `evt.acr.invoice.posted` | ACR | Confirm the instruction, store the invoice reference, and trigger the revenue schedule. | Duplicate by invoice reference is ignored; an out-of-order event for an unknown instruction is held for the reconciliation report. |
| `evt.acr.credit_note.posted` | ACR | Confirm the credit note, reduce the deferred revenue, and close the credit instruction. | Duplicate by credit reference is ignored; a credit for an unknown instruction is quarantined. |
| `evt.acr.receipt.applied` | ACR | Reduce or resolve the dunning case and make a suspended subscription eligible for reactivation. | Duplicate by receipt and invoice reference is ignored; a partial payment after a full payment is treated as an over-application and reviewed. |
| `evt.acr.dunning.issued` | ACR | Record the dunning level and date on the case. | Duplicate by dunning reference is ignored; an event for a closed case is recorded without reopening it. |
| `evt.sal.order.confirmed` | SAL | Create or update the subscription draft with the order reference. | Duplicate by order identifier is ignored; an event that arrives before the customer view is retried. |
| `evt.mdm.customer.changed` | MDM | Refresh the customer view for future instructions; never rewrite historical snapshots. | Duplicate by version is ignored; an older version does not overwrite a newer one. |
| `evt.mdm.item.changed` | MDM | Refresh the item view for future plans and instructions; never rewrite history. | Duplicate by version is ignored; a retired item blocks new plan use. |
| `evt.doc.document.registered` | DOC | Confirm the contract document reference and hash on the term. | Duplicate by document and version is ignored; a superseded version does not replace the signed reference. |
| `evt.vat.rate.published` | VAT | Mark affected tax determinations for review; SUB never applies the rate directly. | Duplicate by rate version is ignored; a later effective date does not change prior instructions. |
| `evt.gnl.period.status_changed` | GNL | Route a pending revenue handoff to the next open period when the target period closes. | Duplicate by period and status is ignored; an unknown period is held for reconciliation. |

An event with an unknown type, an unknown tenant, or a payload that fails validation is quarantined and
never applied to a subscription, instruction, or schedule. A quarantined event is visible on the
subscription audit report until it is resolved.

### 7.6 General Ledger Posting Contract

**SUB posts no journals and owns no journal entry.** It owns no ledger account, posting template,
accounting period, or deferred revenue balance. It supplies business amounts and account purposes; ACR
posts the customer invoice and credit note, and GNL posts deferred revenue and revenue recognition. The
ACR and GNL handoff is defined below so that both sides can be built and tested independently.

| Business event | Posting module | Debit purpose | Credit purpose | Amount basis | Timing |
|---|---|---|---|---|---|
| Subscription invoice accepted | ACR | `RECEIVABLE` | `DEFERRED_REVENUE` | Instruction net | At invoice issue |
| Subscription invoice accepted | ACR | `RECEIVABLE` | `TAX_PAYABLE` | VAT-determined tax | At invoice issue |
| Credit note accepted | ACR | `DEFERRED_REVENUE` | `RECEIVABLE` | Credit net | At credit issue |
| Credit note accepted | ACR | `TAX_PAYABLE` | `RECEIVABLE` | Credit tax | At credit issue |
| Revenue recognition line | GNL | `DEFERRED_REVENUE` | `REVENUE` | Schedule line amount | On the recognition date |
| Invoice or credit reversal | ACR | Reverse the original lines | Reverse the original lines | Original amounts | At reversal |

**Handoff rules.**

1. **Invoice.** The ACR invoice instruction carries `net_amount`, `tax_amount`, `gross_amount`,
   `revenue_account_purpose`, and `deferred_revenue_account_purpose`. ACR must post the invoice with the
   net credited to the deferred revenue purpose, not directly to revenue, so that revenue is recognized
   only through the GNL schedule.
2. **Credit note.** A credit note reduces deferred revenue and tax payable and reduces the receivable.
   SUB never issues a credit that exceeds the referenced invoice gross less prior credits.
3. **Revenue schedule.** Each GNL schedule line posts one recognition entry on its recognition date.
   The sum of schedule lines equals the invoice net; the final line carries the rounding residual.
4. **Account purposes.** The local purposes are `RECEIVABLE`, `DEFERRED_REVENUE`, `REVENUE`, and
   `TAX_PAYABLE`. GNL maps a purpose to a ledger account; SUB never supplies an account number.
5. **Dimensions.** SUB supplies no accounting dimensions. ACR and GNL derive the legal entity, cost
   centre, and any other dimension from their own configuration and the customer or item.
6. **Periods.** A recognition date must fall in an `Open` GNL period. If the period is closed, GNL
   rejects the handoff with SUB-E-026 and the Revenue Accountant moves the start to the next open period
   with approval; SUB does not backdate a recognition without that approval.
7. **Reversal.** If ACR reverses an invoice, SUB cancels the unposted revenue schedule lines and
   requests a new schedule for any remaining service. GNL reverses only the entries it posted.
8. **Rounding.** Invoice and credit totals are exact sums of their lines and VAT determination. The
   revenue schedule absorbs its own residual in the final line, so no rounding difference is passed to
   GNL.
9. **Idempotency.** The ACR `idempotency_key` is the instruction's stable key built from the tenant, the
   subscription, the ordered schedule lines, and their versions. The GNL `source_event_id` is the revenue
   schedule identifier and version. A replay returns the original reference and posts nothing twice.
10. **Rejection.** An ACR rejection creates no receivable and no revenue schedule. A GNL rejection leaves
    the schedule in `APPROVED` or `FAILED`, creates an exception, and posts nothing.

### 7.7 Standalone and Degraded Modes

| Missing peer | Degraded mode | Retained data | Production permission |
|---|---|---|---|
| ACR | Stub invoice and credit register with deterministic references; no receivable or statutory document is created. | Instruction, stub reference, and `DEGRADED` marker. | Development and acceptance only; statutory invoicing requires ACR. |
| VAT | Manual tax table approved by the Tax Specialist; blocked when no table exists. | Supply facts, manual determination, and approval reference. | Allowed only with Tax Specialist and Financial Controller approval. |
| GNL | Revenue schedule export and manual recognition by the ledger team. | Approved schedule, line detail, and hash. | Allowed; recognition is posted outside SUB by GNL. |
| MDM | Manual customer and item import with a stored hash. | Imported view, hash, and `DEGRADED` marker. | Allowed for a single entity with Master Data Steward approval. |
| SAL | Manual subscription entry with no order reference. | Order reference absent and visible. | Allowed. |
| DOC | Manual document reference register with a hash. | Reference, version, and hash. | Allowed; a required document is verified manually. |
| ACR dunning | No dunning letters; SUB applies the configured suspension date and records the case. | Case, overdue amount, and suspension date. | Allowed; collections are handled outside SUB. |

A degraded mode is visible on every affected result, instruction, revenue schedule, and audit entry.
SUB never presents a stub invoice, a manual tax determination, or a manual master-data import as a
normal peer-confirmed result.

### 7.8 Contract Test Scenarios

1. **Plan publication:** a USD 500.00 monthly plan with contiguous tiers publishes, supersedes version
   1, and stores a content hash.
2. **Schedule generation:** a 14-month quarterly term starting 2026-01-01 produces five lines ending
   2027-02-28, with the last two-month line billed at USD 620.00.
3. **Short first period:** a monthly USD 310.00 plan starting 2026-01-16 bills USD 160.00 for the
   16-day first period.
4. **Upgrade:** old USD 310.00 to new USD 620.00 with 16 of 31 days remaining creates a USD 160.00
   charge; the reverse creates a USD 160.00 credit.
5. **Quantity change:** 10 to 15 seats at USD 30.00 with 16 of 31 days remaining creates USD 77.42.
6. **Usage rating:** 6,200 units with a 1,000-unit allowance rates to USD 92.00.
7. **Billing run idempotency:** a replay of the same schedule line and version returns the original
   instruction and no second invoice.
8. **Cancellation credit:** an annual USD 1,200.00 net invoice cancelled on 2026-05-01 credits USD
   805.48 net, USD 40.27 tax, and USD 845.75 gross.
9. **Revenue schedule:** an annual USD 1,200.00 net invoice produces January revenue of USD 101.92 and a
   final line of USD 101.91, summing to USD 1,200.00.
10. **Dunning:** an invoice due 2026-02-01 with a 15-day grace period and a 16-day suspension delay is
    handed off on 2026-02-17 with a suspension date of 2026-03-04, and a replay creates no second case.

---

## 8. Reports and Inquiries

| ID | Report | Grain | Parameters | Key columns | Reconciliation purpose |
|---|---|---|---|---|---|
| SUB-RPT-001 | Active subscription register | One row per subscription | As-of date, customer, plan, status, currency | Subscription, customer, plan version, quantity, price, start, end, status, MRR | Proves the active portfolio and its recurring value. |
| SUB-RPT-002 | Billing schedule forecast | One row per schedule line | Date range, customer, plan, status | Subscription, period, planned billing date, amount, currency, status | Projects billing and detects schedule gaps. |
| SUB-RPT-003 | Billing run control | One row per run | Run date, status, currency | Run, lines selected, instructions, rejected, skipped, net, tax, gross | Reconciles the run to instructions and exceptions. |
| SUB-RPT-004 | Invoice instruction register | One row per instruction | Period, customer, status, currency | Instruction, subscription, invoice, service period, net, tax, gross, due date, status | Reconciles SUB instructions to ACR invoices. |
| SUB-RPT-005 | Credit note register | One row per credit instruction | Period, customer, reason, status | Credit, invoice, reason, net, tax, gross, status | Reconciles credits to ACR credit notes and deferred revenue. |
| SUB-RPT-006 | Usage and rating reconciliation | One row per subscription and meter | Period, meter, status | Measured, included, billable, rating method, amount, rating version | Reconciles rated usage to usage records and invoice lines. |
| SUB-RPT-007 | Proration register | One row per subscription change | Period, change type, approver | Change, effective date, factor, old and new price, charge, credit, approval | Explains every mid-cycle adjustment. |
| SUB-RPT-008 | Recurring revenue movement | One row per subscription and month | Period, customer, plan | Opening MRR, new, upgrade, downgrade, churn, renewal, closing MRR | Explains the change in recurring revenue. |
| SUB-RPT-009 | Renewal and churn register | One row per term end or cancellation | Period, plan, reason | Subscription, term end, renewal outcome, price uplift, cancellation reason, notice days | Tracks renewal rate and churn causes. |
| SUB-RPT-010 | Deferred revenue and recognition | One row per revenue schedule line | Period, customer, status | Invoice, schedule, recognition date, amount, deferred balance, GNL reference | Reconciles deferred revenue and recognized revenue to GNL. |
| SUB-RPT-011 | Dunning and suspension register | One row per dunning case | Period, customer, status | Invoice, overdue amount, days overdue, grace, suspension date, status, payment | Reconciles collections handoff and service suspension. |
| SUB-RPT-012 | Subscription audit and evidence index | One row per audited change | Period, object type, actor | Object, change type, actor, role, reason, effective date, approval, hash | Supports audit sampling and reconstruction. |

### 8.1 Report Rules

1. Every report is filtered by `tenant_id` and shows the period, currency, and status basis.
2. A report total reconciles to the underlying instructions, schedule lines, ratings, or revenue lines;
   a difference above USD 0.01 opens an exception with SUB-E-025.
3. A historical report uses the subscription, plan, price, and customer snapshot effective for the
   reported period, not the current master data.
4. A report that includes a customer tax registration or billing contact applies the configured masking
   for users who are not authorized to see it.
5. Reports never calculate a tax amount independently; tax columns come from the VAT determination.
6. The recurring revenue movement report uses the definition of MRR stated in Appendix B and shows the
   bridge from opening to closing MRR.
7. Every report row drills down to the subscription, instruction, schedule line, rating, or revenue line
   that produced it; a row without a source record is an error.
8. Typical recipients: SUB-RPT-001, SUB-RPT-008, and SUB-RPT-009 to the Subscription Manager and the
   Financial Controller; SUB-RPT-003, SUB-RPT-004, and SUB-RPT-005 to the Billing Specialist and the
   Financial Controller; SUB-RPT-006 and SUB-RPT-010 to the Revenue Accountant and the Internal Auditor;
   SUB-RPT-011 to the Credit Controller; SUB-RPT-012 to the Internal Auditor.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Activity | May prepare | May approve | May execute | May audit |
|---|---|---|---|---|
| Plan and price publication | Subscription Manager | Financial Controller | Subscription Manager | Internal Auditor |
| Subscription activation | Sales Representative | Subscription Manager | Subscription Manager | Internal Auditor |
| Plan or quantity change | Subscription Manager | Financial Controller above threshold | Subscription Manager | Internal Auditor |
| Cancellation and credit note | Billing Specialist | Financial Controller | Billing Specialist | Internal Auditor |
| Usage correction and rating | Billing Specialist | Subscription Manager | Billing Specialist | Internal Auditor |
| Billing run | Billing Specialist | Subscription Manager | Billing Specialist | Internal Auditor |
| Revenue schedule and handoff | Revenue Accountant | Financial Controller | Revenue Accountant | Internal Auditor |
| Dunning and suspension | Credit Controller | Financial Controller | Credit Controller | Internal Auditor |

No actor may both prepare and approve a plan price, a material credit, a manual tax determination, or a
revenue schedule. The actor who approves an immediate cancellation may not also issue the credit note
without a second review.

### 9.2 Approval Matrix

| Item | Subscription Manager | Financial Controller | Credit Controller | Tax Specialist |
|---|---|---|---|---|
| New plan or price | Required | Required | Not required | Advisory |
| Standard activation | Required | Not required | Not required | Not required |
| Non-standard discount | Required | Required above threshold | Not required | Not required |
| Plan change with charge or credit | Required | Required above threshold | Not required | Not required |
| Immediate cancellation and credit | Required | Required | Advisory | Not required |
| Usage correction above tolerance | Required | Advisory | Not required | Not required |
| Revenue schedule exception | Required | Required | Not required | Not required |
| Manual tax determination | Required | Required | Not required | Required |
| Dunning handoff and suspension | Required | Advisory | Required | Not required |

Thresholds are configuration parameters and are effective-dated. Delegation is recorded with the
delegating and delegated roles and an expiry date.

### 9.3 Audit Trail

Every plan, price list, billing cycle, subscription, contract term, subscription change, schedule line,
usage period, usage record, rating, billing run, invoice instruction, credit note instruction, dunning
case, and revenue schedule records the actor, role, timestamp, tenant, object, prior and new state,
reason, effective date, approval reference, source, and evidence hash. The trail is append-only.
Billed, cancelled, renewed, handed-off, and purged records retain their audit evidence; corrections
create new versions rather than overwriting history.

### 9.4 Reconciliation and Period Controls

1. **Billing:** every `COMPLETED` billing run reconciles selected lines, instructions, rejected
   instructions, skipped lines, and net and tax totals.
2. **Instructions:** every accepted instruction reconciles to the ACR invoice reference, net, tax, and
   gross; an instruction without an invoice is an open item.
3. **Credits:** every credit note reconciles to the referenced invoice and the remaining gross; the sum
   of credits never exceeds the invoice.
4. **Usage:** rated quantity reconciles to validated usage records plus corrections; rated amount
   reconciles to the instruction line.
5. **Revenue:** invoice net equals schedule total; recognized to date plus deferred balance equals the
   invoice net; GNL reference exists for every handed-off schedule.
6. **Period control:** a billing period closes after the run is complete and all exceptions are resolved.
   A correction in a closed billing period is routed to the next open period; SUB records the exception
   and posts nothing.
7. **Tolerance:** a reconciliation difference at or below USD 0.01 is reported as a rounding item; a
   difference above the tolerance opens an exception with an owner and a due date.

### 9.5 Compliance and Retention

| Record | Retention | Legal hold | Notes |
|---|---|---|---|
| Plan, plan version, price list, billing cycle | Life of the plan plus the configured retention period | Yes | Supports reconstruction of billed prices. |
| Subscription, contract term, change record | Configured retention period, not less than the statutory period | Yes | Includes approvals, reasons, and effective dates. |
| Billing schedule and invoice instruction | Configured retention period | Yes | Includes rejected and cancelled instructions. |
| Credit note instruction | Configured retention period | Yes | Includes the referenced invoice and reason. |
| Usage record and rating | Configured retention period | Yes | Includes corrections and rating versions. |
| Revenue schedule and GNL reference | Configured retention period | Yes | Supports revenue reconstruction and audit. |
| Dunning case and suspension evidence | Configured retention period | Yes | Includes payment and resolution references. |
| Audit trail and evidence hash | Configured retention period | Yes | Append-only; retained after purge of the business record. |

Retention is configuration by record type and jurisdiction. A legal hold overrides purge for every
record in its scope. Financial evidence for an open invoice, credit, dunning case, or revenue line is
never purged.

---

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Scope | Business effect |
|---|---|---|---|---|---|
| SUB-CFG-001 | Default billing cycle | enum(MONTHLY/QUARTERLY/SEMI_ANNUAL/ANNUAL) | MONTHLY | Tenant | Cycle assigned to a new plan when none is chosen. |
| SUB-CFG-002 | Default anchor day | integer | 1 | Tenant | Day of the month on which service periods start. |
| SUB-CFG-003 | Billing lead days | integer | 0 | Tenant | Days before the period start on which billing becomes ready. |
| SUB-CFG-004 | Proration day-count basis | enum(ACTUAL_DAYS/THIRTY_DAY) | ACTUAL_DAYS | Tenant | Determines the days used in a proration factor. |
| SUB-CFG-005 | Proration rounding mode | enum(HALF_UP/HALF_EVEN) | HALF_UP | Tenant | Rounding of prorated amounts. |
| SUB-CFG-006 | Default trial days | integer | 14 | Plan | Trial length when the plan does not override it. |
| SUB-CFG-007 | Trial availability | enum(ONE_PER_CUSTOMER_PLAN/ONE_PER_CUSTOMER/UNLIMITED) | ONE_PER_CUSTOMER_PLAN | Tenant | Prevents repeated free trials. |
| SUB-CFG-008 | Grace period days | integer | 15 | Tenant | Days after the due date before dunning and suspension. |
| SUB-CFG-009 | Suspension policy | enum(END_OF_PERIOD/IMMEDIATE) | END_OF_PERIOD | Tenant | Whether suspension stops service at once or at period end. |
| SUB-CFG-010 | Reactivation fee | money | USD 0.00 | Plan | One-time fee added on reactivation. |
| SUB-CFG-011 | Default notice period days | integer | 30 | Plan | Minimum notice for cancellation at period end. |
| SUB-CFG-012 | Cancellation basis | enum(END_OF_PERIOD/IMMEDIATE) | END_OF_PERIOD | Tenant | Default cancellation behaviour. |
| SUB-CFG-013 | Renewal window days | integer | 60 | Tenant | Days before term end in which renewal is prepared. |
| SUB-CFG-014 | Auto-renew default | bool | true | Plan | Whether a new term renews without manual approval. |
| SUB-CFG-015 | Renewal uplift rate | percentage | 0.00 | Plan | Price increase applied at renewal. |
| SUB-CFG-016 | Renewal price cap | money | null | Contract | Maximum renewal price when the contract sets one. |
| SUB-CFG-017 | Usage rating method | enum(GRADUATED/VOLUME/FLAT) | GRADUATED | Plan | How tiers apply to billable usage. |
| SUB-CFG-018 | Default included allowance | decimal | 0 | Plan | Meter allowance before overage applies. |
| SUB-CFG-019 | Usage cut-off offset days | integer | 5 | Tenant | Days after period end before usage closes. |
| SUB-CFG-020 | Invoice timing | enum(ADVANCE/ARREARS) | ADVANCE | Plan | Whether a period is billed before or after service. |
| SUB-CFG-021 | Invoice grouping | enum(ONE_PER_SUBSCRIPTION/ONE_PER_SCHEDULE_LINE) | ONE_PER_SUBSCRIPTION | Tenant | Whether a subscription's due lines for one service period are billed on one instruction or one per line. |
| SUB-CFG-022 | Minimum invoice amount | money | USD 0.00 | Tenant | Amount below which billing is carried forward. |
| SUB-CFG-023 | Billing retry limit | integer | 3 | Tenant | Attempts before a line becomes `FAILED`. |
| SUB-CFG-024 | Tax determination mode | enum(VAT/MANUAL_APPROVED) | VAT | Tenant | Whether tax comes from VAT or an approved manual table. |
| SUB-CFG-025 | Tax tolerance | money | USD 0.01 | Tenant | Allowed difference between returned and expected tax. |
| SUB-CFG-026 | Revenue recognition method | enum(DAILY/STRAIGHT_LINE) | DAILY | Tenant | Basis for spreading invoice net over service periods. |
| SUB-CFG-027 | Revenue residual placement | enum(FINAL_LINE/FIRST_LINE) | FINAL_LINE | Tenant | Line that absorbs the rounding residual. |
| SUB-CFG-028 | Dunning handoff enabled | bool | true | Tenant | Whether overdue cases are handed to ACR. |
| SUB-CFG-029 | Contract document threshold months | integer | 12 | Tenant | Term length above which a contract document is required. |
| SUB-CFG-030 | Invoice due days | integer | 30 | Tenant | Days after the invoice date on which payment is due. |
| SUB-CFG-031 | Evidence retention years | integer | 10 | Tenant | Minimum retention for subscription evidence. |
| SUB-CFG-032 | Default billing currency | string(3) | USD | Tenant | Currency used when a price list does not specify one. |
| SUB-CFG-033 | Suspension delay days | integer | 16 | Tenant | Days after the grace period before service may be suspended. |

Configuration changes are effective-dated, approved, and recorded in the audit trail. A change applies
to future instructions and schedules; it never rewrites a billed instruction, credit, or handed-off
revenue schedule.

---

## 11. Edge Cases and Error Handling

1. **A trial converts in the middle of a month.** The first paid period starts on the conversion date
   and is prorated to the cycle end; the trial itself produces no invoice instruction.
2. **An annual subscription spans a leap year.** The service period uses 366 days, the daily rate uses
   366, and the final revenue line absorbs the residual.
3. **A subscription starts on the 31st.** Periods in shorter months end on the last day of the month,
   the clamp is recorded, and the next period starts on the first of the following month.
4. **An upgrade and a cancellation are requested on the same day.** The cancellation is applied first,
   the upgrade is rejected as no longer effective, and the credit is calculated from the original
   invoice.
5. **A subscription is suspended during a trial.** The trial stops, no paid period is created, and
   reactivation restarts a new trial only if the trial policy permits it.
6. **Usage arrives after the period is locked.** The usage is routed to the next open period and the
   late-arrival reason is recorded; the locked period is not reopened without approval.
7. **A partial payment arrives during dunning.** The case remains open with the reduced balance, the
   suspension date is retained unless the balance falls below the configured threshold, and no second
   case is opened.
8. **The customer currency changes in the master data.** The subscription currency remains immutable;
   the change is reported as a master-data inconsistency and no instruction is generated until it is
   resolved.
9. **A customer is blocked between the billing run and submission.** The instruction is rejected by ACR,
   the schedule line returns to `READY`, and the exception is assigned to the Billing Specialist.
10. **The GNL period closes before the revenue handoff.** The schedule remains `APPROVED`, an exception
    is opened, and the Revenue Accountant moves the start to the next open period with approval.
11. **A credit note is requested after the invoice is partially paid.** The credit reduces the
    outstanding receivable first; any excess becomes a customer credit balance in ACR.
12. **A plan is retired while subscriptions still use it.** Existing subscriptions continue on their
    published version; new subscriptions and upgrades to the retired version are blocked.
13. **A billing run times out after ACR accepted the instruction.** The retry uses the same idempotency
    key, ACR returns the original invoice, and SUB records one `BILLED` line.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. The customer and item master data are reliable, and a blocked customer is not billable.
2. Subscriptions bill services and non-stock items only; stock and fulfilment are outside SUB.
3. VAT is the tax owner and returns a complete determination for each supply; SUB does not interpret
   tax law.
4. ACR issues statutory invoices and credit notes and owns their numbering, receivables, and journals.
5. GNL owns the deferred revenue and revenue accounts and posts recognition from the SUB schedule.
6. Contract documents and signatures are held in DOC or an approved document repository.
7. The tenant's fiscal calendar, currency set, and retention policy are configured before go-live.
8. Usage meters or imports provide a stable external reference for duplicate protection.

### 12.2 Open Questions

| ID | Question | Impact | Recommendation |
|---|---|---|---|
| SUB-OQ-001 | Should a mid-cycle downgrade create an immediate credit note or offset the credit against the next invoice? | Cash flow, credit note volume, and revenue schedule adjustment. | Offset by default when the next invoice is within the current period; otherwise issue a credit note. |
| SUB-OQ-002 | How should a suspension in the middle of a prepaid period be treated: no refund, prorated credit, or extension of the term? | Revenue and customer fairness. | Default to no automatic refund and offer a term extension approved by the Subscription Manager. |
| SUB-OQ-003 | Should late usage that arrives after the billing cut-off be billed in the next period or through a separate credit-and-rebill? | Billing accuracy and customer experience. | Bill in the next period with the original usage date shown; avoid a rebill unless the amount is material. |
| SUB-OQ-004 | Should the renewal uplift be capped by a contractual index, and which index? | Renewal price and contract compliance. | Use an explicit contractual cap; no index unless the contract names one. |
| SUB-OQ-005 | When should VAT on a credit note be adjusted: at credit issue or at the original supply date? | Tax reporting and period matching. | Follow the VAT determination and the jurisdiction's credit note rules; do not infer. |
| SUB-OQ-006 | How should revenue be recognized for usage-based invoices whose amount is known only after the period? | IFRS 15 variable consideration and cut-off. | Recognize when the usage is rated and the invoice is accepted, with an accrual estimate only if the Revenue Accountant approves a policy. |
| SUB-OQ-007 | Who owns the decision to suspend service for non-payment: SUB, ACR, or a shared credit policy? | Customer experience and control ownership. | Keep the policy in SUB, the dunning execution in ACR, and require Credit Controller approval for suspension. |
| SUB-OQ-008 | Are multi-currency subscriptions required, or is one currency per subscription sufficient? | Pricing, invoicing, and FX. | Keep one immutable subscription currency in this release; add FX billing only with a separate approved design. |
| SUB-OQ-009 | Should the contract document threshold be based on term length, contract value, or customer segment? | Control cost and audit evidence. | Use term length plus a configurable value threshold, approved by the Financial Controller. |
| SUB-OQ-010 | How should an unused minimum-invoice carry-forward be settled when a subscription is cancelled? | Final billing accuracy. | Include the carry-forward in the final invoice or credit it with approval; never leave it indefinitely. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Used for | Access |
|---|---|---|---|---|---|
| S1 | Subscriptions | Odoo documentation | https://www.odoo.com/documentation/saas-19.1/applications/sales/subscriptions.html | Recurring subscription concepts, plans, and invoicing | 2026-12-09 |
| S2 | Upsell subscriptions | Odoo documentation | https://www.odoo.com/documentation/saas-19.1/applications/sales/subscriptions/upselling.html | Proration of an upgrade over the remaining invoicing period | 2026-12-09 |
| S3 | Subscription | ERPNext documentation | https://docs.frappe.io/erpnext/subscription | Subscription plans, billing intervals, and recurring invoices | 2026-12-09 |
| S4 | How subscriptions work | Stripe documentation | https://docs.stripe.com/billing/subscriptions/overview | Subscription lifecycle, billing cycles, and renewal concepts | 2026-12-09 |
| S5 | Prorations | Stripe documentation | https://docs.stripe.com/billing/subscriptions/prorations | Proration on plan changes and cancellation | 2026-12-09 |
| S6 | IFRS 15 Revenue from Contracts with Customers | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ifrs-15-revenue-from-contracts-with-customers/ | Performance obligations, over-time recognition, and contract liabilities | 2026-12-09 |

These are public user guides, product documentation, and accounting standards. No source code,
repository, database schema, private API, or internal design document was used. The sources informed
terminology and common commercial practice; the requirements are the project's own business analysis.

### 13.2 Derivation Notes

1. **(S)** Public subscription guides describe the separation of a reusable plan or price from a
   customer-specific subscription, and the use of a billing interval to generate recurring invoices.
   SUB adopts that separation through `Plan`, `PlanVersion`, `PriceList`, and `Subscription`.
2. **(S)** Public guides describe proration of an upgrade over the remaining time in the current
   invoicing period. SUB adopts a monthly-overlap proration with explicit rounding and symmetry rules.
3. **(S)** Public subscription products describe trial, activation, suspension, cancellation, and
   renewal as distinct lifecycle events. SUB models them as explicit states and transitions rather than
   as invoice statuses.
4. **(S)** IFRS 15 describes identifying performance obligations, allocating the transaction price, and
   recognizing revenue when or as an obligation is satisfied, including contract liabilities for
   consideration received before recognition. SUB converts that into a dated revenue schedule and a
   deferred revenue handoff.
5. **(D)** SUB owns the commercial schedule, not the accounting entry. ACR issues the invoice and GNL
   posts recognition; SUB supplies amounts, dates, and account purposes.
6. **(D)** Invoice generation is designed around an idempotency key derived from the subscription, the
   ordered schedule lines, and their versions because billing retries, timeouts, and duplicate runs are
   normal operational events.
7. **(D)** Usage is modeled as measured quantity, included allowance, and ordered tiers because those
   three facts explain most recurring-service bills without embedding a vendor rating engine.
8. **(D)** Dunning execution and service suspension are separated: ACR owns the collections process,
   while SUB owns the subscription decision and the suspension date.
9. **(D)** The revenue schedule total equals the invoice net and the final line absorbs the residual so
   that deferred revenue reconciles exactly to the ledger without a rounding plug.
10. **(D)** The lifecycle, proration, and revenue rules are expressed as parameterized business policy
    with effective dates, not as jurisdiction-specific or product-specific constants.
11. **(D)** No vendor source code, repository, database schema, or proprietary implementation detail was
    consulted; all functional statements are paraphrased business requirements.

---

## Appendix A. Requirement Index

| ID | Requirement | Priority | Section |
|---|---|---|---|
| SUB-FR-001 | Create a plan | Must | 3.1 |
| SUB-FR-002 | Publish a plan version | Must | 3.1 |
| SUB-FR-003 | Maintain a price list | Must | 3.1 |
| SUB-FR-004 | Resolve the price for a subscription | Must | 3.1 |
| SUB-FR-005 | Define plan entitlements | Should | 3.1 |
| SUB-FR-006 | Define a billing cycle | Must | 3.2 |
| SUB-FR-007 | Generate a billing schedule | Must | 3.2 |
| SUB-FR-008 | Handle short and odd periods | Must | 3.2 |
| SUB-FR-009 | Maintain the billing schedule after a change | Must | 3.2 |
| SUB-FR-010 | Create a subscription | Must | 3.3 |
| SUB-FR-011 | Record contract terms | Must | 3.3 |
| SUB-FR-012 | Set the subscription start and end | Must | 3.3 |
| SUB-FR-013 | Manage a trial period | Should | 3.3 |
| SUB-FR-014 | Activate a subscription | Must | 3.3 |
| SUB-FR-015 | Link the initial order and contract document | Should | 3.3 |
| SUB-FR-016 | Suspend a subscription | Must | 3.4 |
| SUB-FR-017 | Reactivate a subscription | Must | 3.4 |
| SUB-FR-018 | Request cancellation at period end | Must | 3.4 |
| SUB-FR-019 | Cancel immediately with a credit note | Must | 3.4 |
| SUB-FR-020 | Renew a subscription | Must | 3.4 |
| SUB-FR-021 | Upgrade or downgrade a plan | Must | 3.4 |
| SUB-FR-022 | Change quantity | Must | 3.4 |
| SUB-FR-023 | Capture usage | Must | 3.5 |
| SUB-FR-024 | Correct usage | Must | 3.5 |
| SUB-FR-025 | Rate usage | Must | 3.5 |
| SUB-FR-026 | Apply included allowance and overage | Must | 3.5 |
| SUB-FR-027 | Close a usage period | Must | 3.5 |
| SUB-FR-028 | Run recurring billing | Must | 3.6 |
| SUB-FR-029 | Generate an invoice instruction | Must | 3.6 |
| SUB-FR-030 | Guarantee invoice generation idempotency | Must | 3.6 |
| SUB-FR-031 | Handle an invoice instruction rejection | Must | 3.6 |
| SUB-FR-032 | Issue a credit note instruction | Must | 3.6 |
| SUB-FR-033 | Determine tax through VAT | Must | 3.6 |
| SUB-FR-034 | Hand off a dunning case | Must | 3.7 |
| SUB-FR-035 | Clear dunning on payment | Must | 3.7 |
| SUB-FR-036 | Build a revenue schedule | Must | 3.8 |
| SUB-FR-037 | Hand off deferred revenue and recognition | Must | 3.8 |
| SUB-FR-038 | Reconcile billed and recognized revenue | Must | 3.8 |
| SUB-FR-039 | Consume customer and item master data | Must | 3.9 |
| SUB-FR-040 | Snapshot subscription and billing data | Must | 3.9 |
| SUB-FR-041 | Audit subscription changes | Must | 3.9 |
| SUB-FR-042 | Retain and purge subscription records | Must | 3.9 |
| SUB-FR-043 | Produce subscription reports | Must | 3.9 |
| SUB-FR-044 | Operate in degraded mode | Must | 3.9 |
| SUB-FR-045 | Publish subscription events | Should | 3.9 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **SUB** | The Subscription and Recurring Billing module. |
| **ACR** | Accounts Receivable: owns customer invoices, credit notes, receivables, dunning execution, and their journals. |
| **VAT** | The GCC VAT module: owns tax rates, place of supply, tax treatment, and tax evidence. |
| **GNL** | General Ledger: owns journals, deferred revenue balances, revenue accounts, and periods. |
| **MDM** | Master Data Management: owns customer and item master data. |
| **SAL** | Sales Order Management: owns the initial sales order. |
| **DOC** | Document Management: owns contract documents, versions, and signature evidence. |
| **CSB** | Cash and Bank: owns payment execution, bank reconciliation, and cash settlement. |
| **PYR** | Payroll: owns gross-to-net pay and payroll postings; out of scope for SUB. |
| **Plan** | A sellable recurring offering with a cycle, a pricing model, and entitlements. |
| **Plan version** | An immutable published revision of a plan; subscriptions cite one version. |
| **Price list** | A currency-specific set of effective-dated prices. |
| **Billing cycle** | The interval and timing convention that divides a term into service periods. |
| **Billing schedule** | The ordered set of service periods and planned billing dates for a subscription. |
| **Schedule line** | One service period on a billing schedule with a planned billing date and a status. |
| **Subscription** | The customer-specific contract record that drives billing and revenue. |
| **Contract term** | One renewal-bounded period of a subscription with its own price and quantity. |
| **Trial** | A period before activation during which no recurring charge is raised. |
| **Activation** | The event that makes a subscription billable and starts its schedule. |
| **Suspension** | A temporary stop of service and billing. |
| **Reactivation** | The resumption of a suspended subscription with a regenerated future schedule. |
| **Cancellation** | The ending of a subscription at period end or immediately. |
| **Renewal** | The creation of a new contract term for an existing subscription. |
| **Upgrade / downgrade** | A change to a higher or lower plan version. |
| **Proration** | The proportional allocation of a price to the part of a service period used. |
| **Usage record** | A measured quantity for a meter and subscription with an external reference. |
| **Meter** | A usage dimension with a unit, an allowance, and a rating method. |
| **Rating** | The conversion of measured usage into a monetary charge. |
| **Invoice instruction** | The business request from SUB to ACR to issue an invoice. |
| **Credit note instruction** | The business request from SUB to ACR to issue a credit note. |
| **Billing run** | A controlled execution that selects ready lines and produces invoice instructions. |
| **Revenue schedule** | The dated allocation of an invoice net amount to recognition periods. |
| **Deferred revenue** | Consideration billed before the related service is recognized. |
| **Dunning** | The collections process for an overdue invoice, executed by ACR. |
| **Grace period** | The configured days after the due date before service may be suspended. |
| **Snapshot** | An immutable copy of master or contract data retained as evidence. |
| **Degraded mode** | A visible manual mode used when an external peer is absent. |
| **MRR** | Monthly recurring revenue: the normalized monthly value of active recurring charges, excluding tax and usage not yet rated. |
| **ARR** | Annual recurring revenue: MRR multiplied by twelve. |

---

## Appendix C. Standalone Build Checklist

- [ ] Create plans, plan versions, price lists, price tiers, and entitlements.
- [ ] Create billing cycles with interval, timing, anchor, and cut-off.
- [ ] Create subscriptions, contract terms, trials, and activation prerequisites.
- [ ] Generate billing schedules with short-period proration and anchor clamping.
- [ ] Implement suspension, reactivation, cancellation, renewal, upgrade, downgrade, and quantity
      changes with proration.
- [ ] Implement usage capture, duplicate protection, correction, period close, rating, allowance, and
      overage.
- [ ] Implement billing runs, grouping, minimum amounts, invoice instructions, and idempotency.
- [ ] Implement credit note instructions and VAT validation.
- [ ] Implement dunning handoff, payment clearing, and suspension policy.
- [ ] Implement revenue schedules, residual handling, and the GNL handoff.
- [ ] Implement snapshots, audit trail, retention, legal hold, and purge.
- [ ] Implement the reports in §8 and the controls in §9.
- [ ] Implement the configuration parameters in §10 and the degraded modes in §7.7.
- [ ] Recompute the worked examples in §4 and §5.
- [ ] Pass the contract test scenarios in §7.8 and the structural check.

---

## Appendix D. Platform Conformance

1. **PostgreSQL 16 or later.** All SUB tables use `NUMERIC` for money, prices, rates, percentages,
   quantities, and durations. No `money`, `real`, `double precision`, `float4`, or `float8` is used for
   a business numeric.
2. **Exact decimals equivalent to Java `BigDecimal`.** Prices, proration factors, usage quantities,
   tax amounts, credit amounts, and revenue amounts use exact decimal arithmetic; binary floating point
   is not used. JSON payloads carry decimals as strings, and comparisons use exact decimal values.
3. **Tenant leading keys.** Every tenant-scoped entity has an immutable `tenant_id` as the leading
   component of its primary key, natural unique key, composite foreign key, and tenant-scoped index. No
   cross-tenant reference is permitted.
4. **Global reference data.** ISO 4217 currency codes, ISO 3166 country codes, and calendar definitions
   may be global. Price lists, tax categories referenced from MDM, configuration, and all business
   records remain tenant-scoped.
5. **Immutability.** Published plan versions, billed schedule lines, accepted and rejected instructions,
   issued credit note instructions, handed-off revenue schedules, cancelled subscriptions, and audit
   entries are immutable; corrections create new versions or credit note instructions.
6. **Dates and time.** Business dates are ISO 8601 Gregorian. A service period has an inclusive start
   date and an inclusive end date; day counts use `end − start + 1`. Timestamps carry an offset and are
   stored in UTC.
7. **Currency.** Each subscription, price list, instruction, and revenue schedule records one ISO 4217
   currency and its minor-unit scale. Amounts in different currencies are never added without an
   explicit conversion owned by another module.
8. **Hashes.** Plan version, customer and item view, instruction evidence, revenue schedule, and audit
   content hashes use the configured digest method and are stored with the record.
9. **No journal postings.** SUB stores no journal, ledger account, or accounting period. ACR and GNL
   post the entries described in §7.6; SUB stores only their references.
10. **Conformance checks.** A build is accepted when it passes the structural check, the contract
    scenarios in §7.8, the arithmetic in §4 and §5, and the reconciliation in §9.4.

---

*End of specification.*


