---
module_id: MCR
module_name: MultiCurrency
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: []
  optional: [GNL, ACP, ACR, CSB, FAS, PYR, PDC]
provides_to: [GNL, ACP, ACR, CSB, FAS, PYR, PDC]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# MultiCurrency — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial specification of the MultiCurrency module, including currency master, rate governance, conversion services, revaluation, translation, exposure, and the local GNL posting contract. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

The MultiCurrency module (MCR) owns the organization's currency and exchange-rate policy. It maintains
the currency master, the rate types used for different business purposes, the published exchange
rates and their approval evidence, and the rules that make currency conversion deterministic. It
converts amounts for documents, taxes, payments, budgets, and forecasts; it revalues open monetary
items in foreign currency; it translates ledger balances into reporting currencies; and it reports
currency exposure and foreign-exchange results.

The module exists because foreign-currency amounts are not comparable or additive without an
explicit, auditable conversion decision. Every conversion must answer four questions in the same way
for every consuming process: which rate was used, in which direction it was quoted, on which date it
was effective, and how the result was rounded. MultiCurrency is the single business owner of those
answers. Transaction modules (accounts payable, accounts receivable, cash and bank, fixed assets,
payroll, and post-dated cheques) consume the rates and the conversion results, but they continue to
own their documents, their settlement postings, and the realized exchange differences that arise when
a foreign-currency item is settled.

The specification is written so that the module can be built and accepted on its own. It provides
currency and rate reference data and a conversion capability that are useful without any accounting
ledger, and it adds revaluation, translation, and posting behavior when the optional peers are
present.

### 1.2 Business Outcomes

1. Every foreign-currency amount in the organization is converted with a published, approved rate
   whose direction, type, effective date, and rounding are recorded and reproducible.
2. Rates are entered or imported once, approved under segregation of duties, published to all
   consumers, and never silently overwritten; a correction is a visible supersession with an audit
   trail.
3. A missing or stale rate stops the affected business process with a clear, actionable message
   instead of producing a plausible but wrong amount.
4. Open foreign-currency receivables, payables, bank balances, and intercompany balances are
   revalued at each reporting date, and the resulting unrealized gain or loss is posted, reversed,
   and reconciled under a defined policy.
5. Financial statements of a foreign operation or a foreign-currency ledger are translated into each
   reporting currency using closing, average, and historical rates, with a cumulative translation
   adjustment that balances by construction.
6. Treasury and finance can see the net open position by currency and legal entity, the realized and
   unrealized foreign-exchange result, and a simple sensitivity to a rate movement.
7. The boundary between realized exchange differences (owned and posted by the transaction module)
   and unrealized revaluation and translation (owned and posted by MCR) is explicit, so no gain or
   loss is counted twice or omitted.

### 1.3 In Scope

1. **Currency master** — ISO 4217 currency codes, names, numeric codes, minor units, rounding
   modes, symbols, cash denominations, effective dates, activation and deactivation, and irrevocable
   fixed rates for legacy currencies.
2. **Rate types and rate policy** — spot, buying, selling, average, historical, budget, and
   contractual rate types; the business purpose of each; which purposes may use which type;
   approval requirements; effective dating; validity and staleness.
3. **Rate maintenance and governance** — manual entry, import from a rate source, batch validation,
   approval, publication, revision by supersession, withdrawal, locking, rate history, and audit.
4. **Quotation and conversion** — direct and indirect quotation, inverse rates, cross rates,
   triangulation through the functional currency, rounding and precision, round-trip consistency,
   conversion-date selection, rate-selection hierarchy, missing-rate and stale-rate behavior.
5. **Conversion services** — document totals, document lines, tax amounts, payments and settlements,
   budgets, forecasts, and statistical amounts; residual handling; conversion into one or more
   reporting currencies.
6. **Multiple reporting currencies** — functional currency per ledger, additional reporting and
   statutory currencies, translation ledgers, and the assignment of closing, average, and historical
   rate classes to accounts.
7. **Revaluation** — eligibility of monetary items and accounts, revaluation date, rate selection,
   cumulative and differential methods, gain and loss accounts, run lifecycle (preview, calculate,
   approve, post, reverse), thresholds, manual override, and audit.
8. **Realized foreign-exchange support** — the deterministic method that transaction modules apply
   on settlement, including partial settlement, proportional release, rounding, and the interaction
   with revaluation; publication of applied revaluation rates back to those modules.
9. **Translation** — translation of a trial balance at closing, average, and historical rates,
   cumulative translation adjustment, retained earnings and equity treatment, comparative periods,
   reversal and re-run.
10. **Exposure reporting** — open monetary positions by currency and legal entity supplied by peers
    or entered manually, net exposure, simple sensitivity, and realized/unrealized summaries.
11. **Rounding** — currency minor units, cash rounding, document and line residuals, tax rounding,
    residual accounts, and rounding-difference reporting.
12. **Controls** — segregation of duties for rate entry and approval, revaluation and translation
    approval, override authority, rate locking and period freeze, audit evidence, and retention.

### 1.4 Out of Scope

1. **Invoice, payment, receipt, payroll, asset, and cheque posting.** Transaction modules own those
   documents and post them. MCR neither creates nor posts a supplier invoice, customer invoice,
   payment, receipt, payroll run, depreciation entry, or cheque entry.
2. **Realized foreign-exchange posting.** Transaction modules recognize and post realized exchange
   differences on settlement. MCR publishes the method and the applied rates they must use, and it
   reports the realized results they publish, but it does not post them.
3. **Consolidation and intercompany elimination.** Group consolidation, elimination journals, and
   the consolidation ledger are owned by the general ledger domain. MCR translates individual
   ledgers and reports the translation reserve; it does not eliminate intercompany balances.
4. **Hedge accounting measurement and effectiveness testing.** Hedge relationships may be
   referenced informationally on exposure records, but hedge designation, effectiveness testing, and
   hedge-reserve accounting are not specified here.
5. **Hyperinflation accounting (for example IAS 29 restatement).** MCR records the reporting currency
   and translates at policy rates; restatement of a hyperinflationary economy's balances is a
   separate statutory process.
6. **Tax determination and statutory reporting.** MCR converts tax amounts at the transaction rate;
   it does not determine tax rates, tax treatment, or tax returns.
7. **Bank account master data and payment execution.** Bank accounts, statements, and payment
   execution are owned by cash and bank.
8. **Cryptocurrencies, commodity units, and non-ISO units of measure.** Only ISO 4217 currencies
   and the configured legacy currencies are in scope.
9. **User-interface design, technology, storage, protocols, and security implementation.** These are
   outside the project's scope by policy.
10. **Performance and availability targets.** No throughput or latency target is specified.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| Currency Administrator | Creates and maintains currencies, currency pairs, rate types, and rate sources; may enter rates but may not approve them where segregation of duties applies. |
| Rate Source Administrator | Configures external rate sources, monitors imports, resolves rejected lines, and certifies source reliability. |
| Treasury Analyst | Enters or requests rates, performs ad hoc conversions, monitors exposure, and prepares revaluation and translation runs for review. |
| Accountant | Calculates and reviews revaluation and translation runs, posts approved runs, and reconciles the resulting journals to the ledger. |
| Cashier | Settles cash amounts at the point of receipt or payment, including cash rounding to the smallest denomination. |
| Financial Controller | Owns currency and rate policy; approves rates, revaluation runs, translation runs, overrides, retroactive corrections, and rate unlocks. |
| Business Unit Finance | Supplies or confirms exposure data for its unit, reviews unit-level exposure, and explains variances. |
| Auditor | Reads rate history, approval evidence, conversion audit records, and run evidence; may not change any record. |
| External Rate Source | External provider of published rates, such as a central bank or a market-data service (system actor, outside the organization). |

Actors may hold more than one role in a small organization. Where a rule requires segregation of
duties, the roles named in the rule must be held by different actors for the same record
(MCR-FR-055).

### 1.6 Definitions Used in This Specification

| Term | Definition |
|---|---|
| Functional currency | The currency of the primary economic environment in which a legal entity operates and in which its ledger keeps its accounting records. Every ledger has exactly one functional currency. |
| Reporting currency | A currency in which financial statements are presented in addition to, or instead of, the functional currency. |
| Transaction currency | The currency in which a business document is denominated. |
| Foreign currency | Any currency other than the functional currency of the ledger being considered. |
| Rate | A number expressing the value of one currency in another, always stated with a direction. |
| Quotation direction | The pairing of `from_currency` and `to_currency` and the declaration of which currency is the base: a rate of 1 unit of `from` = `rate` units of `to`. |
| Direct quotation | A rate quoted with the foreign currency as the base and the functional currency as the terms currency. |
| Indirect quotation | A rate quoted with the functional currency as the base and the foreign currency as the terms currency. |
| Inverse rate | The reciprocal of a quoted rate, rounded to the configured precision before use. |
| Cross rate | A rate between two currencies derived from their rates to a common third currency. |
| Triangulation | Conversion through the functional currency using two rates, rounding only at the final step unless a statutory rule requires otherwise. |
| Rate type | A classification of a rate by business purpose (spot, buying, selling, average, historical, budget, contractual). |
| Staleness | The condition in which the most recent rate available for a pair and type is older than the configured maximum age for the purpose. |
| Monetary item | A right to receive, or an obligation to deliver, a fixed or determinable number of currency units (for example a trade receivable, trade payable, or foreign-currency bank balance). |
| Non-monetary item | An item that does not represent a fixed number of currency units (for example inventory at cost, a prepayment, deferred revenue, or a fixed asset carried at cost). |
| Revaluation | Restating the functional-currency carrying amount of an open monetary item at a closing rate, recognizing an unrealized exchange difference. |
| Realized exchange difference | The exchange difference that arises when a foreign-currency item is settled, or when the related monetary asset or liability is otherwise derecognized. |
| Unrealized exchange difference | The exchange difference that arises from restating an open monetary item at a different rate without settlement. |
| Cumulative translation adjustment (CTA) | The equity reserve that holds the cumulative translation differences arising from translating a ledger or foreign operation into a reporting currency. |
| Translation | Restating the balances of a ledger in a reporting currency using closing, average, and historical rate classes. |
| Closing rate | The rate at the reporting date applied to assets and liabilities in translation. |
| Average rate | A rate representing the average exchange rate over a period, applied to income and expense in translation. |
| Historical rate | The rate that was effective when a transaction or equity contribution occurred, applied to equity and to non-monetary items carried at historical cost. |
| Revaluation run | A controlled calculation that revalues a defined population of open monetary items as of a date and, when approved, posts the result. |
| Translation run | A controlled calculation that translates a ledger's trial balance into a reporting currency and posts the cumulative translation adjustment. |
| Rounding residual | The difference between a converted document total and the sum of the converted lines or tax amounts, arising from rounding at different levels. |
| Cash rounding | Adjustment of a cash amount to the smallest denomination in circulation for the currency. |
| Exposure | The net open monetary position in a currency, before or after offsetting assets and liabilities, expressed in the functional currency. |

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


The module owns the entities below. Amounts are decimal strings with the ISO 4217 scale of the
currency named in the same object unless a field states another scale. Rates are decimal strings with
at least 12 significant digits, and every rate field states its direction. *(Shared definition,
locally restated.)*

#### Currency

```json
{
  "name": "Currency",
  "kind": "aggregate_root",
  "description": "A currency that the organization may use in documents, ledgers, or reports.",
  "identity": ["currency_code"],
  "fields": [
    {"name": "currency_code", "type": "string(3)", "required": true, "immutable": true,
     "description": "ISO 4217 alphabetic code, or the configured legacy code."},
    {"name": "numeric_code", "type": "string(3)", "required": true, "immutable": true,
     "description": "ISO 4217 numeric code, zero-padded."},
    {"name": "currency_name", "type": "string(100)", "required": true},
    {"name": "minor_units", "type": "int", "required": true,
     "description": "Decimal places of the currency, 0 to 4, from ISO 4217."},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "display_symbol", "type": "string(8)", "required": false},
    {"name": "smallest_cash_denomination", "type": "decimal(18,6)", "required": false,
     "description": "Smallest physical denomination in circulation, for cash rounding."},
    {"name": "cash_rounding_method", "type": "enum(NEAREST|UP|DOWN|NONE)", "required": true},
    {"name": "currency_kind", "type": "enum(ISO|LEGACY_FIXED)", "required": true},
    {"name": "fixed_rate_numerator", "type": "decimal(20,12)", "required": false,
     "description": "For LEGACY_FIXED: units of this currency per one unit of the legacy base currency."},
    {"name": "legacy_base_currency", "type": "string(3)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive|Retired)", "required": true}
  ],
  "invariants": [
    "minor_units BETWEEN 0 AND 4",
    "currency_kind = LEGACY_FIXED IMPLIES fixed_rate_numerator > 0 AND legacy_base_currency IS NOT NULL",
    "effective_to IS NULL OR effective_to >= effective_from",
    "minor_units and currency_kind are immutable after the first published rate or posted document"
  ],
  "lifecycle": "MCR-SM-001"
}
```

#### CurrencyPair

```json
{
  "name": "CurrencyPair",
  "kind": "aggregate_root",
  "description": "The declared quotation convention for converting between two currencies.",
  "identity": ["pair_id"],
  "fields": [
    {"name": "pair_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "quotation_convention", "type": "enum(DIRECT|INDIRECT)", "required": true,
     "description": "DIRECT when the foreign currency is the base, INDIRECT when the functional currency is the base."},
    {"name": "market_convention_note", "type": "string(200)", "required": false,
     "description": "Business note on the market convention used by the named rate source."},
    {"name": "triangulation_allowed", "type": "bool", "required": true},
    {"name": "preferred_cross_currency", "type": "string(3)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive|Retired)", "required": true}
  ],
  "invariants": [
    "from_currency <> to_currency",
    "at most one Active pair exists for an ordered currency pair on a date",
    "the inverse pair is derived, never independently negotiated"
  ],
  "lifecycle": "MCR-SM-001"
}
```

#### RateType

```json
{
  "name": "RateType",
  "kind": "aggregate_root",
  "description": "A rate classification with a defined business purpose and usage policy.",
  "identity": ["rate_type_code"],
  "fields": [
    {"name": "rate_type_code", "type": "string(16)", "required": true, "immutable": true},
    {"name": "rate_type_name", "type": "string(60)", "required": true},
    {"name": "rate_family", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "purpose_description", "type": "string(300)", "required": true},
    {"name": "allowed_purposes", "type": "array(enum(DOCUMENT|TAX|PAYMENT|SETTLEMENT|REVALUATION|TRANSLATION_CLOSING|TRANSLATION_AVERAGE|TRANSLATION_EQUITY|BUDGET|FORECAST|STATISTICAL|EXPOSURE))", "required": true},
    {"name": "quotation_basis", "type": "enum(DIRECT|INDIRECT|AS_SOURCE)", "required": true},
    {"name": "approval_required", "type": "bool", "required": true},
    {"name": "max_age_days", "type": "int", "required": true, "description": "0 means the rate must be effective on the conversion date."},
    {"name": "revaluation_allowed", "type": "bool", "required": true},
    {"name": "translation_role", "type": "enum(NONE|CLOSING|AVERAGE|HISTORICAL)", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive|Retired)", "required": true}
  ],
  "invariants": [
    "BUDGET rates have allowed_purposes containing only BUDGET, FORECAST, and STATISTICAL",
    "HISTORICAL rates have translation_role = HISTORICAL and revaluation_allowed = false",
    "revaluation_allowed = true implies REVALUATION is in allowed_purposes",
    "at most one Active rate type per rate_type_code"
  ],
  "lifecycle": "MCR-SM-001"
}
```

#### RateSource

```json
{
  "name": "RateSource",
  "kind": "aggregate_root",
  "description": "A provider of exchange rates, external or internal, with a declared reliability and priority.",
  "identity": ["source_id"],
  "fields": [
    {"name": "source_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_name", "type": "string(100)", "required": true},
    {"name": "source_type", "type": "enum(CENTRAL_BANK|COMMERCIAL_BANK|MARKET_DATA|INTERNAL|MANUAL)", "required": true},
    {"name": "base_currency", "type": "string(3)", "required": true,
     "description": "Currency against which the source quotes its rates."},
    {"name": "quotation_direction", "type": "enum(FOREIGN_PER_BASE|BASE_PER_FOREIGN)", "required": true},
    {"name": "publication_time_local", "type": "time", "required": false},
    {"name": "publication_timezone", "type": "string(40)", "required": false},
    {"name": "publication_days", "type": "array(string(3))", "required": false,
     "description": "Weekdays on which the source publishes; an empty list means every business day."},
    {"name": "priority", "type": "int", "required": true, "description": "Lower value is tried first."},
    {"name": "reliability_rating", "type": "enum(PRIMARY|SECONDARY|FALLBACK|MANUAL)", "required": true},
    {"name": "contract_reference", "type": "string(80)", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true}
  ],
  "invariants": [
    "priority >= 1",
    "at most one Active source with reliability_rating = PRIMARY for a base currency"
  ],
  "lifecycle": "MCR-SM-001"
}
```

#### ExchangeRate

```json
{
  "name": "ExchangeRate",
  "kind": "aggregate_root",
  "description": "A published conversion rate with direction, type, effective date, and approval evidence.",
  "identity": ["rate_id"],
  "fields": [
    {"name": "rate_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "from_currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "to_currency", "type": "string(3)", "required": true, "immutable": true},
    {"name": "rate_type_code", "type": "ref(RateType)", "required": true, "immutable": true},
    {"name": "effective_date", "type": "date", "required": true, "immutable": true},
    {"name": "rate", "type": "decimal(20,12)", "required": true,
     "description": "Units of to_currency per one unit of from_currency."},
    {"name": "quotation", "type": "enum(DIRECT|INDIRECT)", "required": true},
    {"name": "derivation", "type": "enum(MANUAL|IMPORTED|INVERSE|CROSS)", "required": true},
    {"name": "source_id", "type": "ref(RateSource)", "required": true},
    {"name": "import_batch_id", "type": "ref(RateImportBatch)", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Published|Superseded|Withdrawn|Rejected)", "required": true},
    {"name": "entered_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "published_at", "type": "datetime", "required": false},
    {"name": "supersedes_rate_id", "type": "ref(ExchangeRate)", "required": false},
    {"name": "superseded_by_rate_id", "type": "ref(ExchangeRate)", "required": false},
    {"name": "lock_id", "type": "ref(RateLock)", "required": false},
    {"name": "change_reason", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "rate > 0 and from_currency <> to_currency",
    "status = Published IMPLIES approved_by IS NOT NULL OR the rate type does not require approval",
    "at most one Published rate per (from_currency, to_currency, rate_type_code, effective_date)",
    "supersession chains are acyclic and a Superseded rate is terminal",
    "a rate covered by an Active RateLock cannot be revised or withdrawn"
  ],
  "lifecycle": "MCR-SM-002"
}
```

#### RateImportBatch

```json
{
  "name": "RateImportBatch",
  "kind": "aggregate_root",
  "description": "A received set of source rates validated and released as one business event.",
  "identity": ["batch_id"],
  "fields": [
    {"name": "batch_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_id", "type": "ref(RateSource)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "received_at", "type": "datetime", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "accepted_count", "type": "int", "required": true},
    {"name": "rejected_count", "type": "int", "required": true},
    {"name": "duplicate_count", "type": "int", "required": true},
    {"name": "checksum", "type": "string(64)", "required": true},
    {"name": "status", "type": "enum(Received|Validated|PartiallyAccepted|Accepted|Rejected|Published)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "notes", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "line_count = accepted_count + rejected_count",
    "status = Published IMPLIES accepted_count > 0 AND approved_by IS NOT NULL"
  ],
  "lifecycle": "MCR-SM-003"
}
```

#### RateImportLine

```json
{
  "name": "RateImportLine",
  "kind": "entity",
  "description": "One source rate as received, with its validation outcome.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "batch_id", "type": "ref(RateImportBatch)", "required": true},
    {"name": "line_number", "type": "int", "required": true},
    {"name": "raw_from_currency", "type": "string(3)", "required": true},
    {"name": "raw_to_currency", "type": "string(3)", "required": true},
    {"name": "raw_rate", "type": "string(32)", "required": true},
    {"name": "raw_effective_date", "type": "date", "required": true},
    {"name": "validation_status", "type": "enum(Valid|Invalid|Duplicate)", "required": true},
    {"name": "error_code", "type": "string(8)", "required": false,
     "description": "Error code from the catalog in §4.4."},
    {"name": "exchange_rate_id", "type": "ref(ExchangeRate)", "required": false},
    {"name": "variance_percent", "type": "decimal(9,4)", "required": false,
     "description": "Difference against the previous published rate for the same pair and type."}
  ],
  "invariants": [
    "validation_status = Valid IMPLIES error_code IS NULL",
    "validation_status = Duplicate IMPLIES exchange_rate_id IS NULL"
  ]
}
```

#### RateApproval

```json
{
  "name": "RateApproval",
  "kind": "entity",
  "description": "The evidence of one approval or rejection decision on a rate or import batch.",
  "identity": ["approval_id"],
  "fields": [
    {"name": "approval_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "object_type", "type": "enum(EXCHANGE_RATE|RATE_IMPORT_BATCH|REVALUATION_RUN|TRANSLATION_RUN|RATE_LOCK|MANUAL_EXPOSURE|RATE_CORRECTION)", "required": true},
    {"name": "object_id", "type": "uuid", "required": true},
    {"name": "step_number", "type": "int", "required": true},
    {"name": "required_role", "type": "string(40)", "required": true},
    {"name": "decision", "type": "enum(Pending|Approved|Rejected)", "required": true},
    {"name": "actor_id", "type": "uuid", "required": false},
    {"name": "actor_role", "type": "string(40)", "required": false},
    {"name": "decided_at", "type": "datetime", "required": false},
    {"name": "comment", "type": "string(300)", "required": false}
  ],
  "invariants": [
    "decision = Pending IMPLIES actor_id IS NULL",
    "for one object, approval steps are numbered consecutively from 1"
  ]
}
```

#### RateLock

```json
{
  "name": "RateLock",
  "kind": "aggregate_root",
  "description": "A declared period in which rates may not be revised, used when books are frozen.",
  "identity": ["lock_id"],
  "fields": [
    {"name": "lock_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "scope_type", "type": "enum(PAIR|RATE_TYPE|GLOBAL)", "required": true},
    {"name": "scope_value", "type": "string(40)", "required": false,
     "description": "Pair key from_currency/to_currency or rate_type_code; empty for GLOBAL."},
    {"name": "from_date", "type": "date", "required": true},
    {"name": "to_date", "type": "date", "required": true},
    {"name": "reason", "type": "string(300)", "required": true},
    {"name": "locked_by", "type": "uuid", "required": true},
    {"name": "locked_at", "type": "datetime", "required": true},
    {"name": "released_by", "type": "uuid", "required": false},
    {"name": "released_at", "type": "datetime", "required": false},
    {"name": "status", "type": "enum(Active|Released)", "required": true}
  ],
  "invariants": [
    "to_date >= from_date",
    "status = Released IMPLIES released_by IS NOT NULL",
    "at most one Active GLOBAL lock per ledger and date"
  ],
  "lifecycle": "MCR-SM-004"
}
```

#### ConversionRequest

```json
{
  "name": "ConversionRequest",
  "kind": "aggregate_root",
  "description": "A business request to convert an amount, with the purpose that governs rate policy.",
  "identity": ["request_id"],
  "fields": [
    {"name": "request_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "purpose", "type": "enum(DOCUMENT|DOCUMENT_LINE|TAX|PAYMENT|SETTLEMENT|BUDGET|FORECAST|STATISTICAL|REVALUATION|TRANSLATION|EXPOSURE|INQUIRY)", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "requested_date", "type": "date", "required": true},
    {"name": "rate_type_requested", "type": "ref(RateType)", "required": false},
    {"name": "source_module", "type": "string(8)", "required": false},
    {"name": "source_document_ref", "type": "string(80)", "required": false},
    {"name": "rounding_rule_id", "type": "ref(RoundingRule)", "required": false},
    {"name": "allow_stale_override", "type": "bool", "required": true},
    {"name": "override_authority_id", "type": "uuid", "required": false},
    {"name": "requested_by", "type": "uuid", "required": true},
    {"name": "requested_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "amount.amount >= 0",
    "amount.currency <> to_currency",
    "allow_stale_override = true IMPLIES override_authority_id IS NOT NULL"
  ]
}
```

#### ConversionResult

```json
{
  "name": "ConversionResult",
  "kind": "entity",
  "description": "The reproducible outcome of one conversion request, retained as audit evidence.",
  "identity": ["result_id"],
  "fields": [
    {"name": "result_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "request_id", "type": "ref(ConversionRequest)", "required": true},
    {"name": "converted_amount", "type": "money", "required": false},
    {"name": "rate_used", "type": "decimal(20,12)", "required": false,
     "description": "Rate actually applied, in the direction from the request currency to the target currency."},
    {"name": "rate_id", "type": "ref(ExchangeRate)", "required": false},
    {"name": "rate_type_used", "type": "ref(RateType)", "required": false},
    {"name": "rate_effective_date", "type": "date", "required": false},
    {"name": "quotation_used", "type": "enum(DIRECT|INVERSE|TRIANGULATED)", "required": false},
    {"name": "conversion_path", "type": "array(object)", "required": true,
     "description": "Ordered legs, each with from_currency, to_currency, rate, and rate_id."},
    {"name": "intermediate_amount", "type": "money", "required": false},
    {"name": "stale", "type": "bool", "required": true},
    {"name": "stale_override", "type": "bool", "required": true},
    {"name": "rounding_precision", "type": "int", "required": true},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "rounding_difference", "type": "decimal(18,6)", "required": false},
    {"name": "business_error", "type": "string(8)", "required": false,
     "description": "Error code from the catalog in §4.4."},
    {"name": "created_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "converted_amount IS NULL IF AND ONLY IF business_error IS NOT NULL",
    "conversion_path is never empty for a successful result",
    "rate_used > 0"
  ]
}
```

#### RoundingRule

```json
{
  "name": "RoundingRule",
  "kind": "aggregate_root",
  "description": "The rounding and residual policy applied to a conversion scope.",
  "identity": ["rule_id"],
  "fields": [
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_name", "type": "string(80)", "required": true},
    {"name": "scope_type", "type": "enum(CURRENCY|PAIR|PURPOSE|DOCUMENT_TYPE|LEDGER)", "required": true},
    {"name": "scope_value", "type": "string(60)", "required": true},
    {"name": "target_precision", "type": "int", "required": false,
     "description": "Decimal places; empty means the target currency minor units."},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN|UP)", "required": true},
    {"name": "residual_method", "type": "enum(ROUNDING_ACCOUNT|LARGEST_LINE|LAST_LINE|DOCUMENT_TOTAL)", "required": true},
    {"name": "residual_account_purpose", "type": "string(40)", "required": false},
    {"name": "cash_rounding_denomination", "type": "decimal(18,6)", "required": false},
    {"name": "cash_rounding_method", "type": "enum(NEAREST|UP|DOWN|NONE)", "required": true},
    {"name": "priority", "type": "int", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "invariants": [
    "residual_method = ROUNDING_ACCOUNT IMPLIES residual_account_purpose IS NOT NULL",
    "target_precision IS NULL OR target_precision BETWEEN 0 AND 6",
    "a more specific scope has lower priority than a general scope"
  ]
}
```

#### RevaluationPolicy

```json
{
  "name": "RevaluationPolicy",
  "kind": "aggregate_root",
  "description": "The approved rules under which a ledger's open monetary items are revalued.",
  "identity": ["policy_id"],
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "policy_name", "type": "string(80)", "required": true},
    {"name": "method", "type": "enum(CUMULATIVE|DIFFERENTIAL)", "required": true},
    {"name": "rate_type_code", "type": "ref(RateType)", "required": true},
    {"name": "revaluation_date_rule", "type": "enum(PERIOD_END|LAST_BUSINESS_DAY|SPECIFIC_DATE)", "required": true},
    {"name": "eligible_account_classes", "type": "array(enum(AR_TRADE|AP_TRADE|BANK_BALANCE|INTERCOMPANY|LOAN|ACCRUAL|OTHER_MONETARY))", "required": true, "min_items": 1},
    {"name": "excluded_account_codes", "type": "array(string(20))", "required": false},
    {"name": "gain_account_purpose", "type": "string(40)", "required": true},
    {"name": "loss_account_purpose", "type": "string(40)", "required": true},
    {"name": "reversal_policy", "type": "enum(CARRY_FORWARD|REVERSE_AND_RERUN|MANUAL_REVERSE)", "required": true},
    {"name": "threshold_amount", "type": "money", "required": true,
     "description": "Item adjustments below this amount are not posted; zero posts every adjustment."},
    {"name": "approval_required", "type": "bool", "required": true},
    {"name": "auto_post", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive)", "required": true}
  ],
  "invariants": [
    "threshold_amount.amount >= 0",
    "gain_account_purpose <> loss_account_purpose",
    "method = DIFFERENTIAL IMPLIES the policy records the last applied rate per item",
    "an Active policy exists at most once per ledger and rate type on a date"
  ]
}
```

#### RevaluationRun

```json
{
  "name": "RevaluationRun",
  "kind": "aggregate_root",
  "description": "One controlled revaluation of a population of open monetary items as of a date.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_id", "type": "ref(RevaluationPolicy)", "required": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "rate_date", "type": "date", "required": true},
    {"name": "method", "type": "enum(CUMULATIVE|DIFFERENTIAL)", "required": true},
    {"name": "rate_type_code", "type": "ref(RateType)", "required": true},
    {"name": "population_source", "type": "enum(FEED|MANUAL|MIXED)", "required": true},
    {"name": "status", "type": "enum(Draft|Previewed|Calculated|Approved|Posted|PartiallyPosted|Reversed|Failed)", "required": true},
    {"name": "item_count", "type": "int", "required": true},
    {"name": "posted_item_count", "type": "int", "required": true},
    {"name": "total_gain", "type": "money", "required": true},
    {"name": "total_loss", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "journal_ids", "type": "array(uuid)", "required": true},
    {"name": "calculated_by", "type": "uuid", "required": false},
    {"name": "calculated_at", "type": "datetime", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "reverses_run_id", "type": "ref(RevaluationRun)", "required": false},
    {"name": "reversed_by_run_id", "type": "ref(RevaluationRun)", "required": false},
    {"name": "error_code", "type": "ref(BusinessError)", "required": false}
  ],
  "invariants": [
    "total_gain.currency = total_loss.currency = net_amount.currency = ledger functional currency",
    "net_amount = total_gain − total_loss",
    "status = Posted IMPLIES journal_ids is not empty and approved_by IS NOT NULL when policy requires approval",
    "status = Reversed IMPLIES reversed_by_run_id IS NOT NULL",
    "a run cannot be posted more than once and its item amounts are immutable after posting"
  ],
  "lifecycle": "MCR-SM-005"
}
```

#### RevaluationItem

```json
{
  "name": "RevaluationItem",
  "kind": "entity",
  "description": "The calculation and posting evidence for one monetary item in a revaluation run.",
  "identity": ["item_id"],
  "fields": [
    {"name": "item_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_id", "type": "ref(RevaluationRun)", "required": true},
    {"name": "source_module", "type": "string(8)", "required": true},
    {"name": "source_item_id", "type": "uuid", "required": false},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_purpose", "type": "string(40)", "required": false},
    {"name": "partner_id", "type": "uuid", "required": false},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "direction", "type": "enum(ASSET|LIABILITY)", "required": true},
    {"name": "outstanding_foreign", "type": "decimal(20,6)", "required": true},
    {"name": "prior_carrying_functional", "type": "decimal(20,6)", "required": true},
    {"name": "prior_applied_rate", "type": "decimal(20,12)", "required": true},
    {"name": "closing_rate", "type": "decimal(20,12)", "required": true},
    {"name": "new_carrying_functional", "type": "decimal(20,6)", "required": true},
    {"name": "adjustment_amount", "type": "decimal(20,6)", "required": true},
    {"name": "gain_loss", "type": "enum(GAIN|LOSS|NONE)", "required": true},
    {"name": "dimensions", "type": "object", "required": false},
    {"name": "override_flag", "type": "bool", "required": true},
    {"name": "override_reason", "type": "string(300)", "required": false},
    {"name": "skip_reason", "type": "enum(NONE|BELOW_THRESHOLD|INELIGIBLE|NO_RATE|ZERO_BALANCE)", "required": true},
    {"name": "journal_id", "type": "uuid", "required": false},
    {"name": "journal_line_no", "type": "int", "required": false}
  ],
  "invariants": [
    "new_carrying_functional = ROUND(outstanding_foreign × closing_rate, ledger minor units)",
    "adjustment_amount = new_carrying_functional − prior_carrying_functional",
    "gain_loss = NONE IMPLIES skip_reason <> NONE OR adjustment_amount = 0",
    "skip_reason = BELOW_THRESHOLD IMPLIES adjustment_amount = 0",
    "prior_applied_rate > 0 and closing_rate > 0"
  ]
}
```

#### TranslationPolicy

```json
{
  "name": "TranslationPolicy",
  "kind": "aggregate_root",
  "description": "The approved rules for translating a source ledger into a reporting ledger and currency.",
  "identity": ["policy_id"],
  "fields": [
    {"name": "policy_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_name", "type": "string(80)", "required": true},
    {"name": "source_ledger_id", "type": "uuid", "required": true},
    {"name": "target_ledger_id", "type": "uuid", "required": true},
    {"name": "target_currency", "type": "string(3)", "required": true},
    {"name": "closing_rate_type", "type": "ref(RateType)", "required": true},
    {"name": "average_rate_type", "type": "ref(RateType)", "required": true},
    {"name": "historical_rate_type", "type": "ref(RateType)", "required": true},
    {"name": "average_method", "type": "enum(SIMPLE|WEIGHTED)", "required": true},
    {"name": "retained_earnings_treatment", "type": "enum(HISTORICAL|ROLLFORWARD)", "required": true},
    {"name": "cta_account_purpose", "type": "string(40)", "required": true},
    {"name": "comparative_policy", "type": "enum(RETAIN_ORIGINAL|RESTATE_ON_CORRECTION)", "required": true},
    {"name": "posting_mode", "type": "enum(FULL_RESTATEMENT)", "required": true},
    {"name": "approval_required", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Active|Inactive)", "required": true}
  ],
  "invariants": [
    "source_ledger_id <> target_ledger_id",
    "target_currency = functional currency of the target ledger",
    "closing, average, and historical rate types are distinct",
    "at most one Active policy per source ledger, target ledger, and period"
  ]
}
```

#### TranslationRun

```json
{
  "name": "TranslationRun",
  "kind": "aggregate_root",
  "description": "One translation of a source ledger's trial balance into a reporting ledger.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "policy_id", "type": "ref(TranslationPolicy)", "required": true},
    {"name": "source_ledger_id", "type": "uuid", "required": true},
    {"name": "target_ledger_id", "type": "uuid", "required": true},
    {"name": "target_currency", "type": "string(3)", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Calculated|Approved|Posted|Reversed|Failed)", "required": true},
    {"name": "source_balance_checksum", "type": "string(64)", "required": true},
    {"name": "line_count", "type": "int", "required": true},
    {"name": "total_debits", "type": "money", "required": true},
    {"name": "total_credits", "type": "money", "required": true},
    {"name": "cta_amount", "type": "money", "required": true},
    {"name": "cta_direction", "type": "enum(DEBIT|CREDIT)", "required": true},
    {"name": "prior_cta_amount", "type": "money", "required": true},
    {"name": "cta_movement", "type": "money", "required": true},
    {"name": "journal_ids", "type": "array(uuid)", "required": true},
    {"name": "calculated_by", "type": "uuid", "required": false},
    {"name": "calculated_at", "type": "datetime", "required": false},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false},
    {"name": "posted_at", "type": "datetime", "required": false},
    {"name": "reverses_run_id", "type": "ref(TranslationRun)", "required": false}
  ],
  "invariants": [
    "total_debits.amount = total_credits.amount after the CTA line",
    "cta_amount.currency = target_currency",
    "cta_movement = cta_amount − prior_cta_amount",
    "status = Posted IMPLIES journal_ids is not empty"
  ],
  "lifecycle": "MCR-SM-006"
}
```

#### TranslationLine

```json
{
  "name": "TranslationLine",
  "kind": "entity",
  "description": "One account's translated balance within a translation run.",
  "identity": ["line_id"],
  "fields": [
    {"name": "line_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "run_id", "type": "ref(TranslationRun)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_class", "type": "enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE)", "required": true},
    {"name": "rate_class", "type": "enum(CLOSING|AVERAGE|HISTORICAL)", "required": true},
    {"name": "source_balance", "type": "decimal(20,6)", "required": true,
     "description": "Signed balance in source functional currency; debit positive."},
    {"name": "rate_used", "type": "decimal(20,12)", "required": true},
    {"name": "rate_id", "type": "ref(ExchangeRate)", "required": false},
    {"name": "translated_amount", "type": "decimal(20,6)", "required": true},
    {"name": "prior_translated_amount", "type": "decimal(20,6)", "required": false},
    {"name": "journal_line_no", "type": "int", "required": false}
  ],
  "invariants": [
    "translated_amount = ROUND_HALF_UP(source_balance × rate_used, target currency minor units)",
    "rate_class = HISTORICAL IMPLIES rate_id identifies the historical rate used",
    "EQUITY accounts never use the AVERAGE rate class"
  ]
}
```

#### TranslationReserve

```json
{
  "name": "TranslationReserve",
  "kind": "aggregate_root",
  "description": "The cumulative translation adjustment balance of a reporting ledger.",
  "identity": ["reserve_id"],
  "fields": [
    {"name": "reserve_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "target_currency", "type": "string(3)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "opening_balance", "type": "money", "required": true},
    {"name": "movement", "type": "money", "required": true},
    {"name": "closing_balance", "type": "money", "required": true},
    {"name": "last_run_id", "type": "ref(TranslationRun)", "required": false}
  ],
  "invariants": [
    "closing_balance.amount = opening_balance.amount + movement.amount",
    "a positive closing balance is a credit (translation gain) in the reserve"
  ]
}
```

#### FxExposure

```json
{
  "name": "FxExposure",
  "kind": "aggregate_root",
  "description": "The net open monetary position of a legal entity in one currency at a date.",
  "identity": ["exposure_id"],
  "fields": [
    {"name": "exposure_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "source", "type": "enum(FEED|MANUAL|MIXED)", "required": true},
    {"name": "receivable_amount", "type": "decimal(20,6)", "required": true},
    {"name": "payable_amount", "type": "decimal(20,6)", "required": true},
    {"name": "bank_balance", "type": "decimal(20,6)", "required": true},
    {"name": "other_monetary_asset", "type": "decimal(20,6)", "required": true},
    {"name": "other_monetary_liability", "type": "decimal(20,6)", "required": true},
    {"name": "net_position", "type": "decimal(20,6)", "required": true,
     "description": "Positive is net long (assets exceed liabilities) in the foreign currency."},
    {"name": "functional_amount", "type": "money", "required": true},
    {"name": "rate_used", "type": "decimal(20,12)", "required": true},
    {"name": "stale", "type": "bool", "required": true},
    {"name": "hedge_reference", "type": "string(80)", "required": false,
     "description": "Informational only; no hedge accounting is performed by this module."},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Draft|Approved|Superseded)", "required": true}
  ],
  "invariants": [
    "net_position = receivable_amount + bank_balance + other_monetary_asset − payable_amount − other_monetary_liability",
    "functional_amount.amount = ROUND(net_position × rate_used, functional currency minor units)",
    "source = MANUAL IMPLIES approved_by IS NOT NULL before the exposure is reported as approved"
  ],
  "lifecycle": "MCR-SM-007"
}
```

#### FxGainLoss

```json
{
  "name": "FxGainLoss",
  "kind": "aggregate_root",
  "description": "A summarized foreign-exchange result record by ledger, period, currency, and origin.",
  "identity": ["record_id"],
  "fields": [
    {"name": "record_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "origin", "type": "enum(REALIZED|UNREALIZED|TRANSLATION)", "required": true},
    {"name": "source_module", "type": "string(8)", "required": false},
    {"name": "gain_amount", "type": "money", "required": true},
    {"name": "loss_amount", "type": "money", "required": true},
    {"name": "net_amount", "type": "money", "required": true},
    {"name": "reference_run_id", "type": "uuid", "required": false},
    {"name": "reference_journal_id", "type": "uuid", "required": false},
    {"name": "as_of_date", "type": "date", "required": true}
  ],
  "invariants": [
    "net_amount.amount = gain_amount.amount − loss_amount.amount",
    "origin = REALIZED IMPLIES source_module is not empty"
  ]
}
```

### 2.2 External Entity Views

These views define the minimum external data the module relies on. They are local definitions owned
by the named source; MCR reads and snapshots them but never writes them.

#### LegalEntityView

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master (external to this module)",
  "purpose": "Identify the reporting entity and its functional currency.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when a policy, run, or exposure record is created; the functional currency is snapshotted on the run.",
  "fallback": "If the entity cannot be read, a policy or run cannot be created; existing runs and published rates remain usable."
}
```

#### LedgerView

```json
{
  "name": "LedgerView",
  "owner": "General ledger (external to this module)",
  "purpose": "Identify the ledger whose balances are revalued or translated.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "ledger_type", "type": "enum(PRIMARY|SECONDARY|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "chart_of_accounts_id", "type": "uuid", "required": true},
    {"name": "status", "type": "enum(Active|Inactive)", "required": true}
  ],
  "freshness": "Read when a policy is maintained and when a run starts; the functional currency is snapshotted on the run.",
  "fallback": "If unavailable, revaluation and translation can still be calculated against a locally declared ledger definition in the run record, but posting is disabled."
}
```

#### AccountingPeriodView

```json
{
  "name": "AccountingPeriodView",
  "owner": "General ledger (external to this module)",
  "purpose": "Confirm that the target period accepts the revaluation or translation journal.",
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
  "freshness": "Read immediately before a journal is submitted.",
  "fallback": "If the period cannot be read, the run may be calculated but not posted; the journal is retained for later completion. A local stub treats all periods as Open."
}
```

#### ChartAccountView

```json
{
  "name": "ChartAccountView",
  "owner": "General ledger (external to this module)",
  "purpose": "Resolve account purposes to account codes and account classes.",
  "fields": [
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_name", "type": "string(120)", "required": true},
    {"name": "account_class", "type": "enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE)", "required": true},
    {"name": "account_purpose", "type": "string(40)", "required": false},
    {"name": "currency_restriction", "type": "string(3)", "required": false},
    {"name": "status", "type": "enum(Active|Blocked)", "required": true}
  ],
  "freshness": "Read when an account-purpose mapping is maintained and before a journal is submitted.",
  "fallback": "If unavailable, configured account codes are used from the last approved mapping snapshot; a missing mapping blocks posting."
}
```

#### OpenItemView

```json
{
  "name": "OpenItemView",
  "owner": "The transaction module that owns the open item (ACP, ACR, CSB, FAS, PYR, PDC, or GNL for intercompany and monetary accruals)",
  "purpose": "Supply the outstanding foreign-currency monetary items to be revalued.",
  "fields": [
    {"name": "open_item_id", "type": "uuid", "required": true},
    {"name": "owner_module", "type": "string(8)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "partner_id", "type": "uuid", "required": false},
    {"name": "document_type", "type": "string(30)", "required": true},
    {"name": "document_number", "type": "string(32)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "outstanding_amount", "type": "decimal(20,6)", "required": true},
    {"name": "direction", "type": "enum(ASSET|LIABILITY)", "required": true},
    {"name": "due_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Open|PartiallySettled|Disputed)", "required": true},
    {"name": "monetary_class", "type": "enum(MONETARY|NON_MONETARY)", "required": true},
    {"name": "gl_account_code", "type": "string(20)", "required": true},
    {"name": "control_account_purpose", "type": "string(40)", "required": false},
    {"name": "initial_rate", "type": "decimal(20,12)", "required": true},
    {"name": "initial_rate_date", "type": "date", "required": true},
    {"name": "last_revaluation_rate", "type": "decimal(20,12)", "required": false},
    {"name": "last_revaluation_date", "type": "date", "required": false},
    {"name": "functional_carrying_amount", "type": "decimal(20,6)", "required": false},
    {"name": "dimensions", "type": "object", "required": false}
  ],
  "freshness": "Snapshotted at the start of a revaluation run and retained as run evidence.",
  "fallback": "If no feed is available, items are entered manually in the run (population_source = MANUAL) or the run is limited to ledger balances from LedgerBalanceView."
}
```

#### LedgerBalanceView

```json
{
  "name": "LedgerBalanceView",
  "owner": "General ledger (external to this module)",
  "purpose": "Supply account balances for translation and for revaluation of ledger-level monetary accounts.",
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_class", "type": "enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE)", "required": true},
    {"name": "currency", "type": "string(3)", "required": true},
    {"name": "period_id", "type": "uuid", "required": true},
    {"name": "as_of_date", "type": "date", "required": true},
    {"name": "debit_balance", "type": "decimal(20,6)", "required": true},
    {"name": "credit_balance", "type": "decimal(20,6)", "required": true},
    {"name": "net_balance", "type": "decimal(20,6)", "required": true},
    {"name": "functional_amount", "type": "decimal(20,6)", "required": true}
  ],
  "freshness": "Read at the start of a translation run; the checksum of the extracted balances is stored on the run.",
  "fallback": "If no feed is available, a trial balance may be imported from a structured file for calculation only; translation posting remains disabled until the ledger feed is available."
}
```

#### RateSourceFeedView

```json
{
  "name": "RateSourceFeedView",
  "owner": "External rate provider (central bank, commercial bank, or market-data service)",
  "purpose": "Deliver published rates for import and validation.",
  "fields": [
    {"name": "source_reference", "type": "string(60)", "required": true},
    {"name": "base_currency", "type": "string(3)", "required": true},
    {"name": "rate_date", "type": "date", "required": true},
    {"name": "published_at", "type": "datetime", "required": true},
    {"name": "quotes", "type": "array(object)", "required": true,
     "description": "Each quote has from_currency, to_currency, and rate as a decimal string."}
  ],
  "freshness": "Expected once per publication day before the configured cut-off.",
  "fallback": "If no feed is received, rates are entered manually and approved; the missing publication is reported as an exception."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `Currency` → `CurrencyPair` | 1 : many | A currency participates in many declared pairs. |
| `CurrencyPair` → `ExchangeRate` | 1 : many | A pair has a dated history of rates by type. |
| `RateType` → `ExchangeRate` | 1 : many | Each rate is classified by exactly one type. |
| `RateSource` → `RateImportBatch` | 1 : many | A source delivers many import batches. |
| `RateImportBatch` → `RateImportLine` | 1 : many | Each batch contains its received lines. |
| `ExchangeRate` → `RateApproval` | 1 : many | Approval evidence per rate and step. |
| `RateLock` → `ExchangeRate` | 1 : many | A lock covers every rate in its scope and date range. |
| `ConversionRequest` → `ConversionResult` | 1 : 1 | Each request has at most one accepted result. |
| `RevaluationPolicy` → `RevaluationRun` | 1 : many | A policy drives repeated runs. |
| `RevaluationRun` → `RevaluationItem` | 1 : many | Each run has one item per monetary balance revalued. |
| `RevaluationRun` → `RevaluationRun` | 1 : 1 (optional) | A reversal run references the run it reverses. |
| `TranslationPolicy` → `TranslationRun` | 1 : many | A policy drives repeated translations. |
| `TranslationRun` → `TranslationLine` | 1 : many | Each run has one line per translated account. |
| `TranslationRun` → `TranslationReserve` | 1 : 1 | Each run moves the reserve exactly once. |
| `FxExposure` → `OpenItemView` / `LedgerBalanceView` | derived | Exposure is derived from supplied balances and manual entries. |
| `FxGainLoss` → `RevaluationRun` / `TranslationRun` / settlement events | derived | FX result records summarize run and settlement outcomes. |

An `ExchangeRate` is never shared across rate types: the same numeric value published as spot and as
average is two records with independent approval and history.

### 2.4 State Machines and Lifecycles

#### MCR-SM-001 — Configuration lifecycle (Currency, CurrencyPair, RateType, RateSource)

| State | Meaning |
|---|---|
| Draft | Created but not usable. |
| Active | Usable for new rates, conversions, and policies. |
| Inactive | No new use; existing history remains readable. |
| Retired | Terminal; history only. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Activate | Required fields complete; ISO validation passed for currencies | Active | Becomes selectable in pairs and rate types |
| Active | Deactivate | Effective date set; no rate lock or run depends on the value beyond that date | Inactive | New use blocked from the effective date; event published for currencies |
| Inactive | Reactivate | No conflicting definition on the date | Active | Selectable again |
| Inactive | Retire | No open item or published rate references the value | Retired | Read-only history |
| Retired | — | — | — | Terminal |

#### MCR-SM-002 — ExchangeRate lifecycle

| State | Meaning |
|---|---|
| Draft | Entered or imported, not visible to conversions. |
| Submitted | Awaiting approval where the rate type requires it. |
| Approved | Approved but not yet effective for consumers. |
| Published | Available to the rate-selection service from its effective date. |
| Superseded | Replaced by a corrected rate; retained as history. |
| Withdrawn | Removed before use; retained as history. |
| Rejected | Approval refused. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Submit | Rate > 0; direction stated; pair active; date not inside a lock | Submitted | Approval request raised |
| Draft | Submit (no approval required) | Rate type approval_required = false | Approved | Approval evidence records the policy exemption |
| Submitted | Approve | Approver authorized; actor is not the entrant | Approved | Approval evidence stored |
| Submitted | Reject | — | Rejected | Reason stored; terminal |
| Approved | Publish | effective_date >= publication date, or backdating within the configured window | Published | `evt.mcr.rate.published`; available to rate selection |
| Published | Supersede | A corrected rate is approved and published for the same pair, type, and date | Superseded | `evt.mcr.rate.superseded`; original retained |
| Published | Withdraw | Rate is not yet effective, is not used by a posted document, and is not locked | Withdrawn | `evt.mcr.rate.superseded` with withdrawal reason; terminal |
| Any non-terminal | Cancel draft | — | (deleted from view) | Retained in audit; no event |

A published rate may only change state through supersession or withdrawal. Its amount, direction,
type, and effective date are immutable.

#### MCR-SM-003 — RateImportBatch lifecycle

| State | Meaning |
|---|---|
| Received | Feed accepted into staging. |
| Validated | Every line has a validation outcome. |
| Accepted | All lines valid. |
| PartiallyAccepted | Some lines valid, some rejected. |
| Rejected | No line valid. |
| Published | Valid lines released as rates. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Received | Validate | Line count and checksum match | Validated | Each line marked Valid, Invalid, or Duplicate |
| Validated | Accept all | rejected_count = 0 | Accepted | Rates created in Draft or Submitted |
| Validated | Accept partial | accepted_count > 0 and rejected_count > 0 | PartiallyAccepted | Valid rates created; rejected lines reported |
| Validated | Reject batch | accepted_count = 0 or actor rejects | Rejected | Nothing published; exceptions reported |
| Accepted / PartiallyAccepted | Publish | Approval where configured | Published | Rates published; `evt.mcr.rate.published` per rate |

#### MCR-SM-004 — RateLock lifecycle

| State | Meaning |
|---|---|
| Active | Rates in scope and date range cannot be revised or withdrawn. |
| Released | Lock removed; rates become maintainable again. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| — | Lock | Approver authorized; scope and dates valid | Active | Revisions and withdrawals in scope are rejected with MCR-E-007 |
| Active | Release | Controller approval; reason recorded | Released | Revisions allowed again; audit evidence retained |

#### MCR-SM-005 — RevaluationRun lifecycle

| State | Meaning |
|---|---|
| Draft | Created, population not yet calculated. |
| Previewed | Calculation produced for review; no posting rights. |
| Calculated | Population frozen; amounts final. |
| Approved | Approved for posting. |
| Posted | All journals accepted by the ledger. |
| PartiallyPosted | Some journal accepted, some rejected. |
| Reversed | Reversal journal posted; run is terminal. |
| Failed | Posting rejected for every journal; retry allowed. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Preview | Policy active; rate available | Previewed | Item-level preview stored; no journal |
| Draft / Previewed | Calculate | Population complete; eligibility applied | Calculated | Items frozen; totals computed |
| Calculated | Recalculate | Not yet approved | Draft | Prior item set discarded |
| Calculated | Approve | Approver authorized; SoD satisfied; policy requires approval | Approved | Approval evidence |
| Calculated | Skip approval | Policy approval_required = false | Approved | Policy exemption recorded |
| Approved | Post | Period open; account mapping complete; ledger accepts | Posted | Journals emitted; `evt.mcr.revaluation.completed` |
| Approved | Post (partial) | At least one journal rejected | PartiallyPosted | Accepted journals recorded; rejected journals reported for retry |
| Approved | Post (all rejected) | Ledger rejected every journal | Failed | Error stored; retry permitted |
| Posted or PartiallyPosted | Reverse | Reversal period open or adjustment authority; reason given | Reversed | Reversal journals; `evt.mcr.revaluation.reversed`; terminal |

#### MCR-SM-006 — TranslationRun lifecycle

| State | Meaning |
|---|---|
| Draft | Created; trial balance not extracted. |
| Calculated | Translated lines and CTA computed. |
| Approved | Approved for posting. |
| Posted | Translation journal accepted. |
| Reversed | Translation journal reversed. |
| Failed | Posting rejected. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Calculate | Source ledger balances available; period closed or soft-closed | Calculated | Lines, CTA, and checksum stored |
| Calculated | Approve | Approver authorized; policy approval satisfied | Approved | Approval evidence |
| Calculated | Recalculate | Not yet approved | Draft | Prior calculation discarded |
| Approved | Post | Target period open; previous run reversed | Posted | Journal emitted; `evt.mcr.translation.completed`; reserve updated |
| Approved | Post (rejected) | Ledger rejects | Failed | Error stored; retry after correction |
| Posted | Reverse | Target period open or adjustment authority | Reversed | Reversal journal; `evt.mcr.translation.reversed` |

#### MCR-SM-007 — FxExposure lifecycle

| State | Meaning |
|---|---|
| Draft | Position calculated or entered, not approved. |
| Approved | Reviewed and approved for reporting. |
| Superseded | Replaced by a later position for the same entity, currency, and date. |

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| Draft | Approve | Manual source: approver authorized; feed source: reconciliation complete | Approved | Exposure available to reports |
| Approved | Newer position approved | Newer as_of_date for the same entity and currency | Superseded | Retained as history |
| Draft | Newer position approved | — | Superseded | Retained as history |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| MCR-INV-001 | Every published rate has exactly one direction, one type, and one effective date, and at most one published rate exists per pair, type, and date. | Continuously |
| MCR-INV-002 | A conversion result never exists without the rate record it used, the rounding applied, and the conversion path. | On request completion |
| MCR-INV-003 | Converted document totals equal the sum of converted lines plus the assigned residual. | On document conversion |
| MCR-INV-004 | A revaluation item's new carrying amount equals the rounded product of its outstanding foreign amount and the closing rate. | On calculation |
| MCR-INV-005 | The sum of revaluation item adjustments plus skipped amounts equals the run's total gain less total loss. | On calculation and posting |
| MCR-INV-006 | Every posted revaluation run has at least one journal, and every journal line references an existing account purpose. | On posting |
| MCR-INV-007 | Debits equal credits in the functional currency for every journal, to the minor unit. | On posting |
| MCR-INV-008 | A translated trial balance balances after the CTA line, and the CTA equals total translated debits less total translated credits before the CTA. | On calculation |
| MCR-INV-009 | The translation reserve closing balance equals its opening balance plus the current run's CTA movement. | On posting |
| MCR-INV-010 | A frozen rate cannot be revised, withdrawn, or superseded until the lock is released. | Continuously |
| MCR-INV-011 | No conversion uses a budget rate for a document, payment, revaluation, or translation purpose. | On rate selection |
| MCR-INV-012 | No published rate is deleted; supersession and withdrawal preserve the full history. | Continuously |
| MCR-INV-013 | A run posted against a later date blocks posting of an earlier-dated run for the same policy scope. | On posting |
| MCR-INV-014 | Realized and unrealized differences recognized over the life of an item never exceed the economic difference between initial recognition and final settlement. | On settlement reporting |
| MCR-INV-015 | An exposure record's functional amount is derived from its net position and the rate in force on its as-of date, never from a mix of dates. | On calculation |

## 3. Functional Requirements

Requirements are grouped by capability. Priorities use MoSCoW. Every requirement is acceptable
using this specification plus the interface stubs defined in §7.7 and the scenarios in §7.8. Where a
requirement depends on an optional peer, the standalone behavior is stated and cross-referenced to
§7.7.

### 3.1 Currency Master

#### MCR-FR-001 — Maintain the currency master

- **Priority:** Must
- **Actors:** Currency Administrator
- **Statement:** The module shall record a currency with its ISO 4217 alphabetic and numeric codes,
  name, minor units, rounding mode, display symbol, cash-rounding attributes, currency kind,
  effective dates, and status, and shall make it selectable only when it is Active and effective on
  the business date.
- **Preconditions:** The actor holds the currency maintenance capability.
- **Trigger:** A currency is required for a rate, ledger, document, or report.
- **Inputs:** Currency code, numeric code, name, minor units, rounding mode, optional symbol, cash
  attributes, currency kind, effective dates.
- **Outcome:** A `Currency` record exists in status `Draft`; it becomes usable when activated.
- **Rules:** MCR-BR-001, MCR-BR-002
- **Acceptance criteria:**
  1. Given the ISO code `KWD` with numeric code `414`, minor units `3`, and rounding `HALF_UP`, when
     the currency is created and activated, then it is selectable with a three-decimal amount scale.
  2. Given a code that ISO 4217 has not assigned and that is not configured as a legacy currency,
     when creation is attempted, then the module rejects it with MCR-E-001 and stores nothing.
  3. Given an existing currency `USD`, when a second record for `USD` is created, then the module
     rejects it with MCR-E-002.

#### MCR-FR-002 — Activate and deactivate a currency with effective dates

- **Priority:** Must
- **Actors:** Currency Administrator, Financial Controller
- **Statement:** The module shall activate or deactivate a currency from an effective date, shall
  block new documents, rates, and policies in that currency from the effective date, and shall keep
  existing foreign-currency items convertible for settlement and revaluation until they are closed.
- **Preconditions:** The currency exists; the effective date is not earlier than the last posted use.
- **Trigger:** A currency is introduced, suspended, or retired.
- **Inputs:** Currency, target status, effective date, reason.
- **Outcome:** The currency status and effective dates change; the change is audited and published as
  `evt.mcr.currency.status_changed`.
- **Rules:** MCR-BR-003
- **Acceptance criteria:**
  1. Given an active currency `TRY` deactivated from `2027-01-01`, when a document dated
     `2027-01-02` requests a TRY conversion, then the module rejects it with MCR-E-003.
  2. Given an open TRY payable posted on `2026-11-30`, when it is revalued on `2026-12-31` after
     deactivation, then the module still revalues it with the last published TRY rate and reports the
     rate as stale for review.
  3. Given a deactivation date earlier than the last posted document in that currency, when the
     change is submitted, then the module rejects it with MCR-E-003.

#### MCR-FR-003 — Enforce ISO 4217 minor units and currency rounding mode

- **Priority:** Must
- **Actors:** Currency Administrator, Accountant
- **Statement:** The module shall apply the currency's minor units and rounding mode to every
  monetary result, shall retain at least six decimal places internally before the final rounding
  point, and shall prevent a change to minor units or currency kind once the currency has been used
  in a published rate, posted document, or completed run.
- **Preconditions:** The currency is active.
- **Trigger:** Any conversion, revaluation, translation, or rounding operation.
- **Inputs:** Amount, source and target currency, rounding rule.
- **Outcome:** The target amount carries the target currency scale and the applied rounding mode is
  recorded on the result.
- **Rules:** MCR-BR-004, MCR-CALC-001
- **Acceptance criteria:**
  1. Given a JPY amount of `1,234.567` and JPY minor units of `0`, when the amount is finalized,
     then the result is `1,235` and the rounding mode is recorded.
  2. Given `1,234.567 KWD` converted to USD at `3.2600` USD per KWD, when the conversion completes,
     then the result is `4,024.69 USD` (4,024.68842 rounded to two decimals).
  3. Given a currency already used in a published rate, when its minor units are changed from `3` to
     `2`, then the module rejects the change with MCR-E-023.

#### MCR-FR-004 — Apply cash rounding and cash denominations

- **Priority:** Should
- **Actors:** Accountant, Cashier
- **Statement:** The module shall round a cash-settled amount to the currency's smallest cash
  denomination using the configured cash-rounding method, and shall record the difference between the
  unrounded and rounded amount as a rounding difference against the configured residual account.
- **Preconditions:** The currency has a smallest cash denomination and a cash-rounding method other
  than `NONE`.
- **Trigger:** A payment or receipt is settled in cash.
- **Inputs:** Cash amount, currency, cash-rounding method.
- **Outcome:** A rounded cash amount and a rounding difference are returned; bank and electronic
  settlements are unaffected.
- **Rules:** MCR-CALC-014
- **Acceptance criteria:**
  1. Given `47.83 CHF` with a smallest denomination of `0.05` and method `NEAREST`, when the cash
     amount is rounded, then the result is `47.85` and the difference is `+0.02`.
  2. Given `47.82 CHF` under the same rule, when the cash amount is rounded, then the result is
     `47.80` and the difference is `-0.02`.
  3. Given a bank transfer of `47.83 CHF`, when it is settled, then no cash rounding is applied and
     the settled amount remains `47.83`.

#### MCR-FR-005 — Convert legacy currencies at irrevocable fixed rates

- **Priority:** Could
- **Actors:** Currency Administrator, Accountant
- **Statement:** The module shall convert a currency defined as `LEGACY_FIXED` at its irrevocable
  fixed rate through its declared base currency, shall not require approval or staleness checks for
  that fixed rate, and shall prevent any change to the fixed rate after activation.
- **Preconditions:** The legacy currency is active and its base currency is active.
- **Trigger:** A conversion involving a legacy currency.
- **Inputs:** Legacy currency, base currency, amount.
- **Outcome:** A converted amount using the fixed rate, with the conversion path recorded as a
  fixed-rate leg.
- **Rules:** MCR-BR-005, MCR-CALC-002
- **Acceptance criteria:**
  1. Given `100.00 EUR` and the fixed rate `1 EUR = 1.95583 DEM`, when converted to DEM, then the
     result is `195.58 DEM` (195.583 rounded to two decimals).
  2. Given a legacy currency DEM, when a new spot rate for DEM is entered, then the module rejects it
     with MCR-E-009 because the currency is fixed-rate.
  3. Given `100.00 DEM` converted to USD through EUR at `1.0801 USD` per EUR, when converted, then
     the result is `55.22 USD` (100 ÷ 1.95583 = 51.1292 EUR; × 1.0801 = 55.2246; rounded to
     two decimals).

### 3.2 Rate Types and Rate Policy

The module recognises seven canonical rate families. Additional rate types may be configured but must
declare one of these families.

| Family | Business purpose | Typical purposes | Approval | Typical maximum age |
|---|---|---|---|---|
| `SPOT` | Daily market or central-bank rate for actual transactions and revaluation. | Document, tax, payment, settlement, revaluation, closing translation | Required | 3 calendar days |
| `BUYING` | Rate at which the organization's bank buys the foreign currency; used to value sales of foreign currency. | Payment, settlement, conversion inquiry | Required | 3 calendar days |
| `SELLING` | Rate at which the organization's bank sells the foreign currency; used to value purchases of foreign currency. | Payment, settlement, conversion inquiry | Required | 3 calendar days |
| `AVERAGE` | Period average used to translate income and expenses and to plan. | Translation average, budget, forecast | Required | 35 calendar days |
| `HISTORICAL` | Rate effective at the date of an equity contribution or a non-monetary transaction. | Equity translation, historical-cost items | Not required | Unlimited (dated) |
| `BUDGET` | Planning rate, not a market observation. | Budget, forecast, statistical | Not required | 400 calendar days |
| `CONTRACT` | Rate fixed by contract with a counterparty or bank. | Document, payment, settlement | Required | Contract validity |

#### MCR-FR-006 — Define rate types and their purpose

- **Priority:** Must
- **Actors:** Currency Administrator, Financial Controller
- **Statement:** The module shall record a rate type with its family, purpose description, allowed
  purposes, quotation basis, approval requirement, maximum age, revaluation permission, and
  translation role, and shall reject a definition whose family contradicts its allowed purposes.
- **Preconditions:** The actor holds the rate policy capability.
- **Trigger:** A new business purpose requires a distinct rate classification.
- **Inputs:** Rate type code, name, family, purposes, quotation basis, approval flag, maximum age,
  revaluation flag, translation role, effective dates.
- **Outcome:** A `RateType` record exists and can be assigned to rates and purposes.
- **Rules:** MCR-BR-006, MCR-BR-007
- **Acceptance criteria:**
  1. Given a type `SPOT_DAILY` with family `SPOT`, purposes including `DOCUMENT`, `REVALUATION`, and
     `TRANSLATION_CLOSING`, maximum age `3`, and revaluation allowed, when created and activated,
     then rates of that type are selectable for those purposes.
  2. Given a type with family `BUDGET` and allowed purpose `DOCUMENT`, when saved, then the module
     rejects it with MCR-E-009.
  3. Given a type with family `HISTORICAL`, when it is configured as revaluation-allowed, then the
     module rejects it with MCR-E-009.

#### MCR-FR-007 — Assign rate types to business purposes

- **Priority:** Must
- **Actors:** Financial Controller
- **Statement:** The module shall maintain, per ledger and legal entity, the rate type that applies to
  each business purpose, shall default actual transaction purposes to spot, translation purposes to
  their declared closing, average, or historical type, and planning purposes to budget, and shall
  apply a contract rate in preference to spot when an approved contract rate exists for the
  counterparty and pair.
- **Preconditions:** The referenced rate types are active.
- **Trigger:** A conversion request states a purpose; a policy is created; the mapping is changed.
- **Inputs:** Ledger, legal entity, purpose, rate type, effective dates, contract override flag.
- **Outcome:** A deterministic purpose-to-type mapping used by rate selection.
- **Rules:** MCR-BR-008, MCR-ALG-001
- **Acceptance criteria:**
  1. Given a `DOCUMENT` purpose for ledger `L1`, when no contract rate exists, then the module
     selects the mapped spot type.
  2. Given an approved contract rate for supplier `S-100` and pair EUR/USD effective on the document
     date, when a `DOCUMENT` conversion is requested for that supplier, then the contract rate is
     used and the result records `CONTRACT` as the type.
  3. Given a `DOCUMENT` purpose mapped to a budget rate, when a conversion is requested, then the
     module rejects it with MCR-E-009.

#### MCR-FR-008 — Set rate validity and staleness limits

- **Priority:** Must
- **Actors:** Currency Administrator, Financial Controller
- **Statement:** The module shall treat a rate as valid from its effective date until it is superseded
  or its type's maximum age is exceeded, shall fall back to the most recent prior business-day rate
  within that age limit, and shall mark the result stale when the fallback exceeds the limit.
- **Preconditions:** The rate type defines a maximum age.
- **Trigger:** Rate selection for any conversion.
- **Inputs:** Pair, rate type, requested date, maximum age, business-day calendar.
- **Outcome:** A selected rate with its effective date and a stale flag.
- **Rules:** MCR-BR-009, MCR-CALC-005
- **Acceptance criteria:**
  1. Given the last EUR/USD spot rate dated `2026-12-04` (Friday), a maximum age of `3` days, and a
     conversion date of `2026-12-06` (Sunday), when the rate is selected, then the 2026-12-04 rate is
     used and the result is not stale.
  2. Given the same rate and a conversion date of `2026-12-10`, when the rate is selected, then the
     module reports the rate as stale with MCR-E-005 unless an approved stale override is supplied.
  3. Given a maximum age of `0`, when no rate exists for the exact conversion date, then the module
     rejects the conversion with MCR-E-005 and does not use an earlier rate.

#### MCR-FR-009 — Declare the quotation convention of a currency pair

- **Priority:** Must
- **Actors:** Currency Administrator
- **Statement:** The module shall record for each currency pair whether the quotation is direct or
  indirect relative to the ledger's functional currency, shall derive and mark inverse rates rather
  than accept them as independently negotiated, and shall reject a pair whose convention conflicts
  with the declared base currency of its rate source.
- **Preconditions:** Both currencies are active.
- **Trigger:** A pair is created or a source is assigned to it.
- **Inputs:** From currency, to currency, quotation convention, source base currency, triangulation
  permission.
- **Outcome:** A `CurrencyPair` record that governs conversion direction.
- **Rules:** MCR-BR-010, MCR-CALC-003
- **Acceptance criteria:**
  1. Given a source that publishes rates with EUR as its base and a pair USD/EUR declared
     `INDIRECT`, when `1,000.00 EUR` is converted to USD at `1.0801`, then the result is
     `1,080.10 USD` and the path records one inverse leg.
  2. Given the same source and a pair declared `DIRECT` without an explicit source inversion, when a
     rate is imported, then the module rejects the import line with MCR-E-015 because the declared
     convention conflicts with the source.
  3. Given a pair with no declared convention, when a conversion is requested, then the module
     rejects it with MCR-E-015 and does not guess.

### 3.3 Rate Maintenance, Approval, and Publication

#### MCR-FR-010 — Enter a rate manually

- **Priority:** Must
- **Actors:** Treasury Analyst, Currency Administrator
- **Statement:** The module shall record a manually entered rate as a draft with its pair, type,
  effective date, value, direction, source, entrant, and change reason, shall allow publication only
  after the required approval, and shall restrict backdating to the configured business-day window.
- **Preconditions:** The pair and rate type are active; the date is not inside an active rate lock.
- **Trigger:** No source rate is available, or a source cannot be used for the pair.
- **Inputs:** Pair, rate type, effective date, rate, reason, backdating justification.
- **Outcome:** An `ExchangeRate` in `Draft` or `Submitted`.
- **Rules:** MCR-BR-011, MCR-BR-012
- **Acceptance criteria:**
  1. Given a manual EUR/USD spot rate of `1.0800` effective `2026-12-07`, when saved, then it is in
     `Draft`, conversion requests do not see it, and an approval request is raised.
  2. Given a manual rate dated ten business days before the current date and a configured backdating
     window of five business days, when saved, then the module rejects it with MCR-E-021 unless a
     controller authority is recorded.
  3. Given a manual rate where `from_currency` equals `to_currency`, when saved, then the module
     rejects it with MCR-E-010.

#### MCR-FR-011 — Import rates from a rate source and validate the batch

- **Priority:** Must
- **Actors:** Rate Source Administrator, Treasury Analyst
- **Statement:** The module shall receive a rate source feed as a batch, validate every line for
  parseability, currency validity, date validity, duplicate rate, and deviation from the previous
  published rate, record accepted and rejected counts, and publish only accepted lines.
- **Preconditions:** The source is active and its contract is recorded.
- **Trigger:** A scheduled or manual feed receipt.
- **Inputs:** Source, rate date, lines with from/to currency, rate, and effective date; batch checksum.
- **Outcome:** A `RateImportBatch` with `RateImportLine` records and a validation status.
- **Rules:** MCR-BR-013, MCR-ALG-003
- **Acceptance criteria:**
  1. Given a batch of twelve lines in which eleven are valid and one cannot be parsed, when validated,
     then the batch is `PartiallyAccepted`, eleven rates are created as drafts, and the rejected line
     carries MCR-E-011.
  2. Given a batch whose rate for EUR/USD deviates by `12%` from the previous published rate and a
     configured outlier tolerance of `10%`, when validated, then that line is rejected with MCR-E-013
     and the remaining lines continue.
  3. Given a batch whose checksum does not match its line count and content, when received, then the
     whole batch is rejected with MCR-E-012 and no rate is created.

#### MCR-FR-012 — Approve and publish rates under segregation of duties

- **Priority:** Must
- **Actors:** Financial Controller, Currency Administrator
- **Statement:** The module shall require approval by an actor other than the rate entrant or importer
  when the rate type requires approval, shall publish an approved rate from its effective date, and
  shall publish `evt.mcr.rate.published` to consumers.
- **Preconditions:** The rate is `Submitted`; the approval policy is satisfied.
- **Trigger:** Approval decision.
- **Inputs:** Rate or batch, approver, decision, comment.
- **Outcome:** The rate becomes `Published` and is visible to rate selection on its effective date;
  approval evidence is stored.
- **Rules:** MCR-BR-014, MCR-BR-015
- **Acceptance criteria:**
  1. Given a submitted spot rate entered by actor A, when actor A attempts to approve it, then the
     module rejects the approval with MCR-E-022.
  2. Given the same rate approved by actor B, when published on `2026-12-07` with effective date
     `2026-12-07`, then a conversion dated `2026-12-07` uses it and a conversion dated `2026-12-06`
     does not.
  3. Given a rate type with approval not required, when a rate is published by its entrant, then the
     module records the policy exemption and publishes the rate.

#### MCR-FR-013 — Revise or withdraw a published rate by supersession

- **Priority:** Must
- **Actors:** Financial Controller, Currency Administrator
- **Statement:** The module shall never edit a published rate, shall revise it by publishing a
  corrected rate that supersedes it, shall withdraw it only when it is not yet effective, is not used
  by a posted document, and is not locked, and shall publish the supersession or withdrawal to
  consumers with a reason.
- **Preconditions:** A correction is required and approved.
- **Trigger:** A rate error is identified.
- **Inputs:** Original rate, corrected value or withdrawal decision, reason, approval.
- **Outcome:** The original rate becomes `Superseded` or `Withdrawn`; the corrected rate is
  `Published`; `evt.mcr.rate.superseded` is published.
- **Rules:** MCR-BR-016
- **Acceptance criteria:**
  1. Given a published rate of `1.0800`, when a corrected rate of `1.0805` is approved for the same
     pair, type, and date, then the original is `Superseded`, the correction is `Published`, and both
     remain readable.
  2. Given a published rate used by a posted invoice, when withdrawal is attempted, then the module
     rejects it with MCR-E-023.
  3. Given a published rate not yet effective and not used, when withdrawal is approved, then the
     rate is `Withdrawn` and a later conversion for that date reports MCR-E-004.

#### MCR-FR-014 — Lock rates for a date range or accounting period

- **Priority:** Must
- **Actors:** Financial Controller
- **Statement:** The module shall lock rates by ledger for a scope and date range, shall reject any
  revision, withdrawal, or new publication that would change a locked rate, and shall require
  controller authority and a reason to release a lock.
- **Preconditions:** The lock dates and scope are valid; approval is recorded.
- **Trigger:** Period close, statutory freeze, or an audit hold.
- **Inputs:** Ledger, scope type, scope value, from date, to date, reason.
- **Outcome:** An active `RateLock`; affected rates are frozen; the lock is audited.
- **Rules:** MCR-BR-017
- **Acceptance criteria:**
  1. Given an active lock for EUR/USD from `2026-12-01` to `2026-12-31`, when a correction for
     `2026-12-15` is submitted, then the module rejects it with MCR-E-007.
  2. Given the same lock, when a controller releases it with a reason, then the correction can be
     published and the release is audited.
  3. Given an active lock, when a revaluation run for a locked date calculates, then it uses the
     locked rate and records the lock identifier on the run.

### 3.4 Quotation and Conversion

#### MCR-FR-015 — Convert directly with an explicit rate direction

- **Priority:** Must
- **Actors:** Treasury Analyst, Accountant
- **Statement:** The module shall convert an amount from one currency to another using a rate quoted
  as one unit of the source currency equals `rate` units of the target currency, shall round once at
  the target currency's minor units, and shall record the rate, its identifier, its effective date,
  the direction, and the rounding applied.
- **Preconditions:** An eligible rate exists for the pair, type, and date.
- **Trigger:** A conversion request with purpose `DOCUMENT`, `TAX`, `PAYMENT`, `SETTLEMENT`,
  `BUDGET`, `FORECAST`, `STATISTICAL`, `REVALUATION`, `TRANSLATION`, `EXPOSURE`, or `INQUIRY`.
- **Inputs:** Amount and currency, target currency, requested date, purpose, optional rate type.
- **Outcome:** A `ConversionResult` with the converted amount and full evidence.
- **Rules:** MCR-BR-018, MCR-CALC-002
- **Acceptance criteria:**
  1. Given `2,450.00 EUR` and the rate `1 EUR = 1.0869565 USD`, when converted, then the result is
     `2,663.04 USD` (2,663.043425 rounded half-up to two decimals).
  2. Given `0.00 EUR`, when converted at the same rate, then the result is `0.00 USD` and the rate is
     still recorded for audit.
  3. Given an amount already in the target currency, when conversion is requested, then the module
     returns the amount unchanged with rate `1` and marks the result `SAME_CURRENCY` without
     consulting a rate table.

#### MCR-FR-016 — Convert by inverse rate with a recorded inversion

- **Priority:** Must
- **Actors:** Treasury Analyst, Accountant
- **Statement:** The module shall derive an inverse rate as `1 ÷ rate`, round it to twelve decimal
  places before use, record that the conversion used an inverse leg, and never invert an already
  inverted rate to obtain a direct rate.
- **Preconditions:** The directly quoted pair exists and is published.
- **Trigger:** A conversion requests the direction opposite to the published quotation.
- **Inputs:** Amount, published rate, direction required.
- **Outcome:** A `ConversionResult` whose path contains one inverse leg and whose rate is the rounded
  inverse.
- **Rules:** MCR-CALC-003
- **Acceptance criteria:**
  1. Given the published rate `1 EUR = 1.0850 USD`, when the inverse is derived, then the inverse is
     `0.921658986175` and the result records one inverse leg.
  2. Given `1,000.00 USD` converted to EUR at that inverse, when converted, then the result is
     `921.66 EUR` (921.658986175 rounded to two decimals).
  3. Given a request to invert the already inverted rate back to EUR/USD, when the request is
     processed, then the module uses the published EUR/USD rate rather than `1 ÷ 0.921658986175` and
     records the direct leg.

#### MCR-FR-017 — Convert by triangulation through the functional currency

- **Priority:** Must
- **Actors:** Treasury Analyst, Accountant
- **Statement:** The module shall convert through the ledger's functional currency when no direct or
  inverse rate exists, shall round only at the final step unless the configured statutory rule
  requires intermediate rounding, and shall record every leg, the cross rate, and any intermediate
  rounding difference.
- **Preconditions:** Both legs to the functional currency exist and are permitted for triangulation.
- **Trigger:** A conversion request for a pair without a usable direct or inverse rate.
- **Inputs:** Amount, source currency, target currency, functional currency, two rates.
- **Outcome:** A `ConversionResult` with two legs and a triangulation record.
- **Rules:** MCR-BR-019, MCR-CALC-004
- **Acceptance criteria:**
  1. Given `10,000.00 GBP`, a functional currency of USD, `1 GBP = 1.2700 USD`, and
     `1 USD = 151.25 JPY`, when converted to JPY, then the result is `1,920,875 JPY`
     (10,000 × 1.2700 = 12,700.00 USD; × 151.25 = 1,920,875.00; JPY minor units 0).
  2. Given `10.01 KWD`, `1 KWD = 3.2600 USD`, and `1 USD = 151.25 JPY`, when converted with final-step
     rounding only, then the result is `4,936 JPY` (32.6326 USD × 151.25 = 4,935.68075).
  3. Given the same conversion under a statutory rule requiring intermediate rounding to USD cents,
     when converted, then the intermediate is `32.63 USD`, the result is `4,935 JPY`, and the `1 JPY`
     difference is recorded as an intermediate rounding difference against `ROUNDING`.

#### MCR-FR-018 — Verify round-trip consistency within tolerance

- **Priority:** Must
- **Actors:** Currency Administrator, Auditor
- **Statement:** The module shall verify that a rate derived from two or more other rates returns to
  its source rate within the configured tolerance in basis points, shall reject a derived rate that
  exceeds the tolerance, and shall report the deviation.
- **Preconditions:** A derived or cross rate is being published or used.
- **Trigger:** Triangulation, cross-rate derivation, or manual cross-rate entry.
- **Inputs:** Derived rate, source rates, tolerance in basis points.
- **Outcome:** A consistency verdict and the deviation in basis points.
- **Rules:** MCR-CALC-005
- **Acceptance criteria:**
  1. Given EUR/USD `1.0800` and EUR/GBP `0.8300`, when the cross GBP/USD is derived as
     `1.0800 ÷ 0.8300 = 1.301204819277`, then the round trip `1.301204819277 × 0.8300 = 1.080000`
     passes a `10` basis-point tolerance.
  2. Given a manually entered GBP/USD cross of `1.2900` against the same source rates, when verified,
     then the round trip returns `1.070700`, a deviation of `86.1` basis points, and the rate is
     rejected with MCR-E-013.
  3. Given a tolerance of `0` basis points, when any deviation exists, then the derived rate is
     rejected.

#### MCR-FR-019 — Select the conversion date by business purpose

- **Priority:** Must
- **Actors:** Treasury Analyst, Accountant
- **Statement:** The module shall select the conversion date from the business purpose — document
  date for document amounts, posting date for ledger amounts, settlement date for payments, period-end
  date for revaluation, and the reporting period end for translation — and shall accept an explicit
  rate date override only with recorded authority.
- **Preconditions:** The business purpose is stated on the request.
- **Trigger:** Any conversion request.
- **Inputs:** Purpose, document date, posting date, settlement date, period end, optional rate date.
- **Outcome:** The selected rate date is recorded on the result with the reason.
- **Rules:** MCR-BR-020
- **Acceptance criteria:**
  1. Given an invoice dated `2026-12-04` and posted on `2026-12-07`, when the invoice total is
     converted, then the `2026-12-04` rate is used and recorded.
  2. Given a payment dated `2026-12-07`, when the settlement is converted, then the `2026-12-07` rate
     is used even if the invoice used a different date.
  3. Given an explicit rate date of `2026-11-30` for a document dated `2026-12-04`, when no override
     authority is recorded, then the module rejects the request with MCR-E-021.

#### MCR-FR-020 — Select a rate by type, date, and fallback hierarchy

- **Priority:** Must
- **Actors:** Treasury Analyst
- **Statement:** The module shall apply a deterministic selection hierarchy — approved contract rate,
  exact pair and type on the date, most recent prior business-day rate within the maximum age, inverse
  of the published pair, triangulation through the functional currency, alternate source by priority,
  approved stale override — shall stop at the first eligible rate, and shall record every rejected
  step in the result.
- **Preconditions:** At least one rate source or manual rate exists for the pair.
- **Trigger:** A conversion request without an explicitly named rate identifier.
- **Inputs:** Pair, purpose, date, contract reference, source priority, maximum age.
- **Outcome:** One selected rate with a complete selection trace.
- **Rules:** MCR-BR-021, MCR-ALG-001
- **Acceptance criteria:**
  1. Given no rate on `2026-12-06` but a published rate on `2026-12-04` within the age limit, when
     selected, then the `2026-12-04` rate is used and the trace records the date fallback.
  2. Given no EUR/KWD pair but published EUR/USD and USD/KWD rates, when selected, then triangulation
     is used and the trace records both legs.
  3. Given no eligible rate at any step, when selected, then the module rejects with MCR-E-004 and the
     trace lists every step and why it failed.

### 3.5 Missing and Stale Rates

#### MCR-FR-021 — Reject a conversion when no eligible rate exists

- **Priority:** Must
- **Actors:** Treasury Analyst, Accountant
- **Statement:** The module shall refuse to convert when no eligible rate exists, shall report the
  pair, rate type, requested date, purpose, and attempted fallbacks, and shall not return a zero,
  estimated, or last-known amount.
- **Preconditions:** The selection hierarchy completed without a usable rate.
- **Trigger:** Conversion request with no eligible rate.
- **Inputs:** Request context and selection trace.
- **Outcome:** The request is rejected with MCR-E-004; no result amount is produced.
- **Rules:** MCR-BR-022
- **Acceptance criteria:**
  1. Given no TRY rate for `2026-12-07` and no prior rate within the age limit, when a TRY document
     conversion is requested, then it is rejected with MCR-E-004 naming TRY, spot, `2026-12-07`, and
     `DOCUMENT`.
  2. Given a rejected conversion, when the caller retries after the missing rate is published, then
     the conversion succeeds without any change to the original request.
  3. Given a stale rate without an approved override, when the conversion is requested, then it is
     rejected with MCR-E-005 and the stale rate is not used.

#### MCR-FR-022 — Apply an approved stale-rate override

- **Priority:** Should
- **Actors:** Financial Controller, Treasury Analyst
- **Statement:** The module shall allow a stale rate to be used only when an authorized actor records
  a reason and an expiry for the override, shall mark the result as a stale override, and shall not
  permit an override for revaluation or translation purposes.
- **Preconditions:** A stale rate exists; the actor holds override authority.
- **Trigger:** An operational conversion must proceed while a rate is stale.
- **Inputs:** Request, stale rate, authority, reason, expiry date.
- **Outcome:** A conversion result marked `stale_override = true`; the override is reported.
- **Rules:** MCR-BR-023
- **Acceptance criteria:**
  1. Given a EUR/USD rate six days old, a maximum age of three days, and a controller-approved
     override expiring `2026-12-12`, when a payment conversion is requested, then it succeeds,
     records `stale_override = true`, and appears in the stale-override report.
  2. Given the same stale rate without an override, when the payment conversion is requested, then it
     is rejected with MCR-E-005.
  3. Given a revaluation request with `allow_stale_override = true`, when processed, then the module
     rejects it with MCR-E-005 because revaluation does not accept stale overrides.

#### MCR-FR-023 — Use provisional rates for budgeting and forecasting only

- **Priority:** Should
- **Actors:** Treasury Analyst, Business Unit Finance
- **Statement:** The module shall restrict budget rate types to budget, forecast, and statistical
  purposes, shall mark their conversion results as provisional, and shall prevent their use in any
  document, payment, revaluation, or translation conversion.
- **Preconditions:** A budget rate type exists with an approved planning version.
- **Trigger:** A planning conversion is requested.
- **Inputs:** Budget amount, planning version, budget rate type.
- **Outcome:** A provisional conversion result that carries the planning version and cannot be posted.
- **Rules:** MCR-BR-024
- **Acceptance criteria:**
  1. Given a budget of `1,000,000 EUR`, a budget rate of `1.1000 USD` per EUR, and planning version
     `FY2027-V1`, when converted, then the result is `1,100,000.00 USD` and is marked provisional.
  2. Given a document conversion requesting the budget rate type, when processed, then it is rejected
     with MCR-E-009.
  3. Given a revaluation policy that names a budget rate type, when activated, then the policy is
     rejected with MCR-E-009.

### 3.6 Conversion Services

#### MCR-FR-024 — Convert document totals with a single rounding

- **Priority:** Must
- **Actors:** Accountant, Accounts Payable Specialist, Accounts Receivable Specialist
- **Statement:** The module shall convert a document total once at the document's conversion date and
  rate, shall treat that converted total as authoritative for the document, and shall retain the rate
  identifier, rate value, rate date, and rounding as a snapshot that later rate changes cannot alter.
- **Preconditions:** The document states its currency, total, and conversion date.
- **Trigger:** A document is created, validated, or posted.
- **Inputs:** Document total, document currency, target currency, document date, purpose.
- **Outcome:** A converted document total with an immutable rate snapshot.
- **Rules:** MCR-BR-025, MCR-CALC-006
- **Acceptance criteria:**
  1. Given a document total of `1,000.00 EUR` at `1.0850 USD` per EUR, when converted, then the
     result is `1,085.00 USD` and the rate snapshot records `1.0850` and the rate identifier.
  2. Given a posted document converted at `1.0850`, when the rate is later superseded by `1.0870`,
     then the document's converted total and snapshot remain unchanged.
  3. Given a document whose currency equals the ledger currency, when converted, then the total is
     unchanged, no rate is required, and the snapshot records `SAME_CURRENCY`.

#### MCR-FR-025 — Convert document lines and assign the rounding residual

- **Priority:** Must
- **Actors:** Accountant
- **Statement:** The module shall convert each document line at the document rate, shall compute the
  residual between the converted document total and the sum of converted lines, and shall assign the
  residual to the line or account named by the applicable rounding rule so that the converted lines
  sum exactly to the converted total.
- **Preconditions:** The document total and lines are complete.
- **Trigger:** Document validation or posting.
- **Inputs:** Document total, lines, rate, rounding rule.
- **Outcome:** Converted lines whose sum equals the converted total, with the residual and its
  recipient recorded.
- **Rules:** MCR-BR-026, MCR-CALC-006
- **Acceptance criteria:**
  1. Given a document total of `1,000.00 EUR` at `1.0850` and three lines of `333.33`, `333.33`, and
     `333.34 EUR`, when converted, then the lines become `361.66`, `361.66`, and `361.67 USD`, the
     sum is `1,084.99`, and the residual of `+0.01` is assigned to the largest line, making it
     `361.68` and the line sum `1,085.00`.
  2. Given a residual rule of `ROUNDING_ACCOUNT` and the same document, when converted, then the
     lines remain `361.66`, `361.66`, and `361.67` and the residual `+0.01` is posted separately to
     the `ROUNDING` account purpose.
  3. Given a discount line with a negative amount that is the largest absolute line, when a residual
     must be assigned, then the residual follows the sign convention of that line and the document
     remains balanced.

#### MCR-FR-026 — Convert tax amounts consistently

- **Priority:** Must
- **Actors:** Accountant, Tax Accountant
- **Statement:** The module shall convert tax amounts on the configured basis — per tax line by
  default or per document — shall preserve every tax code and tax line in the converted result, and
  shall record any difference between the sum of converted tax lines and the converted document tax
  total as a rounding residual.
- **Preconditions:** Tax lines exist with tax codes and amounts in the document currency.
- **Trigger:** Document validation or posting.
- **Inputs:** Tax lines, tax total, document rate, tax rounding basis.
- **Outcome:** Converted tax lines summing to the converted tax total, with residual evidence.
- **Rules:** MCR-BR-027, MCR-CALC-007
- **Acceptance criteria:**
  1. Given tax lines of `7.50 EUR` and `12.30 EUR` at `1.0850`, when converted per tax line, then the
     results are `8.14 USD` and `13.35 USD` (8.1375 and 13.3455 rounded).
  2. Given the same document with a tax total of `19.80 EUR`, when converted at `1.0850`, then the
     document-level tax is `21.48 USD`, the per-line sum is `21.49 USD`, and the `0.01` difference is
     recorded as a residual to the `ROUNDING` account purpose.
  3. Given a tax rounding basis of `PER_DOCUMENT` and the same lines, when converted, then the tax
     total is `21.48 USD`, the residual is assigned to the largest tax line, and the tax codes remain
     unchanged.

#### MCR-FR-027 — Convert payments, receipts, and settlements

- **Priority:** Must
- **Actors:** Accounts Payable Specialist, Accounts Receivable Specialist, Treasury Analyst
- **Statement:** The module shall convert a payment, receipt, or settlement at the settlement date
  rate, shall return the settlement rate and the monetary item's carrying rate to the transaction
  module that owns the settlement, and shall not post the settlement or its realized exchange
  difference.
- **Preconditions:** The monetary item and settlement amount are known.
- **Trigger:** A settlement is proposed or executed by a transaction module.
- **Inputs:** Settled foreign amount, settlement date, item carrying rate and applied rate, purpose.
- **Outcome:** A conversion result containing the functional settlement amount and the rate context
  used by the published realized-FX method.
- **Rules:** MCR-BR-028, MCR-CALC-010
- **Acceptance criteria:**
  1. Given a receivable of `40,000.00 EUR` settled at `1.1300`, when the settlement is converted, then
     the functional settlement amount is `45,200.00 USD` and the result returns the item's carrying
     rate.
  2. Given the same item previously revalued to an applied rate of `1.1200`, when the settlement is
     converted, then the result returns both `1.1200` as the applied rate and `1.1000` as the initial
     rate, and the transaction module remains the poster of the realized difference.
  3. Given a settlement conversion, when MCR completes, then no journal is emitted by MCR for the
     settlement and no realized gain or loss is posted by MCR.

#### MCR-FR-028 — Convert budgets, forecasts, and statistical amounts

- **Priority:** Should
- **Actors:** Business Unit Finance, Treasury Analyst
- **Statement:** The module shall convert budget, forecast, and statistical amounts using the rate
  type mapped to the planning purpose, shall retain the planning version and rate version with the
  result, shall mark the result as planning data, and shall not post it or use it for revaluation or
  translation.
- **Preconditions:** A planning version exists and a planning rate is available.
- **Trigger:** A budget, forecast, or statistical conversion is requested.
- **Inputs:** Planning amount, planning version, planning rate type, period.
- **Outcome:** A provisional conversion result linked to the planning version.
- **Rules:** MCR-BR-024
- **Acceptance criteria:**
  1. Given a budget of `1,000,000 EUR` in version `FY2027-V1` and a budget rate of `1.1000`, when
     converted, then the result is `1,100,000.00 USD` and carries the version identifier.
  2. Given two planning versions with different rates, when both are converted, then each result
     retains its own version and rate and neither overwrites the other.
  3. Given a planning conversion, when a revaluation run requests the budget rate type, then the run
     is rejected with MCR-E-009.

### 3.7 Multiple Reporting Currencies

#### MCR-FR-029 — Declare reporting currencies and translation ledgers

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall keep exactly one functional currency per ledger, shall allow a
  source ledger to be translated into multiple reporting currencies through separate translation
  policies, each targeting a ledger whose functional currency equals the policy's target currency, and
  shall keep each reporting currency's runs, journals, and translation reserve independent.
- **Preconditions:** The source and target ledgers exist and are active.
- **Trigger:** A statutory, group, or management reporting currency is added.
- **Inputs:** Source ledger, target ledger, target currency, rate types, policy attributes.
- **Outcome:** One or more active `TranslationPolicy` records, each producing its own runs.
- **Rules:** MCR-BR-029
- **Acceptance criteria:**
  1. Given a USD-functional source ledger `L1` and target ledgers `L2` (EUR) and `L3` (GBP), when two
     translation policies are activated, then runs for L2 and L3 are independent and each carries its
     own CTA.
  2. Given a policy whose target currency is EUR and whose target ledger is functional in GBP, when
     the policy is saved, then the module rejects it with MCR-E-015.
  3. Given a source ledger already translated to EUR for December, when a GBP policy is added later,
     then the December EUR run is unchanged and the GBP run starts with its own opening reserve.

#### MCR-FR-030 — Assign translation rate classes to accounts

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall assign every account used in translation to one rate class —
  closing for assets and liabilities, average for income and expenses, historical for equity — shall
  reject a translation that encounters an unassigned account, and shall never assign the average class
  to an equity account.
- **Preconditions:** A chart of accounts is available from the ledger view.
- **Trigger:** A translation policy is created or an account is added to the chart.
- **Inputs:** Account code, account class, rate class, effective dates.
- **Outcome:** A complete account-to-rate-class assignment for each translated ledger.
- **Rules:** MCR-BR-030
- **Acceptance criteria:**
  1. Given a trade receivable account assigned `CLOSING`, a revenue account assigned `AVERAGE`, and a
     share capital account assigned `HISTORICAL`, when a translation runs, then each account uses its
     assigned rate class.
  2. Given an account with no assignment, when a translation run includes it with a non-zero balance,
     then the run fails with MCR-E-015 and names the account.
  3. Given an equity account, when `AVERAGE` is assigned, then the module rejects the assignment with
     MCR-E-015.

#### MCR-FR-031 — Calculate period average rates

- **Priority:** Must
- **Actors:** Accountant, Treasury Analyst
- **Statement:** The module shall calculate a period average rate as either a simple average of daily
  published rates or a weighted average of the period's transactions by source-currency amount, shall
  use the method declared in the translation policy, and shall record the inputs and result on the
  translation run.
- **Preconditions:** The period has at least one published rate and, for a weighted average, at least
  one transaction.
- **Trigger:** A translation run requires an average rate.
- **Inputs:** Period, pair, method, daily rates or transaction amounts.
- **Outcome:** An average rate rounded to twelve decimal places with its calculation evidence.
- **Rules:** MCR-CALC-012
- **Acceptance criteria:**
  1. Given period transactions of `100,000 EUR` at `1.1000` and `300,000 EUR` at `1.1200`, when a
     weighted average is calculated, then the rate is `1.1150`
     ((110,000 + 336,000) ÷ 400,000).
  2. Given the same period with daily rates `1.1000` and `1.1200` and no transaction weighting, when a
     simple average is calculated, then the rate is `1.1100`.
  3. Given a period with no transactions and a policy that requires a weighted average, when the run
     calculates, then it fails with MCR-E-004 and states that the weighted average is not calculable.

### 3.8 Revaluation

#### MCR-FR-032 — Define a revaluation policy

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall record a revaluation policy with its ledger, method, rate type,
  date rule, eligible account classes, excluded accounts, gain and loss account purposes, reversal
  policy, threshold, approval requirement, auto-post permission, and effective dates, and shall allow
  at most one active policy per ledger and rate type on a date.
- **Preconditions:** The ledger, chart of accounts, and rate type are available.
- **Trigger:** Revaluation is adopted for a ledger or its method changes.
- **Inputs:** Policy attributes listed in the statement.
- **Outcome:** An active `RevaluationPolicy` that drives runs.
- **Rules:** MCR-BR-031
- **Acceptance criteria:**
  1. Given a ledger `L1` in USD, a cumulative method, spot rate type, eligible classes `AR_TRADE` and
     `AP_TRADE`, gain and loss purposes, a reversal policy, and a threshold of `25.00 USD`, when the
     policy is activated, then runs can be created against it.
  2. Given a policy without a gain account purpose, when activation is attempted, then the module
     rejects it with MCR-E-015.
  3. Given an existing active policy for `L1` and spot on `2026-12-31`, when a second active policy is
     created for the same ledger and type on that date, then the module rejects it with MCR-E-015.

#### MCR-FR-033 — Determine eligible monetary items and accounts

- **Priority:** Must
- **Actors:** Accountant
- **Statement:** The module shall revalue only items that are in a foreign currency, are monetary,
  are open or partially settled, belong to an eligible account class, are not excluded by account
  code, and have a non-zero outstanding amount, and shall record a skip reason for every excluded
  item.
- **Preconditions:** The population has been supplied or entered.
- **Trigger:** Revaluation run calculation.
- **Inputs:** Open items, ledger balances, policy eligibility rules.
- **Outcome:** An eligible item set and a skip-reason population.
- **Rules:** MCR-BR-032, MCR-BR-033
- **Acceptance criteria:**
  1. Given an open EUR trade receivable and an open EUR trade payable, when eligibility is applied,
     then both are eligible and are revalued in their respective directions.
  2. Given a EUR prepayment for inventory, when eligibility is applied, then the item is skipped with
     `skip_reason = INELIGIBLE` and no adjustment is calculated.
  3. Given a fully settled EUR receivable with zero outstanding, when eligibility is applied, then it
     is skipped with `skip_reason = ZERO_BALANCE`.

#### MCR-FR-034 — Calculate a revaluation run

- **Priority:** Must
- **Actors:** Accountant, Treasury Analyst
- **Statement:** The module shall snapshot the eligible population, calculate each item's new
  carrying amount and adjustment using the policy method and the selected closing rate, apply the
  threshold, compute run totals by currency and in the functional currency, and produce a preview
  without posting.
- **Preconditions:** The policy is active; rates are available for every currency in scope.
- **Trigger:** A period-end or ad hoc revaluation is started.
- **Inputs:** Policy, as-of date, rate date, population, threshold.
- **Outcome:** A `RevaluationRun` in `Previewed` or `Calculated` with `RevaluationItem` records and
  totals; no journal exists.
- **Rules:** MCR-BR-034, MCR-CALC-008, MCR-CALC-009
- **Acceptance criteria:**
  1. Given an EUR receivable of `100,000.00` at an initial rate of `1.1000` and a closing rate of
     `1.1200`, an EUR payable of `50,000.00` under the same rates, and a JPY receivable of
     `1,500,000` at `0.006700` with a closing rate of `0.006800`, when calculated, then total gain is
     `2,150.00 USD`, total loss is `1,000.00 USD`, and net is `1,150.00 USD`.
  2. Given an item whose adjustment is `12.50 USD` and a threshold of `25.00 USD`, when calculated,
     then the item is skipped with `BELOW_THRESHOLD` and does not enter the totals.
  3. Given a previewed run, when the preview completes, then no journal identifier exists and no
     ledger posting has occurred.

#### MCR-FR-035 — Apply the cumulative or differential method

- **Priority:** Must
- **Actors:** Accountant
- **Statement:** The module shall calculate a cumulative revaluation as the difference between the
  rounded closing-rate carrying amount and the item's current carrying amount, shall calculate a
  differential revaluation as the outstanding foreign amount multiplied by the difference between the
  closing rate and the item's last applied rate, and shall produce the same post-revaluation carrying
  amount under both methods.
- **Preconditions:** The item's carrying amount and applied rate are known.
- **Trigger:** Run calculation.
- **Inputs:** Outstanding amount, closing rate, carrying amount, applied rate, method.
- **Outcome:** An adjustment amount and the updated carrying amount and applied rate.
- **Rules:** MCR-CALC-008, MCR-CALC-009
- **Acceptance criteria:**
  1. Given a `100,000.00 EUR` receivable carried at `110,000.00 USD` with an applied rate of `1.1000`
     and a closing rate of `1.1200`, when calculated cumulatively, then the new carrying amount is
     `112,000.00 USD` and the adjustment is `+2,000.00 USD`.
  2. Given the same item revalued on a later date at `1.1150`, when calculated cumulatively against
     the `112,000.00` carrying amount, then the adjustment is `-500.00 USD`; when calculated
     differentially against the applied rate of `1.1200`, then the adjustment is also `-500.00 USD`.
  3. Given a policy switched from cumulative to differential with the item carrying at
     `112,000.00 USD` and an applied rate of `1.1200`, when the next run calculates at `1.1150`, then
     a catch-up step records zero difference and the new carrying amount is `111,500.00 USD`.

#### MCR-FR-036 — Approve and post a revaluation run

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall require approval where the policy requires it, using an actor other
  than the one who calculated the run, shall post one journal per ledger and currency, shall apply
  all-or-nothing acceptance per journal, and shall mark the run `Posted` only when every journal is
  accepted.
- **Preconditions:** The run is `Calculated`; the target period accepts postings; account mappings
  resolve.
- **Trigger:** Approval of a calculated run.
- **Inputs:** Run, approver, posting date, journals.
- **Outcome:** Posted journals, a `Posted` or `PartiallyPosted` run, and
  `evt.mcr.revaluation.completed`.
- **Rules:** MCR-BR-035, MCR-BR-036
- **Acceptance criteria:**
  1. Given a calculated run with a net gain of `1,150.00 USD` and an open period, when the controller
     approves and posts, then the journal is accepted, the run is `Posted`, and the event is
     published once.
  2. Given the same run whose actor calculated and approved it, when approval is attempted, then the
     module rejects it with MCR-E-022.
  3. Given a run with two currency journals where the ledger accepts one and rejects the other, when
     posting completes, then the run is `PartiallyPosted`, the rejected journal is reported with its
     error, and no line of the rejected journal is posted.

#### MCR-FR-037 — Reverse a revaluation run

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall reverse a posted revaluation run by posting a reversal that mirrors
  every line of every original journal, shall reference the reversed journal and run, shall restore
  the prior carrying amounts, and shall reject a reversal of a reversal or a second reversal of the
  same run.
- **Preconditions:** The run is `Posted` or `PartiallyPosted`; a reversal date and reason are given.
- **Trigger:** A revaluation error, a corrected rate, or a policy change.
- **Inputs:** Run, reversal date, reason, approval.
- **Outcome:** A reversal run in `Reversed` state, reversal journals, and
  `evt.mcr.revaluation.reversed`.
- **Rules:** MCR-BR-037
- **Acceptance criteria:**
  1. Given a posted run with a `+2,000.00 USD` gain journal, when reversed, then the reversal posts a
     `2,000.00 USD` debit to the gain account and a `2,000.00 USD` credit to the revalued account, and
     the item's carrying amount returns to `110,000.00 USD`.
  2. Given the same run, when a second reversal is attempted, then the module rejects it with
     MCR-E-017.
  3. Given a reversal run, when a further reversal of that reversal is attempted, then the module
     rejects it with MCR-E-017.

#### MCR-FR-038 — Override a revaluation item with authority

- **Priority:** Should
- **Actors:** Financial Controller
- **Statement:** The module shall allow an authorized controller to override an item's closing rate or
  adjustment before approval, shall require a reason and supporting evidence, shall mark the item as
  overridden, and shall report every override with its effect.
- **Preconditions:** The run is `Calculated` and not yet approved.
- **Trigger:** A rate is known to be unrepresentative for one item.
- **Inputs:** Item, override rate or amount, reason, evidence reference, authority.
- **Outcome:** The item carries `override_flag = true`, the override reason, and the recalculated
  totals.
- **Rules:** MCR-BR-038
- **Acceptance criteria:**
  1. Given an item with a calculated adjustment of `+2,000.00 USD` and an approved override closing
     rate of `1.1250`, when applied, then the item adjustment becomes `+2,500.00 USD` and the run
     totals change accordingly.
  2. Given an override attempted by an actor without controller authority, when submitted, then the
     module rejects it with MCR-E-021.
  3. Given a run with one overridden item, when it is posted, then the override appears in the
     revaluation report with the original and overridden rates in the same row.

### 3.9 Realized Foreign-Exchange Boundary

#### MCR-FR-039 — Publish the realized-FX method

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall publish a versioned realized-FX method that transaction modules
  apply on settlement, defining the formula, sign convention, rounding point, treatment of partial
  settlement, use of the item's applied rate, and the order of calculation, and shall require any
  change to the method to be versioned and communicated before it takes effect.
- **Preconditions:** A revaluation policy or applied-rate publication exists.
- **Trigger:** A transaction module needs to calculate a realized difference, or the method changes.
- **Inputs:** Settled foreign amount, settlement rate, initial rate, applied rate, carrying amount.
- **Outcome:** A published method contract (`MCR-RFX-1`, version `1.0.0`) with worked examples.
- **Rules:** MCR-BR-039, MCR-CALC-010
- **Acceptance criteria:**
  1. Given an item with an initial rate of `1.1000` and no revaluation, when `40,000.00 EUR` is
     settled at `1.1300`, then the published method yields a realized gain of `1,200.00 USD` and the
     transaction module records method version `1.0.0`.
  2. Given the same item after revaluation to an applied rate of `1.1200`, when settled at `1.1300`,
     then the method yields a realized gain of `400.00 USD` on the settled portion, and the
     previously recognized unrealized gain of `800.00 USD` on that portion remains in the result.
  3. Given a subledger that calculates the second case with the initial rate `1.1000` instead of the
     applied rate `1.1200`, when the realized-FX reconciliation runs, then the difference is reported
     as a method non-conformance for that module.

#### MCR-FR-040 — Publish applied revaluation rates to transaction modules

- **Priority:** Must
- **Actors:** Accountant
- **Statement:** The module shall publish, after a revaluation run is posted, each item's applied rate,
  new carrying amount, run identifier, and as-of date to the owning transaction module, shall publish
  only posted results, and shall make the publication idempotent per run and item.
- **Preconditions:** The run is `Posted`.
- **Trigger:** Successful posting of a revaluation run.
- **Inputs:** Posted run and items.
- **Outcome:** A per-item applied-rate publication consumed by the owning module.
- **Rules:** MCR-BR-040
- **Acceptance criteria:**
  1. Given a posted run that revalues an item to an applied rate of `1.1200`, when publication runs,
     then the owning module receives the applied rate and the item's new carrying amount.
  2. Given the same publication replayed, when the consumer processes it twice, then the applied rate
     is unchanged and no additional business effect occurs.
  3. Given a run that failed posting, when publication is attempted, then no applied rate is
     published and the consumer keeps its prior rate.

#### MCR-FR-041 — Report realized FX from settlement events

- **Priority:** Should
- **Actors:** Accountant, Auditor
- **Statement:** The module shall consume settlement events published by transaction modules, record
  the realized amount and method version they report, compare it with the amount expected under the
  published method, and report differences by module, currency, and period without posting any
  realized difference itself.
- **Preconditions:** Settlement events are consumed; items are known from exposure feeds or
  publications.
- **Trigger:** A settlement event is received.
- **Inputs:** Settlement event with settled amount, settlement rate, realized amount, method version.
- **Outcome:** An `FxGainLoss` record with origin `REALIZED` and a reconciliation status.
- **Rules:** MCR-BR-041
- **Acceptance criteria:**
  1. Given a settlement event reporting a realized gain of `400.00 USD` and a computed expectation of
     `400.00 USD`, when processed, then the record is reconciled with zero difference.
  2. Given a duplicate delivery of the same settlement event, when processed, then no second record is
     created and the original result is retained.
  3. Given an event for an item unknown to MCR, when processed, then the event is quarantined, reported,
     and does not block later events.

### 3.10 Translation

#### MCR-FR-042 — Define a translation policy

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall record a translation policy with its source ledger, target ledger
  and currency, closing, average, and historical rate types, average method, retained-earnings
  treatment, translation-reserve account purpose, comparative policy, posting mode, approval
  requirement, and effective dates.
- **Preconditions:** Source and target ledgers exist; their functional currencies are known.
- **Trigger:** A reporting or statutory currency is required.
- **Inputs:** Policy attributes listed in the statement.
- **Outcome:** An active `TranslationPolicy` that drives translation runs.
- **Rules:** MCR-BR-042
- **Acceptance criteria:**
  1. Given a USD source ledger, a EUR target ledger, a spot closing rate type, an average rate type, a
     historical rate type, and the `TRANSLATION_RESERVE` purpose, when the policy is activated, then
     translation runs can be created for it.
  2. Given a policy whose target currency differs from the target ledger's functional currency, when
     saved, then the module rejects it with MCR-E-015.
  3. Given an active policy for a source ledger and target ledger in a period, when a second active
     policy for the same combination is created, then the module rejects it with MCR-E-015.

#### MCR-FR-043 — Translate a trial balance at policy rates

- **Priority:** Must
- **Actors:** Accountant
- **Statement:** The module shall extract the source ledger's trial balance as of the reporting date,
  assign each account its declared rate class, translate each balance with the policy rate, round to
  the target currency's minor units, compute total debits and credits, and record a checksum of the
  extracted balances.
- **Preconditions:** The source period is `Closed` or `SoftClosed`; every account has a rate class.
- **Trigger:** A period-end or statutory translation.
- **Inputs:** Source ledger, period, as-of date, trial balance, rate classes, rates.
- **Outcome:** A `TranslationRun` in `Calculated` with `TranslationLine` records and totals.
- **Rules:** MCR-BR-043, MCR-CALC-011
- **Acceptance criteria:**
  1. Given a trial balance with assets of `450,000 EUR`, liabilities of `120,000 EUR`, share capital
     of `100,000 EUR`, retained earnings of `80,000 EUR`, revenue of `400,000 EUR`, and expenses of
     `250,000 EUR`, closing rate `1.10`, average rate `1.08`, share-capital historical rate `1.00`,
     and retained-earnings historical rate `1.05`, when translated, then assets are `495,000 USD`,
     revenue is `432,000 USD`, expenses are `270,000 USD`, and the pre-CTA difference is
     `17,000 USD`.
  2. Given a source period still `Open`, when translation is attempted, then the module rejects it
     with MCR-E-019.
  3. Given a source trial balance whose debits and credits differ, when translation is attempted,
     then the module rejects it with MCR-E-020 and no lines are produced.

#### MCR-FR-044 — Compute and post the cumulative translation adjustment

- **Priority:** Must
- **Actors:** Accountant, Financial Controller
- **Statement:** The module shall compute the cumulative translation adjustment as total translated
  debits minus total translated credits before the adjustment, shall post it to the translation
  reserve account purpose so the translated trial balance balances exactly, and shall maintain the
  reserve roll-forward per reporting ledger and currency.
- **Preconditions:** The translation run is calculated.
- **Trigger:** Translation calculation and posting.
- **Inputs:** Translated lines, prior reserve balance, CTA account purpose.
- **Outcome:** A CTA amount and direction, a balanced translation journal, and an updated
  `TranslationReserve`.
- **Rules:** MCR-BR-044, MCR-CALC-011
- **Acceptance criteria:**
  1. Given translated debits of `765,000 USD` and credits of `748,000 USD` before the adjustment,
     when the CTA is computed, then it is `17,000 USD` credit and the journal totals are `765,000`
     debit and `765,000` credit.
  2. Given a prior reserve of `5,000 USD` credit and a current CTA of `17,000 USD` credit, when the
     run posts, then the reserve closing balance is `17,000 USD` and the movement is `12,000 USD`.
  3. Given a calculated CTA, when the balancing line is missing from the journal, then the module
     refuses to post with MCR-E-020 rather than posting an unbalanced journal.

#### MCR-FR-045 — Translate comparatives and restate for rate changes

- **Priority:** Should
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall retain the rates originally applied to comparative periods, shall
  restate comparatives only when an approved rate correction or account-class change requires it, and
  shall post the resulting reserve adjustment separately with disclosure of the restatement.
- **Preconditions:** A prior translation exists; a correction is approved.
- **Trigger:** A prior-period rate error or a change in translation policy.
- **Inputs:** Prior translation run, corrected rate, affected accounts, approval.
- **Outcome:** Restated comparative amounts and a CTA restatement journal.
- **Rules:** MCR-BR-045
- **Acceptance criteria:**
  1. Given a prior-year CTA of `17,000.00 USD` and an approved correction of the prior closing rate
     from `1.1000` to `1.1020`, when the comparative is restated, then assets increase by
     `900.00 USD`, liabilities increase by `240.00 USD`, and the CTA increases by `660.00 USD` to
     `17,660.00 USD`.
  2. Given a rate correction without approval, when restatement is requested, then the module rejects
     it with MCR-E-021.
  3. Given restated comparatives, when the translation report is produced, then prior and restated
     amounts are both shown and the restatement is identified.

#### MCR-FR-046 — Reverse or re-run a translation

- **Priority:** Must
- **Actors:** Accountant, Financial Controller
- **Statement:** The module shall operate translation in full-restatement mode, shall require the
  prior posted run for the same source period to be reversed before a new run for that period is
  posted, and shall ensure the reserve reflects only the latest run.
- **Preconditions:** A posted translation exists for the source period.
- **Trigger:** A rate, policy, or trial balance correction after posting.
- **Inputs:** Prior run, reversal date, reason, new calculation.
- **Outcome:** A reversal journal, a restored reserve, and a new posted run.
- **Rules:** MCR-BR-046
- **Acceptance criteria:**
  1. Given a posted December translation with a CTA of `17,000.00 USD`, when a re-run is requested
     without reversing it, then the module rejects the new posting with MCR-E-017.
  2. Given the December run is reversed, when the reversal posts, then the reserve returns to its
     opening balance and the reversal mirrors every line of the original journal.
  3. Given the reversal and a new run with a CTA of `17,180.00 USD`, when the new run posts, then the
     reserve closing balance is `17,180.00 USD` and not the sum of both runs.

### 3.11 Exposure Reporting

#### MCR-FR-047 — Build FX exposure from supplied balances

- **Priority:** Must
- **Actors:** Treasury Analyst, Business Unit Finance
- **Statement:** The module shall aggregate open monetary items, bank balances, and other supplied
  monetary balances by legal entity and currency, compute the net position and its functional-currency
  equivalent at the closing rate, and record the source, freshness, and as-of date of every input.
- **Preconditions:** An exposure feed or ledger balance feed is available for the scope.
- **Trigger:** An exposure report or inquiry is requested, or a period-end exposure is prepared.
- **Inputs:** `OpenItemView` and `LedgerBalanceView` data for the as-of date.
- **Outcome:** `FxExposure` records in `Draft` or `Approved` with component amounts.
- **Rules:** MCR-BR-047, MCR-CALC-013
- **Acceptance criteria:**
  1. Given EUR receivables of `1,200,000`, EUR payables of `800,000`, and a EUR bank balance of
     `300,000`, when exposure is built at `1.0801 USD` per EUR, then the net position is
     `700,000 EUR` and the functional amount is `756,070.00 USD`.
  2. Given a feed whose latest balance date is older than the as-of date by more than the configured
     freshness limit, when exposure is built, then the record is marked stale and appears in the
     stale-exposure report.
  3. Given exposures for two legal entities, when a single-entity view is requested, then positions are
     not netted across entities.

#### MCR-FR-048 — Enter exposure manually

- **Priority:** Must
- **Actors:** Treasury Analyst, Financial Controller
- **Statement:** The module shall allow manual exposure entry when no feed exists, shall require the
  components, as-of date, source evidence, and approval, and shall report a conflict when a manual
  record and a feed cover the same legal entity, currency, and date.
- **Preconditions:** The actor holds exposure entry authority.
- **Trigger:** A legal entity without an automated exposure feed requires reporting.
- **Inputs:** Legal entity, currency, component amounts, as-of date, evidence, approver.
- **Outcome:** An approved manual `FxExposure` with `source = MANUAL` or `MIXED`.
- **Rules:** MCR-BR-048
- **Acceptance criteria:**
  1. Given a manually entered net EUR position of `500,000` at `1.0801`, when approved, then the
     functional amount is `540,050.00 USD`.
  2. Given a manual exposure submitted without approval, when the exposure report is run, then the
     record is not reported as approved and is marked draft.
  3. Given a manual record and a feed for the same entity, currency, and date with different amounts,
     when both exist, then the module reports a conflict with MCR-E-025 and does not silently choose
     one.

#### MCR-FR-049 — Calculate net exposure and sensitivity

- **Priority:** Should
- **Actors:** Treasury Analyst, Financial Controller
- **Statement:** The module shall report the net position by currency as long or short, convert it to
  the functional currency at the as-of rate, and calculate the effect of a one-percent adverse and
  favourable rate movement on the functional-currency position.
- **Preconditions:** An exposure record exists.
- **Trigger:** Treasury review or period-end reporting.
- **Inputs:** Net position, as-of rate, sensitivity percentage.
- **Outcome:** Net exposure and sensitivity amounts by currency and in total.
- **Rules:** MCR-CALC-013
- **Acceptance criteria:**
  1. Given a net long position of `700,000 EUR` and a rate of `1.0801`, when the report is run, then
     the functional exposure is `756,070.00 USD` and the position is long.
  2. Given the same position and a one-percent movement, when sensitivity is calculated, then the
     effect is `7,560.70 USD` and the report shows both a favourable and an adverse direction.
  3. Given a net short position of `200,000 EUR`, when sensitivity is calculated, then the sign of the
     effect is reversed and the report states that a rate increase reduces the functional position.

### 3.12 Rounding

#### MCR-FR-050 — Assign rounding residuals to the configured target

- **Priority:** Must
- **Actors:** Currency Administrator, Accountant
- **Statement:** The module shall maintain rounding rules by currency, pair, purpose, document type,
  or ledger, shall apply the rule's precision, mode, and residual method, and shall assign every
  residual to a named target — a line, the document total, or the residual account purpose — so that
  no residual is left unassigned.
- **Preconditions:** A rounding rule applies to the conversion scope.
- **Trigger:** A conversion produces a residual between a total and the sum of its parts.
- **Inputs:** Conversion results, rounding rule, residual target.
- **Outcome:** A residual amount assigned to its target and recorded on the conversion result.
- **Rules:** MCR-BR-049, MCR-BR-050
- **Acceptance criteria:**
  1. Given a document residual of `+0.01 USD` and a rule of `LARGEST_LINE`, when the document is
     finalized, then the residual is added to the largest line and the line sum equals the document
     total.
  2. Given a rule of `ROUNDING_ACCOUNT` with purpose `ROUNDING`, when the document is finalized, then
     the residual is posted to that purpose and the journal balances.
  3. Given a conversion that produces a residual but no rule with a residual target, when the
     conversion completes, then the module rejects it with MCR-E-015 rather than discarding the
     residual.

#### MCR-FR-051 — Report rounding differences

- **Priority:** Should
- **Actors:** Accountant, Auditor
- **Statement:** The module shall record every rounding difference with its source, currency, rule,
  document or run reference, and period, and shall report differences by period, currency, and
  residual target so that they reconcile to the movement of the residual account.
- **Preconditions:** Rounding differences have been recorded.
- **Trigger:** Period-end review or audit request.
- **Inputs:** Rounding records, period, currency, threshold.
- **Outcome:** A rounding-difference report that reconciles recorded differences to the residual
  account movement.
- **Rules:** MCR-BR-050
- **Acceptance criteria:**
  1. Given a December tax residual of `0.01 USD`, a document residual of `0.00 USD`, and cash
     rounding differences of `0.02 USD` and `-0.02 USD`, when the report is run, then it shows a net
     `0.01 USD` and reconciles to the residual account movement.
  2. Given a reporting threshold of `0.05 USD`, when the report is run, then differences below the
     threshold are summarized but remain available for drill-down.
  3. Given a rounding difference with no source reference, when the report is run, then the record is
     listed as an exception and cannot be reconciled.

### 3.13 Rate Governance and Audit

#### MCR-FR-052 — Audit rate and run changes

- **Priority:** Must
- **Actors:** Auditor, Financial Controller
- **Statement:** The module shall record an immutable audit entry for every rate creation,
  submission, approval, rejection, publication, supersession, withdrawal, lock, unlock, policy
  change, run state change, override, and correction, including actor, role, time, reason, and
  before-and-after summary.
- **Preconditions:** The action is performed.
- **Trigger:** Any governed action.
- **Inputs:** Object, action, actor, before and after values, reason.
- **Outcome:** An audit record available to authorized readers and immutable to all actors.
- **Rules:** MCR-BR-051
- **Acceptance criteria:**
  1. Given a published rate of `1.0800` superseded by `1.0805`, when the audit report is requested,
     then it shows both values, the approver, the reason, and the time.
  2. Given an audit record, when any actor attempts to edit or delete it, then the module rejects the
     change with MCR-E-023.
  3. Given a posted revaluation run, when an auditor reconstructs it, then every item, rate, journal
     line, approval, and override is retrievable from the audit evidence.

#### MCR-FR-053 — Freeze rates at period close

- **Priority:** Must
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall freeze the rates in effect for an accounting period when the period
  is closed, shall reject new revaluation or translation postings into a `Closed` or
  `PermanentlyClosed` period, and shall allow a reopen only with controller authority and a recorded
  reason.
- **Preconditions:** A period status change is received or a manual freeze date is configured.
- **Trigger:** Period close, reopen, or freeze.
- **Inputs:** Ledger, period, status, effective time, authority.
- **Outcome:** A freeze record; blocked postings for closed periods; audit evidence of the reopen.
- **Rules:** MCR-BR-052
- **Acceptance criteria:**
  1. Given a ledger period closed for December 2026, when a revaluation journal dated `2026-12-31` is
     submitted, then the ledger rejects it and MCR marks the run `Failed` with MCR-E-018.
  2. Given the period is reopened with controller authority for adjustments, when the run is retried
     into the adjustment period, then the posting succeeds and the reopen is audited.
  3. Given a closed period, when a subsequent rate for a date inside the period is published, then the
     rate is accepted but flagged as post-close and cannot alter a posted run without reversal.

#### MCR-FR-054 — Correct a rate error with retroactive adjustment

- **Priority:** Should
- **Actors:** Financial Controller, Accountant
- **Statement:** The module shall correct a published rate only by supersession, shall identify every
  conversion, revaluation item, and translation line that used the erroneous rate, shall require
  approval for a retroactive correction, and shall correct its own posted runs by reversal and re-run
  while reporting — not silently changing — documents owned by other modules.
- **Preconditions:** A rate error affecting posted results is confirmed.
- **Trigger:** Error identified in a published rate.
- **Inputs:** Erroneous rate, corrected rate, reason, affected scope, approval.
- **Outcome:** A corrected rate, an affected-object report, corrected MCR runs, and disclosure.
- **Rules:** MCR-BR-053
- **Acceptance criteria:**
  1. Given a published rate of `1.0800` that should be `1.0805`, when corrected, then the original is
     superseded, the affected conversions are listed, and no posted journal is edited directly.
  2. Given an affected posted revaluation run, when the correction is approved, then the run is
     reversed, recalculated at the corrected rate, and reposted, and both runs remain auditable.
  3. Given a correction without approval, when the retroactive adjustment is requested, then the
     module rejects it with MCR-E-021.

### 3.14 Controls and Segregation of Duties

#### MCR-FR-055 — Enforce segregation of duties for rates, runs, and overrides

- **Priority:** Must
- **Actors:** Financial Controller, Auditor
- **Statement:** The module shall enforce that the actor who enters or imports a rate does not approve
  it, that the actor who calculates a revaluation or translation run does not approve it, that the
  actor who requests an override or unlock does not approve it, and that these constraints apply to
  every approval step defined in §9.2.
- **Preconditions:** An approval is requested.
- **Trigger:** Any approval decision.
- **Inputs:** Object, requested by, approving actor, required role, policy.
- **Outcome:** Approval accepted only when the segregation constraint is satisfied; otherwise rejected
  with MCR-E-022 and an audit record of the attempt.
- **Rules:** MCR-BR-054
- **Acceptance criteria:**
  1. Given a rate entered by actor A, when actor A approves it, then the module rejects the approval
     with MCR-E-022 and keeps the rate in `Submitted`.
  2. Given a revaluation run calculated by actor B, when actor B approves it, then the module rejects
     the approval with MCR-E-022 and the run remains `Calculated`.
  3. Given a delegation from actor C to actor D for the approval role, when D approves a rate entered
     by C, then the module rejects it with MCR-E-022 because delegation does not remove the conflict.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Every rule is enforced at the stated timing and raises the stated error when violated. Rules whose
violation is reported rather than blocked say so in the error column.

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| MCR-BR-001 | A currency code must be an ISO 4217 alphabetic code with its matching numeric code, or a configured legacy code with a base currency. | Currency master | Create and update | MCR-E-001 |
| MCR-BR-002 | Currency codes and numeric codes are unique across the module. | Currency master | Create | MCR-E-002 |
| MCR-BR-003 | A currency may be deactivated only from a date no earlier than its last posted business use, and conversions dated after deactivation are rejected. | Currency master | Deactivation and conversion | MCR-E-003 |
| MCR-BR-004 | Minor units, currency kind, and the fixed legacy rate are immutable once the currency has a published rate, a posted document, or a completed run. | Currency master | Update | MCR-E-023 |
| MCR-BR-005 | A `LEGACY_FIXED` currency converts only at its irrevocable fixed rate through its base currency; no spot, average, or budget rates may be recorded for it. | Conversion | Rate creation and conversion | MCR-E-009 |
| MCR-BR-006 | Every rate type declares exactly one canonical family and a purpose description that explains when it may be used. | Rate types | Create and activate | MCR-E-015 |
| MCR-BR-007 | A rate type's allowed purposes must be compatible with its family: budget types never serve documents, payments, revaluation, or translation; historical types never serve revaluation; average types serve translation averages and planning only. | Rate types | Create and update | MCR-E-009 |
| MCR-BR-008 | A purpose-to-rate-type mapping must exist for every ledger and purpose before a conversion, and an approved contract rate effective on the date takes precedence over the mapped spot type. | Rate policy | Conversion | MCR-E-015 |
| MCR-BR-009 | A rate is valid from its effective date until superseded or until its type's maximum age is exceeded; an earlier business-day rate may be used only within that maximum age. | Rate selection | Selection | MCR-E-005 |
| MCR-BR-010 | A pair's declared quotation convention must agree with the base currency of every source assigned to it; inverse rates are derived and marked, never entered as direct rates. | Currency pairs | Pair creation and import | MCR-E-015 |
| MCR-BR-011 | A manually entered rate requires a change reason, an entrant, and a source of `MANUAL`; it cannot be published unless the rate type's approval requirement is satisfied. | Rate entry | Entry and publication | MCR-E-006 |
| MCR-BR-012 | A manual rate dated earlier than the configured backdating window requires controller authority recorded on the rate. | Rate entry | Entry | MCR-E-021 |
| MCR-BR-013 | Imported lines are validated for parseability, currency validity, date validity, duplicate rate, and deviation from the previous published rate, and the raw source values are retained with the accepted rate. | Rate import | Import | MCR-E-011, MCR-E-012, MCR-E-013 |
| MCR-BR-014 | Approval of a rate or import batch requires an actor different from the entrant or importer whenever the rate type requires approval. | Rate approval | Approval | MCR-E-022 |
| MCR-BR-015 | Publication makes a rate available from its effective date and never changes that date; a published rate is never edited. | Rate publication | Publication | MCR-E-017 |
| MCR-BR-016 | A published rate may be corrected only by publishing a superseding rate; withdrawal is permitted only before the effective date and before any posted use. | Rate publication | Correction | MCR-E-023 |
| MCR-BR-017 | A rate inside an active lock cannot be revised, withdrawn, or displaced by a new publication for the same pair, type, and date. | Rate locking | Maintenance | MCR-E-007 |
| MCR-BR-018 | Every conversion states the rate direction, rate identifier, effective date, and rounding applied, and rounds once at the target currency's minor units unless a rule states otherwise. | Conversion | Conversion | MCR-E-010 |
| MCR-BR-019 | Triangulation uses the ledger's functional currency as the pivot and rounds only at the final step unless a statutory rule requires intermediate rounding. | Conversion | Conversion | MCR-E-014 |
| MCR-BR-020 | The conversion date is derived from the business purpose: document date, posting date, settlement date, revaluation date, or reporting period end. | Conversion | Conversion | MCR-E-021 |
| MCR-BR-021 | Rate selection follows the fixed hierarchy in MCR-FR-020 and records every attempted and rejected step. | Rate selection | Selection | MCR-E-004 |
| MCR-BR-022 | No conversion returns an amount when no eligible rate exists; zero, estimated, or last-known amounts are never substituted. | Conversion | Selection | MCR-E-004 |
| MCR-BR-023 | A stale override requires an authorized actor, a reason, and an expiry, is marked on the result, and is never accepted for revaluation or translation. | Conversion | Conversion | MCR-E-005 |
| MCR-BR-024 | Budget rates serve only budget, forecast, and statistical purposes, and their results are marked provisional and cannot be posted. | Rate policy | Conversion | MCR-E-009 |
| MCR-BR-025 | A document's converted total and rate snapshot are immutable after the document is posted. | Document conversion | Posting | MCR-E-023 |
| MCR-BR-026 | The residual between a converted document total and the sum of its converted lines is assigned to the target named by the rounding rule; no residual is discarded. | Document conversion | Finalization | MCR-E-015 |
| MCR-BR-027 | Tax is converted per tax line by default, tax codes and tax lines are preserved, and any difference from the document-level tax conversion is recorded as a residual. | Document conversion | Finalization | MCR-E-015 |
| MCR-BR-028 | Settlement conversion returns the settlement rate and the item's initial and applied rates; MCR never posts the settlement or its realized difference. | Settlement | Settlement | MCR-E-017 |
| MCR-BR-029 | A ledger has exactly one functional currency; additional reporting currencies are served by separate target ledgers and policies. | Reporting currencies | Policy creation | MCR-E-015 |
| MCR-BR-030 | Every account used in translation has exactly one rate class, equity accounts never use the average class, and an unassigned account blocks the run. | Translation setup | Translation | MCR-E-015 |
| MCR-BR-031 | At most one revaluation policy is active per ledger and rate type on a date, and a policy must map both gain and loss account purposes. | Revaluation setup | Activation | MCR-E-015 |
| MCR-BR-032 | Only foreign-currency monetary items with a non-zero outstanding amount are eligible for revaluation; a request to include an ineligible item is rejected. | Revaluation | Calculation | MCR-E-016 |
| MCR-BR-033 | Excluded accounts and zero balances are skipped with a recorded skip reason and never produce an adjustment. | Revaluation | Calculation | MCR-E-016 |
| MCR-BR-034 | The revaluation threshold applies per item in the functional currency; adjustments below it are not posted but remain reported. | Revaluation | Calculation | MCR-E-015 |
| MCR-BR-035 | A revaluation run is posted only when approved where required and when the target period accepts the journal. | Revaluation | Posting | MCR-E-018 |
| MCR-BR-036 | Journal acceptance is all-or-nothing per journal; accepted journals are recorded and rejected journals are reported without partial posting. | Revaluation | Posting | MCR-E-017 |
| MCR-BR-037 | A reversal mirrors every line of the original journal, references the reversed journal and run, and is itself never reversed. | Revaluation | Reversal | MCR-E-017 |
| MCR-BR-038 | An override requires controller authority, a reason, and an evidence reference, and every override is reported with its effect. | Revaluation | Override | MCR-E-021 |
| MCR-BR-039 | The realized-FX method is versioned; a change requires a new version, a communication lead time, and application only to settlements dated on or after the effective date. | Realized FX | Method change | MCR-E-015 |
| MCR-BR-040 | Applied revaluation rates are published only from posted runs and only once per run and item. | Realized FX | Publication | MCR-E-017 |
| MCR-BR-041 | Reported realized amounts are compared with the published method's expectation; differences are reported, and MCR never posts a realized difference. | Realized FX | Event processing | Reported |
| MCR-BR-042 | A translation policy's closing, average, and historical rate types are distinct, and its target currency equals the target ledger's functional currency. | Translation setup | Policy activation | MCR-E-015 |
| MCR-BR-043 | Translation requires a source period that is `Closed` or `SoftClosed` and a balanced source trial balance. | Translation | Calculation | MCR-E-019, MCR-E-020 |
| MCR-BR-044 | The cumulative translation adjustment is the balancing amount of the translated trial balance and is posted to the translation reserve; the journal must balance exactly. | Translation | Calculation and posting | MCR-E-020 |
| MCR-BR-045 | Comparative periods retain their originally applied rates; restatement requires approval for a rate correction or a policy change. | Translation | Restatement | MCR-E-021 |
| MCR-BR-046 | Translation runs in full-restatement mode; the prior posted run for the source period is reversed before a new run for that period is posted. | Translation | Re-run | MCR-E-017 |
| MCR-BR-047 | Exposure components come from supplied balances with a recorded as-of date and freshness, and positions are netted only within a legal entity unless a group view is explicitly requested. | Exposure | Calculation | MCR-E-025 |
| MCR-BR-048 | Manual exposure requires approval and evidence, and a manual record conflicting with a feed for the same scope is reported rather than silently preferred. | Exposure | Entry | MCR-E-025 |
| MCR-BR-049 | Every rounding rule states precision, mode, and a residual target, and a more specific scope takes precedence over a general scope. | Rounding | Configuration | MCR-E-015 |
| MCR-BR-050 | Every rounding difference is recorded with its source and reconciles to the residual account movement; residuals are never discarded. | Rounding | Conversion and reporting | MCR-E-015 |
| MCR-BR-051 | Audit records for rates, approvals, runs, overrides, and corrections are immutable and retained for the configured period. | Audit | Any governed action | MCR-E-023 |
| MCR-BR-052 | Period close freezes the rates in effect, blocks postings into closed periods, and permits a reopen only with controller authority and a reason. | Period control | Close and reopen | MCR-E-018 |
| MCR-BR-053 | A rate error is corrected only by supersession, affected objects are reported, and MCR's own posted runs are corrected by reversal and re-run. | Correction | Correction | MCR-E-021 |
| MCR-BR-054 | The actor who enters or imports a rate, calculates a run, or requests an override or unlock cannot approve the same object. | Segregation of duties | Approval | MCR-E-022 |

### 4.2 Calculation Rules

All calculations use exact decimal arithmetic. Intermediate precision is at least six decimal places
for amounts and twelve significant digits for rates. The rounding point stated in each calculation is
the only rounding point unless the calculation explicitly names another. Rounding is half-up unless a
currency or rule states a statutory alternative. *(Shared definition, locally restated.)*

#### MCR-CALC-001 — Apply currency scale and rounding mode

- **Inputs:** `amount` (decimal string), `currency_code`, `rounding_mode` from the currency master.
- **Formula:** `ROUND(amount, MINOR_UNITS(currency_code), rounding_mode)`.
- **Rounding point:** At finalization of a monetary result, never on intermediate factors.
- **Sign convention:** Half-up ties away from zero, so `-1.005` at two decimals becomes `-1.01`.
- **Worked example:** `1,234.5678 KWD` with three minor units and half-up becomes `1,234.568`.
  `1,234.565 USD` with two minor units becomes `1,234.57`. `1,234.5 JPY` with zero minor units
  becomes `1,235`.
- **Edge cases:** A zero amount is returned as zero at the currency scale. `HALF_EVEN` is permitted
  only where a statutory rule names it. A currency with a `DOWN` mode never rounds a payable upward;
  the resulting difference is a rounding difference and is recorded.

#### MCR-CALC-002 — Convert directly

- **Inputs:** `amount` in the source currency, `rate` quoted as one unit of source equals `rate` units
  of target, target precision.
- **Formula:** `ROUND_HALF_UP(amount × rate, MINOR_UNITS(target))`.
- **Rounding point:** Once, on the final converted amount.
- **Sign convention:** The sign of the amount is preserved; negative amounts (credit notes,
  corrections) convert with the same formula.
- **Worked example:** `2,450.00 EUR` at `1 EUR = 1.0869565 USD` gives `2,663.043425`, rounded to
  `2,663.04 USD`. A credit note of `-2,450.00 EUR` gives `-2,663.04 USD`.
- **Edge cases:** `rate = 1` is a valid same-currency conversion and is recorded as `SAME_CURRENCY`.
  A rate of zero or below is rejected with MCR-E-010. Amounts so small that the result rounds to zero
  return zero and record the rounded-away amount as a rounding difference.

#### MCR-CALC-003 — Convert by inverse rate

- **Inputs:** `amount`, published `rate`, inversion precision of twelve decimal places.
- **Formula:** `inverse_rate = ROUND_HALF_UP(1 ÷ rate, 12)`, then
  `ROUND_HALF_UP(amount × inverse_rate, MINOR_UNITS(target))`.
- **Rounding point:** The inverse rate is rounded to twelve decimals before use; the amount is rounded
  once at the target minor units.
- **Sign convention:** Positive rates only; the direction of the inverse is the reverse of the
  published direction and is recorded on the result.
- **Worked example:** `1 EUR = 1.0850 USD`, so `inverse = ROUND(1 ÷ 1.0850, 12) = 0.921658986175`.
  `1,000.00 USD × 0.921658986175 = 921.658986175`, rounded to `921.66 EUR`.
- **Edge cases:** An inverse is never inverted again; the module returns to the published direction.
  If the published rate has fewer significant digits than the configured precision, the inverse
  carries only the available precision and the result records the lower precision. Very small rates
  produce very large inverses; the twelve-decimal limit still applies.

#### MCR-CALC-004 — Convert by triangulation

- **Inputs:** `amount`, source-to-functional rate `r1`, functional-to-target rate `r2`, functional
  currency, optional statutory intermediate-rounding flag.
- **Formula:** `leg1 = amount × r1`; `result = ROUND_HALF_UP(leg1 × r2, MINOR_UNITS(target))`.
  The cross rate `r1 × r2` is recorded for reference at twelve decimals but is not used to round the
  result.
- **Rounding point:** Final step only, unless the statutory flag requires rounding `leg1` to the
  functional currency minor units before the second leg.
- **Sign convention:** Both legs preserve the sign of the amount.
- **Worked example:** `10,000.00 GBP`, functional USD, `1 GBP = 1.2700 USD`, `1 USD = 151.25 JPY`:
  `10,000 × 1.2700 = 12,700.00 USD`; `12,700.00 × 151.25 = 1,920,875.00`, rounded to
  `1,920,875 JPY`. Cross rate: `1.2700 × 151.25 = 192.087500 JPY` per GBP.
- **Second worked example:** `10.01 KWD`, `1 KWD = 3.2600 USD`, `1 USD = 151.25 JPY`:
  `10.01 × 3.2600 = 32.6326 USD`; `× 151.25 = 4,935.68075`, rounded to `4,936 JPY`. With statutory
  intermediate rounding, `32.6326` becomes `32.63 USD`; `32.63 × 151.25 = 4,935.2875`, rounded to
  `4,935 JPY`; the `1 JPY` difference is recorded as an intermediate rounding difference against
  `ROUNDING`.
- **Edge cases:** When the functional currency equals the source or the target, that leg is omitted
  and the conversion is direct or inverse. When no path exists, the conversion fails with MCR-E-014.
  A triangulated path is never longer than two legs.

#### MCR-CALC-005 — Determine rate validity and staleness

- **Inputs:** `requested_date`, `effective_date` of the selected rate, `max_age_days` of the rate type,
  business-day calendar.
- **Formula:** `age_days = requested_date − effective_date` in calendar days;
  `stale = age_days > max_age_days`.
- **Rounding point:** Not applicable; the comparison uses whole calendar days.
- **Sign convention:** `age_days` is never negative; a rate effective after the requested date is not
  eligible.
- **Worked example:** Rate dated `2026-12-04` (Friday), maximum age `3`, requested `2026-12-06`
  (Sunday): `age = 2`, fresh. Requested `2026-12-10`: `age = 6`, stale, rejected with MCR-E-005 unless
  an approved override exists.
- **Edge cases:** `max_age_days = 0` accepts only a rate whose effective date equals the requested
  date. A weekend or public holiday is covered by the prior business day only if that day is within
  the maximum age. A leap day is treated as a normal calendar day for the age calculation.

#### MCR-CALC-006 — Convert a document and assign the residual

- **Inputs:** Document total `T`, lines `L1..Ln`, rate `r`, target precision, residual rule.
- **Formula:**
  `converted_total = ROUND(T × r, minor)`;
  `converted_line_i = ROUND(L_i × r, minor)`;
  `residual = converted_total − Σ converted_line_i`;
  assign `residual` to the target line or account named by the rule.
- **Rounding point:** Each line and the total are rounded once; the residual is the exact difference
  between the rounded total and the rounded line sum.
- **Sign convention:** The residual takes the sign needed to make the line sum equal the total; a
  negative residual reduces the target line.
- **Worked example:** Total `1,000.00 EUR` at `1.0850`; lines `333.33`, `333.33`, `333.34 EUR`.
  Total converts to `1,085.00 USD`. Lines convert to `361.66`, `361.66`, `361.67`, summing to
  `1,084.99`. The residual is `+0.01`; with `LARGEST_LINE` it is added to the `333.34 EUR` line,
  which becomes `361.68 USD`, so the line sum is `1,085.00 USD`.
- **Edge cases:** With no lines, the total is converted and no residual arises. When two lines tie for
  largest absolute amount, the earlier line absorbs the residual. With many small lines the residual
  may exceed one minor unit; it is still assigned in full. Negative lines (discounts) participate in
  the same rule using absolute amounts for size comparison.

#### MCR-CALC-007 — Convert tax amounts

- **Inputs:** Tax lines `X1..Xn` with tax codes, document tax total `TX`, rate `r`, tax rounding basis.
- **Formula (per line, default):** `converted_tax_i = ROUND(X_i × r, minor)`;
  `converted_tax_total = ROUND(TX × r, minor)`;
  `residual = converted_tax_total − Σ converted_tax_i`.
- **Formula (per document):** `converted_tax_total = ROUND(TX × r, minor)`; the residual is assigned
  to the largest tax line so that the tax lines sum to the total.
- **Rounding point:** Each tax line once; the tax total once; the difference is a recorded residual.
- **Sign convention:** Tax amounts are positive in a normal document; negative tax lines (credit
  notes) follow the same formula and the residual keeps its sign.
- **Worked example:** Tax lines `7.50 EUR` and `12.30 EUR` at `1.0850` convert to `8.14 USD` and
  `13.35 USD`, summing to `21.49 USD`. The document tax total `19.80 EUR` converts to `21.48 USD`.
  The residual is `-0.01 USD` and is posted to the `ROUNDING` purpose under the per-line basis.
- **Edge cases:** A zero-rated tax line converts to zero and is retained with its tax code. For a
  tax-inclusive document, the net and tax are converted separately and the gross is their converted
  sum, so the gross is never rounded twice. If the residual exceeds one minor unit, the document is
  still valid and the difference is reported.

#### MCR-CALC-008 — Revalue cumulatively

- **Inputs:** `outstanding_foreign` `F`, `closing_rate` `C`, `prior_carrying` `P` in functional
  currency, `direction` (`ASSET` or `LIABILITY`).
- **Formula:** `new_carrying = ROUND(F × C, MINOR_UNITS(functional))`;
  `adjustment = new_carrying − P`.
- **Rounding point:** Each item's new carrying amount is rounded to the functional currency minor
  units; the adjustment is the exact difference between two rounded amounts.
- **Sign convention:** For an asset, a positive adjustment is an unrealized gain and a negative
  adjustment is a loss. For a liability, a positive adjustment is a loss and a negative adjustment is
  a gain.
- **Worked example:** A receivable of `100,000.00 EUR` carried at `110,000.00 USD` (initial rate
  `1.1000`), closing rate `1.1200`: `new_carrying = 112,000.00`; `adjustment = +2,000.00`, an
  unrealized gain. On a later date at `1.1150`, `new_carrying = 111,500.00` and the adjustment is
  `-500.00`, an unrealized loss.
- **Edge cases:** A zero outstanding amount yields a zero carrying amount and no adjustment. When the
  closing rate equals the rate already applied, the adjustment is zero and the item is reported with
  no posting. A threshold is applied after the calculation and never changes the computed amount.

#### MCR-CALC-009 — Revalue differentially

- **Inputs:** `outstanding_foreign` `F`, `closing_rate` `C`, `applied_rate` `A`, `prior_carrying`
  `P`, `direction`.
- **Formula:** `adjustment = ROUND(F × (C − A), MINOR_UNITS(functional))`;
  `new_carrying = P + adjustment`; then `A := C` for the item.
- **Rounding point:** The adjustment is rounded once per item; the new carrying amount is the sum of
  two rounded amounts.
- **Sign convention:** Identical to MCR-CALC-008: the direction determines whether a positive
  adjustment is a gain or a loss.
- **Worked example:** A receivable of `100,000.00 EUR` carried at `112,000.00 USD` with an applied
  rate of `1.1200`, closing rate `1.1150`: `adjustment = 100,000 × (1.1150 − 1.1200) = −500.00`;
  `new_carrying = 111,500.00`, an unrealized loss.
- **Partial settlement example:** After settling `40,000.00 EUR` at the applied rate, the outstanding
  is `60,000.00 EUR` and the carrying amount is `67,200.00 USD`. At a closing rate of `1.1150`, the
  adjustment is `60,000 × (1.1150 − 1.1200) = −300.00` and the new carrying amount is `66,900.00`.
  The cumulative method also gives `60,000 × 1.1150 = 66,900.00`.
- **Edge cases:** The two methods can differ by at most one minor unit per item because of rounding;
  the difference is reported, not silently absorbed. A switch between methods requires a catch-up
  step that sets the applied rate to the latest closing rate without posting a difference.

#### MCR-CALC-010 — Calculate realized FX on settlement

- **Inputs:** `settled_foreign` `S`, `settlement_rate` `Rs`, `applied_rate` `Ra` (the item's latest
  revaluation rate, or its initial rate when never revalued), `direction`, `prior_carrying`,
  `outstanding_foreign`.
- **Formula:**
  `functional_settled = ROUND(S × Rs, MINOR_UNITS(functional))`;
  `carrying_released = ROUND(S × Ra, MINOR_UNITS(functional))`;
  for an asset, `realized = functional_settled − carrying_released`;
  for a liability, `realized = carrying_released − functional_settled`.
  A positive realized amount is a gain; a negative amount is a loss. On full settlement, the entire
  remaining carrying amount is released instead of the proportional amount, so no residual remains.
- **Rounding point:** Each of the two amounts is rounded once; the realized amount is their difference
  and is already at the functional currency scale.
- **Sign convention:** Positive is a gain to the entity. For an asset, receiving more functional
  currency than the carrying amount is a gain. For a liability, paying less than the carrying amount
  is a gain.
- **Worked example (no prior revaluation):** A receivable of `100,000.00 EUR` at `1.1000`, settled
  `40,000.00 EUR` at `1.1300`. `functional_settled = 45,200.00`; `carrying_released = 44,000.00`;
  realized gain `1,200.00`. The remaining `60,000.00 EUR` is carried at `66,000.00 USD`.
- **Worked example (after revaluation):** The same item was revalued to `112,000.00 USD` with an
  applied rate of `1.1200`. The settlement releases `44,800.00`; realized gain is `400.00`. The
  previously recognized unrealized gain on the settled portion is `800.00` (`40,000 × 0.02`), so the
  total result on that portion is `1,200.00`, equal to `40,000 × (1.1300 − 1.1000)`.
- **Final settlement example:** The remaining `60,000.00 EUR` is carried at `67,200.00 USD` with an
  applied rate of `1.1200` and is settled at `1.1400`. `functional_settled = 68,400.00`;
  `carrying_released = 67,200.00`; realized gain `1,200.00`.
- **Life-of-item check:** The recognized results are the January unrealized gain of `2,000.00` (of
  which `800.00` relates to the settled portion and `1,200.00` to the remainder), the first realized
  gain of `400.00`, and the final realized gain of `1,200.00`, totalling `3,600.00`. The economic
  difference is `40,000 × (1.1300 − 1.1000) + 60,000 × (1.1400 − 1.1000) = 1,200.00 + 2,400.00 =
  3,600.00`. No amount is counted twice and none is omitted.
- **Edge cases:** A settlement in the functional currency has no exchange difference. An overpayment
  above the outstanding amount is rejected by the owning module, not by MCR. When the applied rate is
  missing, the initial rate is used and the difference from the correct method is reported as a
  realized-FX non-conformance.

#### MCR-CALC-011 — Translate a trial balance and compute the CTA

- **Inputs:** Source account balances `B1..Bn` in functional currency (debit positive), rate class and
  rate per account, target currency.
- **Formula:** `translated_i = ROUND(B_i × rate_i, MINOR_UNITS(target))`;
  `total_debits = Σ translated_i for translated_i > 0`;
  `total_credits = Σ −translated_i for translated_i < 0`;
  `cta = total_debits − total_credits`. A positive `cta` is a credit to the translation reserve
  (translation gain); a negative `cta` is a debit (translation loss).
- **Rounding point:** Each account line is rounded once; the CTA is the exact balancing difference and
  is not independently rounded.
- **Sign convention:** Debit balances are positive in the source and in the translated result.
- **Worked example:** Assets `100,000 EUR` cash, `200,000 EUR` receivables, and `150,000 EUR`
  inventory at closing `1.10`; payables `120,000 EUR` at closing `1.10`; share capital `100,000 EUR`
  at historical `1.00`; retained earnings `80,000 EUR` at historical `1.05`; revenue `400,000 EUR`
  and expenses `250,000 EUR` at average `1.08`.
  Translated: cash `110,000`; receivables `220,000`; inventory `165,000`; expenses `270,000`;
  payables `132,000`; share capital `100,000`; retained earnings `84,000`; revenue `432,000`.
  Debits `765,000`; credits before CTA `748,000`; `cta = 17,000` credit.
  The journal is `765,000` debit against `765,000` credit including the CTA.
- **Reserve roll-forward:** Opening reserve `5,000.00` credit plus movement `12,000.00` equals
  closing `17,000.00`.
- **Edge cases:** A zero CTA produces no reserve line and the journal balances without it. A negative
  CTA is a debit to the reserve. Comparatives use their originally applied rates and are restated only
  under MCR-FR-045.

#### MCR-CALC-012 — Calculate a period average rate

- **Inputs:** Daily published rates `r1..rn` for the period, or transaction amounts `a1..am` with their
  rates; method (`SIMPLE` or `WEIGHTED`).
- **Formula (simple):** `average = ROUND(Σ r_i ÷ n, 12)` over the publication days in the period.
- **Formula (weighted):** `average = ROUND(Σ (a_i × r_i) ÷ Σ a_i, 12)` over the transactions in the
  period, using source-currency amounts.
- **Rounding point:** Twelve decimal places at the end; individual observations are not rounded.
- **Sign convention:** Rates and amounts are positive; a period with a zero total amount is not
  weightable.
- **Worked example:** Transactions of `100,000 EUR` at `1.1000` and `300,000 EUR` at `1.1200`:
  `(110,000 + 336,000) ÷ 400,000 = 446,000 ÷ 400,000 = 1.1150`. The simple average of the same two
  rates is `1.1100`.
- **Edge cases:** A period with no transactions cannot produce a weighted average and fails with
  MCR-E-004. A period with one publication day produces that day's rate under either method. Days
  without a publication are excluded from the simple average and their absence is reported.

#### MCR-CALC-013 — Calculate net exposure and sensitivity

- **Inputs:** `receivables`, `payables`, `bank_balance`, `other_monetary_asset`,
  `other_monetary_liability` in one foreign currency, `rate` to the functional currency,
  `sensitivity_percent`.
- **Formula:** `net = receivables + bank_balance + other_monetary_asset − payables −
  other_monetary_liability`; `functional = ROUND(net × rate, MINOR_UNITS(functional))`;
  `sensitivity = ROUND(functional × sensitivity_percent ÷ 100, MINOR_UNITS(functional))`.
- **Rounding point:** Once at the functional currency minor units for each reported amount.
- **Sign convention:** A positive net position is long (assets exceed liabilities) and gains when the
  foreign currency strengthens. A negative position is short and gains when it weakens.
- **Worked example:** Receivables `1,200,000 EUR`, payables `800,000 EUR`, bank `300,000 EUR`, rate
  `1.0801 USD` per EUR: `net = 700,000 EUR`; `functional = 756,070.00 USD`; a one-percent movement
  gives `7,560.70 USD`.
- **Edge cases:** A short position reports the same absolute sensitivity with the opposite sign. A
  stale rate marks the exposure stale and the sensitivity is reported with a warning. Positions of
  different legal entities are never netted in a single-entity report.

#### MCR-CALC-014 — Calculate cash rounding

- **Inputs:** `amount`, `denomination` `m`, method (`NEAREST`, `UP`, `DOWN`, `NONE`).
- **Formula:** `NEAREST: ROUND(amount ÷ m, 0) × m`; `UP: CEILING(amount ÷ m) × m`;
  `DOWN: FLOOR(amount ÷ m) × m`; `difference = rounded − amount`.
- **Rounding point:** The rounded cash amount is at the denomination's scale; the difference is the
  exact subtraction.
- **Sign convention:** Positive difference means the customer pays more; negative means less. Refunds
  mirror the rule so that the rounding is symmetric around zero.
- **Worked example:** `47.83 CHF` with `m = 0.05` and `NEAREST` gives `47.85` and a difference of
  `+0.02`. `47.82 CHF` gives `47.80` and `-0.02`.
- **Edge cases:** `m = 0.01` leaves the amount unchanged. A denomination of `1` for JPY rounds to
  whole units. `NONE` disables cash rounding for the currency. A zero amount never produces a
  difference.

### 4.3 Validation Rules

| ID | Validation | Enforcement point | Error |
|---|---|---|---|
| MCR-VR-001 | The amount carries no more than six decimal places before conversion, and its scale matches its currency after conversion. | Request entry | MCR-E-010 |
| MCR-VR-002 | A rate is positive and expressed with at least twelve significant digits where the source provides them. | Rate entry and import | MCR-E-010 |
| MCR-VR-003 | The effective date of a rate is not before the currency's `effective_from` date. | Rate entry | MCR-E-003 |
| MCR-VR-004 | The pair currencies are distinct, active, and effective on the rate date. | Pair and rate entry | MCR-E-003 |
| MCR-VR-005 | The rate type is active and permits the requested purpose. | Conversion | MCR-E-009 |
| MCR-VR-006 | The approver differs from the entrant or importer when approval is required. | Approval | MCR-E-022 |
| MCR-VR-007 | A new rate, revision, or withdrawal does not intersect an active lock for the same pair, type, and date. | Publication | MCR-E-007 |
| MCR-VR-008 | The import batch line count and checksum match the declared content. | Import | MCR-E-012 |
| MCR-VR-009 | The as-of date of a revaluation or translation is not earlier than the last posted run for the same policy scope. | Run creation | MCR-E-017 |
| MCR-VR-010 | Every account purpose used by a policy resolves to an active account in the ledger's chart. | Policy activation and posting | MCR-E-015 |
| MCR-VR-011 | Every account with a non-zero balance has a translation rate class. | Translation calculation | MCR-E-015 |
| MCR-VR-012 | The source period is `Closed` or `SoftClosed` before translation and the target period accepts postings. | Translation and posting | MCR-E-019, MCR-E-018 |
| MCR-VR-013 | An override or unlock records an authorized actor, a reason, and an evidence reference. | Override and unlock | MCR-E-021 |
| MCR-VR-014 | A rounding rule names a precision, a mode, and a residual target that exists. | Rule activation | MCR-E-015 |
| MCR-VR-015 | Exposure inputs are no older than the configured freshness limit unless the record is marked stale. | Exposure calculation | MCR-E-025 |

### 4.4 Error Catalog

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| MCR-E-001 | VALIDATION | The currency code is not an assigned ISO 4217 code or a configured legacy code. | "Currency code is not recognised." | Use a valid ISO code or configure the legacy currency. |
| MCR-E-002 | DUPLICATE | The currency code or numeric code already exists. | "This currency already exists." | Open the existing currency and amend it there. |
| MCR-E-003 | VALIDATION | The currency is not active or not effective on the date. | "The currency is not available on this date." | Choose an active currency or correct the date. |
| MCR-E-004 | RATE | No eligible rate exists for the pair, type, and date. | "No exchange rate is available for this currency and date." | Publish the rate or choose a date with a rate. |
| MCR-E-005 | RATE | The selected rate is older than the allowed maximum age. | "The exchange rate is too old for this purpose." | Publish a current rate or obtain an approved stale override. |
| MCR-E-006 | RATE | The rate is not approved or not published. | "This rate is not yet approved for use." | Complete approval and publication. |
| MCR-E-007 | POLICY | The rate is frozen by an active lock. | "Rates for this period are locked." | Ask the controller to release the lock. |
| MCR-E-008 | DUPLICATE | A rate already exists for the pair, type, and date. | "A rate for this pair and date already exists." | Supersede the existing rate instead of adding one. |
| MCR-E-009 | POLICY | The rate type is not allowed for this purpose or this currency kind. | "This rate type cannot be used for this purpose." | Use the rate type mapped to the purpose. |
| MCR-E-010 | VALIDATION | The rate is zero, negative, inverted, or beyond the allowed precision. | "The exchange rate is not valid." | Correct the rate and direction. |
| MCR-E-011 | VALIDATION | An import line cannot be parsed or violates the feed contract. | "This rate line could not be read." | Correct the line or exclude it and re-import. |
| MCR-E-012 | VALIDATION | The batch checksum, count, or duplicate control fails. | "The rate file is incomplete or has already been imported." | Re-obtain the file and verify its control totals. |
| MCR-E-013 | VALIDATION | A rate or derived rate deviates beyond tolerance. | "This rate differs too much from the previous rate." | Confirm the rate with the source or use the approved override. |
| MCR-E-014 | RATE | No direct, inverse, or triangulated path exists. | "No conversion path is available between these currencies." | Publish a direct rate or enable triangulation. |
| MCR-E-015 | VALIDATION | Required configuration is missing or invalid. | "The currency configuration is incomplete." | Complete the policy, mapping, or rule. |
| MCR-E-016 | POLICY | The item is not an eligible monetary item. | "This item cannot be revalued." | Remove it from scope or correct its monetary classification. |
| MCR-E-017 | POLICY | The run or record is in an invalid state or out of sequence. | "This action is not possible in the current state." | Reverse the later run or create the missing predecessor. |
| MCR-E-018 | PERIOD | The target period does not accept postings. | "The accounting period is closed for this posting." | Post to an open period or reopen with authority. |
| MCR-E-019 | PERIOD | The source period is not closed enough for translation. | "The source ledger period is still open." | Close or soft-close the source period first. |
| MCR-E-020 | RECONCILIATION | The source or translated trial balance does not balance, or the CTA line is missing. | "The trial balance does not balance." | Correct the trial balance or the translation setup. |
| MCR-E-021 | APPROVAL | An override, unlock, backdating, or restatement lacks authority. | "You are not authorised for this action." | Obtain controller approval or correct the request. |
| MCR-E-022 | APPROVAL | Segregation of duties is violated. | "The same person cannot enter and approve this item." | Ask another authorised approver. |
| MCR-E-023 | IMMUTABLE | The record or attribute is immutable after use. | "This value can no longer be changed." | Supersede the rate or reverse the run. |
| MCR-E-024 | DEPENDENCY | The rate source is unavailable or overdue. | "The rate source has not delivered today's rates." | Enter rates manually or retry the import. |
| MCR-E-025 | DEPENDENCY | Exposure data is missing, stale, or conflicts with a manual record. | "Exposure data is incomplete or inconsistent." | Refresh the feed or resolve the manual conflict. |

## 5. Algorithms

Algorithms are written in neutral pseudocode. Money arithmetic preserves currency; `ROUND` is
half-up to the stated precision unless the rule names another mode. Every algorithm states its
rounding points and error behavior.

### 5.1 MCR-ALG-001 — Select a rate with fallback

```text
ALGORITHM MCR-ALG-001 — Select a rate with fallback

INPUT:
  pair: {from_currency, to_currency}
  purpose: enum(DOCUMENT|TAX|PAYMENT|SETTLEMENT|REVALUATION|TRANSLATION_CLOSING|
               TRANSLATION_AVERAGE|TRANSLATION_EQUITY|BUDGET|FORECAST|STATISTICAL|EXPOSURE)
  conversion_date: date
  ledger_id: uuid
  contract_reference: string (optional)
  allow_stale_override: bool
  override_authority: actor (optional)
OUTPUT:
  selection: {rate_id, rate, effective_date, rate_type, path, stale, stale_override}
  trace: list<{step, candidate, outcome, reason}>

PRECONDITIONS:
  - both currencies are Active and effective on conversion_date
  - a rate type is mapped to purpose for ledger_id
  - the pair has a declared quotation convention

POSTCONDITIONS:
  - selection.rate is published and permitted for purpose
  - trace lists every attempted and rejected step
  - selection.stale = true only when the effective date is older than max_age_days

STEPS:
  1. LET rt := mapped rate type for (ledger_id, purpose)
  2. IF contract_reference is present THEN
       LET c := published contract rate for (pair, contract_reference) effective on or before
                conversion_date and not superseded
       IF c exists AND c.rate_type.family = CONTRACT THEN
         APPEND trace{step: 1, candidate: c, outcome: SELECTED, reason: "contract"}
         RETURN c
       ELSE APPEND trace{step: 1, outcome: SKIPPED, reason: "no effective contract"}
  3. FOR EACH source IN active sources ORDER BY priority ASC:
       LET exact := published rate for (pair, rt, conversion_date) from source
       IF exact exists THEN
         APPEND trace{step: 2, candidate: exact, outcome: SELECTED, reason: "exact date"}
         RETURN exact with stale = false
  4. FOR EACH source IN active sources ORDER BY priority ASC:
       LET prior := latest published rate for (pair, rt) with effective_date <= conversion_date
       IF prior exists AND (conversion_date − prior.effective_date) <= rt.max_age_days THEN
         APPEND trace{step: 3, candidate: prior, outcome: SELECTED, reason: "prior business day"}
         RETURN prior with stale = false
  5. LET inv := published rate for (to_currency, from_currency, rt) within the date window
     IF inv exists THEN
       LET derived := ROUND(1 ÷ inv.rate, 12)
       APPEND trace{step: 4, candidate: inv, outcome: SELECTED, reason: "inverse"}
       RETURN derived with path = INVERSE
  6. IF pair.triangulation_allowed AND a path to the functional currency and from it to the target
     exists THEN
       LET legs := conversion legs per MCR-ALG-002
       APPEND trace{step: 5, candidate: legs, outcome: SELECTED, reason: "triangulation"}
       RETURN triangulated selection with path = TRIANGULATED
  7. IF allow_stale_override AND override_authority is authorised THEN
       LET stale := latest published rate for (pair, rt) before conversion_date within the
                    override window
       IF stale exists THEN
         APPEND trace{step: 6, candidate: stale, outcome: SELECTED, reason: "approved stale override"}
         RETURN stale with stale = true, stale_override = true
  8. RAISE MCR-E-004 with pair, purpose, conversion_date, and trace

ERRORS:
  - MCR-E-004 when no eligible rate is found
  - MCR-E-005 when an override is required but not authorised
  - MCR-E-009 when the mapped rate type is not permitted for purpose
  - MCR-E-003 when either currency is inactive or not effective on the date

EXAMPLE:
  Convert EUR to USD on 2026-12-06 (a Sunday) for a DOCUMENT purpose. No rate exists for 2026-12-06;
  the latest published spot rate is for 2026-12-04, two days earlier, and the maximum age is three
  days. Trace: step 1 skipped (no contract); step 2 no exact date; step 3 selects 2026-12-04 with
  stale = false; the result records the two-day age. On 2026-12-10 the same rate would be six days
  old, step 3 rejects it, step 4 finds no inverse, step 5 finds no path, step 7 fails without an
  override, and the conversion raises MCR-E-004 with the full trace.
```

### 5.2 MCR-ALG-002 — Choose the conversion path

```text
ALGORITHM MCR-ALG-002 — Choose the conversion path

INPUT:
  from_currency, to_currency, functional_currency
  published pairs, triangulation_allowed
OUTPUT:
  legs: ordered list<{from_currency, to_currency, quotation, rate, rate_id}>
  final_rounding_currency

PRECONDITIONS:
  - from_currency <> to_currency
  - the functional currency of the ledger is known

POSTCONDITIONS:
  - legs is either empty for a same-currency conversion, one leg, or two legs
  - the last leg ends in to_currency

STEPS:
  1. IF from_currency = to_currency THEN RETURN legs = [], final_rounding_currency = to_currency
  2. IF a published rate exists for (from_currency, to_currency) on the date THEN
       RETURN one DIRECT leg
  3. IF a published rate exists for (to_currency, from_currency) on the date THEN
       RETURN one leg with quotation = INVERSE and rate = ROUND(1 ÷ published rate, 12)
  4. IF triangulation_allowed THEN
       LET leg1 := path from from_currency to functional_currency using steps 2 and 3
       LET leg2 := path from functional_currency to to_currency using steps 2 and 3
       IF leg1 exists AND leg2 exists THEN RETURN [leg1, leg2] with final rounding on to_currency
  5. RAISE MCR-E-014 with the currency pair and the functional currency

ERRORS:
  - MCR-E-014 when no path exists
  - MCR-E-010 when a published rate is invalid

EXAMPLE:
  10,000.00 GBP to JPY with a USD functional currency and no GBP/JPY pair: leg 1 GBP→USD at
  1.2700, leg 2 USD→JPY at 151.25, final rounding to JPY minor units. 10,000 × 1.2700 =
  12,700.00 USD; 12,700.00 × 151.25 = 1,920,875.00; result 1,920,875 JPY.
```

### 5.3 MCR-ALG-003 — Validate a rate import batch

```text
ALGORITHM MCR-ALG-003 — Validate a rate import batch

INPUT:
  source: RateSource
  rate_date: date
  declared_line_count: int
  declared_checksum: string
  lines: list<{from_currency, to_currency, rate, effective_date}>
  outlier_tolerance_percent: decimal
OUTPUT:
  batch: {status, accepted_count, rejected_count, duplicate_count}
  line_results: list<{line, validation_status, error_code}>

PRECONDITIONS:
  - source is Active
  - rate_date is not a future publication date

POSTCONDITIONS:
  - line_count = accepted_count + rejected_count
  - every invalid line names exactly one error
  - no rejected line creates a rate

STEPS:
  1. IF lines.count <> declared_line_count OR checksum(lines) <> declared_checksum THEN
       RAISE MCR-E-012 and set batch status = Rejected
  2. FOR EACH line IN lines:
       a. IF any field is missing or unparseable THEN mark Invalid with MCR-E-011; CONTINUE
       b. IF currency is unknown, inactive, or not effective on effective_date THEN
            mark Invalid with MCR-E-003; CONTINUE
       c. IF from_currency = to_currency OR rate <= 0 THEN mark Invalid with MCR-E-010; CONTINUE
       d. IF a published rate already exists for (pair, type, effective_date) THEN
            mark Duplicate with MCR-E-008; CONTINUE
       e. LET previous := latest published rate for the same pair and type before effective_date
          IF previous exists THEN
            LET variance := ABS((rate − previous.rate) ÷ previous.rate × 100)
            IF variance > outlier_tolerance_percent THEN
              mark Invalid with MCR-E-013; CONTINUE
       f. mark Valid and create the rate in Draft or Submitted per the type's approval policy
  3. SET accepted_count, rejected_count, duplicate_count
  4. IF rejected_count = 0 THEN status = Accepted
     ELSE IF accepted_count > 0 THEN status = PartiallyAccepted
     ELSE status = Rejected
  5. RETURN batch and line_results

ERRORS:
  - MCR-E-011, MCR-E-012, MCR-E-013, MCR-E-003, MCR-E-008, MCR-E-010

EXAMPLE:
  A batch of twelve EUR-based quotes contains eleven parseable lines and one malformed line. The
  batch is PartiallyAccepted with eleven rates and one rejected line (MCR-E-011). A later batch
  contains a EUR/USD rate of 1.2100 against a previous 1.0800, a variance of 12.04%; with a
  tolerance of 10% the line is rejected with MCR-E-013 while the remaining lines are accepted.
```

### 5.4 MCR-ALG-004 — Approve and publish rates

```text
ALGORITHM MCR-ALG-004 — Approve and publish rates

INPUT:
  object: ExchangeRate or RateImportBatch
  approver: actor with role and capability
  publication_time: datetime
OUTPUT:
  published_rates: list<ExchangeRate>
  events: list<evt.mcr.rate.published>
  approval_evidence: RateApproval

PRECONDITIONS:
  - object is Submitted, or Validated for a batch
  - rate type approval policy is known
POSTCONDITIONS:
  - every published rate has approval evidence unless the type exempts approval
  - a rate covered by an active lock is not published
  - a superseded rate points to its replacement and vice versa

STEPS:
  1. LET exempt := NOT object.rate_type.approval_required
  2. IF NOT exempt AND approver.actor_id = object.entered_by THEN RAISE MCR-E-022
  3. IF NOT exempt AND approver.role is not in the required approval roles THEN RAISE MCR-E-021
  4. FOR EACH rate IN object:
       a. IF an Active RateLock covers (pair, type, rate.effective_date) THEN RAISE MCR-E-007
       b. IF a Published rate exists for the same (pair, type, effective_date) THEN
            set the existing rate to Superseded and set rate.supersedes_rate_id
       c. IF rate.effective_date < today AND backdating exceeds the window AND no authority
          THEN RAISE MCR-E-021
       d. SET status = Published, published_at = publication_time
       e. APPEND RateApproval{step, required_role, decision: Approved, actor, decided_at}
       f. APPEND event evt.mcr.rate.published
  5. RETURN published_rates, events, approval_evidence

ERRORS:
  - MCR-E-022, MCR-E-021, MCR-E-007, MCR-E-017

EXAMPLE:
  Actor A enters a EUR/USD spot rate for 2026-12-07. Actor A attempts approval and is rejected with
  MCR-E-022. Actor B, the controller, approves; the rate is published and one event is emitted. A
  conversion dated 2026-12-07 uses the rate; a conversion dated 2026-12-06 does not, because
  publication never moves the effective date backwards.
```

### 5.5 MCR-ALG-005 — Calculate a revaluation run

```text
ALGORITHM MCR-ALG-005 — Calculate a revaluation run

INPUT:
  policy: RevaluationPolicy
  as_of_date: date
  rate_date: date
  population: list<OpenItemView>
  manual_items: list<manual monetary item> (when no feed exists)
OUTPUT:
  run: RevaluationRun in Calculated state
  items: list<RevaluationItem>
  totals: {total_gain, total_loss, net_amount} by currency and functional

PRECONDITIONS:
  - policy is Active and its account purposes resolve
  - a closing rate exists for every currency with an eligible item
POSTCONDITIONS:
  - every population item appears in items with either an adjustment or a skip reason
  - SUM(adjustment for posted items) = total_gain − total_loss
  - no journal exists while the run is Calculated

STEPS:
  1. LET population := supplied feed items UNION manual_items
  2. FOR EACH currency IN currencies(population):
       LET closing_rate := select(pair currency/functional, policy.rate_type, rate_date)
       IF closing_rate is missing OR stale without override THEN RAISE MCR-E-004
  3. FOR EACH item IN population:
       a. IF item.currency = functional OR item.monetary_class = NON_MONETARY
             OR item.status NOT IN (Open, PartiallySettled)
             OR item.account_class NOT IN policy.eligible_account_classes
             OR item.account_code IN policy.excluded_account_codes
          THEN APPEND item with skip_reason = INELIGIBLE; CONTINUE
       b. IF item.outstanding_amount = 0 THEN APPEND with skip_reason = ZERO_BALANCE; CONTINUE
       c. LET F := item.outstanding_amount
          LET C := closing_rate.rate
          LET A := item.last_revaluation_rate OR item.initial_rate
          LET P := item.functional_carrying_amount
          IF policy.method = CUMULATIVE THEN
            LET new_carrying := ROUND(F × C, minor(functional))
            LET adjustment := new_carrying − P
          ELSE
            LET adjustment := ROUND(F × (C − A), minor(functional))
            LET new_carrying := P + adjustment
          IF ABS(adjustment) < policy.threshold_amount THEN
            APPEND item with skip_reason = BELOW_THRESHOLD; CONTINUE
          LET gain_loss := classify(direction, adjustment)
          APPEND RevaluationItem{F, P, A, C, new_carrying, adjustment, gain_loss}
  4. LET totals := SUM by currency and convert each currency total to functional at the closing rate
  5. SET run.status = Calculated, run.item_count, run.posted_item_count = 0
  6. RETURN run, items, totals

ERRORS:
  - MCR-E-004 when a closing rate is missing or stale
  - MCR-E-015 when the policy is incomplete
  - MCR-E-016 when the population was forced to include ineligible items

EXAMPLE:
  Items: an ACR item of 100,000.00 EUR at an initial rate of 1.1000 carried at 110,000.00 USD; an ACP
  item of 50,000.00 EUR at 1.1000 carried at 55,000.00 USD; an ACR item of 1,500,000 JPY at 0.006700
  carried at 10,050.00 USD. Closing rates are 1.1200 and 0.006800. The ACR EUR item gains 2,000.00;
  the ACP item loses 1,000.00; the JPY item gains 150.00. Total gain 2,150.00, total loss 1,000.00,
  net 1,150.00. An item with a 12.50 adjustment against a 25.00 threshold is skipped and reported.
```

### 5.6 MCR-ALG-006 — Reverse a revaluation run

```text
ALGORITHM MCR-ALG-006 — Reverse a revaluation run

INPUT:
  run: RevaluationRun in Posted or PartiallyPosted
  reversal_date: date
  reason: string
  approver: actor
OUTPUT:
  reversal_run: RevaluationRun with status Reversed
  journals: list<reversal journal>
  event: evt.mcr.revaluation.reversed

PRECONDITIONS:
  - run.reversed_by_run_id IS NULL
  - the reversal period accepts postings or an adjustment authority is recorded
POSTCONDITIONS:
  - every accepted journal of the original run has a mirror journal
  - the original run is Reversed and points to the reversal run
  - the revalued accounts return to their pre-run carrying amounts

STEPS:
  1. IF run.status NOT IN (Posted, PartiallyPosted) THEN RAISE MCR-E-017
  2. IF run.reversed_by_run_id IS NOT NULL THEN RAISE MCR-E-017
  3. LET target_period := period for reversal_date
     IF target_period.status NOT IN (Open, SoftClosed with authority) THEN RAISE MCR-E-018
  4. FOR EACH journal IN run.journal_ids WHERE status = Posted:
       LET mirror := copy of journal lines with debit and credit exchanged, account, currency,
                     dimensions, and memo retained, reversing_journal_id = journal.journal_id
       submit mirror with source_event_id = run.run_id + ":REV:" + journal.sequence
  5. CREATE reversal_run with reverses_run_id = run.run_id, status = Reversed
  6. SET run.status = Reversed, run.reversed_by_run_id = reversal_run.run_id
  7. FOR EACH item IN run items: set effective carrying = prior_carrying_functional
  8. PUBLISH evt.mcr.revaluation.reversed
  9. RETURN reversal_run, journals, event

ERRORS:
  - MCR-E-017 when the run is not posted, is already reversed, or a reversal of a reversal is attempted
  - MCR-E-018 when the reversal period is closed without adjustment authority
  - MCR-E-022 when the approver calculated the original run and segregation applies

EXAMPLE:
  A posted run contains a journal with a debit of 2,000.00 USD to the receivable account and a credit
  of 2,000.00 USD to the unrealized gain account. Reversal posts a debit of 2,000.00 USD to the gain
  account and a credit of 2,000.00 USD to the receivable account. The receivable returns to
  110,000.00 USD and the reversal references the original journal.
```

### 5.7 MCR-ALG-007 — Apply the realized-FX method on settlement

```text
ALGORITHM MCR-ALG-007 — Apply the realized-FX method on settlement
METHOD ID: MCR-RFX-1, VERSION 1.0.0

INPUT:
  settled_foreign: decimal
  settlement_rate: rate
  direction: enum(ASSET|LIABILITY)
  item: {outstanding_foreign, carrying_functional, initial_rate, applied_rate}
OUTPUT:
  realized: money
  gain_loss: enum(GAIN|LOSS|NONE)
  remaining_carrying: money
  method_version: "MCR-RFX-1/1.0.0"

PRECONDITIONS:
  - 0 < settled_foreign <= item.outstanding_foreign
  - settlement_rate > 0 and applied_rate > 0
POSTCONDITIONS:
  - remaining_carrying = item.carrying_functional − carrying_released
  - realized equals the method expectation recorded by MCR-FR-041
  - the transaction module, not MCR, posts the result

STEPS:
  1. LET S := settled_foreign
     LET Rs := settlement_rate
     LET Ra := item.applied_rate OR item.initial_rate
  2. LET functional_settled := ROUND(S × Rs, minor(functional))
  3. IF S = item.outstanding_foreign THEN
       LET carrying_released := item.carrying_functional
     ELSE
       LET carrying_released := ROUND(S × Ra, minor(functional))
  4. IF direction = ASSET THEN
       LET realized := functional_settled − carrying_released
     ELSE
       LET realized := carrying_released − functional_settled
  5. LET gain_loss := GAIN IF realized > 0 ELSE LOSS IF realized < 0 ELSE NONE
  6. LET remaining_carrying := item.carrying_functional − carrying_released
  7. RETURN realized, gain_loss, remaining_carrying, "MCR-RFX-1/1.0.0"

ERRORS:
  - The owning module rejects an over-settlement before calling this method
  - The owning module rejects a missing applied rate and uses the initial rate only with a
    non-conformance report

EXAMPLE:
  A receivable of 100,000.00 EUR at an initial rate of 1.1000 is carried at 110,000.00 USD.
  40,000.00 EUR is settled at 1.1300. functional_settled = 45,200.00; carrying_released = 44,000.00;
  realized = +1,200.00 (gain); remaining carrying = 66,000.00.
  After a revaluation to 1.1200 the carrying amount is 112,000.00; the same settlement releases
  44,800.00 and realized is +400.00, with the remaining carrying 67,200.00.
```

### 5.8 MCR-ALG-008 — Translate a trial balance and post the CTA

```text
ALGORITHM MCR-ALG-008 — Translate a trial balance and post the CTA

INPUT:
  policy: TranslationPolicy
  source_ledger_id, period_id, as_of_date
  trial_balance: list<{account_code, account_class, net_balance, currency}>
OUTPUT:
  run: TranslationRun in Calculated or Posted state
  lines: list<TranslationLine>
  cta: money
  journal: translation journal request

PRECONDITIONS:
  - source period is Closed or SoftClosed
  - every account has a rate class
  - trial balance debits equal credits
POSTCONDITIONS:
  - SUM(translated debits) = SUM(translated credits) including the CTA line
  - reserve closing = reserve opening + cta movement
  - no prior un-reversed run exists for the same source period

STEPS:
  1. IF source period.status NOT IN (Closed, SoftClosed) THEN RAISE MCR-E-019
  2. LET tb := extract trial balance; LET checksum := checksum(tb)
     IF SUM(debit balances) <> SUM(credit balances) THEN RAISE MCR-E-020
  3. IF a Posted translation for (source_ledger_id, period_id) exists and is not reversed
     THEN RAISE MCR-E-017
  4. FOR EACH account IN tb:
       LET rc := rate class for account
       LET rate := select(pair account.currency/functional, rc.rate_type, as_of_date)
       LET translated := ROUND(account.net_balance × rate, minor(target_currency))
       APPEND TranslationLine{account, rc, account.net_balance, rate, translated}
  5. LET debits := SUM(translated WHERE translated > 0)
     LET credits := SUM(−translated WHERE translated < 0)
     LET cta := debits − credits
     IF cta > 0 THEN append CTA credit line of cta
     ELSE IF cta < 0 THEN append CTA debit line of ABS(cta)
  6. LET prior := reserve.closing_balance for (target_ledger, target_currency)
     LET movement := cta − prior
  7. SET run.status = Calculated with totals, checksum, cta, prior, movement
  8. ON approval, post the journal; update TranslationReserve; set status Posted;
     PUBLISH evt.mcr.translation.completed
  9. RETURN run, lines, cta, journal

ERRORS:
  - MCR-E-019 when the source period is open
  - MCR-E-020 when the trial balance does not balance or the CTA line is missing
  - MCR-E-017 when a prior run for the period has not been reversed
  - MCR-E-015 when an account has no rate class

EXAMPLE:
  The trial balance in MCR-CALC-011 translates to 765,000.00 debits and 748,000.00 credits. The CTA
  is 17,000.00 credit; the journal is 765,000.00 debit against 765,000.00 credit. The reserve moves
  from 5,000.00 to 17,000.00, a movement of 12,000.00.
```

### 5.9 MCR-ALG-009 — Aggregate FX exposure

```text
ALGORITHM MCR-ALG-009 — Aggregate FX exposure

INPUT:
  legal_entity_id, as_of_date
  open_items: list<OpenItemView>
  ledger_balances: list<LedgerBalanceView>
  manual_exposure: FxExposure (optional)
  freshness_limit_days: int
OUTPUT:
  exposures: list<FxExposure> by currency
  total_functional: money

PRECONDITIONS:
  - at least one source exists for the entity
  - a rate exists for each foreign currency at as_of_date
POSTCONDITIONS:
  - every exposure record states its source, as-of date, and stale flag
  - positions are netted only within one legal entity
  - manual and feed records for the same scope are not merged silently

STEPS:
  1. IF feeds exist THEN LET base := aggregate open items and balances by currency
     ELSE IF manual_exposure exists THEN LET base := manual_exposure
     ELSE RAISE MCR-E-025
  2. FOR EACH currency IN base:
       LET recv := SUM(open items ASSET)
       LET pay := SUM(open items LIABILITY)
       LET bank := SUM(bank balances for currency)
       LET oa := SUM(other monetary assets)
       LET ol := SUM(other monetary liabilities)
       LET net := recv + bank + oa − pay − ol
       LET rate := select(pair currency/functional, EXPOSURE type, as_of_date)
       LET functional := ROUND(net × rate, minor(functional))
       LET stale := (as_of_date − latest input date) > freshness_limit_days
       APPEND FxExposure{currency, recv, pay, bank, oa, ol, net, functional, stale}
  3. IF a manual record and a feed cover the same (entity, currency, date)
     THEN RAISE MCR-E-025 and retain both for review
  4. SET total_functional := SUM(functional) and RETURN exposures

ERRORS:
  - MCR-E-025 when no source exists or sources conflict
  - MCR-E-004 when a rate is unavailable

EXAMPLE:
  EUR receivables 1,200,000, payables 800,000, bank 300,000, rate 1.0801. Net 700,000 EUR;
  functional 756,070.00 USD; the record is long and, when built from a feed dated the as-of date, is
  not stale.
```

## 6. End-to-End Processes

### 6.1 MCR-PROC-001 — Daily rate publication

- **Purpose:** Make an approved rate available to every consumer before the business day's
  transactions are priced.
- **Actors:** Rate Source Administrator, Currency Administrator, Financial Controller.
- **Trigger:** The source publication time is reached or a business day starts without a rate.
- **Inputs:** Source feed or manual entry, approval policy, lock status.
- **Steps:**
  1. Receive the feed or capture manual rates for currencies without a source.
  2. Validate the batch, resolve rejected lines, and report exceptions (MCR-ALG-003).
  3. Route rates requiring approval to the controller and record the decision (MCR-ALG-004).
  4. Publish the approved rates from their effective date.
  5. Confirm that every active currency pair used by open documents has a rate within its age limit.
  6. Report stale and missing rates to treasury before the cut-off.
- **Outputs:** Published rates, `evt.mcr.rate.published`, import exception report, stale-rate report.
- **Controls:** Entry and approval by different actors; lock respected; source outage escalated.
- **Exceptions:** A late or missing feed uses manual rates with controller approval; a rejected
  outlier is investigated with the source before the rate is used.

### 6.2 MCR-PROC-002 — Month-end revaluation

- **Purpose:** Restate open monetary items at the closing rate and post the unrealized result before
  period close.
- **Actors:** Accountant, Treasury Analyst, Financial Controller.
- **Trigger:** Period end, or an earlier date required by group reporting.
- **Inputs:** Active policy, closing rates, open-item feed or manual items, thresholds.
- **Steps:**
  1. Confirm that all subledger cut-offs for the period are complete.
  2. Select closing rates for every currency in scope and confirm they are approved and not stale.
  3. Calculate the run and review the preview, thresholds, skipped items, and overrides
     (MCR-ALG-005).
  4. Reconcile the preview to the general ledger control balances and to the prior run.
  5. Obtain approval where the policy requires it, then post the journals (MCR-FR-036).
  6. Publish applied rates to the owning transaction modules (MCR-FR-040).
  7. File the run report, journal references, and reconciliation evidence.
- **Outputs:** Posted revaluation journals, `evt.mcr.revaluation.completed`, applied-rate publication,
  run report.
- **Controls:** Calculation and approval separated; overrides approved; threshold changes approved;
  closed periods rejected.
- **Exceptions:** A missing rate blocks the run; a ledger rejection leaves the run `Failed` and the
  period cannot close until it is resolved or an approved adjustment is made.

### 6.3 MCR-PROC-003 — Period-end translation

- **Purpose:** Produce a balanced translated trial balance and post the cumulative translation
  adjustment for each reporting currency.
- **Actors:** Accountant, Financial Controller.
- **Trigger:** Statutory or group reporting timetable.
- **Inputs:** Translation policy, source trial balance, closing and average rates, prior reserve.
- **Steps:**
  1. Confirm the source period is closed or soft-closed and the trial balance is final.
  2. Extract the trial balance and verify the balance and the checksum (MCR-ALG-008).
  3. Calculate the translation and review the CTA and the reserve roll-forward.
  4. Reverse the prior run for the period if one exists, then post the new run (MCR-FR-046).
  5. Reconcile the reserve movement to the translated balance sheet and to the CTA report.
  6. Release the translated trial balance and CTA report to reporting.
- **Outputs:** Posted translation journal, `evt.mcr.translation.completed`, translated trial balance,
  CTA movement report.
- **Controls:** Prior run reversed before re-run; CTA must balance; comparative restatement approved.
- **Exceptions:** An unbalanced source trial balance blocks translation; an open source period blocks
  translation; a missing rate class blocks the run.

### 6.4 MCR-PROC-004 — Rate error correction

- **Purpose:** Correct a wrong rate without editing history and without leaving affected documents and
  runs inconsistent.
- **Actors:** Currency Administrator, Financial Controller, Accountant, Auditor.
- **Trigger:** A rate error is confirmed by the source, by reconciliation, or by audit.
- **Inputs:** Erroneous rate, corrected rate, affected-object inquiry, approval.
- **Steps:**
  1. Identify every conversion, document, revaluation item, translation line, and exposure that used
     the rate.
  2. Assess materiality and decide whether a retroactive adjustment is required.
  3. Publish the corrected rate by supersession with a reason and approval (MCR-FR-013).
  4. Notify the owners of affected documents and provide the affected-object list.
  5. For MCR's own posted runs, reverse and re-run with the corrected rate (MCR-FR-037, MCR-FR-046).
  6. Record the correction, the affected population, and the accounting effect in the audit trail.
  7. Disclose the correction in the period's FX reporting.
- **Outputs:** Superseding rate, affected-object report, corrected runs, disclosure note.
- **Controls:** Correction approval; no direct edit of posted journals; reversal evidence retained.
- **Exceptions:** A correction that would reopen a permanently closed period is escalated to the
  controller and handled through the adjustment period.

### 6.5 MCR-PROC-005 — Exposure and sensitivity review

- **Purpose:** Give treasury and business unit finance a current view of open currency positions and
  their sensitivity.
- **Actors:** Treasury Analyst, Business Unit Finance, Financial Controller.
- **Trigger:** Weekly treasury review, period end, or a significant rate movement.
- **Inputs:** Exposure feeds, manual exposure, rates, freshness limits.
- **Steps:**
  1. Build exposure from feeds or manual entries (MCR-ALG-009).
  2. Review stale inputs and resolve missing or conflicting data.
  3. Approve manual exposure records.
  4. Review net positions by currency, legal entity, and group view.
  5. Review the one-percent sensitivity and the realized/unrealized result for the period.
  6. Escalate unexplained movements and record treasury actions.
- **Outputs:** Approved exposure records, exposure report, sensitivity report, FX result summary.
- **Controls:** Manual exposure approved; stale data flagged; group netting only on request.
- **Exceptions:** A feed outage leaves the prior exposure superseded and reports the gap; a manual
  record conflicting with a feed is escalated before approval.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: none. Optional peers: General Ledger (GNL), Accounts Payable (ACP),
Accounts Receivable (ACR), Cash and Bank (CSB), Fixed Assets (FAS), Payroll (PYR), Post-Dated Cheques
(PDC), and external rate sources. Their contracts are defined in §7.2 and §7.3; degraded modes are
defined in §7.7; conformance scenarios are defined in §7.8. No requirement in this document depends
on reading another module's specification.

The ownership boundary is:

| Business data or decision | Owner | MCR relationship |
|---|---|---|
| Currency master, currency pairs, rate types, rate sources, exchange rates, rate locks | MCR | Owns and writes |
| Conversion results and rate snapshots used by documents | MCR (result), transaction module (document snapshot) | MCR produces; the consumer stores its snapshot |
| Rounding rules and residual policy | MCR | Owns and writes |
| Revaluation policy, revaluation runs and items, unrealized gain and loss | MCR | Owns, calculates, and posts |
| Translation policy, translation runs and lines, cumulative translation adjustment | MCR | Owns, calculates, and posts |
| FX exposure positions built from supplied balances or manual entry | MCR | Owns the position record; reads peer balances |
| Realized exchange differences on settlement | Transaction module that owns the document | MCR publishes the method and applied rates; MCR never posts realized differences |
| Supplier invoices, customer invoices, payments, receipts, payroll runs, asset entries, cheque entries | ACP, ACR, CSB, PYR, FAS, PDC | MCR reads references only; never writes |
| Journals, periods, charts of accounts, ledgers | GNL | MCR submits journals and reads period and account status; never writes ledger data |
| Open items and their outstanding amounts | ACP, ACR, CSB, FAS, PYR, PDC (each its own) | MCR reads and snapshots them for revaluation |
| Ledger balances and trial balances | GNL | MCR reads and snapshots them for translation |

The boundary works as follows:

1. **Realized differences belong to the transaction module.** When a foreign-currency receivable,
   payable, cheque, or bank item is settled, the module that owns the item calculates the realized
   difference using MCR's published method (`MCR-RFX-1`), posts it against its own accounts, and
   publishes the result. MCR reports but never posts that difference.
2. **Unrealized differences belong to MCR.** MCR revalues open monetary items at the closing rate,
   posts the unrealized gain or loss against the item's account and the configured gain or loss
   purpose, and publishes the applied rate so that a later settlement is measured from the revalued
   carrying amount.
3. **Translation belongs to MCR.** MCR translates a ledger's trial balance into a reporting ledger and
   posts the translated balances and the cumulative translation adjustment. GNL consolidates; MCR does
   not eliminate intercompany balances.
4. **No double posting.** A realized difference is posted once, by the transaction module. An
   unrealized difference is posted once, by MCR. A translation adjustment is posted once, by MCR. If a
   peer posts an MCR-owned journal or MCR posts a peer-owned realized journal, that is a conformance
   failure.
5. **No direct data writes.** MCR never changes an open item, a document, a bank balance, a payroll
   run, an asset record, or a cheque. It publishes results and accepts feeds through the contracts
   in this section.

### 7.2 Required Inbound Interfaces

**Required inbound interfaces: none.** MCR is fully usable without a peer module. The four interfaces
below are optional inbound requests that MCR provides to consumers or accepts from producers. Each is
classified **Optional**, has a defined degraded behavior in §7.7, and has conformance scenarios in
§7.8.

#### EXT-MCR-RATE-01 — Rate lookup and conversion service (v1.0.0)

- **Direction:** Inbound request (ACP, ACR, CSB, FAS, PYR, PDC, GNL → this module); responses return to the
  caller.
- **Dependency:** Optional. When absent, the consumer keeps its last known rates or operates in a
  single currency.
- **Owner:** MCR (defines rate policy and returns results). Consumers own their documents.
- **Purpose:** Give a transaction module a deterministic rate, converted amount, and evidence for one
  business purpose without duplicating rate policy.
- **Trigger:** The consumer prices, validates, or posts a foreign-currency amount.
- **Request:**

```json
{
  "request_id": "8f0c2a4e-5b7d-4c3e-9a10-2d6f7b8c9d01",
  "purpose": "DOCUMENT",
  "amount": {"amount": "2450.00", "currency": "EUR"},
  "to_currency": "USD",
  "requested_date": "2026-12-04",
  "rate_type": "SPOT_DAILY",
  "source_module": "ACP",
  "source_document_ref": "SI-2026-00421",
  "contract_reference": null,
  "allow_stale_override": false
}
```

- **Response:**

```json
{
  "request_id": "8f0c2a4e-5b7d-4c3e-9a10-2d6f7b8c9d01",
  "converted_amount": {"amount": "2646.25", "currency": "USD"},
  "rate_used": "1.0801",
  "rate_id": "3a7e9c11-4d2b-4f88-b6a1-0c5d9e2f7a33",
  "rate_effective_date": "2026-12-04",
  "rate_type": "SPOT_DAILY",
  "quotation_used": "DIRECT",
  "conversion_path": [
    {"from_currency": "EUR", "to_currency": "USD", "rate": "1.0801", "rate_id": "3a7e9c11-4d2b-4f88-b6a1-0c5d9e2f7a33"}
  ],
  "stale": false,
  "stale_override": false,
  "rounding": {"precision": 2, "mode": "HALF_UP", "difference": "0.005000"},
  "error_code": null
}
```

- **Success result:** A converted amount with rate identifier, effective date, direction, path,
  stale flag, and rounding.
- **Business errors:** MCR-E-004 no rate; MCR-E-005 stale; MCR-E-006 not approved; MCR-E-009 type not
  allowed; MCR-E-010 invalid rate; MCR-E-014 no path; MCR-E-003 currency inactive.
- **Idempotency:** `request_id` is unique per caller. Replaying the same request returns the same
  result and does not create a new rate or change a selection.
- **Timing:** Synchronous with the caller's pricing or validation step. If the response carries an
  error, the caller must not post the document with an invented rate.
- **Standalone stub:** A deterministic rate table returns `1.0801` for EUR/USD on `2026-12-04`,
  `1.0850` for EUR/USD on `2026-12-07`, and rejects every request outside the table with MCR-E-004.
  The stub is shipped with the module and is replaced by the real service at integration.
- **Data ownership:** MCR owns the rate and the selection; the caller may store the returned snapshot
  as business evidence. The caller must not assume that a later request returns the same rate.
- **Conformance scenarios:** MCR-CS-001, MCR-CS-002, MCR-CS-003 in §7.8.

#### EXT-MCR-EXP-01 — Open monetary item exposure feed (v1.0.0)

- **Direction:** Inbound feed (ACP, ACR, CSB, FAS, PYR, PDC, GNL → this module).
- **Dependency:** Optional. When absent, revaluation items are entered manually and exposure is
  supplied manually.
- **Owner:** The module that owns the open item. MCR snapshots the feed.
- **Purpose:** Supply outstanding foreign-currency monetary items so that MCR can revalue them and
  build exposure without reading another module's data directly.
- **Trigger:** Before a revaluation run, and at least once per reporting period for exposure.
- **Request:**

```json
{
  "feed_id": "f4d1c0a2-8b3e-4a55-9c77-1e2f3a4b5c66",
  "owner_module": "ACR",
  "legal_entity_id": "0b7d3f2a-1c4e-4d5f-8a9b-6c1d2e3f4a50",
  "as_of_date": "2026-12-31",
  "item_count": 2,
  "items": [
    {
      "open_item_id": "9a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c44",
      "document_type": "CUSTOMER_INVOICE",
      "document_number": "CI-2026-01877",
      "partner_id": "7c8d9e0f-1a2b-4c3d-8e4f-5a6b7c8d9e00",
      "currency": "EUR",
      "outstanding_amount": "100000.00",
      "direction": "ASSET",
      "due_date": "2027-01-30",
      "status": "Open",
      "monetary_class": "MONETARY",
      "gl_account_code": "120100",
      "control_account_purpose": "AR_TRADE",
      "initial_rate": "1.100000000000",
      "initial_rate_date": "2026-11-15",
      "last_revaluation_rate": null,
      "last_revaluation_date": null,
      "functional_carrying_amount": "110000.00",
      "dimensions": {"cost_center": "CC-100", "profit_center": "PC-20"}
    },
    {
      "open_item_id": "1b2c3d4e-5f6a-4b7c-8d9e-0f1a2b3c4d55",
      "document_type": "CUSTOMER_INVOICE",
      "document_number": "CI-2026-01888",
      "partner_id": "8d9e0f1a-2b3c-4d4e-9f5a-6b7c8d9e0f11",
      "currency": "JPY",
      "outstanding_amount": "1500000",
      "direction": "ASSET",
      "due_date": "2027-01-15",
      "status": "Open",
      "monetary_class": "MONETARY",
      "gl_account_code": "120100",
      "control_account_purpose": "AR_TRADE",
      "initial_rate": "0.006700000000",
      "initial_rate_date": "2026-11-20",
      "last_revaluation_rate": null,
      "last_revaluation_date": null,
      "functional_carrying_amount": "10050.00",
      "dimensions": {"cost_center": "CC-210"}
    }
  ]
}
```

- **Response:**

```json
{
  "feed_id": "f4d1c0a2-8b3e-4a55-9c77-1e2f3a4b5c66",
  "accepted_count": 2,
  "rejected_count": 0,
  "duplicate_count": 0,
  "errors": []
}
```

- **Success result:** The feed is accepted, items are stored as a snapshot for the run, and counts are
  returned.
- **Business errors:** MCR-E-025 missing or conflicting exposure data; MCR-E-017 feed for a period
  already revalued; MCR-E-016 ineligible item; MCR-E-003 currency inactive.
- **Idempotency:** `feed_id` plus `open_item_id` identifies an item. Replaying a feed does not create
  duplicate items and returns the original counts.
- **Timing:** Before the revaluation calculation. A feed received after the run is calculated does not
  alter that run; it is used by the next run.
- **Standalone stub:** A fixture feed containing the two items above for ACR and one payable item for
  ACP, used by the acceptance suite.
- **Data ownership:** The producer owns the item. MCR stores a read-only snapshot with the run and
  never changes the producer's outstanding amount, status, or rate.
- **Conformance scenarios:** MCR-CS-004, MCR-CS-005, MCR-CS-006 in §7.8.

#### EXT-MCR-BAL-01 — Ledger balance and trial-balance feed (v1.0.0)

- **Direction:** Inbound request (GNL → this module).
- **Dependency:** Optional. When absent, translation is calculation-only and revaluation of
  ledger-level balances is unavailable.
- **Owner:** GNL. MCR snapshots the extracted balances.
- **Purpose:** Supply the trial balance or account balances that MCR translates or revalues, together
  with the period status.
- **Trigger:** A translation or ledger-level revaluation run starts.
- **Request:**

```json
{
  "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "period_id": "2f3a4b5c-6d7e-4f80-9a1b-2c3d4e5f6a70",
  "as_of_date": "2026-12-31",
  "account_scope": "ALL",
  "include_zero_balances": false
}
```

- **Response:**

```json
{
  "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "period_status": "Closed",
  "functional_currency": "EUR",
  "checksum": "5c1f0d9e7b3a2c4d6e8f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d",
  "balances": [
    {"account_code": "100100", "account_class": "ASSET", "currency": "EUR", "net_balance": "100000.00"},
    {"account_code": "120100", "account_class": "ASSET", "currency": "EUR", "net_balance": "200000.00"},
    {"account_code": "130100", "account_class": "ASSET", "currency": "EUR", "net_balance": "150000.00"},
    {"account_code": "210100", "account_class": "LIABILITY", "currency": "EUR", "net_balance": "-120000.00"},
    {"account_code": "300100", "account_class": "EQUITY", "currency": "EUR", "net_balance": "-100000.00"},
    {"account_code": "310100", "account_class": "EQUITY", "currency": "EUR", "net_balance": "-80000.00"},
    {"account_code": "400100", "account_class": "REVENUE", "currency": "EUR", "net_balance": "-400000.00"},
    {"account_code": "500100", "account_class": "EXPENSE", "currency": "EUR", "net_balance": "250000.00"}
  ]
}
```

- **Success result:** A complete balance set with a checksum and the period status.
- **Business errors:** MCR-E-019 period not closed; MCR-E-020 unbalanced trial balance; MCR-E-024 feed
  unavailable; MCR-E-015 account class missing.
- **Idempotency:** `ledger_id` plus `period_id` plus `checksum` identifies an extraction; replaying the
  same extraction returns the same data and does not create a new snapshot.
- **Timing:** At the start of the run. A changed trial balance after extraction requires a new run.
- **Standalone stub:** A fixture trial balance matching the worked example in MCR-CALC-011, with a
  configurable period status so that the closed-period and unbalanced scenarios can be exercised.
- **Data ownership:** GNL owns the balances and period status. MCR stores a checksum and a read-only
  snapshot with the run.
- **Conformance scenarios:** MCR-CS-007, MCR-CS-008, MCR-CS-009 in §7.8.

#### EXT-MCR-SRC-01 — External rate source import (v1.0.0)

- **Direction:** Inbound feed (external rate provider → this module).
- **Dependency:** Optional. When absent, rates are entered manually and approved.
- **Owner:** The external provider publishes; MCR validates and publishes accepted rates.
- **Purpose:** Bring published market or central-bank rates into the rate table with control totals
  and validation evidence.
- **Trigger:** The provider's publication cycle, a scheduled retrieval, or a manual retry.
- **Request:**

```json
{
  "source_reference": "ECB-EUR-REFERENCE",
  "base_currency": "EUR",
  "rate_date": "2026-12-04",
  "published_at": "2026-12-04T16:00:00+01:00",
  "declared_line_count": 3,
  "declared_checksum": "9e1f2a3b4c5d6e7f8091a2b3c4d5e6f70819a2b3c4d5e6f708192a3b4c5d6e7f",
  "quotes": [
    {"from_currency": "EUR", "to_currency": "USD", "rate": "1.0801"},
    {"from_currency": "EUR", "to_currency": "JPY", "rate": "173.95"},
    {"from_currency": "EUR", "to_currency": "GBP", "rate": "0.83413"}
  ]
}
```

- **Response:**

```json
{
  "batch_id": "7d8e9f10-1a2b-4c3d-8e4f-5a6b7c8d9e01",
  "status": "Accepted",
  "accepted_count": 3,
  "rejected_count": 0,
  "duplicate_count": 0
}
```

- **Success result:** A validated batch; accepted quotes become rates in the approval workflow.
- **Business errors:** MCR-E-011 unparseable line; MCR-E-012 checksum or count mismatch; MCR-E-013
  outlier; MCR-E-024 source unavailable; MCR-E-008 duplicate rate.
- **Idempotency:** `source_reference` plus `rate_date` plus `declared_checksum` identifies a
  publication; a replay returns the original batch and creates no new rates.
- **Timing:** Before the business day's first conversion; a late feed is recorded with its receipt
  time and is visible to the stale-rate report.
- **Standalone stub:** A fixed three-line publication for `2026-12-04` matching the request above,
  plus a deliberately malformed variant for the rejection scenario.
- **Data ownership:** The provider owns the published values; MCR owns the accepted rate record and its
  approval evidence. MCR does not redistribute raw source files to consumers.
- **Conformance scenarios:** MCR-CS-010, MCR-CS-011, MCR-CS-012 in §7.8.

### 7.3 Provided Outbound Interfaces

#### EXT-MCR-GNL-01 — Post a revaluation or translation journal (v1.0.0)

- **Direction:** Outbound request (this module → GNL).
- **Dependency:** Optional. When absent, runs are calculation-only and journals are exported.
- **Owner:** GNL accepts, validates, and stores the journal. MCR owns the run and the journal request.
- **Purpose:** Record the accounting consequence of an approved revaluation or translation run.
- **Trigger:** Approval of a `Calculated` run, or an explicit post action on an approved run.
- **Request:** A `JournalEntry` per §7.6 with `source_module = MCR`, `entry_type` of `ADJUSTMENT` for
  revaluation or translation, or `REVERSAL` for a reversal of either.
- **Request example (abridged):**

```json
{
  "journal_id": "b1c2d3e4-f5a6-4b7c-8d9e-0f1a2b3c4d5e",
  "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "entry_type": "ADJUSTMENT",
  "posting_date": "2026-01-31",
  "document_date": "2026-01-31",
  "period_id": "2f3a4b5c-6d7e-4f80-9a1b-2c3d4e5f6a70",
  "source_module": "MCR",
  "source_document_type": "REVALUATION_RUN",
  "source_document_id": "5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a80",
  "source_event_id": "5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a80:J1",
  "description": "FX revaluation run REV-2026-01 cumulative",
  "transaction_currency": "USD",
  "lines": [
    {"line_no": 1, "account_code": "120100", "account_purpose": "AR_TRADE", "debit": "2000.00",
     "credit": "0.00", "currency": "USD", "transaction_amount": "2000.00", "exchange_rate": null,
     "dimensions": {"cost_center": "CC-100"}, "partner_id": "7c8d9e0f-1a2b-4c3d-8e4f-5a6b7c8d9e00",
     "tax_code": null, "memo": "Revaluation CI-2026-01877"},
    {"line_no": 2, "account_code": "790100", "account_purpose": "FX_GAIN_UNREALIZED", "debit": "0.00",
     "credit": "2000.00", "currency": "USD", "transaction_amount": "2000.00", "exchange_rate": null,
     "dimensions": {"cost_center": "CC-100"}, "partner_id": null, "tax_code": null,
     "memo": "Unrealized gain CI-2026-01877"}
  ],
  "reverses_journal_id": null,
  "status": "Submitted"
}
```

- **Success result:** `{ "journal_id": "...", "status": "Posted", "period_id": "...",
  "accepted_at": "2026-01-31T18:20:00+00:00" }`.
- **Business errors:** The ledger returns a rejection that MCR maps to MCR-E-018 period closed,
  MCR-E-015 invalid account or mapping, MCR-E-020 unbalanced journal, MCR-E-017 duplicate source event,
  MCR-E-024 ledger unavailable.
- **Idempotency:** `source_event_id` is unique per ledger. A replay returns the original journal and
  posts nothing new. MCR generates it deterministically as `run_id + ":J" + sequence`.
- **Timing:** After approval and before the run is reported as posted. If the ledger rejects, the run
  remains `Approved` or becomes `Failed`, and no partial posting is claimed.
- **Standalone stub:** Accepts any balanced journal whose accounts exist in a stub chart; stores it;
  returns a deterministic journal identifier; rejects duplicates, unbalanced journals, and closed
  periods. The stub exposes a switch to reject one journal of a multi-journal run so that the
  partial-posting scenario can be exercised.
- **Data ownership:** GNL owns the journal and its ledger effect. MCR stores the journal identifier and
  status against the run, and never edits a posted journal; corrections are reversal requests.
- **Conformance scenarios:** MCR-CS-013, MCR-CS-014, MCR-CS-015, MCR-CS-016 in §7.8.

#### EXT-MCR-SUB-01 — Publish revaluation results and the realized-FX method (v1.0.0)

- **Direction:** Outbound publication (this module → ACP, ACR, CSB, FAS, PYR, PDC).
- **Dependency:** Optional. When absent, consumers use the initial rate and the difference is reported
  as a non-conformance.
- **Owner:** MCR owns the publication; each consumer owns its open items and its realized result.
- **Purpose:** Give transaction modules the applied rate and carrying amount of each revalued item and
  the current realized-FX method version, so that settlement measures from the revalued carrying
  amount with a single deterministic method.
- **Trigger:** Successful posting of a revaluation run, or a method version change.
- **Request:**

```json
{
  "run_id": "5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a80",
  "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "as_of_date": "2026-01-31",
  "method_id": "MCR-RFX-1",
  "method_version": "1.0.0",
  "items": [
    {
      "source_module": "ACR",
      "open_item_id": "9a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c44",
      "applied_rate": "1.120000000000",
      "carrying_amount": {"amount": "112000.00", "currency": "USD"},
      "applied_at": "2026-01-31T18:20:00+00:00"
    }
  ]
}
```

- **Success result:** `{ "run_id": "...", "accepted_count": 1, "rejected_count": 0, "errors": [] }`.
- **Business errors:** MCR-E-017 run not posted or item already applied at a later rate; MCR-E-025
  unknown item; MCR-E-016 item no longer open.
- **Idempotency:** `run_id` plus `open_item_id` identifies one application. Replay does not change the
  applied rate and returns the original result.
- **Timing:** Immediately after posting and before the next settlement is processed.
- **Standalone stub:** Stores the publication and exposes the applied rate through an inquiry; rejects
  a replay that would lower the applied rate of an item.
- **Data ownership:** MCR owns the applied rate; the consumer stores it on its own open item as
  `last_revaluation_rate` and `last_revaluation_date`. The consumer must not change MCR's run.
- **Conformance scenarios:** MCR-CS-017, MCR-CS-018, MCR-CS-019 in §7.8.

### 7.4 Published Events

Events are business facts in the past tense. They are versioned, ordered per key, and idempotent by
`event_id`. Consumers must tolerate unknown optional fields.

| Event | Trigger | Ordering key | Idempotency key | Primary consumers |
|---|---|---|---|---|
| `evt.mcr.rate.published` | A rate becomes available from its effective date | `from_currency + to_currency + rate_type` | `rate_id` | ACP, ACR, CSB, FAS, PYR, PDC, GNL |
| `evt.mcr.rate.superseded` | A published rate is superseded or withdrawn | `from_currency + to_currency + rate_type` | `rate_id + replacement_rate_id` | ACP, ACR, CSB, FAS, PYR, PDC, GNL |
| `evt.mcr.rate.locked` | A rate lock becomes active or is released | `ledger_id + scope_value` | `lock_id + status` | ACP, ACR, CSB, GNL |
| `evt.mcr.currency.status_changed` | A currency is activated, deactivated, or retired | `currency_code` | `currency_code + effective_date + status` | ACP, ACR, CSB, FAS, PYR, PDC, GNL |
| `evt.mcr.revaluation.completed` | A revaluation run is posted | `ledger_id` | `run_id` | GNL, ACP, ACR, CSB |
| `evt.mcr.revaluation.reversed` | A revaluation run is reversed | `ledger_id` | `run_id + reversal_run_id` | GNL, ACP, ACR, CSB |
| `evt.mcr.translation.completed` | A translation run is posted | `target_ledger_id` | `run_id` | GNL, reporting |
| `evt.mcr.translation.reversed` | A translation run is reversed | `target_ledger_id` | `run_id + reversal_run_id` | GNL, reporting |

#### evt.mcr.rate.published (v1.0.0)

```json
{
  "event": "evt.mcr.rate.published",
  "version": "1.0.0",
  "trigger": "Rate published and effective",
  "key": "EUR/USD/SPOT_DAILY",
  "payload": {
    "rate_id": "3a7e9c11-4d2b-4f88-b6a1-0c5d9e2f7a33",
    "from_currency": "EUR",
    "to_currency": "USD",
    "rate_type": "SPOT_DAILY",
    "effective_date": "2026-12-04",
    "rate": "1.0801",
    "quotation": "DIRECT",
    "source_id": "1f2a3b4c-5d6e-4f70-8a1b-2c3d4e5f6a70",
    "approved_by": "4b5c6d7e-8f90-4a1b-8c2d-3e4f5a6b7c80",
    "published_at": "2026-12-04T16:05:00+00:00",
    "supersedes_rate_id": null
  }
}
```

Consumers cache the rate by pair and type and use the latest effective date not later than their
business date. A duplicate `rate_id` is ignored.

#### evt.mcr.rate.superseded (v1.0.0)

```json
{
  "event": "evt.mcr.rate.superseded",
  "version": "1.0.0",
  "trigger": "Published rate corrected or withdrawn",
  "key": "EUR/USD/SPOT_DAILY",
  "payload": {
    "rate_id": "3a7e9c11-4d2b-4f88-b6a1-0c5d9e2f7a33",
    "replacement_rate_id": "8c9d0e1f-2a3b-4c4d-8e5f-6a7b8c9d0e22",
    "action": "SUPERSEDED",
    "effective_date": "2026-12-04",
    "reason": "Source correction: EUR/USD was 1.0801, published as 1.0800",
    "superseded_at": "2026-12-05T09:10:00+00:00"
  }
}
```

Consumers must not retroactively change posted documents. They record the event and apply the
replacement only to unposted work.

#### evt.mcr.rate.locked (v1.0.0)

```json
{
  "event": "evt.mcr.rate.locked",
  "version": "1.0.0",
  "trigger": "Rate lock activated or released",
  "key": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f/GLOBAL",
  "payload": {
    "lock_id": "6d7e8f90-1a2b-4c3d-8e4f-5a6b7c8d9e01",
    "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
    "scope_type": "GLOBAL",
    "scope_value": null,
    "from_date": "2026-12-01",
    "to_date": "2026-12-31",
    "status": "Active",
    "reason": "December 2026 close",
    "occurred_at": "2026-12-31T20:00:00+00:00"
  }
}
```

#### evt.mcr.currency.status_changed (v1.0.0)

```json
{
  "event": "evt.mcr.currency.status_changed",
  "version": "1.0.0",
  "trigger": "Currency status changed",
  "key": "TRY",
  "payload": {
    "currency_code": "TRY",
    "from_status": "Active",
    "to_status": "Inactive",
    "effective_date": "2027-01-01",
    "reason": "Currency withdrawn from operational use",
    "changed_at": "2026-12-15T11:30:00+00:00"
  }
}
```

#### evt.mcr.revaluation.completed (v1.0.0)

```json
{
  "event": "evt.mcr.revaluation.completed",
  "version": "1.0.0",
  "trigger": "Revaluation run posted",
  "key": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "payload": {
    "run_id": "5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a80",
    "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
    "as_of_date": "2026-01-31",
    "method": "CUMULATIVE",
    "journal_ids": ["b1c2d3e4-f5a6-4b7c-8d9e-0f1a2b3c4d5e"],
    "total_gain": {"amount": "2150.00", "currency": "USD"},
    "total_loss": {"amount": "1000.00", "currency": "USD"},
    "net_amount": {"amount": "1150.00", "currency": "USD"},
    "currency_totals": [
      {"currency": "EUR", "net": "1000.00"},
      {"currency": "JPY", "net": "150.00"}
    ],
    "posted_at": "2026-01-31T18:20:00+00:00"
  }
}
```

#### evt.mcr.revaluation.reversed (v1.0.0)

```json
{
  "event": "evt.mcr.revaluation.reversed",
  "version": "1.0.0",
  "trigger": "Revaluation run reversed",
  "key": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
  "payload": {
    "run_id": "5e6f7a8b-9c0d-4e1f-8a2b-3c4d5e6f7a80",
    "reversal_run_id": "a9b8c7d6-e5f4-4a3b-8c2d-1e0f9a8b7c66",
    "ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
    "reversal_journal_ids": ["d4e5f6a7-b8c9-4d0e-8f1a-2b3c4d5e6f70"],
    "reason": "Closing rate corrected after source revision",
    "reversed_at": "2026-02-01T10:15:00+00:00"
  }
}
```

#### evt.mcr.translation.completed (v1.0.0)

```json
{
  "event": "evt.mcr.translation.completed",
  "version": "1.0.0",
  "trigger": "Translation run posted",
  "key": "e5f6a7b8-c9d0-4e1f-8a2b-3c4d5e6f7a80",
  "payload": {
    "run_id": "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c44",
    "source_ledger_id": "c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f",
    "target_ledger_id": "e5f6a7b8-c9d0-4e1f-8a2b-3c4d5e6f7a80",
    "target_currency": "USD",
    "as_of_date": "2026-12-31",
    "cta_amount": {"amount": "17000.00", "currency": "USD"},
    "cta_direction": "CREDIT",
    "journal_ids": ["f1a2b3c4-d5e6-4f70-8a1b-2c3d4e5f6a70"],
    "posted_at": "2027-01-05T14:00:00+00:00"
  }
}
```

#### evt.mcr.translation.reversed (v1.0.0)

```json
{
  "event": "evt.mcr.translation.reversed",
  "version": "1.0.0",
  "trigger": "Translation run reversed",
  "key": "e5f6a7b8-c9d0-4e1f-8a2b-3c4d5e6f7a80",
  "payload": {
    "run_id": "0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c44",
    "reversal_run_id": "1b2c3d4e-5f6a-4b7c-8d9e-0f1a2b3c4d55",
    "target_ledger_id": "e5f6a7b8-c9d0-4e1f-8a2b-3c4d5e6f7a80",
    "target_currency": "USD",
    "reversal_journal_ids": ["2c3d4e5f-6a7b-4c8d-8e9f-0a1b2c3d4e55"],
    "reason": "Re-run after closing rate correction",
    "reversed_at": "2027-01-06T09:00:00+00:00"
  }
}
```

### 7.5 Consumed Events

MCR consumes the following events when the producing peer exists. When a peer is absent, the
corresponding data is supplied manually or the function is unavailable as described in §7.7. All
consumed events are deduplicated by `event_id`; an event older than the last processed event for the
same ordering key is stored but does not regress current state.

| Event | Producer | MCR action | Duplicate behavior | Out-of-order behavior | Unknown or unmatched |
|---|---|---|---|---|---|
| `evt.acp.invoice.posted` | ACP | Refresh the supplier payable exposure for the legal entity and currency | Ignored by `event_id` | Applied with its posting date; the exposure as-of date never moves backwards | Logged; no exposure effect |
| `evt.acp.invoice.settled` | ACP | Record the realized result and method version; reduce the item's outstanding amount for reporting | Ignored by `event_id` | Applied with its settlement date; a later settlement does not overwrite an earlier one | Quarantined and reported; no blocking of later events |
| `evt.acr.invoice.posted` | ACR | Refresh the customer receivable exposure for the legal entity and currency | Ignored by `event_id` | Applied with its posting date; the exposure as-of date never moves backwards | Logged; no exposure effect |
| `evt.acr.receipt.applied` | ACR | Record the realized result and method version; reduce the item's outstanding amount for reporting | Ignored by `event_id` | Applied with its application date | Quarantined and reported |
| `evt.csb.payment.settled` | CSB | Refresh the bank balance exposure and the realized result reported for the payment | Ignored by `event_id` | Applied with its value date | Logged; no exposure effect |
| `evt.pdc.cheque.cleared` | PDC | Refresh the cheque clearing exposure and the realized result reported on clearance | Ignored by `event_id` | Applied with its clearing date | Logged; no exposure effect |
| `evt.gnl.period.status_changed` | GNL | Freeze or release rates for the period and block or allow postings into it | Ignored by `event_id` | The latest status by effective time wins; an older status is retained in audit | Logged; the manual freeze configuration remains in force |
| `evt.gnl.journal.reversed` | GNL | Detect that an MCR journal was reversed outside MCR and mark the run for review | Ignored by `event_id` | Processed with its reversal date; a reversal of a later journal does not un-reverse an earlier one | Logged; the run keeps its current status until reviewed |

Consumers of MCR events and producers of these events must treat a missing optional peer as a normal
operating mode, not as an error. The module records the last successful feed date per source and
reports an overdue feed as MCR-E-024.

### 7.6 General Ledger Posting Contract

MCR posts exactly two kinds of journal: **FX revaluation** (including its reversal) and **translation**
(including its reversal and comparative restatement). MCR does not post supplier invoices, customer
invoices, payments, receipts, payroll, depreciation, disposals, or cheque entries. Realized exchange
differences are posted by the transaction module that owns the settlement. Document and payment
conversions are services; they produce amounts and evidence, not journals.

#### 7.6.1 Journal schema

```json
{
  "journal_id": "uuid",
  "ledger_id": "uuid",
  "entry_type": "ADJUSTMENT",
  "posting_date": "2026-01-31",
  "document_date": "2026-01-31",
  "period_id": "uuid",
  "source_module": "MCR",
  "source_document_type": "REVALUATION_RUN",
  "source_document_id": "uuid",
  "source_event_id": "uuid:J1",
  "description": "FX revaluation run REV-2026-01 cumulative",
  "transaction_currency": "USD",
  "lines": [
    {
      "line_no": 1,
      "account_code": "120100",
      "account_purpose": "AR_TRADE",
      "debit": "2000.00",
      "credit": "0.00",
      "currency": "USD",
      "transaction_amount": "2000.00",
      "exchange_rate": null,
      "dimensions": {"cost_center": "CC-100"},
      "partner_id": "uuid",
      "tax_code": null,
      "memo": "Revaluation CI-2026-01877"
    }
  ],
  "reverses_journal_id": null,
  "status": "Submitted"
}
```

`entry_type` is `ADJUSTMENT` for revaluation or translation and `REVERSAL` for a reversal of either.
`source_document_type` is `REVALUATION_RUN` or `TRANSLATION_RUN` and distinguishes the process.
`transaction_currency` equals the ledger's functional currency for revaluation
and the target ledger's functional currency (the reporting currency) for translation. Each line's
`debit` and `credit` are already in that currency, so `exchange_rate` is `null`; the rate that
produced the amount is recorded on the run and item and is retrievable from the audit trail. Each line
is non-negative, exactly one of `debit` or `credit` is greater than zero, and the debit and credit
columns carry the same currency scale.

#### 7.6.2 Acceptance rules

1. Debits equal credits in the journal currency to the minor unit. MCR never submits an unbalanced
   journal and never relies on the ledger to add an implicit rounding line.
2. Every line carries an `account_purpose` that the ledger's configured mapping resolves to an active
   account. Source accounts supplied by a feed carry their own account code and, where available,
   their control account purpose.
3. `source_event_id` is unique per ledger. It is deterministic: `run_id` plus `":J"` plus the journal
   sequence within the run. A replay returns the original journal and posts nothing new.
4. The posting period is `Open`, or `SoftClosed` with adjustment authority. Otherwise the journal is
   rejected and the run records MCR-E-018.
5. A posted journal is immutable. Corrections are reversals.
6. A reversal mirrors every line, references `reverses_journal_id`, and is posted in the same period
   or the next open period according to the reversal-date rule.
7. Each line amount is rounded once to the journal currency minor units. Because each revaluation item
   produces a balanced pair of lines, and the translation CTA is the exact balancing amount, no
   implicit residual arises; an explicit `ROUNDING` line is used only where a policy requires
   presentation rounding (PT-MCR-09).
8. Dimension requirements are enforced per account. Revaluation lines inherit the dimensions of the
   revalued item; gain and loss lines inherit the same dimensions so that the result is analyzable by
   the same cost center or profit center.
9. For each control account, the sum of MCR's posted revaluation lines equals the sum of the item
   adjustments reported for that account in the run.
10. A journal rejected by the ledger leaves the affected run unposted. MCR stores the rejection, the
    rejected journal, and the error, and permits a corrected retry. A partially accepted multi-journal
    run is reported as `PartiallyPosted`; accepted journals are not withdrawn silently.

#### 7.6.3 Account purpose mapping

MCR posts to the following purposes. The actual account code is configuration per ledger and chart of
accounts; the purpose names are canonical.

| Purpose | Posted by MCR | Account class | Used in | Meaning |
|---|---|---|---|---|
| `FX_GAIN_UNREALIZED` | Yes | Revenue or other income | Revaluation | Unrealized gain from restating an open monetary item. |
| `FX_LOSS_UNREALIZED` | Yes | Expense or other expense | Revaluation | Unrealized loss from restating an open monetary item. |
| `TRANSLATION_RESERVE` | Yes | Equity | Translation | Cumulative translation adjustment (CTA). |
| `ROUNDING` | Yes, only for an explicit policy | Expense or clearing | Translation residual, cash rounding | Residual that cannot be assigned to an item. |
| `AR_TRADE` | Yes, as the source account supplied by ACR | Asset | Revaluation | Trade receivable control account revalued by MCR. |
| `AP_TRADE` | Yes, as the source account supplied by ACP | Liability | Revaluation | Trade payable control account revalued by MCR. |
| `BANK_MAIN` | Yes, when a foreign-currency bank balance is in scope | Asset | Revaluation | Foreign-currency bank balance revalued by MCR. |
| `INTERCOMPANY_RECEIVABLE` | Yes, when intercompany balances are in scope | Asset | Revaluation | Intercompany receivable revalued by MCR. |
| `INTERCOMPANY_PAYABLE` | Yes, when intercompany balances are in scope | Liability | Revaluation | Intercompany payable revalued by MCR. |
| `LOAN_RECEIVABLE` | Yes, when loans are in scope | Asset | Revaluation | Foreign-currency loan asset revalued by MCR. |
| `LOAN_PAYABLE` | Yes, when loans are in scope | Liability | Revaluation | Foreign-currency loan liability revalued by MCR. |
| `ACCRUED_LIABILITY` | Yes, when a monetary accrual is fixed in currency | Liability | Revaluation | Accrued liability revalued by MCR. |
| `FX_GAIN_REALIZED` | No | Revenue or other income | Settlement | Published for transaction modules; never posted by MCR. |
| `FX_LOSS_REALIZED` | No | Expense or other expense | Settlement | Published for transaction modules; never posted by MCR. |
| `RETAINED_EARNINGS` | Yes, as a translated account | Equity | Translation | Translated at its historical rate; not a gain or loss purpose. |
| `CURRENT_YEAR_RESULT` | Yes, as a translated account | Equity | Translation | Translated with the income statement result. |

#### 7.6.4 Posting templates

| ID | Business event | Debit | Credit | Amount basis | Dimensions | Timing |
|---|---|---|---|---|---|---|
| PT-MCR-01 | Asset revalued upward | Source account [source purpose] | `FX_GAIN_UNREALIZED` | Item adjustment | Item dimensions | Run posting date |
| PT-MCR-02 | Asset revalued downward | `FX_LOSS_UNREALIZED` | Source account [source purpose] | Item adjustment | Item dimensions | Run posting date |
| PT-MCR-03 | Liability revalued upward (loss) | `FX_LOSS_UNREALIZED` | Source account [source purpose] | Item adjustment | Item dimensions | Run posting date |
| PT-MCR-04 | Liability revalued downward (gain) | Source account [source purpose] | `FX_GAIN_UNREALIZED` | Item adjustment | Item dimensions | Run posting date |
| PT-MCR-05 | Revaluation reversed | Mirror of every original line | Mirror of every original line | Original line amount | Original dimensions | Reversal date |
| PT-MCR-06 | Translation of a balance | Translated debit-balance accounts | Translated credit-balance accounts | Translated amount per account | Translated dimensions | Target period end |
| PT-MCR-07 | Translation adjustment line | `TRANSLATION_RESERVE` when the CTA is a loss | `TRANSLATION_RESERVE` when the CTA is a gain | CTA amount | Target ledger only | With PT-MCR-06 |
| PT-MCR-08 | Comparative CTA restatement | Affected asset or liability accounts when the restated rate increases them | Affected accounts and `TRANSLATION_RESERVE` | Restatement difference | Original dimensions | Restatement date |
| PT-MCR-09 | Explicit rounding residual | `ROUNDING` | `ROUNDING` | Residual amount | Target ledger only | With the journal requiring it |
| PT-MCR-10 | Calculation-only outcome | — | — | — | — | No journal emitted |

Templates PT-MCR-06 and PT-MCR-07 are always one journal: the CTA line is the balancing line of the
translated trial balance. Template PT-MCR-08 applies only when a comparative period is restated under
MCR-FR-045.

#### 7.6.5 Period, reversal, and residual rules

- **Posting date.** A revaluation journal posts on the run's as-of date or the first open date of the
  target period when the as-of date falls on a non-business day, as configured. A translation journal
  posts on the target period end or the first open date thereafter.
- **Reversal date.** The reversal policy selects the same period, the next open period, or a specified
  date. A reversal into a `Closed` period requires adjustment authority.
- **Reversal of reversal.** MCR never reverses a reversal. A second correction requires a new run.
- **Out-of-sequence runs.** A run may not be posted for a date earlier than an already posted run for
  the same policy and ledger. The later run must be reversed first.
- **Residual.** Revaluation journals balance by construction because every item produces one debit and
  one credit of the same amount. Translation journals balance by construction because the CTA absorbs
  the difference. An explicit `ROUNDING` line is used only when the CTA is below the configured
  de-minimis and the policy requires it to be taken to rounding rather than to the reserve, or when a
  statutory presentation rounding is configured. In that case the journal still balances exactly.
- **Currency.** A revaluation journal contains lines in the ledger's functional currency only. A
  translation journal contains lines in the target ledger's functional currency only. Mixed-currency
  journals are rejected by MCR before submission.
- **Dimensions.** Source lines carry the dimensions of the revalued item. Gain and loss lines carry
  the same dimensions. Translation lines carry the dimensions of the translated balances when the
  target ledger uses them.

#### 7.6.6 Idempotency and rejection

- **Idempotency key.** `source_event_id` is deterministic per run and journal sequence. A retry after
  a timeout returns the original journal identifier and posts nothing.
- **All-or-nothing per journal.** If the ledger rejects a journal, none of its lines is posted. MCR
  records the journal, the rejection code, and the run status.
- **Multi-journal runs.** A run may produce one journal per currency. If one journal is accepted and
  another rejected, the run is `PartiallyPosted`, the accepted journals are referenced, and the
  rejected journal is retried only after correction. The run is never reported as fully posted.
- **No posting without approval.** Where the policy requires approval, the journal is not submitted
  before the approval is recorded. Where approval is not required, the policy exemption is recorded on
  the run.
- **Exported journals.** Without GNL, an approved run produces a journal export containing the same
  schema, one record per journal, marked `Exported` rather than `Posted`. The export is business
  evidence and is never treated as a ledger posting.

#### 7.6.7 Worked journal examples

**Example 1 — Cumulative revaluation of three items (run as of 2026-01-31, ledger currency USD).**
Items: ACR `100,000.00 EUR` at initial `1.1000`, closing `1.1200`, gain `2,000.00`; ACP `50,000.00 EUR`
at `1.1000`, closing `1.1200`, loss `1,000.00`; ACR `1,500,000 JPY` at `0.006700`, closing `0.006800`,
gain `150.00`.

| Line | Account | Purpose | Debit (USD) | Credit (USD) | Memo |
|---|---|---|---|---|---|
| 1 | 120100 | `AR_TRADE` | 2,000.00 | 0.00 | Revaluation CI-2026-01877 (EUR) |
| 2 | 790100 | `FX_GAIN_UNREALIZED` | 0.00 | 2,000.00 | Unrealized gain CI-2026-01877 |
| 3 | 690100 | `FX_LOSS_UNREALIZED` | 1,000.00 | 0.00 | Revaluation PI-2026-00412 (EUR) |
| 4 | 210100 | `AP_TRADE` | 0.00 | 1,000.00 | Unrealized loss PI-2026-00412 |
| 5 | 120100 | `AR_TRADE` | 150.00 | 0.00 | Revaluation CI-2026-01888 (JPY) |
| 6 | 790100 | `FX_GAIN_UNREALIZED` | 0.00 | 150.00 | Unrealized gain CI-2026-01888 |
| **Total** | | | **3,150.00** | **3,150.00** | Debits equal credits |

**Example 2 — Reversal of Example 1 (posted 2026-02-01, same ledger).** Every line is mirrored and
`reverses_journal_id` references Example 1.

| Line | Account | Purpose | Debit (USD) | Credit (USD) |
|---|---|---|---|---|
| 1 | 790100 | `FX_GAIN_UNREALIZED` | 2,000.00 | 0.00 |
| 2 | 120100 | `AR_TRADE` | 0.00 | 2,000.00 |
| 3 | 210100 | `AP_TRADE` | 1,000.00 | 0.00 |
| 4 | 690100 | `FX_LOSS_UNREALIZED` | 0.00 | 1,000.00 |
| 5 | 790100 | `FX_GAIN_UNREALIZED` | 150.00 | 0.00 |
| 6 | 120100 | `AR_TRADE` | 0.00 | 150.00 |
| **Total** | | | **3,150.00** | **3,150.00** |

**Example 3 — Second-period revaluation of the EUR receivable.** The item is carried at
`112,000.00 USD` with an applied rate of `1.1200`; the closing rate is `1.1150`; the new carrying
amount is `111,500.00 USD` and the adjustment is `-500.00`.

| Template | Line | Account | Purpose | Debit (USD) | Credit (USD) |
|---|---|---|---|---|---|
| PT-MCR-02 | 1 | 690100 | `FX_LOSS_UNREALIZED` | 500.00 | 0.00 |
| PT-MCR-02 | 2 | 120100 | `AR_TRADE` | 0.00 | 500.00 |
| **Total** | | | | **500.00** | **500.00** |

Under `REVERSE_AND_RERUN`, the February posting first reverses the January gain of `2,000.00`
(PT-MCR-05: debit `FX_GAIN_UNREALIZED` `2,000.00`, credit `AR_TRADE` `2,000.00`) and then posts the
catch-up to the new carrying amount: `111,500.00 − 110,000.00 = 1,500.00` (PT-MCR-01: debit
`AR_TRADE` `1,500.00`, credit `FX_GAIN_UNREALIZED` `1,500.00`). Each journal balances, and the net
February effect is the same `-500.00` as under `CARRY_FORWARD`.

**Example 4 — Translation journal for the trial balance in MCR-CALC-011 (source EUR, target USD).**

| Line | Account | Account name | Debit (USD) | Credit (USD) | Rate class |
|---|---|---|---|---|---|
| 1 | 100100 | Cash | 110,000.00 | 0.00 | Closing `1.10` |
| 2 | 120100 | Receivables | 220,000.00 | 0.00 | Closing `1.10` |
| 3 | 130100 | Inventory | 165,000.00 | 0.00 | Closing `1.10` |
| 4 | 500100 | Expenses | 270,000.00 | 0.00 | Average `1.08` |
| 5 | 210100 | Payables | 0.00 | 132,000.00 | Closing `1.10` |
| 6 | 300100 | Share capital | 0.00 | 100,000.00 | Historical `1.00` |
| 7 | 310100 | Retained earnings | 0.00 | 84,000.00 | Historical `1.05` |
| 8 | 400100 | Revenue | 0.00 | 432,000.00 | Average `1.08` |
| 9 | 390100 | Translation reserve (`TRANSLATION_RESERVE`) | 0.00 | 17,000.00 | CTA, balancing line |
| **Total** | | | **765,000.00** | **765,000.00** | Debits equal credits |

**Example 5 — Comparative CTA restatement.** The prior closing rate is corrected from `1.1000` to
`1.1020` for a net asset position of `330,000 EUR`. Assets of `450,000 EUR` increase by `900.00`;
liabilities of `120,000 EUR` increase by `240.00`; the CTA increases by `660.00`.

| Line | Account | Account name | Debit (USD) | Credit (USD) |
|---|---|---|---|---|
| 1 | 100100 | Cash (`100,000 × 0.002`) | 200.00 | 0.00 |
| 2 | 120100 | Receivables (`200,000 × 0.002`) | 400.00 | 0.00 |
| 3 | 130100 | Inventory (`150,000 × 0.002`) | 300.00 | 0.00 |
| 4 | 210100 | Payables (`120,000 × 0.002`) | 0.00 | 240.00 |
| 5 | 390100 | Translation reserve (`TRANSLATION_RESERVE`) | 0.00 | 660.00 |
| **Total** | | | **900.00** | **900.00** |

**Example 6 — CTA below the de-minimis taken to rounding.** A simplified translation produces
translated debits of `100.40` and translated credits of `100.00`, a CTA of `0.40` credit, below the
`1.00` de-minimis. The policy posts the difference to `ROUNDING` instead of the reserve.

| Line | Account | Account name | Debit (USD) | Credit (USD) |
|---|---|---|---|---|
| 1 | 100100 | Cash | 100.40 | 0.00 |
| 2 | 400100 | Revenue | 0.00 | 100.00 |
| 3 | 790200 | Rounding (`ROUNDING`) | 0.00 | 0.40 |
| **Total** | | | **100.40** | **100.40** |

*The amounts are deliberately small so that the residual is visible. In a full run the same mechanism
applies: the CTA is the exact difference between the translated debit and credit totals, and a
sub-threshold or presentation-rounded CTA is taken to `ROUNDING` so the journal still balances.*

**Example 7 — No journal.** A previewed revaluation run, a calculation-only run without GNL, a document
conversion, a payment conversion, and a settled receivable produce no MCR journal. The first two remain
available for later posting or export; the last three produce evidence only.

### 7.7 Standalone and Degraded Modes

MCR has no Required peer. The module is fully usable as a currency and rate reference service, a
conversion service, and a revaluation and translation calculator. The table states, for each optional
peer, exactly what is lost and what remains.

| Optional peer | Capability lost when absent | Still works | Actor informed in business terms | Retained for later completion | Production allowed |
|---|---|---|---|---|---|
| GNL | Revaluation and translation journals cannot be posted to a ledger. | Every rate, conversion, revaluation, and translation calculation; journal export in the §7.6 schema. | The run is reported as `Calculated` with journals `Exported`, not `Posted`; the close checklist shows "journals not posted". | Runs, items, translated lines, CTA, and journals are retained and can be posted or re-run when GNL is available. | Yes, as calculation-only, with controller sign-off; posting is completed later. |
| ACP | Supplier payables are not supplied automatically; supplier realized results are not reported. | Receivables, bank, and manual items; all rate and conversion functions. | Exposure reports show supplier payables as "manually supplied" or missing; the ACP control account is excluded from the automated revaluation scope. | Manual payable items and their evidence are retained and can be replaced by a feed later. | Yes, for entities without ACP. |
| ACR | Customer receivables are not supplied automatically; customer realized results are not reported. | Payables, bank, and manual items; all rate and conversion functions. | Exposure reports show customer receivables as "manually supplied" or missing. | Manual receivable items are retained and can be replaced by a feed later. | Yes, for entities without ACR. |
| CSB | Foreign-currency bank balances are not available for revaluation; bank exposure is manual. | All other balances and every rate and conversion function. | Bank exposure is shown as manual and the bank accounts are excluded from the automated revaluation scope. | Manual bank balances are retained with their as-of dates. | Yes, for entities without CSB. |
| FAS | No asset-related exposure line. | Everything else; FAS assets at historical cost are non-monetary and would not be revalued in any case. | The asset class is shown as "out of scope: non-monetary". | Not applicable; no data is lost. | Yes. |
| PYR | No payroll-related foreign-currency exposure line. | Everything else. | Payroll exposure is shown as unavailable. | Not applicable; payroll rates are service requests, not stored balances. | Yes. |
| PDC | No cheque-clearing exposure line and no realized result from cheque clearance. | Everything else. | Cheque exposure is shown as unavailable and the clearing account is excluded from the automated scope. | Not applicable until PDC is present. | Yes. |
| External rate source | Automated import, source control totals, and outlier detection against a source. | Manual rate entry, approval, publication, locking, conversion, revaluation, and translation. | The stale-rate report shows "manual source" and the operator is prompted to enter and approve rates. | Manual rates are first-class rates and remain valid; they are not replaced when a source is added. | Yes; manual approved rates are a supported production mode. |

**Standalone without any financial module.** MCR remains a reference-data and calculation service:
currencies, pairs, rate types, sources, rates, approval, publication, locking, and the conversion
calculator all work. Revaluation and translation can be calculated from manually entered items and
balances and exported as journals. No journal is posted and no realized difference is posted. This
mode is production-allowed for treasury reference use and for entities whose books are kept
elsewhere.

**Stubs for acceptance.** Although no peer is Required, every interface in §7.2 and §7.3 has a stub so
that MCR and each consumer can be accepted independently. The stubs are business test doubles: a
deterministic rate table, an open-item fixture, a trial-balance fixture, a source publication fixture,
a journal ledger that validates balance and period, and a publication receiver that stores applied
rates. Stub behavior is stated in each interface block and exercised by §7.8.

**Switching modes.** When a peer is introduced, MCR starts consuming its feed from the next run; prior
manual records are retained and marked `MANUAL`. Manual records are not deleted, converted, or
silently superseded. When a peer is removed, MCR falls back to manual mode at the next run and reports
the switch.

### 7.8 Contract Test Scenarios

Every interface has at least one happy path, one business failure, and one replay or duplicate
scenario. A scenario passes when the stated business result is observable without inspecting internal
storage.

| ID | Interface | Scenario | Expected result |
|---|---|---|---|
| MCR-CS-001 | EXT-MCR-RATE-01 | Given a published EUR/USD spot rate of `1.0801` effective `2026-12-04`, when `2,450.00 EUR` is converted for a document dated `2026-12-04`, then the response is `2,646.25 USD` with rate id, effective date, `DIRECT` path, and `stale = false`. | Accepted; amount and evidence returned. |
| MCR-CS-002 | EXT-MCR-RATE-01 | Given the latest rate is `2026-12-04` and the maximum age is three days, when a conversion is requested for `2026-12-10` without an override, then the request fails. | Rejected with MCR-E-005; no amount returned. |
| MCR-CS-003 | EXT-MCR-RATE-01 | Given a completed request, when the identical `request_id` is submitted again, then the same result is returned. | Identical response; no new selection and no rate change. |
| MCR-CS-004 | EXT-MCR-EXP-01 | Given a feed with two open EUR and JPY receivables, when the feed is submitted, then both items are accepted and counted. | Accepted; `accepted_count = 2`, `rejected_count = 0`. |
| MCR-CS-005 | EXT-MCR-EXP-01 | Given a manual exposure and a feed covering the same legal entity, currency, and date with different amounts, when both are present, then the conflict is reported. | Rejected or flagged with MCR-E-025; neither record is silently preferred. |
| MCR-CS-006 | EXT-MCR-EXP-01 | Given an accepted feed, when the same `feed_id` is replayed, then no duplicate item is created and the original counts are returned. | Idempotent; item set unchanged. |
| MCR-CS-007 | EXT-MCR-BAL-01 | Given a closed period and a balanced trial balance with eight accounts, when the feed is requested, then the balances and checksum are returned. | Accepted; checksum recorded on the run. |
| MCR-CS-008 | EXT-MCR-BAL-01 | Given a source period still `Open`, when translation requests the balances, then the request is refused. | Rejected with MCR-E-019; no translation lines. |
| MCR-CS-009 | EXT-MCR-BAL-01 | Given a trial balance whose debits and credits differ, when it is submitted, then it is refused. | Rejected with MCR-E-020; no lines are produced. |
| MCR-CS-010 | EXT-MCR-SRC-01 | Given a three-line EUR-based publication with a matching checksum, when imported, then three rates are created in the approval workflow. | Accepted; `accepted_count = 3`, batch status `Accepted`. |
| MCR-CS-011 | EXT-MCR-SRC-01 | Given a publication with one malformed line, when imported, then the other lines are accepted and the malformed line is rejected. | `PartiallyAccepted`; rejected line carries MCR-E-011. |
| MCR-CS-012 | EXT-MCR-SRC-01 | Given a publication whose checksum does not match its content, when imported, then nothing is created. | Batch `Rejected` with MCR-E-012; no rate records. |
| MCR-CS-013 | EXT-MCR-GNL-01 | Given an approved balanced revaluation journal for an open period, when posted, then the ledger accepts it once. | Journal `Posted`; run `Posted`; one `evt.mcr.revaluation.completed`. |
| MCR-CS-014 | EXT-MCR-GNL-01 | Given an accepted journal, when the same `source_event_id` is submitted again, then the original journal is returned. | Same journal id; no second posting; one event. |
| MCR-CS-015 | EXT-MCR-GNL-01 | Given a closed target period, when the journal is submitted, then it is rejected. | MCR-E-018; run `Failed`; no lines posted. |
| MCR-CS-016 | EXT-MCR-GNL-01 | Given a run with two currency journals where the ledger accepts one and rejects the other, when posting completes, then the accepted journal is recorded and the rejected one is reported. | Run `PartiallyPosted`; accepted journal referenced; rejected journal retryable. |
| MCR-CS-017 | EXT-MCR-SUB-01 | Given a posted run that revalues an item to `1.1200`, when the publication is delivered, then the consumer receives the applied rate and carrying amount. | Accepted; consumer stores `last_revaluation_rate = 1.1200`. |
| MCR-CS-018 | EXT-MCR-SUB-01 | Given an accepted publication, when the same run and item are replayed, then the applied rate is unchanged. | Idempotent; no business effect on replay. |
| MCR-CS-019 | EXT-MCR-SUB-01 | Given a run that failed posting, when publication is attempted, then nothing is delivered. | Rejected with MCR-E-017; consumer keeps its prior rate. |

## 8. Reports and Inquiries

Each report states the business question it answers, its grain, parameters, business columns, totals,
drill-down target, recipients, and reconciliation purpose. Layout is not specified.

#### MCR-RPT-001 — Currency master report

- **Business question:** Which currencies may be used, at what scale and rounding, and which are
  inactive or retired?
- **Grain:** One row per currency.
- **Parameters:** Status, currency kind, effective date.
- **Columns:** Code, numeric code, name, minor units, rounding mode, cash denomination and method,
  kind, effective from and to, status.
- **Totals:** Count by status and by kind.
- **Drill-down:** `Currency` record.
- **Recipients:** Currency Administrator, Auditor.
- **Reconciliation purpose:** Confirms that every currency used by a ledger, document, or rate exists
  and is active on the relevant date.

#### MCR-RPT-002 — Exchange rate table and history

- **Business question:** Which rate applied to a pair, type, and date, who approved it, and what
  replaced it?
- **Grain:** One row per rate record, including superseded and withdrawn records.
- **Parameters:** Pair, rate type, effective-date range, status, source.
- **Columns:** Effective date, from and to currency, type, rate, quotation, source, status, entrant,
  approver, published at, supersedes and superseded by.
- **Totals:** Count by status and type; minimum and maximum rate for the range.
- **Drill-down:** `ExchangeRate` with its `RateApproval` evidence.
- **Recipients:** Treasury, ACP, ACR, Auditor.
- **Reconciliation purpose:** Proves that every conversion date has a published rate or a documented
  exception, and that no published rate was overwritten.

#### MCR-RPT-003 — Rate change audit report

- **Business question:** What changed in currency and rate policy, by whom, when, and why?
- **Grain:** One row per audit event.
- **Parameters:** Date range, actor, pair, action, object type.
- **Columns:** Timestamp, actor, role, action, object, before value, after value, reason, approval
  reference.
- **Totals:** Count by action and actor.
- **Drill-down:** The audited rate, policy, lock, or run.
- **Recipients:** Financial Controller, Auditor.
- **Reconciliation purpose:** Confirms that every published rate has approval evidence and that no
  governed action is missing from the trail.

#### MCR-RPT-004 — Rate import exception report

- **Business question:** Which source lines were rejected or treated as duplicates, and why?
- **Grain:** One row per rejected or duplicate import line.
- **Parameters:** Source, rate date, batch, status.
- **Columns:** Batch, source, line number, raw currencies and rate, effective date, validation status,
  error, variance percent, suggested action.
- **Totals:** Line count, accepted, rejected, duplicate.
- **Drill-down:** `RateImportBatch` and `RateImportLine`.
- **Recipients:** Rate Source Administrator, Treasury.
- **Reconciliation purpose:** Confirms that the batch line count equals accepted plus rejected lines
  and that no rejected line became a rate.

#### MCR-RPT-005 — Stale and missing rate exceptions

- **Business question:** Which currency pairs have no fresh rate for the purposes and dates in use?
- **Grain:** One row per pair, rate type, and required date.
- **Parameters:** As-of date, maximum age, purpose, ledger scope.
- **Columns:** Pair, type, last effective date, age in days, maximum age, currencies affected, open
  documents or items affected, whether an override exists, responsible owner.
- **Totals:** Count by age band and by currency.
- **Drill-down:** `ExchangeRate`, `ConversionResult`, or open item.
- **Recipients:** Treasury, Financial Controller.
- **Reconciliation purpose:** Confirms that every active pair with open foreign-currency exposure has
  a rate within its age limit or a documented override.

#### MCR-RPT-006 — Conversion audit trail

- **Business question:** What rate and path produced a converted amount, and was it stale or
  overridden?
- **Grain:** One row per conversion request.
- **Parameters:** Date range, source module, purpose, currency, actor, stale flag.
- **Columns:** Request, timestamp, purpose, from and to currency, amount, converted amount, rate used,
  rate date, type, path, stale, override authority, source document reference.
- **Totals:** Count and converted amount by currency and purpose.
- **Drill-down:** `ConversionResult` and its rate.
- **Recipients:** Auditor, Financial Controller, Business Unit Finance.
- **Reconciliation purpose:** Confirms that every posted foreign-currency document has a traceable
  conversion and that stale overrides are exceptional and approved.

#### MCR-RPT-007 — Revaluation run report

- **Business question:** What did the revaluation change, item by item, and how does it reconcile to
  the journals?
- **Grain:** One row per revaluation item, with a run-level summary.
- **Parameters:** Run, ledger, method, as-of date, currency, include skipped items.
- **Columns:** Item, source document, currency, outstanding foreign amount, prior carrying amount,
  prior applied rate, closing rate, new carrying amount, adjustment, gain or loss, skip reason,
  override, journal and line reference.
- **Totals:** Total gain, total loss, net, items posted, items skipped, by currency and in functional
  currency.
- **Drill-down:** Journal line, source open item, rate used.
- **Recipients:** Accountant, Financial Controller, Auditor.
- **Reconciliation purpose:** The sum of item adjustments must equal the run totals and the posted
  journal lines per control account.

#### MCR-RPT-008 — Unrealized FX position and movement

- **Business question:** What unrealized position is recognized at the reporting date, and how did it
  move during the period?
- **Grain:** One row per ledger, currency, and account.
- **Parameters:** Period, ledger, currency, account.
- **Columns:** Opening unrealized balance, current-period adjustment, reversals, closing unrealized
  balance, gain account, loss account, last run.
- **Totals:** By currency and in functional currency.
- **Drill-down:** `RevaluationRun` and `RevaluationItem`.
- **Recipients:** Financial Controller, Treasury.
- **Reconciliation purpose:** Closing equals opening plus adjustments minus reversals, and the total
  ties to the movement on the unrealized gain and loss accounts.

#### MCR-RPT-009 — Revaluation reversal register

- **Business question:** Which revaluations were reversed, when, why, and by whom?
- **Grain:** One row per reversal run.
- **Parameters:** Period, ledger, currency, actor.
- **Columns:** Original run, reversal run, reversal date, reason, journals reversed, amount, approver,
  post-reversal carrying amount.
- **Totals:** Count and amount by period.
- **Drill-down:** Original and reversal journals.
- **Recipients:** Auditor, Financial Controller.
- **Reconciliation purpose:** Confirms that each reversal mirrors a posted run, that no run is reversed
  twice, and that no reversal of a reversal exists.

#### MCR-RPT-010 — Realized FX summary

- **Business question:** What realized exchange result did each transaction module report, and does it
  agree with the published method?
- **Grain:** One row per ledger, period, currency, and source module.
- **Parameters:** Period, ledger, currency, source module, method version.
- **Columns:** Realized gain, realized loss, net, event count, method version, expected amount,
  difference, non-conformance count.
- **Totals:** By currency and in functional currency.
- **Drill-down:** Settlement event, open item, reported realized amount.
- **Recipients:** Financial Controller, Treasury, Auditor.
- **Reconciliation purpose:** The summary must tie to the realized gain and loss accounts in the
  ledger and to the settlement events consumed from peers.

#### MCR-RPT-011 — Translated trial balance

- **Business question:** What does the source ledger's trial balance look like in the reporting
  currency, and which rate produced each line?
- **Grain:** One row per account per target ledger and period.
- **Parameters:** Source ledger, target ledger, period, reporting currency.
- **Columns:** Account, class, source balance, rate class, rate, rate date, translated amount, prior
  translated amount, movement.
- **Totals:** Total debits, total credits, CTA, and the balancing check.
- **Drill-down:** `TranslationLine`, rate, and journal line.
- **Recipients:** Group reporting, Financial Controller.
- **Reconciliation purpose:** The translated trial balance must balance after the CTA and agree with
  the translation journal.

#### MCR-RPT-012 — CTA movement report

- **Business question:** How did the cumulative translation adjustment move, and what caused the
  movement?
- **Grain:** One row per target ledger, target currency, and period.
- **Parameters:** Period, target ledger, currency.
- **Columns:** Opening CTA, current translation CTA, restatement, closing CTA, journal references,
  closing rate and average rate used.
- **Totals:** By currency and in the target currency.
- **Drill-down:** `TranslationRun`, `TranslationReserve`.
- **Recipients:** Group reporting, Financial Controller, Auditor.
- **Reconciliation purpose:** Closing equals opening plus movement plus restatement, and ties to the
  `TRANSLATION_RESERVE` account.

#### MCR-RPT-013 — FX exposure by currency

- **Business question:** What is the net open position by currency and legal entity, and what is it
  worth in the functional currency?
- **Grain:** One row per legal entity and currency, with a group view on request.
- **Parameters:** As-of date, legal entity, group view flag, currency.
- **Columns:** Receivables, payables, bank balances, other monetary assets and liabilities, net
  position, long or short, rate, functional amount, source, stale flag, approval.
- **Totals:** By currency and total functional amount.
- **Drill-down:** `FxExposure` and its contributing open items or balances.
- **Recipients:** Treasury, Business Unit Finance, Financial Controller.
- **Reconciliation purpose:** The component sum equals the net position and the functional amount
  equals the net position at the as-of rate; the components tie to subledger totals.

#### MCR-RPT-014 — FX sensitivity report

- **Business question:** What is the functional-currency effect of a rate movement on the open
  position?
- **Grain:** One row per currency.
- **Parameters:** As-of date, movement percentage (default one percent), legal entity or group.
- **Columns:** Net position, as-of rate, functional exposure, adverse effect, favourable effect,
  percentage of functional exposure.
- **Totals:** Sum of adverse and favourable effects.
- **Drill-down:** `FxExposure`.
- **Recipients:** Treasury, Chief Financial Officer.
- **Reconciliation purpose:** The sensitivity equals the functional exposure multiplied by the
  movement percentage, with the sign determined by long or short.

#### MCR-RPT-015 — Rounding differences report

- **Business question:** Where do rounding differences arise, how large are they, and do they
  reconcile to the residual account?
- **Grain:** One row per rounding difference record.
- **Parameters:** Period, currency, source, residual target, threshold.
- **Columns:** Date, source, reference, currency, unrounded amount, rounded amount, difference,
  residual target, rule.
- **Totals:** By currency and by target; net difference.
- **Drill-down:** Document, conversion result, or run.
- **Recipients:** Accountant, Auditor.
- **Reconciliation purpose:** The total must equal the movement on the `ROUNDING` account for the
  period.

#### MCR-RPT-016 — Rate lock and period freeze register

- **Business question:** Which periods and rates were frozen, by whom, and were any released?
- **Grain:** One row per lock or freeze event.
- **Parameters:** Period, ledger, status, scope.
- **Columns:** Scope type, scope value, from and to dates, reason, locked by, locked at, released by,
  released at, affected rate count, status.
- **Totals:** Count of active and released locks.
- **Drill-down:** `RateLock` and the affected rates.
- **Recipients:** Financial Controller, Auditor.
- **Reconciliation purpose:** Confirms that no rate inside an active lock was revised or withdrawn and
  that every release has an approval.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

The following capability pairs must not be held by the same actor for the same object. The module
enforces the constraint at the approval step and records every attempt.

| Capability pair | Conflict | Enforcement |
|---|---|---|
| Enter or import a rate / approve that rate | Self-approval of market data | MCR-E-022 |
| Calculate a revaluation run / approve that run | Self-approval of an unrealized result | MCR-E-022 |
| Request a revaluation override / approve that override | Self-approval of an exception | MCR-E-022 |
| Calculate a translation run / approve that run | Self-approval of a translation adjustment | MCR-E-022 |
| Enter a manual exposure / approve that exposure | Self-approval of a treasury position | MCR-E-022 |
| Request a retroactive rate correction / approve it | Self-approval of a correction to posted results | MCR-E-022 |
| Lock rates / release the same lock | Self-release of a control | MCR-E-022 |
| Change a currency definition / approve rates in that currency | Concentration of reference-data power | Reported as a policy exception |

### 9.2 Approval Matrix

| Object | Condition | Approver role | Dual control | Evidence retained |
|---|---|---|---|---|
| Exchange rate | Rate type requires approval | Financial Controller | No | `RateApproval` with actor, role, time, comment |
| Rate import batch | Rate type requires approval, or a line exceeds the outlier tolerance | Financial Controller | No | Batch approval and exception list |
| Manual or backdated rate | Backdating beyond the configured window | Financial Controller | No | Reason, authority, and affected dates |
| Rate lock release | Any release inside a closed period | Financial Controller | Yes for locks longer than 31 days | Lock record with release reason and approver |
| Revaluation run | Policy requires approval, or net adjustment exceeds the approval threshold | Financial Controller | No | Run approval, totals, journal references |
| Revaluation override | Any override | Financial Controller | No | Reason, evidence reference, original and overridden values |
| Translation run | Policy requires approval | Financial Controller | No | Run approval, CTA, checksum |
| Comparative restatement | Any restatement | Financial Controller | Yes | Restatement difference and disclosure |
| Manual exposure | Any manual exposure | Financial Controller | No | Components, evidence, as-of date |
| Retroactive rate correction | Any correction affecting posted results | Financial Controller | Yes | Affected-object list and correction note |

Delegation is permitted for an approver's role but does not remove a segregation conflict: a
delegated approver still cannot approve an object they entered or calculated (MCR-FR-055).

### 9.3 Audit Trail

The module retains immutable evidence of:

- Every rate record and every state change, with the before and after values, actor, role, time, and
  reason.
- Every approval and rejection, including the policy step, required role, and decision.
- Every conversion result used in a posted document, with the rate identifier, path, date, rounding,
  and stale or override flags.
- Every revaluation and translation run, its population, its rates, its calculation inputs and
  outputs, its journals, and its reversal.
- Every override, unlock, period reopen, and retroactive correction.
- Every event published and consumed, with its identifier and processing outcome.

Posted journals and run results are immutable. Audit records are visible to the Auditor and the
Financial Controller and are not editable by any actor, including administrators. Audit records are
retained for the period stated in §9.5.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| Revaluation run items versus posted journal lines per control account | Each run | Zero | Recalculate, or reverse and re-run; posted journals are never edited |
| Unrealized FX movement versus unrealized gain and loss accounts | Each period close | Zero | Investigate missing or duplicate run; correct by reversal and re-run |
| Translation trial balance versus translation journal | Each translation | Zero after CTA | Reject posting; correct source balances or rate classes |
| Translation reserve roll-forward | Each period close | Zero | Investigate unposted or duplicated run; adjust through a new run |
| Realized FX reported by transaction modules versus MCR expectation | Each period close | Zero, except reported non-conformance | Report the module and item; do not adjust MCR books |
| Rate table versus source publication | Each publication | Zero accepted-line variance | Investigate exception lines; re-import the corrected publication |
| Rounding differences versus `ROUNDING` account movement | Each period close | Zero | Identify unassigned residual; correct the rule or the document |
| Exposure components versus subledger totals | Each exposure date | Zero | Refresh the feed or correct the manual record; report the gap |

**Period-close sequence.** Subledgers cut off → closing rates confirmed and locked → revaluation
calculated, approved, and posted → applied rates published → translation calculated, approved, and
posted → GNL close. Revaluation must complete before translation so that translated balances include
the revalued carrying amounts. A period may be soft-closed for adjustments but not permanently closed
until the revaluation and translation reconciliations have zero unexplained differences.

**Reopen.** Reopening a closed period requires controller authority, a reason, and a re-run of the
affected revaluation or translation. Reopening does not restore earlier rates; it permits a new run
with a new as-of date and its own evidence.

### 9.5 Compliance and Retention

- **Accounting standards.** Translation and revaluation follow the configured framework, typically
  IAS 21 for IFRS reporters or ASC 830 for US GAAP reporters. The framework is configuration per
  legal entity, not a universal rule of this module.
- **Jurisdiction.** Statutory rate sources, prescribed rounding, and presentation-currency
  requirements are configured per jurisdiction and carry effective dates. They are not hard-coded.
- **Retention.** Rate history, approvals, conversion evidence, run reports, and journals are retained
  for ten years after the end of the fiscal year to which they relate, unless a longer local
  requirement applies. The retention period is configuration and is recorded with the jurisdiction.
- **Legal hold.** A legal hold suspends deletion for the named legal entity, period, or object. Holds
  are applied to all related rate, run, and journal evidence.
- **Audit access.** The Auditor has read-only access to all evidence for the retention period. Access
  to rate maintenance and run execution is limited to the roles named in §1.5.
- **No personal data.** The module does not process personal data beyond the actor identity recorded
  in audit evidence.

## 10. Configuration Parameters

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective timing |
|---|---|---|---|---|---|---|---|
| MCR-CFG-001 | Rate decimal precision | int | 12 | 6..12 | Module | Decimals retained and used when inverting or triangulating a rate. | Immediate |
| MCR-CFG-002 | Default rounding mode | enum | `HALF_UP` | `HALF_UP`, `HALF_EVEN`, `DOWN`, `UP` | Module | Rounding for currencies without an override. | Immediate |
| MCR-CFG-003 | Rate maximum age by type | object | Spot 3, average 35, historical unlimited, budget 400 days | 0..400 per type | Rate type | Staleness threshold used in rate selection. | Immediate |
| MCR-CFG-004 | CTA de-minimis | money | 1.00 | 0..1,000 | Target ledger | A CTA below this amount is taken to `ROUNDING` instead of the reserve. | Next run |
| MCR-CFG-005 | Rate approval required by type | bool by type | Spot, buying, selling, average, contract: yes; historical, budget: no | true, false | Rate type | Whether publication needs a second actor. | Immediate |
| MCR-CFG-006 | Rate source priority | list | Central bank first, then commercial bank, then market data | Ordered source list | Pair | Order in which sources are tried. | Immediate |
| MCR-CFG-007 | Import outlier tolerance | decimal (%) | 10 | 0..100 | Source | Maximum deviation from the previous rate before a line is rejected. | Immediate |
| MCR-CFG-008 | Rate backdating window | int (business days) | 5 | 0..30 | Module | How far back a manual rate may be dated without controller authority. | Immediate |
| MCR-CFG-009 | Round-trip tolerance | decimal (basis points) | 10 | 0..100 | Derived rates | Maximum deviation allowed when verifying a derived rate. | Immediate |
| MCR-CFG-010 | Triangulation allowed | bool | true | true, false | Ledger and pair | Whether conversions may route through the functional currency. | Immediate |
| MCR-CFG-011 | Default revaluation method | enum | `CUMULATIVE` | `CUMULATIVE`, `DIFFERENTIAL` | Ledger | Method applied to new policies. | New policy |
| MCR-CFG-012 | Revaluation threshold | money | 25.00 | 0..1,000,000 | Ledger | Per-item adjustment below which no posting is made. | Next run |
| MCR-CFG-013 | Revaluation reversal policy | enum | `REVERSE_AND_RERUN` | `CARRY_FORWARD`, `REVERSE_AND_RERUN`, `MANUAL_REVERSE` | Ledger | Whether the prior run is reversed before the next run. | Next run |
| MCR-CFG-014 | Revaluation approval required | bool | true | true, false | Ledger | Whether a calculated run needs controller approval. | Next run |
| MCR-CFG-015 | Revaluation auto-post | bool | false | true, false | Ledger | Whether an approved run posts without a further action. | Next run |
| MCR-CFG-016 | Translation average method | enum | `WEIGHTED` | `SIMPLE`, `WEIGHTED` | Translation policy | How the period average rate is calculated. | Next run |
| MCR-CFG-017 | Translation posting mode | enum | `FULL_RESTATEMENT` | `FULL_RESTATEMENT` | Translation policy | Whether a new run restates the whole trial balance. | Next run |
| MCR-CFG-018 | Rounding residual policy | enum | `LARGEST_LINE` | `LARGEST_LINE`, `LAST_LINE`, `ROUNDING_ACCOUNT` | Document type | Where a document or tax residual is assigned. | Next document |
| MCR-CFG-019 | Cash rounding method | enum | `NEAREST` | `NEAREST`, `UP`, `DOWN`, `NONE` | Currency | How cash amounts are rounded to the smallest denomination. | Immediate |
| MCR-CFG-020 | Exposure source mode | enum | `FEED` | `FEED`, `MANUAL`, `MIXED` | Legal entity | Whether exposure comes from peers, manual entry, or both. | Next exposure |

Configuration values that affect a run are snapshotted on the run so that a later change does not
alter a posted result. A change to a threshold, method, or policy takes effect for runs created after
the change and never retroactively.

## 11. Edge Cases and Error Handling

| Case | Business handling | Reference |
|---|---|---|
| Conversion date is a weekend or public holiday | The latest prior business-day rate is used within the maximum age; otherwise the conversion is rejected as stale. | MCR-CALC-005 |
| Leap day | Treated as a normal calendar day for rate age and a normal business day when it is one; no special rate rule. | MCR-CALC-005 |
| Period end falls on a non-business day | The run posts on the period-end date if the ledger permits, otherwise on the first open date of the next period as configured. | §7.6.5 |
| Rate equals 1 | Valid only for same-currency conversion; a cross-currency rate of exactly 1 is accepted but flagged for review. | MCR-CALC-002 |
| Amount rounds to zero | The zero result is returned with the rounded-away difference recorded; the document remains valid. | MCR-CALC-002 |
| Rate source publishes an inverted base | The pair convention is checked; an import that contradicts the declared convention is rejected rather than silently inverted. | MCR-FR-009 |
| Rate source publishes fewer digits than the configured precision | The available digits are used, the result records the precision, and the derived inverse is rounded to twelve places. | MCR-CALC-003 |
| Duplicate rate for pair, type, and date | The second record is rejected; a correction must supersede the first. | MCR-E-008 |
| Same-day rate revision after a document is posted | The posted document keeps its snapshot; the revised rate applies to later documents and any approved correction follows MCR-PROC-004. | MCR-BR-025 |
| Partial settlement with a cash discount | The discount is a transaction-module decision; MCR converts the settled amount and returns the carrying rates. | MCR-BR-028 |
| Settlement in a currency different from the item | Not supported; the item must be settled in its own currency. The owning module rejects it. | MCR-BR-028 |
| Currency deactivated with open items | Existing items remain revaluable and settleable; any rate older than the deactivation date is marked stale for review. | MCR-FR-002 |
| Zero-balance account in translation | Translated as zero; no line is emitted unless the policy requires zero lines. | MCR-CALC-011 |
| Trial balance has an account with no rate class | The run fails and names the account; no partial translation is produced. | MCR-E-015 |
| Translation CTA is a debit | The reserve is debited and the reserve balance may become negative; the movement report shows the loss. | MCR-CALC-011 |
| CTA below the de-minimis | Taken to `ROUNDING` so the journal balances and the reserve does not accumulate immaterial amounts. | MCR-CFG-004, §7.6.7 |
| Rounding residual exceeds one minor unit | The full residual is assigned to the configured target; the difference is reported and never discarded. | MCR-CALC-006 |
| Revaluation run out of sequence | Posting is refused until the later run is reversed. | MCR-E-017 |
| Reversal into a closed period | Refused unless adjustment authority is recorded. | MCR-E-018 |
| Ledger accepts one journal and rejects another | The run is `PartiallyPosted`; accepted journals are referenced, rejected ones retried after correction. | §7.6.6 |
| Peer event arrives twice | Deduplicated by `event_id`; no second business effect. | §7.5 |
| Peer event arrives out of order | Applied with its own business date; current state never moves backwards. | §7.5 |
| Manual exposure conflicts with a feed | Both records are retained and the conflict is reported; neither is silently preferred. | MCR-E-025 |
| Rate source is overdue | Manual rates are entered and approved; the source exception is reported. | MCR-E-024 |
| Currency is redenominated | Handled as a new currency with a fixed conversion and a deactivation of the old one; historical rates remain. | MCR-BR-005 |
| Hyperinflationary economy | Out of scope; the ledger's statutory process restates balances before MCR translation. | §1.4 |
| Posted journal is reversed outside MCR | MCR detects the GNL reversal event and marks the run for review; it does not silently re-post. | §7.5 |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

- **A-01:** Each ledger has one stable functional currency for the period being revalued or
  translated. A change of functional currency is treated as a new ledger configuration with its own
  evidence.
- **A-02:** Transaction modules can supply, for each open item, the currency, outstanding amount,
  initial rate, last applied rate, functional carrying amount, and the account and dimensions to
  which the item is posted. Without this, manual items are used.
- **A-03:** The general ledger accepts balanced journals in its functional currency with account
  purposes and returns a journal identifier and a status.
- **A-04:** Rate sources publish decimal values. Binary floating point is never used for money or
  rates, and a source that publishes an ambiguous or inverted convention is corrected at import, not
  silently reinterpreted.
- **A-05:** The business-day calendar used for rate fallback is the ledger's fiscal calendar combined
  with a configured holiday list. A missing holiday simply produces a one-day-later fallback.
- **A-06:** Revaluation applies to open items only. A settled item is not reopened by MCR; a
  transaction-module correction is handled by that module and reported to MCR.
- **A-07:** The organization uses ISO 4217 currency codes. Legacy currencies are configured
  explicitly and are not inferred from historical transactions.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| MCR-OQ-001 | Should MCR post revaluation to the subledger control account (as specified) or to a separate unrealized-FX adjustment account? | Affects how ACP/ACR reconcile their control accounts and whether the revalued carrying amount appears inside or beside the control balance. | Keep the control account as the default because it keeps the balance sheet consistent with the published applied rate; revisit if the ACP/ACR reconciliation policy requires a separate adjustment line. |
| MCR-OQ-002 | Are tax payable and tax receivable balances monetary items to be revalued? | Affects the revaluation population and the tax accounts. Treatment varies by jurisdiction and by whether the amount is fixed in currency. | Exclude tax balances by default; include them by legal-entity configuration where the jurisdiction treats them as monetary. |
| MCR-OQ-003 | Should retained earnings be translated at historical rates or rolled forward from the prior translated balance? | Changes the CTA and the equity presentation. | Use historical rates as the default; allow roll-forward as a policy option where group reporting requires it. |
| MCR-OQ-004 | Should translation post a full restated trial balance or only the CTA movement? | Full restatement produces larger journals but keeps the reporting ledger self-contained. | Keep full restatement as the only mode in this version; consider CTA-only posting if journal volume becomes a constraint. |
| MCR-OQ-005 | How should hyperinflationary economies be handled? | IAS 29 restatement is not specified and would change both the source balances and the rates. | Out of scope for this version; a separate statutory restatement step must complete before MCR translation. |
| MCR-OQ-006 | May a contract rate be used for revaluation when the contract covers only part of the exposure? | Could reduce the revalued population but complicates the applied-rate publication. | Do not use contract rates for revaluation; they are permitted for documents and payments only, as specified. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| # | Title | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| 1 | Euro foreign exchange reference rates | European Central Bank | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html | 2026-12-06 | Daily publication practice, EUR as the quotation base, publication around 16:00 CET, the example rates for 2026-12-04 (USD `1.0801`, JPY `173.95`, GBP `0.83413`), and the caution that reference rates are published for information and are not intended for transaction use. |
| 2 | IAS 21 The Effects of Changes in Foreign Exchange Rates | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-21-the-effects-of-changes-in-foreign-exchange-rates/ | 2026-12-06 | The distinction between functional and presentation currency, translation of foreign operations, recognition of exchange differences, and the 2023 amendments on lack of exchangeability. |
| 3 | Run foreign currency revaluation processes (Dynamics 365 Finance training) | Microsoft Learn | https://learn.microsoft.com/en-us/training/modules/configure-periodic-processes-dyn365-finance/04-run-foreign-currency-revaluation | 2026-12-06 | Revaluation methods (standard, minimum, invoice date), the distinction between the considered date and the rate date, posting profiles per module, reversal history, preview before posting, and the warning not to revalue control accounts twice. |
| 4 | Consolidated Exchange Rate Types | Oracle NetSuite Applications Suite | https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/section_N1405625.html | 2026-12-06 | Current, average, and historical rate types by account class, the cumulative translation adjustment line, and the observation that weighted average rates are affected by the timing of transactions. |

**Attempted but not used.** The SAP Help page on advanced foreign currency valuation returned no
readable content; the ISO 4217 page returned HTTP 403; the IAS Plus summary returned no readable
content. No claim in this specification relies on those pages. ISO 4217 is referenced by name as the
governing standard for currency codes and minor units; the code and minor-unit values used in
examples (USD 2, EUR 2, JPY 0, KWD 3, CHF 2, DEM 2) are the well-known standard values and were
cross-checked against the rate examples from source 1 and against arithmetic in this specification.

### 13.2 Derivation Notes

Statements marked **S** are informed by a source above; statements marked **D** are the project's own
business analysis and carry no third-party claim.

- **S:** Translation uses closing rates for assets and liabilities, average rates for income and
  expenses, and historical rates for equity, and the difference is a cumulative translation
  adjustment (sources 2 and 4).
- **S:** Revaluation compares the original and current rate for open transactions, can be run in
  more than one method, distinguishes the date of the balance from the date of the rate, keeps run
  history, and supports reversal (source 3).
- **S:** Central banks publish a daily reference rate against a declared base currency, and reference
  rates are not intended to be used directly as transaction rates (source 1).
- **S:** A functional currency is the currency of the primary economic environment; a presentation
  currency may differ and is chosen for reporting (source 2).
- **D:** The rate-selection hierarchy, its deterministic ordering, and the rule that a missing rate
  stops the process rather than falling back to an estimate.
- **D:** The division of ownership between realized differences (transaction module) and unrealized
  revaluation and translation (MCR), and the published `MCR-RFX-1` method with its carrying-rate basis
  and partial-settlement rule.
- **D:** The journal schema specializations for revaluation and translation, the account-purpose
  catalog, and all posting templates and worked journals.
- **D:** The revaluation thresholds, de-minimis CTA, reversal policies, and the rule that a new run
  must follow a reversal.
- **D:** The rate-lock, period-freeze, supersession, withdrawal, and retroactive-correction
  procedures.
- **D:** The exposure definitions, netting rules, and one-percent sensitivity.
- **D:** The rounding-residual policies and the residual-account treatment.
- **D:** The segregation-of-duties pairs and approval matrix.
- **D:** The error catalog, validation rules, state machines, and acceptance criteria.
- **D:** The specific numeric examples, which were computed and checked for debit-credit equality and
  arithmetic consistency.

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| MCR-FR-001 | Maintain the currency master | Must | 3.1 |
| MCR-FR-002 | Activate and deactivate a currency with effective dates | Must | 3.1 |
| MCR-FR-003 | Enforce ISO 4217 minor units and currency rounding mode | Must | 3.1 |
| MCR-FR-004 | Apply cash rounding and cash denominations | Should | 3.1 |
| MCR-FR-005 | Convert legacy currencies at irrevocable fixed rates | Could | 3.1 |
| MCR-FR-006 | Define rate types and their purpose | Must | 3.2 |
| MCR-FR-007 | Assign rate types to business purposes | Must | 3.2 |
| MCR-FR-008 | Set rate validity and staleness limits | Must | 3.2 |
| MCR-FR-009 | Declare the quotation convention of a currency pair | Must | 3.2 |
| MCR-FR-010 | Enter a rate manually | Must | 3.3 |
| MCR-FR-011 | Import rates from a rate source and validate the batch | Must | 3.3 |
| MCR-FR-012 | Approve and publish rates under segregation of duties | Must | 3.3 |
| MCR-FR-013 | Revise or withdraw a published rate by supersession | Must | 3.3 |
| MCR-FR-014 | Lock rates for a date range or accounting period | Must | 3.3 |
| MCR-FR-015 | Convert directly with an explicit rate direction | Must | 3.4 |
| MCR-FR-016 | Convert by inverse rate with a recorded inversion | Must | 3.4 |
| MCR-FR-017 | Convert by triangulation through the functional currency | Must | 3.4 |
| MCR-FR-018 | Verify round-trip consistency within tolerance | Must | 3.4 |
| MCR-FR-019 | Select the conversion date by business purpose | Must | 3.4 |
| MCR-FR-020 | Select a rate by type, date, and fallback hierarchy | Must | 3.4 |
| MCR-FR-021 | Reject a conversion when no eligible rate exists | Must | 3.5 |
| MCR-FR-022 | Apply an approved stale-rate override | Should | 3.5 |
| MCR-FR-023 | Use provisional rates for budgeting and forecasting only | Should | 3.5 |
| MCR-FR-024 | Convert document totals with a single rounding | Must | 3.6 |
| MCR-FR-025 | Convert document lines and assign the rounding residual | Must | 3.6 |
| MCR-FR-026 | Convert tax amounts consistently | Must | 3.6 |
| MCR-FR-027 | Convert payments, receipts, and settlements | Must | 3.6 |
| MCR-FR-028 | Convert budgets, forecasts, and statistical amounts | Should | 3.6 |
| MCR-FR-029 | Declare reporting currencies and translation ledgers | Must | 3.7 |
| MCR-FR-030 | Assign translation rate classes to accounts | Must | 3.7 |
| MCR-FR-031 | Calculate period average rates | Must | 3.7 |
| MCR-FR-032 | Define a revaluation policy | Must | 3.8 |
| MCR-FR-033 | Determine eligible monetary items and accounts | Must | 3.8 |
| MCR-FR-034 | Calculate a revaluation run | Must | 3.8 |
| MCR-FR-035 | Apply the cumulative or differential method | Must | 3.8 |
| MCR-FR-036 | Approve and post a revaluation run | Must | 3.8 |
| MCR-FR-037 | Reverse a revaluation run | Must | 3.8 |
| MCR-FR-038 | Override a revaluation item with authority | Should | 3.8 |
| MCR-FR-039 | Publish the realized-FX method | Must | 3.9 |
| MCR-FR-040 | Publish applied revaluation rates to transaction modules | Must | 3.9 |
| MCR-FR-041 | Report realized FX from settlement events | Should | 3.9 |
| MCR-FR-042 | Define a translation policy | Must | 3.10 |
| MCR-FR-043 | Translate a trial balance at policy rates | Must | 3.10 |
| MCR-FR-044 | Compute and post the cumulative translation adjustment | Must | 3.10 |
| MCR-FR-045 | Translate comparatives and restate for rate changes | Should | 3.10 |
| MCR-FR-046 | Reverse or re-run a translation | Must | 3.10 |
| MCR-FR-047 | Build FX exposure from supplied balances | Must | 3.11 |
| MCR-FR-048 | Enter exposure manually | Must | 3.11 |
| MCR-FR-049 | Calculate net exposure and sensitivity | Should | 3.11 |
| MCR-FR-050 | Assign rounding residuals to the configured target | Must | 3.12 |
| MCR-FR-051 | Report rounding differences | Should | 3.12 |
| MCR-FR-052 | Audit rate and run changes | Must | 3.13 |
| MCR-FR-053 | Freeze rates at period close | Must | 3.13 |
| MCR-FR-054 | Correct a rate error with retroactive adjustment | Should | 3.13 |
| MCR-FR-055 | Enforce segregation of duties for rates, runs, and overrides | Must | 3.14 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Account purpose | A canonical label that maps a journal line to a configured account in a ledger. |
| Applied rate | The rate at which an open monetary item's functional carrying amount was last measured, initially its initial rate and later the closing rate of the most recent revaluation. |
| Average rate | A rate representing the average exchange rate over a period, used to translate income and expenses. |
| Cash rounding | Adjustment of a cash amount to the smallest physical denomination in circulation. |
| Closing rate | The exchange rate at the reporting date, applied to assets and liabilities in translation. |
| Contract rate | A rate fixed by agreement with a counterparty or bank for a defined period, used in preference to spot where it exists. |
| Conversion path | The ordered set of legs (direct, inverse, or triangulated) used to convert an amount. |
| Cross rate | A rate between two currencies derived from their rates to a common third currency. |
| Cumulative translation adjustment (CTA) | The equity reserve that holds translation differences so that a translated balance sheet balances. |
| Currency pair | Two currencies with a declared quotation convention and a permitted triangulation rule. |
| Direct quotation | A rate with the foreign currency as the base and the functional currency as the terms currency. |
| Exposure | The net open monetary position in a currency, expressed in the functional currency. |
| Functional currency | The currency of the primary economic environment in which a legal entity operates and keeps its ledger. |
| Historical rate | The rate effective when an equity contribution or a non-monetary transaction occurred. |
| Indirect quotation | A rate with the functional currency as the base and the foreign currency as the terms currency. |
| Initial rate | The rate at which a foreign-currency item was first recognized in the functional currency. |
| Inverse rate | The reciprocal of a published rate, rounded to twelve decimals before use. |
| Ledger | An accounting book with one functional currency, a chart of accounts, and a fiscal calendar. |
| Monetary item | A right to receive, or an obligation to deliver, a fixed or determinable number of currency units. |
| Non-monetary item | An item that does not represent a fixed number of currency units, such as inventory at cost or a fixed asset. |
| Override | An authorized, recorded exception to a calculated rate, amount, or control. |
| Presentation currency | See reporting currency. |
| Published rate | A rate that has passed approval and is available to conversions from its effective date. |
| Rate | The value of one currency expressed in another, always with a stated direction. |
| Rate family | One of the seven canonical rate classifications: spot, buying, selling, average, historical, budget, contractual. |
| Rate lock | A declared scope and date range in which rates may not be revised or withdrawn. |
| Rate type | A configured classification of rates with a family, allowed purposes, approval policy, and maximum age. |
| Realized exchange difference | The difference that arises when a foreign-currency item is settled. |
| Reporting currency | A currency in which financial statements are presented in addition to the functional currency. |
| Revaluation | Restating the functional carrying amount of an open monetary item at a closing rate and recognizing the unrealized difference. |
| Revaluation item | The calculation and posting evidence for one monetary item within a run. |
| Revaluation run | One controlled revaluation of a population of items as of a date. |
| Rounding residual | The difference between a converted total and the sum of its converted parts. |
| Segregation of duties | The control that prevents one actor from entering, calculating, and approving the same object. |
| Spot rate | The rate for immediate or near-immediate delivery, used for actual transactions and revaluation. |
| Stale rate | A rate older than the maximum age permitted for its purpose. |
| Supersession | Replacing a published rate with a corrected rate while retaining the original as history. |
| Translation | Restating a ledger's balances in a reporting currency using closing, average, and historical rates. |
| Translation reserve | The ledger account that holds the cumulative translation adjustment. |
| Triangulation | Conversion through the functional currency using two rates and rounding at the final step. |
| Unrealized exchange difference | The difference that arises from restating an open monetary item without settlement. |

## Appendix C. Standalone Build Checklist

A team building this module without any other module can complete acceptance using the following
kit. Every item is defined in this specification.

**1. Owned entities to implement (21).**
`Currency`, `CurrencyPair`, `RateType`, `RateSource`, `ExchangeRate`, `RateImportBatch`,
`RateImportLine`, `RateApproval`, `RateLock`, `ConversionRequest`, `ConversionResult`,
`RoundingRule`, `RevaluationPolicy`, `RevaluationRun`, `RevaluationItem`, `TranslationPolicy`,
`TranslationRun`, `TranslationLine`, `TranslationReserve`, `FxExposure`, `FxGainLoss`.

**2. External views to stub (7).**
`LegalEntityView`, `LedgerView`, `AccountingPeriodView`, `ChartAccountView`, `OpenItemView`,
`LedgerBalanceView`, `RateSourceFeedView`.

**3. Reference data to load.**
Currencies USD (2), EUR (2), GBP (2), JPY (0), CHF (2), KWD (3), and legacy DEM fixed at
`1 EUR = 1.95583 DEM`; rate types for spot, buying, selling, average, historical, budget, and
contract; one central-bank source, one commercial-bank source, and one manual source; pairs
EUR/USD, EUR/JPY, EUR/GBP, USD/JPY, GBP/USD, and USD/KWD; rounding rules for document, tax, and cash.

**4. Interfaces and stubs.**
`EXT-MCR-RATE-01`, `EXT-MCR-EXP-01`, `EXT-MCR-BAL-01`, `EXT-MCR-SRC-01`, `EXT-MCR-GNL-01`, and
`EXT-MCR-SUB-01`, each with the stub described in its block and the scenarios MCR-CS-001 to MCR-CS-019.

**5. Events.**
Publish `evt.mcr.rate.published`, `evt.mcr.rate.superseded`, `evt.mcr.rate.locked`,
`evt.mcr.currency.status_changed`, `evt.mcr.revaluation.completed`, `evt.mcr.revaluation.reversed`,
`evt.mcr.translation.completed`, and `evt.mcr.translation.reversed`. Consume the eight peer events in
§7.5 with the stated duplicate, out-of-order, and unknown-event behavior.

**6. Journals.**
Implement entry types `ADJUSTMENT` and `REVERSAL` with source document types `REVALUATION_RUN` and
`TRANSLATION_RUN` using PT-MCR-01 to PT-MCR-09. Verify that Example 1 balances at `3,150.00`, that
Example 4 balances at `765,000.00`, and that Example 5 balances at `900.00`.

**7. Configuration.**
Implement MCR-CFG-001 to MCR-CFG-020 with the stated defaults. A run must snapshot the values that
affect it.

**8. Seed data and expected results.**
Load the three revaluation items from §7.6.7 and reproduce gain `2,150.00`, loss `1,000.00`, net
`1,150.00`. Load the trial balance from MCR-CALC-011 and reproduce a CTA of `17,000.00` credit, a
translated total of `765,000.00`, and a reserve movement of `12,000.00`. Load the EUR exposure of
`700,000` and reproduce `756,070.00 USD` at `1.0801` and a one-percent sensitivity of `7,560.70`.

**9. Reports.**
Implement MCR-RPT-001 to MCR-RPT-016 with the stated grain, parameters, columns, and reconciliation
purpose. Report layouts are not part of acceptance.

**10. Controls.**
Demonstrate the segregation pairs in §9.1, the approval matrix in §9.2, the reconciliation table in
§9.4, and the retention rules in §9.5.

**11. Degraded-mode acceptance.**
Run the full acceptance suite with no peers, then with only the rate-service stub, then with the GNL
stub enabled, then with the exposure and balance fixtures. Each mode must produce the business results
stated in §7.7, and no mode may require another module's specification or implementation.

**12. Definition of done.**
Appendix A lists every requirement; every requirement has at least one positive and one negative
acceptance criterion; every calculation and algorithm has a verified worked example; every journal
balances; every interface has three conformance scenarios; and the module passes the self-containment
test in the project standard without reading any other file.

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

**Global data in this module:** Currency and ISO code lists are global; exchange rates, rate locks, revaluation runs, and exposure positions are tenant-scoped.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| ExchangeRate | `(tenant_id, from_currency, to_currency, rate_type, effective_date)` |
| RevaluationRun | `(tenant_id, ledger_id, run_number)` |
| RateLock | `(tenant_id, from_currency, to_currency, period_id)` |
| FxExposure | `(tenant_id, legal_entity_id, currency_code, as_of_date)` |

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

