---
module_id: DEP
module_name: Flexible Depreciation
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: [FAS, CSL, JUR]
  optional: [MCR]
provides_to: [FAS]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# Flexible Depreciation — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-07 | ERP Functional Specs project | Initial draft: method catalog, parameters and conventions, formula methods, jurisdiction and tax resolution, versioning and change control, calculation service, validation, simulation, reports, and interfaces. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

This specification defines the **Flexible Depreciation** capability (module ID `DEP`). It lets a
business define, version, approve, test, and calculate depreciation methods without changing
application code, and it calculates depreciation schedules and period charges for the Fixed Assets
domain.

The module owns the **definition of a depreciation method** and the **arithmetic of depreciation**.
It does not own the asset register, the depreciation run, or any accounting entry. Fixed Assets (FAS)
supplies the asset facts, requests a calculation, receives the schedule or period amounts, and
remains solely responsible for the depreciation run and for posting to the general ledger. DEP
posts no journals.

The capability matters because depreciation is simultaneously an accounting estimate under IAS 16,
a change-management problem under IAS 8, a jurisdiction-specific tax computation, and an operational
calculation that must reconcile to the asset register every period. A single hard-coded straight-line
routine cannot serve parallel book and tax books, statutory conventions, component accounting, or
approved formula-based local methods. DEP provides a governed method catalog and a deterministic
calculation service so that local practice is configuration rather than code.

### 1.2 Business Outcomes

1. **Configurable methods.** The business can define straight-line, declining-balance,
   double-declining, sum-of-years, units-of-production, tiered, composite, component, group, tax,
   and formula-based methods from parameters, without a code change.
2. **Correct period arithmetic.** Every method applies an explicit first-period and last-period
   convention, proration basis, residual floor, cap, and rounding rule, so that schedules reconcile
   to the depreciable amount and never fall below residual value.
3. **Effective-dated governance.** Every method definition is a version with effective dates,
   approval evidence, and an immutable published state; a calculation records the exact version it
   used.
4. **Jurisdiction and tax awareness.** Book and tax methods can coexist; jurisdiction-specific tax
   methods are resolved by jurisdiction, book type, asset class, and date, and mandatory local
   methods can be enforced.
5. **Governed customization.** Formula methods run through a declared input/output contract on a
   governed scripting service, with determinism, validation, failure handling, and version evidence.
6. **Change discipline.** Changes in useful life, residual value, or method are classified, approved,
   and applied prospectively by default in line with IAS 8; retrospective output exists only for
   error correction and is clearly marked as restatement output, not as an automatic posting.
7. **Testability.** Methods can be simulated, compared, and regression-tested before publication, and
   the same fixtures can be re-run after a change.
8. **Audit readiness.** Method inventory, applicability, changes, tests, calculations, and
   exceptions are reportable and retained as business evidence.

### 1.3 In Scope

The module provides these capabilities:

1. **Method catalog** — method identity, code, name, description, method type, book-type scope,
   jurisdiction scope, status, and a catalog-wide inventory. Method types: `STRAIGHT_LINE`,
   `DECLINING_BALANCE`, `DOUBLE_DECLINING`, `SUM_OF_YEARS`, `UNITS_OF_PRODUCTION`, `TIERED`,
   `COMPOSITE`, `COMPONENT`, `GROUP`, `TAX`, `FORMULA`.
2. **Method parameters** — useful life, residual/salvage value, rate and factor, declining-to-
   straight-line switch-over, first-year and last-year conventions, full-month, half-year,
   mid-month, next-month and actual-days conventions, proration basis, cap, floor, maximum
   depreciation, negative-depreciation policy, rounding, currency, book/tax designation, and
   component/group allocation parameters.
3. **Formula-based methods** — declared inputs and outputs, binding to a governed Customization
   Scripting (CSL) script version, deterministic execution, output normalization, error handling,
   and execution evidence.
4. **Jurisdiction and tax methods** — jurisdiction-scoped method registration with source citation
   and legal review date, resolution by jurisdiction hierarchy and effective date, mandatory local
   method enforcement, and parallel book and tax method sets.
5. **Versioning and change** — method versions, effective-from and effective-to dates, prospective
   and catch-up treatment, IAS 8 change-in-estimate classification, retrospective restatement
   output for error correction, approval, publication, supersession, rollback, and retirement.
6. **Calculation service** — full schedules, period charges for a run, additions, disposals, and
   transfers within a period, partial-period proration, revaluation and impairment effects, life,
   residual and method changes, catch-up, units used, cap and floor, residual value, multi-component
   assets, group and composite pools, and parallel book and tax schedules.
7. **Validation** — method completeness, parameter consistency, applicability to the asset,
   schedule arithmetic invariants, and exception reporting.
8. **Testing and simulation** — what-if schedules, side-by-side method comparison, regression
   fixtures, and approval evidence for tests.
9. **Approval and segregation of duties** — method author, reviewer, approver, publisher, tax
   reviewer, and dual control for high-impact methods and changes.
10. **Reporting and a standalone calculator** — method inventory, applicability, schedules,
    comparisons, changes, tests, exceptions, audit evidence, and a calculator that works without an
    asset register.
11. **Interfaces** — FAS (asset, class, run and event data in; schedules and period amounts out),
    CSL (formula execution), JUR (jurisdiction and depreciation rule-pack resolution), and MCR
    (currency and rate view, optional).

### 1.4 Out of Scope

The following are outside DEP and are stated here so that the boundary is unambiguous:

1. **Asset register ownership.** Creating, changing, capitalizing, transferring, revaluing, impairing,
   disposing, or retiring assets is owned by FAS. DEP reads asset facts and snapshots them for a
   calculation; it never writes an asset record.
2. **Depreciation run ownership.** Selecting assets for a run, sequencing run steps, locking the
   run, and marking a run complete are FAS responsibilities. DEP calculates the requested amounts
   and returns them; it does not decide which assets are in the run.
3. **Accounting and posting.** DEP creates no journal entry, no journal identifier, no
   `source_event_id`, no account code, and no account purpose. It returns a posting basis to FAS,
   which applies its own posting templates. There is no GNL interface in this specification.
4. **Disposal, impairment, revaluation, and held-for-sale accounting.** FAS decides recognition,
   measurement, gain or loss, and presentation. DEP applies the carrying amount and remaining life
   supplied by FAS to future depreciation.
5. **Tax law interpretation.** DEP parameterizes tax methods and records their source, jurisdiction,
   effective dates, and review date. It does not assert that a rate, life, or pooling rule is
   correct for a jurisdiction; that is a tax review responsibility and configuration.
6. **Scripting language, parser, runtime, and registry.** These belong to CSL. DEP defines only the
   formula contract it requires and the result semantics it applies.
7. **Jurisdiction hierarchy, aliases, assignments, and rule-pack registry.** These belong to JUR.
   DEP defines the local resolution request, the response fields it consumes, and a local fallback
   list for standalone use.
8. **Currency master, exchange-rate publication, revaluation, and translation.** These belong to MCR
   and, for unrealized revaluation, to the currency module. DEP uses currency scale and, only where
   a book requires conversion, an approved rate.
9. **Approval workflow engine.** DEP states approval policy, evidence, and segregation rules; how
   approvals are captured is not specified.
10. **User interface, navigation, visual design, performance, availability, storage, and security
    implementation.** These are excluded by the project standard.
11. **Financial statement disclosure.** DEP supplies schedule evidence; the reporting entity and GNL
    own disclosure.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Fixed Asset Accountant | Requests schedules and period charges, reviews calculation exceptions, proposes asset-level life and residual changes. |
| Fixed Asset Manager | Owns the asset policy context, approves asset-level method and life changes within delegated authority. |
| Tax Accountant | Defines and maintains tax-book methods, supplies jurisdiction and source evidence, reviews book-versus-tax differences. |
| Controller | Approves method changes, catch-up and retrospective treatments, and high-impact method definitions; owns the change policy. |
| Financial Reporting Manager | Confirms IAS 8 classification, approves retrospective restatement output, and reviews material estimate changes. |
| Method Author | Defines a method, its parameters, conventions, applicability, and formula contract. |
| Method Reviewer | Reviews method logic, parameter bounds, conventions, and test evidence before approval. |
| Method Approver / Publisher | Approves and publishes a method version; is accountable for the effective date. |
| Configuration Specialist | Maintains method catalog structure, default parameters, book types, and calculation settings. |
| Jurisdiction / Tax Reviewer | Confirms that a jurisdiction-specific method is supported by a cited source, a legal review date, and the correct effective window. |
| Calculation Operator | Requests period calculations and re-runs for a run or a set of assets; cannot approve methods. |
| Auditor | Reads method history, approvals, test evidence, calculation inputs, exceptions, and audit trails. |
| FAS Interface Process | External system actor that supplies asset, class, run, usage, and event data and consumes schedules and period amounts. |
| Standalone Calculator User | Uses the calculator with fixture or manually entered asset facts when no asset register is connected. |

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| **Depreciable amount** | Cost, or a later revalued carrying amount, less residual value. It is the maximum cumulative depreciation that a schedule may recognize. |
| **Residual value (salvage value)** | The estimated amount that the business would currently obtain from disposal of the asset, after deducting estimated disposal costs, if the asset were already of the age and in the condition expected at the end of its useful life. FAS supplies it; DEP enforces it as a floor. |
| **Carrying amount / net book value (NBV)** | Cost or revalued amount less accumulated depreciation and accumulated impairment. Used as the opening basis of a period. |
| **Useful life** | The period over which an asset is expected to be available for use, expressed in whole months for period-based methods. |
| **Depreciation method** | The systematic allocation of the depreciable amount of an asset over its useful life. In DEP, a catalog entry with a type, parameters, conventions, applicability, and versions. |
| **Method version** | An effective-dated, immutable-once-published definition of a method. Calculations record the version used. |
| **Method type** | One of `STRAIGHT_LINE`, `DECLINING_BALANCE`, `DOUBLE_DECLINING`, `SUM_OF_YEARS`, `UNITS_OF_PRODUCTION`, `TIERED`, `COMPOSITE`, `COMPONENT`, `GROUP`, `TAX`, `FORMULA`. |
| **Book type** | The accounting or tax book that a method and schedule belong to: `BOOK` (accounting), `TAX` (tax), `MANAGEMENT`, `STATUTORY`, or `LOCAL_GAAP`. Book types are locally defined value sets, not ledger accounts. |
| **Convention** | The rule that fixes the first and last period of depreciation: `FULL_MONTH`, `MID_MONTH`, `NEXT_MONTH`, `HALF_YEAR`, `ACTUAL_DAYS`, `FULL_PERIOD`, or `NONE`. |
| **Proration basis** | How a partial period is measured: `CALENDAR_DAYS`, `THIRTY_DAY_MONTH`, `FISCAL_MONTHS`, or `NONE`. |
| **Proration factor** | The fraction of a standard period's charge allowed in a partial period, in the range 0 to 1. |
| **Switch-over** | A change within a declining-balance schedule from the declining charge to a straight-line charge over the remaining life when the straight-line charge is greater. |
| **Catch-up** | A one-time adjustment in the effective period for the cumulative difference between depreciation that would have been recognized under a changed estimate and depreciation actually recognized. DEP reports it; FAS posts it. |
| **Prospective treatment** | Applying a change only to the current and future periods; previously calculated and posted periods are not restated. This is the default for a change in accounting estimate. |
| **Retrospective treatment** | Restating prior periods as if the corrected basis had always applied. Permitted in DEP only for correction of a prior-period error and only as restatement output. |
| **Effective date** | The first business date on which a method version, change, or applicability rule applies. Dates are legal-entity local calendar dates. |
| **Supersession** | Replacing a published method version with a later version for future effective dates while preserving the old version for history. |
| **Rollback** | Returning a method to a previously published version for future calculations, by publishing a new version that restores the prior content. Published history is never deleted. |
| **Method applicability** | The set of rules that decide whether a method may be used for an asset, based on asset class, book type, jurisdiction, cost range, and in-service date range. |
| **Jurisdiction** | A country, subdivision, free zone, or other regulatory geography identified by an ISO 3166-1 alpha-2 country code and, where used, an ISO 3166-2 subdivision code, plus locally defined aliases. |
| **Tax method** | A method whose parameters are derived from a jurisdiction's tax guidance and which is used for a `TAX` book. It is not an assertion of law; it is configuration with a source and review date. |
| **Formula method** | A method whose periodic charge is produced by a governed CSL script version through declared inputs and outputs. |
| **Component** | A separately depreciated part of one asset with its own cost, residual, life, and method. |
| **Composite method** | A method that depreciates a pool of similar assets at a single composite rate derived from the pool's total annual reference depreciation and total cost. |
| **Group method** | A method that depreciates a pool of assets as one unit for accounting convenience, with the pool, not the individual asset, carrying the accumulated depreciation. |
| **Tiered method** | A method whose rate or charge depends on a cumulative band, such as usage units or cost bands. |
| **Maximum depreciation** | A configured ceiling on the depreciation charge for a period. |
| **Floor** | A configured minimum depreciation charge for a period, subject to the residual floor. |
| **Negative depreciation** | A charge below zero, produced when a change makes the carrying amount lower than the residual value. It is blocked unless policy explicitly allows it. |
| **Calculation** | A recorded request and result: inputs, method version, jurisdiction resolution, outputs, exceptions, and an input hash. |
| **Schedule** | An ordered set of period lines for one asset, component, or pool under one method version and book type. |
| **Released schedule** | A schedule that passed validation and is available to FAS for a run. Released schedules are immutable; a change produces a new schedule that supersedes the old one. |
| **Posting basis** | The amount and dimension output that FAS uses to build its own journal. It is not a journal and carries no account purpose. |
| **Input hash** | A deterministic digest of the calculation inputs and method version, used to prove that a recalculation used the same facts. |
| **IAS 8 change in estimate** | A change in the estimated useful life, residual value, or expected pattern of consumption. It is applied prospectively from the effective date. |
| **IAS 8 prior-period error** | An omission or misstatement in prior-period financial statements arising from failure to use, or misuse of, reliable information. It is corrected retrospectively, subject to materiality. |

### 1.7 Shared Conventions Used in This Specification

The following conventions are used throughout and are *(shared definition, locally restated)*.

**Money.** An amount is `{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. Amounts are
exact decimal strings, never binary floating point. The default currency scale is the ISO 4217
minor-unit scale: AED 2, SAR 2, USD 2, EUR 2, GBP 2, QAR 2, KWD 3, BHD 3, OMR 3, JPY 0. No amount in
one currency is added to or compared with an amount in another currency. A schedule line, an asset,
and a book share one currency.

**Dates.** Calendar dates are ISO 8601 `YYYY-MM-DD`; timestamps are ISO 8601 with an offset. A
business date is a legal-entity local date. Depreciation periods are defined by the fiscal calendar
that FAS supplies; DEP does not own the calendar.

**Rates and factors.** A rate is a decimal string with at least 12 significant digits. An annual
rate is quoted per year; a period rate is `annual_rate × period_months / 12` unless the method
states otherwise. A factor is a multiplier and is dimensionless. Rate and factor direction is always
stated where used.

**Rounding.** Internal calculation precision is at least 6 decimal places. Monetary results are
rounded to the currency minor units using `ROUND_HALF_UP` unless a configured rounding mode states
another mode. The rounding point is the schedule line; the final line of a schedule absorbs the
rounding residual so that the schedule total equals the depreciable amount. *(Shared definition,
locally restated.)*

**Status vocabulary.** Method versions use `Draft`, `InReview`, `Approved`, `Published`,
`Superseded`, `Retired`, and `Withdrawn`. Calculations use `Requested`, `Validated`, `Calculated`,
`Released`, `Failed`, and `Cancelled`. Schedules use `Provisional`, `Released`, `Superseded`,
`Ended`, and `Cancelled`. These are local definitions; the words `Draft`, `Approved`, and `Closed`
match the project's canonical document vocabulary.

**Effective dating.** A version or rule applies when `effective_from <= business_date` and
(`effective_to` is null or `business_date <= effective_to`). Two versions of the same method may not
have overlapping effective windows for the same book type and jurisdiction scope. The latest
published version wins only inside its own window; outside every window the method has no
applicable version.

**Traceability.** Every calculation records `method_version_id`, `jurisdiction_resolution_id` (when
JUR is used), `input_hash`, `calculated_at`, and the actor or process that requested it.

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


DEP owns the method catalog, method versions and their parameters, applicability and jurisdiction
rules, approvals and changes, test evidence, calculation records, schedules and lines, book-type
definitions, component allocations, group pools, and comparison runs. It does not own assets, runs,
journals, periods, currencies, scripts, or jurisdictions.

#### 2.1.1 DepreciationMethod

```json
{
  "name": "DepreciationMethod",
  "kind": "aggregate_root",
  "description": "A named depreciation method in the catalog. It carries identity and scope; the effective definition lives in a MethodVersion.",
  "identity": ["method_id"],
  "fields": [
    {"name": "method_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_code", "type": "string(32)", "required": true, "immutable": true,
     "description": "Business code, uppercase letters, digits, hyphen and underscore."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "description", "type": "string(1000)", "required": false},
    {"name": "method_type", "type": "enum(STRAIGHT_LINE|DECLINING_BALANCE|DOUBLE_DECLINING|SUM_OF_YEARS|UNITS_OF_PRODUCTION|TIERED|COMPOSITE|COMPONENT|GROUP|TAX|FORMULA)", "required": true, "immutable": true},
    {"name": "catalog_scope", "type": "enum(GLOBAL|LEGAL_ENTITY)", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": false,
     "description": "Required when catalog_scope = LEGAL_ENTITY; null for a global method."},
    {"name": "default_book_type", "type": "ref(BookType)", "required": true},
    {"name": "current_version_id", "type": "ref(MethodVersion)", "required": false},
    {"name": "status", "type": "enum(Active|Retired)", "required": true},
    {"name": "owner_role", "type": "string(60)", "required": true},
    {"name": "created_by", "type": "uuid", "required": true, "immutable": true},
    {"name": "created_at", "type": "datetime", "required": true, "immutable": true},
    {"name": "retired_at", "type": "datetime", "required": false},
    {"name": "retirement_reason", "type": "string(500)", "required": false}
  ],
  "invariants": [
    "method_code is unique within catalog_scope and legal_entity_id",
    "catalog_scope = LEGAL_ENTITY implies legal_entity_id is present",
    "catalog_scope = GLOBAL implies legal_entity_id is null",
    "method_type may not be changed after the first version is submitted"
  ],
  "lifecycle": "DEP-SM-001 (through its versions); the catalog entry is Active or Retired"
}
```

#### 2.1.2 MethodVersion

```json
{
  "name": "MethodVersion",
  "kind": "aggregate_root",
  "description": "An effective-dated, governed definition of a method. It is immutable after publication.",
  "identity": ["method_version_id"],
  "fields": [
    {"name": "method_version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_id", "type": "ref(DepreciationMethod)", "required": true, "immutable": true},
    {"name": "version_number", "type": "int", "required": true, "immutable": true},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Published|Superseded|Retired|Withdrawn)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "jurisdiction_scope", "type": "array(string(18))", "required": true, "min_items": 1,
     "description": "Canonical jurisdiction codes or aliases; GLOBAL when the version is not jurisdiction-specific."},
    {"name": "base_version_id", "type": "ref(MethodVersion)", "required": false},
    {"name": "parameter_ids", "type": "array(ref(MethodParameter))", "required": true, "min_items": 1},
    {"name": "convention_id", "type": "ref(MethodConvention)", "required": true},
    {"name": "formula_id", "type": "ref(MethodFormula)", "required": false,
     "description": "Required when method_type = FORMULA; null otherwise."},
    {"name": "applicability_ids", "type": "array(ref(MethodApplicability))", "required": true, "min_items": 1},
    {"name": "change_reason", "type": "string(1000)", "required": true},
    {"name": "content_hash", "type": "string(80)", "required": true,
     "description": "Deterministic hash of the business content; recorded on every calculation."},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "published_by", "type": "uuid", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "superseded_by_version_id", "type": "ref(MethodVersion)", "required": false},
    {"name": "retirement_reason", "type": "string(500)", "required": false},
    {"name": "tax_source_citation", "type": "string(500)", "required": false},
    {"name": "legal_review_date", "type": "date", "required": false}
  ],
  "invariants": [
    "version_number is unique per method_id",
    "effective_to is null or effective_to >= effective_from",
    "status in (Published, Superseded, Retired) implies approved_at is present and published_at is present",
    "status = Published implies content_hash is present and formula binding, when applicable, is validated",
    "effective windows of Published versions of one method may not overlap for the same book_type and jurisdiction_scope",
    "status = Superseded implies superseded_by_version_id is present",
    "method_type = FORMULA implies formula_id is present; otherwise formula_id is null"
  ],
  "lifecycle": "DEP-SM-001"
}
```

#### 2.1.3 MethodParameter

```json
{
  "name": "MethodParameter",
  "kind": "entity",
  "description": "A typed parameter of a method version. The parameter name determines the business meaning.",
  "identity": ["parameter_id"],
  "fields": [
    {"name": "parameter_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true, "immutable": true},
    {"name": "name", "type": "enum(USEFUL_LIFE_MONTHS|RESIDUAL_VALUE|RESIDUAL_PERCENT|DECLINING_RATE|DECLINING_FACTOR|SWITCH_TO_STRAIGHT_LINE|MAXIMUM_DEPRECIATION|PERIOD_FLOOR|CAP_AMOUNT|CAP_PERCENT|TOTAL_EXPECTED_UNITS|TIER_BANDS|COMPOSITE_RATE|COMPONENT_ALLOCATION_BASIS|TAX_COST_BASIS|TAX_POOL_ID|PRORATION_PERCENT|ANNUAL_CAP|LIFE_RANGE_MIN|LIFE_RANGE_MAX)", "required": true},
    {"name": "value_type", "type": "enum(MONEY|DECIMAL|INT|PERCENT|BOOL|ENUM|ARRAY)", "required": true},
    {"name": "value", "type": "string(2000)", "required": true,
     "description": "Serialized value; money carries its currency, percent is a decimal string such as 0.30."},
    {"name": "unit", "type": "string(16)", "required": false},
    {"name": "min_value", "type": "string(40)", "required": false},
    {"name": "max_value", "type": "string(40)", "required": false},
    {"name": "default_source", "type": "enum(CONFIGURATION|METHOD|ASSET_CLASS)", "required": true},
    {"name": "required", "type": "bool", "required": true},
    {"name": "source_note", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "parameter name is unique within a method_version_id",
    "value satisfies value_type and, when present, min_value <= value <= max_value",
    "money parameters carry a currency equal to the version's book currency",
    "REQUIRED parameters are present before a version can leave Draft"
  ]
}
```

#### 2.1.4 MethodConvention

```json
{
  "name": "MethodConvention",
  "kind": "entity",
  "description": "The first-period and last-period convention and proration basis of a method version.",
  "identity": ["convention_id"],
  "fields": [
    {"name": "convention_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true, "immutable": true},
    {"name": "first_period_convention", "type": "enum(FULL_MONTH|MID_MONTH|NEXT_MONTH|HALF_YEAR|ACTUAL_DAYS|FULL_PERIOD|NONE)", "required": true},
    {"name": "last_period_convention", "type": "enum(FULL_MONTH|MID_MONTH|NEXT_MONTH|HALF_YEAR|ACTUAL_DAYS|FULL_PERIOD|NONE)", "required": true},
    {"name": "proration_basis", "type": "enum(CALENDAR_DAYS|THIRTY_DAY_MONTH|FISCAL_MONTHS|NONE)", "required": true},
    {"name": "mid_month_split_day", "type": "int", "required": false, "default": 15},
    {"name": "half_year_first_fraction", "type": "decimal(5,4)", "required": false, "default": "0.5000"},
    {"name": "half_year_last_fraction", "type": "decimal(5,4)", "required": false, "default": "0.5000"},
    {"name": "full_month_disposal_rule", "type": "enum(EXCLUDE_DISPOSAL_MONTH|INCLUDE_DISPOSAL_MONTH)", "required": true, "default": "EXCLUDE_DISPOSAL_MONTH"}
  ],
  "invariants": [
    "proration_basis = CALENDAR_DAYS or THIRTY_DAY_MONTH implies the convention is ACTUAL_DAYS, MID_MONTH, FULL_MONTH, or NEXT_MONTH",
    "proration_basis = NONE implies the convention is FULL_PERIOD or NONE",
    "mid_month_split_day is between 1 and 28",
    "half_year_first_fraction + half_year_last_fraction = 1.0000 when first and last convention are HALF_YEAR"
  ]
}
```

#### 2.1.5 MethodFormula

```json
{
  "name": "MethodFormula",
  "kind": "entity",
  "description": "The declared input/output contract and CSL binding of a formula method version.",
  "identity": ["formula_id"],
  "fields": [
    {"name": "formula_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true, "immutable": true},
    {"name": "script_code", "type": "string(40)", "required": true},
    {"name": "script_version_id", "type": "uuid", "required": true,
     "description": "Identifier of the published CSL script version bound to this method version."},
    {"name": "script_version_label", "type": "string(40)", "required": true},
    {"name": "declared_inputs", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Each entry: {name, type, unit, required, source}."},
    {"name": "declared_outputs", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Each entry: {name, type, unit, required, range_min, range_max}."},
    {"name": "normalization_rule", "type": "enum(ROUND_TO_CURRENCY|ROUND_TO_CURRENCY_AND_CAP|NO_NORMALIZATION)", "required": true},
    {"name": "failure_policy", "type": "enum(BLOCK_CALCULATION|USE_CONFIGURED_FALLBACK)", "required": true},
    {"name": "fallback_method_version_id", "type": "ref(MethodVersion)", "required": false},
    {"name": "execution_limit_steps", "type": "int", "required": true, "default": 100000},
    {"name": "validated_at", "type": "datetime", "required": false},
    {"name": "validation_evidence_hash", "type": "string(80)", "required": false},
    {"name": "status", "type": "enum(Draft|Validated|Bound|Invalidated)", "required": true}
  ],
  "invariants": [
    "declared_inputs and declared_outputs are non-empty and have unique names",
    "every declared input has a local source: ASSET, METHOD_PARAMETER, PERIOD, USAGE, REVALUATION, IMPAIRMENT, or JURISDICTION",
    "required outputs include DEPRECIATION",
    "failure_policy = USE_CONFIGURED_FALLBACK implies fallback_method_version_id is present and is not a FORMULA method",
    "status = Bound implies validated_at is present and the script version is published in CSL"
  ]
}
```

#### 2.1.6 MethodApplicability

```json
{
  "name": "MethodApplicability",
  "kind": "entity",
  "description": "A rule that permits a method version for a class, book, jurisdiction, cost range, and in-service window.",
  "identity": ["applicability_id"],
  "fields": [
    {"name": "applicability_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true, "immutable": true},
    {"name": "asset_class_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "jurisdiction_codes", "type": "array(string(18))", "required": true, "min_items": 1},
    {"name": "cost_min", "type": "money", "required": false},
    {"name": "cost_max", "type": "money", "required": false},
    {"name": "in_service_from", "type": "date", "required": false},
    {"name": "in_service_to", "type": "date", "required": false},
    {"name": "priority", "type": "int", "required": true, "default": 100,
     "description": "Lower number wins when several rules match."},
    {"name": "mandatory", "type": "bool", "required": true, "default": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "asset_class_ids is non-empty",
    "cost_max is null or cost_max >= cost_min",
    "in_service_to is null or in_service_to >= in_service_from",
    "jurisdiction_codes use canonical codes or declared aliases",
    "a mandatory applicability rule cannot be overridden by a lower-priority non-mandatory rule"
  ]
}
```

#### 2.1.7 MethodJurisdiction

```json
{
  "name": "MethodJurisdiction",
  "kind": "entity",
  "description": "The jurisdiction scope, source evidence, and mandatory status of a method version for a book type.",
  "identity": ["method_jurisdiction_id"],
  "fields": [
    {"name": "method_jurisdiction_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true, "immutable": true},
    {"name": "country_code", "type": "string(2)", "required": true,
     "description": "ISO 3166-1 alpha-2, for example AE, SA, QA, OM, BH, KW."},
    {"name": "subdivision_code", "type": "string(6)", "required": false,
     "description": "ISO 3166-2 subdivision, for example AE-DU, AE-AJ; null for country-wide."},
    {"name": "free_zone_code", "type": "string(20)", "required": false,
     "description": "Locally defined free-zone or special-economic-zone code."},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "mandatory", "type": "bool", "required": true},
    {"name": "source_citation", "type": "string(500)", "required": true},
    {"name": "source_url", "type": "string(500)", "required": false},
    {"name": "legal_review_date", "type": "date", "required": true},
    {"name": "review_due_date", "type": "date", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "override_justification", "type": "string(1000)", "required": false},
    {"name": "status", "type": "enum(Active|Expired|Withdrawn)", "required": true}
  ],
  "invariants": [
    "country_code is two uppercase letters",
    "subdivision_code, when present, starts with country_code followed by a hyphen",
    "mandatory = true implies source_citation and legal_review_date are present",
    "effective_to is null or effective_to >= effective_from"
  ]
}
```

#### 2.1.8 MethodApproval

```json
{
  "name": "MethodApproval",
  "kind": "entity",
  "description": "Evidence of one approval step for a method version or change.",
  "identity": ["approval_id"],
  "fields": [
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(METHOD_VERSION|METHOD_CHANGE|RETROSPECTIVE_RESTATEMENT)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "step_number", "type": "int", "required": true},
    {"name": "required_role", "type": "string(60)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": true},
    {"name": "decision", "type": "enum(APPROVED|REJECTED|ABSTAINED)", "required": true},
    {"name": "decided_at", "type": "datetime", "required": true},
    {"name": "comment", "type": "string(1000)", "required": false},
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "evidence_hash", "type": "string(80)", "required": true}
  ],
  "invariants": [
    "step_number is unique per object_type and object_id",
    "the same actor may not satisfy two required steps of the same object when those steps require different roles"
  ]
}
```

#### 2.1.9 MethodChange

```json
{
  "name": "MethodChange",
  "kind": "aggregate_root",
  "description": "A governed change to a method or to an asset's use of a method, with IAS 8 classification and treatment.",
  "identity": ["change_id"],
  "fields": [
    {"name": "change_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_id", "type": "ref(DepreciationMethod)", "required": true},
    {"name": "from_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "to_version_id", "type": "ref(MethodVersion)", "required": false,
     "description": "Required for a method-level change; optional for an asset-set change that only overrides asset parameters."},
    {"name": "change_type", "type": "enum(PARAMETER|LIFE|RESIDUAL|METHOD|CONVENTION|FORMULA|APPLICABILITY|JURISDICTION)", "required": true},
    {"name": "change_scope", "type": "enum(METHOD|ASSET_SET)", "required": true},
    {"name": "asset_ids", "type": "array(uuid)", "required": false},
    {"name": "asset_parameter_changes", "type": "object", "required": false,
     "description": "{life_months, residual_value, method_version_id} for an asset-set change."},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "ias8_classification", "type": "enum(CHANGE_IN_ESTIMATE|PRIOR_PERIOD_ERROR|POLICY_CHANGE|STATUTORY_CHANGE)", "required": true},
    {"name": "treatment", "type": "enum(PROSPECTIVE|CATCH_UP|RETROSPECTIVE)", "required": true},
    {"name": "impact_amount", "type": "money", "required": false,
     "description": "Estimated effect on the current period charge or accumulated depreciation."},
    {"name": "justification", "type": "string(2000)", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Rejected|Applied|Withdrawn)", "required": true},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "applied_at", "type": "datetime", "required": false},
    {"name": "supersedes_change_id", "type": "ref(MethodChange)", "required": false}
  ],
  "invariants": [
    "effective_date is not before the last posted depreciation period of any affected asset unless treatment = RETROSPECTIVE and authority is present",
    "change_scope = METHOD implies to_version_id is present",
    "change_scope = ASSET_SET implies asset_ids is non-empty and either to_version_id or asset_parameter_changes is present",
    "ias8_classification = CHANGE_IN_ESTIMATE implies treatment <> RETROSPECTIVE",
    "ias8_classification = PRIOR_PERIOD_ERROR implies treatment = RETROSPECTIVE and both Controller and Financial Reporting Manager approvals exist",
    "treatment = CATCH_UP implies approved_by is present and impact_amount is present",
    "status = Applied implies applied_at is present"
  ],
  "lifecycle": "DEP-SM-002"
}
```

#### 2.1.10 MethodTestCase

```json
{
  "name": "MethodTestCase",
  "kind": "entity",
  "description": "A reusable fixture with declared inputs and expected schedule or period outputs for a method version.",
  "identity": ["test_case_id"],
  "fields": [
    {"name": "test_case_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "fixture_inputs", "type": "object", "required": true,
     "description": "Cost, residual, life, dates, convention, usage, events, and parameter overrides."},
    {"name": "expected_outputs", "type": "array(object)", "required": true, "min_items": 1,
     "description": "Expected period amounts, accumulated amounts, exceptions, and total."},
    {"name": "tolerance", "type": "money", "required": true, "default": "0.01"},
    {"name": "test_kind", "type": "enum(BOUNDARY|NEGATIVE|REGRESSION|JURISDICTION|FORMULA)", "required": true},
    {"name": "status", "type": "enum(Active|Retired)", "required": true},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false}
  ],
  "invariants": [
    "expected_outputs total equals fixture depreciable amount unless the fixture declares a cap or floor exception",
    "tolerance >= 0"
  ]
}
```

#### 2.1.11 MethodTestRun

```json
{
  "name": "MethodTestRun",
  "kind": "entity",
  "description": "The evidence that a set of test cases was executed against a method version.",
  "identity": ["test_run_id"],
  "fields": [
    {"name": "test_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "test_case_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "status", "type": "enum(Passed|Failed|Partial)", "required": true},
    {"name": "executed_at", "type": "datetime", "required": true},
    {"name": "executed_by", "type": "uuid", "required": true},
    {"name": "actual_outputs", "type": "array(object)", "required": true},
    {"name": "max_variance", "type": "money", "required": false},
    {"name": "failures", "type": "array(object)", "required": false},
    {"name": "evidence_hash", "type": "string(80)", "required": true},
    {"name": "notes", "type": "string(1000)", "required": false}
  ],
  "invariants": [
    "status = Passed implies every actual output is within its test case tolerance",
    "evidence_hash covers method_version_id, test_case_ids, actual_outputs, and executed_at"
  ]
}
```

#### 2.1.12 BookType

```json
{
  "name": "BookType",
  "kind": "configuration_entity",
  "description": "A locally defined depreciation book type. It is not a ledger and carries no accounts.",
  "identity": ["book_type_id"],
  "fields": [
    {"name": "book_type_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "book_type_code", "type": "string(16)", "required": true, "immutable": true,
     "description": "BOOK, TAX, MANAGEMENT, STATUTORY, LOCAL_GAAP, or a configured local code."},
    {"name": "name", "type": "string(60)", "required": true},
    {"name": "category", "type": "enum(ACCOUNTING|TAX|MANAGEMENT|STATUTORY|LOCAL_GAAP)", "required": true},
    {"name": "currency_basis", "type": "enum(FUNCTIONAL|BOOK)", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true, "default": "HALF_UP"},
    {"name": "parallel_allowed", "type": "bool", "required": true, "default": true},
    {"name": "requires_jurisdiction", "type": "bool", "required": true,
     "description": "True for TAX and STATUTORY books; false for BOOK and MANAGEMENT."},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "book_type_code is unique and uppercase",
    "category = TAX or STATUTORY implies requires_jurisdiction = true",
    "a book type is never mapped to a general ledger account by this module"
  ]
}
```

#### 2.1.13 AssetDepreciationInput

```json
{
  "name": "AssetDepreciationInput",
  "kind": "snapshot",
  "description": "The immutable snapshot of FAS asset, class, event, usage, and last-posted data used by one calculation.",
  "identity": ["input_id"],
  "fields": [
    {"name": "input_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calculation_id", "type": "ref(DepreciationCalculation)", "required": true, "immutable": true},
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "asset_number", "type": "string(40)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "asset_class_id", "type": "uuid", "required": true},
    {"name": "asset_status", "type": "enum(Planned|CIP|Active|Impaired|HeldForSale|Disposed|Retired)", "required": true},
    {"name": "in_service_date", "type": "date", "required": true},
    {"name": "capitalization_date", "type": "date", "required": false},
    {"name": "cost", "type": "money", "required": true},
    {"name": "residual_value", "type": "money", "required": true},
    {"name": "useful_life_months", "type": "int", "required": true},
    {"name": "assigned_method_code", "type": "string(32)", "required": false},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "jurisdiction", "type": "object", "required": true,
     "description": "{country_code, subdivision_code, free_zone_code, source}."},
    {"name": "cost_center_id", "type": "uuid", "required": false},
    {"name": "components", "type": "array(object)", "required": false,
     "description": "Each: {component_id, name, cost, residual_value, useful_life_months, method_code}."},
    {"name": "usage", "type": "object", "required": false,
     "description": "{total_expected_units, units_used_to_date, period_units[], as_of_date}."},
    {"name": "events", "type": "array(object)", "required": false,
     "description": "Each: {event_id, event_type, effective_date, amount, remaining_life_months, reference}."},
    {"name": "last_posted_period", "type": "object", "required": false,
     "description": "{period_start, period_end, depreciation_amount, journal_reference}."},
    {"name": "source_read_at", "type": "datetime", "required": true},
    {"name": "source_hash", "type": "string(80)", "required": true}
  ],
  "invariants": [
    "cost.currency = residual_value.currency",
    "0 <= residual_value.amount <= cost.amount",
    "useful_life_months >= 1",
    "components, when present, sum to cost and their residual values sum to residual_value",
    "events are ordered by effective_date and event_id",
    "source_hash covers every business field in the snapshot"
  ]
}
```

#### 2.1.14 DepreciationCalculation

```json
{
  "name": "DepreciationCalculation",
  "kind": "aggregate_root",
  "description": "One recorded calculation request and its result: inputs, resolved method, outputs, exceptions, and evidence.",
  "identity": ["calculation_id"],
  "fields": [
    {"name": "calculation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Idempotency key supplied by the caller."},
    {"name": "request_type", "type": "enum(SCHEDULE|PERIOD_CHARGE|PREVIEW|COMPARISON)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": false,
     "description": "Supplied by FAS for posting context; DEP does not validate or post to it."},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "asset_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "period", "type": "object", "required": false,
     "description": "{period_start, period_end, fiscal_year, period_number}."},
    {"name": "status", "type": "enum(Requested|Validated|Calculated|Released|Failed|Cancelled)", "required": true},
    {"name": "method_version_ids", "type": "array(uuid)", "required": true,
     "description": "Resolved method version per asset; more than one entry for heterogeneous runs."},
    {"name": "jurisdiction_resolution_id", "type": "uuid", "required": false},
    {"name": "input_hash", "type": "string(80)", "required": true},
    {"name": "calculation_engine_version", "type": "string(20)", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "schedule_ids", "type": "array(uuid)", "required": false},
    {"name": "exceptions", "type": "array(object)", "required": false,
     "description": "Each: {code, severity, asset_id, period, message}."},
    {"name": "error_code", "type": "string(20)", "required": false},
    {"name": "formula_execution_ids", "type": "array(uuid)", "required": false},
    {"name": "supersedes_calculation_id", "type": "uuid", "required": false}
  ],
  "invariants": [
    "request_id is unique",
    "status in (Calculated, Released) implies calculated_at, input_hash, and method_version_ids are present",
    "status = Released implies every schedule_id is in status Released or Superseded and no blocking exception exists",
    "status = Failed implies error_code is present and no schedule is Released",
    "input_hash changes when any input field, method version, or jurisdiction resolution changes"
  ],
  "lifecycle": "DEP-SM-003"
}
```

#### 2.1.15 DepreciationSchedule

```json
{
  "name": "DepreciationSchedule",
  "kind": "aggregate_root",
  "description": "An ordered set of period lines for one asset, component, or pool under one method version and book type.",
  "identity": ["schedule_id"],
  "fields": [
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calculation_id", "type": "ref(DepreciationCalculation)", "required": true},
    {"name": "asset_id", "type": "uuid", "required": false},
    {"name": "component_id", "type": "uuid", "required": false},
    {"name": "group_pool_id", "type": "ref(GroupPool)", "required": false},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "life_months", "type": "int", "required": true},
    {"name": "cost", "type": "money", "required": true},
    {"name": "opening_carrying_amount", "type": "money", "required": true,
     "description": "Carrying amount at schedule start, after any revaluation or impairment already recognized by FAS."},
    {"name": "residual_value", "type": "money", "required": true},
    {"name": "depreciable_base", "type": "money", "required": true},
    {"name": "status", "type": "enum(Provisional|Released|Superseded|Ended|Cancelled)", "required": true},
    {"name": "total_depreciation", "type": "money", "required": true},
    {"name": "closing_carrying_amount", "type": "money", "required": true},
    {"name": "version_no", "type": "int", "required": true},
    {"name": "supersedes_schedule_id", "type": "uuid", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "input_hash", "type": "string(80)", "required": true}
  ],
  "invariants": [
    "sum of line depreciation amounts = total_depreciation",
    "depreciable_base = opening_carrying_amount - residual_value",
    "total_depreciation <= depreciable_base",
    "closing_carrying_amount = opening_carrying_amount - total_depreciation",
    "closing_carrying_amount >= residual_value unless an approved negative-depreciation exception exists",
    "status = Released implies every line passes the arithmetic invariants and no blocking exception exists",
    "a Released or Superseded schedule is immutable"
  ],
  "lifecycle": "DEP-SM-004"
}
```

#### 2.1.16 ScheduleLine

```json
{
  "name": "ScheduleLine",
  "kind": "entity",
  "description": "The depreciation result for one period, component, and pool member allocation.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_id", "type": "ref(DepreciationSchedule)", "required": true, "immutable": true},
    {"name": "line_no", "type": "int", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "line_type", "type": "enum(REGULAR|SWITCH_OVER|CATCH_UP|NEGATIVE|ROUNDING|CAP_ADJUSTMENT|RETROSPECTIVE|COMPONENT_DISPOSAL)", "required": true},
    {"name": "opening_carrying_amount", "type": "money", "required": true},
    {"name": "depreciation_amount", "type": "money", "required": true},
    {"name": "accumulated_depreciation", "type": "money", "required": true},
    {"name": "closing_carrying_amount", "type": "money", "required": true},
    {"name": "proration_factor", "type": "decimal(9,6)", "required": true},
    {"name": "units_used", "type": "decimal(18,4)", "required": false},
    {"name": "cap_applied", "type": "bool", "required": true, "default": false},
    {"name": "floor_applied", "type": "bool", "required": true, "default": false},
    {"name": "rounding_adjustment", "type": "money", "required": true, "default": "0.00"},
    {"name": "component_id", "type": "uuid", "required": false},
    {"name": "group_pool_id", "type": "uuid", "required": false},
    {"name": "cost_center_split", "type": "array(object)", "required": false,
     "description": "Each: {cost_center_id, percentage, amount}; sums to depreciation_amount."},
    {"name": "posted_status", "type": "enum(NotPosted|Posted|Reversed)", "required": true, "default": "NotPosted"},
    {"name": "fa_journal_reference", "type": "string(60)", "required": false},
    {"name": "exception_codes", "type": "array(string(20))", "required": false}
  ],
  "invariants": [
    "line_no is unique and consecutive within a schedule",
    "opening_carrying_amount - depreciation_amount = closing_carrying_amount",
    "depreciation_amount may be negative only when line_type = NEGATIVE and the method policy allows it",
    "proration_factor is between 0 and 1",
    "when cost_center_split is present, its percentages sum to 1.000000 and its amounts sum to depreciation_amount",
    "posted_status = Posted implies fa_journal_reference is present"
  ]
}
```

#### 2.1.17 ComponentAllocation

```json
{
  "name": "ComponentAllocation",
  "kind": "entity",
  "description": "The component split of one asset and the parameters that each component is depreciated under.",
  "identity": ["allocation_id"],
  "fields": [
    {"name": "allocation_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "component_id", "type": "uuid", "required": true},
    {"name": "component_name", "type": "string(120)", "required": true},
    {"name": "cost_share_percent", "type": "decimal(7,4)", "required": false},
    {"name": "cost", "type": "money", "required": true},
    {"name": "residual_value", "type": "money", "required": true},
    {"name": "useful_life_months", "type": "int", "required": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "allocation_basis", "type": "enum(COST|LIFE|UNITS|MANUAL)", "required": true},
    {"name": "status", "type": "enum(Active|Disposed|Retired)", "required": true},
    {"name": "disposal_effective_date", "type": "date", "required": false}
  ],
  "invariants": [
    "component_id is unique per asset_id",
    "sum of component cost = asset cost",
    "sum of component residual_value = asset residual_value",
    "cost_share_percent, when present, sums to 100.0000 across Active components",
    "a Disposed component has disposal_effective_date"
  ]
}
```

#### 2.1.18 GroupPool

```json
{
  "name": "GroupPool",
  "kind": "aggregate_root",
  "description": "A pool of assets depreciated as a group or at a composite rate.",
  "identity": ["pool_id"],
  "fields": [
    {"name": "pool_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "pool_code", "type": "string(32)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "asset_class_id", "type": "uuid", "required": true},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "method_version_id", "type": "ref(MethodVersion)", "required": true},
    {"name": "member_asset_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "pool_cost", "type": "money", "required": true},
    {"name": "pool_residual_value", "type": "money", "required": true},
    {"name": "reference_annual_depreciation", "type": "money", "required": true},
    {"name": "composite_rate", "type": "decimal(12,8)", "required": true},
    {"name": "allocation_basis", "type": "enum(COST|REFERENCE_CHARGE)", "required": true},
    {"name": "status", "type": "enum(Active|Suspended|Closed)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "last_recalculated_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "pool_code is unique per legal_entity_id",
    "member_asset_ids has no duplicates",
    "composite_rate = reference_annual_depreciation / pool_cost",
    "sum of member allocated cost = pool_cost",
    "pool_residual_value <= pool_cost"
  ]
}
```

#### 2.1.19 MethodComparison

```json
{
  "name": "MethodComparison",
  "kind": "entity",
  "description": "A side-by-side simulation of two or more method versions on the same asset fixtures.",
  "identity": ["comparison_id"],
  "fields": [
    {"name": "comparison_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "book_type", "type": "ref(BookType)", "required": true},
    {"name": "asset_fixture_ids", "type": "array(uuid)", "required": true, "min_items": 1},
    {"name": "method_version_ids", "type": "array(uuid)", "required": true, "min_items": 2},
    {"name": "period_from", "type": "date", "required": true},
    {"name": "period_to", "type": "date", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Failed)", "required": true},
    {"name": "results", "type": "array(object)", "required": false,
     "description": "Each: {method_version_id, total_depreciation, first_period, final_period, peak_period_amount, closing_nbv}."},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true},
    {"name": "notes", "type": "string(1000)", "required": false}
  ],
  "invariants": [
    "method_version_ids are distinct",
    "period_to >= period_from",
    "all fixtures and methods share the comparison currency",
    "status = Calculated implies results has one entry per method_version_id"
  ]
}
```

### 2.2 External Entity Views

An external entity view is a local, minimal definition of data owned by another capability. It
states the fields DEP relies on, the owner, the freshness expectation, and the behavior when the
data is unavailable. DEP snapshots the fields it uses into `AssetDepreciationInput` at calculation
time; the snapshot is business evidence, not a cache.

#### 2.2.1 AssetView

```json
{
  "name": "AssetView",
  "owner": "Fixed Assets (FAS), external to this module",
  "purpose": "Minimum asset facts required to resolve a method and calculate depreciation.",
  "fields": [
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "asset_number", "type": "string(40)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "asset_class_id", "type": "uuid", "required": true},
    {"name": "description", "type": "string(200)", "required": true},
    {"name": "status", "type": "enum(Planned|CIP|Active|Impaired|HeldForSale|Disposed|Retired)", "required": true},
    {"name": "in_service_date", "type": "date", "required": true},
    {"name": "capitalization_date", "type": "date", "required": false},
    {"name": "cost", "type": "money", "required": true},
    {"name": "residual_value", "type": "money", "required": true},
    {"name": "useful_life_months", "type": "int", "required": true},
    {"name": "assigned_method_code", "type": "string(32)", "required": false},
    {"name": "book_type", "type": "string(16)", "required": true},
    {"name": "jurisdiction", "type": "object", "required": true,
     "description": "{country_code, subdivision_code, free_zone_code}."},
    {"name": "cost_center_id", "type": "uuid", "required": false},
    {"name": "components", "type": "array(object)", "required": false},
    {"name": "accumulated_impairment", "type": "money", "required": false}
  ],
  "freshness": "Read at calculation request; the returned values are snapshot with source_read_at and source_hash.",
  "fallback": "If FAS is unavailable, no new calculation is started; previously released schedules remain viewable. DEP never substitutes stale asset data for a new calculation."
}
```

#### 2.2.2 AssetClassView

```json
{
  "name": "AssetClassView",
  "owner": "Fixed Assets (FAS), external to this module",
  "purpose": "Class-level policy that constrains which methods and lives apply to an asset.",
  "fields": [
    {"name": "asset_class_id", "type": "uuid", "required": true},
    {"name": "asset_class_code", "type": "string(32)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "default_method_code", "type": "string(32)", "required": false},
    {"name": "default_life_range_months", "type": "object", "required": false,
     "description": "{min, max}; DEP rejects a method whose life is outside the range when the range is configured."},
    {"name": "residual_policy", "type": "enum(NONE|PERCENT_OF_COST|FIXED_AMOUNT)", "required": true},
    {"name": "component_accounting", "type": "bool", "required": true},
    {"name": "book_types_supported", "type": "array(string(16))", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at calculation request and at method applicability validation.",
  "fallback": "If the class is unavailable, applicability validation fails with DEP-E-029 and no schedule is produced; a configured fallback class is not assumed."
}
```

#### 2.2.3 DepreciationRunView

```json
{
  "name": "DepreciationRunView",
  "owner": "Fixed Assets (FAS), external to this module",
  "purpose": "The run context that DEP uses to scope a period-charge calculation.",
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "book_type", "type": "string(16)", "required": true},
    {"name": "period_start", "type": "date", "required": true},
    {"name": "period_end", "type": "date", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "period_number", "type": "int", "required": true},
    {"name": "asset_scope", "type": "object", "required": true,
     "description": "{asset_class_ids[], asset_ids[], include_held_for_sale:false}."},
    {"name": "run_status", "type": "enum(Planned|Calculating|Calculated|Posted|Closed|Cancelled)", "required": true},
    {"name": "last_posted_period_end", "type": "date", "required": false}
  ],
  "freshness": "Read at the start of a period calculation; status is re-read before release.",
  "fallback": "Without a run context, DEP supports PREVIEW and SCHEDULE calculations but not a production period charge for a run."
}
```

#### 2.2.4 AssetEventView

```json
{
  "name": "AssetEventView",
  "owner": "Fixed Assets (FAS), external to this module",
  "purpose": "Asset movements that change the depreciation basis, life, or period exposure.",
  "fields": [
    {"name": "event_id", "type": "uuid", "required": true},
    {"name": "asset_id", "type": "uuid", "required": true},
    {"name": "event_type", "type": "enum(ADDITION|TRANSFER|REVALUATION|IMPAIRMENT|IMPAIRMENT_REVERSAL|DISPOSAL|RETIREMENT|HELD_FOR_SALE|REVERSAL)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "amount", "type": "money", "required": false},
    {"name": "revalued_carrying_amount", "type": "money", "required": false},
    {"name": "remaining_life_months", "type": "int", "required": false},
    {"name": "from_cost_center_id", "type": "uuid", "required": false},
    {"name": "to_cost_center_id", "type": "uuid", "required": false},
    {"name": "reference", "type": "string(60)", "required": false}
  ],
  "freshness": "Read for every calculation with effective_date greater than the last calculation date of the asset.",
  "fallback": "Missing events are a calculation risk, not an acceptable default: DEP records the source_read_at and raises DEP-E-029 when an expected event stream is unavailable."
}
```

#### 2.2.5 ScriptVersionView

```json
{
  "name": "ScriptVersionView",
  "owner": "Customization Scripting (CSL), external to this module",
  "purpose": "The published script version, declared contract, and execution identity of a formula method.",
  "fields": [
    {"name": "script_version_id", "type": "uuid", "required": true},
    {"name": "script_code", "type": "string(40)", "required": true},
    {"name": "version_label", "type": "string(40)", "required": true},
    {"name": "status", "type": "enum(Draft|InReview|Approved|Published|Superseded|Retired)", "required": true},
    {"name": "domain", "type": "string(20)", "required": true,
     "description": "Must be DEPRECIATION for a DEP formula method."},
    {"name": "declared_inputs", "type": "array(object)", "required": true},
    {"name": "declared_outputs", "type": "array(object)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "content_hash", "type": "string(80)", "required": true}
  ],
  "freshness": "Read when a formula method is bound, validated, and executed.",
  "fallback": "Without CSL, formula methods cannot be published or executed; built-in and parameterized methods remain available (see §7.7)."
}
```

#### 2.2.6 JurisdictionRulePackView

```json
{
  "name": "JurisdictionRulePackView",
  "owner": "Regulatory Jurisdiction (JUR), external to this module",
  "purpose": "The effective depreciation rule pack and method rules for a jurisdiction and date.",
  "fields": [
    {"name": "resolution_id", "type": "uuid", "required": true},
    {"name": "jurisdiction_path", "type": "array(string(18))", "required": true},
    {"name": "rule_pack_id", "type": "uuid", "required": true},
    {"name": "rule_pack_version", "type": "string(20)", "required": true},
    {"name": "domain", "type": "string(20)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "source_citation", "type": "string(500)", "required": true},
    {"name": "legal_review_date", "type": "date", "required": true},
    {"name": "mandatory", "type": "bool", "required": true},
    {"name": "method_rules", "type": "array(object)", "required": true,
     "description": "Each: {method_code, book_type, mandatory, allowed_life_min, allowed_life_max, residual_rule, rate, convention_code, effective_from, effective_to}."},
    {"name": "evidence_hash", "type": "string(80)", "required": true}
  ],
  "freshness": "Read at method registration and at calculation when the book type requires a jurisdiction.",
  "fallback": "Without JUR, DEP uses a local jurisdiction list and the locally configured default tax method; every such calculation is marked JURISDICTION_MANUAL (see §7.7)."
}
```

#### 2.2.7 CurrencyView

```json
{
  "name": "CurrencyView",
  "owner": "MultiCurrency (MCR), external to this module",
  "purpose": "Currency code, minor units, and rounding mode used to round schedule amounts.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "minor_units", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when a book type or calculation currency is validated and when amounts are rounded.",
  "fallback": "Without MCR, DEP uses its local currency table (AED 2, SAR 2, USD 2, EUR 2, GBP 2, QAR 2, KWD 3, BHD 3, OMR 3, JPY 0) and half-up rounding."
}
```

#### 2.2.8 ExchangeRateView

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency (MCR), external to this module",
  "purpose": "An approved rate when the calculation currency differs from the asset currency.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "status", "type": "enum(Published|Approved|Unpublished)", "required": true}
  ],
  "freshness": "Read once per calculation when conversion is required; the rate and date are recorded on the calculation evidence.",
  "fallback": "Without MCR, only a single functional currency is supported; a calculation requiring conversion fails with DEP-E-034."
}
```

#### 2.2.9 LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master, external to this module",
  "purpose": "The legal entity, functional currency, and default jurisdiction used to scope methods and schedules.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read at method applicability validation and at calculation start.",
  "fallback": "A standalone calculator uses a locally entered legal entity code and functional currency; production calculations require the entity view."
}
```

#### 2.2.10 ApprovalPolicyView

```json
{
  "name": "ApprovalPolicyView",
  "owner": "Governance, external to this module",
  "purpose": "The approval steps and thresholds that apply to a method version or change.",
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true},
    {"name": "object_type", "type": "string(40)", "required": true},
    {"name": "threshold_min", "type": "money", "required": false},
    {"name": "threshold_max", "type": "money", "required": false},
    {"name": "steps", "type": "array(object)", "required": true,
     "description": "Each: {step_number, required_role, dual_control}."},
    {"name": "delegation_allowed", "type": "bool", "required": true}
  ],
  "freshness": "Read when a version or change is submitted and again at approval.",
  "fallback": "Without the policy service, DEP applies its local approval matrix in §9.2, based on method type and impact."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Ownership and rule |
|---|---|---|
| `DepreciationMethod` → `MethodVersion` | 1 : 0..n | A method has zero or more versions. Only one version may be Published for a given book type and jurisdiction window. |
| `MethodVersion` → `MethodParameter` | 1 : 1..n | Parameters are owned by the version and immutable after publication. |
| `MethodVersion` → `MethodConvention` | 1 : 1 | Every version has exactly one convention definition. |
| `MethodVersion` → `MethodFormula` | 1 : 0..1 | Required for `FORMULA`, forbidden otherwise. |
| `MethodVersion` → `MethodApplicability` | 1 : 1..n | Every version declares at least one applicability rule. |
| `MethodVersion` → `MethodJurisdiction` | 0..1 : 0..n | Required for `TAX` and jurisdiction-scoped versions; optional for global book methods. |
| `MethodVersion` → `MethodApproval` | 1 : 0..n | Approvals are evidence; a published version has at least one approval. |
| `MethodVersion` → `MethodChange` | 1 : 0..n | A change references the version it replaces and the version it introduces. |
| `MethodVersion` → `MethodTestCase` | 1 : 0..n | Test fixtures are version-scoped; a version may be published only with a passing regression run when policy requires it. |
| `MethodTestCase` → `MethodTestRun` | n : m | A run executes one or more cases and records actual outputs and variance. |
| `DepreciationCalculation` → `AssetDepreciationInput` | 1 : 1..n | One snapshot per asset in the calculation. |
| `DepreciationCalculation` → `DepreciationSchedule` | 1 : 1..n | One schedule per asset, component, or pool. |
| `DepreciationSchedule` → `ScheduleLine` | 1 : 1..n | Lines are ordered by period and line number. |
| `AssetDepreciationInput` → `ComponentAllocation` | 1 : 0..n | Components are snapshotted with the asset and expanded into component schedules. |
| `GroupPool` → `DepreciationSchedule` | 1 : 0..n | A pool produces a pool schedule and member allocation lines. |
| `MethodComparison` → `DepreciationCalculation` | 1 : 0..n | A comparison creates preview calculations that are not released. |
| `BookType` → `MethodVersion`, `DepreciationSchedule` | 1 : n | A book type scopes methods and schedules; it is never a ledger. |

Business rules that span relationships:

1. A method version never references an asset directly. Applicability references asset classes and
   jurisdictions; asset-specific choices are supplied by FAS.
2. A schedule always references exactly one method version and one book type. A book/tax pair is two
   schedules, never one schedule with two currencies or two methods.
3. A component schedule aggregates to its asset schedule; a pool schedule aggregates member lines
   but remains one schedule for the pool.
4. Deleting a published version or a released schedule is forbidden. Supersession creates a new
   record and preserves the old one.

### 2.4 State Machines and Lifecycles

#### 2.4.1 DEP-SM-001 — Method version lifecycle

| State | Meaning |
|---|---|
| `Draft` | The author is editing parameters, convention, formula binding, and applicability. No calculation may use it. |
| `InReview` | Submitted for review; content is locked to the submitted hash. |
| `Approved` | Approved and awaiting publication; effective dates are fixed. |
| `Published` | Usable for calculations whose business date falls in the effective window. Immutable. |
| `Superseded` | Replaced for future dates by a later published version; retained for history. |
| `Retired` | No longer usable and not replaced; retained for history. |
| `Withdrawn` | Removed before publication; retained as evidence. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit for review | Required parameters, convention, applicability, and formula contract complete; author identified | InReview | Content hash sealed; approval request raised |
| InReview | Review approve | Reviewer is not the author; review evidence recorded | Approved | Approval evidence stored; no calculation may use the version yet |
| InReview | Review reject | Reviewer decision recorded with reason | Draft | Content unlocked; rejection evidence retained |
| Approved | Publish | Effective window does not overlap another published version for the same book and jurisdiction; publisher is authorized; SoD satisfied | Published | `evt.dep.method.published`; method becomes resolvable |
| Approved | Withdraw | Publisher or author with authority; no calculation references it | Withdrawn | Version retained; no event |
| Published | Supersede | A later version is published for the same method scope with a later effective date | Superseded | `evt.dep.method.superseded`; old calculations keep the old version |
| Published | Retire | No active applicability and no future calculation requires it, or a replacement is published | Retired | Method becomes unavailable for new calculations; history retained |
| Superseded | Retire | Retention policy allows | Retired | No further use; history retained |

Terminal states are `Retired` and `Withdrawn` for a version. A published version is never edited;
a correction is a new version.

#### 2.4.2 DEP-SM-002 — Method change lifecycle

| State | Meaning |
|---|---|
| `Draft` | Change is being prepared with classification and impact. |
| `Submitted` | Change is awaiting approval; impact evidence is attached. |
| `Approved` | Change is approved for application from its effective date. |
| `Rejected` | Change will not be applied; retained as evidence. |
| `Applied` | Change has been applied to the method or asset set and has produced new schedules. |
| `Withdrawn` | Requester withdrew before approval. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | IAS 8 classification, treatment, effective date, and justification present | Submitted | Approval request raised; impact evidence frozen |
| Submitted | Approve | Approver authorized and not the requester; retrospective requires Controller and Financial Reporting Manager | Approved | `evt.dep.method.change_approved`; effective date confirmed |
| Submitted | Reject | Reason recorded | Rejected | No change applied |
| Approved | Apply | Effective date reached and affected assets exist | Applied | New method version or schedule version; prior schedules superseded, not edited |
| Draft, Submitted | Withdraw | Requester or delegate | Withdrawn | No effect |

#### 2.4.3 DEP-SM-003 — Calculation lifecycle

| State | Meaning |
|---|---|
| `Requested` | Request received with an idempotency key; inputs not yet validated. |
| `Validated` | Inputs, method resolution, applicability, and formula contract validated. |
| `Calculated` | Schedule or period amounts produced; exceptions recorded; not yet released to FAS. |
| `Released` | Validation passed and results are available to FAS for the run. |
| `Failed` | Calculation stopped by a blocking error; no released result. |
| `Cancelled` | Requester cancelled before release. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Requested | Validate | Request complete; asset snapshot available; method resolvable | Validated | Input hash computed; method version pinned |
| Validated | Calculate | Applicability and parameters pass; formula execution succeeds | Calculated | Schedule and lines stored as Provisional; exceptions recorded |
| Calculated | Release | No blocking exception; arithmetic invariants pass; actor authorized | Released | Schedules Released; `evt.dep.schedule.calculated`; FAS may consume |
| Calculated | Reject internally | Blocking exception or validation failure | Failed | Error code stored; no schedule Released |
| Requested, Validated | Cancel | Requester cancels | Cancelled | No schedule exists |
| Released | Supersede | A corrected calculation is released for the same asset and period | Released (old schedules Superseded) | Old schedules marked Superseded; both records retained |

#### 2.4.4 DEP-SM-004 — Schedule lifecycle

| State | Meaning |
|---|---|
| `Provisional` | Produced by a calculation but not released; may be recalculated freely. |
| `Released` | Validated and available to FAS; immutable. |
| `Superseded` | Replaced by a later released schedule; retained as evidence. |
| `Ended` | No future periods remain because the asset was disposed, retired, or fully depreciated. |
| `Cancelled` | Withdrawn before release. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Provisional | Release | Validation passed; no blocking exception | Released | Lines become posting basis for FAS |
| Provisional | Cancel | Requester or calculation failure | Cancelled | No FAS effect |
| Released | Supersede | A change or correction produces a new released schedule | Superseded | New schedule references `supersedes_schedule_id` |
| Released | End | Asset disposed, retired, or schedule fully depreciated | Ended | No further lines; FAS handles disposal accounting |
| Superseded | End | Retention event | Ended | Historical only |

### 2.5 Key Invariants

| ID | Invariant | Scope | Checked | Error |
|---|---|---|---|---|
| DEP-INV-001 | `SUM(ScheduleLine.depreciation_amount) = DepreciationSchedule.total_depreciation` | Every schedule | At release and on inquiry | DEP-E-024 |
| DEP-INV-002 | `DepreciationSchedule.total_depreciation <= DepreciationSchedule.depreciable_base` | Every schedule | At every calculation step | DEP-E-023 |
| DEP-INV-003 | `ScheduleLine.opening_carrying_amount - ScheduleLine.depreciation_amount = ScheduleLine.closing_carrying_amount` | Every line | At release | DEP-E-024 |
| DEP-INV-004 | `ScheduleLine.closing_carrying_amount >= DepreciationSchedule.residual_value` unless an approved `NEGATIVE` line exists | Every line | At release | DEP-E-021 |
| DEP-INV-005 | `DepreciationCalculation.input_hash` changes when any input, method version, or jurisdiction resolution changes | Every calculation | At calculation and on replay | DEP-E-025 |
| DEP-INV-006 | A `Published` method version is never modified; a content change creates a new version | Catalog | At publish and on update attempt | DEP-E-004 |
| DEP-INV-007 | No two `Published` versions of one method overlap in effective window for the same book type and jurisdiction scope | Catalog | At publish | DEP-E-005 |
| DEP-INV-008 | A calculation uses only a `Published` version effective on the calculation business date | Calculation | At validation | DEP-E-003 |
| DEP-INV-009 | Component schedules sum to the asset schedule cost, residual, and total depreciation | Component assets | At release | DEP-E-028 |
| DEP-INV-010 | Group pool allocations sum to the pool charge for each period | Group/composite | At release | DEP-E-030 |
| DEP-INV-011 | `composite_rate = reference_annual_depreciation / pool_cost` | Pool | At pool recalculation | DEP-E-030 |
| DEP-INV-012 | Every `TAX` book method version has a jurisdiction, source citation, and legal review date | Tax methods | At publish | DEP-E-016 |
| DEP-INV-013 | A mandatory local method cannot be replaced for its scope without an approved override | Jurisdiction methods | At resolution and publish | DEP-E-017 |
| DEP-INV-014 | The same actor does not author and approve one version; the same actor does not request and approve one change | Governance | At approval | DEP-E-026 |
| DEP-INV-015 | A schedule currency equals its book currency and its asset snapshot currency | Currency | At calculation | DEP-E-020 |
| DEP-INV-016 | Posted status and journal reference are never written by DEP; they are recorded only from FAS evidence | Posting boundary | On event consumption | DEP-E-027 |
| DEP-INV-017 | A released schedule for a period at or before FAS's last posted depreciation period is not changed prospectively | Period control | At change and release | DEP-E-019 |
| DEP-INV-018 | A formula method produces exactly the declared outputs; no undeclared output is accepted | Formula methods | At execution | DEP-E-013 |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Priorities
use MoSCoW. Rules, calculations, algorithms, errors, and interfaces referenced by an FR are defined
in this specification.

### 3.1 Method Catalog and Method Types

#### DEP-FR-001 — Define a depreciation method in the catalog

- **Priority:** Must
- **Actors:** Method Author, Configuration Specialist
- **Statement:** The module shall record a depreciation method with a unique business code, name,
  method type, catalog scope, owning legal entity when the scope is legal-entity-specific, default
  book type, and owner role, in status `Active` and without any effective parameters until a first
  version is created.
- **Preconditions:** The method type is one of the types listed in DEP-FR-002; the book type exists
  and is `Active`.
- **Trigger:** A business need for a new depreciation pattern.
- **Inputs:** Method code, name, description, method type, catalog scope, legal entity, default book
  type, owner role.
- **Outcome:** A `DepreciationMethod` exists with a generated `method_id`; no calculation can use it
  because it has no published version.
- **Rules:** DEP-BR-001, DEP-BR-002
- **Acceptance criteria:**
  1. Given an active `BOOK` book type, when a method `SL-60M` of type `STRAIGHT_LINE` is created with
     global scope, then the method exists in `Active` status and a calculation request for it fails
     with DEP-E-003 because no version is published.
  2. Given an existing global method code `SL-60M`, when another global method with the same code is
     created, then the module rejects it with DEP-E-001 and preserves the first method.
  3. Given catalog scope `LEGAL_ENTITY` and no legal entity, when the method is saved, then the
     module rejects it with DEP-E-006.

#### DEP-FR-002 — Support the required built-in method types

- **Priority:** Must
- **Actors:** Method Author, Fixed Asset Accountant, Tax Accountant
- **Statement:** The module shall support the method types `STRAIGHT_LINE`, `DECLINING_BALANCE`,
  `DOUBLE_DECLINING`, `SUM_OF_YEARS`, `UNITS_OF_PRODUCTION`, `TIERED`, `COMPOSITE`, `COMPONENT`,
  `GROUP`, `TAX`, and `FORMULA`, and shall apply the type-specific parameter set and calculation
  rule defined for each type.
- **Preconditions:** The method type is selected at method creation and is immutable thereafter.
- **Trigger:** Method definition or calculation request.
- **Outcome:** The correct parameter requirements and calculation algorithm apply; an incompatible
  parameter is rejected.
- **Rules:** DEP-BR-006, DEP-BR-007, DEP-BR-010, DEP-BR-011
- **Calculations:** DEP-CALC-002, DEP-CALC-008, DEP-CALC-010, DEP-CALC-011, DEP-CALC-012,
  DEP-CALC-013, DEP-CALC-022
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 12,000.00 USD, and 60 months, when a `STRAIGHT_LINE`
     version is published, then the monthly charge is 1,800.00 USD and the 2026 full-month charge
     from April is 16,200.00 USD.
  2. Given the same asset, when a `DECLINING_BALANCE` version with a 30% annual rate and monthly
     compounding is used, then the first monthly charge is 3,000.00 USD and the 2026 charge is
     24,451.74 USD; when a `DOUBLE_DECLINING` version with factor 2.00 and a 60-month life is used,
     then the first monthly charge is 4,000.00 USD.
  3. Given the same asset, when a `SUM_OF_YEARS` version with a 5-year life is used from January,
     then year 1 depreciation is 36,000.00 USD and year 2 is 28,800.00 USD.
  4. Given a `UNITS_OF_PRODUCTION` version with 300,000 expected units, when 24,000 units are used,
     then the charge is 8,640.00 USD.
  5. Given a `TIERED` version with a 0.40 rate for the first 10,000 units and 0.30 thereafter, when
     6,000 units are used in a period with no prior usage, then the charge is 2,400.00 USD.
  6. Given a `FORMULA` type without a bound formula contract, when the version is submitted, then
     the module rejects it with DEP-E-011.

#### DEP-FR-003 — Configure method applicability

- **Priority:** Must
- **Actors:** Method Author, Configuration Specialist, Fixed Asset Manager
- **Statement:** The module shall record one or more applicability rules for a method version that
  state asset classes, book type, jurisdiction codes, optional cost range, optional in-service date
  range, priority, and whether the rule is mandatory, and shall use only a version whose
  applicability rule matches the asset.
- **Preconditions:** The asset class identifiers are valid in FAS; jurisdiction codes use canonical
  codes or locally declared aliases.
- **Trigger:** Method version definition or asset calculation.
- **Outcome:** An asset is either covered by an applicable method version or rejected with a
  business error that names the unmet condition.
- **Rules:** DEP-BR-021, DEP-BR-022
- **Interfaces:** EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given a rule for class `COMPUTERS`, book `BOOK`, jurisdiction `AE`, and in-service dates from
     2025-01-01, when an `AE-DU` computer with an in-service date of 2026-04-18 is calculated, then
     the rule matches and the calculation proceeds.
  2. Given the same rule, when the asset class is `VEHICLES`, then the module rejects the calculation
     with DEP-E-035 and reports the class mismatch.
  3. Given a mandatory rule with priority 10 and a non-mandatory rule with priority 1 for the same
     class and jurisdiction, when an asset matches both, then the mandatory rule applies and the
     calculation records the mandatory rule identifier.
  4. Given a cost range of 0.00 to 50,000.00 USD, when an asset costing 60,000.00 USD is calculated,
     then the rule does not match.

#### DEP-FR-004 — Retire a depreciation method

- **Priority:** Must
- **Actors:** Method Approver, Configuration Specialist, Auditor
- **Statement:** The module shall allow a method to be retired only when it has no active
  applicability for future dates and no published version is required by an existing schedule, and
  shall preserve every version, approval, calculation, and schedule for history.
- **Preconditions:** The method is `Active`; a replacement method is identified when any future
  applicability exists.
- **Trigger:** Method end of life, replacement, or catalog cleanup.
- **Outcome:** The method is `Retired`; new calculations cannot resolve it; history remains readable.
- **Rules:** DEP-BR-002, DEP-BR-031, DEP-BR-040
- **Acceptance criteria:**
  1. Given a method with no applicability after 2026-12-31 and no released schedule after that date,
     when it is retired effective 2027-01-01, then the method status is `Retired` and a 2027
     calculation fails with DEP-E-002.
  2. Given a method used by a released schedule with future periods, when retirement is attempted
     without a replacement, then the module rejects it with DEP-E-031 and preserves the method.
  3. Given a retired method, when an auditor opens a 2025 calculation, then the calculation still
     shows the published version, content hash, and approval evidence.

### 3.2 Method Parameters and Conventions

#### DEP-FR-005 — Define typed method parameters with units and bounds

- **Priority:** Must
- **Actors:** Method Author, Method Reviewer, Auditor
- **Statement:** The module shall record each method parameter with a name, value type, serialized
  value, optional unit, optional minimum and maximum, whether it is required, and its default
  source, and shall reject a value whose type, unit, or bound is invalid.
- **Preconditions:** The parameter name is allowed for the method type; the method version is in
  `Draft` or `InReview`.
- **Trigger:** Method version authoring.
- **Outcome:** A complete, typed parameter set that is sealed when the version is submitted.
- **Rules:** DEP-BR-006, DEP-BR-007
- **Acceptance criteria:**
  1. Given a `DECLINING_RATE` parameter with type `PERCENT`, when the value `"0.30"` is recorded,
     then it is accepted and displayed as 30%.
  2. Given the same parameter, when `"1.30"` is recorded, then the module rejects it with DEP-E-006
     because a declining rate must be greater than 0 and less than 1.
  3. Given a required residual parameter that is absent, when the version is submitted, then the
     module rejects it with DEP-E-006 and identifies the missing parameter.

#### DEP-FR-006 — Configure useful life and residual value

- **Priority:** Must
- **Actors:** Method Author, Fixed Asset Accountant, Tax Accountant
- **Statement:** The module shall require a positive whole-month useful life and a residual value
  that is zero or positive and not greater than cost, shall support a residual expressed as a fixed
  amount or as a percentage of cost, and shall reject a life outside the asset class's configured
  range when a range exists.
- **Preconditions:** Cost and currency are known from the asset snapshot or calculator input.
- **Trigger:** Method parameter definition or asset-level parameter override.
- **Outcome:** A life and residual that produce a non-negative depreciable amount.
- **Rules:** DEP-BR-008, DEP-BR-009
- **Calculations:** DEP-CALC-001
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD and residual 12,000.00 USD, when a 60-month life is recorded, then
     the depreciable amount is 108,000.00 USD.
  2. Given cost 120,000.00 USD, when a residual of 130,000.00 USD is recorded, then the module rejects
     it with DEP-E-008 and no schedule can be produced.
  3. Given a class life range of 24 to 120 months, when a 12-month life is recorded for an asset of
     that class, then the module rejects it with DEP-E-007.
  4. Given a residual equal to cost, when a schedule is generated, then every period charge is zero
     and the schedule closes at the residual without an exception.

#### DEP-FR-007 — Configure the rate, factor, and switch-over rule

- **Priority:** Must
- **Actors:** Method Author, Fixed Asset Accountant
- **Statement:** The module shall support a declining-balance rate, a declining factor, and a
  switch-to-straight-line flag, shall require the rate or factor according to the method type, and
  shall switch a declining schedule to straight line over the remaining life at the first period in
  which the straight-line charge is greater than or equal to the declining charge.
- **Preconditions:** Method type is `DECLINING_BALANCE` or `DOUBLE_DECLINING`; the switch flag is
  permitted only for those types.
- **Trigger:** Method definition and each period calculation.
- **Outcome:** A declining schedule that either continues on the declining basis or switches once and
  does not switch back.
- **Rules:** DEP-BR-010, DEP-BR-011
- **Calculations:** DEP-CALC-008, DEP-CALC-009, DEP-CALC-010
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 12,000.00 USD, life 60 months, and a 30% annual rate, when
     the first period is calculated, then the charge is 3,000.00 USD; the 2026 charge is
     24,451.74 USD.
  2. Given the same asset with switch-over enabled, when period 29 and period 30 are compared, then
     period 29 uses the declining charge of 1,476.56 USD because it exceeds the straight-line charge
     of 1,470.70 USD, and period 30 switches to 1,470.51 USD because it exceeds the declining charge
     of 1,439.64 USD.
  3. Given the same asset with a 60-month life at 30%, when all periods are summed, then total
     depreciation is 108,000.00 USD and the closing carrying amount is 12,000.00 USD.
  4. Given a `SUM_OF_YEARS` method, when a switch-over flag is recorded, then the module rejects it
     with DEP-E-010.

#### DEP-FR-008 — Configure first-period and last-period conventions

- **Priority:** Must
- **Actors:** Method Author, Fixed Asset Accountant, Tax Accountant
- **Statement:** The module shall apply a configured first-period convention and a configured
  last-period convention from the set `FULL_MONTH`, `MID_MONTH`, `NEXT_MONTH`, `HALF_YEAR`,
  `ACTUAL_DAYS`, `FULL_PERIOD`, and `NONE`, and shall reject a convention combination that is
  incompatible with the proration basis.
- **Preconditions:** The fiscal calendar and the asset in-service date are known.
- **Trigger:** Schedule generation, period calculation, addition, disposal, or transfer.
- **Outcome:** A schedule whose first and last periods reflect the convention and whose total equals
  the depreciable amount.
- **Rules:** DEP-BR-012
- **Calculations:** DEP-CALC-003, DEP-CALC-004, DEP-CALC-005, DEP-CALC-006
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 12,000.00 USD, 60 months, in-service 2026-04-18, and
     `FULL_MONTH`, then the 2026 charge is 16,200.00 USD and the closing carrying amount at
     2026-12-31 is 103,800.00 USD.
  2. Given the same asset and `MID_MONTH`, then the April 2026 charge is 900.00 USD, the 2026 charge
     is 15,300.00 USD, and the closing carrying amount is 104,700.00 USD.
  3. Given the same asset and `NEXT_MONTH`, then depreciation starts in May 2026 and the 2026 charge
     is 14,400.00 USD.
  4. Given the same asset and `HALF_YEAR`, then the 2026 charge is 10,800.00 USD and the final year
     receives the remaining 10,800.00 USD.
  5. Given `ACTUAL_DAYS` with a calendar-day basis, when April 2026 has 30 days and the asset is in
     service from 2026-04-18, then the April charge is 780.00 USD and the 2026 charge is
     15,180.00 USD.
  6. Given a `FULL_PERIOD` convention with a `CALENDAR_DAYS` proration basis, when the version is
     submitted, then the module rejects it with DEP-E-006.

#### DEP-FR-009 — Apply proration to partial periods

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Calculation Operator
- **Statement:** The module shall calculate a proration factor for a period in which an asset is
  added, disposed, or transferred, using calendar days, a 30-day month, or fiscal months as
  configured, and shall apply that factor to the period charge without charging the same period
  twice.
- **Preconditions:** The event date and the period start and end dates are known.
- **Trigger:** Addition, disposal, transfer, or a period calculation that spans an event date.
- **Outcome:** A period line with a proration factor between 0 and 1 and a charge proportional to the
  factor.
- **Rules:** DEP-BR-026, DEP-BR-027
- **Calculations:** DEP-CALC-007
- **Acceptance criteria:**
  1. Given a 1,800.00 USD monthly charge, an in-service date of 2026-04-18, and a calendar-day
     basis, when April 2026 (30 days) is calculated, then the factor is 13/30 = 0.433333 and the
     charge is 780.00 USD.
  2. Given the same monthly charge and a disposal on 2026-09-14 under `FULL_MONTH`, then September
     receives no charge and April to August total 9,000.00 USD.
  3. Given the same disposal under `ACTUAL_DAYS`, then September receives 13/30 of the monthly charge
     and the 2026 total is 8,760.00 USD.
  4. Given a 1,800.00 USD charge and a transfer effective 2026-10-01, when October is calculated,
     then the full 1,800.00 USD is allocated to the receiving cost center and the sending cost center
     receives zero for October.

#### DEP-FR-010 — Configure caps, floors, maximum depreciation, and negative-depreciation policy

- **Priority:** Must
- **Actors:** Method Author, Controller, Tax Accountant
- **Statement:** The module shall support a per-period maximum depreciation, an absolute cap, an
  absolute floor, and a negative-depreciation policy of `BLOCK`, `ZERO`, or `ALLOW_WITH_APPROVAL`,
  shall apply the cap and floor without breaching the residual floor, and shall reject a
  configuration where the floor exceeds the cap.
- **Preconditions:** Cap, floor, and maximum amounts use the book currency; the life and residual are
  valid.
- **Trigger:** Method definition and each period calculation.
- **Outcome:** A charge within the configured bounds, with cap and floor application recorded on the
  line and exceptions raised when a bound prevents full depreciation.
- **Rules:** DEP-BR-013, DEP-BR-014, DEP-BR-015, DEP-BR-016
- **Calculations:** DEP-CALC-014, DEP-CALC-015, DEP-CALC-016
- **Acceptance criteria:**
  1. Given cost 10,000.00 USD, residual 1,000.00 USD, 36 months, and a maximum depreciation of
     200.00 USD per month, when the schedule is generated, then each line is 200.00 USD, total
     depreciation is 7,200.00 USD, and the module reports DEP-E-040 because 1,800.00 USD of the
     depreciable amount is unrecovered at the end of life.
  2. Given a computed charge of 60.00 USD, an opening carrying amount of 2,020.00 USD, and residual
     of 2,000.00 USD, then the charge is limited to 20.00 USD and the closing carrying amount equals
     the residual.
  3. Given a computed charge of 250.00 USD and a floor of 300.00 USD, then the charge is 300.00 USD
     and `floor_applied` is true.
  4. Given a residual increase that would produce a charge of −3,200.00 USD and a `BLOCK` policy,
     then the module rejects the change with DEP-E-018; with `ALLOW_WITH_APPROVAL` and approval, it
     produces a `NEGATIVE` line of −3,200.00 USD.
  5. Given a floor of 300.00 USD and a cap of 200.00 USD, when the version is submitted, then the
     module rejects it with DEP-E-006.

#### DEP-FR-011 — Configure rounding and residual assignment

- **Priority:** Must
- **Actors:** Method Author, Tax Accountant, Financial Reporting Manager
- **Statement:** The module shall round each schedule line to the book currency's minor units using
  the configured rounding mode, shall assign the rounding residual to the final line of the schedule
  so that the schedule total equals the depreciable amount, and shall never produce a negative zero
  or a line that breaches the residual floor.
- **Preconditions:** Currency minor units and rounding mode are known from the book type or MCR.
- **Trigger:** Every schedule generation.
- **Outcome:** Lines whose sum equals the depreciable amount exactly, with the final line carrying
  `line_type = ROUNDING` and the `rounding_adjustment` amount.
- **Rules:** DEP-BR-017, DEP-BR-039
- **Calculations:** DEP-CALC-017
- **Acceptance criteria:**
  1. Given a depreciable amount of 10,000.00 USD over 7 months, then the first six lines are
     1,428.57 USD each and the final line is 1,428.58 USD, so the total is 10,000.00 USD.
  2. Given 100.00 USD over 3 months, then the lines are 33.33, 33.33, and 33.34 USD.
  3. Given a book currency of KWD with 3 minor units, then a monthly charge of 1,000.000 KWD is
     stored with three decimals and no rounding adjustment is needed.
  4. Given a final computed line that would take accumulated depreciation above the depreciable
     amount, then the final line is reduced to the exact remaining amount and the rounding
     adjustment is negative.

### 3.3 Formula-Based Methods

#### DEP-FR-012 — Declare a formula method's inputs, outputs, and result types

- **Priority:** Must
- **Actors:** Method Author, Method Reviewer, Configuration Specialist
- **Statement:** The module shall require a formula method to declare every input with a name,
  type, unit, required flag, and local source, and every output with a name, type, unit, required
  flag, and optional valid range, and shall require `DEPRECIATION` as a mandatory money output.
- **Preconditions:** Method type is `FORMULA`; the declared sources are limited to `ASSET`,
  `METHOD_PARAMETER`, `PERIOD`, `USAGE`, `REVALUATION`, `IMPAIRMENT`, and `JURISDICTION`.
- **Trigger:** Formula method authoring.
- **Outcome:** A complete input/output contract that the CSL binding and every execution must
  satisfy.
- **Rules:** DEP-BR-006, DEP-BR-007
- **Interfaces:** EXT-DEP-CSL-01
- **Acceptance criteria:**
  1. Given declared inputs `COST` (money, `ASSET`), `RESIDUAL` (money, `ASSET`),
     `USEFUL_LIFE_MONTHS` (int, `ASSET`), `NBV_OPEN` (money, `ASSET`), and `PRORATION_FACTOR`
     (decimal, `PERIOD`), and declared output `DEPRECIATION` (money), when the contract is saved,
     then it is complete and can be bound to a script.
  2. Given a formula with no `DEPRECIATION` output, when it is submitted, then the module rejects it
     with DEP-E-011.
  3. Given an input with source `EXTERNAL_FILE`, when it is declared, then the module rejects it
     with DEP-E-006 because external I/O is not a permitted input source.
  4. Given an output `CLOSING_NBV` with a declared range of 0.00 to 1,000,000.00, when a script
     returns 1,200,000.00, then the module rejects the result with DEP-E-013.

#### DEP-FR-013 — Bind a formula method to a published CSL script version

- **Priority:** Must
- **Actors:** Method Author, Method Approver, Configuration Specialist
- **Statement:** The module shall bind a formula method version to exactly one published CSL script
  version in the `DEPRECIATION` domain, shall record the script code, version label, and content
  hash, and shall reject binding to a draft, retired, or non-depreciation script.
- **Preconditions:** CSL is available and the script version is `Published`.
- **Trigger:** Formula method version authoring or rebinding.
- **Outcome:** A `MethodFormula` in status `Bound` whose `script_version_id` and content hash are
  recorded on every calculation that uses it.
- **Rules:** DEP-BR-006
- **Interfaces:** EXT-DEP-CSL-01
- **Acceptance criteria:**
  1. Given a published script `DEP-ACCEL-150` version 3 in domain `DEPRECIATION`, when it is bound to
     a formula method version, then the binding records the script code, version label, content
     hash, and binding timestamp.
  2. Given a script version in `Draft`, when binding is attempted, then the module rejects it with
     DEP-E-012.
  3. Given a published script in domain `VAT`, when binding to a depreciation formula is attempted,
     then the module rejects it with DEP-E-012.
  4. Given a published formula method whose script is later superseded in CSL, when a new calculation
     is requested, then the method still uses the bound script version and the calculation records
     `SCRIPT_REVIEW_REQUIRED` as a non-blocking exception.

#### DEP-FR-014 — Validate formula determinism and output contract

- **Priority:** Must
- **Actors:** Method Reviewer, Auditor
- **Statement:** The module shall execute a formula method against its declared contract and test
  fixtures, shall require identical outputs and an identical execution hash for identical inputs,
  shall reject any attempted external I/O, clock, random, or undeclared data access, and shall
  normalize accepted outputs to the book currency.
- **Preconditions:** The formula is bound; test fixtures exist.
- **Trigger:** Formula validation, publication, and every execution.
- **Outcome:** A validated formula that is deterministic and produces only declared outputs.
- **Rules:** DEP-BR-006, DEP-BR-007
- **Calculations:** DEP-CALC-017
- **Interfaces:** EXT-DEP-CSL-01
- **Acceptance criteria:**
  1. Given the same fixture inputs, method version, and script version, when the formula is executed
     twice, then both executions return the same `DEPRECIATION` amount and the same execution hash.
  2. Given a script that reads the current system time, when validation runs, then the module
     rejects the script with DEP-E-014 and records the disallowed operation.
  3. Given a script that returns `DEPRECIATION` as `1200.004` for a two-decimal currency, when the
     result is normalized, then it is rounded to 1,200.00 and the normalization is recorded.
  4. Given a script that returns an undeclared output `BONUS`, when execution completes, then the
     module rejects the result with DEP-E-013 and does not create a schedule line.

#### DEP-FR-015 — Handle formula execution failure and fallback

- **Priority:** Must
- **Actors:** Calculation Operator, Fixed Asset Accountant, Controller
- **Statement:** The module shall stop the calculation with a business error when a formula
  execution fails and no fallback is configured, or shall use the configured non-formula fallback
  method version and record a `FORMULA_FALLBACK` exception when fallback is configured, and shall
  never produce a partial schedule from a failed formula.
- **Preconditions:** The formula binding has a failure policy; a fallback version, when configured,
  is published and is not a formula method.
- **Trigger:** Formula execution error, timeout, contract violation, or unavailable CSL.
- **Outcome:** A failed calculation with an error code, or a complete fallback schedule with an
  exception and both method identifiers recorded.
- **Rules:** DEP-BR-006
- **Interfaces:** EXT-DEP-CSL-01
- **Acceptance criteria:**
  1. Given `BLOCK_CALCULATION` and a CSL execution error, when the calculation runs, then the
     calculation status is `Failed` with DEP-E-013, no schedule is released, and FAS receives no
     amount.
  2. Given `USE_CONFIGURED_FALLBACK` with a published straight-line fallback, when the formula
     fails, then the schedule is produced by the fallback version, the calculation records both
     method versions, and a `FORMULA_FALLBACK` exception is raised.
  3. Given a formula that fails on period 13 of a 60-period schedule, then no lines after the
     failure are stored and the schedule is not released.
  4. Given CSL unavailable in a deployment where only built-in methods are used, then no formula
     method can be published and built-in calculations continue without error.

### 3.4 Jurisdiction and Tax Methods

#### DEP-FR-016 — Register a jurisdiction-specific method with source and effective dates

- **Priority:** Must
- **Actors:** Tax Accountant, Jurisdiction Reviewer, Controller
- **Statement:** The module shall record a jurisdiction-specific method with country code,
  optional subdivision or free-zone code, book type, mandatory flag, source citation, legal review
  date, review due date, effective window, and optional override justification, and shall reject a
  tax or statutory method that lacks source evidence.
- **Preconditions:** The book type requires a jurisdiction, or the method author explicitly scopes
  the method to a jurisdiction.
- **Trigger:** Tax or local method definition.
- **Outcome:** A `MethodJurisdiction` record that makes the method resolvable only inside its
  jurisdiction and effective window.
- **Rules:** DEP-BR-019, DEP-BR-020
- **Interfaces:** EXT-DEP-JUR-01
- **Acceptance criteria:**
  1. Given a tax method for `AE-DU`, book `TAX`, effective 2025-01-01, with a source citation and a
     legal review date, when it is published, then it is resolvable for an `AE-DU` asset and not for
     an `SA-01` asset.
  2. Given a `TAX` method with no source citation, when publication is attempted, then the module
     rejects it with DEP-E-016.
  3. Given a second method for the same jurisdiction, book, and effective window, when publication is
     attempted, then the module rejects it with DEP-E-005.
  4. Given a legal review older than the configured review validity, when publication is attempted,
     then the module requires a new review before publication.

#### DEP-FR-017 — Resolve the applicable method by jurisdiction, book, and date

- **Priority:** Must
- **Actors:** Calculation Operator, Tax Accountant, Fixed Asset Accountant
- **Statement:** The module shall resolve the applicable method version using this order: an
  explicit asset-level method assignment, then an asset-class applicability rule, then the most
  specific jurisdiction rule for the book and date, then parent jurisdiction inheritance, then the
  global fallback, and shall record the resolution path and evidence.
- **Preconditions:** The asset snapshot contains jurisdiction and book type; at least one method
  version is published.
- **Trigger:** Schedule, period, or preview calculation.
- **Outcome:** Exactly one method version per asset and book, with a recorded resolution path; if no
  version resolves, the calculation fails.
- **Rules:** DEP-BR-021, DEP-BR-022
- **Algorithms:** DEP-ALG-001
- **Interfaces:** EXT-DEP-FAS-02, EXT-DEP-JUR-01
- **Acceptance criteria:**
  1. Given an asset in `AE-DU` and two published methods, one scoped to `AE` and one to `AE-DU`,
     when the method is resolved, then the `AE-DU` method applies and the path records
     `AE-DU → AE`.
  2. Given an asset with an explicit method assignment in FAS and a different class default, when the
     method is resolved, then the explicit assignment applies.
  3. Given version 1 effective 2025-01-01 to 2026-12-31 and version 2 effective 2027-01-01, when a
     2026-06-30 calculation runs, then version 1 applies; a 2027-01-15 calculation uses version 2.
  4. Given a jurisdiction with no published method and no global fallback, when resolution runs,
     then the module fails with DEP-E-015 and names the jurisdiction and book type.

#### DEP-FR-018 — Enforce mandatory local and tax methods

- **Priority:** Must
- **Actors:** Controller, Tax Accountant, Jurisdiction Reviewer
- **Statement:** The module shall prevent a mandatory local or tax method from being replaced for
  its scope unless an override is approved with justification, source, and effective dates, and
  shall record the override on every calculation that uses it.
- **Preconditions:** The method jurisdiction record has `mandatory = true`.
- **Trigger:** Method resolution, method publication, or override request.
- **Outcome:** The mandatory method applies by default; an approved override is used only within its
  approved window and is reported.
- **Rules:** DEP-BR-019, DEP-BR-020
- **Interfaces:** EXT-DEP-JUR-01
- **Acceptance criteria:**
  1. Given a mandatory `AE` tax method for book `TAX`, when an asset-level override to a different
     tax method is requested without approval, then the module rejects it with DEP-E-017.
  2. Given the same request with Controller and Tax Reviewer approval, a justification, and a source,
     when resolution runs, then the override method applies and the calculation records the override
     identifier and approvals.
  3. Given a mandatory method that is still in force, when retirement is attempted, then the module
     rejects it with DEP-E-031.
  4. Given an override effective 2027-01-01, when a 2026 calculation runs, then the mandatory method
     applies and the override is not used.

#### DEP-FR-019 — Maintain book and tax method sets in parallel

- **Priority:** Must
- **Actors:** Tax Accountant, Fixed Asset Accountant, Financial Reporting Manager
- **Statement:** The module shall calculate and store book and tax schedules independently for the
  same asset, shall not let a tax method change the book schedule or a book method change the tax
  schedule, and shall report the difference between the two for reconciliation.
- **Preconditions:** The asset has at least one book type pair; both method sets are published.
- **Trigger:** Calculation request for a book type, or a book-versus-tax comparison report.
- **Outcome:** Two schedules with separate method versions, lives, residuals, currencies if the books
  differ, totals, and accumulated amounts.
- **Rules:** DEP-BR-018, DEP-BR-039
- **Calculations:** DEP-CALC-024
- **Acceptance criteria:**
  1. Given cost 240,000.00 AED, book life 60 months, and tax life 240 months, both starting
     2026-04-01 with `FULL_MONTH`, when both schedules are calculated for 2026, then the book charge
     is 36,000.00 AED (9 × 4,000.00), the tax charge is 9,000.00 AED (9 × 1,000.00), and the
     difference is 27,000.00 AED.
  2. Given a later tax life change from 240 to 120 months, when the tax schedule is recalculated,
     then the book schedule's method version, lines, and totals do not change.
  3. Given a book revaluation, when the book schedule is recalculated, then the tax schedule is
     unchanged and the book-versus-tax report shows the new difference.

### 3.5 Versioning, Change, and Approval

#### DEP-FR-020 — Create a method version with effective dates

- **Priority:** Must
- **Actors:** Method Author, Configuration Specialist
- **Statement:** The module shall create a method version with a consecutive version number, a
  mandatory effective-from date, an optional effective-to date, a book type, a jurisdiction scope,
  an optional base version, and a change reason, and shall prevent an effective window that overlaps
  a published version of the same method scope.
- **Preconditions:** The method exists; the base version, when supplied, belongs to the same method.
- **Trigger:** New method definition, method change, or rollback.
- **Outcome:** A version in `Draft` with a unique version number and a content hash when submitted.
- **Rules:** DEP-BR-003, DEP-BR-004, DEP-BR-005
- **Acceptance criteria:**
  1. Given a method with version 1 published from 2025-01-01, when version 2 is created effective
     2027-01-01, then version 2 is `Draft` and version 1's effective-to date becomes 2026-12-31 when
     version 2 is published.
  2. Given version 2 with an effective-from date of 2026-06-01 that overlaps version 1's open
     window, when publication is attempted, then the module rejects it with DEP-E-005.
  3. Given a version created with no base version for an existing method, when saved, then the module
     accepts it and records a null base version.
  4. Given a method version for book `TAX`, when it is created without a jurisdiction scope, then the
     module rejects it with DEP-E-006.

#### DEP-FR-021 — Submit and review a method version

- **Priority:** Must
- **Actors:** Method Author, Method Reviewer
- **Statement:** The module shall seal a submitted method version's content hash, require a reviewer
  who is not the author, and return a rejected version to `Draft` with the rejection reason while
  retaining the review evidence.
- **Preconditions:** Required parameters, convention, applicability, and formula binding are
  complete; at least one reviewer role is configured.
- **Trigger:** Submission for review or review decision.
- **Outcome:** A version in `InReview` or a reviewed version with immutable evidence.
- **Rules:** DEP-BR-034
- **Acceptance criteria:**
  1. Given a complete version authored by actor A, when actor A submits and attempts to review it,
     then the module rejects the review with DEP-E-026.
  2. Given the same version, when actor B reviews and approves it, then the version is `Approved` and
     the review evidence records actor B, role, timestamp, and content hash.
  3. Given a version in `InReview`, when a parameter is edited without withdrawing, then the module
     rejects the edit with DEP-E-004 because the content hash is sealed.
  4. Given a reviewer rejection with a reason, then the version returns to `Draft`, the reason is
     retained, and the version can be resubmitted with a new content hash.

#### DEP-FR-022 — Approve and publish a method version

- **Priority:** Must
- **Actors:** Method Approver, Method Publisher, Controller
- **Statement:** The module shall require the configured approval steps, prevent the author from
  approving, publish only an `Approved` version whose effective window is valid, and emit
  `evt.dep.method.published` with the method, version, book, jurisdiction, and effective dates.
- **Preconditions:** All required approvals exist; the publisher is authorized; the version has no
  blocking validation finding.
- **Trigger:** Approval completion and publication decision.
- **Outcome:** A `Published`, immutable version that calculations can resolve.
- **Rules:** DEP-BR-002, DEP-BR-034, DEP-BR-035
- **Interfaces:** EXT-DEP-FAS-01
- **Acceptance criteria:**
  1. Given an approved version with two required approval steps, when the publisher publishes it
     effective 2026-07-01, then the version is `Published`, the event payload contains
     `effective_from = 2026-07-01`, and a 2026-07-15 calculation resolves it.
  2. Given an approved version whose effective date precedes the last posted depreciation period of
     an affected asset, when publication is attempted without retrospective authority, then the
     module rejects it with DEP-E-019.
  3. Given a version approved by the same actor who authored it where dual control is required, then
     the module rejects publication with DEP-E-026.
  4. Given a published version, when any business field is edited, then the module rejects the edit
     with DEP-E-004.

#### DEP-FR-023 — Supersede, roll back, or retire a method version

- **Priority:** Must
- **Actors:** Method Approver, Method Publisher, Controller, Auditor
- **Statement:** The module shall supersede a published version when a later version is published
  for the same scope, shall implement rollback by publishing a new version whose content restores a
  prior version, and shall never delete a published version or modify a released schedule during
  rollback.
- **Preconditions:** The replacement or restored version exists and is approved.
- **Trigger:** New version publication, defect correction, or method retirement.
- **Outcome:** A superseded or retired version retained for history; future calculations use the new
  version; existing released schedules remain unchanged.
- **Rules:** DEP-BR-002, DEP-BR-003, DEP-BR-031
- **Acceptance criteria:**
  1. Given version 2 published effective 2027-01-01, when it is published, then version 1 becomes
     `Superseded` with `superseded_by_version_id` pointing to version 2 and remains readable.
  2. Given version 4 with a defective rate, when a rollback to the content of version 2 is approved,
     then a new version 5 is published with version 2's content, version 4 becomes `Superseded`, and
     a calculation effective after the rollback uses version 5.
  3. Given a released schedule calculated under version 3, when version 3 is superseded, then the
     schedule still shows version 3, its content hash, and its original amounts.
  4. Given a version referenced by a released schedule, when deletion is attempted, then the module
     rejects it with DEP-E-004.

#### DEP-FR-024 — Change useful life, residual, or method prospectively

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Controller, Financial Reporting Manager
- **Statement:** The module shall apply a change in useful life, residual value, or depreciation
  method from an effective date by allocating the remaining depreciable carrying amount over the
  remaining life, without changing any period at or before the last posted depreciation period.
- **Preconditions:** The change is approved; the effective date is after the last posted depreciation
  period; the asset is active.
- **Trigger:** Approved asset-level or method-level change.
- **Outcome:** A new schedule version whose prior periods equal the prior released schedule and whose
  future periods use the new basis.
- **Rules:** DEP-BR-031, DEP-BR-005
- **Calculations:** DEP-CALC-020
- **Interfaces:** EXT-DEP-FAS-01
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 0.00 USD, 60-month life, 24 months depreciated at
     2,000.00 USD (48,000.00 USD accumulated), and a new total life of 40 months effective from
     month 25, then the remaining 72,000.00 USD is charged at 4,500.00 USD per month for 16 months
     and the prior 48,000.00 USD is unchanged.
  2. Given the same asset and a change effective two months before the last posted period, then the
     module rejects it with DEP-E-019 unless retrospective authority is present.
  3. Given a method change from declining balance to straight line at month 25, then the opening
     carrying amount at the effective date is the new basis and no prior period is restated.
  4. Given a change to a residual of 24,000.00 USD at month 25 from an accumulated 43,200.00 USD and
     an opening carrying amount of 76,800.00 USD, then the remaining charge is 1,466.67 USD per
     month over 36 months, with the final line adjusted by rounding.

#### DEP-FR-025 — Apply IAS 8 change-in-estimate treatment

- **Priority:** Must
- **Actors:** Financial Reporting Manager, Controller, Fixed Asset Accountant
- **Statement:** The module shall classify a change in useful life, residual value, or expected
  consumption pattern as a change in accounting estimate, apply it prospectively, record the
  classification and rationale, and prohibit retrospective restatement of prior periods for that
  classification.
- **Preconditions:** The change is supported by new information about the asset's expected use or
  residual value.
- **Trigger:** Annual review, impairment review, or a documented change in expected use.
- **Outcome:** A change record with `ias8_classification = CHANGE_IN_ESTIMATE` and
  `treatment = PROSPECTIVE`; prior periods unchanged.
- **Rules:** DEP-BR-031, DEP-BR-032
- **Calculations:** DEP-CALC-020
- **Acceptance criteria:**
  1. Given a residual change from 12,000.00 to 24,000.00 USD effective at month 25 with 36 months
     remaining, when classified as a change in estimate, then only the future schedule changes and
     the first new line is 1,466.67 USD.
  2. Given the same change requested with `treatment = RETROSPECTIVE`, then the module rejects it
     with DEP-E-006.
  3. Given a change in estimate whose effect on the current period is 25,000.00 USD and a dual
     control threshold of 20,000.00 USD, then the module requires a second approver.
  4. Given an approved change, when the change register is reported, then it shows the old and new
     life or residual, the effective date, the classification, the approver, and the impact.

#### DEP-FR-026 — Produce retrospective restatement output for error correction

- **Priority:** Should
- **Actors:** Controller, Financial Reporting Manager, Auditor
- **Statement:** The module shall, only for an approved correction of a prior-period error,
  produce a restated schedule that recalculates prior periods on the corrected basis, label every
  affected line `RETROSPECTIVE`, report the cumulative correction by period, and leave the original
  released schedule and all FAS data unchanged.
- **Preconditions:** Classification is `PRIOR_PERIOD_ERROR`; Controller and Financial Reporting
  Manager approvals exist; materiality assessment is recorded.
- **Trigger:** Discovery of a depreciation error in a prior period.
- **Outcome:** A restatement output schedule with original and restated amounts, a correction total,
  and a clear instruction that posting is an FAS and GNL decision.
- **Rules:** DEP-BR-032
- **Calculations:** DEP-CALC-021
- **Interfaces:** EXT-DEP-FAS-01
- **Acceptance criteria:**
  1. Given a 60-month life used for 24 months where the correct life was 48 months, cost
     120,000.00 USD, and residual 12,000.00 USD, when the restatement is produced, then the corrected
     monthly charge is 2,250.00 USD, the corrected 24-month accumulated depreciation is 54,000.00 USD,
     the recorded accumulated was 43,200.00 USD, and the correction is 10,800.00 USD.
  2. Given the same restatement, when it is released, then the original released schedule remains
     `Released` and unchanged, and the restatement output is a separate record marked `RESTATEMENT`
     with the approval identifiers.
  3. Given a requested retrospective restatement classified as `CHANGE_IN_ESTIMATE`, then the module
     rejects it with DEP-E-006.
  4. Given a restatement output, when FAS queries the posting basis, then the output carries amounts
     and periods only, with no journal, account, or posting instruction.

### 3.6 Depreciation Calculation Service

#### DEP-FR-027 — Generate a full depreciation schedule

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Calculation Operator
- **Statement:** The module shall generate a complete period-by-period schedule for one asset,
  component, or pool from its in-service date to the end of its useful life, using the resolved
  method version, applying the convention, residual floor, cap, floor, and rounding rules, and shall
  produce the same schedule and input hash for the same inputs.
- **Preconditions:** The asset snapshot is valid; a published method version resolves; the asset
  status permits depreciation.
- **Trigger:** Schedule request, preview, or period calculation.
- **Inputs:** Asset snapshot, method version, book type, period range, calculation options.
- **Outcome:** A `DepreciationSchedule` with ordered lines, totals, closing carrying amount, input
  hash, and any exceptions.
- **Rules:** DEP-BR-015, DEP-BR-016, DEP-BR-017, DEP-BR-036
- **Algorithms:** DEP-ALG-002, DEP-ALG-003, DEP-ALG-004, DEP-ALG-005
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 12,000.00 USD, 60 months, in-service 2026-04-18, and
     `FULL_MONTH`, when the schedule is generated, then it has 60 lines, the 2026 charge is
     16,200.00 USD, the total is 108,000.00 USD, and the closing carrying amount is 12,000.00 USD.
  2. Given the same request submitted twice with the same `request_id` and content, then the second
     response returns the same `calculation_id`, `schedule_id`, and `input_hash` without producing a
     second schedule.
  3. Given the same request with a changed residual of 18,000.00 USD under the same `request_id`,
     then the module rejects it with DEP-E-025.
  4. Given a schedule whose asset is `HeldForSale` from 2026-10-01, when the schedule is generated,
     then no line after 2026-09-30 carries a charge.

#### DEP-FR-028 — Calculate period depreciation for a depreciation run

- **Priority:** Must
- **Actors:** Calculation Operator, Fixed Asset Accountant
- **Statement:** The module shall calculate one period's depreciation for every asset in a run
  scope, using each asset's resolved method version, and shall return per-asset amounts, the run
  total, exceptions, and the evidence needed by FAS to build its posting, without posting anything
  itself.
- **Preconditions:** The run period is open for calculation; every asset has a released schedule or
  can be calculated from its snapshot.
- **Trigger:** FAS requests a period charge for a run.
- **Inputs:** Run scope, period, book type, asset snapshots, usage for the period.
- **Outcome:** A calculation with one result per asset and a run total; failed assets are reported
  separately and never silently omitted.
- **Rules:** DEP-BR-036, DEP-BR-038
- **Algorithms:** DEP-ALG-007
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given three assets with period charges of 1,800.00, 1,300.00, and 900.00 USD, when the run is
     calculated, then the response contains three results and a total of 4,000.00 USD.
  2. Given one asset without an applicable method version, when the run is calculated, then the
     other two assets are calculated, the failed asset is reported with DEP-E-035, and the run total
     excludes the failed asset and is marked incomplete.
  3. Given a period at or before the last posted depreciation period of an asset, when the run is
     requested, then the asset is rejected with DEP-E-019 and no duplicate charge is produced.
  4. Given a successful run calculation, when FAS queries the result, then no journal identifier,
     account code, or account purpose exists in the response.

#### DEP-FR-029 — Handle additions, disposals, and transfers in a period

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Calculation Operator
- **Statement:** The module shall apply the convention to determine the first and last depreciable
  period of an asset, shall stop depreciation at a disposal or retirement date, and shall split a
  transfer's period charge between the sending and receiving cost centers without changing the
  total.
- **Preconditions:** The event effective date and the asset snapshot are known; the event is within
  or after the schedule start.
- **Trigger:** Addition, disposal, retirement, or transfer event, or a period calculation containing
  one.
- **Outcome:** Period lines with the correct proration factor, no charge after disposal, and a
  cost-center split that sums to the line amount.
- **Rules:** DEP-BR-026, DEP-BR-027
- **Calculations:** DEP-CALC-003, DEP-CALC-004, DEP-CALC-005, DEP-CALC-007
- **Interfaces:** EXT-DEP-FAS-02, EXT-DEP-FAS-01
- **Acceptance criteria:**
  1. Given the 1,800.00 USD monthly asset disposed on 2026-09-14 under `FULL_MONTH`, when the 2026
     schedule is generated, then April to August total 9,000.00 USD and September to December are
     zero.
  2. Given the same asset disposed on 2026-09-14 under `ACTUAL_DAYS`, then the 2026 charge is
     8,760.00 USD, including 780.00 USD for 1–13 September.
  3. Given a transfer from cost center CC-100 to CC-200 effective 2026-10-01, when October is
     calculated, then CC-200 receives 1,800.00 USD and CC-100 receives 0.00 USD.
  4. Given a disposal before the first depreciation period, when the schedule is generated, then the
     schedule has no depreciation lines and the module records `DISPOSED_BEFORE_SERVICE` as an
     exception.

#### DEP-FR-030 — Reflect revaluation and impairment in future depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Controller, Financial Reporting Manager
- **Statement:** The module shall recalculate future depreciation from the effective date of a
  revaluation or impairment using the revised carrying amount, the revised remaining life supplied
  by FAS, and the residual value, without changing prior periods, and shall cease depreciation from
  the date an asset is classified as held for sale.
- **Preconditions:** FAS has recognized the revaluation, impairment, impairment reversal, or
  held-for-sale classification and supplied the effective date and revised carrying amount.
- **Trigger:** Revaluation, impairment, impairment reversal, or held-for-sale event.
- **Outcome:** A new schedule version with future lines based on the revised amount; prior lines
  unchanged; held-for-sale future charges zero.
- **Rules:** DEP-BR-023, DEP-BR-024, DEP-BR-025
- **Calculations:** DEP-CALC-018, DEP-CALC-019
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02, `evt.fas.asset.impaired`
- **Acceptance criteria:**
  1. Given an asset with cost 120,000.00 USD, residual 12,000.00 USD, accumulated depreciation
     43,200.00 USD at 2027-12-31, and an impairment of 18,000.00 USD effective 2028-01-01, when the
     schedule is recalculated, then the revised carrying amount is 58,800.00 USD and the future
     monthly charge over 36 months is 1,300.00 USD.
  2. Given the same asset and a revaluation increase of 21,600.00 USD instead of an impairment, then
     the revised carrying amount is 98,400.00 USD and the future monthly charge is 2,400.00 USD.
  3. Given an impairment that reduces the carrying amount below residual value, then the future
     charge is zero and DEP-E-021 is raised until the carrying amount is above residual again.
  4. Given a held-for-sale classification effective 2026-10-01, when the 2026 schedule is generated,
     then the charge from October onward is zero and the reason is recorded as
     `HELD_FOR_SALE_CEASES_DEPRECIATION`.

#### DEP-FR-031 — Calculate units-of-production and usage-based charges

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Calculation Operator
- **Statement:** The module shall calculate a units-of-production charge as units used in the period
  multiplied by the depreciable amount per expected unit, shall support a tiered rate by cumulative
  usage band, shall produce zero depreciation for zero usage, and shall cap the charge at the
  remaining depreciable amount.
- **Preconditions:** Total expected units and period usage are present in the asset snapshot; total
  expected units are greater than zero.
- **Trigger:** Period calculation with usage data.
- **Outcome:** A usage-based charge with units recorded; an over-run is capped and reported.
- **Rules:** DEP-BR-030
- **Calculations:** DEP-CALC-012, DEP-CALC-013
- **Interfaces:** EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given cost 120,000.00 USD, residual 12,000.00 USD, and 300,000 expected units, when 24,000
     units are used in a period, then the charge is 8,640.00 USD.
  2. Given 80,000, 90,000, 70,000, and 60,000 units in four successive years, then the charges are
     28,800.00, 32,400.00, 25,200.00, and 21,600.00 USD and the total is 108,000.00 USD.
  3. Given zero units in a period, then the charge is 0.00 USD and the schedule continues.
  4. Given a remaining depreciable amount of 7,200.00 USD and usage of 25,000 units, then the charge
     is capped at 7,200.00 USD and DEP-E-022 is raised.
  5. Given a tiered method with 0.40 for the first 10,000 units and 0.30 from 10,001 to 25,000, when
     6,000 units are used in period 1 and 6,000 in period 2, then the charges are 2,400.00 and
     2,200.00 USD.

#### DEP-FR-032 — Enforce the residual floor, cap, floor, and maximum depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Auditor
- **Statement:** The module shall limit every charge so that accumulated depreciation never exceeds
  the depreciable amount and the closing carrying amount never falls below residual value, shall
  apply the configured cap and floor in that order, and shall report when a cap or floor prevents
  full depreciation by the end of life.
- **Preconditions:** Residual, cap, floor, and maximum depreciation are valid and in the book
  currency.
- **Trigger:** Every schedule line and every period calculation.
- **Outcome:** A charge within all limits, with `cap_applied`, `floor_applied`, and exception codes
  recorded; no negative carrying amount below residual.
- **Rules:** DEP-BR-013, DEP-BR-014, DEP-BR-015, DEP-BR-016
- **Calculations:** DEP-CALC-014, DEP-CALC-015, DEP-CALC-016
- **Acceptance criteria:**
  1. Given an opening carrying amount of 2,020.00 USD, residual of 2,000.00 USD, and a computed
     charge of 60.00 USD, then the charge is 20.00 USD and the closing carrying amount is
     2,000.00 USD.
  2. Given cost 10,000.00 USD, residual 1,000.00 USD, 36 months, and a maximum depreciation of
     200.00 USD per month, then the schedule total is 7,200.00 USD and DEP-E-040 is raised because
     1,800.00 USD is unrecovered at the end of life.
  3. Given a computed charge of 250.00 USD and a period floor of 300.00 USD, then the line is
     300.00 USD and `floor_applied` is true.
  4. Given a residual increase that produces a −3,200.00 USD charge under a `ZERO` policy, then the
     line is 0.00 USD and DEP-E-021 is raised without a negative amount.

#### DEP-FR-033 — Calculate component, group, and composite depreciation

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Financial Reporting Manager
- **Statement:** The module shall calculate separate component schedules that sum to the asset
  schedule, shall calculate a group or composite pool at a pool rate and allocate the pool charge to
  members on the configured basis, and shall report the retirement basis when a member leaves a
  pool.
- **Preconditions:** Component costs and lives reconcile to the asset; pool members share a book,
  currency, and class; the pool rate is derived from member reference charges.
- **Trigger:** Component asset schedule, group calculation, pool recalculation, or member
  retirement.
- **Outcome:** Component schedules with an asset total; a pool schedule with member allocations that
  sum to the pool charge; a retirement basis amount for FAS.
- **Rules:** DEP-BR-028, DEP-BR-029
- **Calculations:** DEP-CALC-022, DEP-CALC-023
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given an asset with components of 960,000.00 AED over 480 months, 120,000.00 AED over
     240 months, and 120,000.00 AED over 120 months, when the component schedules are generated, then
     the monthly charges are 2,000.00, 500.00, and 1,000.00 AED, the asset total is 3,500.00 AED, and
     the component costs sum to 1,200,000.00 AED.
  2. Given a pool of asset A (cost 60,000.00, 60-month reference life) and asset B (cost 40,000.00,
     40-month reference life), when the composite rate is calculated, then the pool annual reference
     depreciation is 24,000.00, the composite rate is 24.00%, and the monthly pool charge is
     2,000.00.
  3. Given the same pool and an allocation basis of `COST`, when the monthly pool charge is
     allocated, then A receives 1,200.00 and B receives 800.00.
  4. Given asset A retired after 24 months with proceeds of 30,000.00, then DEP reports accumulated
     depreciation of 28,800.00 and a retirement basis of 31,200.00 before proceeds, and FAS determines
     the gain or loss.
  5. Given component costs that do not sum to the asset cost, when the schedule is requested, then
     the module rejects it with DEP-E-028.

#### DEP-FR-034 — Calculate book and tax schedules in parallel

- **Priority:** Must
- **Actors:** Tax Accountant, Fixed Asset Accountant
- **Statement:** The module shall calculate a book schedule and one or more tax schedules for the
  same asset without sharing method versions, lives, residuals, or accumulated amounts, and shall
  provide the book-versus-tax difference by period.
- **Preconditions:** Each book type has its own published method version; the asset exists in each
  book.
- **Trigger:** Parallel calculation request or tax book period calculation.
- **Outcome:** Independent schedules and a difference report; no tax amount appears in the book
  schedule or the reverse.
- **Rules:** DEP-BR-018
- **Calculations:** DEP-CALC-024
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given cost 240,000.00 AED, book life 60 months, tax life 240 months, and a common start of
     2026-04-01, when both 2026 schedules are calculated, then the book charge is 36,000.00 AED, the
     tax charge is 9,000.00 AED, and the difference is 27,000.00 AED.
  2. Given a tax method change effective 2027-01-01, when the 2027 tax schedule is calculated, then
     the book schedule remains on its original version and amounts.
  3. Given a book revaluation, when the book schedule is recalculated, then the tax schedule remains
     unchanged and the difference report shows the new basis.
  4. Given a tax method that requires a jurisdiction but has none, then the tax calculation is
     rejected with DEP-E-015 and the book calculation is unaffected.

### 3.7 Validation and Calculation Controls

#### DEP-FR-035 — Validate method completeness and parameter consistency

- **Priority:** Must
- **Actors:** Method Reviewer, Method Author, Auditor
- **Statement:** The module shall validate, before a method version can be approved, that every
  required parameter is present and within bounds, that the convention and proration basis are
  compatible, that the method type's specific requirements are met, that a formula binding is valid,
  and that a tax method has jurisdiction and source evidence.
- **Preconditions:** The version is in `Draft` or `InReview`.
- **Trigger:** Submit, review, approve, or publish.
- **Outcome:** A validation result listing every finding with severity; blocking findings prevent
  approval and publication.
- **Rules:** DEP-BR-006 through DEP-BR-014, DEP-BR-019
- **Acceptance criteria:**
  1. Given a `DECLINING_BALANCE` version with no rate and no factor, when validation runs, then it
     fails with DEP-E-009 and names the missing parameter.
  2. Given a `STRAIGHT_LINE` version with a rate parameter, when validation runs, then it fails with
     DEP-E-006 because the parameter is not allowed for the type.
  3. Given a `TAX` version with a jurisdiction but no legal review date, then validation fails with
     DEP-E-016.
  4. Given a complete version with only non-blocking warnings, when it is published, then publication
     proceeds and the warnings are retained on the version.

#### DEP-FR-036 — Validate asset applicability before calculation

- **Priority:** Must
- **Actors:** Calculation Operator, Fixed Asset Accountant
- **Statement:** The module shall validate, before calculating, that the asset class, book type,
  jurisdiction, cost range, in-service date range, and asset status satisfy at least one
  applicability rule of the resolved method version, and shall reject the calculation when they do
  not.
- **Preconditions:** The asset snapshot and class view are available; a method version is resolved.
- **Trigger:** Every schedule, period, preview, or comparison calculation.
- **Outcome:** A calculation that proceeds only on a matching rule, or a business error naming each
  failed condition.
- **Rules:** DEP-BR-022, DEP-BR-025, DEP-BR-026
- **Interfaces:** EXT-DEP-FAS-02
- **Acceptance criteria:**
  1. Given an active computer in `AE-DU` and a rule for class `COMPUTERS`, book `BOOK`, jurisdiction
     `AE`, and in-service from 2025-01-01, then the calculation proceeds.
  2. Given the same rule and a vehicle, then the calculation fails with DEP-E-035.
  3. Given a `HeldForSale` asset, then the calculation proceeds with zero future depreciation rather
     than rejecting the asset, and records the reason.
  4. Given a `Disposed` asset and a request for a period after disposal, then the calculation fails
     with DEP-E-035.

#### DEP-FR-037 — Validate schedule arithmetic and evidence before release

- **Priority:** Must
- **Actors:** Calculation Operator, Fixed Asset Accountant, Auditor
- **Statement:** The module shall validate every schedule before release against the arithmetic
  invariants, the residual floor, the component and pool reconciliation, the currency consistency,
  and the presence of the input hash and method version, and shall refuse release when a blocking
  finding exists.
- **Preconditions:** The calculation is in `Calculated` status.
- **Trigger:** Release request.
- **Outcome:** A released schedule with validation evidence, or a failed release with the blocking
  finding.
- **Rules:** DEP-BR-015, DEP-BR-016, DEP-BR-017, DEP-BR-038, DEP-BR-039
- **Calculations:** DEP-CALC-014, DEP-CALC-017
- **Algorithms:** DEP-ALG-011
- **Acceptance criteria:**
  1. Given a schedule whose line sum differs from the depreciable amount by 0.01 USD, when release is
     requested, then the module rejects it with DEP-E-024.
  2. Given a component asset whose component totals equal the asset totals, when release is
     requested, then the schedule is released and the validation evidence is stored.
  3. Given a schedule with an uncapped negative closing carrying amount, then release is rejected
     with DEP-E-021.
  4. Given a released schedule, when a validation check is re-run, then the same evidence hash is
     produced and no new schedule version is created.

### 3.8 Testing, Simulation, and Comparison

#### DEP-FR-038 — Simulate a schedule without committing results

- **Priority:** Must
- **Actors:** Fixed Asset Accountant, Method Author, Tax Accountant
- **Statement:** The module shall calculate a preview schedule or period amount without releasing
  it to FAS, without changing any released schedule, and without creating a posting basis, and shall
  label the result `PREVIEW`.
- **Preconditions:** The user has a valid asset fixture or asset snapshot; the method version is
  usable for simulation.
- **Trigger:** What-if request from the calculator, method comparison, or schedule preview.
- **Outcome:** A provisional calculation and schedule marked `PREVIEW`; no event and no FAS effect.
- **Rules:** DEP-BR-036, DEP-BR-038
- **Acceptance criteria:**
  1. Given an asset with a released schedule, when a preview with a 48-month life is requested, then
     the preview returns 2,250.00 USD per month for 48 months and the released schedule is unchanged.
  2. Given a preview calculation, when FAS queries its calculation register, then the preview is
     absent and no `evt.dep.schedule.calculated` was published.
  3. Given a preview with an invalid residual, then the preview fails with DEP-E-008 and no partial
     preview lines are stored.
  4. Given a preview that is later approved for production, then a new production calculation is
     requested with its own idempotency key; the preview is not converted in place.

#### DEP-FR-039 — Compare methods side by side

- **Priority:** Should
- **Actors:** Fixed Asset Accountant, Controller, Financial Reporting Manager
- **Statement:** The module shall calculate two or more method versions for the same asset fixtures
  over the same period range and report total depreciation, first-period charge, final-period
  charge, peak period charge, and closing carrying amount for each, without releasing any schedule.
- **Preconditions:** At least two usable method versions exist; the fixtures share a currency and
  book type.
- **Trigger:** Method selection, policy review, or tax planning request.
- **Outcome:** A `MethodComparison` with one result per method and a common basis.
- **Rules:** DEP-BR-036, DEP-BR-038
- **Algorithms:** DEP-ALG-002, DEP-ALG-003
- **Acceptance criteria:**
  1. Given the canonical 120,000.00 USD asset and a 2026 start, when straight line and 30% declining
     balance are compared, then both total 108,000.00 USD over their lives, the 2026 charges are
     16,200.00 and 24,451.74 USD, and the comparison shows the difference.
  2. Given fewer than two method versions, when comparison is requested, then the module rejects it
     with DEP-E-006.
  3. Given a comparison, when it completes, then no schedule is released and the comparison status is
     `Calculated`.
  4. Given two methods with different currencies, when comparison is requested, then the module
     rejects it with DEP-E-020.

#### DEP-FR-040 — Run regression fixtures for a method version

- **Priority:** Must
- **Actors:** Method Reviewer, Method Author, Auditor
- **Statement:** The module shall execute the active test cases for a method version, compare actual
  outputs to expected outputs within the configured tolerance, record pass or fail evidence with a
  hash, and prevent publication when a required regression run fails.
- **Preconditions:** At least one active test case exists for the version.
- **Trigger:** Version submission, formula rebinding, parameter change, or periodic regression.
- **Outcome:** A `MethodTestRun` with status `Passed`, `Failed`, or `Partial` and evidence.
- **Rules:** DEP-BR-034, DEP-BR-038
- **Acceptance criteria:**
  1. Given three active test cases and actual outputs within 0.01 USD of expectation, when the run
     executes, then the status is `Passed` and the evidence hash is stored.
  2. Given one case that exceeds its tolerance by 0.02 USD, then the status is `Failed`, the failing
     case and variance are recorded, and publication is blocked with DEP-E-039.
  3. Given a version with no test case, when publication is attempted under a policy that requires
     regression, then publication is blocked with DEP-E-039.
  4. Given a passed regression run, when the method version is later superseded, then the run remains
     readable as evidence for the version.

### 3.9 Standalone Calculator, Controls, and Audit

#### DEP-FR-041 — Provide a standalone depreciation calculator

- **Priority:** Should
- **Actors:** Standalone Calculator User, Fixed Asset Accountant, Tax Accountant
- **Statement:** The module shall provide a calculator that accepts manually entered cost, residual,
  life, in-service date, convention, book type, and method version, calculates a schedule or period
  amount using the local method registry, and marks every result `NON_POSTABLE` with an explicit
  statement that no asset and no journal were created.
- **Preconditions:** At least one published method version exists; the user supplies a valid
  currency and dates.
- **Trigger:** Manual calculator request.
- **Outcome:** A provisional schedule and calculation evidence marked `NON_POSTABLE`; no FAS effect.
- **Rules:** DEP-BR-036, DEP-BR-038
- **Acceptance criteria:**
  1. Given manual inputs of cost 120,000.00 USD, residual 12,000.00 USD, 60 months, in-service
     2026-04-18, and `FULL_MONTH`, when the calculator runs, then it returns 1,800.00 USD per month,
     16,200.00 USD for 2026, and marks the result `NON_POSTABLE`.
  2. Given a calculator result, when FAS queries its asset register, then no asset exists and no
     calculation is visible to the production run.
  3. Given a calculator input with a life of zero, then the calculator returns DEP-E-007 and no
     schedule.
  4. Given a calculator result exported for review, then it carries the method version, content hash,
     input values, and the `NON_POSTABLE` marker.

#### DEP-FR-042 — Enforce segregation of duties on method definition and approval

- **Priority:** Must
- **Actors:** Controller, Method Approver, Auditor
- **Statement:** The module shall prevent the same actor from authoring and reviewing, authoring and
  approving, or reviewing and publishing the same method version, and shall prevent the same actor
  from requesting and approving the same method change.
- **Preconditions:** Actor identities and roles are known; an approval policy is applied.
- **Trigger:** Submit, review, approve, publish, or change approval.
- **Outcome:** A rejected action with DEP-E-026, or a permitted action with evidence of distinct
  actors.
- **Rules:** DEP-BR-034
- **Acceptance criteria:**
  1. Given actor A authored version 3, when actor A attempts to review it, then the module rejects
     the review with DEP-E-026.
  2. Given actor B reviewed version 3, when actor B attempts to publish it without a separate
     publisher, then the module rejects publication with DEP-E-026.
  3. Given actor C requested a change, when actor C attempts to approve it, then the module rejects
     the approval with DEP-E-026.
  4. Given distinct author, reviewer, approver, and publisher, when the version is published, then
     the approval evidence lists each actor and role separately.

#### DEP-FR-043 — Require dual control for high-impact method changes

- **Priority:** Must
- **Actors:** Controller, Financial Reporting Manager, Tax Reviewer
- **Statement:** The module shall require two distinct approvers for a formula method, a tax or
  statutory method, a retrospective restatement, and any change whose estimated impact exceeds the
  configured dual-control threshold.
- **Preconditions:** The method or change is classified as high impact; the approval policy defines
  two steps.
- **Trigger:** Approval of a high-impact version or change.
- **Outcome:** Approval only after two distinct actors approve; otherwise DEP-E-038.
- **Rules:** DEP-BR-035
- **Acceptance criteria:**
  1. Given a formula method version and one approval, when publication is attempted, then the module
     rejects it with DEP-E-038.
  2. Given the same version and a second distinct approver, when both approvals are present, then
     publication proceeds and both approvals are recorded.
  3. Given an estimate change with an impact of 25,000.00 USD and a threshold of 20,000.00 USD, then
     two approvers are required.
  4. Given a retrospective restatement, when only the Controller approves, then the module rejects it
     with DEP-E-038 until the Financial Reporting Manager also approves.

#### DEP-FR-044 — Retain an immutable method and calculation audit trail

- **Priority:** Must
- **Actors:** Auditor, Controller, Financial Reporting Manager
- **Statement:** The module shall retain every method version, approval, change, test run,
  calculation input hash, released schedule, exception, and supersession as immutable evidence, and
  shall allow an auditor to trace a schedule line back to the method version, approvals, inputs, and
  jurisdiction evidence.
- **Preconditions:** The evidence exists; the auditor has read access.
- **Trigger:** Audit request, dispute, or regulatory review.
- **Outcome:** A traceable audit view per calculation or method; no evidence can be deleted before
  the retention period.
- **Rules:** DEP-BR-002, DEP-BR-036, DEP-BR-040
- **Acceptance criteria:**
  1. Given a released schedule line, when the auditor traces it, then the trace shows the method
     version, content hash, input hash, approvals, formula execution identifier when applicable, and
     jurisdiction resolution evidence.
  2. Given a superseded schedule, when the auditor opens it, then the original amounts and the
     superseding schedule identifier are visible.
  3. Given an attempt to delete a published version or released schedule, then the module rejects it
     with DEP-E-004 or DEP-E-033.
  4. Given a retention period of 10 years, when a record is 9 years old, then it remains readable and
     cannot be purged.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| DEP-BR-001 | A method code is unique within its catalog scope and legal entity; codes are uppercase and never reused. | Method catalog | Create | DEP-E-001 |
| DEP-BR-002 | A published method version and a released or superseded schedule are immutable; a correction creates a new version or schedule. | Versions, schedules | Any edit or delete | DEP-E-004, DEP-E-033 |
| DEP-BR-003 | For one method, book type, and jurisdiction scope, at most one version is published for any business date; publishing a later version closes the prior version's effective-to date to the day before. | Versioning | Publish | DEP-E-005 |
| DEP-BR-004 | Effective windows of published versions of the same method scope may not overlap. | Versioning | Publish | DEP-E-005 |
| DEP-BR-005 | A version or asset change may not take effect at or before the last posted depreciation period of an affected asset unless the treatment is retrospective with the required authority. | Period control | Publish, change | DEP-E-019 |
| DEP-BR-006 | The method type determines the allowed parameters and the calculation rule; a parameter that is not allowed for the type is rejected. | Parameters | Authoring, validation | DEP-E-006 |
| DEP-BR-007 | Every required parameter is present, typed correctly, unit-consistent, and within its declared minimum and maximum before a version leaves `Draft`. | Parameters | Submit | DEP-E-006 |
| DEP-BR-008 | Residual value is zero or positive and not greater than cost; residual equal to cost produces zero charges. | Parameters | Authoring, calculation | DEP-E-008 |
| DEP-BR-009 | Useful life is a positive whole number of months and, when the asset class defines a range, within that range. | Parameters | Authoring, calculation | DEP-E-007 |
| DEP-BR-010 | A declining rate is greater than 0 and less than 1; a factor is greater than 0; a declining method has a rate or a factor, and a double-declining factor defaults to 2.00. | Parameters | Authoring | DEP-E-009 |
| DEP-BR-011 | Switch-over is permitted only for declining method types; once switched, the schedule stays on straight line and does not switch back. | Calculation | Each period | DEP-E-010 |
| DEP-BR-012 | The convention and proration basis must be compatible: `ACTUAL_DAYS` uses calendar days or a 30-day month; `FULL_PERIOD` and `NONE` use no proration; `HALF_YEAR` uses fiscal months or no proration. | Parameters | Submit | DEP-E-037 |
| DEP-BR-013 | The period floor is zero or positive, the cap and maximum depreciation are zero or positive, and the floor may not exceed the cap. | Parameters | Submit | DEP-E-006 |
| DEP-BR-014 | A negative depreciation charge is produced only under the `ALLOW_WITH_APPROVAL` policy and with approval; `BLOCK` rejects and `ZERO` returns zero. | Calculation | Each period | DEP-E-018 |
| DEP-BR-015 | Accumulated depreciation never exceeds the depreciable amount and the closing carrying amount never falls below residual value. | Calculation | Each period | DEP-E-021, DEP-E-023 |
| DEP-BR-016 | A schedule reaches residual value at the end of life unless a cap or floor prevents it; any shortfall is reported, not hidden. | Calculation | Release | DEP-E-040 |
| DEP-BR-017 | Each line is rounded to the currency minor units and the final line absorbs the rounding residual so the schedule total equals the depreciable amount. | Calculation | Each period, release | DEP-E-024 |
| DEP-BR-018 | A book schedule and a tax schedule for the same asset are independent; no method, life, residual, accumulated amount, or currency is shared between them. | Book/tax | Calculation | DEP-E-006 |
| DEP-BR-019 | A `TAX` or `STATUTORY` method requires a jurisdiction, source citation, legal review date, effective window, and a review that is current at publication. | Jurisdiction | Publish | DEP-E-016 |
| DEP-BR-020 | A mandatory local method cannot be replaced for its scope without an approved override with justification, source, effective dates, and approval evidence. | Jurisdiction | Resolution, publish | DEP-E-017 |
| DEP-BR-021 | Method resolution order is explicit asset assignment, then class applicability, then the most specific jurisdiction, then parent inheritance, then global fallback. | Resolution | Every calculation | DEP-E-015 |
| DEP-BR-022 | Every applicability condition — class, book type, jurisdiction, cost range, and in-service range — must match; a mandatory rule outranks a lower-priority non-mandatory rule. | Applicability | Every calculation | DEP-E-035 |
| DEP-BR-023 | A revaluation changes the depreciable basis only from its effective date; prior lines are unchanged and the remaining life is taken from FAS. | Revaluation | Recalculation | DEP-E-019 |
| DEP-BR-024 | An impairment reduces the depreciable basis prospectively; an impairment reversal restores the basis prospectively but not above the pre-impairment carrying amount, and no charge is taken below residual. | Impairment | Recalculation | DEP-E-021 |
| DEP-BR-025 | Depreciation ceases from the date an asset is classified as held for sale; no later line carries a charge. | Held for sale | Recalculation | None; zero charge |
| DEP-BR-026 | A disposal ends depreciation in the period determined by the convention; no charge is taken after the disposal date, and a disposal before service produces no depreciation lines. | Disposal | Calculation | DEP-E-019 |
| DEP-BR-027 | A transfer changes the dimension split from its effective date without changing the total period charge; split percentages sum to 1.000000. | Transfer | Period calculation | DEP-E-006 |
| DEP-BR-028 | Component costs, residual values, and total depreciation reconcile to the asset; component schedules are calculated independently. | Components | Release | DEP-E-028 |
| DEP-BR-029 | A composite rate equals total reference annual depreciation divided by total pool cost; member allocations sum to the pool charge; a retirement basis is reported, not posted. | Group/composite | Pool calculation | DEP-E-030 |
| DEP-BR-030 | A units-of-production charge equals units used multiplied by the depreciable amount per expected unit; zero usage produces zero charge and over-run is capped and reported. | Usage methods | Period calculation | DEP-E-022 |
| DEP-BR-031 | A change in useful life, residual value, or expected consumption pattern is a change in accounting estimate and is applied prospectively from the effective date. | Change | Change approval | DEP-E-006 |
| DEP-BR-032 | Retrospective restatement is permitted only for correction of a prior-period error, requires Controller and Financial Reporting Manager approval, and produces restatement output only. | Change | Approval, release | DEP-E-006 |
| DEP-BR-033 | A catch-up adjustment requires explicit approval, an impact amount, and a stated reason; it is not the default for a change in estimate. | Change | Approval | DEP-E-038 |
| DEP-BR-034 | Author, reviewer, approver, and publisher of a version are distinct actors, and a change requester may not approve the change. | Governance | Submit, approve, publish | DEP-E-026 |
| DEP-BR-035 | Dual control applies to formula methods, tax and statutory methods, retrospective restatements, and changes above the configured impact threshold. | Governance | Approval | DEP-E-038 |
| DEP-BR-036 | Every calculation records the method version, jurisdiction resolution when used, input hash, engine version, and request identity. | Traceability | Calculation | DEP-E-024 |
| DEP-BR-037 | A `request_id` is idempotent: the same content returns the original result, and different content under the same key is rejected. | Idempotency | Every request | DEP-E-025 |
| DEP-BR-038 | A schedule is released only after validation and with no blocking exception; a preview is never released. | Release | Release | DEP-E-024 |
| DEP-BR-039 | Schedule amounts use one currency: the book currency, which equals the asset snapshot currency; conversion occurs only at the input boundary with an approved rate. | Currency | Calculation | DEP-E-020 |
| DEP-BR-040 | Published versions, approvals, calculations, released schedules, and test evidence are retained for the configured retention period and are never deleted. | Retention | Purge attempt | DEP-E-004, DEP-E-033 |

### 4.2 Calculation Rules

All amounts are decimal strings. `ROUND_HALF_UP(x, c)` rounds to `c` decimal places with ties away
from zero. `MINOR_UNITS(currency)` is the ISO 4217 scale. Unless stated otherwise, the rounding point
is the schedule line and the currency scale is the book currency.

#### DEP-CALC-001 — Depreciable amount

- **Inputs:** `cost` (money), `residual` (money), optional `revalued_carrying_amount` (money).
- **Formula:** `DEPRECIABLE = (revalued_carrying_amount when present, else cost) − residual`.
- **Rounding:** None at this step; the result carries the book currency and at least 6 decimals.
- **Sign convention:** Positive or zero. A negative result is a configuration error.
- **Edge cases:** Residual equal to cost gives zero; residual greater than cost is rejected; a
  revalued carrying amount below residual gives zero depreciable amount and a `NEGATIVE` policy
  question, not a negative schedule.
- **Worked example:** Cost 120,000.00 USD, residual 12,000.00 USD → 108,000.00 USD.

#### DEP-CALC-002 — Straight-line periodic charge

- **Inputs:** `DEPRECIABLE`, `life_months`, `proration_factor`.
- **Formula:** `CHARGE = ROUND(DEPRECIABLE / life_months × proration_factor, MINOR_UNITS)`.
- **Rounding:** Per line to currency minor units; the final line absorbs the residual (DEP-CALC-017).
- **Sign convention:** Positive; a negative result is not produced by this rule.
- **Edge cases:** Life 1 month puts the full depreciable amount in one line; zero residual is
  allowed; a partial first or last period uses the proration factor.
- **Worked example:** 108,000.00 / 60 = 1,800.00 USD per full month; April 2026 full month is
  1,800.00 USD; 2026 total 16,200.00 USD.

#### DEP-CALC-003 — Full-month convention

- **Inputs:** `in_service_date`, `disposal_date` (optional), period calendar.
- **Formula:** First depreciable period is the calendar month containing `in_service_date` and
  receives a full charge. Last depreciable period is the month before the month containing
  `disposal_date`; the disposal month receives no charge. `FULL_PERIOD` uses the supplied period
  boundaries without month adjustment.
- **Rounding:** Per line.
- **Sign convention:** Positive.
- **Edge cases:** In-service on the last day of a month still gets the full month; disposal on the
  first day of a month means the prior month was the last charge; disposal before in-service gives no
  lines.
- **Worked example:** In-service 2026-04-18, monthly charge 1,800.00 USD → April to December 2026 is
  9 months × 1,800.00 = 16,200.00 USD. Disposal 2026-09-14 → April to August = 9,000.00 USD.

#### DEP-CALC-004 — Mid-month convention

- **Inputs:** `in_service_date`, `disposal_date`, `life_months`, full-period charge.
- **Formula:** The first depreciable period receives `0.5 × full charge`; each intervening period
  receives a full charge; the final period receives `0.5 × full charge`. The number of full-charge
  equivalents equals `life_months`.
- **Rounding:** Per line; the final line absorbs the residual.
- **Sign convention:** Positive.
- **Edge cases:** In-service and disposal in the same month produces one half-month line; a disposal
  before the first period produces no lines; the threshold day in `mid_month_split_day` applies only
  when the configuration selects the split variant, not to the default half-month rule.
- **Worked example:** 1,800.00 USD monthly → April 2026 900.00 USD; May 2026 to March 2031 at
  1,800.00 USD; April 2031 900.00 USD; 2026 total 15,300.00 USD.

#### DEP-CALC-005 — Next-month convention

- **Inputs:** `in_service_date`, `disposal_date`.
- **Formula:** First depreciable period is the first day of the month after `in_service_date`; last
  period is the month before the disposal month; both receive full charges.
- **Rounding:** Per line.
- **Sign convention:** Positive.
- **Edge cases:** In-service on the first day still starts next month; disposal in the first month
  after service produces one full month or none depending on the month boundary.
- **Worked example:** In-service 2026-04-18, monthly 1,800.00 USD → May to December 2026 is 8 months
  × 1,800.00 = 14,400.00 USD.

#### DEP-CALC-006 — Half-year convention

- **Inputs:** `DEPRECIABLE`, `life_months`, fiscal year boundaries, `half_year_first_fraction`,
  `half_year_last_fraction`.
- **Formula:** `ANNUAL = DEPRECIABLE / (life_months / 12)`. The first fiscal year receives
  `half_year_first_fraction × ANNUAL`, allocated evenly across the months from the in-service month
  to the fiscal year end. Each intervening full fiscal year receives `ANNUAL`. The final fiscal year
  receives `half_year_last_fraction × ANNUAL`, allocated across the months needed to exhaust the
  depreciable amount.
- **Rounding:** Per line; final line absorbs the residual.
- **Sign convention:** Positive.
- **Edge cases:** A life that is not a whole number of years uses the same fractions on the first and
  last year with the remaining amount spread over the intervening months; a disposal in the first
  year caps the charge at the elapsed fraction of the first-year amount.
- **Worked example:** 108,000.00 USD over 60 months → annual 21,600.00 USD; 2026 receives
  10,800.00 USD (1,200.00/month for April–December); 2027–2030 receive 21,600.00 each; 2031
  receives 10,800.00 (1,800.00/month for January–June); total 108,000.00 USD.

#### DEP-CALC-007 — Actual-days proration

- **Inputs:** `period_start`, `period_end`, `in_service_date`, `disposal_date`, `proration_basis`.
- **Formula:** `DAYS_HELD = MIN(period_end, day before disposal) − MAX(period_start, in_service_date)
  + 1`; `PERIOD_DAYS = period_end − period_start + 1` for `CALENDAR_DAYS`, or 30 for
  `THIRTY_DAY_MONTH`; `FACTOR = DAYS_HELD / PERIOD_DAYS`; `CHARGE = full charge × FACTOR`.
- **Rounding:** Factor to 9 decimal places; charge to currency minor units.
- **Sign convention:** Positive; a zero or negative days-held gives a zero factor.
- **Edge cases:** Leap day is counted as a day; a disposal date is the first day not held, so
  1–13 September gives 13 days; a period entirely outside service gives 0.
- **Worked example:** April 2026 has 30 days, in-service 2026-04-18 → 13 days held, factor 0.433333,
  charge 1,800.00 × 13/30 = 780.00 USD. Disposal 2026-09-14 → September factor 13/30 and charge
  780.00 USD.

#### DEP-CALC-008 — Declining-balance charge

- **Inputs:** `NBV_open`, `annual_rate`, `period_months`.
- **Formula:** `PERIOD_RATE = annual_rate × period_months / 12`;
  `CHARGE = ROUND(NBV_open × PERIOD_RATE, MINOR_UNITS)`.
- **Rounding:** Per line; the rate carries at least 12 significant digits.
- **Sign convention:** Positive; a rate of zero produces no charge and is rejected at authoring.
- **Edge cases:** A rate of 100% would exhaust the asset in one period and is rejected because the
  rate must be less than 1; a residual floor caps the charge.
- **Worked example:** NBV 120,000.00 USD, 30% annual, monthly → 120,000.00 × 0.30/12 = 3,000.00 USD.

#### DEP-CALC-009 — Switch-over to straight line

- **Inputs:** `NBV_open`, `residual`, `remaining_periods`, `declining_charge`, switch flag.
- **Formula:** `SL_REMAINING = (NBV_open − residual) / remaining_periods`. If the switch flag is on
  and `SL_REMAINING >= declining_charge`, then `CHARGE = SL_REMAINING` and the line is
  `SWITCH_OVER`; from the next period the charge is the straight-line amount over the remaining
  periods. Otherwise `CHARGE = declining_charge`.
- **Rounding:** Compare unrounded values; round the chosen charge per line.
- **Sign convention:** Positive; once switched, no switch back.
- **Edge cases:** Residual equal to NBV gives zero; remaining periods of 1 gives the whole remaining
  amount; a later residual change restarts the comparison from the new basis.
- **Worked example:** At period 29, NBV 59,062.32 USD, residual 12,000.00, remaining 32 →
  SL 1,470.70 < DB 1,476.56, so declining applies. At period 30, NBV 57,585.76, remaining 31 →
  SL 1,470.51 > DB 1,439.64, so the schedule switches to 1,470.51 USD.

#### DEP-CALC-010 — Double-declining rate

- **Inputs:** `life_months`, `factor` (default 2.00), `period_months`.
- **Formula:** `ANNUAL_RATE = factor / (life_months / 12)`;
  `PERIOD_RATE = ANNUAL_RATE × period_months / 12`; charge per DEP-CALC-008 with the switch rule
  when enabled.
- **Rounding:** Per line.
- **Sign convention:** Positive.
- **Edge cases:** Factor 1.00 behaves like a declining rate equal to `1 / life_years`; a factor that
  produces an annual rate of 1 or more is rejected.
- **Worked example:** Life 60 months, factor 2.00 → annual rate 40%, monthly 3.3333%; first charge on
  120,000.00 USD = 4,000.00 USD. Over five years the charges are 48,000.00, 28,800.00, 17,280.00,
  10,368.00, and 3,552.00 USD, the last capped at residual.

#### DEP-CALC-011 — Sum-of-years-digits charge

- **Inputs:** `DEPRECIABLE`, `life_years` (from life months), `remaining_years`.
- **Formula:** `SYD = life_years × (life_years + 1) / 2`;
  `ANNUAL_CHARGE = DEPRECIABLE × remaining_years / SYD`; monthly charge is the annual charge divided
  by 12 for a full year.
- **Rounding:** Per line; the final line absorbs the residual.
- **Sign convention:** Positive.
- **Edge cases:** A life that is not a whole number of years uses whole years plus a final stub year;
  remaining years never go below 1 while a balance exists.
- **Worked example:** 108,000.00 USD over 5 years, SYD 15 → year 1 36,000.00, year 2 28,800.00,
  year 3 21,600.00, year 4 14,400.00, year 5 7,200.00 USD.

#### DEP-CALC-012 — Units-of-production charge

- **Inputs:** `DEPRECIABLE`, `total_expected_units`, `units_used`.
- **Formula:** `RATE_PER_UNIT = DEPRECIABLE / total_expected_units`;
  `CHARGE = MIN(ROUND(units_used × RATE_PER_UNIT, MINOR_UNITS), NBV_open − residual)`.
- **Rounding:** Rate at least 12 significant digits; charge per line.
- **Sign convention:** Positive; zero usage gives zero.
- **Edge cases:** Total expected units of zero is rejected; usage beyond the expected total is capped
  and reported; a change in total expected units is a change in estimate.
- **Worked example:** 108,000.00 / 300,000 = 0.36 USD per unit; 24,000 units → 8,640.00 USD; 80,000,
  90,000, 70,000, and 60,000 units → 28,800.00, 32,400.00, 25,200.00, and 21,600.00 USD.

#### DEP-CALC-013 — Tiered and banded charge

- **Inputs:** cumulative usage or cost position, tier bands `[upper_limit, rate]`, period usage.
- **Formula:** For each band, `UNITS_IN_BAND = MIN(period_remaining, band_upper − position)`;
  `CHARGE = SUM(UNITS_IN_BAND × band_rate)`; the last band has no upper limit.
- **Rounding:** Per band and per line to currency minor units.
- **Sign convention:** Positive.
- **Edge cases:** Usage crossing a band boundary splits across bands; a band with a zero width is
  skipped; the charge is capped at the remaining depreciable amount.
- **Worked example:** Bands 0–10,000 at 0.40 and 10,001–25,000 at 0.30. Period 1 uses 6,000 units →
  2,400.00. Period 2 uses 6,000 units, of which 4,000 are in band 1 and 2,000 in band 2 →
  1,600.00 + 600.00 = 2,200.00.

#### DEP-CALC-014 — Residual floor

- **Inputs:** `computed_charge`, `NBV_open`, `residual`.
- **Formula:** `MAX_CHARGE = MAX(NBV_open − residual, 0)`;
  `CHARGE = MIN(MAX(computed_charge, 0), MAX_CHARGE)`.
- **Rounding:** Per line.
- **Sign convention:** Non-negative; negative depreciation is handled only by DEP-CALC-016.
- **Edge cases:** NBV below residual gives zero charge and a policy exception; a charge that would
  cross the floor is reduced to the exact remaining amount.
- **Worked example:** NBV 2,020.00, residual 2,000.00, computed 60.00 → charge 20.00 USD.

#### DEP-CALC-015 — Maximum depreciation and cap

- **Inputs:** `computed_charge`, `maximum_depreciation`, `cap_amount`, `cap_percent`, `cost`.
- **Formula:** `CAP = MIN(non-null maximum_depreciation, non-null cap_amount, cap_percent × cost)`;
  `CHARGE = MIN(computed_charge, CAP)`; the cap is applied after the floor is checked for
  configuration validity and before rounding.
- **Rounding:** Per line.
- **Sign convention:** Positive.
- **Edge cases:** A cap below the floor is rejected; a cap that prevents full depreciation by the end
  of life raises DEP-E-040; a cap does not carry forward unused capacity.
- **Worked example:** Monthly 250.00 USD, maximum 200.00 USD → charge 200.00 USD per month; over
  36 months the total is 7,200.00 USD and 1,800.00 USD remains above residual.

#### DEP-CALC-016 — Floor and negative depreciation

- **Inputs:** `computed_charge`, `period_floor`, `NBV_open`, `residual`, `negative_policy`.
- **Formula:** If `NBV_open < residual`, then `BLOCK` raises DEP-E-018, `ZERO` returns 0.00, and
  `ALLOW_WITH_APPROVAL` returns `NBV_open − residual` (negative). Otherwise
  `CHARGE = MIN(MAX(computed_charge, period_floor), NBV_open − residual)`.
- **Rounding:** Per line.
- **Sign convention:** Negative only for `ALLOW_WITH_APPROVAL`, and the line type is `NEGATIVE`.
- **Edge cases:** A floor above the remaining depreciable amount is capped by the residual floor; a
  negative line is never produced by a rounding adjustment.
- **Worked example:** Computed 250.00, floor 300.00 → 300.00 USD. NBV 76,800.00, residual 80,000.00,
  `ALLOW_WITH_APPROVAL` → −3,200.00 USD.

#### DEP-CALC-017 — Rounding and final-period residual

- **Inputs:** unrounded line amounts, `DEPRECIABLE`, currency minor units.
- **Formula:** `LINE_n = ROUND_HALF_UP(unrounded_n, MINOR_UNITS)` for all but the last line;
  `LINE_last = DEPRECIABLE − SUM(LINE_1..LINE_last−1)`;
  `ROUNDING_ADJUSTMENT_last = LINE_last − ROUND_HALF_UP(unrounded_last, MINOR_UNITS)`.
- **Rounding:** Line level; final line is exact to the minor unit and may differ by more than one
  minor unit from the unrounded amount when many lines accumulate a residual.
- **Sign convention:** The adjustment can be positive or negative but the line amount may not become
  negative or breach the residual floor.
- **Edge cases:** Zero depreciable amount gives zero lines; a one-line schedule carries the whole
  amount and no adjustment; a negative zero is normalized to 0.00.
- **Worked example:** 10,000.00 USD over 7 months → 1,428.57 × 6 = 8,571.42; final
  1,428.58 USD; total 10,000.00. 100.00 USD over 3 months → 33.33, 33.33, 33.34 USD.

#### DEP-CALC-018 — Revaluation-adjusted basis

- **Inputs:** `revalued_carrying_amount`, `residual`, `remaining_life_months`.
- **Formula:** `NEW_BASIS = revalued_carrying_amount − residual`;
  `CHARGE = NEW_BASIS / remaining_life_months`.
- **Rounding:** Per line; final line absorbs the residual.
- **Sign convention:** Positive; a revaluation decrease that brings the amount below residual gives
  zero and a policy question.
- **Edge cases:** Remaining life of zero is rejected; a revaluation followed by an impairment uses the
  latest carrying amount; prior lines are never recalculated.
- **Worked example:** Carrying 76,800.00 + 21,600.00 = 98,400.00; residual 12,000.00; remaining 36 →
  (98,400.00 − 12,000.00) / 36 = 2,400.00 USD per month.

#### DEP-CALC-019 — Impairment-adjusted basis

- **Inputs:** `impaired_carrying_amount`, `residual`, `remaining_life_months`.
- **Formula:** `NEW_BASIS = impaired_carrying_amount − residual`; `CHARGE = NEW_BASIS /
  remaining_life_months`, floored at zero.
- **Rounding:** Per line.
- **Sign convention:** Positive; no negative charge on impairment.
- **Edge cases:** Impaired carrying amount below residual gives zero and DEP-E-021; a reversal
  restores the basis prospectively but not above the pre-impairment carrying amount.
- **Worked example:** 76,800.00 − 18,000.00 = 58,800.00; less residual 12,000.00 = 46,800.00 over 36
  months = 1,300.00 USD per month.

#### DEP-CALC-020 — Prospective change in life or residual

- **Inputs:** `NBV_effective`, `new_residual`, `remaining_life_months`.
- **Formula:** `CHARGE = (NBV_effective − new_residual) / remaining_life_months`.
- **Rounding:** Per line; final line absorbs the residual.
- **Sign convention:** Positive; a negative result is a negative-depreciation policy case.
- **Edge cases:** Remaining life of zero is rejected; the effective date is the first day of the next
  unposted period; prior periods remain unchanged.
- **Worked example:** NBV 72,000.00, residual 0.00, remaining 16 months → 4,500.00 USD per month.
  Residual change to 24,000.00 with NBV 76,800.00 and 36 months remaining → 1,466.67 USD per month,
  final line adjusted to 1,466.55.

#### DEP-CALC-021 — Catch-up amount

- **Inputs:** `DEPRECIABLE`, `new_total_life_months`, `elapsed_months`, `actual_accumulated`,
  `catch_up_approved`.
- **Formula:** `WOULD_BE_ACCUMULATED = DEPRECIABLE × elapsed_months / new_total_life_months`;
  `CATCH_UP = WOULD_BE_ACCUMULATED − actual_accumulated`; after the catch-up,
  `REMAINING_CHARGE = (DEPRECIABLE − WOULD_BE_ACCUMULATED) / (new_total_life_months − elapsed_months)`.
- **Rounding:** Catch-up and remaining charge per line; final line absorbs the residual.
- **Sign convention:** Catch-up may be positive or negative but a negative catch-up follows the
  negative-depreciation policy.
- **Edge cases:** Catch-up without approval is rejected; a catch-up that exceeds the remaining
  depreciable amount is capped; catch-up is never applied to a change in estimate.
- **Worked example:** 120,000.00 USD, new life 40 months, 24 months elapsed, actual accumulated
  48,000.00 → would-be 72,000.00, catch-up 24,000.00 at the start of month 25; the remaining
  48,000.00 is charged at 3,000.00 USD over the 16 months from month 25, so month 25 carries a
  24,000.00 catch-up line plus a 3,000.00 regular line and months 26–40 carry 3,000.00 each.

#### DEP-CALC-022 — Composite rate and pool allocation

- **Inputs:** member reference annual charges, member costs, `allocation_basis`.
- **Formula:** `REFERENCE_ANNUAL = SUM(member depreciable amount / member life years)`;
  `COMPOSITE_RATE = REFERENCE_ANNUAL / SUM(member cost)`;
  `POOL_CHARGE = SUM(member cost) × COMPOSITE_RATE × proration_factor`;
  allocation per member is `member cost × COMPOSITE_RATE × proration_factor` under `COST`, or
  `member reference charge × proration_factor` under `REFERENCE_CHARGE`; allocations are scaled so
  they sum exactly to the pool charge.
- **Rounding:** Pool charge and each allocation to currency minor units; scale the largest allocation
  by the rounding difference.
- **Sign convention:** Positive.
- **Edge cases:** A pool with one member is allowed; a member retirement removes its cost and
  accumulated amount from the pool and reports the retirement basis; a pool cost of zero is rejected.
- **Worked example:** A 60,000.00 over 60 months = 1,000.00/month; B 40,000.00 over 40 months =
  1,000.00/month; pool 100,000.00; annual 24,000.00; rate 24.00%; monthly pool charge 2,000.00;
  A 1,200.00 and B 800.00 under `COST`.

#### DEP-CALC-023 — Component aggregation

- **Inputs:** component schedules, component costs and residuals.
- **Formula:** `ASSET_CHARGE = SUM(component charge)`; `ASSET_ACCUMULATED =
  SUM(component accumulated)`; `ASSET_COST = SUM(component cost)`;
  `ASSET_RESIDUAL = SUM(component residual)`.
- **Rounding:** Each component line is rounded; the asset line is the exact sum, so no second
  rounding occurs.
- **Sign convention:** Positive.
- **Edge cases:** A disposed component stops and its cost and accumulated amount are removed from the
  asset total; a component addition increases the asset cost from its effective date; a component
  with zero cost is allowed only when it has zero residual and zero life impact.
- **Worked example:** 960,000.00 over 480 months = 2,000.00; 120,000.00 over 240 = 500.00;
  120,000.00 over 120 = 1,000.00; asset monthly 3,500.00 and annual 42,000.00.

#### DEP-CALC-024 — Book-versus-tax difference

- **Inputs:** book charge, tax charge, book accumulated, tax accumulated.
- **Formula:** `PERIOD_DIFFERENCE = book_charge − tax_charge`;
  `CUMULATIVE_DIFFERENCE = book_accumulated − tax_accumulated`.
- **Rounding:** Difference is computed from rounded line amounts; no separate rounding.
- **Sign convention:** Positive means book depreciation exceeds tax depreciation (a taxable temporary
  difference direction that the tax function interprets).
- **Edge cases:** Different currencies are not compared; a missing tax schedule is reported as
  `NO_TAX_SCHEDULE`, not as a zero difference; a tax method change alters only the tax side.
- **Worked example:** Book 36,000.00 AED, tax 9,000.00 AED for 2026 → period difference
  27,000.00 AED; after 60 months book accumulated 240,000.00 and tax accumulated 60,000.00 →
  cumulative difference 180,000.00 AED.

### 4.3 Validation Rules

Validation runs at three points: authoring (`Draft`), gatekeeping (`InReview`, `Approved`,
`Published`), and calculation (`Validated`, `Calculated`, `Released`). A blocking validation finding
prevents the next state; a warning is retained as evidence but does not block.

| # | Check | Applies to | Rule | Timing | Error / severity |
|---|---|---|---|---|---|
| V-01 | Method code uniqueness | Method | DEP-BR-001 | Create | DEP-E-001 blocking |
| V-02 | Required parameter completeness | Version | DEP-BR-006, DEP-BR-007 | Submit | DEP-E-006 blocking |
| V-03 | Parameter type, unit, and bound | Parameter | DEP-BR-007 | Save, submit | DEP-E-006 blocking |
| V-04 | Life is a positive integer within the class range | Version, asset | DEP-BR-009 | Submit, calculation | DEP-E-007 blocking |
| V-05 | Residual is 0 ≤ residual ≤ cost | Version, asset | DEP-BR-008 | Submit, calculation | DEP-E-008 blocking |
| V-06 | Rate in (0,1) and factor > 0 | Version | DEP-BR-010 | Submit | DEP-E-009 blocking |
| V-07 | Switch-over only on declining types | Version | DEP-BR-011 | Submit | DEP-E-010 blocking |
| V-08 | Convention and proration basis compatible | Version | DEP-BR-012 | Submit | DEP-E-037 blocking |
| V-09 | Floor ≤ cap and both non-negative | Version | DEP-BR-013 | Submit | DEP-E-006 blocking |
| V-10 | Formula contract complete and one `DEPRECIATION` output | Version | DEP-BR-006 | Submit, bind | DEP-E-011 blocking |
| V-11 | Script published and in `DEPRECIATION` domain | Version | DEP-BR-006 | Bind, publish | DEP-E-012 blocking |
| V-12 | Formula deterministic on fixtures | Version | DEP-BR-007 | Validate, publish | DEP-E-014 blocking |
| V-13 | Jurisdiction, source, legal review present and current | Jurisdiction record | DEP-BR-019 | Publish | DEP-E-016 blocking |
| V-14 | Mandatory override has justification and approvals | Jurisdiction override | DEP-BR-020 | Resolution, publish | DEP-E-017 blocking |
| V-15 | Effective window does not overlap a published version | Version | DEP-BR-003, DEP-BR-004 | Publish | DEP-E-005 blocking |
| V-16 | Effective date is after the last posted period, or retrospective authority exists | Version, change | DEP-BR-005 | Publish, apply | DEP-E-019 blocking |
| V-17 | At least one applicability rule matches the asset | Calculation | DEP-BR-022 | Validate | DEP-E-035 blocking |
| V-18 | Asset status permits depreciation | Calculation | DEP-BR-025, DEP-BR-026 | Validate | DEP-E-035 blocking |
| V-19 | Asset, book, and schedule currencies match | Calculation | DEP-BR-039 | Validate | DEP-E-020 blocking |
| V-20 | Component costs and residual values reconcile to the asset | Calculation | DEP-BR-028 | Release | DEP-E-028 blocking |
| V-21 | Composite rate and pool allocations reconcile | Pool calculation | DEP-BR-029 | Release | DEP-E-030 blocking |
| V-22 | Line arithmetic, totals, and residual floor hold | Schedule | DEP-BR-015, DEP-BR-016, DEP-BR-017 | Release | DEP-E-024, DEP-E-021 blocking |
| V-23 | Input hash, method version, and jurisdiction evidence present | Calculation | DEP-BR-036 | Release | DEP-E-024 blocking |
| V-24 | Required approvals and distinct actors present | Version, change | DEP-BR-034, DEP-BR-035 | Approve, publish | DEP-E-026, DEP-E-038 blocking |
| V-25 | Required regression evidence passed | Version | DEP-BR-038 | Publish | DEP-E-039 blocking |
| V-26 | Schedule is not already released for the same period | Calculation | DEP-BR-037, DEP-BR-038 | Release | DEP-E-033 blocking |
| V-27 | Usage does not exceed total expected units | Calculation | DEP-BR-030 | Calculate | DEP-E-022 warning, charge capped |
| V-28 | Cap or floor does not create an unrecoverable balance | Schedule | DEP-BR-016 | Release | DEP-E-040 warning, schedule released with exception |

### 4.4 Error Catalog

Errors are business outcomes, not technical messages. The class determines the recovery pattern:
`VALIDATION` correct the input; `POLICY` obtain authority or change policy; `DUPLICATE` open the
existing record; `PERIOD` change the date or obtain period authority; `APPROVAL` obtain the missing
approval or correct segregation; `RECONCILIATION` investigate and correct; `IMMUTABLE` create a new
version instead of editing; `DEPENDENCY` retry, queue, or use the approved manual procedure;
`COMPLIANCE` escalate to the responsible authority.

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| DEP-E-001 | DUPLICATE | Method code exists in the same scope | "A depreciation method with this code already exists in this scope." | Use the existing method or choose another code. |
| DEP-E-002 | VALIDATION | Method not found or not visible to the legal entity | "The depreciation method was not found." | Check the method code and catalog scope. |
| DEP-E-003 | VALIDATION | No published version effective on the business date | "No published version of this method applies on the requested date." | Publish a version for the date or select another method. |
| DEP-E-004 | IMMUTABLE | Edit or delete of a sealed, published, or historical version | "This method version is sealed and cannot be changed." | Create a new version. |
| DEP-E-005 | DUPLICATE | Effective window overlaps another published version | "Another published version already covers this period." | Adjust the effective date or supersede the other version. |
| DEP-E-006 | VALIDATION | Parameter, convention, input, or classification invalid | "The method definition is invalid: {detail}." | Correct the named parameter or input. |
| DEP-E-007 | VALIDATION | Life missing, zero, negative, or outside the class range | "Useful life must be a whole number of months within the allowed range." | Correct the life. |
| DEP-E-008 | VALIDATION | Residual negative or greater than cost | "Residual value must be between zero and cost." | Correct the residual. |
| DEP-E-009 | VALIDATION | Rate or factor missing or out of range | "The declining rate or factor is invalid." | Supply a rate between 0 and 1 or a factor greater than 0. |
| DEP-E-010 | VALIDATION | Switch-over on a non-declining method | "Switch-over applies only to declining-balance methods." | Remove the switch flag or change the method type. |
| DEP-E-011 | VALIDATION | Formula contract incomplete or output missing | "The formula contract is incomplete." | Declare the required inputs and the `DEPRECIATION` output. |
| DEP-E-012 | DEPENDENCY | Script not published, retired, or in the wrong domain | "The formula script is not published for depreciation." | Bind a published `DEPRECIATION` script version. |
| DEP-E-013 | DEPENDENCY | Formula execution failed or output violated its contract | "The formula method could not be executed." | Correct the script or use the configured fallback. |
| DEP-E-014 | VALIDATION | Formula is non-deterministic or uses a prohibited operation | "The formula is not deterministic and cannot be published." | Remove the prohibited operation. |
| DEP-E-015 | DEPENDENCY | Jurisdiction or rule pack could not be resolved | "No depreciation rule applies for this jurisdiction and date." | Configure the jurisdiction method or a global fallback. |
| DEP-E-016 | COMPLIANCE | Tax or statutory method lacks source or current legal review | "A tax method requires a source and a current legal review." | Record the source and complete the review. |
| DEP-E-017 | POLICY | Mandatory local method replaced without an approved override | "The mandatory local method cannot be overridden without approval." | Obtain Controller and Tax Reviewer approval with a source. |
| DEP-E-018 | POLICY | Negative depreciation under `BLOCK` or without approval | "Negative depreciation is not permitted for this method." | Change the residual or obtain an approved policy exception. |
| DEP-E-019 | PERIOD | Period at or before the last posted depreciation period | "The change would affect a posted depreciation period." | Move the effective date or use retrospective authority. |
| DEP-E-020 | VALIDATION | Currencies differ between asset, book, and schedule | "The asset, book, and schedule currencies must agree." | Use the book currency or convert at the input boundary. |
| DEP-E-021 | POLICY | Charge would fall below residual value | "Depreciation cannot reduce the carrying amount below residual value." | Accept the residual floor or revise the residual. |
| DEP-E-022 | VALIDATION | Units used exceed total expected units | "Usage exceeds the expected total; the charge is capped." | Review the usage or the expected total. |
| DEP-E-023 | VALIDATION | Accumulated depreciation would exceed the depreciable amount | "Accumulated depreciation cannot exceed the depreciable amount." | Correct the parameters or the schedule. |
| DEP-E-024 | RECONCILIATION | Schedule arithmetic or evidence invariant failed | "The schedule does not reconcile and cannot be released." | Correct the calculation and recalculate. |
| DEP-E-025 | DUPLICATE | Same request identity with different content | "This request was already used with different content." | Use a new request identity. |
| DEP-E-026 | APPROVAL | Author, reviewer, approver, or publisher is the same actor | "Segregation of duties is not satisfied." | Use a different authorized actor. |
| DEP-E-027 | IMMUTABLE | Attempt to write posting evidence from DEP | "Only Fixed Assets may record a depreciation posting." | Route the posting through FAS. |
| DEP-E-028 | RECONCILIATION | Component cost, residual, or depreciation does not reconcile | "Component amounts do not reconcile to the asset." | Correct the component split. |
| DEP-E-029 | DEPENDENCY | Asset, class, event stream, or snapshot unavailable | "The asset data required for the calculation is unavailable." | Retry, or restore the FAS data; no stale calculation is produced. |
| DEP-E-030 | VALIDATION | Pool or composite configuration invalid | "The group pool or composite rate is invalid." | Correct pool members, cost, or rate basis. |
| DEP-E-031 | POLICY | Method still required but retirement requested | "The method is in use and cannot be retired." | Publish a replacement or end the applicability. |
| DEP-E-032 | VALIDATION | Calculation not found or not released | "The calculation is not available for this request." | Check the calculation identity or release it. |
| DEP-E-033 | IMMUTABLE | Edit of a released schedule | "The released schedule is immutable." | Create a new schedule version. |
| DEP-E-034 | DEPENDENCY | Currency or rate unavailable for conversion | "The required currency conversion is unavailable." | Publish the rate or use the functional currency. |
| DEP-E-035 | VALIDATION | Asset does not satisfy any applicability rule or status excludes depreciation | "No applicable depreciation method or asset status for this calculation." | Assign an applicable method or correct the asset status. |
| DEP-E-036 | VALIDATION | Period outside the supported schedule horizon | "The requested period is outside the supported schedule range." | Narrow the period or extend the schedule horizon configuration. |
| DEP-E-037 | VALIDATION | Convention and proration basis incompatible | "The convention and proration basis cannot be combined." | Choose a compatible pair. |
| DEP-E-038 | APPROVAL | Required approval or dual control missing | "The required approval is missing." | Obtain the missing approval from a different authorized actor. |
| DEP-E-039 | APPROVAL | Required regression evidence missing or failed | "The method has not passed its required regression tests." | Correct the method or the test case and re-run. |
| DEP-E-040 | POLICY | Cap or floor prevents full depreciation by end of life | "The schedule ends above residual value because of a cap or floor." | Review the cap or floor; the schedule is released with an exception. |

## 5. Algorithms

Each algorithm states its inputs, outputs, preconditions, postconditions, steps, errors, and a worked
example. Pseudocode follows the project notation: `LET`, `IF/THEN/ELSE`, `FOR EACH`, `RETURN`,
`RAISE`, `ROUND_HALF_UP`. Money keeps its currency; mixing currencies is an error.

### 5.1 DEP-ALG-001 — Resolve the applicable method version

```text
ALGORITHM DEP-ALG-001 — Resolve the applicable method version

INPUT:
  asset: AssetDepreciationInput
  book_type: BookType
  business_date: date
  explicit_method_version_id: uuid or null
  candidate_versions: list<MethodVersion>     // published versions visible to the legal entity
OUTPUT:
  resolved: MethodVersion
  resolution_path: list<string>
  resolution_evidence: object

PRECONDITIONS:
  - asset.legal_entity_id is active
  - business_date is a valid date

POSTCONDITIONS:
  - resolved is Published and effective on business_date
  - resolved.book_type = book_type
  - resolved applies to the asset class and jurisdiction
  - resolution_path records every rule that participated

STEPS:
  1. IF explicit_method_version_id IS NOT NULL THEN
       LET candidate := FIND candidate_versions WHERE method_version_id = explicit_method_version_id
       IF candidate IS NULL OR NOT EFFECTIVE(candidate, business_date) THEN
         RAISE DEP-E-003
       RETURN candidate, ["EXPLICIT_ASSET_ASSIGNMENT"], evidence(candidate)
  2. LET by_class := candidate_versions WHERE
       asset.asset_class_id IN applicability.asset_class_ids
       AND book_type matches
       AND effective on business_date
  3. IF by_class IS EMPTY THEN RAISE DEP-E-035
  4. LET jurisdiction_path := JURISDICTION_PATH(asset.jurisdiction)   // most specific first
  5. FOR EACH jurisdiction IN jurisdiction_path:
       LET match := by_class WHERE jurisdiction IN scope
                     AND all applicability conditions hold (class, cost, in-service, book)
       IF match IS NOT EMPTY THEN
         LET chosen := match ORDER BY mandatory DESC, priority ASC, specificity DESC,
                       version_number DESC FIRST
         RETURN chosen, jurisdiction_path UP TO jurisdiction, evidence(chosen)
  6. LET global_match := by_class WHERE "GLOBAL" IN scope AND all applicability conditions hold
     IF global_match IS NOT EMPTY THEN
       RETURN newest(global_match), ["GLOBAL_FALLBACK"], evidence(global_match)
  7. RAISE DEP-E-015
```

- **Errors:** DEP-E-003 when an explicit version is missing or ineffective; DEP-E-035 when no class
  rule matches; DEP-E-015 when no jurisdiction or global rule resolves.
- **Worked example:** An asset in `AE-DU`, class `COMPUTERS`, book `BOOK`, in-service 2026-04-18.
  Candidate version 1 is scoped to `AE` and version 2 to `AE-DU`; both are effective. The path is
  `["AE-DU", "AE"]`; version 2 is chosen because `AE-DU` is more specific, and the evidence records
  the jurisdiction resolution identifier, rule priority, and version content hash.

### 5.2 DEP-ALG-002 — Generate a straight-line schedule

```text
ALGORITHM DEP-ALG-002 — Generate a straight-line schedule

INPUT:
  asset: AssetDepreciationInput
  version: MethodVersion
  book_type: BookType
  horizon_end: date
OUTPUT:
  schedule: DepreciationSchedule
  lines: list<ScheduleLine>
  exceptions: list<Exception>

PRECONDITIONS:
  - DEPRECIABLE(asset) >= 0
  - version.method_type = STRAIGHT_LINE
  - life_months >= 1

POSTCONDITIONS:
  - SUM(lines.depreciation_amount) = DEPRECIABLE
  - every line closing_carrying_amount >= residual
  - lines are ordered by period_start

STEPS:
  1. LET base := DEPRECIABLE(asset)
  2. LET periods := PERIODS(asset.in_service_date, asset.useful_life_months, version.convention)
  3. LET monthly := base / asset.useful_life_months
  4. LET accumulated := 0
  5. LET opening := asset.cost
  6. FOR EACH period IN periods:
       LET factor := PRORATION_FACTOR(period, asset, version.convention)
       LET raw := monthly * factor
       LET charge := ROUND_HALF_UP(raw, MINOR_UNITS(asset.cost.currency))
       LET charge := MIN(charge, opening - asset.residual_value.amount)
       LET charge := APPLY_CAP_FLOOR(charge, version, opening, asset.residual_value.amount)
       IF charge < 0 THEN charge := HANDLE_NEGATIVE(charge, version, opening, asset)
       LET opening := opening - charge
       LET accumulated := accumulated + charge
       APPEND LINE(period, opening + charge, charge, accumulated, opening, factor)
  7. LET last := LAST(lines)
     LET last.charge := last.charge + (base - SUM(lines.charge))
     LET last.line_type := ROUNDING when adjustment <> 0
  8. RETURN schedule, lines, exceptions
```

- **Errors:** DEP-E-007 life invalid; DEP-E-008 residual invalid; DEP-E-020 currency mismatch;
  DEP-E-021 residual floor; DEP-E-024 arithmetic invariant.
- **Worked example:** Cost 120,000.00 USD, residual 12,000.00 USD, 60 months, `FULL_MONTH`,
  in-service 2026-04-18. Monthly 1,800.00; April–December 2026 = 16,200.00; total 108,000.00; closing
  carrying amount 12,000.00. The final line is 1,800.00 and no rounding adjustment is needed.

### 5.3 DEP-ALG-003 — Generate a declining-balance schedule with switch-over

```text
ALGORITHM DEP-ALG-003 — Generate a declining-balance schedule with switch-over

INPUT:
  asset: AssetDepreciationInput
  version: MethodVersion
  annual_rate: rate or null
  factor: decimal or null
  switch_enabled: bool
OUTPUT:
  schedule: DepreciationSchedule
  lines: list<ScheduleLine>
  switch_period: int or null

PRECONDITIONS:
  - version.method_type IN (DECLINING_BALANCE, DOUBLE_DECLINING)
  - annual_rate IN (0,1) or factor > 0
  - life_months >= 1

POSTCONDITIONS:
  - SUM(lines.depreciation_amount) = DEPRECIABLE
  - closing carrying amount = residual at the end of life
  - at most one switch, and it is permanent

STEPS:
  1. LET rate := annual_rate
     IF rate IS NULL THEN rate := factor / (life_months / 12)
  2. LET opening := asset.cost
  3. LET remaining := life_months
  4. LET switched := false
  5. FOR EACH period IN PERIODS(asset.in_service_date, life_months, version.convention):
       LET factor_p := period.months / 12
       LET db := opening * rate * factor_p
       LET sl := (opening - residual) / remaining
       LET chosen := db
       IF switch_enabled AND (switched OR sl >= db) THEN
         LET chosen := sl
         LET switched := true
         LET switch_period := period.number
       LET charge := MIN(chosen, opening - residual)
       LET charge := APPLY_CAP_FLOOR(charge, version, opening, residual)
       LET charge := ROUND_HALF_UP(charge, MINOR_UNITS(currency))
       LET opening := opening - charge
       LET remaining := remaining - 1
       APPEND LINE(period, charge, switched)
  6. LET last := LAST(lines)
     LET last.charge := last.charge + (DEPRECIABLE - SUM(lines.charge))
  7. RETURN schedule, lines, switch_period
```

- **Errors:** DEP-E-009 rate invalid; DEP-E-010 switch not allowed; DEP-E-021 residual floor;
  DEP-E-024 arithmetic invariant.
- **Worked example:** Cost 120,000.00 USD, residual 12,000.00, life 60 months, 30% annual, monthly
  rate 2.5%, switch enabled. The first charge is 3,000.00. The 2026 charge is 24,451.74. At period
  29, NBV 59,062.32, remaining 32, straight-line 1,470.70 versus declining 1,476.56, so declining
  applies. At period 30, NBV 57,585.76, remaining 31, straight-line 1,470.51 versus declining
  1,439.64, so the schedule switches to 1,470.51 and stays on straight line. Total 108,000.00 and
  closing carrying amount 12,000.00.

### 5.4 DEP-ALG-004 — Generate a sum-of-years-digits schedule

```text
ALGORITHM DEP-ALG-004 — Generate a sum-of-years-digits schedule

INPUT:
  asset: AssetDepreciationInput
  version: MethodVersion
OUTPUT:
  schedule: DepreciationSchedule
  lines: list<ScheduleLine>

PRECONDITIONS:
  - version.method_type = SUM_OF_YEARS
  - life_months >= 12
  - DEPRECIABLE >= 0

POSTCONDITIONS:
  - SUM(lines.depreciation_amount) = DEPRECIABLE
  - the annual charge decreases monotonically

STEPS:
  1. LET base := DEPRECIABLE(asset)
  2. LET years := life_months / 12
  3. LET syd := years * (years + 1) / 2
  4. LET accumulated := 0
  5. FOR year FROM years DOWN TO 1:
       LET annual := base * year / syd
       LET months := MONTHS_IN_YEAR(year, life_months, asset.in_service_date, convention)
       LET monthly := annual / months
       FOR EACH period IN months:
         LET charge := ROUND_HALF_UP(monthly * factor, MINOR_UNITS)
         APPEND LINE(period, charge)
  6. LET last := LAST(lines)
     LET last.charge := last.charge + (base - SUM(lines.charge))
  7. RETURN schedule, lines
```

- **Errors:** DEP-E-007 life not a whole number of years or below 12 months; DEP-E-024 arithmetic
  invariant.
- **Worked example:** 108,000.00 USD over 5 years, SYD = 15. Charges are 36,000.00, 28,800.00,
  21,600.00, 14,400.00, and 7,200.00 USD; total 108,000.00.

### 5.5 DEP-ALG-005 — Generate a units-of-production or tiered schedule

```text
ALGORITHM DEP-ALG-005 — Generate a units-of-production or tiered schedule

INPUT:
  asset: AssetDepreciationInput
  version: MethodVersion
  usage_by_period: list<{period, units}>
  total_expected_units: decimal
  tier_bands: list<{upper_limit, rate}> or empty
OUTPUT:
  schedule: DepreciationSchedule
  lines: list<ScheduleLine>
  over_run: bool

PRECONDITIONS:
  - total_expected_units > 0
  - every units value >= 0
  - tier bands are contiguous and ascending

POSTCONDITIONS:
  - SUM(lines.depreciation_amount) <= DEPRECIABLE
  - zero usage produces zero charge
  - over-run is capped and reported

STEPS:
  1. LET base := DEPRECIABLE(asset)
  2. LET rate_per_unit := base / total_expected_units
  3. LET cumulative_units := 0
  4. LET accumulated := 0
  5. FOR EACH usage IN usage_by_period ORDER BY period:
       LET charge_raw := 0
       IF tier_bands IS NOT EMPTY THEN
         LET position := cumulative_units
         LET remaining := usage.units
         FOR EACH band IN tier_bands:
           LET width := band.upper_limit - position
           LET take := MIN(remaining, width)
           LET charge_raw := charge_raw + take * band.rate
           LET position := position + take
           LET remaining := remaining - take
           IF remaining = 0 THEN BREAK
       ELSE
         LET charge_raw := usage.units * rate_per_unit
       LET remaining_depreciable := base - accumulated
       LET charge := MIN(ROUND_HALF_UP(charge_raw, MINOR_UNITS), remaining_depreciable)
       IF charge_raw > remaining_depreciable THEN LET over_run := true
       LET accumulated := accumulated + charge
       LET cumulative_units := cumulative_units + usage.units
       APPEND LINE(usage.period, charge, usage.units)
  6. RETURN schedule, lines, over_run
```

- **Errors:** DEP-E-022 over-run; DEP-E-030 invalid tier bands; DEP-E-023 accumulated exceeds
  depreciable.
- **Worked example:** Base 108,000.00 over 300,000 units = 0.36 per unit. 24,000 units → 8,640.00.
  Tiered: 0–10,000 at 0.40 and 10,001–25,000 at 0.30; period 1 uses 6,000 → 2,400.00; period 2 uses
  6,000 (4,000 in band 1 and 2,000 in band 2) → 1,600.00 + 600.00 = 2,200.00.

### 5.6 DEP-ALG-006 — Apply conventions and proration

```text
ALGORITHM DEP-ALG-006 — Apply conventions and proration

INPUT:
  in_service_date, disposal_date or null
  life_months
  convention: MethodConvention
  fiscal_periods: list<{period_start, period_end, fiscal_year, period_number}>
OUTPUT:
  depreciable_periods: list<{period, factor, is_first, is_last}>

PRECONDITIONS:
  - in_service_date <= disposal_date when disposal_date is present
  - fiscal periods are contiguous and non-overlapping

POSTCONDITIONS:
  - SUM(factor) over full-charge equivalents = life_months
  - no period has a factor outside [0,1]
  - no period after the disposal date has a positive factor

STEPS:
  1. IF convention = FULL_MONTH THEN
       LET start := first day of the month of in_service_date
       LET end := last day of the month before disposal_date
       RETURN full factors for periods between start and end
  2. IF convention = MID_MONTH THEN
       LET first := month of in_service_date with factor 0.5
       LET last := month of disposal_date with factor 0.5
       RETURN 0.5, full factors, 0.5
  3. IF convention = NEXT_MONTH THEN
       LET start := first day of the month after in_service_date
       LET end := last day of the month before disposal_date
       RETURN full factors
  4. IF convention = HALF_YEAR THEN
       LET annual := DEPRECIABLE / (life_months / 12)
       LET first_year_amount := annual * half_year_first_fraction
       SPREAD first_year_amount evenly over periods from start to fiscal year end
       SPREAD annual over each full fiscal year
       SPREAD the remaining balance over the final periods
       RETURN factors derived from the spread amounts
  5. IF convention = ACTUAL_DAYS THEN
       FOR EACH period:
         LET held := MAX(0, MIN(period_end, disposal_date - 1) - MAX(period_start, in_service_date) + 1)
         LET days := period_end - period_start + 1 or 30
         LET factor := held / days
         APPEND period, factor
       RETURN periods
  6. IF convention = FULL_PERIOD OR NONE THEN
       RETURN full factors for the in-service periods without month adjustment
```

- **Errors:** DEP-E-037 incompatible convention and proration basis; DEP-E-006 invalid dates;
  DEP-E-019 period at or before a posted period.
- **Worked example:** 60-month asset, in-service 2026-04-18, monthly 1,800.00:
  `FULL_MONTH` 2026 = 16,200.00; `MID_MONTH` 2026 = 15,300.00; `NEXT_MONTH` 2026 = 14,400.00;
  `HALF_YEAR` 2026 = 10,800.00; `ACTUAL_DAYS` 2026 = 15,180.00. Disposal 2026-09-14 under
  `FULL_MONTH` gives 9,000.00 to August and zero thereafter.

### 5.7 DEP-ALG-007 — Calculate period depreciation for a run

```text
ALGORITHM DEP-ALG-007 — Calculate period depreciation for a run

INPUT:
  run: DepreciationRunView
  assets: list<AssetDepreciationInput>
  book_type: BookType
  period: {period_start, period_end, fiscal_year, period_number}
OUTPUT:
  results: list<{asset_id, method_version_id, amount, currency, exceptions}>
  run_total: money
  run_status: enum(Complete|Incomplete|Failed)

PRECONDITIONS:
  - run.book_type = book_type
  - period is within the run
  - every asset belongs to run.legal_entity_id

POSTCONDITIONS:
  - SUM(results.amount) = run_total for successful results
  - failed assets are listed and never silently omitted
  - no journal, account, or posting identifier is produced

STEPS:
  1. LET results := []
  2. LET failed := []
  3. FOR EACH asset IN assets ORDER BY asset.asset_id:
       TRY
         LET version := RESOLVE_METHOD(asset, book_type, period.period_end)
         LET schedule := GET_RELEASED_SCHEDULE(asset, version, period)
                        OR GENERATE_SCHEDULE(asset, version)
         LET line := schedule.lines WHERE period = period AND line_type <> COMPONENT_DISPOSAL
         LET amount := SUM(line.depreciation_amount) + EVENT_ADJUSTMENTS(asset.events, period)
         LET amount := APPLY_RESIDUAL_CAP(amount, asset)
         APPEND {asset_id, version, amount, exceptions} TO results
       CATCH error
         APPEND {asset_id, error.code, error.message} TO failed
  4. LET run_total := SUM(results.amount)
  5. LET run_status := IF failed IS EMPTY THEN Complete
                       ELSE IF results IS EMPTY THEN Failed
                       ELSE Incomplete
  6. RETURN results, run_total, run_status
```

- **Errors:** DEP-E-019 period at or before the last posted period; DEP-E-035 no applicable method;
  DEP-E-021 residual floor; DEP-E-029 asset data unavailable; DEP-E-024 invariant.
- **Worked example:** Three assets with charges 1,800.00, 1,300.00, and 900.00 USD → run total
  4,000.00 and status `Complete`. If the second asset has no applicable method, the first and third
  still calculate, the run total is 2,700.00, the status is `Incomplete`, and the second asset is
  reported with DEP-E-035.

### 5.8 DEP-ALG-008 — Apply a change in life, residual, or method

```text
ALGORITHM DEP-ALG-008 — Apply a change in life, residual, or method

INPUT:
  asset: AssetDepreciationInput
  change: MethodChange
  current_schedule: DepreciationSchedule
  new_life_months, new_residual, new_method_version (any may be null)
OUTPUT:
  new_schedule: DepreciationSchedule
  catch_up_line: ScheduleLine or null
  restatement: list<{period, original, restated, delta}> or null

PRECONDITIONS:
  - change.status = Approved
  - change.effective_date > current_schedule.last_posted_period_end unless retrospective
  - for CATCH_UP, change.impact_amount is present

POSTCONDITIONS:
  - prior periods before the effective date are unchanged
  - PROSPECTIVE: remaining base is spread over the remaining life
  - CATCH_UP: cumulative difference is recognized in the effective period
  - RETROSPECTIVE: only restatement output is produced; no released schedule is edited

STEPS:
  1. IF change.ias8_classification = PRIOR_PERIOD_ERROR THEN
       LET restatement := RESTATE(current_schedule, change)
       RETURN null, null, restatement
  2. LET elapsed := COMPLETED_MONTHS(current_schedule, change.effective_date)
  3. LET accumulated := current_schedule.accumulated_at(change.effective_date)
  4. LET nbv := current_schedule.cost - accumulated
  5. LET remaining := new_life_months - elapsed
  6. IF change.treatment = PROSPECTIVE THEN
       LET monthly := (nbv - new_residual) / remaining
       LET new_schedule := BUILD_SCHEDULE(nbv, new_residual, remaining, monthly,
                                          change.effective_date, new_method_version)
  7. ELSE IF change.treatment = CATCH_UP THEN
       LET would_be := (current_schedule.cost - new_residual) * elapsed / new_life_months
       LET catch_up := would_be - accumulated
       LET monthly := (current_schedule.cost - new_residual - would_be) / remaining
       LET catch_up_line := LINE(change.effective_date, catch_up, CATCH_UP)
       LET new_schedule := BUILD_SCHEDULE(nbv - catch_up, new_residual, remaining,
                                          monthly, change.effective_date, new_method_version,
                                          catch_up_line)
  8. MARK current_schedule Superseded, new_schedule.supersedes_schedule_id := current_schedule.id
  9. RETURN new_schedule, catch_up_line, null
```

- **Errors:** DEP-E-019 effective date in a posted period; DEP-E-018 negative catch-up; DEP-E-038
  catch-up or retrospective approval missing; DEP-E-006 classification incompatible with treatment.
- **Worked example (prospective):** 120,000.00 USD, residual 0.00, old life 60 months, 24 months
  depreciated at 2,000.00 (48,000.00 accumulated), new total life 40 months → remaining 72,000.00
  over 16 months = 4,500.00. **Catch-up:** would-be 72,000.00, actual 48,000.00, catch-up 24,000.00
  at month 25, remaining 48,000.00 over 16 months = 3,000.00.

### 5.9 DEP-ALG-009 — Generate a formula-based schedule

```text
ALGORITHM DEP-ALG-009 — Generate a formula-based schedule

INPUT:
  asset: AssetDepreciationInput
  version: MethodVersion
  formula: MethodFormula
  period_range: list<Period>
OUTPUT:
  schedule: DepreciationSchedule
  lines: list<ScheduleLine>
  executions: list<ExecutionReference>

PRECONDITIONS:
  - formula.status = Bound
  - script version is Published in the DEPRECIATION domain
  - every declared input can be sourced locally

POSTCONDITIONS:
  - each line amount equals a normalized declared output
  - no partial schedule exists after a failed execution
  - the script version, execution hash, and input hash are recorded

STEPS:
  1. FOR EACH period IN period_range:
       LET inputs := {}
       FOR EACH declared_input IN formula.declared_inputs:
         LET inputs[name] := SOURCE(declared_input, asset, version, period)
         IF inputs[name] IS NULL AND declared_input.required THEN RAISE DEP-E-011
       LET result := EXECUTE_CSL(formula.script_version_id, inputs, context(version, asset, period))
       IF result.status <> SUCCESS THEN
         IF formula.failure_policy = USE_CONFIGURED_FALLBACK THEN
           RETURN GENERATE_FALLBACK_SCHEDULE(asset, formula.fallback_method_version_id, period_range)
         ELSE
           RAISE DEP-E-013
       FOR EACH declared_output IN formula.declared_outputs:
         IF result.outputs[declared_output.name] IS NULL AND declared_output.required THEN
           RAISE DEP-E-013
         IF NOT IN_RANGE(result.outputs[name], declared_output) THEN RAISE DEP-E-013
       LET charge := NORMALIZE(result.outputs["DEPRECIATION"], formula.normalization_rule, currency)
       LET charge := MIN(charge, NBV_open - residual)
       IF charge < 0 AND NOT negative_allowed THEN RAISE DEP-E-018
       APPEND LINE(period, charge, result.execution_hash)
       APPEND EXECUTION_REFERENCE(result.execution_id, result.execution_hash) TO executions
  2. LET last := LAST(lines)
     LET last.charge := last.charge + (DEPRECIABLE - SUM(lines.charge))
  3. RETURN schedule, lines, executions
```

- **Errors:** DEP-E-011 contract incomplete; DEP-E-012 script unavailable; DEP-E-013 execution or
  output failure; DEP-E-014 non-determinism; DEP-E-018 negative result; DEP-E-021 residual floor.
- **Worked example:** Formula `DEPRECIATION = MAX(DEPRECIABLE / LIFE_MONTHS, NBV_OPEN × 0.02)`, cost
  60,000.00, residual 0.00, life 60, so straight-line 1,000.00. Month 1: maximum of 1,000.00 and
  1,200.00 = 1,200.00. Month 2: 1,176.00. Month 3: 1,152.48. Month 10: 1,000.50. Month 11:
  the 2% amount is 980.49, so the straight-line 1,000.00 applies and continues thereafter.

### 5.10 DEP-ALG-010 — Generate component schedules

```text
ALGORITHM DEP-ALG-010 — Generate component schedules

INPUT:
  asset: AssetDepreciationInput with components
  component_allocations: list<ComponentAllocation>
OUTPUT:
  asset_schedule: DepreciationSchedule
  component_schedules: list<DepreciationSchedule>
  exceptions: list<Exception>

PRECONDITIONS:
  - SUM(component.cost) = asset.cost
  - SUM(component.residual) = asset.residual_value
  - every component has a published method version

POSTCONDITIONS:
  - asset line amount = SUM(component line amounts) for every period
  - asset cost and accumulated depreciation equal the component sums
  - a disposed component stops on its disposal date

STEPS:
  1. VALIDATE_COMPONENTS(asset, component_allocations)
  2. FOR EACH component IN component_allocations ORDER BY component.component_id:
       LET schedule := GENERATE_SCHEDULE(component.view, component.method_version)
       APPEND schedule
  3. FOR EACH period IN UNION(component periods):
       LET amount := SUM(schedule.line[period].amount for each active component)
       APPEND asset LINE(period, amount)
  4. IF a component is disposed THEN
       REMOVE its future lines and record COMPONENT_DISPOSAL on the asset schedule
  5. RETURN asset_schedule, component_schedules, exceptions
```

- **Errors:** DEP-E-028 component reconciliation; DEP-E-021 residual floor; DEP-E-029 asset data
  unavailable.
- **Worked example:** Building 960,000.00 over 480 months = 2,000.00; lift 120,000.00 over 240 =
  500.00; HVAC 120,000.00 over 120 = 1,000.00. Asset monthly 3,500.00, annual 42,000.00, total cost
  1,200,000.00.

### 5.11 DEP-ALG-011 — Generate a group or composite pool schedule

```text
ALGORITHM DEP-ALG-011 — Generate a group or composite pool schedule

INPUT:
  pool: GroupPool
  members: list<AssetDepreciationInput>
  period_range: list<Period>
OUTPUT:
  pool_schedule: DepreciationSchedule
  member_allocations: list<ScheduleLine>

PRECONDITIONS:
  - pool.member_asset_ids = members.asset_ids
  - all members share book type and currency
  - pool.pool_cost > 0

POSTCONDITIONS:
  - SUM(member_allocations.amount) = pool_schedule line amount
  - composite_rate = reference_annual_depreciation / pool_cost
  - retirement basis is reported and not posted

STEPS:
  1. LET reference := 0
     FOR EACH member IN members:
       LET reference := reference + DEPRECIABLE(member) / (member.life_months / 12)
  2. LET pool_cost := SUM(members.cost)
  3. LET rate := reference / pool_cost
  4. LET accumulated := 0
  5. FOR EACH period IN period_range:
       LET base := pool_cost - accumulated
       LET pool_charge := ROUND_HALF_UP(base * rate * period.months / 12, MINOR_UNITS)
       LET pool_charge := MIN(pool_charge, pool_cost - pool.residual_value - accumulated)
       LET allocations := ALLOCATE(pool_charge, members, pool.allocation_basis)
       LET accumulated := accumulated + pool_charge
       APPEND pool LINE(period, pool_charge)
       APPEND member allocations
  6. ON member retirement:
       LET member_accumulated := ALLOCATED_ACCUMULATED(member)
       LET retirement_basis := member.cost - member_accumulated
       REPORT retirement_basis, proceeds
  7. RETURN pool_schedule, member_allocations
```

- **Errors:** DEP-E-030 invalid pool; DEP-E-028 allocation mismatch; DEP-E-020 currency mismatch.
- **Worked example:** A 60,000.00 over 60 months → 1,000.00/month; B 40,000.00 over 40 months →
  1,000.00/month; pool cost 100,000.00; reference annual 24,000.00; composite rate 24.00%; monthly
  pool charge 2,000.00; A 1,200.00 and B 800.00 under `COST`. After 24 months A has 28,800.00
  accumulated; with proceeds 30,000.00 the retirement basis is 31,200.00 and FAS determines the
  1,200.00 loss.

### 5.12 DEP-ALG-012 — Validate and release a schedule

```text
ALGORITHM DEP-ALG-012 — Validate and release a schedule

INPUT:
  calculation: DepreciationCalculation
  schedules: list<DepreciationSchedule>
  actor: authorized user
OUTPUT:
  release_result: enum(Released|Blocked)
  evidence: object
  exceptions: list<Exception>

PRECONDITIONS:
  - calculation.status = Calculated
  - actor has release authority

POSTCONDITIONS:
  - every schedule is Released and immutable, or no schedule is released
  - evidence contains the input hash, method version, validation results, and timestamps
  - evt.dep.schedule.calculated is published only on success

STEPS:
  1. FOR EACH schedule IN schedules:
       CHECK SUM(lines.amount) = schedule.total_depreciation
       CHECK schedule.total_depreciation <= schedule.depreciable_base
       CHECK every line closing >= residual
       CHECK every line opening - amount = closing
       CHECK SUM(cost_center_split.amount) = line.amount
       CHECK component and pool reconciliation
       CHECK schedule.currency = calculation.book.currency
       IF any CHECK fails THEN
         APPEND finding TO exceptions
  2. IF any blocking exception exists THEN
       SET calculation.status := Failed
       RAISE DEP-E-024
  3. FOR EACH schedule: SET status := Released, released_at := now, released_by := actor
  4. SET calculation.status := Released
  5. LET evidence := {input_hash, method_versions, checks, actor, released_at,
                      exception_codes}
  6. PUBLISH evt.dep.schedule.calculated
  7. RETURN Released, evidence, exceptions
```

- **Errors:** DEP-E-024 arithmetic or evidence failure; DEP-E-021 residual breach; DEP-E-020 currency
  mismatch; DEP-E-033 schedule already released; DEP-E-038 release authority missing.
- **Worked example:** The 60-line straight-line schedule totals 108,000.00 against a depreciable base
  of 108,000.00, every closing amount is at or above 12,000.00, and the currency is USD. Release
  succeeds, the evidence hash is `sha256:...`, and `evt.dep.schedule.calculated` carries the
  calculation and schedule identifiers with 16,200.00 for 2026.

## 6. End-to-End Processes

### 6.1 DEP-PROC-001 — Define and publish a built-in method

- **Trigger:** A new accounting or tax depreciation pattern is required.
- **Actors:** Method Author, Method Reviewer, Method Approver, Method Publisher.
- **Steps:**
  1. The author creates a `DepreciationMethod` with a unique code, type, scope, and book type.
  2. The author creates version 1, enters life, residual, rate or factor, convention, proration,
     cap, floor, and rounding, and records applicability rules.
  3. The module validates completeness, bounds, convention compatibility, and applicability.
  4. The author submits; the content hash is sealed; a reviewer who is not the author reviews and
     either rejects to `Draft` or approves.
  5. The approver approves; the publisher publishes with an effective date.
  6. `evt.dep.method.published` is emitted; a calculation effective on or after the date resolves the
     version.
- **Outputs:** A published method version with approvals and a content hash.
- **Controls:** SoD, effective-window validation, approval evidence.
- **Interfaces:** EXT-DEP-FAS-01 (informative for FAS availability), DEP-ALG-001.

### 6.2 DEP-PROC-002 — Build and publish a formula method

- **Trigger:** A local or specialized calculation cannot be expressed with built-in parameters.
- **Actors:** Method Author, Method Reviewer, CSL script author (external role), Controller.
- **Steps:**
  1. The author declares the formula inputs and outputs, including `DEPRECIATION`.
  2. The author binds a published CSL script version in the `DEPRECIATION` domain.
  3. The module validates the contract, runs the test fixtures twice, and compares execution hashes.
  4. The author submits; the reviewer checks the logic, the declared sources, the output ranges, and
     the fallback policy.
  5. Dual control applies; two distinct approvers approve; the publisher publishes.
  6. A calculation executes the bound script, records the execution identity and hash, and normalizes
     the output to the book currency.
- **Outputs:** A published formula method with test evidence and a bound script version.
- **Controls:** Determinism validation, dual control, fallback test.
- **Interfaces:** EXT-DEP-CSL-01, DEP-ALG-009.

### 6.3 DEP-PROC-003 — Register and approve a jurisdiction tax method

- **Trigger:** A tax authority publishes or changes a depreciation rule that the business must apply.
- **Actors:** Tax Accountant, Jurisdiction Reviewer, Controller, Method Publisher.
- **Steps:**
  1. The tax accountant records the jurisdiction, book type, effective window, mandatory flag,
     source citation, and legal review date.
  2. The jurisdiction reviewer confirms the source and the review due date; the module rejects a
     missing or stale review.
  3. The tax accountant defines parameters and applicability for the relevant asset classes.
  4. The method is validated and approved under dual control; the publisher publishes it.
  5. The module resolves the method for assets in that jurisdiction and book, records the resolution
     path, and reports any asset with no applicable method.
- **Outputs:** A jurisdiction method register entry, resolution evidence, and coverage exceptions.
- **Controls:** Source evidence, legal review, mandatory protection, dual control.
- **Interfaces:** EXT-DEP-JUR-01, DEP-ALG-001.

### 6.4 DEP-PROC-004 — Monthly depreciation calculation for a run

- **Trigger:** FAS starts the period depreciation run.
- **Actors:** Calculation Operator, Fixed Asset Accountant, FAS Interface Process.
- **Steps:**
  1. FAS supplies the run scope, period, book type, and asset snapshots.
  2. DEP resolves each asset's method version and validates applicability and status.
  3. DEP calculates or retrieves each released schedule line for the period.
  4. DEP applies residual, cap, floor, and rounding rules and returns per-asset amounts, exceptions,
     and the run total.
  5. DEP validates and releases the calculation and publishes `evt.dep.schedule.calculated`.
  6. FAS posts the run using its own templates; DEP stores the calculated amounts and receives
     `evt.fas.depreciation.posted` as evidence that the amounts were posted.
- **Outputs:** A released calculation, per-asset amounts, run total, and exceptions.
- **Controls:** Period control, validation, idempotency, no-posting boundary.
- **Interfaces:** EXT-DEP-FAS-01, EXT-DEP-FAS-02, DEP-ALG-007, DEP-ALG-012.

### 6.5 DEP-PROC-005 — Change useful life, residual, or method

- **Trigger:** Annual review, impairment review, a change in expected use, or a statutory change.
- **Actors:** Fixed Asset Accountant, Controller, Financial Reporting Manager.
- **Steps:**
  1. The accountant records the change, effective date, old and new values, and justification.
  2. The module classifies the change as a change in estimate, prior-period error, policy change, or
     statutory change; the default is change in estimate and prospective treatment.
  3. The module calculates the impact and previews the new schedule.
  4. The approver approves; retrospective or catch-up treatment requires the additional approvals.
  5. The module produces a new schedule version, marks the old schedule `Superseded`, and leaves
     prior periods unchanged.
  6. FAS applies the new amounts from the effective period; no posting is made by DEP.
- **Outputs:** A change record, impact evidence, and a new schedule version.
- **Controls:** IAS 8 classification, approval, period control, audit trail.
- **Interfaces:** EXT-DEP-FAS-01, DEP-ALG-008.

### 6.6 DEP-PROC-006 — Roll back a method version after a defect

- **Trigger:** A published method produces an incorrect calculation or an incorrect parameter.
- **Actors:** Controller, Method Publisher, Method Reviewer, Auditor.
- **Steps:**
  1. The issue is recorded with the affected calculations and schedules.
  2. The team identifies the last correct version and prepares a new version that restores its
     content.
  3. The new version is reviewed, approved under dual control when high impact, and published with a
     future effective date.
  4. The defective version becomes `Superseded`; released schedules that used it are marked for
     correction and remain readable.
  5. Corrected calculations are produced for affected future periods; prior posted periods are
     corrected only through an approved retrospective process in FAS and GNL.
- **Outputs:** A rollback version, affected-schedule register, and correction evidence.
- **Controls:** No deletion, no retroactive schedule edit, approval, audit.
- **Interfaces:** EXT-DEP-FAS-01, DEP-ALG-008.

### 6.7 DEP-PROC-007 — Annual method review and regression

- **Trigger:** Annual policy review, tax review due date, or a version change.
- **Actors:** Fixed Asset Accountant, Tax Accountant, Method Reviewer, Financial Reporting Manager.
- **Steps:**
  1. The module lists methods by jurisdiction, book, class, last review date, and review due date.
  2. The team reviews lives, residuals, conventions, rates, and applicability against current
     practice and current sources.
  3. Test cases are updated and the regression suite is run for each method version.
  4. Changes are raised as new versions; unchanged methods are re-approved for the review period.
  5. The review evidence is retained; overdue reviews are escalated.
- **Outputs:** Review register, regression evidence, and change or re-approval records.
- **Controls:** Review due dates, regression gate, approval.
- **Interfaces:** EXT-DEP-CSL-01 (formula methods), DEP-ALG-012.

### 6.8 DEP-PROC-008 — Standalone what-if comparison

- **Trigger:** Method selection, policy discussion, or tax planning without a production run.
- **Actors:** Fixed Asset Accountant, Tax Accountant, Controller.
- **Steps:**
  1. The user enters asset fixtures or selects a released asset snapshot.
  2. The user selects two or more published method versions and a period range.
  3. The module calculates previews, compares first-period, peak, final, total, and closing
     carrying amounts, and reports differences.
  4. The user exports the comparison with method versions and hashes; no schedule is released and no
     event is emitted.
- **Outputs:** A `MethodComparison` and an exportable comparison worksheet.
- **Controls:** Preview isolation, no posting basis, method version traceability.
- **Interfaces:** EXT-DEP-FAS-01 (only when a released snapshot is used), DEP-ALG-002, DEP-ALG-003.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: FAS, CSL, and JUR; their contracts are defined in §7.2 and §7.3.
Optional peer: MCR; degraded modes are defined in §7.7. Every external entity used normatively is
defined as a local External Entity View in §2.2, and every interface has a local contract, stub, and
conformance scenario in §7.8.

DEP owns the method catalog and the arithmetic of depreciation. It does not own the asset register,
the depreciation run, the accounting period, the journal, the currency, the script, or the
jurisdiction hierarchy. **DEP posts no journals.** FAS posts every depreciation, revaluation,
impairment, and disposal entry. There is no GNL interface in this specification, and no DEP output
carries an account code or account purpose.

| Data | DEP ownership | Source |
|---|---|---|
| Methods, versions, parameters, conventions, formulas, applicability, jurisdiction scope | Owns | DEP |
| Approvals, changes, tests, calculations, schedules, lines, comparisons | Owns | DEP |
| Book type definitions and rounding policy | Owns | DEP |
| Component allocations and group pools | Owns | DEP |
| Asset identity, cost, residual, life, status, in-service date, class, location | Reads and snapshots | FAS |
| Asset events, usage data, last posted period | Reads and snapshots | FAS |
| Depreciation run scope and period | Reads | FAS |
| Published script version, contract, and execution result | Reads and records identity | CSL |
| Jurisdiction path, rule pack, method rules, source evidence | Reads and records resolution evidence | JUR |
| Currency scale, rounding mode, exchange rate | Reads | MCR |
| Legal entity, functional currency, fiscal calendar | Reads | Organization master and GNL |
| Approval policy | Reads and records applied policy | Governance |

Boundary rules:

1. DEP never creates, edits, transfers, disposes, revalues, impairs, or retires an asset. Those are FAS
   decisions; DEP receives their effect as an effective-dated input.
2. DEP never owns, starts, sequences, locks, or closes a depreciation run. FAS decides the assets in
   the run and the posting date.
3. DEP never posts a journal, creates a journal identifier, or writes posted status. It records
   posted status only from FAS evidence.
4. DEP never interprets tax law. A tax parameter is configuration with a jurisdiction, source,
   review date, and effective window; its correctness is a tax review responsibility.
5. DEP never edits a script, a jurisdiction pack, a currency, a rate, or a legal entity. It stores
   references and the evidence needed to reproduce a calculation.
6. DEP never changes a released schedule in place. A correction is a new schedule version that
   supersedes the old one.
7. DEP never shares method state between book and tax books; each schedule is independent.

| Peer | Classification | Supplied to DEP | Consumed by DEP through | Degraded mode |
|---|---|---|---|---|
| FAS | Required | Asset, class, run, event, usage, and last-posted data; acceptance of schedules and period amounts | EXT-DEP-FAS-02 inbound, EXT-DEP-FAS-01 outbound, `evt.fas.*` | Calculator and method registry only; no production run |
| CSL | Required for formula methods | Published script version and deterministic execution result | EXT-DEP-CSL-01 | Formula methods disabled; built-in and parameterized methods continue |
| JUR | Required for tax and jurisdiction methods | Jurisdiction path, rule pack, method rules, source evidence | EXT-DEP-JUR-01 | Local jurisdiction list and default tax method with manual evidence |
| MCR | Optional | Currency scale, rounding mode, exchange rate | EXT-DEP-MCR-01 | Local currency table; functional currency only |

### 7.2 Required Inbound Interfaces

This section defines the inbound data and execution contracts that DEP consumes. Each is locally
specified, versioned, and stubbed. DEP initiates some requests (FAS-02, CSL-01, JUR-01, MCR-01) but the
contract is "inbound" because the business data flows into DEP.

#### 7.2.1 EXT-DEP-FAS-02 — Read asset, class, run, and event data (v1.0.0)

- **Direction:** Request outbound DEP → FAS; response inbound FAS → DEP.
- **Dependency:** Required.
- **Owner:** FAS (owns assets, classes, runs, events, and posted depreciation evidence).
- **Purpose:** Supply the asset facts, class policy, run context, usage, events, and last posted
  period that a calculation needs, as one consistent snapshot.
- **Trigger:** Every schedule, period, preview, or comparison calculation; method applicability
  validation.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "legal_entity_id": "uuid",
    "book_type": "BOOK",
    "asset_ids": ["uuid"],
    "as_of_date": "2026-09-30",
    "include_components": true,
    "include_usage": true,
    "include_events_since": "2025-01-01",
    "include_last_posted_period": true
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "read_at": "2026-10-02T08:15:00+04:00",
    "assets": [
      {
        "asset_id": "uuid",
        "asset_number": "FAS-000421",
        "asset_class_id": "uuid",
        "asset_class_code": "COMPUTERS",
        "description": "Server equipment",
        "status": "Active",
        "in_service_date": "2026-04-18",
        "capitalization_date": "2026-04-18",
        "cost": {"amount": "120000.00", "currency": "USD"},
        "residual_value": {"amount": "12000.00", "currency": "USD"},
        "useful_life_months": 60,
        "assigned_method_code": "SL-60M",
        "book_type": "BOOK",
        "jurisdiction": {"country_code": "AE", "subdivision_code": "AE-DU",
                          "free_zone_code": null},
        "cost_center_id": "uuid",
        "accumulated_impairment": {"amount": "0.00", "currency": "USD"},
        "components": [],
        "usage": {"total_expected_units": null, "units_used_to_date": null,
                  "period_units": [], "as_of_date": null},
        "events": [],
        "last_posted_period": {"period_start": "2026-08-01", "period_end": "2026-08-31",
                               "depreciation_amount": {"amount": "1800.00", "currency": "USD"},
                               "journal_reference": "JE-2026-00871"}
      }
    ],
    "class_policies": [
      {"asset_class_id": "uuid", "asset_class_code": "COMPUTERS",
       "default_method_code": "SL-60M", "default_life_range_months": {"min": 24, "max": 120},
       "residual_policy": "PERCENT_OF_COST", "component_accounting": false,
       "book_types_supported": ["BOOK", "TAX"]}
    ],
    "errors": []
  }
  ```
- **Success result:** A snapshot for every requested asset, with class policy and events; the snapshot
  is stored as `AssetDepreciationInput` with `source_hash`.
- **Business errors:** DEP-E-029 asset, class, event stream, or snapshot unavailable; DEP-E-032
  calculation not found; DEP-E-020 currency mismatch. The adapter maps peer errors to these codes and
  preserves the peer reference in the exception detail.
- **Idempotency:** Read-only; repeating the request returns the current snapshot. DEP compares
  `source_hash`; a different hash under the same calculation is a new input and requires a new
  `request_id`.
- **Timing:** At calculation start; the snapshot is immutable for that calculation. A later FAS change
  does not alter the stored snapshot.
- **Standalone stub:** A local fixture file with at least six assets covering straight line,
  declining balance, units of production, component, group pool, and held-for-sale status; two asset
  classes; one asset with a foreign currency; one asset with a revaluation and impairment; one asset
  with no method. The stub returns deterministic data and a deterministic `source_hash`.
- **Data ownership:** DEP stores the asset identifiers and the snapshot fields it uses, with the read
  timestamp and hash. FAS remains the owner of the asset and may change it after the snapshot;
  subsequent calculations read a new snapshot.
- **Conformance scenarios:**
  1. Active computer with cost 120,000.00 USD, residual 12,000.00, life 60, in-service 2026-04-18 →
     snapshot accepted; a straight-line schedule can be calculated.
  2. Asset with components whose costs sum to 1,200,000.00 AED → components returned; the component
     validation passes.
  3. Asset not found in the legal entity → an empty asset list with an error; DEP raises DEP-E-029
     and starts no calculation.
  4. FAS returns a currency different from the book currency → DEP raises DEP-E-020 and calculates
     nothing.

#### 7.2.2 EXT-DEP-CSL-01 — Execute a formula method (v1.0.0) — Required for formula methods

- **Direction:** Request outbound DEP → CSL; response inbound CSL → DEP.
- **Dependency:** Required for `FORMULA` methods; not used by built-in methods.
- **Owner:** CSL (owns the script, its version, execution, and determinism).
- **Purpose:** Execute one published script version with the declared inputs for one period and
  return the declared outputs, warnings, and execution evidence.
- **Trigger:** Each period of a formula-based schedule, formula validation, and test execution.
- **Request:**
  ```json
  {
    "execution_id": "uuid",
    "script_version_id": "uuid",
    "script_code": "DEP-ACCEL-150",
    "domain": "DEPRECIATION",
    "context": {
      "method_version_id": "uuid",
      "asset_id": "uuid",
      "period_start": "2026-04-01",
      "period_end": "2026-04-30",
      "period_number": 1
    },
    "inputs": {
      "COST": {"type": "money", "value": {"amount": "60000.00", "currency": "USD"}},
      "RESIDUAL": {"type": "money", "value": {"amount": "0.00", "currency": "USD"}},
      "USEFUL_LIFE_MONTHS": {"type": "int", "value": 60},
      "NBV_OPEN": {"type": "money", "value": {"amount": "60000.00", "currency": "USD"}},
      "PRORATION_FACTOR": {"type": "decimal", "value": "1.000000"}
    },
    "expected_outputs": ["DEPRECIATION", "ACCUMULATED", "CLOSING_NBV"],
    "limits": {"max_steps": 100000}
  }
  ```
- **Response:**
  ```json
  {
    "execution_id": "uuid",
    "script_version_id": "uuid",
    "status": "SUCCESS",
    "outputs": {
      "DEPRECIATION": {"type": "money", "value": {"amount": "1200.00", "currency": "USD"}},
      "ACCUMULATED": {"type": "money", "value": {"amount": "1200.00", "currency": "USD"}},
      "CLOSING_NBV": {"type": "money", "value": {"amount": "58800.00", "currency": "USD"}}
    },
    "warnings": [],
    "execution_hash": "sha256:...",
    "executed_at": "2026-10-02T08:15:02+04:00",
    "error": null
  }
  ```
- **Success result:** All declared required outputs present and within their declared ranges; the
  execution hash is recorded on the schedule line and calculation.
- **Business errors:** DEP-E-012 script not published, retired, or wrong domain; DEP-E-013 execution
  failure or output contract violation; DEP-E-014 non-determinism or prohibited operation; DEP-E-011
  input cannot be sourced. Peer errors are mapped to these codes with the peer reference retained.
- **Idempotency:** `execution_id` is unique. A replay with the same inputs returns the original
  outputs and hash; the same `execution_id` with different inputs is rejected with DEP-E-025.
- **Timing:** Synchronous per period, before a formula line is stored. A failed execution produces no
  partial schedule.
- **Standalone stub:** A deterministic local evaluator that supports the declared arithmetic subset
  (add, subtract, multiply, divide, minimum, maximum, rounding) over the declared inputs. It returns
  the same hash for the same inputs, rejects undeclared names, and simulates failures for two fixture
  cases.
- **Data ownership:** DEP stores the script version identifier, execution identifier, execution hash,
  declared outputs, and warnings. CSL owns the script and the execution record; DEP does not store
  script source.
- **Conformance scenarios:**
  1. Valid inputs for month 1 → `DEPRECIATION` 1,200.00 USD, `CLOSING_NBV` 58,800.00 USD, execution
     hash recorded.
  2. Script version in `Draft` → DEP-E-012; no schedule line is created.
  3. Execution returns `DEPRECIATION` as text or omits `CLOSING_NBV` → DEP-E-013; the calculation
     fails and no partial schedule is released.
  4. Two identical executions → same outputs and same execution hash; a replay under the same
     `execution_id` returns the original result.

#### 7.2.3 EXT-DEP-JUR-01 — Resolve the depreciation jurisdiction and rule pack (v1.0.0)

- **Direction:** Request outbound DEP → JUR; response inbound JUR → DEP.
- **Dependency:** Required for `TAX`, `STATUTORY`, and jurisdiction-scoped methods; optional for
  purely global `BOOK` methods.
- **Owner:** JUR (owns jurisdiction hierarchy, assignments, rule packs, and resolution).
- **Purpose:** Return the effective depreciation rule pack and method rules for an asset's
  jurisdiction, book type, class, and date, with source and mandatory evidence.
- **Trigger:** Jurisdiction method registration, method resolution, and any calculation for a book
  type that requires a jurisdiction.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "legal_entity_id": "uuid",
    "domain": "DEPRECIATION",
    "book_type": "TAX",
    "asset_class_code": "COMPUTERS",
    "jurisdiction": {"country_code": "AE", "subdivision_code": "AE-DU",
                      "free_zone_code": null},
    "as_of_date": "2026-06-30",
    "include_inherited": true
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "resolution_id": "uuid",
    "jurisdiction_path": ["GLOBAL", "GCC", "AE", "AE-DU"],
    "rule_pack": {
      "rule_pack_id": "uuid", "version": "2025.1", "domain": "DEPRECIATION",
      "effective_from": "2025-01-01", "effective_to": null,
      "source_citation": "Authority guidance reference",
      "legal_review_date": "2025-11-15", "mandatory": true
    },
    "method_rules": [
      {"method_code": "AE-TAX-SL-20Y", "book_type": "TAX", "mandatory": true,
       "allowed_life_min": 12, "allowed_life_max": 480, "residual_rule": "ZERO",
       "rate": null, "convention_code": "FULL_MONTH",
       "effective_from": "2025-01-01", "effective_to": null}
    ],
    "evidence_hash": "sha256:...",
    "errors": []
  }
  ```
- **Success result:** One rule pack and the applicable method rules, with a resolution path and
  evidence hash; DEP records both on the method jurisdiction record and calculation.
- **Business errors:** DEP-E-015 jurisdiction unresolved or no rule; DEP-E-016 mandatory method lacks
  source or review; DEP-E-017 override not authorized. Peer errors map to these codes.
- **Idempotency:** Read-only; repeating the request returns the current resolution. A changed rule
  pack produces a new `evidence_hash` and requires a new calculation.
- **Timing:** At method registration and at each calculation for a jurisdiction-required book.
- **Standalone stub:** A local jurisdiction table with `GLOBAL`, `GCC`, `AE`, `AE-DU`, `AE-AJ`,
  `SA`, `QA`, `OM`, `BH`, `KW` and a default depreciation pack per book type. It resolves the most
  specific configured entry, returns a deterministic `resolution_id` and evidence hash, and returns
  DEP-E-015 when no entry exists.
- **Data ownership:** DEP stores the resolution identifier, path, rule-pack version, source citation,
  legal review date, mandatory flag, evidence hash, and the method rule that applied. JUR remains the
  owner of the hierarchy and packs.
- **Conformance scenarios:**
  1. Asset in `AE-DU`, book `TAX`, date 2026-06-30 → path `GLOBAL → GCC → AE → AE-DU`, mandatory
     pack returned, method rule `AE-TAX-SL-20Y` applicable.
  2. Asset in `SA`, book `TAX` with no Saudi pack → DEP-E-015; the calculation fails and the
     jurisdiction is named.
  3. Rule pack effective 2027-01-01 requested for 2026-06-30 → the prior pack applies and the
     response records the prior version.
  4. Override of a mandatory rule without approval → DEP-E-017; the mandatory rule remains the
     resolution.

#### 7.2.4 EXT-DEP-MCR-01 — Currency and rate view (v1.0.0) — Optional

- **Direction:** Request outbound DEP → MCR; response inbound MCR → DEP.
- **Dependency:** Optional.
- **Owner:** MCR.
- **Purpose:** Supply currency minor units and rounding mode, and an approved rate when a book
  currency differs from an asset currency.
- **Trigger:** Calculation currency validation and any required conversion.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "currencies": ["USD", "AED", "KWD"],
    "rate_requests": [
      {"from_currency": "USD", "to_currency": "AED", "rate_type": "SPOT",
       "effective_date": "2026-04-18"}
    ]
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "currencies": [
      {"code": "USD", "minor_units": 2, "rounding_mode": "HALF_UP", "active": true},
      {"code": "AED", "minor_units": 2, "rounding_mode": "HALF_UP", "active": true},
      {"code": "KWD", "minor_units": 3, "rounding_mode": "HALF_UP", "active": true}
    ],
    "rates": [
      {"from_currency": "USD", "to_currency": "AED", "rate_type": "SPOT",
       "effective_date": "2026-04-18", "rate": "3.672500000000", "status": "Published"}
    ],
    "errors": []
  }
  ```
- **Success result:** Every requested currency is returned with its scale and rounding mode; every
  required rate is published for the date.
- **Business errors:** DEP-E-034 currency or rate unavailable; DEP-E-020 currency mismatch.
- **Idempotency:** Read-only; no business effect.
- **Timing:** At calculation start, before rounding or conversion; the rate and date are recorded.
- **Standalone stub:** The local currency table in §2.2.7 plus fixed rates for USD/AED, USD/SAR, and
  USD/KWD, with `Published` status and deterministic values.
- **Data ownership:** DEP stores the currency code, scale, rounding mode, rate, rate type, and
  effective date used on the calculation. MCR owns the currency master and rates.
- **Conformance scenarios:**
  1. USD book → minor units 2 and half-up; a 1,800.00 USD charge is stored with two decimals.
  2. KWD book → minor units 3; a 1,000.000 KWD charge keeps three decimals.
  3. Rate request for a date with no published rate → DEP-E-034; the calculation fails without a
     converted amount.

### 7.3 Provided Outbound Interfaces

#### 7.3.1 EXT-DEP-FAS-01 — Provide a depreciation schedule and period amounts (v1.0.0)

**Consumer alias:** FAS's local `EXT-FAS-DEP-01`; the integration adapter maps the two identifiers.

- **Direction:** Request inbound FAS → DEP; response outbound DEP → FAS.
- **Dependency:** Required.
- **Owner:** DEP (owns the calculation result); FAS owns the asset, the run, and the posting.
- **Purpose:** Return a released or provisional schedule, per-period amounts, totals, exceptions,
  method version, jurisdiction evidence, and input hash so that FAS can run depreciation and post it.
- **Trigger:** Asset setup, schedule request, period depreciation run, change recalculation, preview,
  or comparison.
- **Request:**
  ```json
  {
    "request_id": "uuid",
    "request_type": "SCHEDULE",
    "legal_entity_id": "uuid",
    "ledger_id": "uuid",
    "book_type": "BOOK",
    "asset_ids": ["uuid"],
    "period": {"period_start": "2026-09-01", "period_end": "2026-09-30",
                "fiscal_year": 2026, "period_number": 9},
    "as_of_date": "2026-09-30",
    "include_preview": false,
    "method_version_id": null,
    "options": {"rounding_mode": null, "include_posting_basis": true}
  }
  ```
- **Response:**
  ```json
  {
    "request_id": "uuid",
    "calculation_id": "uuid",
    "status": "RELEASED",
    "book_type": "BOOK",
    "currency": "USD",
    "method": {
      "method_code": "SL-60M",
      "method_version_id": "uuid",
      "version_number": 1,
      "content_hash": "sha256:...",
      "jurisdiction_path": ["GLOBAL"],
      "jurisdiction_evidence_hash": null
    },
    "schedules": [
      {
        "schedule_id": "uuid",
        "asset_id": "uuid",
        "asset_number": "FAS-000421",
        "version_no": 1,
        "start_date": "2026-04-01",
        "end_date": "2031-03-31",
        "cost": {"amount": "120000.00", "currency": "USD"},
        "residual_value": {"amount": "12000.00", "currency": "USD"},
        "depreciable_base": {"amount": "108000.00", "currency": "USD"},
        "total_depreciation": {"amount": "108000.00", "currency": "USD"},
        "closing_carrying_amount": {"amount": "12000.00", "currency": "USD"},
        "lines": [
          {"line_no": 1, "period_start": "2026-04-01", "period_end": "2026-04-30",
           "fiscal_year": 2026, "period_number": 4, "line_type": "REGULAR",
           "opening_carrying_amount": "120000.00", "depreciation_amount": "1800.00",
           "accumulated_depreciation": "1800.00", "closing_carrying_amount": "118200.00",
           "proration_factor": "1.000000", "cap_applied": false, "floor_applied": false,
           "rounding_adjustment": "0.00", "cost_center_split": []}
        ]
      }
    ],
    "totals": {
      "period_depreciation": {"amount": "1800.00", "currency": "USD"},
      "accumulated_depreciation": {"amount": "10800.00", "currency": "USD"},
      "closing_carrying_amount": {"amount": "109200.00", "currency": "USD"}
    },
    "posting_basis": {
      "basis_id": "uuid",
      "postable": true,
      "note": "Amounts only. FAS maps accounts and posts; DEP posts no journals."
    },
    "exceptions": [],
    "input_hash": "sha256:...",
    "calculated_at": "2026-10-02T08:15:02+04:00"
  }
  ```
- **Success result:** `status = RELEASED` with schedules and totals; FAS may consume the amounts for
  its run and posting. `status = CALCULATED` is returned for a preview and is not postable.
- **Business errors:** DEP-E-003 no published version; DEP-E-019 period at or before the last posted
  period; DEP-E-020 currency mismatch; DEP-E-021 residual floor; DEP-E-024 validation failure;
  DEP-E-025 duplicate request with different content; DEP-E-029 asset data unavailable; DEP-E-032
  calculation not released; DEP-E-035 no applicable method; DEP-E-038 approval missing; DEP-E-040 cap
  or floor shortfall as a non-blocking exception.
- **Idempotency:** `request_id` is unique. A replay with the same content returns the same
  `calculation_id`, schedules, totals, and `input_hash`. Different content under the same
  `request_id` is rejected with DEP-E-025.
- **Timing:** Synchronous. For a run, DEP returns before FAS posts; FAS posts only after release.
- **Standalone stub:** A local FAS request simulator with the six fixtures in §7.2.1; deterministic
  calculation identifiers and a local record of what FAS would post. It rejects closed periods and
  duplicate request identities in the same way as the contract.
- **Data ownership:** FAS stores the returned amounts, method version, and input hash as evidence and
  posts from them. DEP stores the calculation and schedules. FAS may not edit a returned amount; a
  correction is a new request. DEP never receives a journal identifier as an instruction; it records
  one only from `evt.fas.depreciation.posted`.
- **Conformance scenarios:**
  1. Released straight-line schedule for 120,000.00 USD → 60 lines, 2026 total 16,200.00, closing
     12,000.00; FAS receives the amounts and no account purpose.
  2. Period at or before the last posted period → DEP-E-019; FAS receives no amount and no duplicate
     charge exists.
  3. Replay of the same `request_id` → identical `calculation_id` and `input_hash`; no second
     schedule is created.
  4. Preview request → `status = CALCULATED`, `posting_basis.postable = false`, no event.
  5. Run with one inapplicable asset → the response contains the other assets, an incomplete flag,
     and DEP-E-035 for the failed asset; FAS can post the successful amounts and handle the exception.

### 7.4 Published Events

Events are business facts in the past tense. The envelope is *(shared definition, locally
restated)*: `event_id` is the idempotency key, `key` is the ordering key, and `occurred_at` is the
business timestamp. Consumers must tolerate unknown optional fields and must ignore a duplicate
`event_id`. Events carry no script source, no journal, and no personal data.

#### 7.4.1 evt.dep.method.published (v1.0.0)

```json
{
  "event": "evt.dep.method.published",
  "version": "1.0.0",
  "trigger": "A method version committed as Published and became resolvable",
  "key": "method_id + book_type",
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "method_id": "uuid",
    "method_code": "SL-60M",
    "method_version_id": "uuid",
    "version_number": 1,
    "method_type": "STRAIGHT_LINE",
    "book_type": "BOOK",
    "jurisdiction_scope": ["GLOBAL"],
    "effective_from": "date",
    "effective_to": "date or null",
    "mandatory": false,
    "formula_script_version_id": "uuid or null",
    "content_hash": "sha256:...",
    "approved_by": "uuid",
    "published_by": "uuid"
  }
}
```

- **Consumers:** FAS (make the method selectable for asset setup), audit and reporting.
- **Duplicate behavior:** A duplicate `event_id` is ignored; a later version produces a new event.
- **Out-of-order behavior:** A version with an earlier `effective_from` received after a later one is
  recorded but does not change the current selection; resolution uses effective dates, not arrival
  order.

#### 7.4.2 evt.dep.method.superseded (v1.0.0)

```json
{
  "event": "evt.dep.method.superseded",
  "version": "1.0.0",
  "trigger": "A published method version was replaced for future effective dates",
  "key": "method_id + book_type",
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "method_id": "uuid",
    "method_version_id": "uuid",
    "superseded_by_version_id": "uuid",
    "effective_from": "date",
    "reason": "string(500)"
  }
}
```

- **Consumers:** FAS, audit, reporting.
- **Duplicate behavior:** Ignored by `event_id`; the supersession is idempotent.
- **Out-of-order behavior:** If the superseding version event has not arrived, the consumer stores the
  supersession and resolves it when the new version arrives; existing schedules remain on the old
  version.

#### 7.4.3 evt.dep.schedule.calculated (v1.0.0)

```json
{
  "event": "evt.dep.schedule.calculated",
  "version": "1.0.0",
  "trigger": "A calculation released its schedules to FAS",
  "key": "legal_entity_id + book_type + period_start",
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "calculation_id": "uuid",
    "schedule_ids": ["uuid"],
    "asset_ids": ["uuid"],
    "legal_entity_id": "uuid",
    "book_type": "BOOK",
    "method_version_ids": ["uuid"],
    "period_start": "date",
    "period_end": "date",
    "period_depreciation_total": {"amount": "1800.00", "currency": "USD"},
    "currency": "USD",
    "input_hash": "sha256:...",
    "exception_codes": []
  }
}
```

- **Consumers:** FAS (run evidence and reconciliation), audit and reporting.
- **Duplicate behavior:** Ignored by `event_id`; FAS deduplicates by `calculation_id`.
- **Out-of-order behavior:** A schedule event for a period already posted by FAS is recorded as
  evidence but does not change the posted amount; DEP raises `LATE_SCHEDULE_EVENT` for review.

#### 7.4.4 evt.dep.method.change_approved (v1.0.0)

```json
{
  "event": "evt.dep.method.change_approved",
  "version": "1.0.0",
  "trigger": "A method or asset-set change was approved for application",
  "key": "method_id + effective_date",
  "payload": {
    "event_id": "uuid",
    "occurred_at": "datetime",
    "change_id": "uuid",
    "method_id": "uuid",
    "from_version_id": "uuid",
    "to_version_id": "uuid",
    "change_type": "LIFE",
    "ias8_classification": "CHANGE_IN_ESTIMATE",
    "treatment": "PROSPECTIVE",
    "effective_date": "date",
    "impact_amount": {"amount": "25000.00", "currency": "USD"},
    "approved_by": ["uuid"],
    "approval_policy_id": "uuid"
  }
}
```

- **Consumers:** FAS (prepare the effective-period recalculation), audit, reporting.
- **Duplicate behavior:** Ignored by `event_id`; a change is applied once.
- **Out-of-order behavior:** If the effective date is before the last posted period, the change is
  held and reported; it is not applied retroactively.

### 7.5 Consumed Events

DEP consumes these external events. For every event, an unknown event type is ignored and logged;
unknown optional fields are ignored; a duplicate `event_id` is ignored; a malformed payload is
rejected with an exception and does not alter schedules.

#### 7.5.1 evt.fas.asset.capitalized (v1.0.0)

- **Producer:** FAS. **Trigger:** Asset committed as Active.
- **Use:** DEP checks whether the asset class and jurisdiction have an applicable published method
  and raises a coverage exception when none exists. It does not create an asset.
- **Payload used:** `asset_id`, `asset_class_id`, `legal_entity_id`, `in_service_date`, `cost`,
  `jurisdiction`, `book_types[]`.
- **Duplicate:** Ignored by `event_id`; coverage is recalculated idempotently.
- **Out-of-order:** An asset event received before its method version is published is stored; the
  coverage check is re-run when `evt.dep.method.published` arrives.

#### 7.5.2 evt.fas.asset.disposed (v1.0.0)

- **Producer:** FAS. **Trigger:** Asset disposed or retired.
- **Use:** DEP marks future schedule lines after the disposal date as ended, records
  `DISPOSAL_ENDS_SCHEDULE`, and makes no further calculation for the asset.
- **Payload used:** `asset_id`, `disposal_date`, `proceeds`, `gain_loss`, `journal_id`.
- **Duplicate:** Ignored by `event_id`; the schedule is ended once.
- **Out-of-order:** A disposal dated earlier than the last calculated period triggers a recalculation
  request; it never edits a released schedule in place.

#### 7.5.3 evt.fas.asset.transferred (v1.0.0)

- **Producer:** FAS. **Trigger:** Asset transferred between cost centers or dimensions.
- **Use:** DEP splits the period charge from the effective date and keeps the total unchanged.
- **Payload used:** `asset_id`, `from_dimensions`, `to_dimensions`, `effective_date`.
- **Duplicate:** Ignored by `event_id`.
- **Out-of-order:** Transfers are applied in effective-date order; a later-arriving earlier transfer
  causes the affected period to be recalculated as a new schedule version.

#### 7.5.4 evt.fas.asset.impaired (v1.0.0)

- **Producer:** FAS. **Trigger:** Impairment or impairment reversal committed.
- **Use:** DEP applies the revised carrying amount and remaining life from the effective date and
  recalculates future depreciation.
- **Payload used:** `asset_id`, `impairment_amount`, `impairment_date`, `revised_carrying_amount`,
  `remaining_life_months`, `journal_id`.
- **Duplicate:** Ignored by `event_id`; the same impairment does not reduce the basis twice.
- **Out-of-order:** The earliest effective impairment is applied first; a reversal cannot precede its
  impairment. A conflicting order is held and reported with DEP-E-029.

#### 7.5.5 evt.fas.depreciation.posted (v1.0.0)

- **Producer:** FAS. **Trigger:** FAS posted a depreciation run to the ledger.
- **Use:** DEP records `posted_status = Posted` and the `journal_id` on the matching schedule lines as
  evidence. DEP does not create or validate the journal.
- **Payload used:** `run_id`, `period_id`, `total_depreciation`, `journal_id`, `asset_amounts[]`.
- **Duplicate:** Ignored by `event_id`; the same run cannot mark lines twice.
- **Out-of-order:** If the posted amount differs from the calculated amount, DEP records
  `POSTED_AMOUNT_MISMATCH` and does not change the calculated amount.

#### 7.5.6 evt.csl.script.published (v1.0.0)

- **Producer:** CSL. **Trigger:** A new script version was published.
- **Use:** DEP checks formula methods bound to an earlier version of the same script and raises
  `SCRIPT_REVIEW_REQUIRED`. It does not rebind automatically.
- **Payload used:** `script_code`, `script_version_id`, `version_label`, `domain`,
  `effective_from`, `content_hash`.
- **Duplicate:** Ignored by `event_id`.
- **Out-of-order:** A script version published out of order does not change an existing binding; the
  method stays on its bound version until a new method version is approved.

#### 7.5.7 evt.jur.rule_pack.published (v1.0.0)

- **Trigger:** JUR published or activated a new depreciation rule pack.
- **Use:** DEP flags jurisdiction methods whose source or effective window is affected for review and
  reports them; it does not change a published method.
- **Payload used:** `rule_pack_id`, `version`, `domain`, `jurisdiction_path`, `effective_from`,
  `effective_to`, `source_citation`, `legal_review_date`.
- **Duplicate:** Ignored by `event_id`.
- **Out-of-order:** Review flags are recomputed from effective dates; an older pack received later
  does not override a newer one.

### 7.6 General Ledger Posting Contract

**DEP posts no journals.** There is no journal entry, journal line, account code, account purpose,
`source_event_id`, posting date, reversal, or period validation in this module. DEP emits no event
that creates an accounting entry. Any implementation that posts from DEP violates this specification
and the ownership boundary in §7.1.

The accounting consequence of depreciation belongs to FAS. FAS applies its own posting templates and
account purposes — for the accounting book, depreciation expense against accumulated depreciation —
and FAS owns the period, the journal, and the reversal. DEP supplies a **posting basis**: amounts,
periods, dimensions, and evidence, with no accounting instruction.

| Business event | Accounting consequence | Owner of the posting | DEP output |
|---|---|---|---|
| Periodic depreciation charge | Depreciation expense / accumulated depreciation | FAS | Period amount per asset, component, and cost center |
| Catch-up depreciation | Depreciation expense / accumulated depreciation in the effective period | FAS | `CATCH_UP` line amount with evidence |
| Negative depreciation | Reversal of excess depreciation, only under approved policy | FAS | `NEGATIVE` line amount and approval reference |
| Revaluation | Revaluation surplus or deficit and revised accumulated depreciation | FAS | Revised future schedule basis; no journal |
| Impairment or reversal | Impairment loss or reversal | FAS | Revised future schedule basis; no journal |
| Disposal or retirement | Derecognition and gain or loss | FAS | Final depreciation line and retirement basis for pools; no journal |
| Held-for-sale classification | Cease depreciation; no immediate entry from DEP | FAS | Zero future charge and the classification date |
| Tax-book depreciation | Tax computation and tax provision | FAS and the tax function | Separate tax schedule; never a book journal |
| Retrospective restatement | Prior-period correction posted by FAS and GNL | FAS and GNL | Restatement output with deltas; no journal |

Posting-basis record:

```json
{
  "basis_id": "uuid",
  "calculation_id": "uuid",
  "schedule_id": "uuid",
  "asset_id": "uuid",
  "legal_entity_id": "uuid",
  "ledger_id": "uuid",
  "book_type": "BOOK",
  "currency": "USD",
  "period": {"period_start": "2026-09-01", "period_end": "2026-09-30",
              "fiscal_year": 2026, "period_number": 9},
  "lines": [
    {
      "line_type": "REGULAR",
      "component_id": null,
      "cost_center_id": "CC-100",
      "depreciation_amount": {"amount": "1800.00", "currency": "USD"},
      "accumulated_after": {"amount": "10800.00", "currency": "USD"},
      "method_version_id": "uuid",
      "input_hash": "sha256:...",
      "approval_reference": null
    }
  ],
  "postable": true,
  "instruction": "Amounts only. FAS determines accounts, journals, dates, and reversal."
}
```

Rules for the posting basis:

1. The basis contains no `account_code`, `account_purpose`, `debit`, `credit`, or journal identity.
2. The basis is produced only from a `Released` schedule; a preview basis has `postable = false`.
3. The sum of basis lines equals the calculation period amount and the schedule line amount.
4. A cost-center split sums to 100.000000% and to the line amount in the book currency.
5. FAS may aggregate asset lines for its journal; it must retain the per-asset amounts for
   reconciliation to the asset register.
6. If FAS rejects or does not post a basis, DEP records `NotPosted`; DEP never marks a line posted on
   its own authority.
7. A posted amount that differs from the basis is a reconciliation break owned by FAS; DEP records the
   evidence from `evt.fas.depreciation.posted` and reports the difference.
8. Tax-book bases are never posted to the financial ledger by DEP; they support the tax computation.

### 7.7 Standalone and Degraded Modes

| Peer absent | What is lost | What still works | How the actor is informed | What is retained | Production allowed |
|---|---|---|---|---|---|
| FAS | Asset register, production depreciation run, posting basis consumption, asset-level events | Method catalog, versioning, approvals, tests, standalone calculator, comparison, preview schedules from fixtures | Calculator and preview results are marked `NON_POSTABLE`; any production schedule request fails with DEP-E-029 | Methods, versions, approvals, test evidence, calculator inputs; no asset data is invented | Development and acceptance only; production requires FAS |
| CSL | Formula method publication and execution | All built-in and parameterized methods, including tax and jurisdiction methods; formula methods remain visible but cannot be bound or executed | A formula method shows `EXECUTION_UNAVAILABLE`; publication is blocked with DEP-E-012 | Bound script identifiers and last execution evidence; no fallback is applied unless configured | Production allowed for non-formula methods; formula methods require CSL |
| JUR | Automatic jurisdiction hierarchy and rule-pack resolution | Explicit method assignment, local jurisdiction list, local default tax method, manual source evidence | Calculations using the local list are marked `JURISDICTION_MANUAL`; a missing jurisdiction fails with DEP-E-015 | Jurisdiction codes, source citation, review date, and the manual resolution on the calculation | Production allowed with tax review and manual evidence; automatic resolution requires JUR |
| MCR | Currency master, minor units from MCR, rate conversion | Local currency table, functional-currency schedules, all methods | A conversion request fails with DEP-E-034; a non-functional currency book is flagged `LOCAL_CURRENCY_TABLE` | Currency scale and rounding mode used are recorded; no rate is invented | Production allowed for functional-currency books; multi-currency books require MCR or an approved manual rate |

Standalone build kit:

1. The complete method catalog, version lifecycle, approvals, changes, tests, and audit trail.
2. All calculations for assets supplied through fixtures, the calculator, or a file of asset facts.
3. The FAS stub in §7.2.1, the CSL stub in §7.2.2, the JUR stub in §7.2.3, and the MCR stub in §7.2.4.
4. A local evidence store for calculations, schedules, approvals, and exceptions.
5. No general ledger, no asset register, and no posting.

### 7.8 Contract Test Scenarios

The following scenarios are the acceptance suite for DEP's interfaces. They use the stubs in §7.2
and §7.3, and they do not require another module's specification or implementation.

| # | Interface or event | Scenario | Expected result |
|---|---|---|---|
| CT-01 | EXT-DEP-FAS-02 | Active asset, valid class, cost 120,000.00 USD, residual 12,000.00, life 60 | Snapshot accepted; `source_hash` recorded |
| CT-02 | EXT-DEP-FAS-02 | Asset not found or class unavailable | DEP-E-029; no calculation started |
| CT-03 | EXT-DEP-FAS-02 | Asset currency differs from book currency | DEP-E-020; no schedule |
| CT-04 | EXT-DEP-FAS-02 | Component costs do not sum to asset cost | DEP-E-028; no schedule |
| CT-05 | EXT-DEP-CSL-01 | Valid month-1 execution for the 60,000.00 formula fixture | 1,200.00 USD, execution hash recorded |
| CT-06 | EXT-DEP-CSL-01 | Script version in `Draft` | DEP-E-012; no line |
| CT-07 | EXT-DEP-CSL-01 | Output missing or outside range | DEP-E-013; calculation `Failed` |
| CT-08 | EXT-DEP-CSL-01 | Same `execution_id` replayed with the same inputs | Same outputs and hash; no second execution |
| CT-09 | EXT-DEP-CSL-01 | Same `execution_id` with different inputs | DEP-E-025; original result preserved |
| CT-10 | EXT-DEP-JUR-01 | `AE-DU` tax asset, pack effective | Path includes `AE-DU`; mandatory rule returned |
| CT-11 | EXT-DEP-JUR-01 | No pack for `SA` tax | DEP-E-015; no tax schedule |
| CT-12 | EXT-DEP-JUR-01 | Mandatory override without approval | DEP-E-017; mandatory rule applies |
| CT-13 | EXT-DEP-JUR-01 | Rule pack version effective 2027 requested for 2026 | Prior version applies and is recorded |
| CT-14 | EXT-DEP-MCR-01 | USD and KWD currency lookup | Scales 2 and 3 returned; rounding mode recorded |
| CT-15 | EXT-DEP-MCR-01 | Rate missing for required conversion | DEP-E-034; no converted amount |
| CT-16 | EXT-DEP-FAS-01 | Straight-line schedule for the canonical asset | `RELEASED`; 2026 total 16,200.00; closing 12,000.00 |
| CT-17 | EXT-DEP-FAS-01 | Same `request_id` replayed | Same calculation, schedule, and input hash |
| CT-18 | EXT-DEP-FAS-01 | Same `request_id` with changed residual | DEP-E-025; original preserved |
| CT-19 | EXT-DEP-FAS-01 | Period at or before the last posted period | DEP-E-019; no duplicate charge |
| CT-20 | EXT-DEP-FAS-01 | Preview request | `CALCULATED`, `postable = false`, no event |
| CT-21 | EXT-DEP-FAS-01 | Run with one inapplicable asset | Other assets returned; DEP-E-035 for the failure; incomplete flag |
| CT-22 | evt.fas.asset.capitalized | Asset with no applicable method | Coverage exception; no asset created by DEP |
| CT-23 | evt.fas.asset.disposed | Disposal after a released schedule | Future lines ended; no edit of prior lines |
| CT-24 | evt.fas.asset.transferred | Transfer effective mid-period | Split sums to line amount; total unchanged |
| CT-25 | evt.fas.asset.impaired | Impairment of 18,000.00 on the 76,800.00 carrying amount | Future charge 1,300.00 over 36 months |
| CT-26 | evt.fas.depreciation.posted | Posted amount equals the basis | Lines marked `Posted` with journal reference |
| CT-27 | evt.fas.depreciation.posted | Posted amount differs from the basis | `POSTED_AMOUNT_MISMATCH`; calculated amount unchanged |
| CT-28 | evt.csl.script.published | New script version for a bound formula | `SCRIPT_REVIEW_REQUIRED`; binding unchanged |
| CT-29 | evt.jur.rule_pack.published | New pack for a jurisdiction in use | Review flag; published method unchanged |
| CT-30 | evt.dep.method.published | FAS consumes the event | Method becomes selectable; duplicate event ignored |
| CT-31 | evt.dep.schedule.calculated | FAS consumes the event twice | One calculation recorded; second ignored |
| CT-32 | evt.dep.method.change_approved | Change effective after the last posted period | FAS prepares the effective-period recalculation |

## 8. Reports and Inquiries

Each report states the business question, grain, parameters, columns, totals, drill-down target,
recipients, and reconciliation purpose. No layout, chart type, or export format is specified.

### 8.1 DEP-RPT-001 — Method inventory

- **Business question:** Which depreciation methods exist, for which book and jurisdiction, and in
  what state?
- **Grain:** One row per method version, with the option to collapse to one row per method.
- **Parameters:** Legal entity, method type, book type, jurisdiction, status, effective date.
- **Columns:** Method code, name, type, scope, book type, version, status, effective from/to,
  jurisdiction scope, mandatory flag, current version indicator, last approval date.
- **Totals:** Count of active methods and count of published versions.
- **Drill-down:** Method version detail with parameters and approvals.
- **Recipients:** Fixed Asset Manager, Configuration Specialist, Auditor.
- **Reconciliation purpose:** Confirms that every method used by an asset has a published version.

### 8.2 DEP-RPT-002 — Method version and approval history

- **Business question:** Who defined, reviewed, approved, and published each version, and what
  changed?
- **Grain:** One row per version, with approval steps as sub-rows.
- **Parameters:** Method, date range, actor, status.
- **Columns:** Version, status, content hash, base version, author, reviewer, approver, publisher,
  decision timestamps, change reason, effective window, superseded-by version.
- **Totals:** Count of versions by status.
- **Drill-down:** Version content and approval evidence.
- **Recipients:** Controller, Auditor, Financial Reporting Manager.
- **Reconciliation purpose:** Proves that the version used in a calculation was approved before
  publication and that SoD was respected.

### 8.3 DEP-RPT-003 — Method applicability matrix

- **Business question:** Which method applies to which asset class, book, jurisdiction, and date,
  and where are the gaps?
- **Grain:** One row per applicability rule.
- **Parameters:** Legal entity, book type, jurisdiction, asset class, date.
- **Columns:** Method code, version, asset class, book, jurisdiction scope, cost range, in-service
  range, priority, mandatory, status, overlapping rule indicator.
- **Totals:** Rule count by class and book.
- **Drill-down:** Applicability rule and the assets it covers.
- **Recipients:** Fixed Asset Accountant, Method Author, Auditor.
- **Reconciliation purpose:** Detects an asset class with no applicable rule or with conflicting
  mandatory rules.

### 8.4 DEP-RPT-004 — Jurisdiction method register

- **Business question:** Which tax and local methods are registered for which jurisdiction, on what
  source, and when is the next review due?
- **Grain:** One row per jurisdiction method record.
- **Parameters:** Country, subdivision, free zone, book type, effective date, review status.
- **Columns:** Jurisdiction, book type, method code and version, mandatory flag, source citation,
  legal review date, review due date, effective from/to, override indicator, status.
- **Totals:** Count by jurisdiction and overdue review count.
- **Drill-down:** Method version, source evidence, and resolution history.
- **Recipients:** Tax Accountant, Jurisdiction Reviewer, Controller.
- **Reconciliation purpose:** Confirms that every tax book has a sourced, current method and that
  mandatory methods are not silently overridden.

### 8.5 DEP-RPT-005 — Depreciation schedule by asset

- **Business question:** What are the period charges, accumulated depreciation, and carrying amount
  for an asset, component, or pool?
- **Grain:** One row per schedule line.
- **Parameters:** Asset, component, pool, book type, period range, method, currency, status.
- **Columns:** Period, line type, opening carrying amount, depreciation, accumulated, closing
  carrying amount, proration factor, units, cap or floor applied, rounding adjustment, posted status,
  journal reference, exception codes.
- **Totals:** Period charge, total depreciation, closing carrying amount.
- **Drill-down:** Calculation, method version, input snapshot, approval evidence, FAS posting event.
- **Recipients:** Fixed Asset Accountant, Auditor, Financial Reporting Manager.
- **Reconciliation purpose:** Reconciles the schedule total to the depreciable amount and the
  carrying amount to the asset register.

### 8.6 DEP-RPT-006 — Period depreciation calculation register

- **Business question:** Which calculations were requested and released for a period, and what did
  each contain?
- **Grain:** One row per calculation, with an asset-level expansion.
- **Parameters:** Legal entity, book type, period, status, request type, actor, date range.
- **Columns:** Calculation identifier, request type, book, period, asset count, method versions,
  total depreciation, currency, status, released at/by, input hash, exception count.
- **Totals:** Total depreciation by book and period; count by status.
- **Drill-down:** Calculation, schedules, exceptions, and FAS posting evidence.
- **Recipients:** Calculation Operator, Fixed Asset Accountant, Auditor.
- **Reconciliation purpose:** Confirms that every released run amount is traceable to a calculation
  and that no duplicate calculation exists for the same asset and period.

### 8.7 DEP-RPT-007 — Method comparison

- **Business question:** How do two or more methods differ in charge pattern, total, and closing
  carrying amount for the same asset facts?
- **Grain:** One row per method per comparison.
- **Parameters:** Comparison, asset fixtures, period range, book type, currency.
- **Columns:** Method code and version, first-period charge, peak period and charge, final-period
  charge, total depreciation, closing carrying amount, difference to the base method.
- **Totals:** Total depreciation per method.
- **Drill-down:** Preview schedule for the selected method.
- **Recipients:** Fixed Asset Accountant, Controller, Tax Accountant.
- **Reconciliation purpose:** Confirms that a method choice allocates the same depreciable amount
  over a different pattern, not a different total.

### 8.8 DEP-RPT-008 — Method and estimate change register

- **Business question:** Which changes were made, why, how were they classified under IAS 8, and what
  was the impact?
- **Grain:** One row per change.
- **Parameters:** Legal entity, method, asset, change type, classification, treatment, effective
  date, approver.
- **Columns:** Change identifier, method, from and to version, change type, scope, old and new value,
  classification, treatment, effective date, impact amount, requester, approvers, status, applied at.
- **Totals:** Count and impact by classification and treatment.
- **Drill-down:** Change evidence, approval, affected assets, new schedule.
- **Recipients:** Controller, Financial Reporting Manager, Auditor.
- **Reconciliation purpose:** Demonstrates that estimate changes are prospective and that
  retrospective treatment is limited to error correction.

### 8.9 DEP-RPT-009 — Formula method contract register

- **Business question:** Which formula methods exist, what do they declare, which script version is
  bound, and when were they last validated?
- **Grain:** One row per formula method version.
- **Parameters:** Method, jurisdiction, book, status, script code, validation date.
- **Columns:** Method code, version, declared inputs and sources, declared outputs and ranges,
  script code and version, script content hash, fallback policy, last validation date, validation
  hash, execution count, last execution status.
- **Totals:** Count of bound, unvalidated, and invalidated formula methods.
- **Drill-down:** Contract detail, test evidence, execution history.
- **Recipients:** Method Reviewer, Configuration Specialist, Auditor.
- **Reconciliation purpose:** Confirms that every active formula method has a published, validated,
  deterministic binding.

### 8.10 DEP-RPT-010 — Test and regression results

- **Business question:** Did the method version pass its fixtures, and what changed since the last
  run?
- **Grain:** One row per test case in a test run.
- **Parameters:** Method, version, test kind, status, date range, executor.
- **Columns:** Test case, kind, expected total, actual total, maximum variance, tolerance, status,
  failure reason, evidence hash, executed at/by.
- **Totals:** Passed, failed, and partial counts; maximum variance.
- **Drill-down:** Test case fixture and actual schedule.
- **Recipients:** Method Reviewer, Method Author, Auditor.
- **Reconciliation purpose:** Provides the regression evidence required before publication and after
  a change.

### 8.11 DEP-RPT-011 — Calculation exception report

- **Business question:** Which calculations or schedules carry exceptions, and what must be done?
- **Grain:** One row per exception.
- **Parameters:** Legal entity, book, period, severity, code, asset, method, status.
- **Columns:** Exception code, severity, asset, period, method version, message, blocking flag,
  resolution status, owner, resolved at/by.
- **Totals:** Count by code and severity; blocking count.
- **Drill-down:** Calculation, schedule line, and resolution evidence.
- **Recipients:** Calculation Operator, Fixed Asset Accountant, Controller.
- **Reconciliation purpose:** Ensures that cap, floor, residual, usage, and applicability exceptions
  are visible before a run is posted.

### 8.12 DEP-RPT-012 — Book-versus-tax depreciation comparison

- **Business question:** How much does book depreciation differ from tax depreciation by asset and
  period, and what is the cumulative difference?
- **Grain:** One row per asset per period, with a method and life summary.
- **Parameters:** Legal entity, period range, asset class, jurisdiction, currency.
- **Columns:** Asset, book method and life, tax method and life, book charge, tax charge, period
  difference, book accumulated, tax accumulated, cumulative difference, exception indicator.
- **Totals:** Book total, tax total, period and cumulative difference.
- **Drill-down:** Book schedule, tax schedule, jurisdiction evidence.
- **Recipients:** Tax Accountant, Financial Reporting Manager, Auditor.
- **Reconciliation purpose:** Supports the tax computation and the deferred-tax analysis; it does not
  post either side.

### 8.13 DEP-RPT-013 — Component and group allocation report

- **Business question:** How does an asset's charge split across components, and how does a pool
  charge split across members?
- **Grain:** One row per component or pool member per period.
- **Parameters:** Asset, pool, period range, book, allocation basis.
- **Columns:** Asset or pool, component or member, cost, residual, life, method, allocated charge,
  accumulated, allocation percentage, retirement basis, status.
- **Totals:** Asset or pool charge; component and member sums.
- **Drill-down:** Component schedule, pool schedule, member asset.
- **Recipients:** Fixed Asset Accountant, Financial Reporting Manager.
- **Reconciliation purpose:** Proves that component and pool allocations sum to the asset or pool
  charge and that cost and residual reconcile.

### 8.14 DEP-RPT-014 — Method coverage and unassigned assets

- **Business question:** Which assets have no applicable published method for their book and
  jurisdiction?
- **Grain:** One row per asset-book combination.
- **Parameters:** Legal entity, book type, jurisdiction, asset class, as-of date.
- **Columns:** Asset, class, book, jurisdiction, in-service date, status, resolved method, coverage
  status, reason code, last checked at.
- **Totals:** Covered, uncovered, and excluded counts.
- **Drill-down:** Asset snapshot and applicability rules.
- **Recipients:** Fixed Asset Accountant, Configuration Specialist, Auditor.
- **Reconciliation purpose:** Prevents a run from silently omitting an asset because no method
  applies.

### 8.15 DEP-RPT-015 — Standalone calculator worksheet

- **Business question:** What would the schedule be for manually entered facts, and which method
  version produced it?
- **Grain:** One row per calculator line.
- **Parameters:** Calculator session, method version, cost, residual, life, dates, convention,
  currency.
- **Columns:** Period, charge, accumulated, closing carrying amount, proration factor, method
  version, content hash, `NON_POSTABLE` marker.
- **Totals:** Total depreciation and closing carrying amount.
- **Drill-down:** Calculator inputs and method version.
- **Recipients:** Standalone Calculator User, Fixed Asset Accountant, Tax Accountant.
- **Reconciliation purpose:** Confirms that a manual what-if is reproducible and is not mistaken for
  a posted amount.

### 8.16 DEP-RPT-016 — Method and calculation audit trail

- **Business question:** Can an auditor reconstruct why a schedule line has its amount?
- **Grain:** One row per audit event.
- **Parameters:** Object type, object identifier, actor, date range, action, method, asset, period.
- **Columns:** Timestamp, actor and role, action, object type and identifier, before and after
  summary, method version, input hash, approval reference, reason, source.
- **Totals:** Event count by action and actor.
- **Drill-down:** The affected version, calculation, schedule, or approval.
- **Recipients:** Auditor, Controller, Financial Reporting Manager.
- **Reconciliation purpose:** Provides the complete evidence chain from method definition to
  calculation and FAS posting.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Rule | Evidence |
|---|---|---|
| Author method version / review method version | The same actor may not perform both | Approval record with distinct actor identifiers |
| Review method version / approve method version | The same actor may not perform both when the policy requires separate steps | Approval steps and roles |
| Author or reviewer / publish method version | The publisher is a distinct authorized actor for high-impact methods | Publication record |
| Author tax method / tax review | The tax reviewer is not the author and holds the tax review role | Jurisdiction record and review evidence |
| Request method change / approve method change | The requester may not approve | Change approval record |
| Prepare retrospective restatement / approve restatement | Controller and Financial Reporting Manager approve; the preparer is neither | Restatement evidence |
| Define method / operate a production calculation | Not a mandatory separation, but the calculation operator cannot change a published version | Role permissions and audit trail |
| Approve method / delete or alter evidence | No role may delete published versions, approvals, or released schedules | Retention rule and audit trail |

### 9.2 Approval Matrix

| Object | Condition | Required approvers | Dual control |
|---|---|---|---|
| Method version | Straight-line or units-of-production, `BOOK`, impact below threshold | Method Reviewer, then Method Approver | No |
| Method version | Declining, sum-of-years, tiered, component, group, or composite | Method Reviewer, then Method Approver, then Publisher | No |
| Method version | `FORMULA` | Method Reviewer, two approvers including Controller, then Publisher | Yes |
| Method version | `TAX` or `STATUTORY` | Tax Reviewer, Method Reviewer, Controller, then Publisher | Yes |
| Method change | Change in estimate, impact below threshold | Fixed Asset Manager or Controller | No |
| Method change | Change in estimate, impact at or above threshold | Controller and Financial Reporting Manager | Yes |
| Method change | Catch-up | Controller plus one additional approver | Yes |
| Retrospective restatement | Prior-period error | Controller and Financial Reporting Manager | Yes |
| Jurisdiction override | Mandatory method replaced | Controller and Tax Reviewer, with source and justification | Yes |
| Publication of a rollback version | Defect correction | Method Reviewer, Controller, Publisher | Yes |

Thresholds are configuration (`DEP-CFG-015`). Approval steps are recorded as `MethodApproval`
evidence with actor, role, timestamp, policy, and decision.

### 9.3 Audit Trail

Immutable business facts:

1. Every method version after submission: content hash, parameters, convention, formula binding,
   applicability, jurisdiction scope, and effective dates.
2. Every approval and rejection: actor, role, policy, timestamp, comment, and evidence hash.
3. Every method change: old and new values, IAS 8 classification, treatment, justification, impact,
   and approvals.
4. Every test run: cases, actual outputs, variance, status, executor, and evidence hash.
5. Every calculation: input snapshot hash, method version, jurisdiction resolution, engine version,
   requester, timestamps, and exceptions.
6. Every released schedule: lines, totals, currency, status, release actor, and supersession link.
7. Every consumed FAS posting event: journal reference and posted amount, recorded as evidence only.

The auditor can view all of the above. Actors can view the records they are entitled to by role;
calculation operators see amounts and exceptions but cannot alter method definitions. No audit event
is edited or deleted before the retention period.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Method coverage: assets in FAS vs assets with an applicable published method | Each calculation and period close | Zero uncovered for assets expected to depreciate | Report DEP-RPT-014; assign a method or exclude the asset with evidence |
| Released schedule total vs FAS posted depreciation for the same calculation | Each run | Zero per asset; documented rounding only | Investigate, recalculate, or correct the next run; never edit the posted amount in DEP |
| Calculation register vs released schedules | Each period | Zero | Re-release or cancel the orphan calculation |
| Book schedule vs tax schedule difference | Each period and year end | Explained by method, life, or residual differences | Report DEP-RPT-012; tax function resolves the treatment |
| Component and pool allocations vs asset and pool totals | Each release | Zero | Correct the component or pool and recalculate |
| Method version used vs method version approved | Each release | Zero | Block release and investigate |
| Effective dates vs last posted depreciation period | Each publication and change | Zero | Move the effective date or use approved retrospective treatment |

Period controls:

1. DEP calculates for the period supplied by FAS; it does not open, close, or reopen a ledger period.
2. A calculation is not released for a period at or before an asset's last posted depreciation period
   unless it is a correction with retrospective authority.
3. A method version effective within an open period applies from its effective date; it does not
   reopen prior periods.
4. Releasing a schedule for a closed period is blocked by FAS's period control; DEP records the
   rejection and the calculation remains unreleased.
5. A period-end close checklist for DEP includes: publish pending versions, resolve coverage
   exceptions, release pending calculations, clear calculation exceptions, reconcile book and tax
   differences, and archive evidence.

### 9.5 Compliance and Retention

1. **IAS 16 evidence.** The method, useful life, residual value, and the review date are retained for
   every asset-book combination, together with the basis for the estimate.
2. **IAS 8 evidence.** Every change records whether it is a change in estimate, a policy change, or a
   prior-period error, and the treatment applied. Estimate changes are prospective; errors are
   retrospective only with approval.
3. **Tax evidence.** A tax method records jurisdiction, source citation, legal review date, review
   due date, effective window, and the reviewer. The specification asserts no tax rate as universal.
4. **Retention.** Method versions, approvals, changes, calculations, released schedules, test runs,
   and audit events are retained for the configured period, default 10 years from the end of the
   fiscal year to which they relate, or longer where a jurisdiction requires it.
5. **Legal hold.** A hold suspends purge for the affected methods, assets, or periods; the hold is
   recorded with the authority and reason.
6. **No legal advice.** The specification defines evidence and configuration requirements for tax
   methods; it does not determine the correct tax treatment for a jurisdiction.
7. **Access.** Auditors and tax reviewers have read access to method and calculation evidence;
   authors and operators have write access only within their role; no role can delete published
   evidence.

## 10. Configuration Parameters

Configuration is business policy. Scope is legal entity unless stated otherwise. Changes take effect
from a stated date and are recorded as configuration evidence; they never rewrite published method
versions or released schedules.

| ID | Parameter | Type | Default | Allowed values / range | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| DEP-CFG-001 | Default fallback method code | string(32) | empty | An existing published method code or empty | Legal entity + book | Used only when no applicability rule matches and the fallback policy allows it; empty blocks with DEP-E-035 | Immediate |
| DEP-CFG-002 | Default first-period convention | enum | `FULL_MONTH` | `FULL_MONTH`, `MID_MONTH`, `NEXT_MONTH`, `HALF_YEAR`, `ACTUAL_DAYS`, `FULL_PERIOD`, `NONE` | Legal entity | Convention pre-filled when a version does not state one | From date |
| DEP-CFG-003 | Default last-period convention | enum | `FULL_MONTH` | Same as CFG-002 | Legal entity | Convention applied at disposal when the version does not state one | From date |
| DEP-CFG-004 | Default proration basis | enum | `FISCAL_MONTHS` | `CALENDAR_DAYS`, `THIRTY_DAY_MONTH`, `FISCAL_MONTHS`, `NONE` | Legal entity | Proration pre-filled and validated against the convention | From date |
| DEP-CFG-005 | Rounding mode and scale | enum | `HALF_UP` | `HALF_UP`, `HALF_EVEN`, `DOWN`, `UP` | Book type | Mode used for every schedule line; scale comes from the currency | From date |
| DEP-CFG-006 | Rounding scope | enum | `PER_LINE` | `PER_LINE`, `PER_ASSET`, `PER_RUN` | Legal entity + book | Whether rounding is applied per line, per asset total, or per run total; `PER_LINE` is required for release invariants | Immediate |
| DEP-CFG-007 | Minimum residual value | money | 0.00 | 0.00 to 1,000,000,000.00 | Legal entity | Rejects a residual below the minimum; zero means no minimum | From date |
| DEP-CFG-008 | Maximum residual percentage of cost | percent | 1.00 | 0.00 to 1.00 | Legal entity | Rejects or flags a residual above the percentage; 1.00 allows residual equal to cost | From date |
| DEP-CFG-009 | Default maximum depreciation per period | money | empty | 0.00 to 1,000,000,000.00 or empty | Book type | Caps every period charge unless the method sets a different maximum | From date |
| DEP-CFG-010 | Negative-depreciation policy | enum | `BLOCK` | `BLOCK`, `ZERO`, `ALLOW_WITH_APPROVAL` | Book type | Determines behavior when carrying amount falls below residual | From date |
| DEP-CFG-011 | Switch-over enabled by default | bool | true | true, false | Legal entity | Default for declining methods; a method may override | From date |
| DEP-CFG-012 | Switch-over threshold | decimal(9,6) | 1.000000 | 0.500000 to 1.000000 | Legal entity | Switch when straight-line charge is at least the threshold times the declining charge | From date |
| DEP-CFG-013 | Default change treatment | enum | `PROSPECTIVE` | `PROSPECTIVE`, `CATCH_UP` | Legal entity | Treatment pre-selected for a life or residual change; `RETROSPECTIVE` is never a default | Immediate |
| DEP-CFG-014 | Catch-up approval threshold | money | 0.00 | 0.00 to 1,000,000,000.00 | Legal entity | Any catch-up at or above the threshold requires Controller approval | From date |
| DEP-CFG-015 | Dual-control impact threshold | money | 20,000.00 | 0.00 to 1,000,000,000.00 | Legal entity | A change or method whose estimated impact is at or above the threshold requires two approvers | From date |
| DEP-CFG-016 | Formula output tolerance | money | 0.01 | 0.00 to 100.00 | Legal entity | Allowed difference between a formula output and its expected value in tests | Immediate |
| DEP-CFG-017 | Formula execution step limit | int | 100000 | 1,000 to 1,000,000 | Legal entity | Bounds a formula execution; exceeding it fails the calculation | Immediate |
| DEP-CFG-018 | Jurisdiction fallback policy | enum | `BLOCK` | `BLOCK`, `ALLOW_GLOBAL` | Legal entity + book | Whether a global method may apply when no jurisdiction rule resolves | From date |
| DEP-CFG-019 | Mandatory local method enforcement | enum | `BLOCK` | `BLOCK`, `WARN` | Legal entity | Whether an unapproved override is blocked or warned; a warning still requires approval evidence | From date |
| DEP-CFG-020 | Tax method review validity | int months | 12 | 1 to 60 | Jurisdiction + book | Maximum age of the legal review date at publication; older reviews require renewal | From date |
| DEP-CFG-021 | Schedule horizon months | int | 600 | 12 to 1,200 | Legal entity | Maximum schedule length projected at once; a longer life requires a shorter horizon or configuration change | Immediate |
| DEP-CFG-022 | Usage over-run tolerance | percent | 0.00 | 0.00 to 0.50 | Legal entity | Allowed usage above the expected total before DEP-E-022 is raised; the charge is always capped | From date |
| DEP-CFG-023 | Composite allocation basis | enum | `COST` | `COST`, `REFERENCE_CHARGE` | Pool | Default allocation of a pool charge to members | From date |
| DEP-CFG-024 | Book/tax parallel calculation enabled | bool | true | true, false | Legal entity | Whether a tax schedule is calculated alongside the book schedule; false disables the tax run | Immediate |
| DEP-CFG-025 | Evidence retention period | int years | 10 | 5 to 30 | Legal entity | Minimum retention for method, calculation, and schedule evidence; a longer legal requirement wins | Immediate |

Configuration change control:

1. A configuration change that affects a published method's calculation is applied by publishing a
   new method version, not by changing the method in place.
2. A change to rounding, negative-depreciation policy, or jurisdiction fallback is effective from a
   stated date and does not alter prior calculations.
3. Configuration values are recorded on the calculation evidence so that a later change does not
   obscure the basis of a released schedule.
4. A threshold of 0.00 means "always requires approval" for catch-up and dual control; it does not
   disable the control.

## 11. Edge Cases and Error Handling

### 11.1 Dates and Periods

| Case | Handling |
|---|---|
| In-service date before the method version's effective date | Resolution looks for an earlier effective version; if none exists, DEP-E-003. A version is never applied before its effective date. |
| In-service date on the last day of a month with `FULL_MONTH` | The full month is charged; the day of the month is irrelevant to the convention. |
| Disposal on the first day of a month | The prior month is the last charge under `FULL_MONTH` and `NEXT_MONTH`; the disposal month has no charge. |
| Disposal before the first depreciable period | No depreciation lines; `DISPOSED_BEFORE_SERVICE` exception; FAS handles the disposal accounting. |
| Leap day, 2028-02-29 | Counted as one day under `ACTUAL_DAYS`; February has 29 days for the factor. |
| 13-period or 52/53-week fiscal calendar | FAS supplies period start and end dates and period numbers; DEP prorates by actual days or fiscal months as configured. A period number above 12 is allowed. |
| Effective date equal to the last posted period end | Treated as inside the posted period for control purposes; DEP-E-019 unless retrospective authority exists. |
| Time zone | Business dates are legal-entity local dates; timestamps carry an offset. A calculation does not change period because of a time-zone boundary. |
| Schedule horizon exceeded | DEP-E-036; the user narrows the period or raises the horizon configuration. |
| Period starts before in-service and ends after disposal | Only the held portion is charged; the factor uses the overlap of the period and the held window. |

### 11.2 Amounts, Currency, and Rounding

| Case | Handling |
|---|---|
| Zero cost | Depreciable amount zero; schedule lines zero; no exception. |
| Residual equal to cost | Zero charges for the whole life; the asset remains at residual; no exception. |
| Residual greater than cost | DEP-E-008; no schedule. |
| Negative residual | DEP-E-008; no schedule. |
| Currency with zero minor units (JPY) | Charges are integers; no decimal fraction is stored. |
| Currency with three minor units (KWD, BHD, OMR) | Charges keep three decimals; rounding uses the third decimal. |
| Sum of rounded lines differs from the depreciable amount | The final line absorbs the difference; if the difference would breach residual, the line is capped and DEP-E-021 is raised. |
| Negative zero from rounding | Normalized to 0.00; a negative zero is never stored or posted. |
| Different asset and book currency | DEP-E-020 unless an approved rate converts at the input boundary and the schedule currency equals the book currency. |
| Cap in a different currency | Rejected at authoring with DEP-E-006; all method amounts use the book currency. |
| Very small depreciable amount over many periods | The first lines may round to 0.00; the final line carries the remaining amount; a zero-charge line is retained for period completeness. |

### 11.3 Life, Residual, and Calculation

| Case | Handling |
|---|---|
| Life of one month | One line for the full depreciable amount; convention still applies to the period boundary. |
| Life not a whole number of years with SYD or half-year | Whole years plus a final stub; the remaining amount is allocated so the total equals the depreciable amount. |
| Fully depreciated asset still active | Future charges zero; the schedule status is `Ended` only when no future periods remain; the asset remains active until FAS disposes it. |
| Opening carrying amount below residual | Zero charge under `ZERO`; DEP-E-021 under `BLOCK`; negative line under `ALLOW_WITH_APPROVAL` with approval. |
| Cap prevents full depreciation | DEP-E-040 warning; schedule released with the shortfall disclosed. |
| Floor above the remaining depreciable amount | The residual floor wins; the charge is capped; the floor is reported as applied. |
| Units used exceed expected total | Charge capped at the remaining depreciable amount; DEP-E-022 warning; the excess is reported. |
| Zero expected units | DEP-E-006; no units-of-production schedule. |
| Tiered usage exactly on a band boundary | The boundary unit belongs to the lower band; the next unit starts the next band. |
| Component disposed before the asset | Component schedule ends; asset schedule continues with the remaining components; component cost and accumulated are removed from the asset totals from the disposal date. |
| Pool member retired with proceeds | Retirement basis reported; FAS determines gain or loss; the pool continues with the remaining members. |
| Switch-over at the final period | One switch line is produced; the schedule ends at residual; no switch back. |
| Formula returns a negative amount | DEP-E-018 under `BLOCK`; negative line only under an approved policy. |
| Formula returns more than the remaining depreciable amount | Normalized and capped; DEP-E-021 or DEP-E-040 as applicable; the raw value is recorded in the exception evidence. |

### 11.4 Lifecycle, Change, and Approval

| Case | Handling |
|---|---|
| Two versions published for the same date | The second publication is rejected with DEP-E-005; the first remains effective. |
| Publishing a version with an earlier effective date than the current version | The earlier window is rejected if it overlaps; a non-overlapping earlier window is allowed only with retrospective authority. |
| Change effective in the current open period | Allowed prospectively; the current period uses the new basis from the effective date; prior periods are unchanged. |
| Change effective in a closed period | DEP-E-019; FAS period control also blocks posting; retrospective treatment requires approval and a restatement output. |
| Revaluation and impairment in the same period | Events are applied in effective-date order; the latest carrying amount is the basis; the calculation records both event identifiers. |
| Method superseded while a schedule is provisional | The provisional schedule is recalculated with the version effective on its dates; the superseded version is not used for new dates. |
| Rollback of a version used by released schedules | Released schedules keep the old version; the rollback version applies only to future calculations. |
| Author leaves the organization before approval | The version returns to `Draft` or is reassigned; the content hash remains; a new author cannot approve their own work. |
| Approval policy changes mid-review | The policy in force at submission governs; a later policy requires a new submission with the new policy evidence. |
| Mandatory method withdrawn by the authority | The method jurisdiction record is marked `Expired` or `Withdrawn` from the effective date; a replacement is published; existing schedules are not edited. |
| Deletion requested for a method or schedule | Rejected with DEP-E-004 or DEP-E-033; retention applies. |

### 11.5 Interfaces and Data

| Case | Handling |
|---|---|
| FAS unavailable | No new calculation; DEP-E-029; existing schedules and method registry remain usable. |
| CSL unavailable | Formula methods cannot execute; built-in methods continue; DEP-E-012 or DEP-E-013; fallback only if configured. |
| JUR unavailable | Local jurisdiction list and default tax method; calculation marked `JURISDICTION_MANUAL`; DEP-E-015 if no local rule. |
| MCR unavailable | Local currency table; functional currency only; DEP-E-034 for conversion. |
| Duplicate FAS event | Ignored by `event_id`; no double reduction of the basis or double disposal. |
| Out-of-order FAS event | Applied by effective date; a later-arriving earlier event triggers a new schedule version, not an edit. |
| Partial FAS response for a run | The run is `Incomplete`; calculated assets are returned; missing assets are listed with DEP-E-029; no silent omission. |
| FAS posted amount differs from the basis | `POSTED_AMOUNT_MISMATCH`; DEP does not change the calculated amount; FAS investigates. |
| Event references an asset not in the legal entity | Rejected with DEP-E-029 and logged; no cross-entity data is used. |
| Stub returns malformed JSON or a missing field | DEP-E-029 or DEP-E-006; the calculation fails; no partial schedule. |
| Unknown optional event field | Ignored; the event is still processed. |
| Unknown event type | Ignored and logged; no schedule effect. |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. **A-01** FAS remains the sole owner of the asset register and supplies a consistent snapshot,
   including the jurisdiction and book type, for every calculation.
2. **A-02** FAS supplies the remaining life and revised carrying amount after a revaluation,
   impairment, or partial disposal; DEP does not derive them from accounting entries.
3. **A-03** The fiscal calendar is defined by the ledger and supplied through FAS or the legal entity
   view; DEP does not create periods.
4. **A-04** A method's book currency equals the book type's currency; conversion, when needed, happens
   before the asset snapshot is used and is recorded on the calculation.
5. **A-05** The residual value supplied by FAS is the IAS 16 residual, net of expected disposal costs;
   DEP treats it as a floor and does not recompute it.
6. **A-06** CSL execution is deterministic and side-effect free; DEP does not need to sandbox the
   script itself, but it validates the contract and the result.
7. **A-07** JUR resolves the jurisdiction hierarchy; when it is absent, the local list and manual
   evidence are sufficient for a non-tax, single-jurisdiction deployment.
8. **A-08** Approval roles are configured in the governance service; DEP records the role and actor
   but does not authenticate them.
9. **A-09** A tax method's correctness is reviewed by a qualified tax professional; DEP records the
   source and review date but does not verify the law.
10. **A-10** The entity uses a single functional currency per ledger; parallel books may use the same
    or a different currency, but a schedule is single-currency.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution | Owner |
|---|---|---|---|---|
| DEP-OQ-001 | Should catch-up be permitted for any change in estimate when local GAAP requires the cumulative effect, or only for error correction and statutory change? | Affects change classification and the approval matrix | Default to prospective under IAS 8; permit catch-up only for error correction or a documented local requirement. Tax and Financial Reporting review. | Financial Reporting Manager |
| DEP-OQ-002 | Should a composite pool allocate by cost or by each member's reference charge? | Changes member-level accumulated depreciation and retirement basis | Keep cost allocation as the default for simplicity; allow reference-charge allocation where a tax rule requires it. | Tax Accountant |
| DEP-OQ-003 | What is the applicable depreciation treatment for each GCC jurisdiction (UAE, Saudi Arabia, Qatar, Oman, Bahrain, Kuwait), and which items are pooled? | Determines tax method parameter sets and effective dates | Obtain current authority guidance and legal review per jurisdiction; configure packs with source and review date; do not generalize. | Tax Reviewer |
| DEP-OQ-004 | Should the retained depreciation evidence be 10 years, or the local statutory retention period where longer? | Storage and legal hold | Use the longer of the configured period and the local requirement; record the jurisdiction basis. | Compliance |
| DEP-OQ-005 | How should a 13-period or 52/53-week fiscal calendar allocate a half-year convention? | Affects first and final period amounts | Treat the fiscal year as the convention year and spread the first-year fraction over its periods; document the method in the version. | Fixed Asset Manager |
| DEP-OQ-006 | Should a formula method be allowed to call another script or a shared function library? | Affects determinism, validation, and dependency tracking | Permit only DEP-bound, version-pinned calls declared as inputs; prohibit dynamic resolution. | CSL owner |
| DEP-OQ-007 | When a revaluation restates accumulated depreciation proportionally, should DEP reconstitute prior lines or only the future basis? | Affects schedule continuity and audit evidence | Keep prior lines and recalculate only future periods; store the revaluation evidence on the new schedule version. | Financial Reporting Manager |
| DEP-OQ-008 | Is a tax-book schedule required for every asset, or only where a tax adjustment is expected? | Affects run size and reconciliation | Calculate only where the tax method or a manual election requires it; report assets without a tax schedule as `NO_TAX_SCHEDULE`. | Tax Accountant |
| DEP-OQ-009 | Should negative depreciation be allowed at all, or only as a prospective zero charge with a separate reversal in FAS? | Affects policy and posting boundary | Prefer `ZERO` and a separate FAS adjustment; allow `ALLOW_WITH_APPROVAL` only where local GAAP requires a negative charge. | Controller |
| DEP-OQ-010 | Should the method catalog be shared across legal entities by default? | Affects governance and duplication | Keep global methods for standard patterns and legal-entity methods for local tax; require a reason for a legal-entity copy. | Configuration Specialist |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

All sources were opened on 2026-12-07. No source code, repository, database schema, private API, or
vendor internal design document was used. Quotations are avoided; the notes paraphrase.

| # | Source | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| S-1 | IAS 16 Property, Plant and Equipment — standard overview | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-16-property-plant-and-equipment/ | 2026-12-07 | The depreciation charge allocates a depreciable amount over a useful life; scope and measurement context for the method catalog and residual/life review. |
| S-2 | IAS 8 Basis of Preparation of Financial Statements — standard overview | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-8-basis-of-preparation-of-financial-statements/ | 2026-12-07 | Changes in accounting estimates are recognized prospectively; prior-period errors are corrected retrospectively; policy changes are retrospective unless impracticable. |
| S-3 | IAS 36 Impairment of Assets — standard overview | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-36-impairment-of-assets/ | 2026-12-07 | After an impairment, depreciation is adjusted in future periods over the revised carrying amount and remaining life; a reversal restores the carrying amount but not above the pre-impairment amount. |
| S-4 | IFRS 5 Non-current Assets Held for Sale and Discontinued Operations — standard overview | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ifrs-5-non-current-assets-held-for-sale-and-discontinued-operations/ | 2026-12-07 | Depreciation ceases when an asset is classified as held for sale. |
| S-5 | Depreciation methods and conventions | Microsoft Learn (Dynamics 365 Finance) | https://learn.microsoft.com/en-us/dynamics365/finance/fixed-assets/depreciation-methods-conventions | 2026-12-07 | Method families (straight-line, reducing balance, factor, consumption, remaining life) and the list of conventions; the idea that a changed final run date adjusts the final periods. |
| S-6 | Fixed asset depreciation conventions | Microsoft Learn (Dynamics 365 Finance) | https://learn.microsoft.com/en-us/dynamics365/finance/fixed-assets/fixed-asset-depreciation-conventions | 2026-12-07 | Detailed half-year, full-month, mid-quarter, mid-month (first of month and 15th), and half-year start/next-year convention semantics used to shape DEP's convention set. |
| S-7 | Prorate and Retirement Conventions | Oracle (Oracle Assets User Guide, cloud) | https://docs.oracle.com/en/cloud/saas/financials/26c/faias/prorate-and-retirement-conventions.html | 2026-12-07 | A prorate convention determines the first and last year of depreciation from the in-service date; a separate retirement convention may govern the final year, and authorities may require month or day proration. |

Source limitations and failed retrievals:

1. The ISO 3166-1 and ISO 3166-2 pages blocked automated retrieval with HTTP 403 at the time of
   authoring. The specification therefore names ISO 3166 as the code standard and defines the code
   shapes and local aliases it uses (`AE`, `AE-DU`, `AE-AJ`, `UAE_AJM`) locally in §1.6, §2.1.7, and
   Appendix B. No ISO page content is quoted or relied on as a source row.
2. No national tax authority page yielded a usable depreciation rule text in this session. The
   specification therefore asserts no tax rate, life, or pooling rule. Tax methods are configuration
   with a jurisdiction, source, legal review date, and effective window (`DEP-FR-016`,
   `DEP-BR-019`, `DEP-OQ-003`).
3. The IFRS pages above are public standard overviews, not the full licensed standard text. They
   informed terminology and the direction of the IAS 8 and IAS 36 treatments; the detailed business
   rules are this project's own analysis and are marked derived where they go beyond the overview.
4. Vendor pages were used for business concepts only: method and convention names, proration logic,
   and the distinction between prorate and retirement conventions. No vendor screen, table, API, or
   internal design is reproduced.

### 13.2 Derivation Notes

**Sourced (S):**

- S-1: depreciation allocates a depreciable amount over a useful life; residual value and useful life
  are estimates relevant to the method definition.
- S-2: a change in accounting estimate is applied prospectively; a prior-period error is corrected
  retrospectively; a change in accounting policy is retrospective unless impracticable.
- S-3: impairment reduces the carrying amount and future depreciation is adjusted over the remaining
  life; a reversal is limited to the pre-impairment carrying amount.
- S-4: depreciation ceases on held-for-sale classification.
- S-5/S-6: the named conventions and method families, and the principle that a convention determines
  the first and last depreciation periods.
- S-7: first-year and last-year proration may use different conventions, and authorities may require
  month-based or day-based proration.

**Derived (D):**

- D-1: the full method-type catalog, its parameter sets, the applicability model, and the resolution
  order.
- D-2: the version lifecycle, approval matrix, dual-control thresholds, and segregation rules.
- D-3: the formula input/output contract, determinism checks, fallback policy, and execution
  evidence.
- D-4: the schedule, line, calculation, component, pool, and comparison entities and their
  invariants.
- D-5: the jurisdiction registration and mandatory-override rules, including the local evidence
  fields.
- D-6: the cap, floor, maximum depreciation, negative-depreciation policy, and rounding-residual
  mechanics.
- D-7: the catch-up and retrospective output mechanics, including the rule that DEP produces output
  but never posts.
- D-8: the posting-basis record and the explicit no-journal contract.
- D-9: all worked examples and every numeric result in this specification.
- D-10: the error catalog, validation matrix, report catalog, and configuration parameters.
- D-11: the standalone and degraded modes and the contract test scenarios.

Where a statement is a legal or tax requirement, the specification records it as configuration with a
jurisdiction and effective date rather than as a universal rule. No statement in this specification
should be read as tax or legal advice.

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| DEP-FR-001 | Define a depreciation method in the catalog | Must | 3.1 |
| DEP-FR-002 | Support the required built-in method types | Must | 3.1 |
| DEP-FR-003 | Configure method applicability | Must | 3.1 |
| DEP-FR-004 | Retire a depreciation method | Must | 3.1 |
| DEP-FR-005 | Define typed method parameters with units and bounds | Must | 3.2 |
| DEP-FR-006 | Configure useful life and residual value | Must | 3.2 |
| DEP-FR-007 | Configure the rate, factor, and switch-over rule | Must | 3.2 |
| DEP-FR-008 | Configure first-period and last-period conventions | Must | 3.2 |
| DEP-FR-009 | Apply proration to partial periods | Must | 3.2 |
| DEP-FR-010 | Configure caps, floors, maximum depreciation, and negative-depreciation policy | Must | 3.2 |
| DEP-FR-011 | Configure rounding and residual assignment | Must | 3.2 |
| DEP-FR-012 | Declare a formula method's inputs, outputs, and result types | Must | 3.3 |
| DEP-FR-013 | Bind a formula method to a published CSL script version | Must | 3.3 |
| DEP-FR-014 | Validate formula determinism and output contract | Must | 3.3 |
| DEP-FR-015 | Handle formula execution failure and fallback | Must | 3.3 |
| DEP-FR-016 | Register a jurisdiction-specific method with source and effective dates | Must | 3.4 |
| DEP-FR-017 | Resolve the applicable method by jurisdiction, book, and date | Must | 3.4 |
| DEP-FR-018 | Enforce mandatory local and tax methods | Must | 3.4 |
| DEP-FR-019 | Maintain book and tax method sets in parallel | Must | 3.4 |
| DEP-FR-020 | Create a method version with effective dates | Must | 3.5 |
| DEP-FR-021 | Submit and review a method version | Must | 3.5 |
| DEP-FR-022 | Approve and publish a method version | Must | 3.5 |
| DEP-FR-023 | Supersede, roll back, or retire a method version | Must | 3.5 |
| DEP-FR-024 | Change useful life, residual, or method prospectively | Must | 3.5 |
| DEP-FR-025 | Apply IAS 8 change-in-estimate treatment | Must | 3.5 |
| DEP-FR-026 | Produce retrospective restatement output for error correction | Should | 3.5 |
| DEP-FR-027 | Generate a full depreciation schedule | Must | 3.6 |
| DEP-FR-028 | Calculate period depreciation for a depreciation run | Must | 3.6 |
| DEP-FR-029 | Handle additions, disposals, and transfers in a period | Must | 3.6 |
| DEP-FR-030 | Reflect revaluation and impairment in future depreciation | Must | 3.6 |
| DEP-FR-031 | Calculate units-of-production and usage-based charges | Must | 3.6 |
| DEP-FR-032 | Enforce the residual floor, cap, floor, and maximum depreciation | Must | 3.6 |
| DEP-FR-033 | Calculate component, group, and composite depreciation | Must | 3.6 |
| DEP-FR-034 | Calculate book and tax schedules in parallel | Must | 3.6 |
| DEP-FR-035 | Validate method completeness and parameter consistency | Must | 3.7 |
| DEP-FR-036 | Validate asset applicability before calculation | Must | 3.7 |
| DEP-FR-037 | Validate schedule arithmetic and evidence before release | Must | 3.7 |
| DEP-FR-038 | Simulate a schedule without committing results | Must | 3.8 |
| DEP-FR-039 | Compare methods side by side | Should | 3.8 |
| DEP-FR-040 | Run regression fixtures for a method version | Must | 3.8 |
| DEP-FR-041 | Provide a standalone depreciation calculator | Should | 3.9 |
| DEP-FR-042 | Enforce segregation of duties on method definition and approval | Must | 3.9 |
| DEP-FR-043 | Require dual control for high-impact method changes | Must | 3.9 |
| DEP-FR-044 | Retain an immutable method and calculation audit trail | Must | 3.9 |

No requirements are deprecated in this version.

## Appendix B. Glossary

| Term | Definition |
|---|---|
| **Accumulated depreciation** | The cumulative depreciation recognized for an asset, component, or pool since service, net of any reversal recognized through an approved negative-depreciation line. |
| **Actual-days convention** | A convention that prorates a period by the number of days the asset is held divided by the number of days in the period, using a calendar month or a 30-day month. |
| **Allocation basis** | The rule that distributes a pool charge or component cost: cost, reference charge, life, units, or manual. |
| **Approval evidence** | The recorded actor, role, policy, timestamp, decision, and content hash for an approval step. |
| **Book type** | A local depreciation book category: accounting, tax, management, statutory, or local GAAP. It is not a ledger and carries no accounts. |
| **Cap** | A configured maximum charge for a period, expressed as an amount or a percentage of cost. |
| **Catch-up** | A one-time adjustment for the cumulative difference between depreciation that would have been recognized under a changed basis and depreciation actually recognized. |
| **Component** | A separately depreciated part of an asset with its own cost, residual, life, method, and schedule. |
| **Composite method** | A pool method that applies one rate, derived from the members' reference annual depreciation divided by their total cost, to the pool. |
| **Content hash** | A deterministic digest of a method version's business content, used to prove what was approved and used. |
| **Convention** | The rule that fixes the first and last depreciable periods: full month, mid month, next month, half year, actual days, full period, or none. |
| **Declining balance** | A method that applies a constant rate to the opening carrying amount, producing a decreasing charge. |
| **Depreciable amount** | Cost or revalued carrying amount less residual value. |
| **Depreciation method** | The systematic allocation of a depreciable amount over a useful life, defined in DEP as a catalog entry with versions. |
| **Double declining** | A declining-balance method whose rate is a factor, normally 2.00, divided by the life in years. |
| **Effective date** | The first business date on which a version, rule, or change applies. |
| **External entity view** | A local, minimal definition of data owned by another capability, with owner, freshness, and fallback. |
| **Floor** | A configured minimum charge for a period, subject to the residual floor. |
| **Formula method** | A method whose charge is produced by a governed CSL script version through declared inputs and outputs. |
| **Full-month convention** | A convention that charges the whole month of service and excludes the month of disposal. |
| **Group method** | A pool method that depreciates a group of assets as one unit for accounting convenience. |
| **Half-year convention** | A convention that charges half of the first year's annual amount and half of the final year's amount, with full years in between. |
| **IAS 8 change in estimate** | A change in useful life, residual value, or expected consumption pattern, applied prospectively. |
| **IAS 8 prior-period error** | An omission or misstatement in prior-period financial statements, corrected retrospectively subject to materiality. |
| **Input hash** | A deterministic digest of a calculation's input snapshot, method version, and jurisdiction resolution. |
| **ISO 3166-1 / 3166-2** | International standards for country codes (two letters, for example `AE`) and subdivision codes (`AE-DU`, `AE-AJ`). DEP uses these shapes and locally defined aliases such as `UAE_AJM`. |
| **Jurisdiction** | A country, subdivision, free zone, or other regulatory geography identified by a code and used to resolve methods. |
| **Mandatory method** | A jurisdiction method that must apply for its scope unless an approved override exists. |
| **Maximum depreciation** | A configured ceiling on a period charge, applied with the cap. |
| **Method version** | An effective-dated, governed definition of a method; immutable after publication. |
| **Mid-month convention** | A convention that charges half a month in the first depreciable month and half a month in the final month. |
| **Negative depreciation** | A charge below zero produced when the carrying amount falls below residual value; permitted only under an approved policy. |
| **Next-month convention** | A convention that starts depreciation in the month after service and excludes the disposal month. |
| **Posting basis** | Amount, period, dimension, and evidence output that FAS uses to build its own journal; it contains no account or journal. |
| **Prospective treatment** | Applying a change only to the current and future periods. |
| **Residual value** | The estimated disposal amount net of disposal costs at the end of useful life; DEP enforces it as a floor. |
| **Retrospective treatment** | Restating prior periods as if a corrected basis had always applied; permitted only for prior-period error correction and produced as output only. |
| **Schedule** | An ordered set of period lines for an asset, component, or pool under one method version and book type. |
| **Split / supersession** | A new schedule or version that replaces a prior one while the prior record is retained. |
| **Sum-of-years-digits** | A method that applies a declining fraction of the depreciable amount, based on remaining life over the sum of years. |
| **Switch-over** | A permanent change from a declining charge to a straight-line charge over the remaining life when the straight-line charge is higher. |
| **Tiered method** | A method whose rate or charge depends on the cumulative usage or cost band. |
| **Units of production** | A method that charges the depreciable amount per expected unit multiplied by units used. |
| **Useful life** | The period over which an asset is expected to be available for use, in whole months for period-based methods. |

## Appendix C. Standalone Build Checklist

A team can build and accept DEP using this specification and the stubs it defines. The checklist
lists everything required; nothing on it depends on another module's specification.

### C.1 Entities and Data

- [ ] `DepreciationMethod`, `MethodVersion`, `MethodParameter`, `MethodConvention`, `MethodFormula`,
      `MethodApplicability`, `MethodJurisdiction`, `MethodApproval`, `MethodChange`,
      `MethodTestCase`, `MethodTestRun`.
- [ ] `BookType`, `AssetDepreciationInput`, `DepreciationCalculation`, `DepreciationSchedule`,
      `ScheduleLine`, `ComponentAllocation`, `GroupPool`, `MethodComparison`.
- [ ] Every field, required flag, invariant, and lifecycle in §2.1 and §2.4.
- [ ] Local external views in §2.2 with owner, freshness, and fallback.
- [ ] A local evidence store for calculations, schedules, approvals, tests, and exceptions.

### C.2 Method Catalog and Parameters

- [ ] All eleven method types and their allowed parameter sets.
- [ ] Life, residual, rate, factor, switch-over, cap, floor, maximum, negative policy, rounding,
      currency, book type, component, and pool parameters.
- [ ] All seven conventions and the compatible proration bases.
- [ ] Applicability rules by class, book, jurisdiction, cost, and in-service date.
- [ ] Method code uniqueness, version numbering, content hash, and effective windows.

### C.3 Formula Methods

- [ ] Declared inputs with sources and declared outputs with ranges.
- [ ] Script binding to a published `DEPRECIATION` version.
- [ ] Determinism check, prohibited-operation rejection, output normalization, and execution hash.
- [ ] Failure policy `BLOCK_CALCULATION` and `USE_CONFIGURED_FALLBACK`.
- [ ] The local CSL stub and the formula conformance scenarios CT-05 to CT-09.

### C.4 Jurisdiction and Tax

- [ ] Jurisdiction registration with country, subdivision, free zone, book, mandatory flag, source,
      legal review date, and effective window.
- [ ] Resolution order and the local jurisdiction stub with `AE`, `AE-DU`, `AE-AJ`, `SA`, `QA`, `OM`,
      `BH`, `KW`, `GCC`, and `GLOBAL`.
- [ ] Mandatory override approval and evidence.
- [ ] Parallel book and tax schedules and the difference report.
- [ ] The local JUR stub and the conformance scenarios CT-10 to CT-13.

### C.5 Calculation

- [ ] Straight line, declining balance with switch-over, double declining, sum-of-years, units of
      production, tiered, composite, component, group, tax, and formula schedules.
- [ ] Full-month, mid-month, next-month, half-year, actual-days, full-period, and no-convention
      proration.
- [ ] Additions, disposals, transfers, revaluation, impairment, held-for-sale, and changes in life,
      residual, or method.
- [ ] Residual floor, cap, floor, maximum depreciation, negative-depreciation policy, rounding, and
      final-line residual.
- [ ] Component, pool, and book/tax parallel calculations.
- [ ] Every worked example in §4.2 and §5, with the stated amounts.

### C.6 Interfaces and Events

- [ ] EXT-DEP-FAS-02 inbound contract and the FAS asset/run stub.
- [ ] EXT-DEP-CSL-01 formula execution contract and the CSL stub.
- [ ] EXT-DEP-JUR-01 resolution contract and the JUR stub.
- [ ] EXT-DEP-MCR-01 optional currency contract and the local currency table.
- [ ] EXT-DEP-FAS-01 outbound schedule and period contract, including the posting basis.
- [ ] Published events in §7.4 and consumed events in §7.5, with duplicate and out-of-order behavior.
- [ ] Conformance scenarios CT-01 to CT-32.

### C.7 Controls and Evidence

- [ ] Segregation of duties for author, reviewer, approver, and publisher.
- [ ] Dual control for formula, tax, retrospective, and above-threshold changes.
- [ ] Approval matrix in §9.2 and evidence fields in §2.1.8.
- [ ] Immutable published versions and released schedules; retention and legal hold.
- [ ] Period control against the last posted depreciation period.
- [ ] No journal, account, or posting identifier anywhere in DEP's output.

### C.8 Reporting and Calculator

- [ ] DEP-RPT-001 to DEP-RPT-016 with grain, parameters, columns, totals, and drill-down.
- [ ] The standalone calculator with `NON_POSTABLE` output.
- [ ] Method comparison and regression evidence.
- [ ] Exportable audit trail from method definition to calculation.

### C.9 Acceptance

- [ ] Every FR in Appendix A has a passing positive and negative acceptance test.
- [ ] Every calculation and algorithm example is reproduced exactly.
- [ ] Every error code in §4.4 is reachable and produces its business message.
- [ ] The module runs with the FAS, CSL, and JUR stubs and with the MCR stub absent.
- [ ] The degraded modes in §7.7 behave as stated.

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

**Global data in this module:** built-in method templates and IAS/tax guidance are global; tenant methods, versions, applicability, schedules, and calculations are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| DepreciationMethod | `(tenant_id, method_code)` |
| MethodVersion | `(tenant_id, method_id, version_number)` |
| DepreciationSchedule | `(tenant_id, asset_id, book_type, period_id)` |
| MethodApplicability | `(tenant_id, method_id, asset_class_id, jurisdiction_code, effective_from)` |
| DepreciationCalculation | `(tenant_id, request_id)` |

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

