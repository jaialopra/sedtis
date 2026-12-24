---
module_id: FAS
module_name: Fixed Assets
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [GNL]
  optional: [MCR, ACP, HRS, DEP]
provides_to: [GNL, MCR, ACP, DEP]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Fixed Assets — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial draft of the Fixed Assets module specification. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added the optional `EXT-FAS-DEP-01` boundary to Flexible Depreciation, with stub, conformance scenarios, and degraded mode. Core FAS behavior unchanged. |
| 1.2.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

---

## 1. Purpose and Scope

### 1.1 Purpose

The Fixed Assets (FAS) module is the system of record for an organization's capitalized
property, plant, and equipment. It maintains the asset register, applies the organization's
accounting policy to each asset, calculates depreciation, records revaluations and impairments,
accounts for transfers and disposals, supports physical verification, and reconciles the register
to the general ledger.

The module answers four business questions at any date: *what assets does the organization hold,
what do they cost, what is their carrying amount, and what accounting movements produced that
carrying amount?* It owns the asset register, the depreciation schedules, the revaluation and
impairment records, and the disposal records. It does not own supplier invoice matching, supplier
payments, or the general ledger; it receives acquisition evidence and emits balanced journals and
business events.

### 1.2 Business Outcomes

1. Every capitalized item is recorded once, in the correct asset class, legal entity, book, and
   accounting period, at a cost that is supported by evidence.
2. Depreciation is calculated consistently under a declared method and convention, is reproducible
   period after period, and never takes an asset below its salvage value.
3. The carrying amount of every asset is supportable: cost less accumulated depreciation less
   accumulated impairment, updated for revaluations and disposals.
4. Disposals, transfers, revaluations, and impairments produce complete audit evidence and exactly
   one balanced journal per ledger per business event.
5. The asset register reconciles to the general ledger at every period close, with zero unexplained
   difference.
6. Book and tax records can be maintained in parallel and reconciled, without conflating tax
   depreciation with accounting depreciation.
7. Physical assets can be verified against the register, and differences are investigated and
   approved before they change the books.

### 1.3 In Scope

- Asset classes, class hierarchy, class-level accounting policy, account determination, numbering,
  required attributes, and capitalization thresholds.
- Asset master data: identity, location, department, cost center, project, custodian, tag, serial
  number, supplier and invoice references, warranty, insurance, and component/parent structure.
- Acquisition and capitalization from a supplier invoice reference, manual direct acquisition,
  self-constructed assets and construction in progress (CIP), donated assets, and transfers-in from
  another legal entity.
- Cost components, cost adjustments, capitalization dates, in-service dates, and the capitalization
  threshold decision.
- Componentization, asset split, and asset merge.
- Depreciation methods: straight line, declining balance (fixed rate or factor), double declining
  balance, sum-of-years-digits, units of production, and parameterized statutory methods.
- Depreciation conventions and proration: full month, half year, mid month, next month, and actual
  days; proration on addition, disposal, transfer, and life change.
- Depreciation scheduling, preview, posting, reversal, rerun, catch-up, prior-period depreciation,
  salvage floor, and depreciation ceiling.
- Transfers of location, cost center, department, project, and custodian; reclassification between
  asset classes; legal-entity transfer.
- Revaluation under the IAS 16 revaluation model, including proportionate gross-up of accumulated
  depreciation, revaluation surplus in other comprehensive income, deficit treatment, and reserve
  transfer.
- Impairment under IAS 36, including indicator assessment, recoverable amount input, impairment
  loss, accumulated impairment, and reversal within the IAS 36 ceiling.
- Disposal and retirement by sale, scrap, retirement without proceeds, donation, trade-in, and
  partial disposal; gain or loss including revaluation reserve treatment; disposal approval.
- Held-for-sale classification (optional capability) and the consequential cessation of
  depreciation.
- Physical verification: count plans, count recording, discrepancy handling, adjustment approval,
  and custodian sign-off.
- Parallel books: accounting, tax, statutory, and management books; tax depreciation with
  parameterized statutory rules; book-versus-tax reconciliation and deferred-tax inputs.
- Insurance and warranty tracking as business records, without insurance accounting.
- Register roll-forward, depreciation forecast, class and location reporting, GNL reconciliation,
  audit trail, and period controls.

### 1.4 Out of Scope

- Supplier invoice capture, three-way matching, invoice approval, withholding tax, and supplier
  payment. These belong to Accounts Payable (ACP). FAS consumes an invoice reference and capitalizable
  amount.
- General ledger chart of accounts, journal acceptance, period close, financial statement
  preparation, and consolidation. These belong to General Ledger (GNL). FAS emits journals.
- Customer invoicing, receipts, and receivables for disposal proceeds. FAS records the proceeds and
  the resulting gain or loss; collection is handled outside FAS against the clearing reference FAS
  provides.
- Lease accounting under IFRS 16, investment property under IAS 40, intangible assets under IAS 38,
  and inventory. Only tangible property, plant, and equipment held for use are in scope.
- Payroll, employee master data, and HRS administration. FAS stores a custodian reference.
- Insurance contract accounting, claims accounting, and premium amortization. FAS stores policy and
  claim references for tracking only.
- Tax return preparation, tax rates, tax jurisdiction rules, and deferred-tax computation policy.
  FAS supplies tax-basis and temporary-difference inputs; the tax calculation is parameterized or
  external.
- User-interface layout, technology, database design, API protocol, and infrastructure.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Fixed Asset Accountant | Creates and maintains assets, runs depreciation, records transfers, revaluations, impairments, and disposals, and reconciles the register. |
| Fixed Asset Manager | Owns asset accounting policy, approves class and policy changes, reviews depreciation runs and register reconciliations. |
| Controller | Approves capitalizations and disposals above configured thresholds and approves revaluations and impairments. |
| Capitalization Approver | Authorized role that approves the capitalization of an asset or CIP transfer within an approval limit. |
| Project or Asset Manager | Owns CIP budgets and costs, confirms when a constructed asset is ready for its intended use, and requests CIP transfer. |
| Custodian | Employee or organizational role accountable for the physical safekeeping of an assigned asset. |
| Physical Verification Officer | Plans and executes physical counts, records findings, and obtains custodian sign-off. |
| Tax Accountant | Maintains tax books and tax depreciation parameters, reviews book-versus-tax differences, and supplies deferred-tax inputs. |
| Insurance Officer | Maintains insurance policies, coverage, and claim references for insured assets. |
| Auditor | Reads register history, policy snapshots, approvals, journals, and reconciliation evidence; does not change records. |
| Accounts Payable Specialist | Provides the supplier invoice reference and capitalizable amount that support an acquisition; external to FAS. |
| HRS Administrator | Provides custodian identity and employment status; external to FAS. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Asset | A tangible item held for use in production, supply of goods or services, rental, or administration, expected to be used for more than one period, and capitalized in the register. |
| Asset class | A grouping of assets that share accounting policy, depreciation defaults, account determination, and reporting treatment. Classes form a hierarchy. |
| Asset book | The record of one asset in one ledger and one book type (accounting, tax, statutory, management), with its own cost, depreciation, impairment, and carrying amount. |
| Book type | The accounting purpose of a book: `ACCOUNTING`, `TAX`, `STATUTORY`, or `MANAGEMENT`. |
| Capitalization | The act of recognizing an acquisition cost as an asset and starting its accounting lifecycle, supported by an approved journal. |
| Capitalization date | The date the asset is recognized in the register and in the ledger. It is the posting date of the capitalization journal. |
| In-service date | The date the asset is available for use in the manner intended by management. Depreciation conventions apply from this date. |
| Cost component | A separately evidenced element of an asset's capitalized cost, such as purchase price, freight, installation, customs duty, or testing. |
| Construction in progress (CIP) | An asset under construction whose costs are accumulated before the asset is available for use. |
| CIP transfer | The event that moves accumulated CIP cost into an in-service asset and starts depreciation. |
| Depreciation | The systematic allocation of an asset's depreciable amount over its useful life. |
| Depreciable amount | Cost, or revalued amount, less residual (salvage) value. |
| Salvage value | The estimated amount an entity would receive for an asset at the end of its useful life, net of disposal costs. Depreciation never reduces carrying amount below salvage value, except through impairment. |
| Carrying amount (net book value) | Cost or revalued amount, less accumulated depreciation, less accumulated impairment. |
| Useful life | The period over which an asset is expected to be available for use, expressed in months or production units. |
| Depreciation method | The rule that allocates depreciable amount over useful life: straight line, declining balance, double declining balance, sum-of-years-digits, units of production, or a parameterized statutory method. |
| Depreciation convention | The rule that determines the fraction of a period depreciated when an asset is acquired or disposed of part-way through a period: full month, half year, mid month, next month, or actual days. |
| Proration | The adjustment of a depreciation amount for the part of a period in which the asset was in service. |
| Revaluation | A change in the carrying amount of an asset to its fair value at a revaluation date, with the revaluation surplus or deficit treated under the revaluation model. |
| Revaluation surplus | The cumulative increase in carrying amount from revaluation that is recognized in other comprehensive income and accumulated in equity, net of transfers and derecognition. |
| Impairment | A reduction in carrying amount because the recoverable amount is below the carrying amount. |
| Recoverable amount | The higher of fair value less costs to sell and value in use. |
| Impairment reversal | An increase in carrying amount that reverses a prior impairment loss, limited to the carrying amount that would have existed had no impairment been recognized. |
| Disposal | Derecognition of an asset or part of an asset through sale, scrap, retirement, donation, trade-in, or casualty. |
| Partial disposal | Derecognition of a defined share of an asset while the remaining share stays in service. |
| Held for sale | A classification for an asset whose carrying amount will be recovered principally through sale rather than continuing use; depreciation ceases. |
| Component | A part of an asset with a cost that is significant in relation to the total cost and with a useful life or depreciation pattern different from the rest of the asset, accounted for separately. |
| Custodian | The person or role accountable for the physical safekeeping of an asset. |
| Physical count | A planned verification that identifies assets present, missing, mislocated, or unrecorded. |
| Book versus tax difference | The difference between the carrying amount in an accounting book and the tax basis in a tax book, used for reconciliation and deferred-tax inputs. |
| Journal | A balanced set of debit and credit lines submitted to a ledger for one business event. |
| Ledger | An accounting book with its own chart of accounts, functional currency, fiscal calendar, and periods. |
| Functional currency | The currency of the primary economic environment in which the legal entity operates; the ledger's reporting currency for postings. |
| Accounting period | A fiscal period with a status of `Future`, `Open`, `SoftClosed`, `Closed`, or `PermanentlyClosed`. |
| Source event | The unique business event that caused a journal; used to prevent duplicate posting. |

### 1.7 Shared Conventions Used in This Specification

The conventions in this subsection are *(shared definition, locally restated)* and are sufficient
without any external convention document.

**Money.** An amount is `{"amount": "1234.56", "currency": "USD"}`. The amount is an exact decimal
string, never binary floating point. Currency scale follows ISO 4217 minor units (USD 2, JPY 0, KWD 3)
unless a statutory rule states otherwise. Internal calculation precision is at least six decimal
places; final monetary results are rounded half-up (ties away from zero) to the target currency's
minor units. Debit and credit values are non-negative, and exactly one of them is greater than zero
on a journal line. Amounts in different currencies are never added or compared without conversion.

**Dates and periods.** A calendar date is `YYYY-MM-DD`; a timestamp is ISO 8601 with a UTC offset. A
period has one of the statuses `Future`, `Open`, `SoftClosed`, `Closed`, or `PermanentlyClosed`. Only
`Open`, or `SoftClosed` with adjustment authority, accepts a posting. FAS never posts to `Future`,
`Closed`, or `PermanentlyClosed`.

**Rates.** A rate is quoted as **1 unit of `from_currency` = rate units of `to_currency`**, with a
rate type (`SPOT`, `BUYING`, `SELLING`, `AVERAGE`, `HISTORICAL`, `CONTRACT`) and an effective date.
Inversion is rounded to 12 decimal places before use. Direct conversion is rounded once at the target
currency's minor units. Rate precision is at least 12 significant digits.

**Statuses.** Asset statuses are `Planned`, `CIP`, `Active`, `Impaired`, `HeldForSale`, `Disposed`,
`Retired`, and the FAS-local `Cancelled`. Document statuses are `Draft`, `Submitted`, `Approved`,
`Posted`, `Reversed`, `Cancelled`, and `Closed`. Depreciation run statuses are `Draft`, `Calculated`,
`Approved`, `Posted`, `Reversed`, and `Superseded`. A status name has the same meaning everywhere in
this specification.

**Account purposes and events.** The account purposes in §7.6.3 and the event names in §7.4 and §7.5
are *(shared definition, locally restated)*. Events follow the pattern
`evt.<module>.<object>.<action>` and are facts in the past tense.

---

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The entities below are owned by FAS. They are described in the specification's JSON notation.
Implementations may store the data differently provided the business content, invariants, and
history are preserved.

#### 2.1.1 AssetClass

```json
{
  "name": "AssetClass",
  "kind": "aggregate_root",
  "description": "A policy-bearing grouping of assets with common accounting and depreciation defaults.",
  "identity": ["asset_class_id"],
  "fields": [
    {"name": "asset_class_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "class_code", "type": "string(20)", "required": true, "immutable": true, "description": "Business code, unique within legal entity."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "parent_class_id", "type": "ref(AssetClass)", "required": false, "description": "Null for a root class; hierarchy depth is configured."},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "default_policy_id", "type": "ref(DepreciationPolicy)", "required": true},
    {"name": "asset_account_purpose", "type": "string(40)", "required": true, "description": "Account purpose for gross cost; defaults to ASSET_COST."},
    {"name": "accumulated_depreciation_purpose", "type": "string(40)", "required": true, "description": "Defaults to ACCUMULATED_DEPRECIATION."},
    {"name": "depreciation_expense_purpose", "type": "string(40)", "required": true, "description": "Defaults to DEPRECIATION_EXPENSE."},
    {"name": "capitalization_threshold", "type": "money", "required": false, "description": "Overrides the module threshold when present."},
    {"name": "threshold_basis", "type": "enum(INDIVIDUAL|GROUP)", "required": true},
    {"name": "required_attributes", "type": "array(string(40))", "required": false, "description": "Master-data fields mandatory for this class, for example serial_number, custodian_ref."},
    {"name": "numbering_sequence_id", "type": "string(64)", "required": true, "description": "Identifier of the local asset numbering sequence."},
    {"name": "tax_class_code", "type": "string(20)", "required": false, "description": "Jurisdiction-specific tax class used by the tax book."},
    {"name": "componentization_required", "type": "bool", "required": true, "description": "When true, assets in the class must be entered as components of a parent."},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true},
    {"name": "effective_from", "type": "date", "required": true}
  ],
  "invariants": [
    "parent_class_id is null or belongs to the same legal_entity_id",
    "a class may not be its own ancestor",
    "class_code is unique within legal_entity_id"
  ],
  "lifecycle": "Simple status Active/Inactive; policy values are effective-dated by FAS-BR-004."
}
```

#### 2.1.2 DepreciationPolicy

```json
{
  "name": "DepreciationPolicy",
  "kind": "aggregate_root",
  "description": "An effective-dated depreciation rule set applied to a class and book type.",
  "identity": ["policy_id", "version"],
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true, "description": "Increments when a new effective version is created."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "asset_class_id", "type": "ref(AssetClass)", "required": true},
    {"name": "book_type", "type": "enum(ACCOUNTING|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "method", "type": "enum(STRAIGHT_LINE|DECLINING_BALANCE|DOUBLE_DECLINING_BALANCE|SUM_OF_YEARS_DIGITS|UNITS_OF_PRODUCTION|STATUTORY_PARAMETERIZED)", "required": true},
    {"name": "convention", "type": "enum(FULL_MONTH|HALF_YEAR|MID_MONTH|NEXT_MONTH|ACTUAL_DAYS)", "required": true},
    {"name": "useful_life_months", "type": "int", "required": true, "description": "Required except for UNITS_OF_PRODUCTION, where it is the expected life in months used for reporting."},
    {"name": "salvage_percent", "type": "decimal(7,4)", "required": true, "description": "Percentage of cost, 0..100."},
    {"name": "declining_rate_percent", "type": "decimal(7,4)", "required": false, "description": "Annual rate for DECLINING_BALANCE when rate_basis is FIXED_RATE."},
    {"name": "rate_basis", "type": "enum(FIXED_RATE|FACTOR|STATUTORY_TABLE)", "required": false},
    {"name": "declining_factor", "type": "decimal(5,2)", "required": false, "description": "For DOUBLE_DECLINING_BALANCE the factor is 2.00; for DECLINING_BALANCE with FACTOR basis it is configured."},
    {"name": "switch_to_straight_line", "type": "bool", "required": true, "description": "When true, the declining method switches to straight line over remaining life when that yields a higher charge."},
    {"name": "units_of_production_total", "type": "decimal(18,4)", "required": false},
    {"name": "statutory_rule_code", "type": "string(40)", "required": false, "description": "Identifies a parameterized statutory method, for example a jurisdiction pool rule."},
    {"name": "statutory_parameters", "type": "object", "required": false, "description": "Method-specific parameters such as bonus percentage, annual limit, or pool rate."},
    {"name": "proration_basis", "type": "enum(CONVENTION|ACTUAL_DAYS|FULL_PERIOD)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "approved_by", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Superseded)", "required": true}
  ],
  "invariants": [
    "0 <= salvage_percent < 100",
    "useful_life_months > 0",
    "effective_to is null or effective_to >= effective_from",
    "only one Active policy exists per asset_class_id + book_type for a given date"
  ],
  "lifecycle": "Draft → Active → Superseded."
}
```

#### 2.1.3 Asset

```json
{
  "name": "Asset",
  "kind": "aggregate_root",
  "description": "The register record for one capitalized item or one component of an item.",
  "identity": ["asset_id"],
  "fields": [
    {"name": "asset_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_number", "type": "string(32)", "required": true, "immutable": true, "description": "Business number from the class sequence, unique within legal entity."},
    {"name": "description", "type": "string(240)", "required": true},
    {"name": "asset_class_id", "type": "ref(AssetClass)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "parent_asset_id", "type": "ref(Asset)", "required": false, "description": "Set when this asset is a component of a parent asset."},
    {"name": "component_type", "type": "enum(NONE|SIGNIFICANT_COMPONENT|FABRICATION)", "required": true},
    {"name": "status", "type": "enum(Planned|CIP|Active|Impaired|HeldForSale|Disposed|Retired|Cancelled)", "required": true},
    {"name": "acquisition_date", "type": "date", "required": true},
    {"name": "in_service_date", "type": "date", "required": false},
    {"name": "capitalization_date", "type": "date", "required": false},
    {"name": "location_id", "type": "string(40)", "required": false},
    {"name": "department_id", "type": "string(40)", "required": false},
    {"name": "cost_center_id", "type": "string(40)", "required": false},
    {"name": "project_id", "type": "string(40)", "required": false},
    {"name": "custodian_ref", "type": "string(64)", "required": false, "description": "HRS employee identifier or a free-text external reference in degraded mode."},
    {"name": "serial_number", "type": "string(80)", "required": false},
    {"name": "tag_id", "type": "ref(AssetTag)", "required": false},
    {"name": "supplier_ref", "type": "string(64)", "required": false, "description": "Supplier identifier supplied by ACP; stored as evidence, not validated against a supplier master."},
    {"name": "source_invoice_ref", "type": "string(80)", "required": false},
    {"name": "source_invoice_line_ref", "type": "string(40)", "required": false},
    {"name": "source_request_ref", "type": "string(64)", "required": false, "description": "External capitalization request identifier, for example an ACP capitalization request."},
    {"name": "currency", "type": "string(3)", "required": true, "description": "Transaction currency of the acquisition."},
    {"name": "warranty_id", "type": "ref(Warranty)", "required": false},
    {"name": "insurance_policy_id", "type": "ref(InsurancePolicy)", "required": false},
    {"name": "disposal_id", "type": "ref(AssetDisposal)", "required": false},
    {"name": "created_at", "type": "datetime", "required": true},
    {"name": "created_by", "type": "uuid", "required": true}
  ],
  "invariants": [
    "acquisition_date <= in_service_date when in_service_date exists",
    "acquisition_date <= capitalization_date when capitalization_date exists",
    "a component has a parent_asset_id; a non-component has component_type NONE",
    "status Disposed or Retired requires a posted disposal_id",
    "asset_number is unique within legal_entity_id"
  ],
  "lifecycle": "FAS-SM-001"
}
```

#### 2.1.4 AssetBook

```json
{
  "name": "AssetBook",
  "kind": "entity",
  "description": "One asset's financial record in one ledger and book type.",
  "identity": ["asset_book_id"],
  "fields": [
    {"name": "asset_book_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "book_type", "type": "enum(ACCOUNTING|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "policy_snapshot", "type": "object", "required": true, "description": "Immutable snapshot of method, convention, life, salvage percent, rate basis, factor, and statutory parameters at capitalization or last policy change."},
    {"name": "cost", "type": "money", "required": true, "description": "Gross cost in the ledger's functional currency, including revaluation gross-up."},
    {"name": "accumulated_depreciation", "type": "money", "required": true},
    {"name": "accumulated_impairment", "type": "money", "required": true},
    {"name": "revaluation_surplus", "type": "money", "required": true},
    {"name": "tax_basis", "type": "money", "required": false, "description": "Tax-written-down value for TAX books."},
    {"name": "last_depreciation_period_id", "type": "uuid", "required": false},
    {"name": "last_depreciation_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Suspended|Disposed|Retired)", "required": true}
  ],
  "invariants": [
    "cost.currency = accumulated_depreciation.currency = accumulated_impairment.currency = revaluation_surplus.currency",
    "carrying_amount = cost.amount - accumulated_depreciation.amount - accumulated_impairment.amount",
    "carrying_amount >= 0",
    "accumulated_depreciation.amount <= cost.amount - salvage_value(book)",
    "revaluation_surplus.amount >= 0"
  ],
  "lifecycle": "Active → Suspended (held for sale) → Active, or Active → Disposed/Retired."
}
```

#### 2.1.5 AssetCostComponent

```json
{
  "name": "AssetCostComponent",
  "kind": "entity",
  "description": "An evidenced element of capitalized cost.",
  "identity": ["cost_component_id"],
  "fields": [
    {"name": "cost_component_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true, "immutable": true},
    {"name": "component_type", "type": "enum(PURCHASE_PRICE|FREIGHT|INSTALLATION|CUSTOMS_DUTY|NON_RECOVERABLE_TAX|TESTING|SITE_PREPARATION|DISMANTLING_PROVISION|CAPITALIZED_LABOR|CAPITALIZED_MATERIAL|OTHER)", "required": true},
    {"name": "description", "type": "string(240)", "required": true},
    {"name": "amount", "type": "money", "required": true, "description": "Transaction-currency amount."},
    {"name": "functional_amount", "type": "money", "required": true, "description": "Functional-currency amount after conversion and rounding."},
    {"name": "exchange_rate", "type": "rate", "required": false},
    {"name": "exchange_rate_date", "type": "date", "required": false},
    {"name": "capitalization_date", "type": "date", "required": true},
    {"name": "source_type", "type": "enum(AP_INVOICE|MANUAL|CIP|DONATION|TRANSFER_IN|COST_ADJUSTMENT|REVALUATION)", "required": true},
    {"name": "source_document_ref", "type": "string(80)", "required": false},
    {"name": "source_line_ref", "type": "string(40)", "required": false},
    {"name": "recoverable_tax", "type": "money", "required": false, "description": "Tax excluded from capitalized cost because it is recoverable."},
    {"name": "capitalized", "type": "bool", "required": true},
    {"name": "reversal_of_component_id", "type": "ref(AssetCostComponent)", "required": false}
  ],
  "invariants": [
    "capitalized = true implies functional_amount.amount > 0",
    "functional_amount.currency = asset_book(asset_id, ledger).cost.currency for the same ledger"
  ],
  "lifecycle": "Created and immutable after capitalization; corrections are reversing components."
}
```

#### 2.1.6 CIPRecord

```json
{
  "name": "CIPRecord",
  "kind": "aggregate_root",
  "description": "A construction project that accumulates cost before the asset is available for use.",
  "identity": ["cip_id"],
  "fields": [
    {"name": "cip_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "cip_number", "type": "string(32)", "required": true, "immutable": true},
    {"name": "description", "type": "string(240)", "required": true},
    {"name": "asset_class_id", "type": "ref(AssetClass)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "project_id", "type": "string(40)", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "accumulated_cost", "type": "money", "required": true},
    {"name": "budget_amount", "type": "money", "required": false},
    {"name": "status", "type": "enum(Open|ReadyForService|Transferred|Cancelled)", "required": true},
    {"name": "target_in_service_date", "type": "date", "required": false},
    {"name": "transferred_asset_id", "type": "ref(Asset)", "required": false},
    {"name": "transfer_date", "type": "date", "required": false}
  ],
  "invariants": [
    "accumulated_cost.amount = SUM(posted CIP cost additions) - SUM(posted CIP transfers out)",
    "accumulated_cost.amount >= 0",
    "status Transferred requires transferred_asset_id and transfer_date and accumulated_cost = 0",
    "accumulated_cost.currency = currency"
  ],
  "lifecycle": "Open → ReadyForService → Transferred, or Open → Cancelled."
}
```

#### 2.1.7 DepreciationSchedule

```json
{
  "name": "DepreciationSchedule",
  "kind": "aggregate_root",
  "description": "A versioned plan of depreciation amounts for one asset book.",
  "identity": ["schedule_id", "version"],
  "fields": [
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version", "type": "int", "required": true},
    {"name": "asset_book_id", "type": "ref(AssetBook)", "required": true},
    {"name": "generated_at", "type": "datetime", "required": true},
    {"name": "generation_reason", "type": "enum(CAPITALIZATION|LIFE_CHANGE|METHOD_CHANGE|SALVAGE_CHANGE|REVALUATION|IMPAIRMENT|IMPAIRMENT_REVERSAL|TRANSFER|TRANSFER_IN|CORRECTION)", "required": true},
    {"name": "method", "type": "enum(STRAIGHT_LINE|DECLINING_BALANCE|DOUBLE_DECLINING_BALANCE|SUM_OF_YEARS_DIGITS|UNITS_OF_PRODUCTION|STATUTORY_PARAMETERIZED)", "required": true},
    {"name": "convention", "type": "enum(FULL_MONTH|HALF_YEAR|MID_MONTH|NEXT_MONTH|ACTUAL_DAYS)", "required": true},
    {"name": "useful_life_months", "type": "int", "required": true},
    {"name": "salvage_value", "type": "money", "required": true},
    {"name": "planned_total", "type": "money", "required": true},
    {"name": "posted_total", "type": "money", "required": true},
    {"name": "status", "type": "enum(Active|Superseded|Completed)", "required": true},
    {"name": "lines", "type": "array(DepreciationScheduleLine)", "required": true, "min_items": 1}
  ],
  "invariants": [
    "planned_total.amount = SUM(lines.planned_amount.amount)",
    "posted_total.amount = SUM(lines.posted_amount.amount)",
    "exactly one Active schedule exists per asset_book_id",
    "SUM(lines.planned_amount.amount) = cost.amount - salvage_value.amount + revaluation_adjustment"
  ],
  "lifecycle": "Active → Superseded (new version) or Active → Completed."
}
```

#### 2.1.8 DepreciationScheduleLine

```json
{
  "name": "DepreciationScheduleLine",
  "kind": "entity",
  "description": "One period's planned and posted depreciation for an asset book.",
  "identity": ["schedule_line_id"],
  "fields": [
    {"name": "schedule_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_id", "type": "ref(DepreciationSchedule)", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "planned_amount", "type": "money", "required": true},
    {"name": "posted_amount", "type": "money", "required": true},
    {"name": "accumulated_after", "type": "money", "required": true},
    {"name": "carrying_after", "type": "money", "required": true},
    {"name": "status", "type": "enum(Planned|Posted|Reversed|Skipped)", "required": true},
    {"name": "run_id", "type": "ref(DepreciationRun)", "required": false},
    {"name": "proration_factor", "type": "decimal(9,6)", "required": true}
  ],
  "invariants": [
    "period_start <= period_end",
    "planned_amount.amount >= 0",
    "carrying_after.amount >= salvage_value.amount - accumulated_impairment.amount",
    "status Posted requires run_id"
  ],
  "lifecycle": "Planned → Posted → Reversed (correction run)."
}
```

#### 2.1.9 DepreciationRun

```json
{
  "name": "DepreciationRun",
  "kind": "aggregate_root",
  "description": "One execution of depreciation for a ledger, book type, and period.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_number", "type": "int", "required": true, "description": "Sequential within ledger + book_type + period."},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "book_type", "type": "enum(ACCOUNTING|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Posted|Reversed|Superseded)", "required": true},
    {"name": "calculated_total", "type": "money", "required": true},
    {"name": "posted_total", "type": "money", "required": true},
    {"name": "asset_count", "type": "int", "required": true},
    {"name": "exception_count", "type": "int", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reversal_journal_id", "type": "uuid", "required": false},
    {"name": "supersedes_run_id", "type": "ref(DepreciationRun)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "idempotency_key", "type": "string(120)", "required": true, "immutable": true},
    {"name": "lines", "type": "array(DepreciationLine)", "required": true}
  ],
  "invariants": [
    "calculated_total.amount = SUM(lines.amount.amount)",
    "status Posted requires journal_id and posted_at",
    "at most one Posted run exists per ledger_id + book_type + period_id, excluding reversed runs",
    "idempotency_key is unique"
  ],
  "lifecycle": "FAS-SM-002"
}
```

#### 2.1.10 DepreciationLine

```json
{
  "name": "DepreciationLine",
  "kind": "entity",
  "description": "Depreciation calculated for one asset book in one run.",
  "identity": ["depreciation_line_id"],
  "fields": [
    {"name": "depreciation_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_id", "type": "ref(DepreciationRun)", "required": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "asset_book_id", "type": "ref(AssetBook)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "cost_center_id", "type": "string(40)", "required": false},
    {"name": "department_id", "type": "string(40)", "required": false},
    {"name": "expense_account_purpose", "type": "string(40)", "required": true},
    {"name": "accumulated_account_purpose", "type": "string(40)", "required": true},
    {"name": "adjustment_type", "type": "enum(REGULAR|CATCH_UP|PRIOR_PERIOD|CORRECTION)", "required": true},
    {"name": "status", "type": "enum(Calculated|Posted|Reversed|Exception)", "required": true},
    {"name": "exception_reason", "type": "string(240)", "required": false}
  ],
  "invariants": [
    "amount.amount >= 0",
    "amount.currency = run.calculated_total.currency"
  ],
  "lifecycle": "Calculated → Posted or Exception; Posted → Reversed."
}
```

#### 2.1.11 AssetTransfer

```json
{
  "name": "AssetTransfer",
  "kind": "aggregate_root",
  "description": "A change of asset dimensions, class, custodian, or legal entity.",
  "identity": ["transfer_id"],
  "fields": [
    {"name": "transfer_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "transfer_type", "type": "enum(DIMENSION|RECLASSIFICATION|LEGAL_ENTITY|CUSTODIAN)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "from_values", "type": "object", "required": true, "description": "Previous class, location, department, cost center, project, custodian, or legal entity."},
    {"name": "to_values", "type": "object", "required": true},
    {"name": "reason", "type": "string(240)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed|Cancelled)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "approval_ref", "type": "string(64)", "required": false}
  ],
  "invariants": [
    "from_values <> to_values",
    "effective_date >= last posted depreciation date when the transfer changes depreciation dimensions",
    "status Posted requires journal_id when account determination changes"
  ],
  "lifecycle": "FAS-SM-003"
}
```

#### 2.1.12 AssetSplitMerge

```json
{
  "name": "AssetSplitMerge",
  "kind": "aggregate_root",
  "description": "A split of one asset into several, or a merge of several assets into one.",
  "identity": ["operation_id"],
  "fields": [
    {"name": "operation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "operation_type", "type": "enum(SPLIT|MERGE)", "required": true},
    {"name": "source_asset_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "target_asset_ids", "type": "array(uuid)", "required": true, "min_items": 1, "description": "Two or more for a split; exactly one for a merge."},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "allocation_basis", "type": "enum(FAIR_VALUE|AREA|UNITS|COST|CARRYING_AMOUNT)", "required": true},
    {"name": "allocation_factors", "type": "array(decimal(9,6))", "required": true},
    {"name": "rounding_residual_target", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Draft|Approved|Posted|Reversed)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "SUM(allocation_factors) = 1.000000 after residual allocation",
    "SUM(source cost) = SUM(target cost)",
    "SUM(source accumulated depreciation) = SUM(target accumulated depreciation)",
    "SUM(source accumulated impairment) = SUM(target accumulated impairment)",
    "SUM(source revaluation surplus) = SUM(target revaluation surplus)",
    "all source and target assets belong to one legal entity unless a LEGAL_ENTITY transfer is separately approved"
  ],
  "lifecycle": "Draft → Approved → Posted → Reversed."
}
```

#### 2.1.13 AssetRevaluation

```json
{
  "name": "AssetRevaluation",
  "kind": "aggregate_root",
  "description": "A revaluation of one asset book to fair value.",
  "identity": ["revaluation_id"],
  "fields": [
    {"name": "revaluation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "asset_book_id", "type": "ref(AssetBook)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "method", "type": "enum(GROSS_UP|NET_WRITE_OFF)", "required": true},
    {"name": "fair_value", "type": "money", "required": true},
    {"name": "carrying_before", "type": "money", "required": true},
    {"name": "gross_cost_before", "type": "money", "required": true},
    {"name": "accumulated_depreciation_before", "type": "money", "required": true},
    {"name": "accumulated_impairment_before", "type": "money", "required": true},
    {"name": "index_factor", "type": "decimal(18,12)", "required": false},
    {"name": "gross_cost_after", "type": "money", "required": true},
    {"name": "accumulated_depreciation_after", "type": "money", "required": true},
    {"name": "revaluation_change", "type": "money", "required": true, "description": "Positive for an increment, negative for a decrement."},
    {"name": "surplus_change", "type": "money", "required": true},
    {"name": "profit_or_loss_change", "type": "money", "required": true},
    {"name": "appraiser_ref", "type": "string(120)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "gross_cost_after.amount - accumulated_depreciation_after.amount - accumulated_impairment_before.amount = fair_value.amount",
    "revaluation_change.amount = fair_value.amount - carrying_before.amount",
    "surplus_change.amount + profit_or_loss_change.amount = revaluation_change.amount"
  ],
  "lifecycle": "FAS-SM-004"
}
```

#### 2.1.14 AssetImpairment

```json
{
  "name": "AssetImpairment",
  "kind": "aggregate_root",
  "description": "An impairment loss or its reversal for one asset book.",
  "identity": ["impairment_id"],
  "fields": [
    {"name": "impairment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "asset_book_id", "type": "ref(AssetBook)", "required": true},
    {"name": "test_date", "type": "date", "required": true},
    {"name": "indicator", "type": "string(240)", "required": true},
    {"name": "recoverable_amount", "type": "money", "required": true},
    {"name": "carrying_before", "type": "money", "required": true},
    {"name": "accumulated_impairment_before", "type": "money", "required": true},
    {"name": "impairment_loss", "type": "money", "required": true},
    {"name": "accumulated_impairment_after", "type": "money", "required": true},
    {"name": "reversal_of_impairment_id", "type": "ref(AssetImpairment)", "required": false},
    {"name": "reversal_amount", "type": "money", "required": true},
    {"name": "reversal_cap", "type": "money", "required": false, "description": "Carrying amount that would have existed without the prior impairment."},
    {"name": "cash_generating_unit_ref", "type": "string(64)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "impairment_loss.amount = MAX(0, carrying_before.amount - recoverable_amount.amount)",
    "accumulated_impairment_after.amount = accumulated_impairment_before.amount + impairment_loss.amount - reversal_amount.amount",
    "reversal_amount.amount <= reversal_cap.amount when reversal_cap exists",
    "reversal_amount.amount <= accumulated_impairment_before.amount",
    "asset_book.accumulated_impairment.amount >= 0"
  ],
  "lifecycle": "FAS-SM-004"
}
```

#### 2.1.15 AssetDisposal

```json
{
  "name": "AssetDisposal",
  "kind": "aggregate_root",
  "description": "Derecognition of an asset or a share of an asset.",
  "identity": ["disposal_id"],
  "fields": [
    {"name": "disposal_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "disposal_type", "type": "enum(SALE|SCRAP|RETIREMENT|DONATION|TRADE_IN|PARTIAL_SALE|CASUALTY|SPLIT|MERGE)", "required": true},
    {"name": "disposal_date", "type": "date", "required": true},
    {"name": "derecognition_percent", "type": "decimal(7,4)", "required": true, "description": "100.0000 for full disposal; less for partial."},
    {"name": "proceeds", "type": "money", "required": false},
    {"name": "costs_of_disposal", "type": "money", "required": false},
    {"name": "functional_proceeds", "type": "money", "required": false},
    {"name": "exchange_rate", "type": "rate", "required": false},
    {"name": "derecognized_cost", "type": "money", "required": true},
    {"name": "derecognized_accumulated_depreciation", "type": "money", "required": true},
    {"name": "derecognized_accumulated_impairment", "type": "money", "required": true},
    {"name": "derecognized_revaluation_surplus", "type": "money", "required": true},
    {"name": "carrying_amount_derecognized", "type": "money", "required": true},
    {"name": "gain_loss", "type": "money", "required": true, "description": "Positive gain, negative loss."},
    {"name": "buyer_ref", "type": "string(120)", "required": false},
    {"name": "trade_in_asset_id", "type": "ref(Asset)", "required": false},
    {"name": "approval_ref", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed|Cancelled)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "reserve_transfer_journal_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "derecognized_cost.amount = asset_book.cost.amount * derecognition_percent / 100",
    "carrying_amount_derecognized.amount = derecognized_cost.amount - derecognized_accumulated_depreciation.amount - derecognized_accumulated_impairment.amount",
    "gain_loss.amount = functional_proceeds.amount - costs_of_disposal.amount - carrying_amount_derecognized.amount when disposal_type NOT IN (SPLIT, MERGE)",
    "gain_loss.amount = 0 when disposal_type IN (SPLIT, MERGE)",
    "derecognized_revaluation_surplus.amount <= asset_book.revaluation_surplus.amount",
    "partial disposal leaves the asset status Active or Impaired"
  ],
  "lifecycle": "FAS-SM-005"
}
```

#### 2.1.16 HeldForSale

```json
{
  "name": "HeldForSale",
  "kind": "aggregate_root",
  "description": "Classification of an asset as held for sale under IFRS 5.",
  "identity": ["held_for_sale_id"],
  "fields": [
    {"name": "held_for_sale_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "classification_date", "type": "date", "required": true},
    {"name": "carrying_before", "type": "money", "required": true},
    {"name": "fair_value_less_costs_to_sell", "type": "money", "required": true},
    {"name": "write_down", "type": "money", "required": true},
    {"name": "expected_disposal_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Classified|Sold|Reclassified|Cancelled)", "required": true},
    {"name": "impairment_id", "type": "ref(AssetImpairment)", "required": false},
    {"name": "disposal_id", "type": "ref(AssetDisposal)", "required": false}
  ],
  "invariants": [
    "write_down.amount = MAX(0, carrying_before.amount - fair_value_less_costs_to_sell.amount)",
    "no depreciation is posted for periods after classification_date while status = Classified",
    "status Sold requires disposal_id"
  ],
  "lifecycle": "Classified → Sold, Reclassified, or Cancelled."
}
```

#### 2.1.17 PhysicalCount

```json
{
  "name": "PhysicalCount",
  "kind": "aggregate_root",
  "description": "A planned physical verification of assets.",
  "identity": ["count_id"],
  "fields": [
    {"name": "count_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_number", "type": "string(32)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "count_date", "type": "date", "required": true},
    {"name": "scope", "type": "object", "required": true, "description": "Class, location, department, custodian, or tag range included."},
    {"name": "status", "type": "enum(Planned|InProgress|Counted|Reviewed|Closed|Reopened|Cancelled)", "required": true},
    {"name": "custodian_signoff_ref", "type": "string(64)", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "lines", "type": "array(CountLine)", "required": true}
  ],
  "invariants": [
    "count_date is not in a PermanentlyClosed period",
    "status Closed requires approved_by and custodian_signoff_ref",
    "every asset in scope has exactly one CountLine"
  ],
  "lifecycle": "FAS-SM-006"
}
```

#### 2.1.18 CountLine

```json
{
  "name": "CountLine",
  "kind": "entity",
  "description": "The recorded result for one asset or one unregistered tag.",
  "identity": ["count_line_id"],
  "fields": [
    {"name": "count_line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "count_id", "type": "ref(PhysicalCount)", "required": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": false},
    {"name": "tag_code", "type": "string(40)", "required": false},
    {"name": "expected_location_id", "type": "string(40)", "required": false},
    {"name": "found_location_id", "type": "string(40)", "required": false},
    {"name": "result", "type": "enum(FOUND|MISSING|MISLOCATED|UNREGISTERED|DAMAGED)", "required": true},
    {"name": "condition_note", "type": "string(240)", "required": false},
    {"name": "adjustment_ref", "type": "string(64)", "required": false},
    {"name": "counted_by", "type": "uuid", "required": true},
    {"name": "counted_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "asset_id is null only when result = UNREGISTERED",
    "result UNREGISTERED requires tag_code",
    "MISSING and MISLOCATED lines require an adjustment_ref before the count is Closed"
  ],
  "lifecycle": "Recorded → Adjusted (through the count closure)."
}
```

#### 2.1.19 AssetTag

```json
{
  "name": "AssetTag",
  "kind": "entity",
  "description": "A physical identification tag issued for an asset.",
  "identity": ["tag_id"],
  "fields": [
    {"name": "tag_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "tag_code", "type": "string(40)", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "issued_date", "type": "date", "required": true},
    {"name": "issued_to_ref", "type": "string(64)", "required": false, "description": "Custodian or location reference."},
    {"name": "status", "type": "enum(Issued|Returned|Lost|Replaced|Void)", "required": true},
    {"name": "replacement_of_tag_id", "type": "ref(AssetTag)", "required": false},
    {"name": "void_reason", "type": "string(240)", "required": false}
  ],
  "invariants": [
    "tag_code is unique",
    "an asset has at most one tag with status Issued",
    "status Replaced requires replacement_of_tag_id on the new tag"
  ],
  "lifecycle": "Issued → Returned, Lost, Replaced, or Void."
}
```

#### 2.1.20 InsurancePolicy

```json
{
  "name": "InsurancePolicy",
  "kind": "entity",
  "description": "Business tracking of insurance cover for assets.",
  "identity": ["policy_id"],
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_number", "type": "string(60)", "required": true},
    {"name": "insurer_ref", "type": "string(120)", "required": true},
    {"name": "coverage_type", "type": "enum(ALL_RISK|FIRE|THEFT|MACHINE_BREAKDOWN|LIABILITY|OTHER)", "required": true},
    {"name": "coverage_amount", "type": "money", "required": true},
    {"name": "deductible", "type": "money", "required": false},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "premium_amount", "type": "money", "required": false},
    {"name": "asset_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "claim_refs", "type": "array(string(60))", "required": false},
    {"name": "status", "type": "enum(Active|Expired|Cancelled)", "required": true}
  ],
  "invariants": [
    "start_date < end_date",
    "coverage_amount.amount >= 0",
    "an expired policy has no asset classification effect"
  ],
  "lifecycle": "Active → Expired or Cancelled."
}
```

#### 2.1.21 Warranty

```json
{
  "name": "Warranty",
  "kind": "entity",
  "description": "Manufacturer or supplier warranty cover for an asset.",
  "identity": ["warranty_id"],
  "fields": [
    {"name": "warranty_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "ref(Asset)", "required": true},
    {"name": "provider_ref", "type": "string(120)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "coverage_terms", "type": "string(500)", "required": false},
    {"name": "claim_refs", "type": "array(string(60))", "required": false},
    {"name": "status", "type": "enum(Active|Expired|Void)", "required": true}
  ],
  "invariants": [
    "start_date < end_date",
    "end_date >= asset.in_service_date"
  ],
  "lifecycle": "Active → Expired or Void."
}
```

#### 2.1.22 AssetRegisterSnapshot

```json
{
  "name": "AssetRegisterSnapshot",
  "kind": "entity",
  "description": "Period-end register totals used for roll-forward and GNL reconciliation.",
  "identity": ["snapshot_id"],
  "fields": [
    {"name": "snapshot_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "asset_class_id", "type": "ref(AssetClass)", "required": false, "description": "Null for a ledger-level snapshot."},
    {"name": "opening_cost", "type": "money", "required": true},
    {"name": "additions", "type": "money", "required": true},
    {"name": "cip_transfers", "type": "money", "required": true},
    {"name": "revaluation_increment", "type": "money", "required": true},
    {"name": "disposals_cost", "type": "money", "required": true},
    {"name": "closing_cost", "type": "money", "required": true},
    {"name": "opening_accumulated_depreciation", "type": "money", "required": true},
    {"name": "depreciation_charge", "type": "money", "required": true},
    {"name": "revaluation_accumulated_depreciation", "type": "money", "required": true},
    {"name": "disposals_accumulated_depreciation", "type": "money", "required": true},
    {"name": "closing_accumulated_depreciation", "type": "money", "required": true},
    {"name": "opening_accumulated_impairment", "type": "money", "required": true},
    {"name": "impairment_charge", "type": "money", "required": true},
    {"name": "impairment_reversal", "type": "money", "required": true},
    {"name": "disposals_accumulated_impairment", "type": "money", "required": true},
    {"name": "closing_accumulated_impairment", "type": "money", "required": true},
    {"name": "closing_carrying_amount", "type": "money", "required": true},
    {"name": "tied_to_gl", "type": "bool", "required": true}
  ],
  "invariants": [
    "closing_cost.amount = opening_cost.amount + additions.amount + cip_transfers.amount + revaluation_increment.amount - disposals_cost.amount",
    "closing_accumulated_depreciation.amount = opening_accumulated_depreciation.amount + depreciation_charge.amount + revaluation_accumulated_depreciation.amount - disposals_accumulated_depreciation.amount",
    "closing_accumulated_impairment.amount = opening_accumulated_impairment.amount + impairment_charge.amount - impairment_reversal.amount - disposals_accumulated_impairment.amount",
    "closing_carrying_amount.amount = closing_cost.amount - closing_accumulated_depreciation.amount - closing_accumulated_impairment.amount"
  ],
  "lifecycle": "Created at period close; immutable thereafter."
}
```

### 2.2 External Entity Views

FAS depends on the following data owned by other business domains. Each view states the fields FAS
relies on, the owner, freshness, and fallback. FAS never writes these entities.

#### 2.2.1 LedgerView

```json
{
  "name": "LedgerView",
  "owner": "General Ledger",
  "purpose": "Identify the accounting book, functional currency, chart of accounts, and fiscal calendar for postings.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "ledger_type", "type": "enum(PRIMARY|SECONDARY|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at asset capitalization and at every posting; the asset book keeps the ledger_id.",
  "fallback": "If GNL is unavailable, FAS uses the locally configured ledger reference and the journal stub defined in §7.7."
}
```

#### 2.2.2 AccountingPeriodView

```json
{
  "name": "AccountingPeriodView",
  "owner": "General Ledger",
  "purpose": "Determine whether a posting date falls in a period that accepts the journal.",
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Queried when a journal is submitted and when a depreciation run is calculated.",
  "fallback": "If GNL is unavailable, FAS queues the journal and reports the document as pending posting; it does not assume the period is open."
}
```

#### 2.2.3 AccountPurposeView

```json
{
  "name": "AccountPurposeView",
  "owner": "General Ledger",
  "purpose": "Resolve an account purpose to a valid account in the ledger's chart.",
  "fields": [
    {"name": "account_purpose", "type": "string(40)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "dimension_requirements", "type": "array(string(40))", "required": false}
  ],
  "freshness": "Read when a journal is prepared; the journal carries the resolved account code.",
  "fallback": "If unavailable, FAS prepares the journal with the purpose only and the stub resolves it from the locally configured mapping."
}
```

#### 2.2.4 SupplierInvoiceView

```json
{
  "name": "SupplierInvoiceView",
  "owner": "Accounts Payable",
  "purpose": "Provide the acquisition evidence and capitalizable amount for an asset purchased on a supplier invoice.",
  "fields": [
    {"name": "invoice_id", "type": "uuid", "required": true},
    {"name": "invoice_number", "type": "string(60)", "required": true},
    {"name": "supplier_id", "type": "uuid", "required": true},
    {"name": "supplier_name", "type": "string(200)", "required": true},
    {"name": "invoice_date", "type": "date", "required": true},
    {"name": "posting_date", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "lines", "type": "array(object)", "required": true, "description": "Each line: line_ref, description, net_amount, tax_amount, recoverable_tax_amount, capitalizable_flag, asset_class_hint, dimensions."},
    {"name": "total_net_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Posted|Reversed)", "required": true}
  ],
  "freshness": "Read at capitalization candidate creation; the asset stores an immutable reference and amount.",
  "fallback": "Without ACP, the accountant enters the invoice reference and capitalizable amount manually."
}
```

#### 2.2.5 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency",
  "purpose": "Convert a foreign-currency acquisition or disposal amount into the ledger functional currency.",
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "status", "type": "enum(Published|Unpublished)", "required": true}
  ],
  "freshness": "Read once at capitalization or disposal; the selected rate and date are snapshotted on the asset or disposal.",
  "fallback": "Without MCR, only the functional currency is used; a foreign-currency acquisition is blocked unless a manual rate is approved."
}
```

#### 2.2.6 CustodianView

```json
{
  "name": "CustodianView",
  "owner": "Human Resources",
  "purpose": "Identify an employee who is accountable for an asset and whether that employee is active.",
  "fields": [
    {"name": "employee_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "display_name", "type": "string(120)", "required": true},
    {"name": "department_id", "type": "string(40)", "required": false},
    {"name": "location_id", "type": "string(40)", "required": false},
    {"name": "status", "type": "enum(Active|OnLeave|Suspended|Terminated)", "required": true}
  ],
  "freshness": "Read at custodian assignment and at physical count; the asset stores the employee identifier, not the name.",
  "fallback": "Without HRS, the custodian is a free-text or external reference and no status validation occurs."
}
```

#### 2.2.7 ApprovalPolicyView

```json
{
  "name": "ApprovalPolicyView",
  "owner": "Governance",
  "purpose": "Determine the approval steps required for a capitalization, disposal, revaluation, or impairment.",
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "object_type", "type": "enum(CAPITALIZATION|DISPOSAL|REVALUATION|IMPAIRMENT|LIFE_CHANGE|COUNT_ADJUSTMENT)", "required": true},
    {"name": "threshold_min", "type": "money", "required": false},
    {"name": "threshold_max", "type": "money", "required": false},
    {"name": "steps", "type": "array(object)", "required": true, "description": "Each step: sequence, required_role, threshold."},
    {"name": "delegation_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read when approval is requested; the approval evidence stores the policy and steps applied.",
  "fallback": "If governance is unavailable, FAS applies the local approval matrix in §9.2 and records it as the policy applied."
}
```

### 2.3 Entity Relationships

```text
AssetClass 1 ─── * Asset
AssetClass 1 ─── * DepreciationPolicy (per book type, versioned)
Asset     1 ─── * AssetBook (one per ledger + book type)
Asset     1 ─── * AssetCostComponent
Asset     1 ─── 0..1 AssetTag
Asset     1 ─── 0..* Asset (components, through parent_asset_id)
Asset     1 ─── 0..1 Warranty
Asset     1 ─── 0..1 InsurancePolicy (policy may cover many assets)
AssetBook 1 ─── * DepreciationSchedule (versioned, one Active)
DepreciationSchedule 1 ─── * DepreciationScheduleLine
DepreciationRun 1 ─── * DepreciationLine
Asset     1 ─── * AssetTransfer
Asset     1 ─── * AssetRevaluation
Asset     1 ─── * AssetImpairment
Asset     1 ─── * AssetDisposal
Asset     1 ─── 0..1 HeldForSale
CIPRecord 1 ─── 0..1 Asset (on transfer)
PhysicalCount 1 ─── * CountLine
AssetSplitMerge * ─── * Asset (source and target)
AssetRegisterSnapshot 0..1 ─── * AssetClass (per period and class)
```

Cardinality rules:

- An asset has exactly one active `AssetBook` per ledger and book type. A management book may exist
  without postings.
- An asset with `component_type = SIGNIFICANT_COMPONENT` has a parent asset. The parent's cost must
  equal the sum of its components' costs when the parent is fully componentized; the parent itself
  is not depreciated.
- A schedule belongs to one asset book. A new schedule version supersedes, but never edits, the
  previous version.
- A disposal belongs to one asset. A partial disposal leaves the asset and its book active; a full
  disposal closes both.
- A count line belongs to one count; an asset appears at most once per count.

### 2.4 State Machines and Lifecycles

#### 2.4.1 FAS-SM-001 — Asset lifecycle

| ID | State | Meaning |
|---|---|---|
| FAS-SM-001 | Asset | From planned acquisition to disposal or retirement. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Register planned asset | Class active; required fields present | Planned | Asset number allocated; no journal |
| Planned | Classify as construction in progress | CIP record exists or is created | CIP | CIP record linked |
| Planned | Capitalize | Approval satisfied; cost ≥ threshold or override; journal accepted | Active | `AssetBook` created; schedule generated; capitalization journal posted; `evt.fas.asset.capitalized` |
| CIP | Transfer to in-service | Readiness confirmed; CIP transfer approved; journal accepted | Active | CIP closed; cost moved to asset; schedule starts; `evt.fas.asset.capitalized` |
| Active | Post impairment | Impairment approved; recoverable amount below carrying | Impaired | Impairment journal posted; depreciation recalculated; `evt.fas.asset.impaired` |
| Impaired | Reverse impairment in full | Reversal approved and within cap | Active | Reversal journal posted; schedule recalculated |
| Active, Impaired | Classify held for sale | IFRS 5 criteria met; approved | HeldForSale | Depreciation suspended; write-down posted if required; `evt.fas.asset.transferred` |
| HeldForSale | Sale lapses | Reclassification approved | Active or Impaired | Depreciation resumes prospectively; catch-up per policy |
| Active, Impaired, HeldForSale | Dispose | Disposal approved; disposal date ≥ in-service date; journal accepted | Disposed | Derecognition and reserve journals posted; schedule completed; `evt.fas.asset.disposed` |
| Active, Impaired | Retire without proceeds | Retirement approved; journal accepted | Retired | Loss posted; schedule completed; `evt.fas.asset.disposed` |
| Planned | Cancel | No capitalization journal exists | Cancelled | Number retired; no reuse |
| Disposed, Retired, Cancelled | — | Terminal | — | Record immutable except reversal of the disposing event |

`Cancelled` is an FAS-local state for a planned asset that is never capitalized; the asset number is
retired and never reused.

A reversal of a posted disposal returns the asset to its prior state (`Active` or `Impaired`), reverses
the disposal journal and the reserve transfer, and reopens the schedule from the period after the
disposal date.

#### 2.4.2 FAS-SM-002 — Depreciation run lifecycle

| ID | State | Meaning |
|---|---|---|
| FAS-SM-002 | Depreciation run | From calculation to posting or reversal. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create run | Ledger, book type, and period selected | Draft | No lines, no journal |
| Draft | Calculate run | Period open or soft-closed; no active posted run for ledger + book + period | Calculated | Lines calculated; exceptions identified; no journal |
| Calculated | Approve | Approver authorized; run total within tolerance; exceptions reviewed | Approved | Approval evidence stored |
| Calculated | Auto-approve | CFG-007 does not require approval for this ledger | Approved | Approval evidence records that approval was not required |
| Approved | Post | Journal accepted; period still open | Posted | One journal per ledger; lines marked Posted; `evt.fas.depreciation.posted` |
| Calculated | Supersede | A corrected calculation is requested | Superseded | Previous calculation retained for audit |
| Posted | Reverse | Reversal authorized; no later period posted for the same asset books | Reversed | Reversal journal; lines Reversed; `evt.fas.depreciation.reversed` |
| Approved | Cancel | Posting no longer required | Superseded | No journal |
| Reversed | — | Terminal for that run | — | A new run may be calculated |

#### 2.4.3 FAS-SM-003 — Transfer lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create transfer | Asset active or impaired | Draft | No change to register |
| Draft | Submit | Effective date and target values present | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; SoD satisfied | Approved | Approval evidence stored |
| Approved | Post | Journal accepted where required; effective date not before last depreciation | Posted | Register dimensions or class changed; reclassification journal where account determination changes; `evt.fas.asset.transferred` |
| Posted | Reverse | No later depreciation posted under the new dimensions | Reversed | Register restored; reversal journal |
| Draft, Submitted | Cancel | — | Cancelled | No effect |

#### 2.4.4 FAS-SM-004 — Revaluation and impairment lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create revaluation or impairment | Asset active or impaired; book active | Draft | Calculation stored |
| Draft | Submit | Fair value or recoverable amount present; supporting evidence referenced | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; policy frequency satisfied | Approved | Approval evidence stored |
| Approved | Post | Journal accepted; period open | Posted | Book values updated; schedule regenerated; event published |
| Posted | Reverse | No later revaluation for the same asset book in the same period | Reversed | Prior values restored; reversal journal |

#### 2.4.5 FAS-SM-005 — Disposal lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Create disposal | Asset active, impaired, or held for sale; disposal date ≥ in-service date | Draft | No register change |
| Draft | Submit | Proceeds, costs, and buyer evidence present; approval policy resolved | Submitted | Approval request raised |
| Submitted | Approve | Approver authorized; custodian is not the sole approver | Approved | Approval evidence stored |
| Approved | Post | Journal accepted; depreciation posted through disposal date | Posted | Asset derecognized; gain/loss and reserve journals; status Disposed/Retired; `evt.fas.asset.disposed` |
| Posted | Reverse | Period of the disposal journal is open or soft-closed with authority | Reversed | Asset restored; journals reversed |
| Draft, Submitted | Cancel | — | Cancelled | No effect |

#### 2.4.6 FAS-SM-006 — Physical count lifecycle

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Plan count | Scope defined; count date not permanently closed | Planned | Count lines generated for assets in scope |
| Planned | Start count | Count team assigned | InProgress | Count lines open for recording |
| InProgress | Complete recording | All in-scope assets recorded | Counted | Variance summary produced |
| Counted | Review | Variances investigated; explanations recorded | Reviewed | Review evidence stored |
| Reviewed | Approve and close | Custodian sign-off; adjustments approved | Closed | Adjustments posted; `evt.fas.count.completed` |
| Closed | Reopen | Authority; reason recorded | Reopened | Additional lines allowed; prior evidence retained |
| Reopened | Complete additional recording | All reopened lines recorded | Counted | Additional evidence retained; variance summary refreshed |
| Planned | Cancel | — | Cancelled | No effect |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| FAS-INV-01 | Capitalized cost equals the sum of its capitalized cost components, less reversing components. | At capitalization and cost adjustment |
| FAS-INV-02 | For a fully componentized parent, parent cost equals the sum of component costs; the parent is not depreciated separately. | At componentization, split, merge, disposal |
| FAS-INV-03 | Carrying amount = cost − accumulated depreciation − accumulated impairment, and is never negative. | Continuously after every posting |
| FAS-INV-04 | Accumulated depreciation never exceeds cost − salvage value for the book, except for the effect of a revaluation. | At schedule generation and each run |
| FAS-INV-05 | A depreciation run's posted total equals the sum of its posted lines and the amount of its journal. | At posting and reversal |
| FAS-INV-06 | Exactly one depreciation schedule is Active per asset book. | At schedule creation |
| FAS-INV-07 | A posted depreciation run is immutable; correction is by reversal and a new run. | At reversal |
| FAS-INV-08 | No depreciation is posted for an asset after its disposal date or while it is held for sale. | At run calculation |
| FAS-INV-09 | Revaluation surplus equals cumulative revaluation increments recognized in OCI, less transfers to retained earnings and amounts derecognized on disposal. | At revaluation, reserve transfer, disposal |
| FAS-INV-10 | An impairment reversal never raises carrying amount above the amount that would have existed without the prior impairment. | At reversal posting |
| FAS-INV-11 | A full disposal derecognizes 100% of cost, accumulated depreciation, accumulated impairment, and related revaluation surplus. | At disposal posting |
| FAS-INV-12 | A partial disposal derecognizes the same percentage of cost, accumulated depreciation, accumulated impairment, and related revaluation surplus. | At disposal posting |
| FAS-INV-13 | Sum of source carrying amounts equals sum of target carrying amounts in a split or merge, with any residual assigned to the designated target. | At split/merge posting |
| FAS-INV-14 | Every posted journal has a unique `source_event_id` per ledger; a duplicate request returns the original journal. | At every posting |
| FAS-INV-15 | The register's cost, accumulated depreciation, and accumulated impairment for a ledger equal the corresponding GNL account balances at period close. | At period close |
| FAS-INV-16 | An asset in `Disposed` or `Retired` status has a posted disposal and no unposted depreciation. | At disposal and period close |
| FAS-INV-17 | Capitalization date and in-service date are not earlier than acquisition date; disposal date is not earlier than in-service date. | At entry and posting |
| FAS-INV-18 | A tax book and an accounting book for the same asset have independent schedules and never share accumulated depreciation. | At schedule generation |
| FAS-INV-19 | Every policy applied to an asset is snapshotted at capitalization and changes only through an approved, effective-dated policy change. | At capitalization and policy change |
| FAS-INV-20 | The period roll-forward closes: opening + additions + CIP transfers + revaluation increment − disposals = closing, for cost, accumulated depreciation, and accumulated impairment independently. | At period close |

---

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Every
requirement is acceptable with the stubs defined in §7.8.

### 3.1 Asset Classes and Accounting Policy

#### FAS-FR-001 — Maintain the asset class hierarchy

- **Priority:** Must
- **Actors:** Fixed Asset Manager, Fixed Asset Accountant
- **Statement:** The module shall maintain a hierarchy of asset classes, each with a unique class
  code per legal entity, a parent class or no parent, a default depreciation policy, an account
  determination, a capitalization threshold basis, a numbering sequence, and an active or inactive
  status.
- **Preconditions:** The legal entity exists and the actor is authorized to maintain classes.
- **Trigger:** Creation of a new class or a change to an existing class.
- **Outcome:** An `AssetClass` exists with its effective-dated configuration; a cycle in the
  hierarchy is impossible.
- **Rules:** FAS-BR-001, FAS-BR-004
- **Acceptance criteria:**
  1. Given an active legal entity, when a root class is created with a unique code and a valid
     policy, then the class is available for asset registration.
  2. Given class A is a parent of class B, when B is proposed as the parent of A, then the module
     rejects the change with FAS-E-002 and leaves the hierarchy unchanged.
  3. Given an inactive class, when a new asset is registered against it, then the module rejects the
     asset with FAS-E-002.

#### FAS-FR-002 — Define depreciation policy per class and book type

- **Priority:** Must
- **Actors:** Fixed Asset Manager, Tax Accountant
- **Statement:** The module shall record, per asset class and book type, an effective-dated
  depreciation policy containing the method, convention, useful life, salvage percentage, declining
  rate basis and factor, switch-to-straight-line flag, statutory parameters, and proration basis.
- **Preconditions:** The class exists; the actor has policy authority.
- **Outcome:** A `DepreciationPolicy` version is created in `Draft`, then `Active` after approval;
  previous versions become `Superseded`.
- **Rules:** FAS-BR-004, FAS-BR-038
- **Acceptance criteria:**
  1. Given an active class with no policy for the tax book, when a tax policy with a 60-month life
     and a 30% declining rate is activated, then new tax books for that class use that policy.
  2. Given an active accounting policy effective 2026-01-01, when a second accounting policy with
     the same class, book type, and an overlapping effective range is activated, then the module
     rejects it with FAS-E-003.
  3. Given a policy where the useful life is zero, when activation is attempted, then the module
     rejects it with FAS-E-008.

#### FAS-FR-003 — Determine accounts and required attributes by class

- **Priority:** Must
- **Actors:** Fixed Asset Manager
- **Statement:** The module shall map each asset class to the account purposes for asset cost,
  accumulated depreciation, depreciation expense, disposal gain, disposal loss, impairment, and
  revaluation surplus, and shall declare the master-data attributes that are mandatory for assets in
  that class.
- **Preconditions:** The class exists; the account purposes exist in the ledger or in the local
  mapping table.
- **Outcome:** Capitalization and subsequent postings resolve the configured purposes; missing
  mandatory attributes block capitalization but not registration.
- **Rules:** FAS-BR-001, FAS-BR-003
- **Acceptance criteria:**
  1. Given a class configured with `ASSET_COST` and `ACCUMULATED_DEPRECIATION`, when an asset is
     capitalized, then the journal lines carry the class's mapped account codes.
  2. Given a class where `serial_number` is mandatory and an asset is registered without one, when
     capitalization is attempted, then the module rejects it with FAS-E-002.
  3. Given a class whose configured account is invalid in the ledger, when capitalization is
     attempted, then the ledger rejects the journal with GNL-E-002 and the asset remains `Planned`
     with the error recorded.

#### FAS-FR-004 — Approve and effective-date policy changes

- **Priority:** Must
- **Actors:** Fixed Asset Manager, Controller
- **Statement:** The module shall require approval for any change to a class, policy, threshold, or
  account determination, shall apply the change from its effective date, and shall not change
  depreciation already posted or the policy snapshot of an existing asset book except through an
  approved asset-level policy change.
- **Preconditions:** The change is requested by an authorized actor and does not fall in a closed
  period.
- **Outcome:** A new policy version or class version exists; existing snapshots remain unchanged;
  audit evidence records before and after values.
- **Rules:** FAS-BR-004, FAS-BR-019
- **Acceptance criteria:**
  1. Given a life change effective 2027-01-01, when it is approved on 2026-11-15, then 2026
     depreciation is unchanged and the new life applies from 2027.
  2. Given an asset capitalized in 2025 with a 60-month life, when the class life is changed to 48
     months in 2026, then the asset's 2025 and 2026 posted depreciation remain as calculated and a
     separate approved asset-level life change is required to change its future schedule.
  3. Given a policy change submitted without the required approval, when activation is attempted,
     then the module rejects it with FAS-E-012.

### 3.2 Asset Master Data

#### FAS-FR-005 — Register an asset

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall register an asset with a unique asset number, description, asset
  class, legal entity, acquisition date, transaction currency, acquisition source, and status
  `Planned`, and shall not create any accounting entry or depreciation schedule at registration.
- **Preconditions:** The asset class is active; the legal entity is active; the acquisition date is
  not in a permanently closed period.
- **Outcome:** An `Asset` in status `Planned` with an allocated number from the class sequence.
- **Rules:** FAS-BR-005, FAS-BR-002
- **Acceptance criteria:**
  1. Given an active class, when an asset is registered with the required fields, then a `Planned`
     asset exists with a number and no journal.
  2. Given an existing asset number, when a second asset requests the same number, then the module
     rejects it with FAS-E-001 and preserves the first asset.
  3. Given an acquisition date of 2026-12-31 and an in-service date of 2026-11-30, when registration
     is attempted, then the module rejects it with FAS-E-007.

#### FAS-FR-006 — Maintain asset dimensions and custodian

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Custodian, Fixed Asset Manager
- **Statement:** The module shall record the asset's location, department, cost center, project,
  and custodian, shall use the custodian reference supplied by Human Resources when that peer is
  available, and shall reject a new custodian assignment when the referenced employee is terminated.
- **Preconditions:** The asset exists; the dimension values are valid in the ledger; the custodian
  reference is resolvable when HRS is available.
- **Outcome:** The asset carries current dimension and custodian values; changes after capitalization
  follow the transfer process in FAS-FR-032.
- **Rules:** FAS-BR-013
- **Interfaces:** EXT-FAS-HRS-01
- **Acceptance criteria:**
  1. Given HRS is available and an active employee, when the employee is assigned as custodian, then
     the asset stores the employee identifier and the assignment is audited.
  2. Given HRS reports the employee as terminated, when a new assignment of that employee is
     attempted, then the module rejects it with FAS-E-009.
  3. Given HRS is unavailable, when a free-text custodian reference is entered, then the asset stores
     it and the register marks the custodian as externally referenced.

#### FAS-FR-007 — Record asset identity and protection attributes

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Insurance Officer
- **Statement:** The module shall record the serial number, physical tag, warranty, and insurance
  policy for an asset where those attributes apply, shall enforce uniqueness of an issued tag, and
  shall retain the asset's identity history when a tag is replaced.
- **Preconditions:** The asset exists; the tag code is unique.
- **Outcome:** `AssetTag`, `Warranty`, and `InsurancePolicy` records are linked to the asset.
- **Rules:** FAS-BR-005
- **Acceptance criteria:**
  1. Given an asset without a tag, when a tag is issued, then the tag status is `Issued` and the asset
     references it.
  2. Given an issued tag, when the same tag code is issued to another asset, then the module rejects
     it with FAS-E-001.
  3. Given a lost tag, when a replacement is issued, then the new tag records the replaced tag and
     the old tag becomes `Replaced`.

#### FAS-FR-008 — Control master-data changes and snapshot capitalized policy

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall snapshot the depreciation method, convention, useful life,
  salvage percentage, rate basis, and statutory parameters onto each asset book at capitalization,
  and shall require an approved, effective-dated change for any later modification of those values.
- **Preconditions:** The asset is capitalized; the change is authorized.
- **Outcome:** The asset book carries an immutable policy snapshot until an approved change creates a
  new snapshot and schedule version; descriptive changes are audited.
- **Rules:** FAS-BR-004, FAS-BR-019
- **Acceptance criteria:**
  1. Given an asset capitalized under a 60-month straight-line policy, when the class policy later
     changes, then the asset book snapshot remains 60 months straight line.
  2. Given an asset description change, when it is saved, then the audit trail records the before and
     after values and no journal is produced.
  3. Given a salvage value change without approval, when saving is attempted, then the module rejects
     it with FAS-E-012.

### 3.3 Acquisition and Capitalization

#### FAS-FR-009 — Capitalize an asset from a supplier invoice

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Accounts Payable Specialist, Capitalization Approver
- **Statement:** The module shall create a capitalization candidate from a posted supplier invoice
  line marked as capitalizable, shall validate the invoice reference and capitalizable amount with
  Accounts Payable, shall create the asset and its books, and shall post one capitalization journal
  per ledger.
- **Preconditions:** The invoice is `Posted` in ACP; the line is capitalizable; the class is active;
  the capitalization date is in an open or authorized soft-closed period; approval is satisfied.
- **Trigger:** Consumption of `evt.acp.invoice.posted`, receipt of EXT-ACP-FAS-01, or an explicit request for a candidate.
- **Outcome:** An `Active` asset exists with cost components, a book per ledger, an active schedule,
  and a posted capitalization journal; `evt.fas.asset.capitalized` is published.
- **Rules:** FAS-BR-001, FAS-BR-003, FAS-BR-006, FAS-BR-032, FAS-BR-034
- **Interfaces:** EXT-FAS-ACP-01, EXT-ACP-FAS-01, EXT-FAS-GNL-01, EXT-FAS-GNL-02, EXT-FAS-MCR-01,
  `evt.acp.invoice.posted`
- **Acceptance criteria:**
  1. Given a posted invoice line with net 12,000.00 USD, non-recoverable tax 600.00 USD, and
     recoverable tax 1,800.00 USD, when capitalized, then the asset cost is 12,600.00 USD and the
     journal debits `ASSET_COST` 12,600.00 and credits `ASSET_ACQUISITION_CLEARING` 12,600.00.
  2. Given a line already capitalized from the same invoice and line reference, when capitalization
     is attempted again, then the module rejects it with FAS-E-005 and does not post a second journal.
  3. Given a capitalizable amount of 4,500.00 USD and a threshold of 5,000.00 USD without an approved
     override, when capitalization is attempted, then the module rejects it with FAS-E-004.

#### FAS-FR-010 — Capitalize a direct acquisition manually

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Capitalization Approver
- **Statement:** The module shall allow an asset to be capitalized from manually entered cost
  components when no supplier invoice reference exists, recording the supplier reference as free
  text, the evidence reference, the cost components, and the approval.
- **Preconditions:** The class is active; cost evidence is referenced; approval is satisfied.
- **Outcome:** An `Active` asset with a posted capitalization journal; the source type of each cost
  component is `MANUAL`; the credit to `ASSET_ACQUISITION_CLEARING` is cleared by the payment or ACP
  posting outside FAS, and FAS reconciles the clearing balance rather than posting the payment.
- **Rules:** FAS-BR-001, FAS-BR-006, FAS-BR-007
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a manual acquisition of 25,000.00 USD with a 1,000.00 USD installation component, when
     capitalized, then the asset cost is 26,000.00 USD and two cost components exist.
  2. Given a manual acquisition without a referenced evidence document, when capitalization is
     attempted, then the module rejects it with FAS-E-006.
  3. Given a manual capitalization that duplicates an existing asset number, when saved, then the
     module rejects it with FAS-E-001.

#### FAS-FR-011 — Accumulate self-constructed asset costs in CIP

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Project Manager
- **Statement:** The module shall maintain a construction-in-progress record that accumulates
  capitalized materials, labour, and directly attributable costs, posts each accumulation to the
  `CIP` account purpose, and does not depreciate the CIP record.
- **Preconditions:** The CIP record is open; the class is active; the ledger period is open.
- **Outcome:** A `CIPRecord` with a running accumulated cost and posted journals; no depreciation
  schedule exists.
- **Rules:** FAS-BR-006, FAS-BR-007
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given an open CIP record, when 40,000.00 USD of materials and 15,000.00 USD of capitalized
     labour are added, then accumulated cost is 55,000.00 USD and the journals debit `CIP` and credit
     `CIP_COST_CLEARING`.
  2. Given an open CIP record in a closed period, when a cost is added, then the ledger rejects the
     journal with GNL-E-009 and no cost is accumulated.
  3. Given a CIP record, when a depreciation preview is run, then the CIP record contributes zero and
     is listed as excluded.

#### FAS-FR-012 — Transfer CIP to an in-service asset

- **Priority:** Must
- **Actors:** Project Manager, Fixed Asset Accountant, Capitalization Approver
- **Statement:** The module shall transfer all or a defined part of accumulated CIP cost to an
  in-service asset on a confirmed readiness date, post the transfer from `CIP` to `ASSET_COST`, start
  the depreciation schedule from the in-service date, and retain any untransferred CIP balance.
- **Preconditions:** Readiness is confirmed; the transfer is approved; the target class is active;
  the period is open.
- **Outcome:** The asset becomes `Active`; the CIP record is `Transferred` or remains `Open` with the
  residual balance; a catch-up depreciation run is used when the in-service date precedes the transfer
  posting date; `evt.fas.asset.capitalized` is published.
- **Rules:** FAS-BR-001, FAS-BR-006
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a CIP record with 80,000.00 USD accumulated cost, when fully transferred on 2026-09-30,
     then the asset cost is 80,000.00 USD, the CIP balance is zero, and depreciation starts under the
     class convention.
  2. Given a CIP record with 80,000.00 USD, when 50,000.00 USD is transferred, then the asset cost is
     50,000.00 USD and the CIP record remains open with 30,000.00 USD.
  3. Given a CIP transfer journal rejected for a closed period, when the error is returned, then the
     asset remains `Planned` and the CIP balance is unchanged.

#### FAS-FR-013 — Record a donated asset

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Capitalization Approver
- **Statement:** The module shall record a donated asset at its evidenced fair value on the donation
  date, credit `ASSET_DONATION_INCOME`, and create the same book, schedule, and register records as a
  purchased asset.
- **Preconditions:** Fair value evidence exists; the donation is approved; the class is active.
- **Outcome:** An `Active` asset with a `DONATION` cost component and a posted journal.
- **Rules:** FAS-BR-006, FAS-BR-034
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a donated vehicle with an independent valuation of 18,000.00 USD, when capitalized, then
     the asset cost is 18,000.00 USD and the journal credits `ASSET_DONATION_INCOME`.
  2. Given a donation with no valuation evidence, when capitalization is attempted, then the module
     rejects it with FAS-E-006.
  3. Given a donated asset, when depreciation is calculated, then it starts from the donation date
     under the class convention.

#### FAS-FR-014 — Record a transfer-in from another legal entity

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall record an asset transferred in from another legal entity at the
  transferring entity's net book value, preserving the original cost and accumulated depreciation,
  and shall post the intercompany payable in the receiving ledger.
- **Preconditions:** The transferring and receiving entities are active; the transfer is approved; the
  carrying amount is evidenced.
- **Outcome:** A new `Active` asset in the receiving entity, an intercompany payable, and a transfer
  record; the transferring entity's asset is disposed at the same net book value.
- **Rules:** FAS-BR-016
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given an asset with cost 100,000.00 USD and accumulated depreciation 35,000.00 USD, when
     transferred in, then the receiving asset is recorded at cost 100,000.00 USD, accumulated
     depreciation 35,000.00 USD, and an intercompany payable of 65,000.00 USD.
  2. Given a transfer-in without an intercompany reference, when posting is attempted, then the
     module rejects it with FAS-E-006.
  3. Given a transfer-in spanning two ledgers, when posted, then each ledger receives exactly one
     journal and the two journals are linked by the same source event.

#### FAS-FR-015 — Capture cost components and cost adjustments

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Capitalization Approver
- **Statement:** The module shall record each capitalized cost component separately, include
  purchase price, freight, installation, customs duty, non-recoverable tax, testing, and site
  preparation, exclude training, administration, and routine repairs, and support approved positive
  or negative cost adjustments after capitalization.
- **Preconditions:** The asset or CIP record exists; the component is supported by evidence; an
  adjustment is approved.
- **Outcome:** `AssetCostComponent` records sum to the asset cost; adjustments create new components
  and journals and regenerate the schedule prospectively.
- **Rules:** FAS-BR-006, FAS-BR-007
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a purchase price of 120,000.00 USD, freight of 3,500.00 USD, and installation of
     6,500.00 USD, when capitalized, then three components exist and the total cost is 130,000.00 USD.
  2. Given a training cost of 2,000.00 USD entered as a component, when capitalization is attempted,
     then the module rejects the component with FAS-E-006.
  3. Given a capitalized asset with cost 130,000.00 USD, when an approved 4,000.00 USD improvement is
     added, then the cost becomes 134,000.00 USD and the remaining depreciation is recalculated over
     the remaining life.

#### FAS-FR-016 — Apply the capitalization threshold decision

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall compare the acquisition cost with the threshold configured for the
  class and legal entity using the configured individual or group basis, shall record items below the
  threshold as period expense rather than assets, and shall require an approved override to
  capitalize below the threshold.
- **Preconditions:** The cost components are complete; the threshold is configured; the currency is
  converted to the ledger functional currency.
- **Outcome:** Either an asset is created and capitalized, or the cost is recorded in a
  threshold-decision record with an expense disposition and no asset; the decision is auditable.
- **Rules:** FAS-BR-001
- **Acceptance criteria:**
  1. Given a threshold of 5,000.00 USD on an individual basis, when ten chairs are purchased at
     600.00 USD each, then each item is below the threshold and the 6,000.00 USD total is expensed,
     not capitalized.
  2. Given the same purchase and a group basis that aggregates items of the same class and
     acquisition, when the 6,000.00 USD group is evaluated, then it is capitalized as one asset.
  3. Given a 4,000.00 USD item with an approved capitalization override, when capitalized, then the
     asset is created and the override is recorded with its approver and reason.

#### FAS-FR-017 — Approve capitalization and reverse a capitalization

- **Priority:** Must
- **Actors:** Capitalization Approver, Fixed Asset Accountant
- **Statement:** The module shall require the configured approval before a capitalization journal is
  posted, shall enforce segregation between asset creation and capitalization approval above the
  configured threshold, and shall allow a capitalization to be reversed only before any depreciation
  has been posted for the asset.
- **Preconditions:** The capitalization request is complete; the approver is authorized; no
  depreciation exists for a reversal.
- **Outcome:** Approval evidence is stored; a reversal restores the asset to `Cancelled`, reverses the
  capitalization journal, and retires the number; after depreciation, correction is by disposal or
  credit adjustment instead.
- **Rules:** FAS-BR-032
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a capitalization of 60,000.00 USD above a 50,000.00 USD approval threshold, when posted
     without approval, then the module rejects it with FAS-E-012.
  2. Given a posted capitalization with no depreciation, when reversed by an authorized actor, then
     the capitalization journal is reversed and the asset becomes `Cancelled`.
  3. Given a posted capitalization with one month of depreciation, when reversal is attempted, then
     the module rejects it with FAS-E-009 and directs the actor to a disposal or cost adjustment.

### 3.4 Componentization, Split, and Merge

#### FAS-FR-018 — Componentize an asset

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall allow an asset to be decomposed into significant components, each
  with its own cost, useful life, method, and depreciation schedule, shall not depreciate the parent
  separately, and shall require the sum of component costs to equal the parent cost.
- **Preconditions:** The parent asset is `Planned` or `Active`; the component lives and costs are
  evidenced; the change is approved.
- **Outcome:** The parent has `component_type = NONE` and children with
  `component_type = SIGNIFICANT_COMPONENT`; one schedule exists per component; the parent schedule is
  suspended.
- **Rules:** FAS-BR-028, FAS-BR-027
- **Acceptance criteria:**
  1. Given an asset with cost 120,000.00 USD, when componentized into a building component of
     108,000.00 USD over 360 months and an HVAC component of 12,000.00 USD over 120 months, then
     monthly depreciation is 300.00 + 100.00 = 400.00 USD and the parent posts nothing.
  2. Given component costs of 108,000.00 and 11,000.00 for a parent of 120,000.00, when componentization
     is attempted, then the module rejects it with FAS-E-006.
  3. Given a componentized asset, when a component is disposed, then only that component is
     derecognized and the parent remains active with the remaining components.

#### FAS-FR-019 — Split an asset

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall split one asset into two or more assets by a configured allocation
  basis, allocating cost, accumulated depreciation, accumulated impairment, and revaluation surplus
  pro rata, assigning any rounding residual to the designated target, and closing the source asset.
- **Preconditions:** The source asset is active; the split is approved; all targets belong to the same
  legal entity and currency.
- **Outcome:** Target assets carry the allocated amounts; the source asset becomes `Disposed` with a
  technical split disposal; total cost and accumulated depreciation are preserved.
- **Rules:** FAS-BR-027
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 150,000.00 USD, accumulated depreciation 45,000.00 USD, and a 60/40 fair-value split,
     then the targets carry 90,000.00/27,000.00 and 60,000.00/18,000.00 USD and the totals remain
     150,000.00 and 45,000.00 USD.
  2. Given allocation factors that sum to 0.999999 after residual assignment, when posting is
     attempted, then the module rejects it with FAS-E-022.
  3. Given a split where one target is in another legal entity, when posting is attempted, then the
     module rejects it with FAS-E-022 and requires a legal-entity transfer.

#### FAS-FR-020 — Merge assets

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall merge two or more assets of the same legal entity, class, and
  currency into one asset, summing cost, accumulated depreciation, accumulated impairment, and
  revaluation surplus, and assigning a remaining useful life by the configured cost-weighted or
  explicit method.
- **Preconditions:** All sources are active; the merge is approved; no source has an unposted
  depreciation or disposal.
- **Outcome:** A new target asset exists with the combined amounts and a schedule over the assigned
  remaining life; source assets become `Disposed` with a technical merge disposal.
- **Rules:** FAS-BR-027, FAS-BR-028
- **Acceptance criteria:**
  1. Given assets with costs 60,000.00 and 40,000.00 USD and accumulated depreciation 12,000.00 and
     8,000.00 USD, when merged, then the target cost is 100,000.00 USD and accumulated depreciation
     is 20,000.00 USD.
  2. Given sources in different legal entities, when merge is attempted, then the module rejects it
     with FAS-E-022.
  3. Given a merge, when the target is capitalized, then no new journal is posted for the combined
     cost because the amounts already exist in the ledger; only reclassification entries for changed
     account determination are posted.

### 3.5 Depreciation Methods and Conventions

#### FAS-FR-021 — Calculate straight-line depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall calculate straight-line depreciation as the depreciable amount
  divided by the useful life in months, prorated by the applicable convention, and shall generate a
  period-by-period schedule with the final period absorbing rounding.
- **Preconditions:** The asset book is active; the method is `STRAIGHT_LINE`; life is positive.
- **Outcome:** A schedule whose planned amounts sum to cost less salvage, or to the revalued carrying
  amount less salvage after a revaluation.
- **Rules:** FAS-BR-009
- **Calculations:** FAS-CALC-003, FAS-CALC-004, FAS-CALC-009
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, salvage 12,000.00 USD, life 60 months, in-service 2026-04-18, and
     mid-month convention, when the 2026 schedule is generated, then the 2026 charge is 15,300.00 USD
     and the carrying amount at 2026-12-31 is 104,700.00 USD.
  2. Given the same asset and full-month convention, then the 2026 charge is 16,200.00 USD.
  3. Given a final period where the calculated amount would exceed the remaining depreciable amount,
     then the charge is limited so accumulated depreciation equals cost less salvage exactly.

#### FAS-FR-022 — Calculate declining-balance and double-declining depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall calculate declining-balance depreciation by applying a fixed annual
  rate, or a factor divided by useful life, to the opening carrying amount for the period, shall
  support an optional switch to straight line over the remaining life, and shall stop at salvage
  value.
- **Preconditions:** The method is `DECLINING_BALANCE` or `DOUBLE_DECLINING_BALANCE`; the rate basis or
  factor is configured.
- **Outcome:** A schedule with a decreasing charge; the switch, when enabled, occurs in the first
  period where the straight-line charge over the remaining life exceeds the declining charge.
- **Rules:** FAS-BR-009
- **Calculations:** FAS-CALC-005, FAS-CALC-006
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, salvage 12,000.00 USD, a 30% annual fixed rate, monthly calculation,
     and full-month convention from April 2026, then the April 2026 charge is 3,000.00 USD and
     the 2026 charge is 24,451.74 USD.
  2. Given the same asset under double declining with a factor of 2.00 and a 5-year life, then the
     first monthly charge is 4,000.00 USD.
  3. Given an opening carrying amount of 2,020.00 USD, salvage of 2,000.00 USD, and a calculated
     charge of 60.00 USD, then only 20.00 USD is charged and the carrying amount equals salvage.

#### FAS-FR-023 — Calculate sum-of-years-digits and units-of-production depreciation

- **Priority:** Should
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall calculate sum-of-years-digits depreciation using the remaining-life
  fraction of the depreciable amount, and units-of-production depreciation using actual production
  units multiplied by depreciable amount per unit, with a final true-up that never exceeds the
  depreciable amount.
- **Preconditions:** For units of production, total expected units are configured and actual units are
  captured per period.
- **Outcome:** A schedule matching the method; zero production produces zero depreciation; production
  beyond expected units is capped.
- **Rules:** FAS-BR-009
- **Calculations:** FAS-CALC-007, FAS-CALC-008
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, salvage 12,000.00 USD, and a 5-year sum-of-years schedule, then year 1
     depreciation is 36,000.00 USD and year 2 is 28,800.00 USD.
  2. Given a depreciable amount of 108,000.00 USD over 300,000 expected units, when 24,000 units are
     produced, then depreciation is 8,640.00 USD.
  3. Given production that would take accumulated depreciation above the depreciable amount, then the
     charge is capped and no further depreciation is recognized.

#### FAS-FR-024 — Apply parameterized statutory depreciation methods

- **Priority:** Should
- **Actors:** Tax Accountant, Fixed Asset Manager
- **Statement:** The module shall support jurisdiction-specific statutory depreciation methods through
  parameters containing jurisdiction, effective dates, method, rate, bonus percentage, annual limit,
  and pooling rule, without embedding a jurisdiction's rates in the specification.
- **Preconditions:** The statutory rule is configured for the tax book and jurisdiction; the asset's
  tax class maps to the rule.
- **Outcome:** A tax-book schedule calculated from the parameters; the accounting book is unaffected.
- **Rules:** FAS-BR-029, FAS-BR-038
- **Calculations:** FAS-CALC-010
- **Acceptance criteria:**
  1. Given a tax basis of 100,000.00 USD, a 40% bonus allowance, and a 20% declining rate on the
     remaining basis, when the first tax year is calculated, then the charge is 52,000.00 USD
     (40,000.00 bonus plus 12,000.00 regular).
  2. Given an annual statutory limit of 25,000.00 USD and a calculated charge of 30,000.00 USD, then
     the tax charge is limited to 25,000.00 USD and the excess is carried forward per the configured
     rule.
  3. Given a statutory rule effective 2027-01-01, when the 2026 tax book is calculated, then the prior
     rule applies and the 2027 rule does not.

#### FAS-FR-025 — Apply depreciation conventions and proration

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall apply the configured convention — full month, half year, mid month,
  next month, or actual days — to determine the depreciation in the period of acquisition, disposal,
  and transfer, and shall calculate a proration factor for part-period exposure.
- **Preconditions:** The asset book has a convention; the event date is known.
- **Outcome:** Schedule lines carry a proration factor; no period is depreciated twice; the period of
  disposal receives depreciation up to the convention date.
- **Rules:** FAS-BR-008, FAS-BR-009
- **Calculations:** FAS-CALC-009
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, salvage 12,000.00 USD, life 60 months, and in-service 2026-04-18,
     then the 2026 charge is 15,300.00 USD under mid month, 16,200.00 under full month, 14,400.00
     under next month, and 10,800.00 under half year.
  2. Given disposal on 2026-09-14 under mid month, then September receives half a month and no
     depreciation is calculated after September.
  3. Given the same asset transferred between cost centers on 2026-09-14, then the September
     depreciation is split by the proration factor between the old and new cost centers without
     changing the total.

#### FAS-FR-026 — Enforce the salvage floor and depreciation ceiling

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall limit each depreciation charge so that accumulated depreciation never
  exceeds cost, or revalued carrying amount, less salvage value, and shall assign any residual amount
  to the final period of the schedule.
- **Preconditions:** Salvage value is configured and not greater than the depreciable base.
- **Outcome:** Every schedule line respects the floor; the schedule total equals the depreciable
  amount; a fully depreciated asset remains active at salvage value until disposal.
- **Rules:** FAS-BR-009
- **Calculations:** FAS-CALC-003
- **Acceptance criteria:**
  1. Given an opening carrying amount of 2,020.00 USD, salvage of 2,000.00 USD, and a calculated
     charge of 60.00 USD, then the charge is 20.00 USD.
  2. Given an asset with cost 10,000.00 USD, salvage 1,000.00 USD, and accumulated depreciation of
     8,950.00 USD, then the final charge is 50.00 USD.
  3. Given an impairment that reduces carrying amount below salvage value, when depreciation is
     recalculated, then depreciation is zero until the carrying amount recovers above salvage through
     a reversal or revaluation.

#### FAS-FR-027 — Change useful life, salvage, or method with catch-up

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager, Controller
- **Statement:** The module shall change an asset book's useful life, salvage value, or depreciation
  method from an effective date with approval, shall apply the change prospectively by default, and
  shall support a configured catch-up adjustment in the current period when the change is a
  correction of estimate or a statutory requirement.
- **Preconditions:** The asset is active; the change is approved; the effective date is not before the
  last posted depreciation period.
- **Outcome:** A new schedule version carries the change; previously posted periods are unchanged;
  catch-up, when configured, is posted as a `CATCH_UP` depreciation line.
- **Rules:** FAS-BR-004, FAS-BR-009
- **Calculations:** FAS-CALC-004, FAS-CALC-013
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, salvage 12,000.00 USD, 60-month life, 24 months depreciated, and a
     new total life of 48 months effective from month 25, then the remaining depreciable amount of
     64,800.00 USD is allocated over 24 months at 2,700.00 USD per month.
  2. Given a method change from declining balance to straight line effective month 25, then the
     opening carrying amount at the effective date is allocated over the remaining life and no prior
     period is restated.
  3. Given a life change effective before the last posted depreciation period, when submitted, then
     the module rejects it with FAS-E-007.

### 3.6 Depreciation Runs

#### FAS-FR-028 — Preview a depreciation run

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall calculate, without posting, the depreciation for a selected ledger,
  book type, and period, and shall present the total, the asset count, the amount by class, and every
  asset with an exception such as a missing schedule, a zero charge, or a salvage-floor limitation.
- **Preconditions:** The period is not permanently closed; the ledger is active.
- **Outcome:** A `Calculated` run with lines and exceptions; no journal, no register change.
- **Rules:** FAS-BR-010, FAS-BR-011
- **Interfaces:** EXT-FAS-GNL-02
- **Acceptance criteria:**
  1. Given three assets with charges of 1,800.00, 2,000.00, and 3,000.00 USD, when previewed, then
     the calculated total is 6,800.00 USD and no journal exists.
  2. Given an asset with no active schedule, when previewed, then it is reported as an exception with
     FAS-E-015 and excluded from the total.
  3. Given a period already posted for the ledger and book, when preview is requested, then the module
     reports FAS-E-011 and does not produce a second calculated run.

#### FAS-FR-029 — Post a depreciation run

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall post a calculated run after the configured approval, emit exactly one
  depreciation journal per ledger and book type for the run, mark the schedule lines and asset books
  as depreciated, and publish `evt.fas.depreciation.posted`.
- **Preconditions:** The run is `Approved`; the period accepts postings; the journal is accepted.
- **Outcome:** The run is `Posted`; each schedule line is `Posted`; accumulated depreciation and
  carrying amounts are updated; the journal is immutable.
- **Rules:** FAS-BR-010, FAS-BR-011, FAS-BR-032
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given an approved run totalling 6,800.00 USD, when posted, then one journal exists with a debit to
     `DEPRECIATION_EXPENSE` of 6,800.00 and a credit to `ACCUMULATED_DEPRECIATION` of 6,800.00.
  2. Given a run whose journal is rejected because the period is closed, when posting is attempted,
     then the run remains `Approved`, the ledger error GNL-E-009 is recorded, and no schedule line is
     marked posted.
  3. Given a posted run, when the same posting request is replayed with the same idempotency key, then
     the original journal is returned and no second journal is created.

#### FAS-FR-030 — Reverse a depreciation run

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall reverse a posted depreciation run by posting a mirror-image journal,
  restoring the affected asset books and schedule lines, and recording the reversal reason, provided
  no later period has been posted for the same asset books.
- **Preconditions:** The run is `Posted`; no later depreciation is posted for the same asset books; the
  reversal period accepts postings.
- **Outcome:** The run is `Reversed`; a reversal journal references the original; schedule lines are
  `Reversed`; `evt.fas.depreciation.reversed` is published.
- **Rules:** FAS-BR-012
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a posted run of 6,800.00 USD, when reversed, then a journal debits
     `ACCUMULATED_DEPRECIATION` 6,800.00 and credits `DEPRECIATION_EXPENSE` 6,800.00.
  2. Given a later period already posted for one of the run's assets, when reversal is attempted, then
     the module rejects it with FAS-E-014.
  3. Given a reversed run, when a new run for the same period is calculated, then it receives the next
     run number and the reversed run remains visible.

#### FAS-FR-031 — Rerun and post prior-period or catch-up depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall support a new run after a reversal, a prior-period run when the
  target period is open or soft-closed with adjustment authority, and a catch-up run for an asset
  capitalized late, marking such lines with the adjustment type and linking the run to the run it
  supersedes.
- **Preconditions:** The prior run is reversed or superseded; the target period accepts the posting;
  prior-period posting is authorized.
- **Outcome:** A new `DepreciationRun` with `supersedes_run_id` where applicable; journal posted to the
  selected period; adjustment types `PRIOR_PERIOD`, `CATCH_UP`, or `CORRECTION`.
- **Rules:** FAS-BR-010, FAS-BR-012
- **Interfaces:** EXT-FAS-GNL-01, EXT-FAS-GNL-02
- **Acceptance criteria:**
  1. Given a reversed January run, when February calculation includes the January correction, then the
     corrected amount is posted with adjustment type `CORRECTION` and January remains reversed.
  2. Given a January period that is `SoftClosed` with adjustment authority, when a prior-period
     depreciation of 1,800.00 USD is posted, then the journal posts to January and the period remains
     soft-closed.
  3. Given a January period that is `Closed`, when a prior-period run targets January, then the module
     rejects it with FAS-E-010.

### 3.7 Transfers and Reclassifications

#### FAS-FR-032 — Transfer asset dimensions and custodian

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall transfer an asset's location, department, cost center, project, or
  custodian from an effective date, change the register prospectively, and post a dimension
  reclassification journal for cost and accumulated depreciation when the configured accounts carry
  the affected dimension.
- **Preconditions:** The asset is active or impaired; the effective date is not before the last posted
  depreciation; the target values differ from the current values.
- **Outcome:** An `AssetTransfer` in `Posted`; future depreciation uses the new dimensions; the
  reclassification journal balances by dimension.
- **Rules:** FAS-BR-013, FAS-BR-014
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given an asset with cost 90,000.00 USD and accumulated depreciation 27,000.00 USD moving from
     CC-100 to CC-200, when posted, then the journal debits cost 90,000.00 and credits cost 90,000.00
     under the new and old cost centers, and debits accumulated depreciation 27,000.00 and credits it
     27,000.00 in the opposite direction.
  2. Given a transfer to the same cost center and location, when submitted, then the module rejects it
     with FAS-E-009.
  3. Given a transfer effective before the last posted depreciation date, when submitted, then the
     module rejects it with FAS-E-016.

#### FAS-FR-033 — Reclassify an asset between classes

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall reclassify an asset from one asset class to another from an effective
  date, keep cost, accumulated depreciation, accumulated impairment, and carrying amount unchanged,
  apply the target class's policy prospectively, and post a reclassification journal when the account
  determination changes.
- **Preconditions:** The target class is active; the asset is active or impaired; approval is
  satisfied.
- **Outcome:** The asset references the new class; future depreciation uses the target policy; the
  journal moves balances between class accounts without changing the total.
- **Rules:** FAS-BR-015
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given an asset with cost 40,000.00 USD and accumulated depreciation 10,000.00 USD reclassified
     from office equipment to IT equipment, then the carrying amount remains 30,000.00 USD and the
     journal moves 40,000.00 USD of cost and 10,000.00 USD of accumulated depreciation between the
     class accounts.
  2. Given a disposed asset, when reclassification is attempted, then the module rejects it with
     FAS-E-009.
  3. Given a reclassification to a class with a different convention, then the new convention applies
     from the effective date and previously posted depreciation is unchanged.

#### FAS-FR-034 — Transfer an asset between legal entities

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall transfer an asset between legal entities at net book value by
  derecognizing it in the transferring entity and recognizing it in the receiving entity, posting an
  intercompany receivable and payable at the same amount, and preserving the original cost and
  accumulated depreciation in the receiving register.
- **Preconditions:** Both entities are active; the transfer is approved; both periods accept postings;
  the intercompany reference exists.
- **Outcome:** Two linked transfer records and two journals; the transferring asset is `Disposed` with
  a transfer disposal type; the receiving asset is `Active`.
- **Rules:** FAS-BR-016
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 100,000.00 USD and accumulated depreciation 35,000.00 USD, when transferred, then the
     transferor journal debits accumulated depreciation 35,000.00 and intercompany receivable 65,000.00
     and credits cost 100,000.00; the transferee journal debits cost 100,000.00 and credits accumulated
     depreciation 35,000.00 and intercompany payable 65,000.00.
  2. Given a transfer where the receiving period is closed, when posting is attempted, then the
     receiving journal is rejected with GNL-E-009 and the transferring journal is reversed.
  3. Given a transfer without an intercompany reference, then the module rejects it with FAS-E-006.

### 3.8 Revaluation

#### FAS-FR-035 — Revalue an asset under the revaluation model

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall revalue an asset book to an evidenced fair value at a revaluation
  date, restate the gross cost and accumulated depreciation by the proportionate gross-up method by
  default, post the revaluation journal, and regenerate the depreciation schedule from the revaluation
  date.
- **Preconditions:** The class policy permits revaluation; the frequency condition is satisfied; fair
  value evidence and the appraiser reference exist; approval is satisfied.
- **Outcome:** An `AssetRevaluation` in `Posted`; cost and accumulated depreciation restated; the net
  increment recognized in `REVALUATION_SURPLUS`; the schedule uses the revalued carrying amount over
  the remaining life; `evt.fas.asset.revalued` is published.
- **Rules:** FAS-BR-017, FAS-BR-018
- **Calculations:** FAS-CALC-011
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, accumulated depreciation 60,000.00 USD, carrying amount 60,000.00 USD,
     and fair value 90,000.00 USD, when revalued by gross-up, then gross cost becomes 180,000.00 USD,
     accumulated depreciation becomes 90,000.00 USD, and the journal debits cost 60,000.00 and credits
     accumulated depreciation 30,000.00 and revaluation surplus 30,000.00.
  2. Given a fair value below carrying amount and a revaluation surplus balance of 10,000.00 USD with a
     decrement of 15,000.00 USD, then 10,000.00 is debited to surplus and 5,000.00 to
     `REVALUATION_DEFICIT_PL`.
  3. Given a revaluation without an appraiser reference or fair value evidence, when submitted, then
     the module rejects it with FAS-E-017.

#### FAS-FR-036 — Account for revaluation surplus, deficit, and reserve transfer

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall recognize a revaluation increment in other comprehensive income
  through `REVALUATION_SURPLUS`, offset a decrement against the existing surplus for that asset before
  recognizing any excess in profit or loss, and transfer surplus to retained earnings only under the
  configured policy and never below zero.
- **Preconditions:** A posted revaluation exists; the reserve transfer policy is configured.
- **Outcome:** The surplus balance equals cumulative increments less transfers and derecognitions;
  transfers are posted as equity reclassifications with no profit or loss effect.
- **Rules:** FAS-BR-018, FAS-BR-019, FAS-BR-020
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a revaluation surplus of 30,000.00 USD, monthly depreciation raised from 2,000.00 to
     3,000.00 USD, and a policy that transfers the 1,000.00 USD excess monthly, when nine months are
     posted, then 9,000.00 USD has been transferred to retained earnings and 21,000.00 USD remains.
  2. Given a surplus of 10,000.00 USD and a decrement of 15,000.00 USD, then the surplus becomes zero
     and 5,000.00 USD is recognized in profit or loss.
  3. Given a reserve transfer that would make the surplus negative, when posting is attempted, then the
     module rejects it with FAS-E-009.

#### FAS-FR-037 — Reverse a revaluation

- **Priority:** Could
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall reverse a posted revaluation only to correct an error in the
  revaluation input or posting, not to reflect a later market movement, and shall restore the prior
  cost, accumulated depreciation, surplus, and schedule.
- **Preconditions:** The revaluation is the latest posted revaluation for the asset book; no later
  depreciation has been posted at the revalued amount in a closed period; approval is satisfied.
- **Outcome:** The revaluation is `Reversed`, the prior values are restored, and the reversal journal
  mirrors the original.
- **Rules:** FAS-BR-018
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a posted revaluation that misstated fair value, when reversed in the same open period, then
     the prior carrying amount is restored and the surplus returns to its prior balance.
  2. Given a later market decline, when reversal is requested, then the module rejects it with
     FAS-E-009 and requires a new revaluation.
  3. Given a revaluation followed by a posted depreciation run, when reversal is attempted, then the
     module rejects it with FAS-E-014.

### 3.9 Impairment

#### FAS-FR-038 — Record impairment and post an impairment loss

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall record an impairment indicator, the recoverable amount as the higher
  of fair value less costs to sell and value in use, and an impairment loss equal to the excess of
  carrying amount over recoverable amount, and shall post the loss to `IMPAIRMENT_LOSS` against
  `ACCUMULATED_IMPAIRMENT`.
- **Preconditions:** The asset is active or held for use; an indicator exists; the recoverable amount is
  evidenced; approval is satisfied.
- **Outcome:** An `AssetImpairment` in `Posted`; carrying amount reduced; schedule recalculated over the
  remaining life; asset status `Impaired`; `evt.fas.asset.impaired` published.
- **Rules:** FAS-BR-021
- **Calculations:** FAS-CALC-012
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 200,000.00 USD, accumulated depreciation 50,000.00 USD, carrying amount 150,000.00 USD,
     and recoverable amount 120,000.00 USD, when impaired, then the loss is 30,000.00 USD and the
     journal debits `IMPAIRMENT_LOSS` 30,000.00 and credits `ACCUMULATED_IMPAIRMENT` 30,000.00.
  2. Given a recoverable amount above carrying amount, when an impairment is submitted, then the module
     rejects it with FAS-E-021.
  3. Given an impairment posted, when the next depreciation run is calculated, then depreciation is
     based on the reduced carrying amount over the remaining useful life.

#### FAS-FR-039 — Reverse an impairment within the ceiling

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall reverse a prior impairment when the indicators that caused it have
  favourably resolved, shall limit the reversal to the carrying amount that would have existed without
  the prior impairment, net of subsequent depreciation, and shall recognize the reversal in profit or
  loss, or in other comprehensive income where the asset is revalued.
- **Preconditions:** Impairment reversal is enabled; a reversal indicator exists; the recoverable amount
  exceeds carrying amount; approval is satisfied.
- **Outcome:** The impairment record is linked to its reversal; accumulated impairment decreases; the
  reversal amount does not exceed the ceiling; the schedule is recalculated.
- **Rules:** FAS-BR-022
- **Calculations:** FAS-CALC-012
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given carrying amount 81,600.00 USD and a ceiling of 102,000.00 USD, when the recoverable amount
     is 130,000.00 USD, then the reversal is 20,400.00 USD and the journal debits
     `ACCUMULATED_IMPAIRMENT` 20,400.00 and credits `IMPAIRMENT_REVERSAL_INCOME` 20,400.00.
  2. Given a ceiling of 102,000.00 USD and a carrying amount of 102,000.00 USD, when reversal is
     requested, then the module rejects it with FAS-E-020.
  3. Given an impairment reversal where the asset is revalued, then the reversal is recognized in other
     comprehensive income up to the related revaluation surplus and in profit or loss thereafter.

#### FAS-FR-040 — Allocate impairment to a cash-generating unit

- **Priority:** Could
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall support an impairment test at the level of a cash-generating unit by
  allocating a unit-level impairment loss first to goodwill, then pro rata to the other assets of the
  unit based on their carrying amounts, without reducing any asset below its own recoverable amount.
- **Preconditions:** The unit and its assets are defined; the unit's recoverable amount is evidenced.
- **Outcome:** Unit-level impairment records per asset with the allocation basis and the goodwill
  portion identified; no asset carrying amount is negative.
- **Rules:** FAS-BR-021
- **Calculations:** FAS-CALC-012
- **Acceptance criteria:**
  1. Given a unit carrying amount of 500,000.00 USD including goodwill of 50,000.00 USD and a
     recoverable amount of 430,000.00 USD, then goodwill absorbs 50,000.00 USD and the remaining
     20,000.00 USD is allocated to assets A and B in the ratio 270,000:180,000, being 12,000.00 and
     8,000.00 USD.
  2. Given asset A's recoverable amount equals its carrying amount after allocation, then no further
     loss is allocated to it.
  3. Given a unit impairment where the allocated total does not equal the unit loss, when posting is
     attempted, then the module rejects it with FAS-E-006.

### 3.10 Disposal and Retirement

#### FAS-FR-041 — Dispose of an asset by sale

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall record a sale disposal with disposal date, proceeds, costs of
  disposal, buyer reference, and approval, shall post depreciation through the disposal date, shall
  derecognize the asset's cost, accumulated depreciation, accumulated impairment, and related
  revaluation surplus, and shall post the gain or loss.
- **Preconditions:** The asset is active, impaired, or held for sale; the disposal is approved; the
  disposal date is not before the in-service date; depreciation through the disposal date is posted.
- **Outcome:** An `AssetDisposal` in `Posted`; the asset is `Disposed`; the disposal journal and any
  reserve transfer journal exist; `evt.fas.asset.disposed` is published.
- **Rules:** FAS-BR-023, FAS-BR-024, FAS-BR-025
- **Calculations:** FAS-CALC-014
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 180,000.00 USD, accumulated depreciation 117,000.00 USD, carrying amount 63,000.00 USD,
     and proceeds of 70,000.00 USD, when disposed, then the gain is 7,000.00 USD and the journal debits
     accumulated depreciation 117,000.00 and proceeds clearing 70,000.00 and credits cost 180,000.00
     and disposal gain 7,000.00.
  2. Given a disposal date of 2026-09-30 and last depreciation posted through 2026-08-31, when the
     disposal is submitted, then the module requires the September depreciation to be posted first.
  3. Given a disposal with a negative proceeds amount, when submitted, then the module rejects it with
     FAS-E-021.

#### FAS-FR-042 — Record scrap, retirement, donation, trade-in, and casualty

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall record disposals without sale proceeds as scrap, retirement, or
  donation, disposals with a trade-in allowance as trade-in, and involuntary losses as casualty, each
  with its own evidence and approval, and shall post the resulting loss or gain.
- **Preconditions:** The asset is active or impaired; the disposal is approved; supporting evidence
  exists for the disposal type.
- **Outcome:** The selected `disposal_type` is recorded; the asset is `Disposed` or `Retired`; the
  gain or loss is posted; no proceeds clearing remains for a no-proceeds disposal.
- **Rules:** FAS-BR-023, FAS-BR-024
- **Calculations:** FAS-CALC-014
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 25,000.00 USD, accumulated depreciation 20,000.00 USD, and scrap proceeds of
     200.00 USD, when scrapped, then the carrying amount is 5,000.00 USD, the loss is 4,800.00 USD, and
     the journal balances to 25,000.00 USD.
  2. Given cost 30,000.00 USD, accumulated depreciation 18,000.00 USD, and a donation with no
     proceeds, then the loss is 12,000.00 USD and no proceeds clearing line exists.
  3. Given a trade-in with an old carrying amount of 15,000.00 USD and an allowance of 18,000.00 USD,
     then the disposal gain is 3,000.00 USD and the new asset is capitalized at its fair value.

#### FAS-FR-043 — Dispose of part of an asset

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall dispose of a defined percentage of an asset, derecognizing that
  percentage of cost, accumulated depreciation, accumulated impairment, and revaluation surplus, and
  shall keep the remaining share active with its own continuing schedule.
- **Preconditions:** The asset is active or impaired; the partial percentage is greater than zero and
  less than 100; the disposal is approved.
- **Outcome:** The asset remains `Active` with reduced cost and accumulated amounts; the gain or loss
  relates only to the disposed share; the reserve is reduced proportionately.
- **Rules:** FAS-BR-026
- **Calculations:** FAS-CALC-014
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given cost 180,000.00 USD, accumulated depreciation 117,000.00 USD, and a 40% partial sale for
     28,000.00 USD, then derecognized cost is 72,000.00 USD, derecognized accumulated depreciation is
     46,800.00 USD, carrying amount is 25,200.00 USD, and the gain is 2,800.00 USD.
  2. Given the same partial disposal, then the remaining asset has cost 108,000.00 USD, accumulated
     depreciation 70,200.00 USD, and carrying amount 37,800.00 USD.
  3. Given a partial disposal of 100%, when submitted, then the module treats it as a full disposal and
     requires the asset status to become `Disposed`.

#### FAS-FR-044 — Calculate disposal gain or loss including revaluation reserve

- **Priority:** Must
- **Actors:** Fixed Asset Accountant
- **Statement:** The module shall calculate disposal gain or loss as net proceeds less the carrying
  amount of the derecognized share, shall exclude the revaluation surplus from the gain or loss, shall
  transfer the related revaluation surplus to retained earnings as an equity movement, and shall
  record the disposal in each tax book against that book's own tax basis so the tax gain or loss is
  reported separately.
- **Preconditions:** A disposal is approved; the carrying amount and reserve are available.
- **Outcome:** Gain or loss recognized in profit or loss; reserve transferred within equity; both
  journals reference the same disposal; each tax book reduces its tax basis to zero and reports its
  own tax gain or loss separately from the accounting gain or loss.
- **Rules:** FAS-BR-024, FAS-BR-025
- **Calculations:** FAS-CALC-014
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given proceeds 70,000.00 USD, carrying amount 63,000.00 USD, and a revaluation surplus of
     30,000.00 USD reduced by 9,000.00 of excess-depreciation transfers to 21,000.00 USD, then the
     gain is 7,000.00 USD and a separate journal debits revaluation surplus 21,000.00 and credits
     retained earnings 21,000.00.
  2. Given the same facts, when a user attempts to include the 21,000.00 USD reserve in the gain, then
     the module rejects the calculation with FAS-E-006.
  3. Given a disposal loss of 4,800.00 USD with no revaluation surplus, then no reserve transfer
     journal is created.

#### FAS-FR-045 — Approve disposals and enforce segregation of duties

- **Priority:** Must
- **Actors:** Controller, Fixed Asset Manager, Custodian
- **Statement:** The module shall require the configured disposal approval before posting, shall
  prevent the custodian of an asset from being the sole approver of its disposal, and shall retain the
  approval evidence with the disposal.
- **Preconditions:** The disposal request is complete; the approval policy resolves.
- **Outcome:** Approval evidence records actor, role, timestamp, policy, and decision; posting is
  blocked until approval exists.
- **Rules:** FAS-BR-023
- **Acceptance criteria:**
  1. Given a disposal below the controller threshold, when approved by the asset manager, then the
     disposal can be posted.
  2. Given a disposal where the custodian is the only approver, when posting is attempted, then the
     module rejects it with FAS-E-012.
  3. Given a disposal above the controller threshold without controller approval, when posting is
     attempted, then the module rejects it with FAS-E-012.

### 3.11 Held for Sale

#### FAS-FR-046 — Classify and measure an asset as held for sale

- **Priority:** Could
- **Actors:** Fixed Asset Accountant, Controller
- **Statement:** The module shall classify an asset as held for sale when the IFRS 5 criteria are met,
  shall cease depreciation from the classification date, shall measure it at the lower of carrying
  amount and fair value less costs to sell, and shall record any write-down as an impairment.
- **Preconditions:** The held-for-sale capability is enabled; the criteria and fair value evidence are
  documented; approval is satisfied.
- **Outcome:** A `HeldForSale` record in `Classified`; the asset status becomes `HeldForSale` and its
  book status `Suspended`; no depreciation is calculated after the classification date; any
  write-down is posted; on sale the held-for-sale record becomes `Sold`.
- **Rules:** FAS-BR-036
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given carrying amount 50,000.00 USD and fair value less costs to sell of 45,000.00 USD, when
     classified, then the write-down is 5,000.00 USD and the journal debits `IMPAIRMENT_LOSS` and
     credits `ACCUMULATED_IMPAIRMENT` for that amount.
  2. Given classification on 2026-06-30, when the July depreciation run is calculated, then the asset
     is excluded and the run reports it as held for sale.
  3. Given a subsequent sale for 47,000.00 USD, then the gain is 2,000.00 USD against the held-for-sale
     carrying amount and the asset becomes `Disposed`.

### 3.12 Physical Verification

#### FAS-FR-047 — Plan and execute a physical count

- **Priority:** Must
- **Actors:** Physical Verification Officer, Custodian, Fixed Asset Manager
- **Statement:** The module shall create a physical count with a defined scope, generate count lines
  for every in-scope asset, record found, missing, mislocated, unregistered, or damaged results with
  the counting actor and time, and retain the count evidence.
- **Preconditions:** The count date is not in a permanently closed period; the scope resolves to at
  least one asset.
- **Outcome:** A `PhysicalCount` progressing from `Planned` to `Closed`, with a `CountLine` per asset
  and an auditable record of who counted what.
- **Rules:** FAS-BR-030
- **Acceptance criteria:**
  1. Given a scope of 500 assets in one location, when the count is planned, then exactly 500 count
     lines exist and the count is `Planned`.
  2. Given a counted line with no asset and a tag code, when recorded, then the result is
     `UNREGISTERED` and the tag is flagged for investigation.
  3. Given a count with unexplained missing lines, when closure is attempted, then the module rejects
     it with FAS-E-023.

#### FAS-FR-048 — Record count discrepancies and adjust the register

- **Priority:** Must
- **Actors:** Physical Verification Officer, Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall investigate each count discrepancy, propose a register adjustment,
  require the configured approval and custodian sign-off, and post the adjustment as a transfer,
  disposal, or capitalization rather than as a direct edit of the register.
- **Preconditions:** The count is `Reviewed`; each discrepancy has an explanation; approval and sign-off
  are obtained.
- **Outcome:** Adjustments are posted; missing assets are written off through disposal; mislocated
  assets are transferred; unregistered assets are registered and capitalized or expensed; the count
  closes.
- **Rules:** FAS-BR-030
- **Interfaces:** EXT-FAS-GNL-01
- **Acceptance criteria:**
  1. Given a missing asset with cost 8,000.00 USD and accumulated depreciation 3,000.00 USD, when the
     write-off is approved, then a disposal of type `CASUALTY` is posted for the 5,000.00 USD carrying
     amount.
  2. Given a mislocated asset, when the adjustment is approved, then a dimension transfer is posted and
     the asset's location changes.
  3. Given an unexplained missing asset without approval, when the count is closed, then the module
     rejects the closure with FAS-E-023.

### 3.13 Tax and Parallel Books

#### FAS-FR-049 — Maintain parallel books per asset

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Tax Accountant
- **Statement:** The module shall maintain independent accounting, tax, statutory, and management books
  for the same asset, each with its own policy snapshot, cost basis, accumulated depreciation,
  accumulated impairment, schedule, and postings, and shall not let a movement in one book change
  another.
- **Preconditions:** The ledger for the book type exists; the class policy for that book type exists.
- **Outcome:** One `AssetBook` per ledger and book type; schedules are independent; management books do
  not post to GNL.
- **Rules:** FAS-BR-029, FAS-BR-037
- **Acceptance criteria:**
  1. Given an accounting life of 60 months and a tax life of 36 months, when both books are
     capitalized, then monthly depreciation is 1,666.67 USD and 2,777.78 USD respectively for a
     100,000.00 USD cost with no salvage.
  2. Given a tax-book depreciation run, when posted, then the accounting book's accumulated
     depreciation is unchanged.
  3. Given a management book, when depreciation is posted, then no journal is emitted and the book is
     marked as non-posting.

#### FAS-FR-050 — Calculate tax depreciation with statutory parameters

- **Priority:** Should
- **Actors:** Tax Accountant
- **Statement:** The module shall calculate tax-book depreciation using the tax class, statutory
  method, rate, bonus allowance, annual limit, pooling rule, and effective dates configured for the
  jurisdiction, and shall retain the parameter set applied to each tax year.
- **Preconditions:** The tax book is enabled; the statutory rule is effective for the tax year; the tax
  class is mapped.
- **Outcome:** A tax schedule per asset or pool; the applied parameters are recorded; the accounting
  book is unaffected.
- **Rules:** FAS-BR-029, FAS-BR-038
- **Calculations:** FAS-CALC-010
- **Acceptance criteria:**
  1. Given a tax basis of 100,000.00 USD, a 40% bonus allowance, and a 20% declining rate, then the
     first tax year charge is 52,000.00 USD.
  2. Given a change to the statutory rate effective 2027-01-01, when the 2026 tax schedule is
     recalculated, then the 2026 rate is unchanged.
  3. Given a tax run posted to the tax ledger, then the accounting ledger receives no journal from that
     run.

#### FAS-FR-051 — Reconcile book and tax records and supply deferred-tax inputs

- **Priority:** Must
- **Actors:** Tax Accountant, Fixed Asset Accountant
- **Statement:** The module shall report, per asset and in total, the accounting carrying amount, the
  tax basis, the taxable or deductible temporary difference, and the period movement, and shall supply
  these amounts as deferred-tax inputs when deferred tax is enabled.
- **Preconditions:** Both books exist and are reconciled for the period.
- **Outcome:** A book-versus-tax reconciliation with differences explained by timing, rate, or
  classification; deferred-tax input records per asset class.
- **Rules:** FAS-BR-029
- **Calculations:** FAS-CALC-015
- **Acceptance criteria:**
  1. Given accounting carrying amount 80,000.00 USD and tax basis 65,000.00 USD, when the reconciliation
     is produced, then the taxable temporary difference is 15,000.00 USD and, at a 20% tax rate, the
     deferred-tax liability input is 3,000.00 USD.
  2. Given a difference caused by a permanent item, when the reconciliation is produced, then it is
     classified as permanent and excluded from deferred-tax inputs.
  3. Given deferred tax disabled, when the reconciliation is produced, then temporary differences are
     reported without a deferred-tax amount.

### 3.14 Insurance and Warranty Tracking

#### FAS-FR-052 — Track insurance and warranty cover

- **Priority:** Should
- **Actors:** Insurance Officer, Fixed Asset Accountant
- **Statement:** The module shall record insurance policies and warranties linked to assets, including
  cover type, coverage amount, start and end dates, deductible, premium, provider, and claim
  references, and shall report cover that is expiring or expired.
- **Preconditions:** The asset exists; the policy or warranty dates are valid.
- **Outcome:** `InsurancePolicy` and `Warranty` records linked to assets; expiry reporting; no
  accounting entries are produced by this tracking.
- **Rules:** FAS-BR-039
- **Acceptance criteria:**
  1. Given an asset insured for 250,000.00 USD from 2026-01-01 to 2026-12-31, when the policy is
     recorded, then the asset shows active cover and no journal is posted.
  2. Given a policy end date earlier than its start date, when saved, then the module rejects it with
     FAS-E-007.
  3. Given a policy expiring within 30 days, when the expiry report is run, then the policy appears
     with its remaining days and the covered assets.

### 3.15 Period Close and Reconciliation

#### FAS-FR-053 — Close the depreciation subledger for a period

- **Priority:** Must
- **Actors:** Fixed Asset Manager, Fixed Asset Accountant
- **Statement:** The module shall close a ledger's asset subledger for a period only when all
  capitalizations, transfers, revaluations, impairments, and disposals for the period are posted, the
  depreciation run is posted, and the register reconciles to the ledger; it shall then lock the period
  for asset postings and create the register snapshot.
- **Preconditions:** All asset events for the period are posted; depreciation is posted; reconciliation
  difference is zero.
- **Outcome:** The period is closed for FAS; an `AssetRegisterSnapshot` exists with `tied_to_gl = true`;
  further postings require reopen authority.
- **Rules:** FAS-BR-031, FAS-BR-032
- **Acceptance criteria:**
  1. Given all events posted and reconciliation at zero, when the subledger is closed, then the
     snapshot is created and further depreciation runs for the period are rejected.
  2. Given an unposted disposal in the period, when close is attempted, then the module rejects it with
     FAS-E-009 and lists the unposted document.
  3. Given a reconciliation difference of 12,600.00 USD, when close is attempted, then the module
     rejects it with FAS-E-006 and shows the difference by account purpose.

#### FAS-FR-054 — Reconcile the asset register to the general ledger

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager
- **Statement:** The module shall compare, per ledger and period, the register's cost, accumulated
  depreciation, accumulated impairment, and revaluation surplus with the corresponding GNL account
  balances and shall report every difference by account purpose and asset class.
- **Preconditions:** The period's asset postings are complete; GNL balances are available for the same
  ledger and period.
- **Outcome:** A reconciliation with zero tolerance expected; differences classified as unposted
  journals, duplicate journals, wrong account, or manual GNL entry.
- **Rules:** FAS-BR-031, FAS-BR-032
- **Interfaces:** EXT-FAS-GNL-02
- **Acceptance criteria:**
  1. Given register cost 1,570,000.00 USD, accumulated depreciation 539,000.00 USD, accumulated
     impairment 27,000.00 USD, and equal GNL balances, then the reconciliation shows zero difference.
  2. Given one unposted capitalization of 12,600.00 USD, when the reconciliation is run, then the cost
     difference is 12,600.00 USD and the document is identified.
  3. Given a manual GNL entry of 5,000.00 USD to the asset cost account with no register movement, then
     the difference is reported as a manual GNL entry and the period cannot be certified reconciled.

#### FAS-FR-055 — Produce the asset roll-forward

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager, Auditor
- **Statement:** The module shall produce a roll-forward for a ledger, period, and class that starts
  from opening cost, accumulated depreciation, and accumulated impairment, shows additions, CIP
  transfers, revaluation increments, depreciation, impairments, reversals, and disposals, and ends at
  the closing balances and carrying amount.
- **Preconditions:** The period is closed or the movements are complete; the snapshot exists or can be
  calculated.
- **Outcome:** A roll-forward where every column closes arithmetically and the closing carrying amount
  equals cost less accumulated depreciation less accumulated impairment.
- **Rules:** FAS-BR-031
- **Calculations:** FAS-CALC-016
- **Acceptance criteria:**
  1. Given opening cost 1,250,000.00 USD, additions 300,000.00, CIP transfers 80,000.00, revaluation
     increment 60,000.00, and disposals 120,000.00, then closing cost is 1,570,000.00 USD.
  2. Given opening accumulated depreciation 420,000.00, depreciation 185,000.00, revaluation effect
     24,000.00, and disposals 90,000.00, then closing accumulated depreciation is 539,000.00 USD.
  3. Given the complete movement set, then the closing carrying amount is 1,004,000.00 USD and the
     roll-forward ties to the register and to the ledger.

---

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| FAS-BR-001 | An asset is capitalized only when its cost is at or above the applicable threshold, or an approved override exists. | All capitalizations | Before posting | FAS-E-004 |
| FAS-BR-002 | The acquisition date is not later than the in-service date, and the in-service date is not later than the capitalization date. | Asset master | At entry and posting | FAS-E-007 |
| FAS-BR-003 | Non-recoverable purchase taxes are capitalized; recoverable taxes are excluded from asset cost and remain in the ACP tax posting. | All acquisitions | At capitalization | FAS-E-006 |
| FAS-BR-004 | Every policy, threshold, class, and account-determination change is approved and effective-dated; posted depreciation and existing policy snapshots are never restated by a policy change. | Policy and master data | At change | FAS-E-012 |
| FAS-BR-005 | Asset numbers and tag codes are unique in their stated scope and are never reused after cancellation. | Asset master | At creation | FAS-E-001 |
| FAS-BR-006 | Capitalized cost equals the sum of capitalized cost components, including approved cost adjustments and excluding reversing components. | Capitalization and adjustment | Before posting | FAS-E-006 |
| FAS-BR-007 | Only costs directly attributable to bringing the asset to its location and condition for intended use are capitalized; training, administration, routine repairs, and operating costs are expensed. | Cost capture | At capitalization | FAS-E-006 |
| FAS-BR-008 | Depreciation starts under the configured convention from the in-service date; no depreciation is calculated before the in-service date or after the disposal date. | Depreciation | At schedule generation and run | FAS-E-009 |
| FAS-BR-009 | Depreciation in any period is limited so that accumulated depreciation never exceeds cost or revalued carrying amount less salvage value. | Depreciation | At calculation | FAS-E-013 |
| FAS-BR-010 | At most one depreciation run per ledger, book type, and period may be in `Posted` status; a new run requires the prior run to be reversed or superseded. | Depreciation runs | Before posting | FAS-E-011 |
| FAS-BR-011 | A depreciation run produces exactly one journal per ledger, and the journal amount equals the sum of the run's posted lines. | Depreciation runs | At posting | FAS-E-006 |
| FAS-BR-012 | A posted depreciation run is corrected by reversal and a new run; the original remains visible and linked. | Depreciation runs | At reversal | FAS-E-014 |
| FAS-BR-013 | A transfer effective date is not earlier than the last posted depreciation date for the affected asset book. | Transfers | At submission | FAS-E-016 |
| FAS-BR-014 | A transfer changes dimensions and future depreciation prospectively; previously posted depreciation is not restated, except that the period of transfer may be split by proration. | Transfers | At posting | FAS-E-016 |
| FAS-BR-015 | A class reclassification keeps cost, accumulated depreciation, accumulated impairment, and carrying amount unchanged and applies the target class policy prospectively. | Reclassification | At posting | FAS-E-009 |
| FAS-BR-016 | A legal-entity transfer derecognizes the asset at net book value in the transferor and recognizes it at the same net book value in the transferee, with an equal intercompany receivable and payable. | Legal-entity transfers | At posting | FAS-E-006 |
| FAS-BR-017 | Revaluation applies to an entire class or a homogeneous group of assets, at a frequency that keeps carrying amount materially equal to fair value, and only when fair value can be measured reliably. | Revaluation | At submission | FAS-E-018 |
| FAS-BR-018 | Revaluation restates gross cost and accumulated depreciation consistently: by proportionate gross-up by default, or by eliminating accumulated depreciation against gross cost. The net change equals fair value less carrying amount. | Revaluation | At calculation | FAS-E-017 |
| FAS-BR-019 | A revaluation increment is recognized in other comprehensive income through `REVALUATION_SURPLUS`; a decrement offsets existing surplus for the same asset first, and only the excess is recognized in profit or loss. | Revaluation | At posting | FAS-E-018 |
| FAS-BR-020 | Revaluation surplus is transferred to retained earnings only under the configured policy and never becomes negative through a transfer. | Revaluation | At transfer | FAS-E-009 |
| FAS-BR-021 | Impairment loss equals the excess of carrying amount over recoverable amount and is recognized immediately, except that a revaluation decrease follows FAS-BR-019. | Impairment | At posting | FAS-E-019 |
| FAS-BR-022 | An impairment reversal is limited to the carrying amount that would have existed without the prior impairment, net of subsequent depreciation; goodwill is never reversed. | Impairment | At reversal | FAS-E-020 |
| FAS-BR-023 | A disposal requires approval, a disposal date not before the in-service date, and depreciation posted through the disposal date. | Disposals | Before posting | FAS-E-012 |
| FAS-BR-024 | Disposal gain or loss equals net proceeds less the carrying amount derecognized; net proceeds are proceeds less costs of disposal. | Disposals | At posting | FAS-E-021 |
| FAS-BR-025 | Revaluation surplus attached to a disposed asset is transferred to retained earnings within equity and is never included in the disposal gain or loss. | Disposals | At posting | FAS-E-006 |
| FAS-BR-026 | A partial disposal derecognizes the same percentage of cost, accumulated depreciation, accumulated impairment, and related revaluation surplus. | Partial disposal | At posting | FAS-E-022 |
| FAS-BR-027 | A split or merge preserves total cost, accumulated depreciation, accumulated impairment, and revaluation surplus; any rounding residual is assigned to the designated target. | Split and merge | At posting | FAS-E-022 |
| FAS-BR-028 | A fully componentized parent is not depreciated separately; component schedules cover the parent's depreciable amount. | Componentization | At schedule generation | FAS-E-028 |
| FAS-BR-029 | Tax books and accounting books are independent; a movement in one book never changes the other, and a management book never posts to a ledger. | Parallel books | At every posting | FAS-E-009 |
| FAS-BR-030 | A physical count difference changes the register only through an approved adjustment that is posted as a transfer, disposal, or capitalization. | Physical verification | At count closure | FAS-E-023 |
| FAS-BR-031 | A period closes for FAS only when all asset events are posted, depreciation is posted, and the register reconciles to the ledger. | Period close | At close | FAS-E-009 |
| FAS-BR-032 | Every business event produces at most one journal per ledger, identified by `source_event_id`; a replay returns the original result. | All postings | At posting | FAS-E-005 |
| FAS-BR-033 | Every journal balances in the ledger's functional currency to the minor unit. | All postings | Before submission | FAS-E-025 |
| FAS-BR-034 | A foreign-currency asset cost is translated at the capitalization-date rate and is not subsequently remeasured; disposal proceeds are translated at the disposal-date rate. | Foreign currency | At capitalization and disposal | FAS-E-026 |
| FAS-BR-035 | An asset under legal hold or in a closed book cannot be disposed, transferred, or revalued without release authority. | All lifecycle events | At action | FAS-E-027 |
| FAS-BR-036 | A held-for-sale asset is not depreciated and is measured at the lower of carrying amount and fair value less costs to sell. | Held for sale | At classification and each period end | FAS-E-009 |
| FAS-BR-037 | A management book records depreciation for analysis only and never emits a journal. | Management book | At posting | FAS-E-009 |
| FAS-BR-038 | Statutory methods, rates, limits, and bonus allowances are configuration with jurisdiction and effective dates; they are never hard-coded in the calculation. | Tax books | At calculation | FAS-E-008 |
| FAS-BR-039 | Insurance and warranty records are business tracking only and produce no accounting entries. | Insurance and warranty | At maintenance | FAS-E-007 |

### 4.2 Calculation Rules

All monetary results are rounded to the ledger functional currency's ISO 4217 minor units using
half-up unless a rule states otherwise. These money, rounding, and rate conventions are *(shared
definition, locally restated)*. Intermediate calculations retain at least six decimal places.
Amounts in different currencies are never added or compared without conversion. A positive gain is
stored as a positive amount; a loss is stored as a negative amount and posted to the loss purpose.

#### FAS-CALC-001 — Capitalized cost

- **Inputs:** Cost component amounts in transaction currency; exchange rate and rate date when the
  currency differs from the functional currency; recoverable tax amount; trade discount or rebate.
- **Formula:**
  `qualified_cost = purchase_price − trade_discounts + freight + installation + customs_duty +
  non_recoverable_tax + testing + site_preparation + dismantling_provision + other_directly_attributable`
  `functional_component = ROUND_HALF_UP(component_amount × rate, MINOR_UNITS(functional_currency))`
  `capitalized_cost = SUM(functional_component)`
- **Rounding:** Each component is converted and rounded once; the total is the sum of rounded
  components. No second rounding of the total.
- **Sign convention:** Components are positive. A discount or rebate is negative. A negative total is
  invalid.
- **Edge cases:** Recoverable tax is excluded. A zero-cost donated asset is invalid; fair value is
  required. A component in a different currency is converted individually.
- **Worked example:** Purchase price 12,000.00 USD, trade discount 500.00, freight 800.00,
  non-recoverable tax 600.00 → 12,000.00 − 500.00 + 800.00 + 600.00 = 12,900.00 USD.

#### FAS-CALC-002 — Capitalization threshold decision

- **Inputs:** Capitalized cost in functional currency; threshold amount and currency; threshold basis
  (`INDIVIDUAL` or `GROUP`); group key when the basis is group; approved override.
- **Formula:**
  `IF override approved THEN capitalize`
  `ELSE IF basis = INDIVIDUAL THEN capitalize WHEN cost >= threshold`
  `ELSE capitalize WHEN SUM(group costs) >= threshold`
- **Rounding:** Compare in functional currency at minor units; convert the threshold at the period
  rate if its currency differs.
- **Edge cases:** Exactly at the threshold capitalizes. A group is limited to items of the same class,
  legal entity, acquisition date, and invoice or project. A component of a larger asset is evaluated
  as part of that asset, not separately.
- **Worked example:** Ten chairs at 600.00 USD each, threshold 5,000.00 USD. Individual basis:
  600.00 < 5,000.00 → expense 6,000.00. Group basis: 6,000.00 ≥ 5,000.00 → capitalize one asset of
  6,000.00.

#### FAS-CALC-003 — Depreciable amount and salvage floor

- **Inputs:** Cost or revalued carrying amount; accumulated depreciation; salvage value.
- **Formula:**
  `depreciable_amount = carrying_base − salvage_value`
  `maximum_charge = MAX(0, carrying_amount − salvage_value)`
  `charge = MIN(calculated_charge, maximum_charge)`
- **Rounding:** Round the charge to minor units; the final schedule period absorbs any residual so that
  cumulative depreciation equals the depreciable amount exactly.
- **Edge cases:** Salvage equal to or greater than cost produces zero depreciation. An impairment may
  reduce carrying amount below salvage, in which case depreciation is zero until reversal or
  revaluation restores carrying amount above salvage.
- **Worked example:** Cost 20,000.00, salvage 2,000.00, carrying amount 2,020.00, calculated charge
  60.00 → maximum charge 20.00, so charge 20.00 and closing carrying amount 2,000.00.

#### FAS-CALC-004 — Straight-line depreciation

- **Inputs:** Depreciable amount; useful life in months; proration factor for the period.
- **Formula:** `monthly_charge = depreciable_amount / useful_life_months`
  `period_charge = ROUND_HALF_UP(monthly_charge × proration_factor, MINOR_UNITS)`
- **Rounding:** Monthly charge is not rounded before multiplication; the period charge is rounded once.
  The final period is `depreciable_amount − accumulated_depreciation`.
- **Sign convention:** Positive expense.
- **Edge cases:** Life of zero is invalid. A life change creates a new schedule version from the
  effective date. A revaluation resets the depreciable amount to revalued carrying amount less salvage
  over the remaining life.
- **Worked example:** (120,000.00 − 12,000.00) / 60 = 1,800.00 per month. In-service 2026-04-18 under
  mid-month convention: 2026 factor 8.5 → 15,300.00; carrying amount at 2026-12-31 = 104,700.00.

#### FAS-CALC-005 — Declining-balance depreciation

- **Inputs:** Opening carrying amount; annual rate or factor and useful life; salvage value;
  switch-to-straight-line flag.
- **Formula:**
  `annual_rate = IF rate_basis = FIXED_RATE THEN declining_rate_percent / 100 ELSE declining_factor / (useful_life_months / 12)`
  `period_rate = annual_rate / 12`
  `calculated = opening_carrying × period_rate`
  `straight_line_remaining = (opening_carrying − salvage) / remaining_months`
  `charge = MIN(MAX(calculated, IF switch THEN straight_line_remaining ELSE 0), opening_carrying − salvage)`
- **Rounding:** Round the period charge to minor units; recalculate on the rounded opening carrying
  amount. The final period absorbs the residual.
- **Edge cases:** A rate of zero or above 100% is invalid. Without the switch, the final periods
  produce small charges until the floor is reached. An asset already at salvage has zero charge.
- **Worked example:** Cost 120,000.00, salvage 12,000.00, 30% fixed annual rate, monthly application:
  month 1 = 120,000.00 × 0.30 / 12 = 3,000.00; month 2 = 117,000.00 × 0.025 = 2,925.00; month 3 =
  114,075.00 × 0.025 = 2,851.88 (rounded from 2,851.875).

#### FAS-CALC-006 — Double-declining-balance depreciation

- **Inputs:** Opening carrying amount; useful life; salvage value; factor, default 2.00.
- **Formula:** `annual_rate = declining_factor / (useful_life_months / 12)`;
  `charge = MIN(ROUND_HALF_UP(opening_carrying × annual_rate / 12, MINOR_UNITS),
  opening_carrying − salvage)`.
- **Rounding:** Monthly application, rounded per period.
- **Edge cases:** A factor other than 2.00 makes the method a general declining balance and must be
  labelled accordingly. Switching to straight line is permitted only when configured.
- **Worked example:** Cost 120,000.00, life 60 months, factor 2.00 → annual rate 40%, first monthly
  charge 120,000.00 × 0.40 / 12 = 4,000.00.

#### FAS-CALC-007 — Sum-of-years-digits depreciation

- **Inputs:** Depreciable amount; useful life in years; elapsed years; convention proration.
- **Formula:** `syd = life_years × (life_years + 1) / 2`;
  `year_charge = depreciable_amount × (life_years − elapsed_years) / syd`;
  `period_charge = year_charge / 12 × proration_factor`.
- **Rounding:** Annual charge rounded to minor units; monthly amounts derived from the annual charge;
  final period absorbs the residual.
- **Edge cases:** Life is expressed in whole years for this method; a life in months is rounded to
  years only when the policy explicitly allows it. A life change restarts the remaining fraction over
  the new remaining life.
- **Worked example:** Cost 120,000.00, salvage 12,000.00, 5 years → SYD 15. Year 1 =
  108,000.00 × 5/15 = 36,000.00; year 2 = 108,000.00 × 4/15 = 28,800.00.

#### FAS-CALC-008 — Units-of-production depreciation

- **Inputs:** Depreciable amount; total expected units; actual units in the period.
- **Formula:** `rate_per_unit = depreciable_amount / total_expected_units`;
  `charge = MIN(ROUND_HALF_UP(actual_units × rate_per_unit, MINOR_UNITS),
  depreciable_amount − accumulated_depreciation)`.
- **Rounding:** Rate per unit retains at least six decimals; charge rounded once per period.
- **Edge cases:** Zero units produce zero depreciation. Actual units above remaining expected units
  are capped by the remaining depreciable amount. A change in total expected units is a change in
  estimate applied prospectively.
- **Worked example:** (120,000.00 − 12,000.00) / 300,000 units = 0.36 per unit; 24,000 units →
  8,640.00.

#### FAS-CALC-009 — Depreciation conventions and proration

- **Inputs:** Convention; in-service date; disposal or transfer date; period start and end; useful life.
- **Formula (factor in months for a monthly schedule):**

| Convention | Factor in the acquisition period | Factor in the disposal period |
|---|---|---|
| `FULL_MONTH` | 1.0 for the month of the in-service date | 0 in the month of disposal |
| `NEXT_MONTH` | 0 in the month of the in-service date; 1.0 from the next month | 0 in the month of disposal |
| `MID_MONTH` | 0.5 in the month of the in-service date | 0.5 in the month of disposal |
| `HALF_YEAR` | 0.5 × 12 months in the year of acquisition | 0.5 × 12 months in the year of disposal |
| `ACTUAL_DAYS` | days in service in the period / days in the useful life × useful life months | days in service in the period / days in the useful life × useful life months |

- **Rounding:** The factor is held to six decimals. The period charge is rounded once. The final period
  absorbs the residual.
- **Sign convention:** Factors are non-negative and never exceed the remaining life.
- **Edge cases:** An asset acquired and disposed of in the same month receives the greater of the
  acquisition and disposal factors, not their sum. A transfer splits the period factor between the old
  and new dimensions; the total charge is unchanged. A calendar with 13 periods uses the configured
  period dates and the same convention.
- **Worked example:** Cost 120,000.00, salvage 12,000.00, 60 months, monthly 1,800.00, in-service
  2026-04-18:

| Convention | 2026 factor (months) | 2026 charge | Remaining months after 2026 |
|---|---|---|---|
| `FULL_MONTH` | 9.0 | 16,200.00 | 51 |
| `NEXT_MONTH` | 8.0 | 14,400.00 | 52 |
| `MID_MONTH` | 8.5 | 15,300.00 | 51.5 |
| `HALF_YEAR` | 6.0 | 10,800.00 | 54 |
| `ACTUAL_DAYS` | 8.477547 | 15,259.58 | not applicable |

`ACTUAL_DAYS` calculation: 258 days in service from 2026-04-18 to 2026-12-31, 1,826 days in the
5-year life from 2026-04-18 to 2031-04-18, so 108,000.00 × 258 / 1,826 = 15,259.58.

#### FAS-CALC-010 — Parameterized statutory depreciation

- **Inputs:** Tax basis; statutory method; annual rate; bonus percentage; annual limit; pooling rule;
  effective dates.
- **Formula:**
  `bonus = IF bonus_allowed THEN ROUND_HALF_UP(tax_basis × bonus_percent / 100, MINOR_UNITS) ELSE 0`
  `regular_base = tax_basis − bonus`
  `regular = ROUND_HALF_UP(regular_base × annual_rate / 100, MINOR_UNITS)`
  `charge = MIN(bonus + regular, annual_limit)` when a limit exists; the excess is carried forward
  under the configured rule.
- **Rounding:** Each element is rounded to minor units; the total is the sum of rounded elements.
- **Edge cases:** A bonus above the statutory cap is limited. A pooling rule applies the rate to the
  pool balance, not to individual assets. A rate or parameter change applies only from its effective
  date. A zero or negative tax basis produces no charge.
- **Worked example:** Tax basis 100,000.00, bonus 40%, rate 20% → bonus 40,000.00; regular base
  60,000.00; regular 12,000.00; total 52,000.00.

#### FAS-CALC-011 — Revaluation gross-up

- **Inputs:** Gross cost before; accumulated depreciation before; accumulated impairment before;
  fair value; revaluation method.
- **Formula:**
  `carrying_before = gross_cost_before − accumulated_depreciation_before − accumulated_impairment_before`
  `index = fair_value / carrying_before`
  `gross_cost_after = ROUND_HALF_UP(gross_cost_before × index, MINOR_UNITS)`
  `accumulated_depreciation_after = MAX(0, gross_cost_after − fair_value − accumulated_impairment)`
  (gross-up method, preserving the accumulated impairment balance)
  `increment = fair_value − carrying_before`
- **Rounding:** Gross cost is rounded once; accumulated depreciation is derived so that carrying amount
  equals fair value exactly. Under the net-write-off method, accumulated depreciation is eliminated
  against gross cost first, then gross cost is restated to fair value; that method is permitted only
  when accumulated impairment is zero, otherwise gross-up is used.
- **Edge cases:** A carrying amount of zero cannot be revalued. A fair value equal to carrying amount
  produces no journal but still updates the revaluation date. A revaluation below carrying amount is a
  decrement and follows FAS-BR-019. Accumulated impairment is not reversed by revaluation.
- **Worked example:** Cost 120,000.00, accumulated depreciation 60,000.00, carrying amount 60,000.00,
  fair value 90,000.00. Index = 1.5; gross cost after = 180,000.00; accumulated depreciation after =
  90,000.00; increment = 30,000.00. Journal: debit cost 60,000.00; credit accumulated depreciation
  30,000.00; credit revaluation surplus 30,000.00.

#### FAS-CALC-012 — Impairment loss and reversal ceiling

- **Inputs:** Carrying amount; recoverable amount; historical cost; hypothetical accumulated
  depreciation without the prior impairment; accumulated impairment balance; reversal permission.
- **Formula:**
  `impairment_loss = MAX(0, carrying_amount − recoverable_amount)`
  `hypothetical_carrying = historical_cost − depreciation_that_would_have_been_recognized_without_impairment`
  `reversal_ceiling = MAX(0, hypothetical_carrying − carrying_amount)`
  `reversal = MIN(MAX(0, recoverable_amount − carrying_amount), reversal_ceiling, accumulated_impairment)`
- **Rounding:** Impairment and reversal are rounded once to minor units. The adjusted carrying amount
  after reversal never exceeds the ceiling.
- **Edge cases:** Goodwill is never reversed. A reversal is recognized in profit or loss unless the
  asset is revalued, in which case it is treated as a revaluation increase. A recovery above the
  ceiling is not recognized and is disclosed as such.
- **Worked example:** Historical cost 200,000.00; accumulated depreciation without impairment
  98,000.00; carrying amount after impairment 81,600.00; accumulated impairment 30,000.00; recoverable
  amount 130,000.00. Hypothetical carrying 102,000.00; ceiling 20,400.00; reversal 20,400.00;
  accumulated impairment after reversal 9,600.00.

#### FAS-CALC-013 — Life, salvage, and method change

- **Inputs:** Carrying amount at the effective date; salvage; remaining months; posted depreciation to
  date; new estimate; catch-up flag.
- **Formula (prospective):** `new_monthly = (carrying_amount_at_effective_date − salvage) / remaining_months`
  **Formula (catch-up):** `catch_up = depreciation_required_under_new_estimate_to_date − depreciation_already_posted`
- **Rounding:** New monthly charge is rounded once per period; the catch-up is rounded once and posted
  as a single line of type `CATCH_UP`.
- **Edge cases:** A remaining life of zero is invalid. A salvage increase above carrying amount produces
  zero future depreciation. A method change cannot be applied to a period already closed. A change
  effective in the current period applies from the first day of that period.
- **Worked example:** Cost 120,000.00, salvage 12,000.00, original life 60 months, 24 months posted at
  1,800.00 (accumulated 43,200.00), carrying amount 76,800.00. New total life 48 months → remaining
  24 months; new monthly = (76,800.00 − 12,000.00) / 24 = 2,700.00.

#### FAS-CALC-014 — Disposal gain or loss and reserve

- **Inputs:** Derecognition percentage; cost; accumulated depreciation; accumulated impairment;
  revaluation surplus; proceeds; costs of disposal; exchange rate when applicable.
- **Formula:**
  `pct = derecognition_percent / 100`
  `cost_d = ROUND_HALF_UP(cost × pct, MINOR_UNITS)`
  `accum_dep_d = ROUND_HALF_UP(accumulated_depreciation × pct, MINOR_UNITS)`
  `accum_imp_d = ROUND_HALF_UP(accumulated_impairment × pct, MINOR_UNITS)`
  `reserve_d = ROUND_HALF_UP(revaluation_surplus × pct, MINOR_UNITS)`
  `carrying_d = cost_d − accum_dep_d − accum_imp_d`
  `net_proceeds = functional_proceeds − costs_of_disposal`
  `gain_loss = net_proceeds − carrying_d`
- **Rounding:** Each derecognized component is rounded once; a residual is assigned to the largest
  component so that the sum of components equals the total derecognized carrying amount. The journal
  must balance after rounding.
- **Sign convention:** Positive is a gain; negative is a loss.
- **Edge cases:** A full disposal uses 100% and all amounts. A partial disposal rounds each component
  and the remaining asset is reduced by the same rounded amounts. Proceeds of zero produce a loss equal
  to the carrying amount. The reserve is never part of `gain_loss`.
- **Worked example:** Cost 180,000.00, accumulated depreciation 117,000.00, carrying amount 63,000.00,
  proceeds 70,000.00, costs 0 → gain 7,000.00. Related reserve 21,000.00 transferred to retained
  earnings separately.

#### FAS-CALC-015 — Book-versus-tax difference and deferred-tax input

- **Inputs:** Accounting carrying amount; tax basis; enacted or substantively enacted tax rate;
  difference classification.
- **Formula:**
  `temporary_difference = accounting_carrying_amount − tax_basis`
  `deferred_tax_liability_input = MAX(0, temporary_difference) × tax_rate`
  `deferred_tax_asset_input = MAX(0, −temporary_difference) × tax_rate`
- **Rounding:** Temporary difference is exact; the deferred-tax amount is rounded once to minor units.
- **Edge cases:** A permanent difference is excluded from deferred tax. A change in tax rate applies to
  the cumulative temporary difference from the enactment date. The module supplies inputs; it does not
  compute the entity's total deferred tax.
- **Worked example:** Accounting carrying amount 80,000.00, tax basis 65,000.00, tax rate 20% →
  temporary difference 15,000.00; deferred-tax liability input 3,000.00.

#### FAS-CALC-016 — Asset roll-forward and reconciliation

- **Inputs:** Opening cost, accumulated depreciation, and accumulated impairment; additions; CIP
  transfers; revaluation increment; revaluation effect on accumulated depreciation; depreciation charge;
  impairment charge; impairment reversal; disposal cost, accumulated depreciation, and accumulated
  impairment; GNL balances.
- **Formula:**
  `closing_cost = opening_cost + additions + cip_transfers + revaluation_increment − disposals_cost`
  `closing_accum_dep = opening_accum_dep + depreciation_charge + revaluation_accum_dep − disposals_accum_dep`
  `closing_accum_imp = opening_accum_imp + impairment_charge − impairment_reversal − disposals_accum_imp`
  `closing_carrying = closing_cost − closing_accum_dep − closing_accum_imp`
  `difference = closing_carrying − GL_net_balance`
- **Rounding:** Each movement is a posted amount in minor units; no additional rounding is applied to
  totals.
- **Edge cases:** A revaluation decrement is shown as a negative increment. A disposal of a revalued
  asset reduces cost and accumulated depreciation by the grossed-up amounts. A difference must be
  classified, never forced to zero.
- **Worked example:** See FAS-ALG-009; opening 815,000.00 net, closing 1,004,000.00 net, difference 0.00.

### 4.3 Validation Rules

| ID | Validation | Applies to | Error |
|---|---|---|---|
| FAS-VR-001 | The asset class exists and is `Active`. | Asset registration and capitalization | FAS-E-002 |
| FAS-VR-002 | Every attribute marked mandatory for the class is present. | Capitalization | FAS-E-002 |
| FAS-VR-003 | `acquisition_date <= in_service_date <= capitalization_date` and `disposal_date >= in_service_date`. | Asset, disposal | FAS-E-007 |
| FAS-VR-004 | The sum of capitalized cost components equals the capitalizable source amount within 0.00 tolerance. | Capitalization | FAS-E-006 |
| FAS-VR-005 | All amounts on one asset book are in the same functional currency. | Book creation and posting | FAS-E-006 |
| FAS-VR-006 | Useful life is a positive integer; statutory rates are between 0 and 100; bonus percentage is between 0 and 100. | Policy, tax book | FAS-E-008 |
| FAS-VR-007 | Salvage value is non-negative and below the depreciable base at capitalization. | Policy, asset book | FAS-E-008 |
| FAS-VR-008 | Cost at or above the threshold, or an approved override exists. | Capitalization | FAS-E-004 |
| FAS-VR-009 | No other capitalization exists for the same source document and line. | Capitalization | FAS-E-005 |
| FAS-VR-010 | Derecognition percentage is greater than 0 and at most 100. | Disposal | FAS-E-021 |
| FAS-VR-011 | Fair value and appraiser evidence exist for a revaluation. | Revaluation | FAS-E-017 |
| FAS-VR-012 | Recoverable amount is positive and the impairment loss does not exceed carrying amount. | Impairment | FAS-E-019 |
| FAS-VR-013 | Impairment reversal is permitted and does not exceed the ceiling. | Impairment reversal | FAS-E-020 |
| FAS-VR-014 | Transfer target values differ from current values and the effective date is not before the last posted depreciation. | Transfer | FAS-E-009, FAS-E-016 |
| FAS-VR-015 | The target period is `Open` or `SoftClosed` with adjustment authority. | Every posting | FAS-E-010 |
| FAS-VR-016 | Journal debits equal credits in functional currency at minor units, and every account purpose resolves to a valid account. | Every posting | FAS-E-025 |
| FAS-VR-017 | Component costs sum to the parent cost and each component has a distinct schedule. | Componentization | FAS-E-028 |
| FAS-VR-018 | Count scope resolves to at least one asset and every in-scope asset has a count line. | Physical count | FAS-E-023 |
| FAS-VR-019 | Held-for-sale classification date is not before the in-service date and no depreciation exists after it. | Held for sale | FAS-E-007 |
| FAS-VR-020 | A cost decrease does not reduce carrying amount below accumulated depreciation plus accumulated impairment without an approved impairment or revaluation. | Cost adjustment | FAS-E-006 |

### 4.4 Error Catalog

Error classes are `VALIDATION`, `POLICY`, `DUPLICATE`, `PERIOD`, `APPROVAL`, `IMMUTABLE`, `RATE`, and
`RECONCILIATION`. The class determines recovery, not a technical mechanism.

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| FAS-E-001 | `DUPLICATE` | Asset number or tag code already exists in its scope. | "This asset number or tag is already in use." | Use the next number or open the existing record. |
| FAS-E-002 | `VALIDATION` | Class inactive or invalid, hierarchy cycle, or a mandatory class attribute is missing. | "The asset class is not available or a mandatory attribute is missing." | Select an active class and supply the missing attributes. |
| FAS-E-003 | `POLICY` | A second active policy overlaps the same class, book type, and date range. | "An active policy already covers this class, book, and period." | End-date the existing policy or change the effective date. |
| FAS-E-004 | `POLICY` | Cost is below the capitalization threshold without an approved override. | "The cost is below the capitalization threshold." | Expense the item or obtain an approved override. |
| FAS-E-005 | `DUPLICATE` | A capitalization already exists for the same source document and line, or the same source event is replayed. | "This acquisition is already capitalized." | Open the existing asset or use the correct source line. |
| FAS-E-006 | `VALIDATION` | Cost components do not reconcile to evidence, a required reference is missing, or a journal total does not match its lines. | "The capitalized cost does not reconcile to its supporting evidence." | Correct the components, references, or amount and retry. |
| FAS-E-007 | `VALIDATION` | Date sequence is invalid, or a date falls outside the permitted range. | "The dates entered are not in a valid order." | Correct the acquisition, in-service, capitalization, or disposal date. |
| FAS-E-008 | `VALIDATION` | Useful life, rate, factor, salvage percentage, or statutory parameter is outside its permitted range. | "A depreciation parameter is outside its permitted range." | Correct the policy or statutory parameter. |
| FAS-E-009 | `POLICY` | The asset, book, or document state does not permit the action, including a disposed asset, a management-book posting, a negative reserve transfer, or an incomplete period close. | "The asset is not in a state that permits this action." | Complete the prerequisite step or use the permitted process. |
| FAS-E-010 | `PERIOD` | The target period is `Closed`, `PermanentlyClosed`, or `Future`. | "The accounting period does not accept this posting." | Select an open period or obtain reopen authority. |
| FAS-E-011 | `DUPLICATE` | A depreciation run is already posted for the ledger, book type, and period. | "Depreciation is already posted for this ledger, book, and period." | Reverse the existing run or select another period. |
| FAS-E-012 | `APPROVAL` | A required approval is missing, invalid, or violates segregation of duties. | "The required approval is missing or not valid." | Obtain approval from an authorized actor who is not the preparer or custodian. |
| FAS-E-013 | `POLICY` | The calculated charge would take accumulated depreciation above the salvage floor. | "The depreciation charge would reduce the asset below its salvage value." | The module limits the charge to the remaining depreciable amount. |
| FAS-E-014 | `IMMUTABLE` | The run cannot be reversed because a later period is posted, the run is locked, or the correction window has passed. | "This depreciation run can no longer be reversed." | Post the correction in the current open period or obtain reopen authority. |
| FAS-E-015 | `VALIDATION` | The asset book has no active depreciation schedule. | "This asset has no active depreciation schedule." | Regenerate the schedule or correct the missing in-service date or policy. |
| FAS-E-016 | `VALIDATION` | Transfer or life change date precedes the last posted depreciation date. | "The effective date is earlier than the last posted depreciation." | Use an effective date in the current or a future period. |
| FAS-E-017 | `VALIDATION` | Revaluation fair value or appraiser evidence is missing or invalid. | "A fair value and supporting evidence are required for revaluation." | Obtain and reference a reliable valuation. |
| FAS-E-018 | `POLICY` | Revaluation frequency or class policy is not satisfied, or the decrement treatment is invalid. | "The revaluation does not satisfy the class policy or frequency." | Adjust the revaluation date or obtain a policy exception. |
| FAS-E-019 | `VALIDATION` | Recoverable amount is not positive or the impairment loss exceeds carrying amount. | "The recoverable amount does not support this impairment loss." | Correct the recoverable amount or the carrying amount. |
| FAS-E-020 | `POLICY` | Impairment reversal is disabled, exceeds the ceiling, or relates to goodwill. | "The impairment reversal exceeds the permitted ceiling." | Limit the reversal to the ceiling or obtain a policy exception. |
| FAS-E-021 | `VALIDATION` | Disposal proceeds or costs are negative, or the derecognition percentage is outside 0–100. | "The disposal proceeds, costs, or percentage are invalid." | Correct the disposal values. |
| FAS-E-022 | `VALIDATION` | Split or merge does not preserve cost, accumulated depreciation, impairment, and reserve, or spans legal entities without a transfer. | "The split or merge does not preserve the asset balances." | Correct the allocation factors or process a legal-entity transfer first. |
| FAS-E-023 | `APPROVAL` | A count adjustment is unapproved, custodian sign-off is missing, or discrepancies are unexplained. | "The count cannot close until every discrepancy is approved and signed off." | Obtain approval and sign-off or document the discrepancy. |
| FAS-E-024 | `PERIOD` | The ledger rejected the journal because the period is closed. | "The ledger does not accept postings in this period." | Select an open period or obtain reopen authority. |
| FAS-E-025 | `VALIDATION` | The ledger rejected the journal as unbalanced or with an invalid account. | "The ledger rejected the journal as unbalanced or invalid." | Correct the accounts or amounts and resubmit. |
| FAS-E-026 | `RATE` | The required exchange rate is missing or unpublished. | "No approved exchange rate is available for this date." | Publish the rate, use an approved fallback, or defer the posting. |
| FAS-E-027 | `IMMUTABLE` | The asset is under legal hold or in a closed book. | "The asset is under legal hold or its book is closed." | Obtain release authority or post in the permitted period. |
| FAS-E-028 | `VALIDATION` | Component costs do not equal the parent cost, or a component lacks a distinct schedule. | "The component structure does not reconcile to the parent asset." | Correct the component costs and regenerate the schedules. |

---

## 5. Algorithms

### 5.1 FAS-ALG-001 — Capitalize an acquisition

```text
ALGORITHM FAS-ALG-001 — Capitalize an acquisition

INPUT:
  source_type: enum(AP_INVOICE | MANUAL | DONATION | TRANSFER_IN | CIP_TRANSFER)
  source_ref: object                       // invoice line, manual evidence, donation, transfer, or CIP
  class_id: uuid
  legal_entity_id: uuid
  currency: string(3)
  components: list<CostComponentInput>     // type, amount, currency, rate, evidence, capitalized flag
  acquisition_date: date
  in_service_date: date
  capitalization_date: date
  dimensions: object
  approval_ref: string
OUTPUT:
  asset: Asset
  journals: list<JournalResult>
  event: evt.fas.asset.capitalized

PRECONDITIONS:
  - class is Active and belongs to legal_entity_id
  - acquisition_date <= in_service_date <= capitalization_date
  - every mandatory class attribute is present
  - capitalization_date falls in an Open or authorized SoftClosed period

STEPS:
  1. IF ACTIVE_POLICY(class_id, ACCOUNTING, capitalization_date) IS NULL THEN RAISE FAS-E-003
  2. LET books := LEDGERS_FOR(legal_entity_id) WITH book types configured for the class
  3. LET entity_currency := FUNCTIONAL_CURRENCY(PRIMARY_LEDGER(legal_entity_id))
  4. FOR EACH component IN components:
       IF component.capitalized = false THEN CONTINUE
       IF component.currency <> entity_currency THEN
         LET rate := RATE(component.currency, entity_currency, SPOT, capitalization_date)
         LET converted := ROUND_HALF_UP(component.amount × rate, MINOR_UNITS(entity_currency))
       ELSE LET converted := component.amount
       APPEND converted TO converted_components
  5. LET cost := SUM(converted_components)
  6. LET transferred_dep := 0
  7. IF source_type = CIP_TRANSFER THEN
       LET cip := LOAD_CIP(source_ref.cip_id)
       IF source_ref.amount > cip.accumulated_cost THEN RAISE FAS-E-006
       LET cost := source_ref.amount
     ELSE IF source_type = TRANSFER_IN THEN
       LET cost := source_ref.gross_cost
       LET transferred_dep := source_ref.accumulated_depreciation
  8. IF cost <= 0 THEN RAISE FAS-E-006
  9. IF source_type <> TRANSFER_IN AND NOT THRESHOLD_PASS(cost, class_id, source_ref.group_key)
       AND NOT APPROVED_OVERRIDE(approval_ref) THEN RAISE FAS-E-004
 10. IF EXISTS_CAPITALIZATION(source_type, source_ref.document_id, source_ref.line_id)
     THEN RAISE FAS-E-005
 11. LET asset := CREATE Asset{class_id, legal_entity_id, status = Planned, acquisition_date,
       in_service_date, capitalization_date, currency, dimensions, source_ref,
       source_request_ref = source_ref.request_id}
 12. FOR EACH ledger IN books:
       LET book_cost := CONVERT_COST(cost, entity_currency,
         FUNCTIONAL_CURRENCY(ledger), capitalization_date)
       LET book_dep := CONVERT_COST(transferred_dep, entity_currency,
         FUNCTIONAL_CURRENCY(ledger), capitalization_date)
       LET snapshot := POLICY(class_id, BOOK_TYPE(ledger), capitalization_date)
       IF snapshot IS NULL THEN RAISE FAS-E-003
       LET book := CREATE AssetBook{asset, ledger, policy_snapshot = snapshot,
         cost = book_cost, accumulated_depreciation = book_dep,
         accumulated_impairment = 0, revaluation_surplus = 0}
       IF book.book_type = MANAGEMENT THEN CONTINUE
       IF source_type = TRANSFER_IN THEN
         LET journal := BUILD_TRANSFER_IN_JOURNAL(book_cost, book_dep, book_cost − book_dep)
       ELSE
         // SOURCE_CLEARING: AP_INVOICE and MANUAL → ASSET_ACQUISITION_CLEARING;
         // DONATION → ASSET_DONATION_INCOME; CIP_TRANSFER → CIP.
         LET journal := BUILD_CAPITALIZATION_JOURNAL(asset, book, source_type, book_cost,
           debit = ASSET_COST, credit = SOURCE_CLEARING(source_type))
       LET result := SUBMIT_JOURNAL(journal)          // EXT-FAS-GNL-01
       IF result.status <> Accepted THEN
         ROLLBACK asset AND book
         RAISE FAS-E-024 or FAS-E-025 per result.error
       APPEND result TO journals
 13. SET asset.status := Active
 14. FOR EACH book IN asset.books WHERE book.book_type <> MANAGEMENT:
       LET reason := IF source_type = TRANSFER_IN THEN TRANSFER_IN ELSE CAPITALIZATION
       CALL FAS-ALG-002(book, in_service_date, reason)
 15. IF source_type = CIP_TRANSFER THEN
       IF source_ref.amount = cip.accumulated_cost THEN
         SET cip.status := Transferred, cip.accumulated_cost := 0,
             cip.transferred_asset_id := asset, cip.transfer_date := capitalization_date
       ELSE
         SET cip.accumulated_cost := cip.accumulated_cost − source_ref.amount
 16. PUBLISH evt.fas.asset.capitalized
 17. RETURN asset, journals, event

POSTCONDITIONS:
  - asset.status = Active and cost equals the sum of capitalized components, the transferred CIP
    amount, or the evidenced gross cost for a transfer-in
  - one AssetBook exists per configured ledger; management books exist without journals
  - every submitted journal is accepted and no duplicate source_event_id exists
  - one Active schedule exists per posting book, starting at the in-service date
  - evt.fas.asset.capitalized is published exactly once

ERRORS:
  - FAS-E-002 class or mandatory attribute
  - FAS-E-003 no active policy for the class and book type
  - FAS-E-004 below threshold
  - FAS-E-005 duplicate capitalization
  - FAS-E-006 cost does not reconcile
  - FAS-E-007 invalid date sequence
  - FAS-E-024 period closed at the ledger
  - FAS-E-025 journal rejected as unbalanced or invalid
  - FAS-E-026 exchange rate missing

EXAMPLE:
  ACP invoice line: net 12,000.00 USD, non-recoverable tax 600.00 USD, recoverable tax 1,800.00 USD.
  Capitalized cost = 12,600.00 USD; threshold 5,000.00 USD passes.
  Journal: Dr ASSET_COST 12,600.00 / Cr ASSET_ACQUISITION_CLEARING 12,600.00.
  Schedule: cost 12,600.00, salvage 0.00, life 60 months, monthly 210.00.
```

### 5.2 FAS-ALG-002 — Generate a depreciation schedule

```text
ALGORITHM FAS-ALG-002 — Generate a depreciation schedule

INPUT:
  asset_book: AssetBook
  effective_date: date
  reason: enum(CAPITALIZATION | LIFE_CHANGE | METHOD_CHANGE | SALVAGE_CHANGE |
               REVALUATION | IMPAIRMENT | IMPAIRMENT_REVERSAL | TRANSFER | TRANSFER_IN |
               CORRECTION)
OUTPUT:
  schedule: DepreciationSchedule with lines

PRECONDITIONS:
  - asset_book.status = Active or Suspended
  - asset_book has an in-service date and a positive remaining life
  - salvage value is below the carrying basis

STEPS:
  1. LET policy := asset_book.policy_snapshot
  2. LET opening_cost := asset_book.cost
  3. LET salvage := ROUND_HALF_UP(opening_cost × policy.salvage_percent / 100, MINOR_UNITS)
  4. LET carrying := opening_cost − asset_book.accumulated_depreciation − asset_book.accumulated_impairment
  5. LET remaining_months := policy.useful_life_months − MONTHS_ELAPSED(in_service_date, effective_date)
  6. IF remaining_months <= 0 THEN RAISE FAS-E-008
  7. IF reason = LIFE_CHANGE OR reason = SALVAGE_CHANGE THEN
       LET remaining_months := NEW_REMAINING_LIFE(asset_book, effective_date)
  8. IF reason = CAPITALIZATION THEN
       LET depreciable := opening_cost − salvage
     ELSE LET depreciable := carrying − salvage
  9. LET lines := []
 10. LET first_period := PERIOD_CONTAINING(effective_date)
 11. FOR EACH period FROM first_period WHILE remaining_months > 0:
       LET factor := PRORATION_FACTOR(policy.convention, asset_book.in_service_date,
         effective_date, period, asset_book.disposal_date)
       IF factor = 0 THEN CONTINUE
       LET amount := CALCULATE_METHOD(policy.method, depreciable, remaining_months,
         carrying, factor, policy)
       LET amount := MIN(amount, MAX(0, carrying − salvage))
       IF period = LAST_PERIOD_OF_SCHEDULE THEN
         LET amount := MAX(0, carrying − salvage)
       APPEND ScheduleLine{period, amount, factor, accumulated_after, carrying_after} TO lines
       LET carrying := carrying − amount
       LET remaining_months := remaining_months − factor
 12. LET schedule := CREATE DepreciationSchedule{asset_book, version = PRIOR_VERSION + 1,
       reason, lines, planned_total = SUM(lines.amount), status = Active}
 13. SET PRIOR_ACTIVE_SCHEDULE.status := Superseded
 14. RETURN schedule

POSTCONDITIONS:
  - SUM(schedule.lines.planned_amount) = the depreciable amount
  - the final line leaves carrying amount equal to salvage value
  - exactly one Active schedule exists for the asset book
  - the prior version remains Superseded and unedited

ERRORS:
  - FAS-E-008 invalid life or parameters
  - FAS-E-009 asset not in a depreciable state
  - FAS-E-013 salvage floor reached before the schedule is complete

EXAMPLE:
  Cost 120,000.00, salvage 12,000.00, 60 months, straight line, mid-month convention,
  in-service 2026-04-18.
  Monthly depreciation = 1,800.00.
  2026: April 900.00 + May–December 14,400.00 = 15,300.00.
  2027–2030: 4 × 21,600.00 = 86,400.00.
  2031: January–March 5,400.00 + April 900.00 = 6,300.00.
  Total 108,000.00; carrying amount 12,000.00 at the end.
```

### 5.3 FAS-ALG-003 — Execute a depreciation run

```text
ALGORITHM FAS-ALG-003 — Execute a depreciation run

INPUT:
  ledger_id: uuid
  book_type: enum(ACCOUNTING | TAX | STATUTORY | MANAGEMENT)
  period_id: uuid
  mode: enum(PREVIEW | POST | REVERSE)
  run_id: uuid                                  // required for POST and REVERSE
  idempotency_key: string
OUTPUT:
  run: DepreciationRun
  journal: JournalResult or null

PRECONDITIONS:
  - period status is Open or SoftClosed with adjustment authority
  - no other Posted run exists for ledger_id + book_type + period_id
  - for POST: run.status = Approved or approval is not configured
  - for REVERSE: run.status = Posted and no later period is posted for the run's assets

STEPS:
  1. IF mode = PREVIEW THEN
       LET candidates := ASSET_BOOKS(ledger_id, book_type, period_id)
         WHERE status IN (Active, Impaired) AND in_service_date <= period.end_date
           AND (disposal_date IS NULL OR disposal_date >= period.start_date)
           AND NOT held_for_sale
       FOR EACH book IN candidates:
         LET line := CALCULATE_PERIOD_DEPRECIATION(book, period_id)
         IF line.amount > 0 OR line.is_exception THEN APPEND line TO lines
       LET run := CREATE DepreciationRun{status = Calculated, calculated_total = SUM(lines.amount),
         exception_count = COUNT(lines WHERE is_exception), lines}
       RETURN run, null
  2. IF mode = POST THEN
       LET run := LOAD_RUN(run_id)
       IF run.status IN (Posted, Reversed) THEN RETURN run, EXISTING_JOURNAL(run)
       IF run.status <> Approved AND APPROVAL_REQUIRED THEN RAISE FAS-E-012
       LET journal := BUILD_DEPRECIATION_JOURNAL(run)
         GROUPED BY expense_account_purpose, accumulated_account_purpose, cost_center_id,
                    department_id
       LET result := SUBMIT_JOURNAL(journal)       // EXT-FAS-GNL-01
       IF result.status <> Accepted THEN RAISE FAS-E-024 or FAS-E-025
       FOR EACH line IN run.lines WHERE line.status = Calculated:
         SET line.status := Posted
         UPDATE AssetBook.accumulated_depreciation += line.amount
         UPDATE AssetBook.carrying_amount -= line.amount
         UPDATE ACTIVE_SCHEDULE_LINE(line).status := Posted
       SET run.status := Posted; run.posted_total := run.calculated_total
       SET run.journal_id := result.journal_id; run.posted_at := NOW()
       PUBLISH evt.fas.depreciation.posted
       RETURN run, result
  3. IF mode = REVERSE THEN
       LET run := LOAD_RUN(run_id)
       IF run.status <> Posted THEN RAISE FAS-E-014
       IF LATER_PERIOD_POSTED(run.asset_ids, run.period_id) THEN RAISE FAS-E-014
       LET journal := BUILD_REVERSAL_JOURNAL(run.journal_id)
       LET result := SUBMIT_JOURNAL(journal)
       FOR EACH line IN run.lines WHERE line.status = Posted:
         SET line.status := Reversed
         UPDATE AssetBook.accumulated_depreciation -= line.amount
         UPDATE ACTIVE_SCHEDULE_LINE(line).status := Reversed
       SET run.status := Reversed; run.reversal_journal_id := result.journal_id
       PUBLISH evt.fas.depreciation.reversed
       RETURN run, result

POSTCONDITIONS:
  - SUM(run.lines.amount) = run.posted_total
  - run.posted_total = journal debit total = journal credit total
  - no asset below salvage value after the update

ERRORS:
  - FAS-E-010 period not open
  - FAS-E-011 run already posted
  - FAS-E-012 approval missing
  - FAS-E-014 reversal not permitted
  - FAS-E-015 no active schedule
  - FAS-E-024 period closed at the ledger
  - FAS-E-025 journal rejected

EXAMPLE:
  Preview of three assets: 1,800.00 + 2,000.00 + 3,000.00 = 6,800.00 USD.
  Posting journal: Dr DEPRECIATION_EXPENSE 6,800.00 / Cr ACCUMULATED_DEPRECIATION 6,800.00.
  Reversal journal: Dr ACCUMULATED_DEPRECIATION 6,800.00 / Cr DEPRECIATION_EXPENSE 6,800.00.
```

### 5.4 FAS-ALG-004 — Dispose of an asset

```text
ALGORITHM FAS-ALG-004 — Dispose of an asset

INPUT:
  asset_id: uuid
  disposal_type: enum(SALE | SCRAP | RETIREMENT | DONATION | TRADE_IN | PARTIAL_SALE | CASUALTY)
  disposal_date: date
  derecognition_percent: decimal(7,4)
  proceeds: money
  costs_of_disposal: money
  approval_ref: string
OUTPUT:
  disposal: AssetDisposal
  journals: list<JournalResult>

PRECONDITIONS:
  - asset status IN (Active, Impaired, HeldForSale)
  - disposal_date >= in_service_date
  - approval is valid and the custodian is not the sole approver
  - depreciation is posted through the period containing disposal_date

STEPS:
  1. LET book := ACCOUNTING_BOOK(asset_id)
     LET prior_status := asset.status
  2. IF disposal_date < asset.in_service_date THEN RAISE FAS-E-007
  3. IF NOT APPROVED(approval_ref, DISPOSAL, asset) THEN RAISE FAS-E-012
  4. IF depreciation_posted_through(book, disposal_date) = false THEN RAISE FAS-E-009
  5. LET pct := derecognition_percent / 100
  6. LET cost_d := ROUND_HALF_UP(book.cost.amount × pct, MINOR_UNITS)
  7. LET dep_d := ROUND_HALF_UP(book.accumulated_depreciation.amount × pct, MINOR_UNITS)
  8. LET imp_d := ROUND_HALF_UP(book.accumulated_impairment.amount × pct, MINOR_UNITS)
  9. LET reserve_d := ROUND_HALF_UP(book.revaluation_surplus.amount × pct, MINOR_UNITS)
 10. LET carrying_d := cost_d − dep_d − imp_d
 11. IF proceeds.currency <> book.cost.currency THEN
       LET rate := RATE(proceeds.currency, book.cost.currency, SPOT, disposal_date)
       LET functional_proceeds := ROUND_HALF_UP(proceeds.amount × rate, MINOR_UNITS)
     ELSE LET functional_proceeds := proceeds.amount
 12. IF functional_proceeds < 0 OR costs_of_disposal < 0 THEN RAISE FAS-E-021
 13. LET gain_loss := functional_proceeds − costs_of_disposal − carrying_d
 14. LET journal := BUILD_DISPOSAL_JOURNAL{
       Dr ACCUMULATED_DEPRECIATION dep_d,
       Dr ACCUMULATED_IMPAIRMENT imp_d,
       Dr ASSET_DISPOSAL_PROCEEDS_CLEARING functional_proceeds,
       Dr ASSET_DISPOSAL_LOSS ABS(gain_loss) IF gain_loss < 0,
       Cr ASSET_COST cost_d,
       Cr ASSET_DISPOSAL_GAIN gain_loss IF gain_loss > 0,
       Cr ASSET_DISPOSAL_PROCEEDS_CLEARING costs_of_disposal IF costs_of_disposal > 0}
 15. LET result := SUBMIT_JOURNAL(journal)          // EXT-FAS-GNL-01
 16. IF result.status <> Accepted THEN RAISE FAS-E-024 or FAS-E-025
 17. IF reserve_d > 0 THEN
       LET reserve_result := SUBMIT_JOURNAL(
         Dr REVALUATION_SURPLUS reserve_d / Cr RETAINED_EARNINGS reserve_d)
 18. UPDATE book: cost -= cost_d, accumulated_depreciation -= dep_d,
       accumulated_impairment -= imp_d, revaluation_surplus -= reserve_d
 19. IF derecognition_percent = 100 THEN
       IF disposal_type = RETIREMENT THEN SET asset.status := Retired
       ELSE SET asset.status := Disposed
     ELSE SET asset.status := prior_status
 20. CREATE AssetDisposal{status = Posted, gain_loss, ...}
 21. PUBLISH evt.fas.asset.disposed
 22. RETURN disposal, journals

POSTCONDITIONS:
  - cost, accumulated depreciation, accumulated impairment, and surplus are reduced by the
    derecognized share
  - a full disposal sets status Disposed or Retired; a partial disposal keeps the prior status
  - gain or loss and reserve transfer journals balance and reference the disposal
  - evt.fas.asset.disposed is published exactly once

ERRORS:
  - FAS-E-007 disposal date before in-service date
  - FAS-E-009 asset state does not permit disposal or depreciation is not posted through the date
  - FAS-E-012 disposal approval missing
  - FAS-E-021 invalid proceeds or percentage
  - FAS-E-024 period closed
  - FAS-E-025 journal rejected
  - FAS-E-026 exchange rate missing

EXAMPLE:
  Cost 180,000.00, accumulated depreciation 117,000.00, carrying amount 63,000.00,
  proceeds 70,000.00, costs 0.00, reserve 21,000.00, 100% disposal on 2026-09-30 after nine
  months of 2026 depreciation.
  Gain = 70,000.00 − 63,000.00 = 7,000.00.
  Journal: Dr accumulated depreciation 117,000.00; Dr proceeds clearing 70,000.00;
  Cr asset cost 180,000.00; Cr disposal gain 7,000.00. Total debits = total credits = 187,000.00.
  Reserve journal: Dr revaluation surplus 21,000.00 / Cr retained earnings 21,000.00.
```

### 5.5 FAS-ALG-005 — Revalue an asset

```text
ALGORITHM FAS-ALG-005 — Revalue an asset

INPUT:
  asset_book: AssetBook
  effective_date: date
  fair_value: money
  method: enum(GROSS_UP | NET_WRITE_OFF)
  evidence_ref: string
  approval_ref: string
OUTPUT:
  revaluation: AssetRevaluation
  journal: JournalResult

PRECONDITIONS:
  - fair value > 0 and evidence exists
  - class policy permits revaluation and the frequency condition is satisfied
  - effective_date is not before the last posted depreciation date
  - approval is valid

STEPS:
  1. LET carrying := cost − accumulated_depreciation − accumulated_impairment
  2. IF fair_value <= 0 THEN RAISE FAS-E-017
  3. IF NOT REVALUATION_POLICY_SATISFIED(asset_book, effective_date) THEN RAISE FAS-E-018
  4. IF method = GROSS_UP THEN
       LET index := fair_value / carrying
       LET new_cost := ROUND_HALF_UP(cost × index, MINOR_UNITS)
       LET new_dep := MAX(0, new_cost − fair_value − accumulated_impairment)
     ELSE
       LET new_cost := fair_value
       LET new_dep := 0
  5. LET change := fair_value − carrying
  6. IF change >= 0 THEN
       LET surplus_change := change; LET pl_change := 0
     ELSE
       LET offset := MIN(ABS(change), asset_book.revaluation_surplus)
       LET surplus_change := −offset
       LET pl_change := change + offset
  7. LET journal := BUILD_REVALUATION_JOURNAL(
       Dr ASSET_COST (new_cost − cost) IF positive,
       Cr ASSET_COST (cost − new_cost) IF negative,
       Cr ACCUMULATED_DEPRECIATION (new_dep − accumulated_depreciation) IF positive,
       Dr ACCUMULATED_DEPRECIATION (accumulated_depreciation − new_dep) IF negative,
       Cr REVALUATION_SURPLUS surplus_change IF positive,
       Dr REVALUATION_SURPLUS ABS(surplus_change) IF negative,
       Dr REVALUATION_DEFICIT_PL ABS(pl_change) IF negative)
  8. LET result := SUBMIT_JOURNAL(journal)
  9. IF result.status <> Accepted THEN RAISE FAS-E-024 or FAS-E-025
 10. UPDATE book: cost = new_cost, accumulated_depreciation = new_dep,
       revaluation_surplus += surplus_change
 11. CALL FAS-ALG-002(asset_book, effective_date, reason = REVALUATION)
 12. CREATE AssetRevaluation{status = Posted, ...}
 13. PUBLISH evt.fas.asset.revalued
 14. RETURN revaluation, result

POSTCONDITIONS:
  - book cost and accumulated depreciation reflect the revaluation; carrying amount = fair value
  - revaluation surplus changes by surplus_change and is never negative
  - a new schedule version uses the revalued carrying amount over the remaining life
  - evt.fas.asset.revalued is published exactly once

ERRORS:
  - FAS-E-017 fair value or evidence missing
  - FAS-E-018 policy or frequency not satisfied
  - FAS-E-024 period closed
  - FAS-E-025 journal rejected

EXAMPLE:
  Cost 120,000.00, accumulated depreciation 60,000.00, carrying 60,000.00,
  fair value 90,000.00, gross-up method.
  Index = 1.5; new cost 180,000.00; new accumulated depreciation 90,000.00; change 30,000.00.
  Journal: Dr asset cost 60,000.00; Cr accumulated depreciation 30,000.00;
  Cr revaluation surplus 30,000.00. Debits = credits = 60,000.00.
```

### 5.6 FAS-ALG-006 — Impair an asset and reverse an impairment

```text
ALGORITHM FAS-ALG-006 — Impair an asset and reverse an impairment

INPUT:
  asset_book: AssetBook
  test_date: date
  recoverable_amount: money
  mode: enum(IMPAIR | REVERSE)
  reversal_of_id: uuid                 // required for REVERSE
  approval_ref: string
OUTPUT:
  impairment: AssetImpairment
  journal: JournalResult

PRECONDITIONS:
  - asset status IN (Active, Impaired)
  - recoverable amount is evidenced
  - for REVERSE: impairment reversal is enabled and the prior impairment is posted
  - approval is valid

STEPS:
  1. LET book := asset_book
  2. LET carrying := cost − accumulated_depreciation − accumulated_impairment
  3. IF mode = IMPAIR THEN
       IF recoverable_amount <= 0 THEN RAISE FAS-E-019
       LET loss := MAX(0, carrying − recoverable_amount)
       IF loss = 0 THEN RETURN no_impairment
       IF loss > carrying THEN RAISE FAS-E-019
       LET journal := BUILD_IMPAIRMENT_JOURNAL(
         Dr IMPAIRMENT_LOSS loss / Cr ACCUMULATED_IMPAIRMENT loss)
       LET result := SUBMIT_JOURNAL(journal)
       UPDATE book.accumulated_impairment += loss
       SET asset.status := Impaired
       CALL FAS-ALG-002(book, test_date, reason = IMPAIRMENT)
       PUBLISH evt.fas.asset.impaired
     ELSE
       LET prior := LOAD_IMPAIRMENT(reversal_of_id)
       IF NOT IMPAIRMENT_REVERSAL_ENABLED() THEN RAISE FAS-E-020
       LET hypothetical_dep := DEPRECIATION_WITHOUT_IMPAIRMENT(book, test_date)
       LET hypothetical_carrying := book.cost − hypothetical_dep
       LET ceiling := MAX(0, hypothetical_carrying − carrying)
       LET reversal := MIN(MAX(0, recoverable_amount − carrying), ceiling,
         book.accumulated_impairment)
       IF reversal = 0 THEN RETURN no_reversal
       LET journal := BUILD_REVERSAL_JOURNAL(
         Dr ACCUMULATED_IMPAIRMENT reversal / Cr IMPAIRMENT_REVERSAL_INCOME reversal)
       // For a revalued asset, recognize the credit in REVALUATION_SURPLUS up to the related
       // revaluation surplus and in IMPAIRMENT_REVERSAL_INCOME thereafter; the total credit
       // equals reversal and the ceiling is unchanged.
       LET result := SUBMIT_JOURNAL(journal)
       UPDATE book.accumulated_impairment -= reversal
       IF book.accumulated_impairment = 0 THEN SET asset.status := Active
       CALL FAS-ALG-002(book, test_date, reason = IMPAIRMENT_REVERSAL)
  4. CREATE AssetImpairment{status = Posted, ...}
  5. RETURN impairment, result

POSTCONDITIONS:
  - accumulated impairment reflects the loss or reversal
  - carrying amount after impairment = recoverable amount; reversal never above the ceiling
  - reversal does not exceed the remaining accumulated impairment
  - the schedule is regenerated over the remaining life

ERRORS:
  - FAS-E-019 recoverable amount invalid or loss exceeds carrying
  - FAS-E-020 reversal not permitted or above ceiling
  - FAS-E-024 period closed
  - FAS-E-025 journal rejected

EXAMPLE:
  Impairment: cost 200,000.00, accumulated depreciation 50,000.00, carrying 150,000.00,
  recoverable 120,000.00 → loss 30,000.00.
  Journal: Dr IMPAIRMENT_LOSS 30,000.00 / Cr ACCUMULATED_IMPAIRMENT 30,000.00.
  Reversal: carrying 81,600.00, hypothetical carrying 102,000.00, ceiling 20,400.00,
  recoverable 130,000.00 → reversal 20,400.00.
  Journal: Dr ACCUMULATED_IMPAIRMENT 20,400.00 / Cr IMPAIRMENT_REVERSAL_INCOME 20,400.00.
```

### 5.7 FAS-ALG-007 — Transfer or reclassify an asset

```text
ALGORITHM FAS-ALG-007 — Transfer or reclassify an asset

INPUT:
  asset_id: uuid
  transfer_type: enum(DIMENSION | RECLASSIFICATION | CUSTODIAN)
  effective_date: date
  to_values: object                    // class, location, department, cost center, project, custodian
  reason: string
  approval_ref: string
OUTPUT:
  transfer: AssetTransfer
  journal: JournalResult or null

PRECONDITIONS:
  - asset status IN (Active, Impaired)
  - effective_date >= last posted depreciation date
  - to_values differ from current values
  - approval is valid

STEPS:
  1. LET asset := LOAD_ASSET(asset_id)
     LET book := ACCOUNTING_BOOK(asset_id)
  2. IF asset.status NOT IN (Active, Impaired) THEN RAISE FAS-E-009
  3. IF effective_date < LAST_POSTED_DEPRECIATION_DATE(asset) THEN RAISE FAS-E-016
  4. IF to_values = CURRENT_VALUES(asset) THEN RAISE FAS-E-009
  5. LET journal := null
     LET old_dimensions := CURRENT_VALUES(asset)
     LET new_dimensions := to_values
  6. IF transfer_type = RECLASSIFICATION THEN
       LET old_class := asset.asset_class_id; LET new_class := to_values.asset_class_id
       IF ACCOUNT_DETERMINATION(old_class) <> ACCOUNT_DETERMINATION(new_class) THEN
         LET journal := BUILD_RECLASS_JOURNAL(
           Dr ASSET_COST(new_class) book.cost,
           Cr ASSET_COST(old_class) book.cost,
           Dr ACCUMULATED_DEPRECIATION(old_class) book.accumulated_depreciation,
           Cr ACCUMULATED_DEPRECIATION(new_class) book.accumulated_depreciation)
       SET book.policy_snapshot := POLICY(new_class, book.book_type, effective_date)
     ELSE IF transfer_type = DIMENSION AND DIMENSIONS_DRIVE_ACCOUNTS(asset) THEN
       LET journal := BUILD_DIMENSION_JOURNAL(
         Dr ASSET_COST(new_dimensions) book.cost, Cr ASSET_COST(old_dimensions) book.cost,
         Dr ACCUMULATED_DEPRECIATION(old_dimensions) book.accumulated_depreciation,
         Cr ACCUMULATED_DEPRECIATION(new_dimensions) book.accumulated_depreciation)
  7. IF journal <> null THEN
       LET result := SUBMIT_JOURNAL(journal)
       IF result.status <> Accepted THEN RAISE FAS-E-024 or FAS-E-025
  8. APPLY to_values TO asset
  9. IF transfer_type = RECLASSIFICATION THEN
       CALL FAS-ALG-002(book, effective_date, reason = CORRECTION)
 10. CREATE AssetTransfer{status = Posted, ...}
 11. PUBLISH evt.fas.asset.transferred
 12. RETURN transfer, journal

POSTCONDITIONS:
  - the asset carries the target dimensions or class; cost and accumulated depreciation are unchanged
  - reclassification and dimension journals balance
  - evt.fas.asset.transferred is published exactly once

ERRORS:
  - FAS-E-009 asset state or no-op transfer
  - FAS-E-016 effective date before last depreciation
  - FAS-E-024 period closed
  - FAS-E-025 journal rejected

EXAMPLE:
  Cost 90,000.00, accumulated depreciation 27,000.00, cost center CC-100 → CC-200.
  Journal: Dr ASSET_COST(CC-200) 90,000.00 / Cr ASSET_COST(CC-100) 90,000.00;
  Dr ACCUMULATED_DEPRECIATION(CC-100) 27,000.00 / Cr ACCUMULATED_DEPRECIATION(CC-200) 27,000.00.
  Debits = credits = 117,000.00.

  Legal-entity transfers are not handled by this algorithm. They are processed as two paired
  journals under T-13 and T-14: the transferor derecognizes cost and accumulated depreciation at net
  book value against an intercompany receivable, and the transferee recognizes gross cost and
  accumulated depreciation against an intercompany payable. Both journals share the same source event.
```

### 5.8 FAS-ALG-008 — Split or merge assets

```text
ALGORITHM FAS-ALG-008 — Split or merge assets

INPUT:
  operation_type: enum(SPLIT | MERGE)
  source_asset_ids: list<uuid>
  target_specs: list<object>          // target class, dimensions, allocation factor or cost
  effective_date: date
  allocation_basis: enum(FAIR_VALUE | AREA | UNITS | COST | CARRYING_AMOUNT)
  residual_target_id: uuid
  approval_ref: string
OUTPUT:
  operation: AssetSplitMerge
  targets: list<Asset>

PRECONDITIONS:
  - all sources are Active or Impaired with no unposted depreciation or disposal
  - all sources and targets share one legal entity and currency
  - allocation factors sum to 1.0 before rounding
  - approval is valid

STEPS:
  1. FOR EACH source IN source_asset_ids:
       IF source.legal_entity_id <> TARGET_LEGAL_ENTITY THEN RAISE FAS-E-022
       LET source_total_cost += source.book.cost
       LET source_total_dep += source.book.accumulated_depreciation
       LET source_total_imp += source.book.accumulated_impairment
       LET source_total_reserve += source.book.revaluation_surplus
  2. LET factors := NORMALIZE(target_specs[*].allocation_factor)
  3. FOR EACH target IN target_specs:
       LET cost := ROUND_HALF_UP(source_total_cost × factors[target], MINOR_UNITS)
       LET dep := ROUND_HALF_UP(source_total_dep × factors[target], MINOR_UNITS)
       LET imp := ROUND_HALF_UP(source_total_imp × factors[target], MINOR_UNITS)
       LET reserve := ROUND_HALF_UP(source_total_reserve × factors[target], MINOR_UNITS)
       APPEND target_amounts
  4. LET residual_cost := source_total_cost − SUM(target_amounts.cost)
     LET residual_dep := source_total_dep − SUM(target_amounts.dep)
     LET residual_imp := source_total_imp − SUM(target_amounts.imp)
     LET residual_reserve := source_total_reserve − SUM(target_amounts.reserve)
     ADD residual_cost, residual_dep, residual_imp, residual_reserve TO residual_target_id
  5. CREATE target assets and books with allocated cost, accumulated depreciation,
     accumulated impairment, and revaluation surplus
  6. IF account determination or dimensions differ THEN
       BUILD_RECLASS_JOURNAL moving each allocated amount from source accounts to target accounts
       SUBMIT_JOURNAL(journal)
  7. FOR EACH source IN source_asset_ids:
       LET carrying := source.book.cost − source.book.accumulated_depreciation
         − source.book.accumulated_impairment
       SET source.status := Disposed
       LET technical_disposal := CREATE AssetDisposal{asset_id = source.id,
         disposal_type = IF operation_type = SPLIT THEN SPLIT ELSE MERGE,
         disposal_date = effective_date, derecognition_percent = 100, proceeds = 0,
         derecognized_cost = source.book.cost,
         derecognized_accumulated_depreciation = source.book.accumulated_depreciation,
         derecognized_accumulated_impairment = source.book.accumulated_impairment,
         derecognized_revaluation_surplus = source.book.revaluation_surplus,
         carrying_amount_derecognized = carrying, gain_loss = 0,
         approval_ref = approval_ref, status = Posted}
       SET source.disposal_id := technical_disposal.disposal_id
     No disposal journal is posted for a technical split or merge; the reclassification journal in
     step 6 carries any account movement and no gain or loss is recognized.
  8. CALL FAS-ALG-002 for each target book
  9. CREATE AssetSplitMerge{status = Posted, ...}
 10. PUBLISH evt.fas.asset.transferred
 11. RETURN operation, targets

POSTCONDITIONS:
  - SUM(target cost, accumulated depreciation, impairment, and reserve) = source totals
  - source assets are closed with no gain or loss
  - each target book has an Active schedule
  - no rounding residual remains unassigned

ERRORS:
  - FAS-E-022 allocation does not preserve amounts or spans legal entities
  - FAS-E-024 period closed
  - FAS-E-025 journal rejected

EXAMPLE:
  Split cost 150,000.00 and accumulated depreciation 45,000.00 60/40.
  Target A: cost 90,000.00, accumulated depreciation 27,000.00, carrying 63,000.00.
  Target B: cost 60,000.00, accumulated depreciation 18,000.00, carrying 42,000.00.
  Totals preserved: 150,000.00 and 45,000.00; no gain or loss.
```

### 5.9 FAS-ALG-009 — Roll forward and reconcile the register

```text
ALGORITHM FAS-ALG-009 — Roll forward and reconcile the register

INPUT:
  ledger_id: uuid
  period_id: uuid
  asset_class_id: uuid (optional)
OUTPUT:
  snapshot: AssetRegisterSnapshot
  breaks: list<ReconciliationBreak>

PRECONDITIONS:
  - the period is Open, SoftClosed, or Closed but not permanently closed
  - GNL balances for the same ledger and period are available through EXT-FAS-GNL-02

STEPS:
  1. LET opening := BALANCES_AS_OF(ledger_id, period.start_date − 1 day)
  2. LET movements := POSTED_MOVEMENTS(ledger_id, period)
       GROUP BY movement_type, asset_class_id
  3. LET additions := SUM(movements WHERE type = CAPITALIZATION)
  4. LET cip_transfers := SUM(movements WHERE type = CIP_TRANSFER)
  5. LET reval_inc := SUM(movements WHERE type = REVALUATION_INCREMENT)
  6. LET reval_dep := SUM(movements WHERE type = REVALUATION_ACCUM_DEP)
  7. LET disposals_cost := SUM(movements WHERE type = DISPOSAL_COST)
  8. LET disposals_dep := SUM(movements WHERE type = DISPOSAL_ACCUM_DEP)
  9. LET disposals_imp := SUM(movements WHERE type = DISPOSAL_ACCUM_IMP)
 10. LET depreciation := SUM(movements WHERE type = DEPRECIATION)
 11. LET impairment := SUM(movements WHERE type = IMPAIRMENT)
 12. LET reversal := SUM(movements WHERE type = IMPAIRMENT_REVERSAL)
 13. COMPUTE closing balances using FAS-CALC-016
 14. LET gl := GL_BALANCES(ledger_id, period_id, account_purposes =
       ASSET_COST, ACCUMULATED_DEPRECIATION, ACCUMULATED_IMPAIRMENT, REVALUATION_SURPLUS)
 15. FOR EACH purpose IN gl:
       LET break := gl.balance − register_balance(purpose)
       IF break <> 0 THEN
         APPEND ReconciliationBreak{purpose, amount = break, candidate_documents =
           UNPOSTED_OR_DUPLICATE_DOCUMENTS(purpose, period)} TO breaks
 16. CREATE AssetRegisterSnapshot{..., tied_to_gl = (breaks is empty)}
 17. RETURN snapshot, breaks

POSTCONDITIONS:
  - closing balances satisfy FAS-CALC-016 for cost, accumulated depreciation, and accumulated impairment
  - snapshot.tied_to_gl is true only when breaks is empty
  - every break names its purpose, amount, and candidate documents

ERRORS:
  - FAS-E-006 register and ledger do not reconcile, or ledger balances are unavailable

EXAMPLE:
  Opening cost 1,250,000.00; additions 300,000.00; CIP transfers 80,000.00;
  revaluation increment 60,000.00; disposals 120,000.00 → closing cost 1,570,000.00.
  Opening accumulated depreciation 420,000.00; depreciation 185,000.00;
  revaluation effect 24,000.00; disposals 90,000.00 → closing 539,000.00.
  Opening accumulated impairment 15,000.00; impairment 25,000.00; reversal 8,000.00;
  disposals 5,000.00 → closing 27,000.00.
  Closing carrying amount 1,570,000.00 − 539,000.00 − 27,000.00 = 1,004,000.00.
```

### 5.10 FAS-ALG-010 — Reconcile a physical count

```text
ALGORITHM FAS-ALG-010 — Reconcile a physical count

INPUT:
  count_id: uuid
  count_lines: list<CountLine>
  approval_ref: string
OUTPUT:
  count: PhysicalCount
  adjustments: list<AdjustmentResult>

PRECONDITIONS:
  - count is Planned or InProgress
  - every in-scope asset has a count line
  - custodian sign-off and approval exist before closure

STEPS:
  1. FOR EACH line IN count_lines:
       IF line.asset_id IS NULL AND line.result <> UNREGISTERED THEN RAISE FAS-E-023
       IF line.result = FOUND AND line.found_location_id = line.expected_location_id THEN
         SET line.result := FOUND
       ELSE IF line.result = FOUND AND locations differ THEN SET line.result := MISLOCATED
  2. FOR EACH asset IN scope WHERE NOT EXISTS count_line:
       CREATE CountLine{result = MISSING}
  3. LET variances := count_lines WHERE result IN (MISSING, MISLOCATED, UNREGISTERED, DAMAGED)
  4. FOR EACH variance:
       PROPOSE adjustment:
         MISSING → disposal type CASUALTY at carrying amount
         MISLOCATED → dimension transfer to found location
         UNREGISTERED → register and capitalize at fair value, or expense below threshold
         DAMAGED → impairment assessment, not an automatic write-off
  5. IF NOT APPROVED(approval_ref, COUNT_ADJUSTMENT) THEN RAISE FAS-E-023
  6. POST each approved adjustment through FAS-ALG-004, FAS-ALG-007, or FAS-ALG-001
  7. SET count.status := Closed; count.approved_by := approver; count.approved_at := NOW()
  8. PUBLISH evt.fas.count.completed
  9. RETURN count, adjustments

POSTCONDITIONS:
  - every in-scope asset has a count line
  - every missing, mislocated, or unregistered variance has an approved adjustment or documented
    disposition
  - the count is Closed and evt.fas.count.completed is published exactly once

ERRORS:
  - FAS-E-023 unapproved adjustment or missing sign-off
  - FAS-E-007 invalid count date
  - FAS-E-024 period closed

EXAMPLE:
  500 assets in scope; 483 found at the expected location; 3 mislocated; 12 missing; 2 unregistered.
  Missing asset cost 8,000.00, accumulated depreciation 3,000.00 → write-off 5,000.00.
  Mislocated assets are transferred; unregistered items are valued and capitalized if above threshold.
```

### 5.11 FAS-ALG-011 — Change useful life, salvage, or method

```text
ALGORITHM FAS-ALG-011 — Change useful life, salvage, or method

INPUT:
  asset_book: AssetBook
  change_type: enum(LIFE | SALVAGE | METHOD)
  new_value: object
  effective_date: date
  catch_up: bool
  approval_ref: string
OUTPUT:
  schedule: DepreciationSchedule
  catch_up_journal: JournalResult or null

PRECONDITIONS:
  - effective_date >= last posted depreciation date
  - new life leaves a positive remaining life
  - approval is valid

STEPS:
  1. LET book := asset_book
  2. IF effective_date < book.last_depreciation_date THEN RAISE FAS-E-007
  3. LET remaining_months := NEW_LIFE_MONTHS(book, new_value, effective_date)
  4. IF remaining_months <= 0 THEN RAISE FAS-E-008
  5. LET old_snapshot := book.policy_snapshot
  6. SET book.policy_snapshot := MERGE(old_snapshot, change_type, new_value)
  7. IF catch_up THEN
       LET required_to_date := DEPRECIATION_UNDER_NEW_ESTIMATE(book, effective_date)
       LET posted_to_date := book.accumulated_depreciation
       LET catch_up_amount := required_to_date − posted_to_date
       IF catch_up_amount <> 0 THEN
         LET journal := BUILD_ADJUSTMENT_JOURNAL(catch_up_amount,
           adjustment_type = CATCH_UP)
         LET result := SUBMIT_JOURNAL(journal)
         UPDATE book.accumulated_depreciation += catch_up_amount
  8. LET reason := MAP_CHANGE_REASON(change_type)   // LIFE → LIFE_CHANGE, SALVAGE → SALVAGE_CHANGE,
                                                   // METHOD → METHOD_CHANGE
     LET schedule := CALL FAS-ALG-002(book, effective_date, reason)
  9. RETURN schedule, catch_up_journal

POSTCONDITIONS:
  - the policy snapshot reflects the new life, salvage, or method from the effective date
  - periods before the effective date are unchanged
  - the remaining depreciable amount is allocated over the remaining life; catch-up is posted when
    configured

ERRORS:
  - FAS-E-007 effective date before last depreciation
  - FAS-E-008 remaining life invalid
  - FAS-E-012 approval missing
  - FAS-E-024 period closed

EXAMPLE:
  Cost 120,000.00, salvage 12,000.00, original life 60 months, 24 months posted at 1,800.00.
  Accumulated depreciation 43,200.00; carrying amount 76,800.00.
  New total life 48 months, effective month 25 → remaining 24 months.
  New monthly charge = (76,800.00 − 12,000.00) / 24 = 2,700.00.
```

### 5.12 FAS-ALG-012 — Calculate tax depreciation

```text
ALGORITHM FAS-ALG-012 — Calculate tax depreciation

INPUT:
  asset_book: AssetBook (book_type = TAX)
  tax_year: int
  statutory_rule: object
  actual_units: decimal(18,4) (optional)
OUTPUT:
  schedule: DepreciationSchedule
  deferred_tax_input: money

PRECONDITIONS:
  - the tax book is enabled and the tax class is mapped
  - the statutory rule is effective for tax_year
  - the tax ledger is configured for the legal entity

STEPS:
  1. LET rule := STATUTORY_RULE(asset_book.tax_class_code, tax_year)
  2. IF rule IS NULL THEN RAISE FAS-E-008
  3. LET basis := asset_book.tax_basis.amount
  4. IF rule.method = BONUS_AND_DECLINING THEN
       LET bonus := ROUND_HALF_UP(basis × rule.bonus_percent / 100, MINOR_UNITS)
       LET regular_base := basis − bonus
       LET regular := ROUND_HALF_UP(regular_base × rule.rate_percent / 100, MINOR_UNITS)
       LET charge := bonus + regular
     ELSE IF rule.method = POOL THEN
       LET charge := ROUND_HALF_UP(POOL_BALANCE(rule.pool_id) × rule.rate_percent / 100, MINOR_UNITS)
     ELSE
       LET charge := CALCULATE_METHOD(rule.method, basis, rule.life_months, ...)
  5. IF rule.annual_limit EXISTS THEN
       LET excess := MAX(0, charge − rule.annual_limit)
       SET charge := MIN(charge, rule.annual_limit)
       CARRY_FORWARD(excess, asset_book, tax_year + 1)
  6. SET asset_book.tax_basis := basis − charge
  7. LET schedule := UPSERT_TAX_SCHEDULE_LINE(asset_book, tax_year, charge)
  8. IF tax ledger is a posting ledger THEN
       SUBMIT_JOURNAL(Dr DEPRECIATION_EXPENSE charge / Cr ACCUMULATED_DEPRECIATION charge)
  9. LET accounting_carrying := ACCOUNTING_CARRYING(asset_book.asset_id)
     LET deferred_tax_input := MAX(0, accounting_carrying − asset_book.tax_basis) × rule.tax_rate
 10. RETURN schedule, deferred_tax_input

POSTCONDITIONS:
  - tax basis is reduced by the posted tax charge and any excess is carried forward
  - the tax schedule reflects the applied statutory parameters
  - the accounting book is unchanged
  - the deferred-tax input is available for the period

ERRORS:
  - FAS-E-008 statutory rule missing or parameter invalid
  - FAS-E-026 exchange rate missing
  - FAS-E-024 period closed

EXAMPLE:
  Tax basis 100,000.00; bonus 40%; declining rate 20%.
  Bonus 40,000.00; regular 60,000.00 × 20% = 12,000.00; charge 52,000.00; tax basis after 48,000.00.
```

---

## 6. End-to-End Processes

### 6.1 FAS-PROC-001 — Supplier invoice to capitalized asset

- **Trigger:** A supplier invoice line marked as capitalizable is posted in Accounts Payable, or a
  Fixed Asset Accountant selects a posted invoice line as a capitalization candidate.
- **Actors:** Accounts Payable Specialist, Fixed Asset Accountant, Capitalization Approver.
- **Steps:**
  1. ACP posts the supplier invoice; FAS consumes `evt.acp.invoice.posted` or retrieves the line through
     EXT-FAS-ACP-01.
  2. FAS checks that the line is capitalizable, not already capitalized, and carries a class hint,
     description, net amount, recoverable tax, and non-recoverable tax.
  3. The accountant confirms the asset class, acquisition date, in-service date, location, cost center,
     project, and custodian.
  4. FAS converts foreign-currency amounts at the capitalization-date rate through EXT-FAS-MCR-01.
  5. FAS applies the capitalization threshold and, when required, obtains capitalization approval.
  6. FAS executes FAS-ALG-001: creates the asset, books, cost components, and schedule, and posts the
     capitalization journal `Dr ASSET_COST / Cr ASSET_ACQUISITION_CLEARING` for the net capitalizable
     amount including non-recoverable tax.
  7. FAS publishes `evt.fas.asset.capitalized` and links the asset to the invoice line.
  8. The ACP clearing balance for the invoice line is cleared by the capitalization journal; ACP remains
     responsible for the supplier payable and the recoverable input tax.
- **Outputs:** `Asset`, `AssetBook`, `AssetCostComponent`, `DepreciationSchedule`, capitalization
  journal, event, audit trail.
- **Controls:** Duplicate capitalization check; threshold approval; segregation between asset creation
  and capitalization approval; reconciliation of the acquisition clearing account.
- **Exceptions:** ACP invoice reversed before capitalization (candidate cancelled); rate missing
  (FAS-E-026); journal rejected (asset remains `Planned`); amount below threshold (expensed with a
  recorded decision).

### 6.2 FAS-PROC-002 — Construction in progress to in-service asset

- **Trigger:** A project manager confirms that a constructed asset is ready for its intended use.
- **Actors:** Project Manager, Fixed Asset Accountant, Capitalization Approver.
- **Steps:**
  1. FAS opens a `CIPRecord` with a class, budget, project, and target in-service date.
  2. Capitalized materials, labour, and directly attributable costs are added as cost components; each
     addition posts `Dr CIP / Cr CIP_COST_CLEARING`.
  3. The project manager reviews accumulated cost against budget and provides readiness evidence.
  4. The accountant determines the transferred amount, which may be all or part of the CIP balance, and
     the in-service date.
  5. Capitalization approval is obtained; the transfer is posted as `Dr ASSET_COST / Cr CIP`.
  6. FAS creates or reuses the asset, generates the schedule from the in-service date, and publishes
     `evt.fas.asset.capitalized`.
  7. Any residual CIP balance remains open for later costs or is transferred in a subsequent period.
- **Outputs:** In-service asset, CIP transfer journal, schedule, event, reduced CIP balance.
- **Controls:** Budget-versus-actual review; readiness evidence; capitalization approval; no
  depreciation before readiness.
- **Exceptions:** Transfer exceeds CIP balance (FAS-E-006); period closed (transfer deferred); asset
  readiness disputed (CIP remains open).

### 6.3 FAS-PROC-003 — Monthly depreciation close

- **Trigger:** The accounting period's asset cut-off is reached.
- **Actors:** Fixed Asset Accountant, Fixed Asset Manager.
- **Steps:**
  1. Cut off capitalizations, CIP transfers, transfers, revaluations, impairments, and disposals for the
     period, or schedule them for the next period.
  2. Preview the depreciation run for each ledger and book type (FAS-ALG-003, mode `PREVIEW`).
  3. Review the total, the class summary, zero-charge assets, salvage-floor exceptions, held-for-sale
     exclusions, and assets without an active schedule.
  4. Correct data errors by reversing and rerunning affected calculations, not by editing posted lines.
  5. Obtain approval where configured.
  6. Post the run (FAS-ALG-003, mode `POST`); one journal per ledger and book type.
  7. Reconcile the register to the ledger (FAS-ALG-009) and investigate every difference.
  8. Close the FAS subledger for the period and create the register snapshot.
  9. Publish `evt.fas.depreciation.posted` and make the roll-forward available.
- **Outputs:** Posted depreciation run, journal, updated schedules and books, reconciliation evidence,
  register snapshot, roll-forward.
- **Controls:** Run approval; one posted run per period; reversal-only correction; reconciliation sign-off
  before close.
- **Exceptions:** Period already posted (FAS-E-011); journal rejected (run remains `Approved`); difference
  in reconciliation (close blocked until resolved); late asset (catch-up run in the next period).

### 6.4 FAS-PROC-004 — Disposal to derecognition

- **Trigger:** A disposal request for sale, scrap, retirement, donation, trade-in, casualty, or partial
  sale.
- **Actors:** Fixed Asset Accountant, Custodian, Controller, Fixed Asset Manager.
- **Steps:**
  1. The accountant records the disposal type, date, derecognition percentage, proceeds, costs of
     disposal, buyer reference, and evidence.
  2. FAS verifies the asset is active, impaired, or held for sale, and that depreciation is posted
     through the disposal period.
  3. Approval is obtained under the disposal matrix; the custodian cannot be the sole approver.
  4. FAS executes FAS-ALG-004: calculates derecognized cost, accumulated depreciation, accumulated
     impairment, reserve, and gain or loss.
  5. FAS posts the disposal journal and, where a revaluation surplus exists, the separate equity transfer
     from `REVALUATION_SURPLUS` to `RETAINED_EARNINGS`.
  6. FAS updates the asset status to `Disposed` or `Retired`, completes the schedule, releases the tag,
     and ends insurance and warranty tracking.
  7. FAS publishes `evt.fas.asset.disposed`.
  8. Proceeds collection is handled outside FAS against the clearing reference; FAS does not post the
     customer receipt.
- **Outputs:** `AssetDisposal`, disposal journal, reserve transfer journal, gain or loss, event, audit
  trail.
- **Controls:** Disposal approval; depreciation-through-date check; custodian segregation; reserve
  treatment review.
- **Exceptions:** Proceeds invalid (FAS-E-021); disposal before in-service date (FAS-E-007); journal
  rejected (asset remains active); partial disposal percentage invalid (FAS-E-021).

### 6.5 FAS-PROC-005 — Revaluation cycle

- **Trigger:** The class revaluation date or frequency is reached, or fair value differs materially from
  carrying amount.
- **Actors:** Fixed Asset Accountant, Controller, independent valuer (external evidence source).
- **Steps:**
  1. FAS selects the class or homogeneous group and confirms that the policy frequency is satisfied.
  2. The valuer provides fair value evidence; the appraiser reference is recorded.
  3. FAS calculates the proportionate gross-up, the new gross cost, the new accumulated depreciation, and
     the increment or decrement (FAS-CALC-011).
  4. The Controller reviews and approves the revaluation.
  5. On approval, FAS posts the revaluation journal; an increment is credited to `REVALUATION_SURPLUS`,
     a decrement offsets existing surplus and then profit or loss.
  6. FAS regenerates schedules over the remaining useful life from the revaluation date.
  7. Where the policy transfers excess depreciation, FAS posts the monthly equity transfer from surplus to
     retained earnings.
  8. On disposal, remaining surplus for the asset is transferred to retained earnings (FAS-ALG-004).
- **Outputs:** `AssetRevaluation`, journal, updated book and schedule, reserve movement, event, disclosure
  data.
- **Controls:** Independent valuation; Controller approval; frequency monitoring; reserve never negative;
  post-revaluation depreciation check.
- **Exceptions:** Fair value evidence missing (FAS-E-017); frequency not met (FAS-E-018); journal rejected
  (values unchanged); decrement exceeds surplus (excess to profit or loss).

### 6.6 FAS-PROC-006 — Impairment review

- **Trigger:** An impairment indicator is identified at a reporting date, or a statutory annual test
  applies.
- **Actors:** Fixed Asset Accountant, Controller, valuer or management (recoverable amount evidence).
- **Steps:**
  1. FAS records the indicator, for example a market decline, physical damage, obsolescence, or a
     restructuring plan.
  2. The recoverable amount is determined as the higher of fair value less costs to sell and value in
     use; for a cash-generating unit, the unit recoverable amount is used.
  3. FAS compares recoverable amount with carrying amount and calculates the loss (FAS-CALC-012).
  4. For a unit, the loss is allocated first to goodwill and then pro rata to the other assets, without
     reducing any asset below its own recoverable amount.
  5. The Controller approves the impairment.
  6. FAS posts `Dr IMPAIRMENT_LOSS / Cr ACCUMULATED_IMPAIRMENT`, updates the book, and regenerates the
     schedule over the remaining life.
  7. FAS publishes `evt.fas.asset.impaired` and records disclosure data.
  8. At later reporting dates, FAS assesses whether the indicators have reversed and, if so, applies
     FAS-FR-039 within the ceiling.
- **Outputs:** `AssetImpairment`, journal, revised schedule, event, reversal monitoring.
- **Controls:** Indicator documentation; recoverable-amount evidence; Controller approval; ceiling test
  for reversal.
- **Exceptions:** Recoverable amount above carrying (no loss, FAS-E-021 if submitted); reversal above
  ceiling (FAS-E-020); unit allocation does not reconcile (FAS-E-006).

### 6.7 FAS-PROC-007 — Annual physical verification

- **Trigger:** The annual count plan or a custodian or auditor request.
- **Actors:** Physical Verification Officer, Custodian, Fixed Asset Accountant, Fixed Asset Manager.
- **Steps:**
  1. FAS creates a count with a scope by legal entity, class, location, department, custodian, or tag
     range, and generates a count line for every in-scope asset.
  2. The count team records found, missing, mislocated, unregistered, or damaged results with the
     counting actor and time.
  3. FAS compares results with the register and produces a variance list.
  4. Each variance is investigated with the custodian; explanations and evidence are recorded.
  5. Adjustments are proposed: write-off for missing, transfer for mislocated, registration for
     unregistered, impairment assessment for damaged.
  6. The Fixed Asset Manager approves the adjustments and the custodian signs off the count.
  7. Adjustments are posted through the normal disposal, transfer, or capitalization processes; no
     register record is edited directly.
  8. The count is closed and `evt.fas.count.completed` is published.
- **Outputs:** `PhysicalCount`, `CountLine`, variance report, posted adjustments, sign-off evidence,
  event.
- **Controls:** Count team independence from custody; adjustment approval; sign-off before closure; audit
  trail of every line.
- **Exceptions:** Missing line without explanation (closure blocked, FAS-E-023); unregistered asset below
  threshold (expensed); count in a closed period (new count date required).

### 6.8 FAS-PROC-008 — Tax book year-end and book-versus-tax reconciliation

- **Trigger:** The tax year end or a statutory tax depreciation run.
- **Actors:** Tax Accountant, Fixed Asset Accountant, Fixed Asset Manager.
- **Steps:**
  1. The tax accountant confirms the statutory parameters effective for the tax year.
  2. FAS calculates tax depreciation per asset or pool (FAS-ALG-012), applying bonus allowances, rates,
     annual limits, and carry-forwards.
  3. FAS posts the tax depreciation to the tax ledger where the ledger is a posting ledger; the
     accounting book is unchanged.
  4. FAS produces the book-versus-tax reconciliation per asset and class, classifying differences as
     timing or permanent.
  5. FAS supplies deferred-tax inputs (temporary difference and tax rate) where deferred tax is enabled.
  6. The tax accountant reviews the reconciliation and the Fixed Asset Manager signs it off.
  7. FAS archives the applied parameter set, schedules, and reconciliation for the tax year.
- **Outputs:** Tax schedules, tax journal, book-versus-tax reconciliation, deferred-tax inputs, archived
  parameter evidence.
- **Controls:** Effective-dated statutory parameters; separate tax and accounting books; reconciliation
  sign-off; no manual override of tax basis without evidence.
- **Exceptions:** Statutory rule missing (FAS-E-008); tax ledger period closed (posting deferred); tax
  basis differs from the tax return (investigate and adjust with evidence).

---

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: GNL; its contract is defined in §7.2 and §7.3. Optional peers:
MCR, ACP, HRS, DEP; degraded modes are defined in §7.7. Every external entity used normatively is defined as
a local External Entity View in §2.2, and every interface has a local contract, stub, and conformance
scenario in §7.8.

FAS owns the asset register and every accounting decision about an asset: class policy, capitalization,
componentization, depreciation, transfers, revaluation, impairment, disposal, held-for-sale
classification, physical verification, insurance and warranty tracking, and the register
reconciliation. FAS does not own the supplier invoice, the payable, the exchange rate, the employee
record, the chart of accounts, the fiscal calendar, or the ledger.

| Data | FAS ownership | Source |
|---|---|---|
| Asset classes, policies, thresholds, numbering | Owns | FAS configuration |
| Assets, books, cost components, CIP | Owns | FAS |
| Depreciation schedules, runs, lines | Owns | FAS |
| Transfers, splits, merges, revaluations, impairments, disposals | Owns | FAS |
| Held-for-sale classification, counts, tags, insurance, warranty | Owns | FAS |
| Register snapshots and roll-forward | Owns | FAS |
| Ledger, period, chart of accounts, account purposes | Reads and snapshots identifiers | GNL |
| Supplier invoice and capitalizable amount | Reads and snapshots the reference and amount | ACP |
| Exchange rate | Reads and snapshots rate and date | MCR |
| Custodian identity and status | Reads and snapshots the employee identifier | HRS |
| Custom depreciation method definitions and calculated schedules | Reads and snapshots the method version, inputs, and returned schedule | DEP |
| Approval policy | Reads and records the applied policy | Governance |

Boundary rules:

1. FAS never posts a supplier invoice, a supplier payment, input tax, a bank receipt for disposal
   proceeds, or a general ledger period-close entry. Those belong to ACP, CSB, and GNL.
2. FAS never edits or reverses a journal it did not create. A journal created by FAS is reversed only
   by FAS through EXT-FAS-GNL-01.
3. FAS never changes an ACP invoice, an MCR rate, an HRS employee, a GNL period, or a GNL account. It
   stores references and snapshots.
4. ACP invoice matching, tolerances, withholding, and payment scheduling are outside FAS. FAS receives
   only the posted capitalizable line and its amount.
5. GNL period close, retained-earnings roll-forward, and financial statement presentation are outside
   FAS. FAS closes only its own subledger and supplies its roll-forward.
6. Proceeds collection is outside FAS. FAS records the proceeds and posts the disposal; the receivable
   or bank receipt is handled by the module that owns the collection process against the clearing
   reference FAS provides.

Where FAS states a local external error expectation for an optional peer, the peer publishes its own
code; the interface adapter maps the peer code to the local expectation. The local expectation
governs FAS's behavior, so FAS remains implementable without the peer's specification.

| Peer | Classification | Supplied to FAS | Consumed by FAS through | Degraded mode |
|---|---|---|---|---|
| GNL | Required | Ledger, period status, account validation, journal acceptance | EXT-FAS-GNL-01, EXT-FAS-GNL-02, `evt.gnl.period.status_changed` | Journal stub; no production ledger posting |
| MCR | Optional | Exchange rate | EXT-FAS-MCR-01 | Single functional currency; foreign-currency acquisition blocked without an approved manual rate |
| ACP | Optional | Capitalizable supplier invoice line | EXT-FAS-ACP-01, EXT-ACP-FAS-01, `evt.acp.invoice.posted` | Manual capitalization with free-text invoice reference |
| HRS | Optional | Custodian identity and status | EXT-FAS-HRS-01, `evt.hrs.employee.changed` | Free-text custodian reference; no status validation |
| DEP | Optional | Depreciation method definition and calculated schedule | EXT-FAS-DEP-01, `evt.dep.method_published` | FAS built-in methods and conventions; no custom/formula methods |

### 7.2 Required Inbound Interfaces

This section defines the required inbound validation contract and the optional inbound data contracts
that FAS consumes. Each is locally specified, versioned, and stubbed.

#### 7.2.1 EXT-FAS-GNL-02 — Accounting period and account validation (v1.0.0)

- **Direction:** Request outbound FAS → GNL; response inbound GNL → FAS.
- **Dependency:** Required.
- **Owner:** GNL (owns periods, accounts, and account purposes).
- **Purpose:** Confirm that a posting date falls in a period that accepts the journal and that every
  account purpose resolves to a valid account before FAS submits a journal or closes its subledger.
- **Trigger:** Depreciation preview and posting, capitalization, transfer, revaluation, impairment,
  disposal, and subledger close.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "ledger_id": "uuid",
    "posting_dates": ["2026-09-30"],
    "account_purposes": ["ASSET_COST", "ACCUMULATED_DEPRECIATION"],
    "as_of": "2026-09-30"
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "ledger_status": "Active",
    "periods": [
      {"posting_date": "2026-09-30", "period_id": "uuid", "status": "Open",
       "adjustment_allowed": true}
    ],
    "accounts": [
      {"account_purpose": "ASSET_COST", "account_code": "160100", "valid": true,
       "dimension_requirements": ["cost_center"]}
    ],
    "errors": []
  }
  ```
- **Success result:** A response with `ledger_status = Active`, an accepting period, and all purposes
  valid.
- **Business errors:** GNL-E-009 period or ledger does not accept the posting; GNL-E-002 invalid
  ledger or account configuration; GNL-E-005 account purpose not mapped.
- **Local GNL error mapping:** GNL-E-009 = period or ledger does not accept the posting;
  GNL-E-001 = journal unbalanced or incomplete; GNL-E-002 = invalid ledger or account configuration;
  GNL-E-004 = duplicate source event with different content; GNL-E-005 = account purpose not mapped;
  GNL-E-008 = required dimension missing or invalid.
- **Idempotency:** Read-only; repeating the request returns current status and has no business effect.
- **Timing:** Before a journal is submitted and before a subledger close is certified. FAS stores the
  response as evidence for the journal or close.
- **Standalone stub:** A local table of ledgers, periods, and account purposes. It accepts configured
  test dates, returns `Open` for the current test period, returns `Closed` for dates explicitly marked
  closed, and validates purposes against a local mapping. It never changes FAS data.
- **Data ownership:** FAS stores only the period identifier, status, account code, and validation
  result attached to its own journal or close evidence. FAS does not store or alter GNL master data.
- **Conformance scenarios:**
  1. Open period and valid purposes → response confirms both; FAS proceeds to submit the journal.
  2. Closed period → response returns GNL-E-009; FAS blocks the posting and leaves the document
     unposted.
  3. Unknown account purpose → response returns GNL-E-005; FAS blocks the posting and reports the
     purpose that failed.

#### 7.2.2 EXT-FAS-ACP-01 — Retrieve a capitalizable supplier invoice line (v1.0.0) — Optional

- **Direction:** Request outbound FAS → ACP; response inbound ACP → FAS.
- **Dependency:** Optional.
- **Owner:** ACP.
- **Purpose:** Supply the invoice reference, supplier, currency, net amount, recoverable tax,
  non-recoverable tax, and capitalizable flag for an acquisition.
- **Trigger:** A capitalization candidate is created from `evt.acp.invoice.posted` or selected manually.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "legal_entity_id": "uuid",
    "invoice_id": "uuid",
    "line_ref": "string(40)",
    "include_reversed": false
  }
  ```
- **Response:** A `SupplierInvoiceView` with the requested line plus header amounts, status, and
  posting date.
- **Success result:** The line exists, belongs to the legal entity, is `Posted`, and is marked
  capitalizable.
- **Local external error expectations:** EXT-FAS-ACP-001 invoice not found; EXT-FAS-ACP-002 invoice not posted; EXT-FAS-ACP-003 line not
  capitalizable; EXT-FAS-ACP-004 invoice reversed.
- **Idempotency:** Read-only; no key required.
- **Timing:** At candidate creation and again immediately before capitalization. If the invoice was
  reversed in between, capitalization is blocked.
- **Standalone stub:** A local fixture of at least three posted invoices with capitalizable and
  non-capitalizable lines, one reversed invoice, and one foreign-currency invoice.
- **Data ownership:** FAS stores the invoice identifier, line reference, supplier reference, currency,
  and amounts as an immutable snapshot on the asset. ACP remains the owner of the invoice.
- **Conformance scenarios:**
  1. Posted capitalizable line → returned with net 12,000.00 and non-recoverable tax 600.00; FAS
     capitalizes 12,600.00.
  2. Reversed invoice → EXT-FAS-ACP-004; FAS blocks capitalization and keeps the candidate open for
     correction.
  3. Non-capitalizable line → EXT-FAS-ACP-003; FAS does not create an asset.

#### 7.2.3 EXT-FAS-MCR-01 — Exchange rate lookup (v1.0.0) — Optional

- **Direction:** Request outbound FAS → MCR; response inbound MCR → FAS.
- **Dependency:** Optional.
- **Owner:** MCR.
- **Purpose:** Obtain an approved rate to translate a foreign-currency acquisition cost or disposal
  proceeds into the ledger functional currency.
- **Trigger:** A cost component, asset, or disposal uses a currency different from the ledger
  functional currency.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "from_currency": "EUR",
    "to_currency": "USD",
    "rate_type": "SPOT",
    "effective_date": "2026-09-30"
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "rate_id": "uuid",
    "from_currency": "EUR",
    "to_currency": "USD",
    "rate_type": "SPOT",
    "effective_date": "2026-09-30",
    "rate": "1.084200000000",
    "status": "Published",
    "source": "central_bank"
  }
  ```
- **Success result:** A published rate whose effective date is the requested date or the most recent
  prior published date under the configured rate policy.
- **Local external error expectations:** EXT-FAS-MCR-001 rate not found; EXT-FAS-MCR-002 rate not published; EXT-FAS-MCR-003 currency
  inactive.
- **Idempotency:** Read-only; no key required.
- **Timing:** At capitalization or disposal. The rate and effective date are snapshotted; later rate
  changes do not alter the asset.
- **Standalone stub:** A local rate table with EUR/USD, GBP/USD, and JPY/USD rates and one unpublished
  rate for failure testing.
- **Data ownership:** FAS stores `rate_id`, rate, rate type, and effective date on the cost component
  or disposal. MCR remains the owner of the rate.
- **Conformance scenarios:**
  1. Published rate for the date → EUR 25,000.00 at 1.0842 becomes USD 27,105.00.
  2. Missing rate → EXT-FAS-MCR-001; FAS blocks capitalization and retains the candidate.
  3. Unpublished rate → EXT-FAS-MCR-002; FAS blocks unless an approved manual rate is configured and used.

#### 7.2.4 EXT-FAS-HRS-01 — Custodian lookup (v1.0.0) — Optional

- **Direction:** Request outbound FAS → HRS; response inbound HRS → FAS.
- **Dependency:** Optional.
- **Owner:** HRS.
- **Purpose:** Validate that a custodian is an active employee of the asset's legal entity.
- **Trigger:** Custodian assignment at registration, transfer, or physical count.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "employee_id": "uuid",
    "legal_entity_id": "uuid"
  }
  ```
- **Response:** A `CustodianView` with employee identifier, display name, department, location, and
  status.
- **Success result:** The employee exists, belongs to the legal entity, and is `Active` or `OnLeave`.
- **Local external error expectations:** EXT-FAS-HRS-001 employee not found; EXT-FAS-HRS-002 employee terminated; EXT-FAS-HRS-003 employee
  belongs to another legal entity.
- **Idempotency:** Read-only; no key required.
- **Timing:** At assignment and at count review. The asset stores the employee identifier; the display
  name is read for reporting and not treated as master data.
- **Standalone stub:** A local fixture of active, on-leave, and terminated employees for two legal
  entities.
- **Data ownership:** FAS stores the employee identifier and the assignment date. HRS remains the owner
  of the employee record.
- **Conformance scenarios:**
  1. Active employee in the legal entity → assignment accepted.
  2. Terminated employee → EXT-FAS-HRS-002; FAS blocks a new assignment.
  3. Employee in another legal entity → EXT-FAS-HRS-003; FAS blocks the assignment.

#### 7.2.5 EXT-ACP-FAS-01 — Receive a capitalization candidate (v1.0.0) — Optional

- **Direction:** Inbound request ACP → FAS; response FAS → ACP.
- **Dependency:** Optional. This is the push alternative to the EXT-FAS-ACP-01 pull interface and to
  manual capitalization; all three create one candidate per invoice line.
- **Owner:** FAS (creates and owns the candidate and the asset).
- **Purpose:** Let ACP propose a posted invoice line for capitalization and receive an acceptance or
  rejection without blocking the supplier invoice journal.
- **Trigger:** ACP posts an invoice line flagged as a fixed-asset candidate.
- **Request:**
  ```json
  {
    "capitalization_request_id": "uuid",
    "invoice_id": "uuid",
    "invoice_line_id": "uuid",
    "description": "Server equipment",
    "cost": {"amount": "12000.00", "currency": "USD"},
    "asset_class_id": "uuid",
    "in_service_date": "2026-04-18",
    "useful_life_months": 60,
    "supplier_id": "uuid",
    "dimensions": {"cost_center_id": "CC-100", "location_id": "LOC-1"}
  }
  ```
- **Response:**
  ```json
  {
    "capitalization_request_id": "uuid",
    "status": "ACCEPTED",
    "candidate_id": "uuid",
    "asset_id": null,
    "rejection_code": null,
    "rejection_reason": null
  }
  ```
- **Success result:** `ACCEPTED` with a candidate identifier and no asset identifier yet. FAS creates
  the asset in `Planned`, validates the class, cost, dates, and duplicate, and waits for the accountant
  to confirm the class, dates, dimensions, and approval before capitalizing. The asset identifier is
  returned through `evt.fas.asset.capitalized`, which ACP consumes to set its request to `Capitalized`.
- **Business errors:** FAS-E-002 invalid class or missing attribute; FAS-E-005 duplicate candidate;
  FAS-E-006 cost invalid; FAS-E-007 invalid in-service date. The response carries the FAS code and
  business message in `rejection_code` and `rejection_reason`.
- **Idempotency:** `capitalization_request_id` is unique. A replay returns the same `candidate_id` and
  the current `asset_id`; a different payload under the same key is rejected with FAS-E-005.
- **Timing:** After the invoice journal is posted; the ACP invoice journal is never blocked by FAS. The
  response is synchronous; capitalization may occur in a later period.
- **Standalone stub:** A local candidate register with a deterministic candidate identifier; it accepts
  valid fixture requests, rejects invalid classes and dates, and returns the same candidate for a
  replay.
- **Data ownership:** FAS owns the candidate and the asset. ACP stores the request identifier, status,
  and returned asset identifier; ACP does not create or modify asset records.
- **Conformance scenarios:**
  1. Valid request for 12,000.00 USD → `ACCEPTED` with one candidate; later capitalization publishes
     `evt.fas.asset.capitalized` with the asset identifier and ACP stores it.
  2. Request with an inactive class → `REJECTED` with FAS-E-002; no asset or candidate is created.
  3. Replay of the same `capitalization_request_id` → same candidate identifier, no second asset.

#### 7.2.6 EXT-FAS-DEP-01 — Request a depreciation schedule or period calculation (v1.0.0) — Optional

- **Direction:** Request outbound FAS → DEP; response inbound DEP → FAS.
- **Provider contract:** DEP's `EXT-DEP-FAS-01` (the adapter maps the two local identifiers).
- **Dependency:** Optional. Without it, FAS uses its built-in methods and conventions.
- **Owner:** DEP (owns method definitions and calculation); FAS owns the asset, run, and posting.
- **Purpose:** Obtain a method-versioned depreciation schedule or period charge for an asset under a
  configured method, including formula-based, component, tax-book, or jurisdiction-specific methods.
- **Trigger:** Depreciation preview or posting, method change, life/residual change, transfer,
  disposal, or a what-if simulation.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "asset_id": "uuid",
    "asset_class_id": "uuid",
    "ledger_id": "uuid",
    "book_type": "ACCOUNTING|TAX|MANAGEMENT",
    "jurisdiction_code": "AE-AJ",
    "method_id": "uuid",
    "method_version_id": "uuid",
    "cost": {"amount": "120000.00", "currency": "AED"},
    "residual_value": {"amount": "0.00", "currency": "AED"},
    "in_service_date": "2026-04-01",
    "useful_life_months": 60,
    "convention": "MID_MONTH",
    "period_start": "2026-04-01",
    "period_end": "2026-12-31",
    "prior_accumulated_depreciation": {"amount": "0.00", "currency": "AED"},
    "units_used": null,
    "carrying_amount_before": {"amount": "120000.00", "currency": "AED"}
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "method_version_id": "uuid",
    "calculation_id": "uuid",
    "schedule": [
      {"period": "2026-04", "depreciation": {"amount": "15300.00", "currency": "AED"},
       "accumulated": {"amount": "15300.00", "currency": "AED"},
       "closing_nbv": {"amount": "104700.00", "currency": "AED"}}
    ],
    "period_charge": {"amount": "15300.00", "currency": "AED"},
    "warnings": [],
    "errors": []
  }
  ```
- **Success result:** A method-versioned schedule/charge that FAS can preview or post; FAS stores the
  method version and calculation ID as evidence.
- **Business errors:** DEP-E-002 method not found; DEP-E-006 method or classification not applicable;
  DEP-E-015 jurisdiction or rule pack unresolved; DEP-E-021 residual/cap would be breached; DEP-E-013
  formula execution failed. FAS blocks the run and reports the method and asset.
- **Idempotency:** `request_id` is unique; a replay returns the same calculation ID and schedule; the
  calculation is read-only and changes no asset data.
- **Timing:** Before the FAS depreciation preview/posting; the response is snapshotted for the run.
- **Standalone stub:** Deterministic schedule for the test asset using straight-line and mid-month at
  120,000.00 / 60 months; returns the same calculation ID for a repeated `request_id`.
- **Data ownership:** FAS stores only the method version, calculation ID, inputs, and returned amounts.
  DEP never writes the asset, schedule of record, or ledger.
- **Conformance scenarios:**
  1. Straight-line method, mid-month convention, 120,000.00 over 60 months → 2026 charge 15,300.00.
  2. Method not applicable to the asset class → DEP-E-006; FAS blocks the run and keeps the asset
     unposted.
  3. Replay of the same `request_id` → same calculation ID and schedule; no duplicate calculation.

### 7.3 Provided Outbound Interfaces

#### 7.3.1 EXT-FAS-GNL-01 — Post a journal entry to the general ledger (v1.0.0)

- **Direction:** Outbound request FAS → GNL; response GNL → FAS.
- **Dependency:** Required.
- **Owner:** GNL (accepts, validates, and stores journals).
- **Purpose:** Record the accounting consequence of a capitalization, CIP transfer, depreciation,
  transfer, revaluation, impairment, reversal, or disposal.
- **Trigger:** The FAS business document reaches its posting step.
- **Request:** A `JournalEntry` per §7.6.2, with `source_module = "FAS"`, a unique `source_event_id`,
  `source_document_type`, and balanced lines with account purposes.
- **Success result:** `{"journal_id": "uuid", "status": "Posted", "posting_date": "YYYY-MM-DD",
  "period_id": "uuid"}`.
- **Business errors:** GNL-E-009 period or ledger does not accept the posting; GNL-E-001 journal
  unbalanced or incomplete; GNL-E-002 invalid ledger, account, or configuration; GNL-E-005 account
  purpose not mapped; GNL-E-004 duplicate source event with different content; GNL-E-008 required
  dimension missing or invalid.
- **Idempotency:** `source_event_id` is unique per ledger. A replay with the same key returns the
  original `journal_id` and posts nothing new. A different payload with the same key is rejected with
  GNL-E-004.
- **Timing:** Before FAS marks the document posted or publishes its event. If GNL rejects, the FAS
  document remains in its pre-posting state and the error is recorded for correction.
- **Standalone stub:** Accepts any balanced journal whose accounts exist in a local stub chart and
  whose period is configured open; stores the journal; returns a deterministic journal identifier
  derived from `source_event_id`; rejects duplicates, closed periods, unbalanced journals, unknown
  accounts, and missing required dimensions.
- **Data ownership:** GNL owns the posted journal. FAS stores the returned `journal_id`, status, and
  amount summary as evidence and never edits the journal. Corrections are new reversal requests from
  FAS.
- **Conformance scenarios:**
  1. Balanced capitalization journal in an open period → accepted once; the returned journal carries
     12,600.00 in debits and credits.
  2. Same `source_event_id` replayed → same `journal_id` returned; no second journal exists.
  3. Closed period → GNL-E-009; the asset remains `Planned` and no schedule is activated.
  4. Unbalanced journal → GNL-E-001; no partial posting and the FAS document remains unposted.
  5. Journal with an unmapped account purpose → GNL-E-005; FAS reports the failing purpose and does not
     mark the document posted.

This is FAS's only outbound request interface. All other outbound communication is through the events
in §7.4.

### 7.4 Published Events

Events are business facts in the past tense. The event names and envelope below are *(shared
definition, locally restated)*. `event_id` is the idempotency key; ordering is per the stated key.
Consumers must tolerate unknown optional fields and must ignore a duplicate `event_id`.

#### 7.4.1 evt.fas.asset.capitalized (v1.0.0)

```json
{
  "event": "evt.fas.asset.capitalized",
  "version": "1.0.0",
  "trigger": "Asset committed as Active after the capitalization journal is accepted",
  "key": "legal_entity_id + asset_id",
  "payload": {
    "event_id": "uuid",
    "asset_id": "uuid",
    "asset_number": "FAS-000123",
    "legal_entity_id": "uuid",
    "ledger_id": "uuid",
    "asset_class_id": "uuid",
    "source_type": "AP_INVOICE",
    "source_document_id": "uuid",
    "source_request_ref": "uuid",
    "cost": {"amount": "12600.00", "currency": "USD"},
    "in_service_date": "2026-04-18",
    "capitalization_date": "2026-04-18",
    "journal_id": "uuid",
    "occurred_at": "2026-04-18T09:15:00+04:00"
  },
  "consumers": ["GNL", "MCR"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.2 evt.fas.asset.transferred (v1.0.0)

```json
{
  "event": "evt.fas.asset.transferred",
  "version": "1.0.0",
  "trigger": "Transfer, reclassification, split, or merge posted",
  "key": "legal_entity_id + asset_id",
  "payload": {
    "event_id": "uuid",
    "asset_id": "uuid",
    "transfer_id": "uuid",
    "transfer_type": "DIMENSION",
    "effective_date": "2026-09-01",
    "from_values": {"cost_center_id": "CC-100", "location_id": "LOC-1"},
    "to_values": {"cost_center_id": "CC-200", "location_id": "LOC-2"},
    "journal_id": "uuid",
    "occurred_at": "2026-09-01T10:00:00+04:00"
  },
  "consumers": ["GNL"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.3 evt.fas.asset.revalued (v1.0.0)

```json
{
  "event": "evt.fas.asset.revalued",
  "version": "1.0.0",
  "trigger": "Revaluation posted to the ledger",
  "key": "legal_entity_id + asset_id",
  "payload": {
    "event_id": "uuid",
    "asset_id": "uuid",
    "revaluation_id": "uuid",
    "effective_date": "2026-01-01",
    "carrying_before": {"amount": "60000.00", "currency": "USD"},
    "fair_value": {"amount": "90000.00", "currency": "USD"},
    "surplus_change": {"amount": "30000.00", "currency": "USD"},
    "profit_or_loss_change": {"amount": "0.00", "currency": "USD"},
    "journal_id": "uuid",
    "occurred_at": "2026-01-01T11:30:00+04:00"
  },
  "consumers": ["GNL", "MCR"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.4 evt.fas.asset.impaired (v1.0.0)

```json
{
  "event": "evt.fas.asset.impaired",
  "version": "1.0.0",
  "trigger": "Impairment loss or impairment reversal posted to the ledger",
  "key": "legal_entity_id + asset_id",
  "payload": {
    "event_id": "uuid",
    "asset_id": "uuid",
    "impairment_id": "uuid",
    "test_date": "2026-06-30",
    "direction": "LOSS",
    "impairment_amount": {"amount": "30000.00", "currency": "USD"},
    "reversal_amount": {"amount": "0.00", "currency": "USD"},
    "recoverable_amount": {"amount": "120000.00", "currency": "USD"},
    "journal_id": "uuid",
    "occurred_at": "2026-06-30T16:00:00+04:00"
  },
  "consumers": ["GNL"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.5 evt.fas.asset.disposed (v1.0.0)

```json
{
  "event": "evt.fas.asset.disposed",
  "version": "1.0.0",
  "trigger": "Disposal or retirement posted and the asset derecognized",
  "key": "legal_entity_id + asset_id",
  "payload": {
    "event_id": "uuid",
    "asset_id": "uuid",
    "disposal_id": "uuid",
    "disposal_type": "SALE",
    "disposal_date": "2026-09-30",
    "derecognition_percent": "100.0000",
    "proceeds": {"amount": "70000.00", "currency": "USD"},
    "gain_loss": {"amount": "7000.00", "currency": "USD"},
    "journal_id": "uuid",
    "reserve_transfer_journal_id": "uuid",
    "occurred_at": "2026-09-30T15:00:00+04:00"
  },
  "consumers": ["GNL", "ACP", "MCR"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.6 evt.fas.depreciation.posted (v1.0.0)

```json
{
  "event": "evt.fas.depreciation.posted",
  "version": "1.0.0",
  "trigger": "Depreciation run posted to the ledger",
  "key": "ledger_id + period_id + book_type",
  "payload": {
    "event_id": "uuid",
    "run_id": "uuid",
    "ledger_id": "uuid",
    "book_type": "ACCOUNTING",
    "period_id": "uuid",
    "period_start": "2026-09-01",
    "period_end": "2026-09-30",
    "total_depreciation": {"amount": "6800.00", "currency": "USD"},
    "asset_count": 3,
    "journal_id": "uuid",
    "occurred_at": "2026-09-30T18:00:00+04:00"
  },
  "consumers": ["GNL", "MCR"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.7 evt.fas.depreciation.reversed (v1.0.0)

```json
{
  "event": "evt.fas.depreciation.reversed",
  "version": "1.0.0",
  "trigger": "Depreciation run reversed",
  "key": "ledger_id + period_id + book_type",
  "payload": {
    "event_id": "uuid",
    "run_id": "uuid",
    "ledger_id": "uuid",
    "book_type": "ACCOUNTING",
    "period_id": "uuid",
    "reversed_amount": {"amount": "6800.00", "currency": "USD"},
    "reversal_journal_id": "uuid",
    "reason": "Incorrect cost center allocation",
    "occurred_at": "2026-10-02T09:00:00+04:00"
  },
  "consumers": ["GNL"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

#### 7.4.8 evt.fas.count.completed (v1.0.0)

```json
{
  "event": "evt.fas.count.completed",
  "version": "1.0.0",
  "trigger": "Physical count closed with approved adjustments",
  "key": "legal_entity_id + count_id",
  "payload": {
    "event_id": "uuid",
    "count_id": "uuid",
    "legal_entity_id": "uuid",
    "count_date": "2026-11-30",
    "assets_in_scope": 500,
    "found": 483,
    "missing": 12,
    "mislocated": 3,
    "unregistered": 2,
    "adjustment_ids": ["uuid"],
    "occurred_at": "2026-12-02T17:00:00+04:00"
  },
  "consumers": ["GNL"],
  "duplicate_behavior": "Consumer ignores a repeated event_id."
}
```

### 7.5 Consumed Events

#### 7.5.1 evt.gnl.period.status_changed (v1.0.0) — Required

- **Producer:** GNL.
- **Trigger:** A period changes status.
- **Payload:**
  ```json
  {
    "event_id": "uuid",
    "ledger_id": "uuid",
    "period_id": "uuid",
    "from_status": "Open",
    "to_status": "Closed",
    "effective_at": "2026-10-01T00:00:00+04:00"
  }
  ```
- **FAS behavior:** Update the local period status used by preview and posting checks. If a period
  becomes `Closed` or `PermanentlyClosed`, block new depreciation runs, journals, and subledger closes
  for that period; keep already posted journals unchanged. If a period becomes `Open` after a reopen,
  allow the transactions authorized by the reopen.
- **Duplicate:** Ignore a repeated `event_id`.
- **Out-of-order:** Apply the status with the latest `effective_at` for the period; do not apply an
  older status over a newer one.
- **Unknown event or field:** Ignore the unknown field; an unknown event type has no effect.

#### 7.5.2 evt.acp.invoice.posted (v1.0.0) — Optional

- **Producer:** ACP.
- **Trigger:** A supplier invoice is posted.
- **Payload:** `invoice_id`, `supplier_id`, `gross_amount`, `currency`, `posting_date`, `journal_id`,
  `lines[]` with `line_ref`, `net_amount`, `tax_amount`, `recoverable_tax_amount`,
  `capitalizable_flag`, `asset_class_hint`.
- **FAS behavior:** Create or refresh a capitalization candidate for each capitalizable line. Do not
  create an asset automatically; the accountant confirms the class, dates, and dimensions.
- **Duplicate:** Ignore a repeated `event_id`; a candidate for the same invoice and line is not
  duplicated.
- **Out-of-order:** If EXT-FAS-ACP-01 later reports the invoice as reversed, mark the candidate
  cancelled. An invoice event received before its approval event is accepted; FAS does not require ACP
  approval evidence.
- **Unknown event:** Ignore.

#### 7.5.3 evt.hrs.employee.changed (v1.0.0) — Optional

- **Producer:** HRS.
- **Trigger:** An employee record changes.
- **Payload:** `employee_id`, `legal_entity_id`, `effective_date`, `changed_fields[]`, `status`.
- **FAS behavior:** Refresh the display name, department, and location shown for assets custodied by
  the employee. Do not change the asset's stored employee identifier or dimensions automatically.
- **Duplicate:** Ignore.
- **Out-of-order:** Apply the change with the latest effective date.
- **Unknown event:** Ignore.

#### 7.5.4 evt.hrs.employee.terminated (v1.0.0) — Optional

- **Producer:** HRS.
- **Trigger:** An employee is terminated.
- **Payload:** `employee_id`, `legal_entity_id`, `termination_date`, `reason`.
- **FAS behavior:** Flag every asset custodied by the employee as requiring custodian reassignment,
  block new assignments of that employee, and include the assets in the custodian exception report. Do
  not reassign custody automatically.
- **Duplicate:** Ignore.
- **Out-of-order:** If a later rehire event exists, clear the terminated flag.
- **Unknown event:** Ignore.

### 7.6 General Ledger Posting Contract

#### 7.6.1 Scope

FAS submits balanced journals to GNL through EXT-FAS-GNL-01 for capitalization, CIP cost accumulation,
CIP transfer, cost adjustment, depreciation and its reversal, dimension transfer, class
reclassification, legal-entity transfer, revaluation, impairment and reversal, disposal, revaluation
reserve transfer, and optional deferred tax. FAS does not post supplier invoices, payments, bank
receipts, input tax, payroll, or period-close entries. FAS does not close a GNL period. A management book
never posts. Insurance and warranty tracking, physical count recording, and a held-for-sale
classification without a write-down produce no journal; their accounting effects, where they exist,
arise through the templates in §7.6.4.

#### 7.6.2 Journal entry schema

```json
{
  "journal_request_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "STANDARD",
  "posting_date": "2026-04-18",
  "document_date": "2026-04-18",
  "period_id": "uuid",
  "source_module": "FAS",
  "source_document_type": "ASSET_CAPITALIZATION",
  "source_document_id": "uuid",
  "source_event_id": "uuid",
  "description": "Capitalization of asset FAS-000123",
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_purpose": "ASSET_COST",
      "account_code": "160100",
      "debit": "12600.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "12600.00",
      "exchange_rate": "1.000000000000",
      "dimensions": {
        "asset_id": "uuid",
        "asset_class_id": "uuid",
        "cost_center_id": "CC-100",
        "department_id": "D-10",
        "location_id": "LOC-1",
        "project_id": null
      },
      "memo": "Server equipment"
    },
    {
      "line_no": 2,
      "account_purpose": "ASSET_ACQUISITION_CLEARING",
      "account_code": "210900",
      "debit": "0.00",
      "credit": "12600.00",
      "currency": "USD",
      "transaction_amount": "12600.00",
      "exchange_rate": "1.000000000000",
      "dimensions": {
        "asset_id": "uuid",
        "asset_class_id": "uuid",
        "cost_center_id": "CC-100",
        "department_id": "D-10",
        "location_id": "LOC-1",
        "project_id": null
      },
      "memo": "Server equipment"
    }
  ],
  "reverses_journal_id": null,
  "status": "Submitted"
}
```

`source_document_type` is one of `ASSET_CAPITALIZATION`, `CIP_COST`, `CIP_TRANSFER`,
`ASSET_COST_ADJUSTMENT`, `DEPRECIATION_RUN`, `DEPRECIATION_REVERSAL`, `ASSET_TRANSFER`,
`ASSET_RECLASSIFICATION`, `LEGAL_ENTITY_TRANSFER`, `ASSET_REVALUATION`, `ASSET_IMPAIRMENT`,
`IMPAIRMENT_REVERSAL`, `ASSET_DISPOSAL`, `REVALUATION_RESERVE_TRANSFER`, `DEFERRED_TAX`.

Line rules:

- Exactly one of `debit` or `credit` is greater than zero; the other is `"0.00"`.
- `account_purpose` is mandatory and is mapped to `account_code` by the class configuration or GNL.
- `currency` is the transaction currency; `transaction_amount` and `exchange_rate` are present when it
  differs from the ledger functional currency.
- Dimensions carry the asset, class, cost center, department, location, and project used for
  reporting. GNL enforces the dimension requirements of each account.
- The sum of debit amounts equals the sum of credit amounts in the ledger functional currency, to the
  minor unit.

#### 7.6.3 Account purposes

The canonical purposes and their normal balances are *(shared definition, locally restated)*. The
FAS-local purposes are additions required by FAS business events, not synonyms for a canonical purpose.

| Purpose | Source | Type | Normal balance | Used for |
|---|---|---|---|---|
| `ASSET_COST` | Canonical | Asset | Debit | Gross cost of the asset or class |
| `ACCUMULATED_DEPRECIATION` | Canonical | Contra-asset | Credit | Accumulated depreciation |
| `DEPRECIATION_EXPENSE` | Canonical | Expense | Debit | Periodic depreciation |
| `ASSET_DISPOSAL_GAIN` | Canonical | Income | Credit | Gain on disposal |
| `ASSET_DISPOSAL_LOSS` | Canonical | Expense | Debit | Loss on disposal |
| `IMPAIRMENT_LOSS` | Canonical | Expense | Debit | Impairment loss including held-for-sale write-down |
| `ACCUMULATED_IMPAIRMENT` | Canonical | Contra-asset | Credit | Accumulated impairment |
| `REVALUATION_SURPLUS` | Canonical | Equity (OCI) | Credit | Revaluation surplus |
| `CIP` | Canonical | Asset | Debit | Construction in progress |
| `ASSET_ACQUISITION_CLEARING` | FAS-local | Liability/clearing | Credit | Capital expenditure posted by ACP or CSB awaiting capitalization |
| `CIP_COST_CLEARING` | FAS-local | Liability/clearing | Credit | Materials and labour posted to CIP awaiting accumulation |
| `ASSET_DISPOSAL_PROCEEDS_CLEARING` | FAS-local | Asset/clearing | Debit | Proceeds receivable or received pending settlement |
| `IMPAIRMENT_REVERSAL_INCOME` | FAS-local | Income | Credit | Reversal of a prior impairment |
| `REVALUATION_DEFICIT_PL` | FAS-local | Expense | Debit | Revaluation decrement above available surplus |
| `ASSET_DONATION_INCOME` | FAS-local | Income | Credit | Donated asset at fair value |
| `DEFERRED_TAX_LIABILITY` | FAS-local | Liability | Credit | Deferred tax on revaluation, optional |
| `DEFERRED_TAX_EXPENSE` | FAS-local | Expense | Debit | Deferred tax charge, optional |
| `RETAINED_EARNINGS` | Canonical (General) | Equity | Credit | Reserve transfer destination |
| `INTERCOMPANY_RECEIVABLE` | Canonical (General) | Asset | Debit | Transferor intercompany balance |
| `INTERCOMPANY_PAYABLE` | Canonical (General) | Liability | Credit | Transferee intercompany balance |
| `ROUNDING` | Canonical (General) | Expense/income | Either | Explicit residual line when configured |

The FAS-local purposes are extensions required by FAS's business events; they are not synonyms for a
canonical purpose. The extension is recorded in FAS-OQ-001.

#### 7.6.4 Posting templates

| Template | Business event | Debit purpose | Credit purpose | Amount basis | Dimensions and timing |
|---|---|---|---|---|---|
| T-01 | Capitalization from ACP invoice | `ASSET_COST` | `ASSET_ACQUISITION_CLEARING` | Capitalizable net plus non-recoverable tax; recoverable tax excluded | Asset dimensions; capitalization date |
| T-02 | Manual or direct capitalization | `ASSET_COST` | `ASSET_ACQUISITION_CLEARING` | Sum of capitalized components | Asset dimensions; capitalization date |
| T-03 | Donated asset | `ASSET_COST` | `ASSET_DONATION_INCOME` | Evidenced fair value | Asset dimensions; donation date |
| T-04 | Transfer-in from another legal entity | `ASSET_COST` | `ACCUMULATED_DEPRECIATION`, `INTERCOMPANY_PAYABLE` | Gross cost and accumulated depreciation preserved in the receiving book; net book value as the intercompany payable | Receiving entity; transfer date |
| T-05 | CIP cost accumulation | `CIP` | `CIP_COST_CLEARING` | Capitalized cost added | Project and CIP dimensions; cost date |
| T-06 | CIP transfer to in-service | `ASSET_COST` | `CIP` | Transferred CIP cost | Asset dimensions; in-service date |
| T-07 | Cost adjustment increase | `ASSET_COST` | `ASSET_ACQUISITION_CLEARING` | Approved adjustment | Asset dimensions; effective date |
| T-08 | Cost adjustment decrease | `ASSET_ACQUISITION_CLEARING` | `ASSET_COST` | Approved adjustment | Asset dimensions; effective date |
| T-09 | Depreciation | `DEPRECIATION_EXPENSE` | `ACCUMULATED_DEPRECIATION` | Run total by class and dimension | Cost center and department; period end |
| T-10 | Depreciation reversal | `ACCUMULATED_DEPRECIATION` | `DEPRECIATION_EXPENSE` | Reversed run total | Same dimensions as original; reversal date |
| T-11 | Dimension transfer | `ASSET_COST` (new), `ACCUMULATED_DEPRECIATION` (old) | `ASSET_COST` (old), `ACCUMULATED_DEPRECIATION` (new) | Carrying cost and accumulated depreciation | Old and new dimensions; effective date |
| T-12 | Class reclassification | `ASSET_COST` (new class), `ACCUMULATED_DEPRECIATION` (old class) | `ASSET_COST` (old class), `ACCUMULATED_DEPRECIATION` (new class) | Balances moved without change to carrying amount | Old and new class; effective date |
| T-13 | Legal-entity transfer — transferor | `ACCUMULATED_DEPRECIATION`, `INTERCOMPANY_RECEIVABLE` | `ASSET_COST` | Net book value as intercompany amount | Transferor ledger; transfer date |
| T-14 | Legal-entity transfer — transferee | `ASSET_COST` | `ACCUMULATED_DEPRECIATION`, `INTERCOMPANY_PAYABLE` | Net book value as intercompany amount | Transferee ledger; transfer date |
| T-15 | Revaluation increment — gross-up | `ASSET_COST` | `ACCUMULATED_DEPRECIATION`, `REVALUATION_SURPLUS` | Restated gross cost, restated accumulated depreciation, net increment | Asset dimensions; revaluation date |
| T-16 | Revaluation decrement | `REVALUATION_SURPLUS` up to available balance, `REVALUATION_DEFICIT_PL` for the excess, `ACCUMULATED_DEPRECIATION` when reduced | `ASSET_COST` | Restated gross cost and accumulated depreciation | Asset dimensions; revaluation date |
| T-17 | Impairment loss | `IMPAIRMENT_LOSS` | `ACCUMULATED_IMPAIRMENT` | Carrying amount less recoverable amount | Asset dimensions; test date |
| T-18 | Impairment reversal | `ACCUMULATED_IMPAIRMENT` | `IMPAIRMENT_REVERSAL_INCOME` | Reversal within the ceiling | Asset dimensions; test date |
| T-19 | Disposal | `ACCUMULATED_DEPRECIATION`, `ACCUMULATED_IMPAIRMENT`, `ASSET_DISPOSAL_PROCEEDS_CLEARING`, `ASSET_DISPOSAL_LOSS` | `ASSET_COST`, `ASSET_DISPOSAL_GAIN`, `ASSET_DISPOSAL_PROCEEDS_CLEARING` | Derecognized cost and accumulated amounts; proceeds with costs of disposal credited to the same clearing purpose; gain or loss | Asset dimensions; disposal date |
| T-20 | Revaluation reserve transfer on depreciation | `REVALUATION_SURPLUS` | `RETAINED_EARNINGS` | Configured excess depreciation | Asset class dimensions; period end |
| T-21 | Revaluation reserve transfer on disposal | `REVALUATION_SURPLUS` | `RETAINED_EARNINGS` | Remaining surplus for the derecognized share | Asset dimensions; disposal date |
| T-22 | Deferred tax on revaluation | `DEFERRED_TAX_EXPENSE` | `DEFERRED_TAX_LIABILITY` | Temporary difference on the revaluation increment times the tax rate | Asset class; revaluation date |
| T-23 | Foreign-currency capitalization or disposal | As T-01 or T-19 | As T-01 or T-19 | Functional amount converted at the capitalization or disposal-date rate | Transaction currency and rate retained on each line |

Every template must balance after rounding. Where a template has conditional debit or credit lines,
only the applicable lines are emitted.

#### 7.6.5 Worked posting examples

**E1 — Capitalization from an ACP invoice.** Invoice line net 12,000.00 USD, non-recoverable tax
600.00 USD, recoverable tax 1,800.00 USD.

| Line | Account purpose | Debit | Credit |
|---|---|---|---|
| 1 | `ASSET_COST` | 12,600.00 | 0.00 |
| 2 | `ASSET_ACQUISITION_CLEARING` | 0.00 | 12,600.00 |
| **Total** | | **12,600.00** | **12,600.00** |

**E2 — CIP accumulation and transfer.** Materials 60,000.00 and capitalized labour 20,000.00
accumulated; then 80,000.00 transferred to an in-service asset.

| Step | Account purpose | Debit | Credit |
|---|---|---|---|
| Accumulate | `CIP` | 80,000.00 | 0.00 |
| Accumulate | `CIP_COST_CLEARING` | 0.00 | 80,000.00 |
| Transfer | `ASSET_COST` | 80,000.00 | 0.00 |
| Transfer | `CIP` | 0.00 | 80,000.00 |

Each journal balances at 80,000.00.

**E3 — Depreciation run.** Three assets, total 6,800.00 USD.

| Line | Account purpose | Debit | Credit |
|---|---|---|---|
| 1 | `DEPRECIATION_EXPENSE` | 6,800.00 | 0.00 |
| 2 | `ACCUMULATED_DEPRECIATION` | 0.00 | 6,800.00 |
| **Total** | | **6,800.00** | **6,800.00** |

**E4 — Dimension transfer.** Cost 90,000.00 and accumulated depreciation 27,000.00 from CC-100 to
CC-200.

| Line | Account purpose | Dimension | Debit | Credit |
|---|---|---|---|---|
| 1 | `ASSET_COST` | CC-200 | 90,000.00 | 0.00 |
| 2 | `ASSET_COST` | CC-100 | 0.00 | 90,000.00 |
| 3 | `ACCUMULATED_DEPRECIATION` | CC-100 | 27,000.00 | 0.00 |
| 4 | `ACCUMULATED_DEPRECIATION` | CC-200 | 0.00 | 27,000.00 |
| **Total** | | | **117,000.00** | **117,000.00** |

**E5 — Revaluation increment.** Cost 120,000.00, accumulated depreciation 60,000.00, fair value
90,000.00, gross-up.

| Line | Account purpose | Debit | Credit |
|---|---|---|---|
| 1 | `ASSET_COST` | 60,000.00 | 0.00 |
| 2 | `ACCUMULATED_DEPRECIATION` | 0.00 | 30,000.00 |
| 3 | `REVALUATION_SURPLUS` | 0.00 | 30,000.00 |
| **Total** | | **60,000.00** | **60,000.00** |

**E6 — Impairment and reversal.** Loss 30,000.00; later reversal 20,400.00.

| Step | Account purpose | Debit | Credit |
|---|---|---|---|
| Impairment | `IMPAIRMENT_LOSS` | 30,000.00 | 0.00 |
| Impairment | `ACCUMULATED_IMPAIRMENT` | 0.00 | 30,000.00 |
| Reversal | `ACCUMULATED_IMPAIRMENT` | 20,400.00 | 0.00 |
| Reversal | `IMPAIRMENT_REVERSAL_INCOME` | 0.00 | 20,400.00 |

Each journal balances: 30,000.00 and 20,400.00.

**E7 — Disposal with revaluation reserve.** Cost 180,000.00, accumulated depreciation 117,000.00,
proceeds 70,000.00, gain 7,000.00, reserve 21,000.00.

| Line | Account purpose | Debit | Credit |
|---|---|---|---|
| 1 | `ACCUMULATED_DEPRECIATION` | 117,000.00 | 0.00 |
| 2 | `ASSET_DISPOSAL_PROCEEDS_CLEARING` | 70,000.00 | 0.00 |
| 3 | `ASSET_COST` | 0.00 | 180,000.00 |
| 4 | `ASSET_DISPOSAL_GAIN` | 0.00 | 7,000.00 |
| **Total** | | **187,000.00** | **187,000.00** |

Reserve transfer, separate journal: debit `REVALUATION_SURPLUS` 21,000.00 and credit
`RETAINED_EARNINGS` 21,000.00.

**E8 — Foreign-currency capitalization and disposal.** EUR 25,000.00 at 1.0842 = USD 27,105.00;
later disposal proceeds EUR 30,000.00 at 1.0950 = USD 32,850.00; accumulated depreciation
USD 5,421.00; gain USD 11,166.00.

| Step | Account purpose | Debit | Credit | Transaction amount | Rate |
|---|---|---|---|---|---|
| Capitalization | `ASSET_COST` | 27,105.00 | 0.00 | EUR 25,000.00 | 1.0842 |
| Capitalization | `ASSET_ACQUISITION_CLEARING` | 0.00 | 27,105.00 | EUR 25,000.00 | 1.0842 |
| Disposal | `ACCUMULATED_DEPRECIATION` | 5,421.00 | 0.00 | USD 5,421.00 | 1.0000 |
| Disposal | `ASSET_DISPOSAL_PROCEEDS_CLEARING` | 32,850.00 | 0.00 | EUR 30,000.00 | 1.0950 |
| Disposal | `ASSET_COST` | 0.00 | 27,105.00 | EUR 25,000.00 | 1.0842 |
| Disposal | `ASSET_DISPOSAL_GAIN` | 0.00 | 11,166.00 | USD 11,166.00 | 1.0000 |
| **Disposal total** | | **38,271.00** | **38,271.00** | | |

#### 7.6.6 Period, reversal, rounding, idempotency, and rejection

- **Period:** `posting_date` selects the period. FAS posts only to `Open` periods, or to `SoftClosed`
  periods with adjustment authority and an authorized actor. A `Closed` or `PermanentlyClosed` period
  is never posted. The subledger close follows the ledger's period calendar and status; FAS does not
  close the GNL period.
- **Reversal:** A reversal journal mirrors every line, references `reverses_journal_id`, carries the
  same `source_document_id` with a new `source_event_id`, and uses the configured reversal-date rule:
  same period if still open, otherwise the next open period, or a specified date with authority. A
  posted journal is never edited.
- **Rounding:** Each line is rounded once to the functional currency minor unit. If line rounding
  leaves a residual against the document total, the residual is posted to `ROUNDING` on the short side
  when that purpose is configured; otherwise it is included in the largest line on the short side so
  that the journal balances. FAS never submits an unbalanced journal.
- **Idempotency:** `source_event_id` is unique per ledger. A replay of the same request returns the
  original journal and does not post again. A replay with a different payload under the same key is
  rejected with GNL-E-004 and investigated.
- **Rejection:** A rejected journal leaves the FAS document in its pre-posting state, stores the GNL
  error and the rejected payload, and allows correction and retry with a new `source_event_id`. No
  partial posting and no local marking as posted occurs.
- **Control accounts:** FAS does not post `AP_TRADE`, input tax, bank, or payroll accounts. The ACP
  clearing account used by T-01 is an FAS-reconciled acquisition clearing purpose, reconciled against
  ACP-posted capital expenditure.
- **Management book:** No journal is submitted.

#### 7.6.7 Foreign exchange

- Asset cost is a non-monetary amount. It is translated at the rate on the capitalization date and is
  not retranslated subsequently.
- Each cost component may be translated at its own evidence date when the component is invoiced
  separately; the rate and date are stored on the component.
- Disposal proceeds are translated at the rate on the disposal date. Any later difference between the
  proceeds receivable and its settlement is a realized exchange difference owned by the module that
  owns the receivable, not by FAS.
- FAS does not post unrealized revaluation of asset cost. Translation of financial statements and
  revaluation of monetary items are outside FAS.
- The journal retains both transaction-currency and functional-currency amounts, the rate, and the
  rate date.

### 7.7 Standalone and Degraded Modes

FAS is usable as a standalone asset register and depreciation engine with the GNL journal stub, manual
capitalization, a single functional currency, and ACP and HRS disabled. The following modes are defined
and testable from this specification alone.

#### 7.7.1 M0 — Standalone acceptance kit

- **Peers present:** none; GNL stub only.
- **What works:** Class and policy setup, asset master, manual capitalization, componentization,
  all depreciation methods and conventions, depreciation preview/post/reverse/rerun, transfers,
  revaluations, impairments, disposals, physical counts, insurance and warranty tracking, roll-forward,
  and register reconciliation against the stub ledger.
- **What is lost:** Real ledger posting, ACP invoice references, exchange rates, and HRS custodian
  validation.
- **Actor communication:** The module reports "posted to the local journal stub" and marks the ledger
  as a stub in reconciliation evidence.
- **Retained for later completion:** Every journal request, its payload, and its stub acceptance are
  retained so that a later GNL connection can replay them with their original `source_event_id`.
  Acquisition and CIP clearing balances accumulate in the stub because payment and cost-source
  postings are outside FAS; the register and schedules are complete and reconcile to the stub.
- **Production allowed:** No. This mode is for development and acceptance only.

#### 7.7.2 M1 — MCR absent (single currency)

| Aspect | Definition |
|---|---|
| Capability lost | Foreign-currency acquisition, disposal proceeds, and rate evidence. |
| Still works | All asset accounting in the ledger functional currency; manual rate entry if CFG-019 allows. |
| Actor informed | "Multi-currency is not available. Only assets in the ledger functional currency can be capitalized; foreign-currency acquisitions are blocked." |
| Retained | The asset and cost components remain in `Draft` or `Planned` with the foreign amount and currency; no capitalization journal is posted. |
| Production allowed | Yes, for legal entities that operate only in their functional currency. A foreign-currency acquisition is a hard block, not an approximation. |

#### 7.7.3 M2 — ACP absent (manual capitalization)

| Aspect | Definition |
|---|---|
| Capability lost | Automatic capitalization candidates from posted supplier invoices and invoice-line retrieval. |
| Still works | Manual capitalization with free-text invoice reference, supplier reference, evidence, cost components, threshold decision, and approval. |
| Actor informed | "Accounts Payable is not available. Enter the invoice reference and capitalizable amount manually." |
| Retained | The manual source reference, evidence reference, and amount are stored on the cost component for later matching if ACP is enabled; the acquisition clearing balance is cleared by the payment posting outside FAS. |
| Production allowed | Yes. The capitalization is valid; ACP invoice matching remains an ACP responsibility. |

#### 7.7.4 M3 — HRS absent (external custodian)

| Aspect | Definition |
|---|---|
| Capability lost | Custodian identity validation and termination-driven reassignment alerts. |
| Still works | Custodian recorded as free text or external identifier; transfers and counts proceed. |
| Actor informed | "Human Resources is not available. The custodian is recorded as an external reference and is not validated." |
| Retained | The free-text reference and assignment date are stored; when HRS is enabled, the reference can be mapped to an employee identifier without changing history. |
| Production allowed | Yes. |

#### 7.7.4A M3A — DEP absent (built-in methods only)

| Aspect | Definition |
|---|---|
| Capability lost | Custom, formula-based, component/group, and jurisdiction-specific method definitions and their calculation service. |
| Still works | FAS's built-in straight-line, declining, double-declining, sum-of-years, and units-of-production methods and conventions; manual method parameters; all runs, postings, transfers, disposals, and reconciliation. |
| Actor informed | "Flexible Depreciation is not available. Only FAS built-in methods can be used; formula and jurisdiction-specific methods are blocked." |
| Retained | The requested custom method identifier, asset/class, inputs, and blocked reason are stored on the run so the calculation can be completed when DEP is enabled. |
| Production allowed | Yes, for assets using built-in methods; a custom/formula method is a hard block. |

#### 7.7.5 M4 — ACP, HRS, and MCR all absent

| Aspect | Definition |
|---|---|
| Capability lost | Invoice candidate feed, custodian validation, foreign-currency conversion. |
| Still works | Full asset register, manual capitalization, single-currency depreciation, transfers, revaluations, impairments, disposals, counts, and reporting. |
| Actor informed | A single business notice: "Operating in standalone asset mode: manual acquisitions, single currency, external custodians." |
| Retained | Every document that would use a peer records the peer as absent and stores the data needed to complete the interaction later. |
| Production allowed | Yes, for a single-currency entity that capitalizes manually and does not require HRS custodian validation. |

#### 7.7.6 M5 — GNL absent (journal stub only)

| Aspect | Definition |
|---|---|
| Capability lost | Real ledger posting, period status, account validation, and GNL reconciliation. |
| Still works | The register, schedules, and all calculations; journals are accepted by the local stub and stored. |
| Actor informed | "The general ledger is unavailable. Journals are queued in the journal stub and no ledger balance is available." |
| Retained | The complete journal request, payload, stub response, and `source_event_id` are retained for replay. |
| Production allowed | No. GNL is Required; without it, the module runs in acceptance mode only. |

#### 7.7.7 Mode summary

| Mode | GNL | MCR | ACP | HRS | Production allowed |
|---|---|---|---|---|---|
| M0 Standalone acceptance | Stub | Absent | Absent | Absent | No |
| M1 Single currency | Live | Absent | Live or absent | Live or absent | Yes |
| M2 Manual capitalization | Live | Live or absent | Absent | Live or absent | Yes |
| M3 External custodian | Live | Live or absent | Live or absent | Absent | Yes |
| M4 Full standalone | Live | Absent | Absent | Absent | Yes, single-currency entity |
| M5 Journal stub | Absent | Any | Any | Any | No |

### 7.8 Contract Test Scenarios

Every Required interface and every optional interface that affects acceptance has at least three
scenarios. Scenarios are executable against the stubs in §7.7 without another module.

| ID | Contract | Given / When / Then |
|---|---|---|
| TS-01 | EXT-FAS-GNL-01 | Balanced capitalization journal in an open period → accepted once; total debits = total credits = 12,600.00. |
| TS-02 | EXT-FAS-GNL-01 | Same `source_event_id` replayed → same `journal_id`, no second journal. |
| TS-03 | EXT-FAS-GNL-01 | Closed period → GNL-E-009; asset remains `Planned`; no schedule activated. |
| TS-04 | EXT-FAS-GNL-01 | Unbalanced journal → GNL-E-001; no partial posting; FAS document remains unposted. |
| TS-05 | EXT-FAS-GNL-01 | Invalid account purpose → GNL-E-005; FAS reports the failing purpose and does not mark posted. |
| TS-06 | EXT-FAS-GNL-02 | Open period with valid purposes → confirmed; preview proceeds. |
| TS-07 | EXT-FAS-GNL-02 | Closed period → GNL-E-009; depreciation posting blocked. |
| TS-08 | EXT-FAS-GNL-02 | Unknown purpose → GNL-E-005; capitalization blocked with the purpose identified. |
| TS-09 | EXT-FAS-ACP-01 | Posted capitalizable line net 12,000.00 and non-recoverable tax 600.00 → capitalized at 12,600.00. |
| TS-10 | EXT-FAS-ACP-01 | Reversed invoice → EXT-FAS-ACP-004; candidate cancelled and capitalization blocked. |
| TS-11 | EXT-FAS-ACP-01 | ACP absent → manual capitalization with free-text reference succeeds; no candidate is created. |
| TS-12 | EXT-FAS-MCR-01 | EUR 25,000.00 at 1.0842 → USD 27,105.00; rate and date stored. |
| TS-13 | EXT-FAS-MCR-01 | Rate missing → EXT-FAS-MCR-001; capitalization blocked and candidate retained. |
| TS-14 | EXT-FAS-MCR-01 | MCR absent, functional-currency asset → capitalization succeeds with rate 1.0000. |
| TS-15 | EXT-FAS-HRS-01 | Active employee in the legal entity → custodian assignment accepted. |
| TS-16 | EXT-FAS-HRS-01 | Terminated employee → EXT-FAS-HRS-002; new assignment blocked. |
| TS-17 | EXT-FAS-HRS-01 | HRS absent → free-text custodian accepted and marked external. |
| TS-18 | Events | Duplicate `evt.acp.invoice.posted` → one candidate only for the invoice line. |
| TS-19 | Events | `evt.gnl.period.status_changed` to `Closed` → subsequent runs for the period blocked with FAS-E-010. |
| TS-20 | Events | Duplicate `evt.fas.depreciation.posted` consumed by a stub consumer → one effect only. |
| TS-21 | End-to-end | Three assets depreciate 6,800.00; run total, journal total, and schedule movement all equal 6,800.00. |
| TS-22 | End-to-end | Disposal of cost 180,000.00, accumulated depreciation 117,000.00, proceeds 70,000.00 → gain 7,000.00 and balanced journal of 187,000.00. |
| TS-23 | End-to-end | Revaluation 60,000.00 to 90,000.00 → gross cost 180,000.00, accumulated depreciation 90,000.00, surplus 30,000.00; journal balances at 60,000.00. |
| TS-24 | End-to-end | Physical count with a missing asset of carrying amount 5,000.00 → approved disposal write-off; count closes and roll-forward reflects the disposal. |
| TS-25 | End-to-end | Period roll-forward: opening 815,000.00, additions 300,000.00, CIP 80,000.00, net revaluation 36,000.00, depreciation 185,000.00, impairment 25,000.00, reversal 8,000.00, disposals 25,000.00 → closing 1,004,000.00 and GNL difference 0.00. |
| TS-26 | EXT-ACP-FAS-01 | Valid capitalization request for 12,000.00 → `ACCEPTED` with one candidate; no asset until capitalization; later event carries the asset identifier. |
| TS-27 | EXT-ACP-FAS-01 | Request with an inactive class → `REJECTED` with FAS-E-002; no candidate or asset is created. |
| TS-28 | EXT-ACP-FAS-01 | Replay of the same `capitalization_request_id` → same candidate identifier; no second asset. |

---

## 8. Reports and Inquiries

Each report states the business question, grain, parameters, columns, totals, drill-down target,
typical recipients, and reconciliation purpose. Layout is not specified.

### 8.1 FAS-RPT-001 — Asset register

- **Business question:** Which assets does the organization hold, and what is each one's cost,
  accumulated depreciation, accumulated impairment, and carrying amount?
- **Grain:** One row per asset per book.
- **Parameters:** Legal entity, ledger, book type, asset class, status, location, custodian, in-service
  date range, as-of date.
- **Columns:** Asset number, description, class, status, location, department, cost center, custodian,
  in-service date, cost, accumulated depreciation, accumulated impairment, carrying amount, currency,
  last depreciation period.
- **Totals:** Cost, accumulated depreciation, accumulated impairment, and carrying amount by class and
  in total.
- **Drill-down:** Asset, then asset book, cost components, schedule, and journals.
- **Recipients:** Fixed Asset Accountant, Controller, Auditor.
- **Reconciliation purpose:** The cost, accumulated depreciation, and accumulated impairment totals
  must equal the corresponding GNL account balances at the as-of date.

### 8.2 FAS-RPT-002 — Cost and accumulated depreciation roll-forward

- **Business question:** What movements produced the change in cost, accumulated depreciation, and
  accumulated impairment for the period?
- **Grain:** One row per ledger, period, and asset class, with a ledger total.
- **Parameters:** Ledger, period, class, book type.
- **Columns:** Opening cost; additions; CIP transfers; revaluation increment; disposals; closing cost;
  opening accumulated depreciation; depreciation charge; revaluation accumulated depreciation;
  disposals; closing accumulated depreciation; opening accumulated impairment; impairment charge;
  reversal; disposals; closing accumulated impairment; closing carrying amount; tied-to-GNL indicator.
- **Totals:** Every column totals to the ledger roll-forward; closing carrying amount equals closing
  cost less closing accumulated depreciation less closing accumulated impairment.
- **Drill-down:** Movement type to the underlying assets and journals.
- **Recipients:** Controller, Auditor, GNL accountant.
- **Reconciliation purpose:** The roll-forward is the primary evidence that the register moved
  consistently and reconciles to the ledger.

### 8.3 FAS-RPT-003 — Depreciation forecast

- **Business question:** What depreciation will be charged in future periods by class and ledger?
- **Grain:** One row per asset book per future period.
- **Parameters:** Ledger, book type, class, forecast horizon in months, scenario for planned additions
  and disposals.
- **Columns:** Period, asset, class, planned depreciation, accumulated depreciation after, carrying
  amount after, planned disposal indicator.
- **Totals:** Planned depreciation by period and class, and for the horizon.
- **Drill-down:** Asset schedule and policy snapshot.
- **Recipients:** Financial planning, Controller, Tax Accountant.
- **Reconciliation purpose:** The first forecast period must equal the next open period's expected
  depreciation; the forecast is not a posting.

### 8.4 FAS-RPT-004 — Depreciation run register and exceptions

- **Business question:** Which depreciation runs were calculated or posted, and which assets were
  excluded or flagged?
- **Grain:** One row per run, with a detail section per exception.
- **Parameters:** Ledger, book type, period, run status, date range.
- **Columns:** Run number, ledger, book type, period, status, calculated total, posted total, asset
  count, exception count, journal, approver, posted at, reversal journal.
- **Totals:** Calculated and posted totals by ledger and period.
- **Drill-down:** Run lines, asset, journal, exception reason.
- **Recipients:** Fixed Asset Accountant, Fixed Asset Manager, Auditor.
- **Reconciliation purpose:** Posted run total must equal the depreciation journal and the roll-forward
  depreciation charge.

### 8.5 FAS-RPT-005 — Additions and disposals

- **Business question:** Which assets were added or derecognized in the period, and what were the
  financial effects?
- **Grain:** One row per capitalization or disposal document.
- **Parameters:** Legal entity, ledger, date range, class, source type, disposal type.
- **Columns:** Document type, document number, asset, class, date, cost or carrying amount, proceeds,
  costs of disposal, gain or loss, journal, approval reference.
- **Totals:** Additions by class; disposals by type; net gain or loss.
- **Drill-down:** Asset, capitalization, disposal, journal.
- **Recipients:** Controller, Auditor, Tax Accountant.
- **Reconciliation purpose:** Additions and disposals must equal the corresponding roll-forward lines
  and the related GNL movements.

### 8.6 FAS-RPT-006 — Transfers and reclassifications

- **Business question:** Which assets changed location, cost center, department, class, or legal entity,
  and were the changes posted?
- **Grain:** One row per transfer or reclassification.
- **Parameters:** Legal entity, date range, transfer type, from and to class or dimension.
- **Columns:** Transfer number, asset, type, effective date, from values, to values, reason, status,
  journal, approver.
- **Totals:** Count and carrying amount transferred by type and target dimension.
- **Drill-down:** Transfer, asset, journal.
- **Recipients:** Fixed Asset Manager, department controllers, Auditor.
- **Reconciliation purpose:** Dimension transfers must leave total cost and accumulated depreciation
  unchanged; class reclassifications must not change carrying amount.

### 8.7 FAS-RPT-007 — Revaluation register

- **Business question:** Which assets were revalued, by how much, and how was the change treated?
- **Grain:** One row per revaluation.
- **Parameters:** Legal entity, ledger, date range, class, appraiser.
- **Columns:** Revaluation number, asset, class, effective date, method, carrying before, fair value,
  gross cost before and after, accumulated depreciation before and after, increment or decrement,
  surplus change, profit or loss change, journal.
- **Totals:** Increment, decrement, surplus change, and profit or loss effect by class.
- **Drill-down:** Revaluation, asset book, journal.
- **Recipients:** Controller, Auditor, valuer.
- **Reconciliation purpose:** Surplus changes must equal the movement in the revaluation surplus
  account, and the profit or loss effect must equal the related expense or income.

### 8.8 FAS-RPT-008 — Impairment register

- **Business question:** Which assets were impaired or had an impairment reversed, and within which
  limits?
- **Grain:** One row per impairment or reversal.
- **Parameters:** Legal entity, ledger, date range, class, cash-generating unit.
- **Columns:** Impairment number, asset, test date, indicator, recoverable amount, carrying before,
  impairment loss, reversal amount, reversal ceiling, accumulated impairment after, journal.
- **Totals:** Impairment loss and reversal by class and unit.
- **Drill-down:** Impairment, asset, journal.
- **Recipients:** Controller, Auditor.
- **Reconciliation purpose:** Impairment and reversal totals must equal the movement in
  `IMPAIRMENT_LOSS`, `ACCUMULATED_IMPAIRMENT`, and `IMPAIRMENT_REVERSAL_INCOME`.

### 8.9 FAS-RPT-009 — Net book value by class and location

- **Business question:** Where is carrying amount concentrated by class and physical location?
- **Grain:** One row per class and location.
- **Parameters:** Legal entity, ledger, as-of date, class, location, department.
- **Columns:** Class, location, asset count, cost, accumulated depreciation, accumulated impairment,
  carrying amount, percentage of total carrying amount.
- **Totals:** Cost, accumulated depreciation, accumulated impairment, and carrying amount.
- **Drill-down:** Asset register filtered to the class and location.
- **Recipients:** Controller, asset managers, insurance officer.
- **Reconciliation purpose:** Totals must equal the asset register and the GNL net balance.

### 8.10 FAS-RPT-010 — Book-versus-tax reconciliation

- **Business question:** What is the difference between accounting carrying amount and tax basis, and
  what deferred-tax input does it produce?
- **Grain:** One row per asset per tax book, with class and ledger totals.
- **Parameters:** Legal entity, tax year, class, tax jurisdiction.
- **Columns:** Asset, class, accounting carrying amount, tax basis, temporary difference, difference
  type, tax rate, deferred-tax asset input, deferred-tax liability input, movement in the period.
- **Totals:** Temporary difference and deferred-tax inputs by class and in total.
- **Drill-down:** Asset book, tax schedule, statutory rule.
- **Recipients:** Tax Accountant, Controller, Auditor.
- **Reconciliation purpose:** Accounting totals tie to the accounting register; tax totals tie to the
  tax ledger or tax schedule.

### 8.11 FAS-RPT-011 — Physical count variance

- **Business question:** Which assets were not found where expected, and what adjustment was made?
- **Grain:** One row per count line with a variance.
- **Parameters:** Count, legal entity, location, class, result type.
- **Columns:** Count number, count date, asset or tag, expected location, found location, result,
  custodian, condition note, adjustment reference, adjustment status, approver.
- **Totals:** Count of found, missing, mislocated, unregistered, and damaged; carrying amount of missing
  assets.
- **Drill-down:** Count line, asset, adjustment document.
- **Recipients:** Fixed Asset Manager, Auditor, Custodian.
- **Reconciliation purpose:** Every missing or mislocated line must have an approved adjustment before
  the count closes.

### 8.12 FAS-RPT-012 — Tag register and missing tags

- **Business question:** Which physical tags are issued, lost, replaced, or not linked to an asset?
- **Grain:** One row per tag.
- **Parameters:** Legal entity, tag status, issue date range, location, custodian.
- **Columns:** Tag code, asset number, status, issued date, issued to, replacement of, void reason,
  last count result.
- **Totals:** Count by tag status.
- **Drill-down:** Tag, asset, count line.
- **Recipients:** Fixed Asset Accountant, Physical Verification Officer.
- **Reconciliation purpose:** Every active asset that requires a tag has exactly one `Issued` tag.

### 8.13 FAS-RPT-013 — Insurance and warranty expiry

- **Business question:** Which assets are losing insurance or warranty cover, and what is exposed?
- **Grain:** One row per policy or warranty.
- **Parameters:** Legal entity, expiry window in days, coverage type, insurer or provider, class.
- **Columns:** Policy or warranty number, provider, coverage type, coverage amount, start date, end date,
  days remaining, covered assets, carrying amount covered, claim references.
- **Totals:** Coverage amount and carrying amount by expiry bucket.
- **Drill-down:** Policy or warranty, covered assets.
- **Recipients:** Insurance Officer, Controller, Asset Manager.
- **Reconciliation purpose:** Business check that insured carrying amount does not exceed coverage
  without a documented risk acceptance; no accounting reconciliation.

### 8.14 FAS-RPT-014 — Register-to-GNL reconciliation

- **Business question:** Does the asset register agree with the general ledger, and if not, where is the
  difference?
- **Grain:** One row per ledger, account purpose, and asset class.
- **Parameters:** Ledger, period, class, account purpose, tolerance.
- **Columns:** Register balance, GNL balance, difference, break classification, candidate documents,
  owner, status.
- **Totals:** Difference by purpose and in total; expected zero.
- **Drill-down:** Break to unposted journals, duplicate journals, manual GNL entries, or asset
  transactions.
- **Recipients:** Fixed Asset Accountant, Controller, GNL accountant, Auditor.
- **Reconciliation purpose:** This is the period-close control that certifies the subledger.

### 8.15 FAS-RPT-015 — CIP and component status

- **Business question:** What is under construction, what has been transferred, and how do component
  structures reconcile?
- **Grain:** One row per CIP record or component relationship.
- **Parameters:** Legal entity, class, project, status, target in-service date.
- **Columns:** CIP or parent asset, description, class, project, budget, accumulated cost, percentage
  spent, target in-service date, status, transferred asset, component cost, component life, component
  percentage of parent.
- **Totals:** Accumulated CIP cost, budget variance, component cost against parent cost.
- **Drill-down:** CIP record, cost components, asset, component schedule.
- **Recipients:** Project Manager, Fixed Asset Accountant, Controller.
- **Reconciliation purpose:** CIP cost must equal its accumulated cost components; component costs must
  equal the parent cost.

### 8.16 FAS-RPT-016 — Disposal gain and loss

- **Business question:** What gain or loss arose on each disposal, and how was the revaluation reserve
  treated?
- **Grain:** One row per disposal.
- **Parameters:** Legal entity, date range, disposal type, class, book type.
- **Columns:** Disposal number, asset, type, date, percentage derecognized, cost derecognized,
  accumulated depreciation derecognized, accumulated impairment derecognized, carrying amount,
  proceeds, costs of disposal, accounting gain or loss, tax basis derecognized, tax gain or loss,
  reserve transferred, journal.
- **Totals:** Proceeds, carrying amount, accounting gain or loss, tax gain or loss, and reserve
  transferred by type and class.
- **Drill-down:** Disposal, asset, journals.
- **Reconciliation purpose:** Gain or loss must equal the movement in the disposal gain and loss
  accounts; reserve transferred must equal the movement in retained earnings from that reserve.

### 8.17 FAS-RPT-017 — Asset audit history

- **Business question:** Who changed or posted what on an asset, when, and on what authority?
- **Grain:** One row per audit event.
- **Parameters:** Asset, legal entity, object type, date range, actor, action.
- **Columns:** Timestamp, actor and role, action, object, before summary, after summary, reason,
  approval reference, journal, source event.
- **Totals:** Count of events by action and actor; no monetary total.
- **Drill-down:** The affected asset, document, or journal.
- **Recipients:** Auditor, Controller, Fixed Asset Manager.
- **Reconciliation purpose:** Provides the evidence trail for approvals, policy snapshots, and posted
  movements; it does not reconcile balances.

---

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Must not be held by the same actor | Rationale |
|---|---|---|
| Create or edit an asset vs approve its capitalization | Asset creator and capitalization approver | Prevents unauthorized capitalization. |
| Custody of an asset vs approve its disposal | Custodian and disposal approver | Prevents disposal of an asset by the person holding it. |
| Calculate a depreciation run vs approve the run | Preparer and approver where approval is configured | Prevents unapproved expense recognition. |
| Request a revaluation or impairment vs approve it | Preparer and Controller | Prevents carrying-amount manipulation. |
| Maintain asset master data or policy vs approve the change | Master-data maintainer and Fixed Asset Manager | Prevents silent policy or life changes. |
| Perform a physical count vs approve the adjustment | Count team and Fixed Asset Manager | Prevents covering a shortage. |
| Post asset journals vs certify the GNL reconciliation | Poster and reconciler | Ensures independent reconciliation. |
| Record a disposal vs approve it above threshold | Preparer and Controller | Prevents unauthorized derecognition. |
| Issue or replace an asset tag vs approve the related asset master change | Tag issuer and asset master approver | Prevents tag reassignment from concealing a missing asset. |

Where an actor holds conflicting capabilities, the module blocks the second action and records the
attempt. Delegation is permitted only where the approval policy allows it and the delegate is named in
the approval evidence.

### 9.2 Approval Matrix

| Object | Threshold | Required approver | Dual control | Evidence |
|---|---|---|---|---|
| Capitalization | Below 50,000.00 functional currency | Fixed Asset Manager | No | Approval reference on the asset |
| Capitalization | 50,000.00 and above | Controller | No | Approval reference, amount, policy |
| Capitalization | 500,000.00 and above | Controller and Fixed Asset Manager | Yes | Two decisions with distinct actors |
| Disposal | Any amount | Fixed Asset Manager | No | Approval reference |
| Disposal | 100,000.00 carrying amount or above | Controller | No | Approval reference, carrying evidence |
| Disposal | Custodian is the requester | Additional approver required | Yes | Custodian excluded from sole approval |
| Revaluation | Any amount | Controller | No | Valuation evidence, approver |
| Revaluation | 1,000,000.00 increment or above | Controller and Fixed Asset Manager | Yes | Two decisions, valuation evidence |
| Impairment | Any amount | Controller | No | Recoverable-amount evidence |
| Life, salvage, or method change | Any amount | Fixed Asset Manager | No | Before and after policy snapshot |
| Count adjustment | Any amount | Fixed Asset Manager plus custodian sign-off | Yes | Count evidence and sign-off |
| Policy or threshold change | Any | Controller | No | Effective date and before/after values |

Approval thresholds are configuration (CFG-006, CFG-018). A delegated approver must be recorded by
role and delegation reference.

### 9.3 Audit Trail

Immutable business facts:

- The asset policy snapshot at capitalization and every later approved change.
- Every capitalization, cost adjustment, transfer, split, merge, revaluation, impairment, reversal,
  disposal, count result, and count adjustment, with actor, role, timestamp, reason, and approval
  reference.
- The exact journal request, the ledger response, the journal identifier, and the `source_event_id`.
- The applied approval policy and each decision.
- The applied statutory parameter set for each tax year.
- The physical count lines, counting actor, custodian sign-off, and adjustment evidence.

Audit evidence is visible to the Auditor, Controller, Fixed Asset Manager, and Tax Accountant according
to their business role. Records are not deleted; a cancelled or reversed document remains with its
status and links. Corrections create a new document or a reversal, never an overwrite.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Register cost vs `ASSET_COST` and `CIP` balances | Every period close and on demand | Zero, except documented rounding on the `ROUNDING` purpose | Identify unposted or duplicate journals; correct and re-reconcile |
| Register accumulated depreciation vs `ACCUMULATED_DEPRECIATION` | Every period close | Zero | Check run totals, reversals, and disposals; correct |
| Register accumulated impairment vs `ACCUMULATED_IMPAIRMENT` | Every period close | Zero | Check impairment and reversal postings |
| Revaluation surplus vs `REVALUATION_SURPLUS` | Every period close and at each revaluation | Zero | Check reserve transfers and derecognitions |
| Acquisition clearing vs ACP-posted capital expenditure | Every period close | Zero | Investigate unmatched capitalization and ACP lines |
| Depreciation run total vs journal and roll-forward | Every run | Zero | Recalculate, reverse, rerun |
| Tax basis vs tax schedule | Every tax year | Zero | Correct the statutory parameter or schedule with evidence |
| Count variance vs adjustments | Every count | Zero unexplained | Block closure until approved |

Period controls:

1. FAS posts only to `Open` periods, or `SoftClosed` periods with adjustment authority.
2. The FAS subledger closes only after all asset events are posted, depreciation is posted, and the
   register reconciles to the ledger.
3. Closing creates an immutable `AssetRegisterSnapshot` and locks the period for FAS postings.
4. Reopening requires a Controller authorization, a reason, and a new audit record; the snapshot is
   retained and a new snapshot is created after the reopened period closes again.
5. Prior-period depreciation is posted only with adjustment authority and is marked `PRIOR_PERIOD`.
6. The ledger period close remains a GNL responsibility; FAS cannot close, reopen, or bypass it.

### 9.5 Compliance and Retention

- The module supports the IAS 16 cost and revaluation models, IAS 36 impairment and reversal, and IFRS
  5 held-for-sale classification as configured accounting policies. Applying a policy is an entity
  election; the module does not mandate one model for all classes.
- Jurisdiction-specific tax depreciation, bonus allowances, annual limits, and pooling rules are
  configuration with jurisdiction and effective dates. They are not universal requirements.
- Statutory retention periods are configured per jurisdiction. The default project policy is ten
  years after the later of disposal or the end of the fiscal year, subject to a longer local
  requirement.
- Legal hold suspends deletion for the affected assets and documents, regardless of retention expiry.
- Records retained include the asset and its books, cost components, schedules and versions, runs,
  transfers, revaluations, impairments, disposals, count evidence, approvals, journals, events, and
  reconciliation snapshots.
- An auditor can read the complete history without the ability to change it.
- Deferred-tax calculation policy and tax return filing are outside FAS; FAS supplies tax-basis and
  temporary-difference inputs only.

---

## 10. Configuration Parameters

Configuration is business policy, not a settings screen. Scope is legal entity unless stated. A change
is effective from its effective date and never restates posted depreciation.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| FAS-CFG-001 | Capitalization threshold | money | 5,000.00 USD | 0.00–10,000,000.00 | Legal entity, overridable by class | Items below the threshold are expensed unless an approved override exists | From effective date |
| FAS-CFG-002 | Threshold basis | enum | `INDIVIDUAL` | `INDIVIDUAL`, `GROUP` | Legal entity | Whether similar items are evaluated one by one or aggregated | From effective date |
| FAS-CFG-003 | Default depreciation method | enum | `STRAIGHT_LINE` | All six methods | Class policy | Method used when a policy does not specify one | New policies |
| FAS-CFG-004 | Default depreciation convention | enum | `FULL_MONTH` | Five conventions | Class policy | First and last period depreciation | New policies |
| FAS-CFG-005 | Default salvage percentage | decimal(7,4) | 0.0000 | 0.0000–99.9999 | Class policy | Salvage value used when an asset does not specify one | New assets |
| FAS-CFG-006 | Capitalization approval threshold | money | 50,000.00 USD | 0.00–100,000,000.00 | Legal entity | Capitalizations at or above require Controller approval | From effective date |
| FAS-CFG-007 | Depreciation run approval required | bool | false | true, false | Legal entity | Whether a calculated run must be approved before posting | From effective date |
| FAS-CFG-008 | Life and method change treatment | enum | `PROSPECTIVE` | `PROSPECTIVE`, `CATCH_UP` | Legal entity | Whether a change restates the current period or only future periods | New changes |
| FAS-CFG-009 | Disposal proration convention | enum | `INHERIT` | `INHERIT`, `FULL_MONTH`, `MID_MONTH`, `NEXT_MONTH`, `ACTUAL_DAYS` | Legal entity | Depreciation in the disposal period | From effective date |
| FAS-CFG-010 | Revaluation method | enum | `GROSS_UP` | `GROSS_UP`, `NET_WRITE_OFF` | Class policy | How accumulated depreciation is restated on revaluation | New revaluations |
| FAS-CFG-011 | Revaluation frequency | int months | 12 | 1–120 | Class policy | Maximum interval before a revaluation is due | From effective date |
| FAS-CFG-012 | Revaluation reserve transfer policy | enum | `NONE` | `NONE`, `EXCESS_DEPRECIATION` | Legal entity | Whether excess depreciation is transferred from surplus to retained earnings monthly | From effective date |
| FAS-CFG-013 | Impairment reversal allowed | bool | true | true, false | Legal entity | Whether a prior impairment may be reversed | From effective date |
| FAS-CFG-014 | Held-for-sale enabled | bool | false | true, false | Legal entity | Whether IFRS 5 classification and depreciation suspension are available | From effective date |
| FAS-CFG-015 | Tax book enabled | bool | false | true, false | Legal entity | Whether a tax book and statutory schedules are maintained | From effective date |
| FAS-CFG-016 | Default bonus depreciation percentage | decimal(7,4) | 0.0000 | 0.0000–100.0000 | Tax jurisdiction and year | Bonus allowance applied when the statutory rule specifies it | Tax year |
| FAS-CFG-017 | Deferred tax enabled | bool | false | true, false | Legal entity | Whether deferred-tax input records and optional journals are produced | From effective date |
| FAS-CFG-018 | Disposal approval threshold | money | 100,000.00 USD | 0.00–100,000,000.00 | Legal entity | Disposals at or above require Controller approval | From effective date |
| FAS-CFG-019 | Manual rate fallback allowed | bool | false | true, false | Legal entity | Whether an approved manual rate may be used when MCR is unavailable | From effective date |
| FAS-CFG-020 | Asset numbering pattern | string(40) | `FAS-{YYYY}-{000000}` | Pattern with year and sequence tokens | Legal entity and class | Asset number format; numbers are never reused | New assets |

---

## 11. Edge Cases and Error Handling

### 11.1 Dates and Periods

1. **In-service date in a future period.** The asset may be registered and approved but not
   capitalized into a period before its in-service date. Capitalization is scheduled; no depreciation
   is calculated until the period containing the in-service date. Error FAS-E-007 if the capitalization
   date precedes the in-service date.
2. **Acquisition and disposal in the same month.** The asset receives one convention factor for the
   month, not an acquisition factor plus a disposal factor. If the factor is zero under the configured
   convention, no depreciation is posted.
3. **Disposal date before the last depreciation period.** The module requires the depreciation through
   the disposal period to be posted or schedules it in the same disposal transaction; it does not
   silently skip the charge.
4. **Period closed between preview and post.** The post is rejected by the ledger with GNL-E-009; the
   run stays `Approved` and can be re-posted after a reopen. No schedule line is marked posted.
5. **Leap day and actual-days convention.** Actual days are counted inclusively of the in-service date
   and exclusively of the end date. A 366-day year is handled exactly; no rounding to 365.

### 11.2 Amounts and Currency

6. **Zero-cost asset.** A donated asset with no evidenced fair value is rejected with FAS-E-006; a
   nominal-cost asset requires an approved fair value and a note.
7. **Negative cost adjustment.** A credit adjustment is allowed only up to the remaining carrying
   amount; it cannot create a negative carrying amount or reduce cost below accumulated depreciation
   plus accumulated impairment without an impairment or revaluation. Error FAS-E-006.
8. **Foreign-currency component with no rate.** Capitalization is blocked with FAS-E-026; the asset stays
   `Planned` and the component retains its transaction amount and currency.
9. **Rounding residual on a journal.** The residual is posted to `ROUNDING` on the short side when
   configured, otherwise to the largest line on the short side; the journal never goes unbalanced.
   Error FAS-E-025 if the ledger rejects it anyway.
10. **Currency of a partial disposal.** Proceeds may be in a different currency from the asset; the
    functional proceeds are translated at the disposal-date rate and the carrying amount remains in the
    book currency.

### 11.3 Depreciation

11. **Salvage value equal to or above cost.** Depreciation is zero; the asset remains active at
    carrying amount equal to salvage until disposal or a policy change. Error FAS-E-008 if salvage is
    above cost at capitalization.
12. **Life change in the final period.** A change that leaves zero remaining life is rejected with
    FAS-E-008; the asset must be disposed or the life extended.
13. **Full depreciation before disposal.** The asset remains active with zero further charge; disposal
    proceeds produce a gain or loss against salvage. No negative depreciation is posted.
14. **Asset held for sale during a depreciation run.** The asset is excluded from the run from the
    classification date; if it is reclassified back, depreciation resumes prospectively with a
    catch-up only when configured.
15. **Component disposal.** The parent remains active; the component's cost and accumulated
    depreciation are derecognized, and the parent's remaining component schedules continue. The parent
    cost invariant is rechecked.
16. **Revaluation after impairment.** The impairment is not reversed by the revaluation; the revaluation
    applies to the impaired carrying amount, and the accumulated impairment remains until a separate
    reversal.

### 11.4 Lifecycle and Approvals

17. **Capitalization reversal after depreciation.** Reversal is blocked with FAS-E-009; the correction is
    a disposal or a cost adjustment with approval.
18. **Disposal by the custodian.** The custodian may request but not be the sole approver; the module
    blocks posting with FAS-E-012.
19. **Transfer to the same dimensions.** Rejected as a no-op with FAS-E-009.
20. **Merge across legal entities.** Rejected with FAS-E-022; the assets must first be transferred
    through FAS-FR-034.
21. **Revaluation of a disposed asset.** Rejected with FAS-E-009; the asset history is immutable.
22. **Count adjustment without sign-off.** Count closure is blocked with FAS-E-023; the count remains
    `Reviewed` and the adjustment is not posted.
23. **Legal hold.** Disposal, transfer, and revaluation are blocked with FAS-E-027 until the hold is
    released with evidence.

### 11.5 Interfaces and Data

24. **ACP invoice reversed after capitalization.** The asset is not automatically reversed; the
    accountant must process a capitalization reversal or a cost adjustment with approval, and the
    reversal is linked to the ACP reversal reference.
25. **HRS custodian terminated.** The asset is flagged for reassignment; depreciation and reporting
    continue; no automatic custodian change.
26. **MCR rate published after capitalization.** The snapshotted rate is not changed; a correction
    requires a cost adjustment with evidence.
27. **GNL unavailable during posting.** The document remains unposted, the journal request is queued
    with its `source_event_id`, and the actor is told that posting is pending. Retry uses the same key.
28. **Duplicate event delivery.** A repeated `event_id` is ignored; a repeated `source_event_id` returns
    the original journal. Neither creates a second business effect.
29. **Unknown optional field in an event.** The consumer ignores it; a missing required field causes the
    event to be rejected and reported for correction, not partially applied.
30. **Statutory parameter change after the tax year.** The prior year's applied parameter set is
    retained; a change applies only from its effective date.

---

## 12. Assumptions and Open Questions

### 12.1 Assumptions

| ID | Assumption | Impact if false |
|---|---|---|
| FAS-AS-001 | Each ledger has one functional currency and one fiscal calendar, and an asset book belongs to exactly one ledger. | Multi-currency books or shared books would require a different book model. |
| FAS-AS-002 | The acquisition clearing account is reconciled by FAS and is cleared by capitalization; ACP posts capital expenditure to it. | If ACP posts directly to asset cost, the capitalization template and reconciliation must change. |
| FAS-AS-003 | Fair value, recoverable amount, and production units are supplied as evidenced inputs; FAS does not perform valuations. | FAS would need a valuation subsystem, which is out of scope. |
| FAS-AS-004 | Approval policy is supplied by governance, with a local fallback matrix in §9.2. | A different approval engine would change the approval evidence contract. |
| FAS-AS-005 | A legal entity may use the cost model for some classes and the revaluation model for others, as its accounting policy permits. | A single entity-wide model would simplify but is not required. |
| FAS-AS-006 | Disposal proceeds are collected outside FAS; FAS records the proceeds and the clearing reference. | If FAS must collect, an ACR/CSB interface would be required. |

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| FAS-OQ-001 | FAS requires six local account purposes (`ASSET_ACQUISITION_CLEARING`, `CIP_COST_CLEARING`, `ASSET_DISPOSAL_PROCEEDS_CLEARING`, `IMPAIRMENT_REVERSAL_INCOME`, `REVALUATION_DEFICIT_PL`, `ASSET_DONATION_INCOME`) and two optional deferred-tax purposes that are not in the canonical account-purpose catalog. | Account mapping and cross-module consistency. | Add the purposes to the project catalog in the next dictionary version, or map them to approved general purposes. |
| FAS-OQ-002 | Should revaluation reserve transfer follow the excess-depreciation method by default, or remain `NONE` until an entity elects it? | Equity movement and disclosure. | Keep `NONE` as the default; require an explicit policy election. |
| FAS-OQ-003 | Does the held-for-sale balance-sheet reclassification require an FAS journal, or is it a GNL presentation reclassification? | Posting volume and balance-sheet presentation. | FAS records classification and ceases depreciation; GNL presents the reclassification. Confirm with GNL. |
| FAS-OQ-004 | Should tax depreciation post to a separate tax ledger, or be maintained as a memo book with deferred-tax inputs only? | Tax ledger design and reconciliation. | Support both through CFG-015 and the ledger type; default to memo book. |
| FAS-OQ-005 | For group-basis thresholds, what is the maximum aggregation window and grouping key? | Threshold decisions and audit consistency. | Configure same class, legal entity, invoice or project, and acquisition month. |
| FAS-OQ-006 | For partial disposals, should the allocation basis be cost or carrying amount when components have different lives? | Gain or loss and remaining book values. | Default to cost proportion; allow carrying-amount proportion by class policy. |
| FAS-OQ-007 | Disposal proceeds receivable has no ACR peer in the required/optional set. Who owns collection and the receivable? | Cash application and aging. | FAS records proceeds in a clearing purpose; ACR or CSB owns collection. Confirm the interface owner. |
| FAS-OQ-008 | How should a 13-period fiscal calendar apply the half-year and mid-month conventions? | Depreciation timing in retail and similar calendars. | Apply conventions to calendar months and map to the 13 periods by period end date; document the mapping. |
| FAS-OQ-009 | Should management books use the same policy snapshot as the accounting book or an independent one? | Management reporting consistency. | Allow independent policy but require a documented reason. |
| FAS-OQ-010 | Is revaluation applied to an entire class or may it be applied to individual assets within a class? | Revaluation eligibility and consistency. | Require a homogeneous group; the group may be smaller than the class if documented. |

---

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| ID | Source | Publisher | URL | Access date | What it informed |
|---|---|---|---|---|---|
| S1 | Fixed asset depreciation conventions | Microsoft Learn (Dynamics 365 Finance documentation) | https://learn.microsoft.com/en-us/dynamics365/finance/fixed-assets/fixed-asset-depreciation-conventions | 2026-12-06 | The business meaning of full month, half year, mid month (first of month and 15th), and mid quarter conventions, and the treatment of the acquisition and disposal periods. |
| S2 | IAS 16 Property, Plant and Equipment | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-16-property-plant-and-equipment/ | 2026-12-06 | Recognition criteria, cost elements (purchase price, import duties, non-refundable taxes, directly attributable costs, dismantling provision), and the revaluation method, including the related project on proportionate restatement of accumulated depreciation. |
| S3 | IAS 36 Impairment of Assets | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-36-impairment-of-assets/ | 2026-12-06 | Recoverable amount as the higher of fair value less costs to sell and value in use; impairment in profit or loss; reversal limited to the amount that would have existed without the impairment; goodwill not reversed; depreciation adjusted after impairment. |
| S4 | IFRS 5 Non-current Assets Held for Sale and Discontinued Operations | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ifrs-5-non-current-assets-held-for-sale-and-discontinued-operations/ | 2026-12-06 | Held-for-sale classification, measurement at the lower of carrying amount and fair value less costs to sell, cessation of depreciation, and separate presentation. |
| S5 | Publication 946 (2025), How To Depreciate Property | Internal Revenue Service (United States) | https://www.irs.gov/publications/p946 | 2026-12-06 | Placed-in-service and retirement concepts, declining-balance and half-year/mid-month conventions, bonus and special allowances as parameterized statutory features. Jurisdiction-specific values are not restated as universal rules. |

No source code, repository, database schema, decompiled artifact, private API, or vendor internal
design document was used. The IAS Plus pages opened during research rendered no substantive text and
are therefore not cited. KPMG's impairment-reversal commentary was opened but its page body was
truncated to navigation, so it is not relied on.

### 13.2 Derivation Notes

| Topic | Derivation | Notes |
|---|---|---|
| Asset class and policy model, versioning, and effective dating | D | Business analysis of how policy changes must not restate posted depreciation. |
| Asset master fields, component/parent structure, tag, insurance, warranty | D | Domain modelling from the module scope and common asset-register practice. |
| Capitalization from ACP invoice, manual, CIP, donation, transfer-in | D | Business process analysis; ACP and GNL boundaries follow the stated ownership rules. |
| Cost components and threshold decision | S2 / D | Cost categories follow IAS 16's cost principles; grouping and override rules are the project's policy design. |
| Depreciation methods and formulas | S1, S5 / D | Full-month, half-year, mid-month, and mid-quarter concepts follow S1 and S5 at a business level; the next-month and actual-days conventions, monthly formulas, rounding, and switch rule are derived. |
| Units of production, sum-of-years-digits | D | Standard accounting methods expressed with explicit rounding and caps. |
| Parameterized statutory methods and bonus allowances | S5 / D | The existence of bonus and declining-balance features is sourced; the parameter schema is derived so no jurisdiction's rates are embedded. |
| Revaluation model, gross-up, surplus and deficit | S2 / D | The revaluation model is sourced; the proportionate gross-up arithmetic, reserve transfer policy, and posting templates are derived. |
| Impairment and reversal ceiling | S3 / D | Recoverable amount, reversal ceiling, and goodwill rule are sourced; the formula and schedule treatment are derived. |
| Held-for-sale classification and depreciation suspension | S4 / D | Classification, measurement, and depreciation cessation are sourced; the FAS register treatment and presentation boundary are derived. |
| Disposal gain or loss and reserve treatment | D | Business analysis of derecognition, net proceeds, and equity transfer. |
| Split, merge, componentization, partial disposal | D | Arithmetic allocation and preservation rules designed for this specification. |
| Physical verification and count adjustments | D | Control-oriented process design; no statutory procedure is claimed. |
| Tax and parallel books, deferred-tax inputs | S5 / D | Parallel book concept and tax depreciation features are sourced; the deferred-tax input contract is derived and parameterized. |
| Journal schema, account purposes, posting templates | D | Local contract designed to satisfy the stated GNL acceptance rules; FAS-local purposes are declared in FAS-OQ-001. |
| Interfaces, events, idempotency, stubs, degraded modes | D | Local contract design for independent development. |
| Approval matrix, segregation of duties, retention | D | Business control design; retention periods are configuration and jurisdiction-specific. |
| All numeric examples | D | Computed for this specification and verified; they are illustrative, not sourced data. |

---

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| FAS-FR-001 | Maintain the asset class hierarchy | Must | 3.1 |
| FAS-FR-002 | Define depreciation policy per class and book type | Must | 3.1 |
| FAS-FR-003 | Determine accounts and required attributes by class | Must | 3.1 |
| FAS-FR-004 | Approve and effective-date policy changes | Must | 3.1 |
| FAS-FR-005 | Register an asset | Must | 3.2 |
| FAS-FR-006 | Maintain asset dimensions and custodian | Must | 3.2 |
| FAS-FR-007 | Record asset identity and protection attributes | Should | 3.2 |
| FAS-FR-008 | Control master-data changes and snapshot capitalized policy | Must | 3.2 |
| FAS-FR-009 | Capitalize an asset from a supplier invoice | Must | 3.3 |
| FAS-FR-010 | Capitalize a direct acquisition manually | Must | 3.3 |
| FAS-FR-011 | Accumulate self-constructed asset costs in CIP | Must | 3.3 |
| FAS-FR-012 | Transfer CIP to an in-service asset | Must | 3.3 |
| FAS-FR-013 | Record a donated asset | Should | 3.3 |
| FAS-FR-014 | Record a transfer-in from another legal entity | Should | 3.3 |
| FAS-FR-015 | Capture cost components and cost adjustments | Must | 3.3 |
| FAS-FR-016 | Apply the capitalization threshold decision | Must | 3.3 |
| FAS-FR-017 | Approve capitalization and reverse a capitalization | Must | 3.3 |
| FAS-FR-018 | Componentize an asset | Must | 3.4 |
| FAS-FR-019 | Split an asset | Should | 3.4 |
| FAS-FR-020 | Merge assets | Should | 3.4 |
| FAS-FR-021 | Calculate straight-line depreciation | Must | 3.5 |
| FAS-FR-022 | Calculate declining-balance and double-declining depreciation | Must | 3.5 |
| FAS-FR-023 | Calculate sum-of-years-digits and units-of-production depreciation | Should | 3.5 |
| FAS-FR-024 | Apply parameterized statutory depreciation methods | Should | 3.5 |
| FAS-FR-025 | Apply depreciation conventions and proration | Must | 3.5 |
| FAS-FR-026 | Enforce the salvage floor and depreciation ceiling | Must | 3.5 |
| FAS-FR-027 | Change useful life, salvage, or method with catch-up | Must | 3.5 |
| FAS-FR-028 | Preview a depreciation run | Must | 3.6 |
| FAS-FR-029 | Post a depreciation run | Must | 3.6 |
| FAS-FR-030 | Reverse a depreciation run | Must | 3.6 |
| FAS-FR-031 | Rerun and post prior-period or catch-up depreciation | Must | 3.6 |
| FAS-FR-032 | Transfer asset dimensions and custodian | Must | 3.7 |
| FAS-FR-033 | Reclassify an asset between classes | Must | 3.7 |
| FAS-FR-034 | Transfer an asset between legal entities | Should | 3.7 |
| FAS-FR-035 | Revalue an asset under the revaluation model | Should | 3.8 |
| FAS-FR-036 | Account for revaluation surplus, deficit, and reserve transfer | Should | 3.8 |
| FAS-FR-037 | Reverse a revaluation | Could | 3.8 |
| FAS-FR-038 | Record impairment and post an impairment loss | Must | 3.9 |
| FAS-FR-039 | Reverse an impairment within the ceiling | Should | 3.9 |
| FAS-FR-040 | Allocate impairment to a cash-generating unit | Could | 3.9 |
| FAS-FR-041 | Dispose of an asset by sale | Must | 3.10 |
| FAS-FR-042 | Record scrap, retirement, donation, trade-in, and casualty | Must | 3.10 |
| FAS-FR-043 | Dispose of part of an asset | Should | 3.10 |
| FAS-FR-044 | Calculate disposal gain or loss including revaluation reserve | Must | 3.10 |
| FAS-FR-045 | Approve disposals and enforce segregation of duties | Must | 3.10 |
| FAS-FR-046 | Classify and measure an asset as held for sale | Could | 3.11 |
| FAS-FR-047 | Plan and execute a physical count | Must | 3.12 |
| FAS-FR-048 | Record count discrepancies and adjust the register | Must | 3.12 |
| FAS-FR-049 | Maintain parallel books per asset | Must | 3.13 |
| FAS-FR-050 | Calculate tax depreciation with statutory parameters | Should | 3.13 |
| FAS-FR-051 | Reconcile book and tax records and supply deferred-tax inputs | Must | 3.13 |
| FAS-FR-052 | Track insurance and warranty cover | Should | 3.14 |
| FAS-FR-053 | Close the depreciation subledger for a period | Must | 3.15 |
| FAS-FR-054 | Reconcile the asset register to the general ledger | Must | 3.15 |
| FAS-FR-055 | Produce the asset roll-forward | Must | 3.15 |

---

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Acquisition date | The date the entity obtains control of the asset, which may precede the in-service date. |
| Acquisition clearing | An FAS-controlled account that holds capital expenditure posted by ACP or CSB until FAS capitalizes it. |
| Asset book | The financial record of one asset in one ledger and book type. |
| Asset class | A policy-bearing grouping of assets with common accounting and depreciation defaults. |
| Asset number | The business-visible identifier of an asset, unique within the legal entity and never reused. |
| Asset register | The complete set of asset records, books, and movements owned by FAS. |
| Bonus depreciation | A statutory first-year allowance that is calculated as a percentage of tax basis before the regular tax depreciation. |
| Book type | The accounting purpose of a book: accounting, tax, statutory, or management. |
| Capitalization | Recognition of acquisition cost as an asset with an approved posting. |
| Capitalization date | The posting date on which the asset is recognized in the register and the ledger. |
| Carrying amount | Cost or revalued amount less accumulated depreciation and accumulated impairment. |
| Cash-generating unit | The smallest group of assets that generates cash inflows largely independent of other assets. |
| CIP | Construction in progress; accumulated cost of an asset not yet available for use. |
| Component | A part of an asset with a significant cost and a different useful life or depreciation pattern, accounted for separately. |
| Convention | The rule that determines the depreciation fraction in the period of acquisition or disposal. |
| Cost component | An evidenced element of capitalized cost. |
| Custodian | The person or role accountable for the physical safekeeping of an asset. |
| Declining balance | A depreciation method that applies a constant rate to the reducing carrying amount. |
| Deferred tax input | The temporary difference and tax rate supplied to a deferred-tax calculation, without FAS computing total deferred tax. |
| Depreciable amount | Cost or revalued amount less salvage value. |
| Depreciation ceiling | The limit that prevents accumulated depreciation from exceeding the depreciable amount. |
| Depreciation run | One execution of depreciation for a ledger, book type, and period. |
| Derecognition | Removal of an asset or part of it from the register and the ledger. |
| Disposal | Derecognition through sale, scrap, retirement, donation, trade-in, casualty, or partial sale. |
| Double declining balance | A declining-balance method using a factor of two applied to the useful life. |
| Fair value less costs to sell | The arm's-length sale price less incremental disposal costs. |
| Functional currency | The currency of the primary economic environment and the ledger's posting currency. |
| Gross-up method | A revaluation method that restates gross cost and accumulated depreciation proportionately. |
| Held for sale | A classification for an asset whose carrying amount will be recovered principally through sale; depreciation ceases. |
| Impairment | A reduction in carrying amount because recoverable amount is below carrying amount. |
| Impairment indicator | A business condition suggesting that an asset may be impaired. |
| In-service date | The date the asset is available for use in the manner intended by management. |
| Intercompany transfer | A transfer of an asset between legal entities at net book value with reciprocal intercompany balances. |
| Life change | A change in the estimated useful life, applied prospectively or with a configured catch-up. |
| Net book value | See carrying amount. |
| Net proceeds | Proceeds less costs of disposal. |
| Other comprehensive income (OCI) | The component of comprehensive income where a revaluation surplus is recognized. |
| Partial disposal | Derecognition of a defined percentage of an asset while the remainder stays in service. |
| Physical count | A planned verification of assets present, missing, mislocated, unregistered, or damaged. |
| Policy snapshot | The immutable set of depreciation and account values applied to an asset book at capitalization or an approved change. |
| Proration | Adjustment of a depreciation amount for part-period service. |
| Recoverable amount | The higher of fair value less costs to sell and value in use. |
| Revaluation | Restatement of carrying amount to fair value under the revaluation model. |
| Revaluation deficit | A revaluation decrease, offset against surplus first and then recognized in profit or loss. |
| Revaluation surplus | The cumulative revaluation increment recognized in other comprehensive income, less transfers and derecognition. |
| Salvage value | The estimated end-of-life proceeds net of disposal costs; the depreciation floor. |
| Schedule version | A new depreciation plan that supersedes, but does not edit, the prior plan. |
| Source event | The unique business event used to prevent duplicate journal posting. |
| Statutory book | A book maintained for a jurisdiction's tax or statutory reporting rules. |
| Sum-of-years-digits | An accelerated method using the remaining life over the sum of the years' digits. |
| Tax basis | The tax-written-down value of an asset in a tax book. |
| Units of production | A method that allocates depreciable amount by actual production units. |
| Value in use | The present value of expected future cash flows from an asset in its current condition. |
| Write-down | A reduction in carrying amount, including a held-for-sale remeasurement or an impairment. |

---

## Appendix C. Standalone Build Checklist

A team building FAS from this specification alone needs the following. Every item is defined in this
document; no other specification is required.

### C.1 Data and Configuration

- [ ] Create legal entities, ledgers, functional currencies, fiscal calendars, and periods from the
      local definitions and the GNL stub.
- [ ] Create the 22 owned entity structures with the stated fields, identities, invariants, and
      lifecycles.
- [ ] Create the account-purpose mapping for the canonical purposes and the six FAS-local purposes plus
      the two optional deferred-tax purposes.
- [ ] Configure the 20 parameters in §10 with effective dating.
- [ ] Create the local stub chart of accounts, stub periods, stub ledger status, and numbering
      sequences.

### C.2 Master Data and Policy

- [ ] Create a class hierarchy with at least three classes and one parent class.
- [ ] Create accounting and tax policies covering all six methods and all five conventions.
- [ ] Register assets with dimensions, custodian, tag, serial number, warranty, and insurance.
- [ ] Demonstrate that a class policy change does not alter an existing asset book snapshot.

### C.3 Acquisition and Capitalization

- [ ] Capitalize from the ACP invoice fixture with recoverable and non-recoverable tax.
- [ ] Capitalize manually with multiple cost components and a foreign-currency component.
- [ ] Accumulate CIP cost and transfer all and part of it to in-service assets.
- [ ] Record a donated asset and a transfer-in with intercompany balances.
- [ ] Apply the threshold on individual and group bases, including an approved override.
- [ ] Reverse a capitalization before depreciation and block reversal after depreciation.

### C.4 Depreciation

- [ ] Generate and post a straight-line schedule with mid-month, full-month, next-month, half-year, and
      actual-days conventions, reproducing the 2026 charges 15,300.00, 16,200.00, 14,400.00, 10,800.00,
      and 15,259.58.
- [ ] Generate a declining-balance schedule reproducing 24,451.74 for 2026 and a double-declining first
      month of 4,000.00.
- [ ] Generate sum-of-years-digits (36,000.00 and 28,800.00) and units-of-production (8,640.00).
- [ ] Apply the salvage floor (charge 20.00 instead of 60.00) and the final-period residual.
- [ ] Preview, approve, post, reverse, and rerun a depreciation run; reproduce the 6,800.00 journal and
      its reversal.
- [ ] Post a prior-period run with adjustment authority and block it when the period is closed.
- [ ] Change life from 60 to 48 months and reproduce 2,700.00 per month prospectively.

### C.5 Assets Changes and Components

- [ ] Componentize a 120,000.00 asset into 108,000.00/360 months and 12,000.00/120 months with monthly
      400.00 and no parent depreciation.
- [ ] Split 150,000.00 cost and 45,000.00 accumulated depreciation 60/40 with preserved totals.
- [ ] Merge two assets with preserved totals and a weighted remaining life.
- [ ] Transfer cost 90,000.00 and accumulated depreciation 27,000.00 between cost centers with a
      balanced journal.
- [ ] Reclassify between classes without changing carrying amount.
- [ ] Transfer between legal entities with intercompany receivable and payable.

### C.6 Revaluation, Impairment, Disposal

- [ ] Revalue 120,000.00 cost and 60,000.00 accumulated depreciation to 90,000.00 fair value; reproduce
      gross cost 180,000.00, accumulated depreciation 90,000.00, and surplus 30,000.00.
- [ ] Post a revaluation decrement of 15,000.00 against 10,000.00 surplus and 5,000.00 profit or loss.
- [ ] Transfer 21,000.00 of remaining surplus to retained earnings on disposal.
- [ ] Impair 150,000.00 carrying amount to 120,000.00 and reverse 20,400.00 within a 102,000.00 ceiling.
- [ ] Dispose for 70,000.00 with a 63,000.00 carrying amount and reproduce a 7,000.00 gain and a
      187,000.00 balanced journal.
- [ ] Partially dispose 40% and reproduce 72,000.00/46,800.00/2,800.00.
- [ ] Scrap an asset with 200.00 proceeds and reproduce a 4,800.00 loss.
- [ ] Block a disposal by the custodian as sole approver.

### C.7 Held for Sale, Counts, Tax

- [ ] Classify an asset as held for sale at 45,000.00 fair value less costs to sell against 50,000.00
      carrying amount and post a 5,000.00 write-down.
- [ ] Confirm depreciation stops after classification.
- [ ] Run a count with found, missing, mislocated, and unregistered results; block closure until
      adjustments are approved.
- [ ] Post a missing-asset write-off at 5,000.00 carrying amount.
- [ ] Calculate tax depreciation with 40% bonus and 20% declining rate to 52,000.00.
- [ ] Produce a book-versus-tax difference of 15,000.00 and a 3,000.00 deferred-tax input at 20%.

### C.8 Interfaces, Events, and Controls

- [ ] Implement EXT-FAS-GNL-01 with the journal schema, account purposes, posting templates, idempotency,
      rejection, and the five conformance scenarios.
- [ ] Implement EXT-FAS-GNL-02 with period and account validation and three scenarios.
- [ ] Implement EXT-FAS-ACP-01, EXT-FAS-MCR-01, and EXT-FAS-HRS-01 with stubs and three scenarios each.
- [ ] Publish the eight events with the stated payloads, ordering keys, and duplicate behavior.
- [ ] Consume the four events with duplicate, out-of-order, and unknown-event handling.
- [ ] Implement the standalone modes M0–M5 and show that the module is usable with GNL stub, manual
      capitalization, single currency, and ACP/HRS disabled.
- [ ] Implement the approval matrix and segregation rules, including the custodian restriction.
- [ ] Produce all 17 reports with the stated grain, parameters, totals, and drill-down.
- [ ] Close a period, create the immutable register snapshot, and reproduce the 1,004,000.00 closing
      carrying amount with a zero GNL difference.
- [ ] Retain audit evidence for policy snapshots, approvals, journals, events, and count sign-off.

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

**Global data in this module:** no owned global entity; currency and jurisdiction references are read-only global data.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| Asset | `(tenant_id, legal_entity_id, asset_number)` |
| AssetClass | `(tenant_id, class_code)` |
| DepreciationRun | `(tenant_id, ledger_id, book_type, period_id)` |
| AssetTransfer | `(tenant_id, asset_id, event_number)` |
| AssetDisposal | `(tenant_id, asset_id, event_number)` |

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

