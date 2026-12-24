---
module_id: GNL
module_name: General Ledger
spec_version: 2.0.0
status: Draft
last_updated: 2026-12-09
authors: [ERP Functional Specs project]
integration_peers:
  required: []
  optional: [MCR, ACP, ACR, CSB, FAS, PYR, PDC]
provides_to: [ACP, ACR, CSB, FAS, PYR, PDC, MCR]
shared_dictionary_version: 2.2.0
implementation_profile: postgresql-16
tenancy: tenant_id
---

# General Ledger — Functional Specification

## Revision History

| Version | Date | Author | Change |
|---|---|---|---|
| 2.0.0 | 2026-12-09 | ERP Functional Specs project | Hard rename of all module identifiers to uniform three-letter codes; all requirement, interface, and event identifiers migrated. No business behavior change. |
| 1.0.0 | 2026-12-06 | ERP Functional Specs project | Initial specification: ledgers, chart of accounts, periods, journal acceptance, manual and recurring journals, allocations, accruals, intercompany, close, year-end, reporting, budgetary control, multi-book. |
| 1.1.0 | 2026-12-07 | ERP Functional Specs project | Added Appendix D — Platform Conformance: PostgreSQL 16+, BigDecimal-equivalent exact decimals, and tenant_id-leading keys. No business behavior change. |

## 1. Purpose and Scope

### 1.1 Purpose

The General Ledger (GNL) module is the accounting hub of the ERP. It owns the chart of accounts, the
account-purpose catalogue, ledgers and books, fiscal calendars and accounting periods, every journal
that reaches the books, the close calendar, and the financial statements. It is the single place
where a debit and a credit become an accounting fact.

GNL accepts accounting consequences from other modules as *journals*, validates them against the
ledger's structure and period rules, posts them once, and makes them available for reporting and
close. It also originates its own postings: manual journals, recurring journals, allocations,
accruals and deferrals, reclassifications, intercompany entries, budgetary commitments, and year-end
closing entries.

This specification defines the complete inbound journal contract that a posting source must satisfy,
so that GNL can be built, tested, and accepted without any other module existing, and so that any
posting source can be built against a stable, published contract.

### 1.2 Business Outcomes

1. Every accounting event in the enterprise is recorded once, in a ledger, on a controlled posting
   date, with a balanced debit and credit.
2. The chart of accounts, account purposes, dimensions, and control accounts are defined and governed
   centrally, and every posting is validated against them.
3. Period status is explicit, communicated, and enforced: no posting enters a closed period, and a
   reopen is a controlled, evidenced decision.
4. The general ledger reconciles to each subledger at every period close, with breaks investigated
   and documented rather than netted away.
5. Financial statements for a period are produced from the ledger itself, with drill-down to the
   journal and to the source document reference, and with the balance sheet, income statement, equity
   statement, and indirect cash flow statement agreeing to the trial balance.
6. Allocations, accruals, deferrals, recurring entries, intercompany entries, and year-end closing are
   executed by repeatable, evidenced rules rather than by ad hoc journals.
7. The ledger is auditable: posted journals are immutable, approvals and reopen decisions are
   evidenced, and statutory retention is applied.

### 1.3 In Scope

- **Ledger and book setup:** primary, secondary, tax, statutory, and management ledgers; accounting
  basis; book relationships; opening balances.
- **Chart of accounts and account purposes:** account types, natural balances, postable and blocked
  accounts, effective-dated changes, control accounts, the full account-purpose catalogue, and
  purpose-to-account mapping per ledger.
- **Dimensions:** cost centres, profit centres, projects, and other analytical axes, with hierarchies,
  effective dating, and per-account requirements.
- **Fiscal calendars and periods:** year variants, 12- and 13-period calendars, adjustment periods,
  and the period statuses `Future`, `Open`, `SoftClosed`, `Closed`, `PermanentlyClosed`, including
  reopen authority and evidence.
- **Journals:** manual journals, journal templates, approvals, posting, reversal; statistical
  (memo) lines; attachments and reason codes.
- **Inbound journal acceptance:** the generic journal envelope, per-source requirements, source-event
  idempotency, control-account validation, period gate, rejection errors, replay, and batch
  (including partial-batch) behaviour.
- **Recurring journals:** frequency, start and end, next run, variable amounts, auto-reversal,
  missed-run handling, template change control.
- **Allocations:** fixed percentage, driver/statistical basis, step-down, and reciprocal allocation,
  with rounding and residual assignment, run evidence, and reversal.
- **Accruals and deferrals:** prepaid expense and deferred revenue schedules, spreading, scheduled
  reversal, early termination, and adjustment.
- **Intercompany accounting:** due-to/due-from pairs, intercompany balancing, matching, elimination,
  markup treatment, and settlement. Consolidation beyond eliminations is excluded.
- **Reclassification and correction:** reclassification journals, prior-period adjustments,
  correction of errors, and audit reason codes.
- **Period-end close:** close checklist and dependencies, subledger reconciliation gates, suspense and
  clearing-account clearance, adjusting entries, soft close, hard close, sign-off, and lock.
- **Year-end close:** carry-forward of balance-sheet accounts, closing of profit and loss to the
  current-year result and retained earnings, opening balances, fiscal-year change, and comparatives.
- **Financial reporting:** trial balance, balance sheet, income statement, indirect cash flow
  statement, statement of changes in equity, general ledger detail, journal register, account balance
  inquiry, dimension reports, budget-versus-actual, and close status.
- **Budgetary control (basic):** budget versions, budget entry by account/period/dimension,
  availability, commitments/encumbrances, tolerance, and override authority.
- **Multi-book and GAAP differences:** parallel ledgers, adjustment journals, derivation of a
  secondary book, and book-to-book reconciliation.
- **Audit and controls:** journal approval matrix, segregation of duties, immutable posted journals,
  audit trail, period access, and drill-down from statements to journals and source references.

### 1.4 Out of Scope

- **Consolidation beyond intercompany elimination.** Group consolidation, ownership structures,
  minority interests, consolidation adjustments, and consolidated statement preparation are excluded.
  GNL performs elimination entries only for the intercompany pairs it holds.
- **Tax determination and tax filing.** Tax rates, tax codes, tax returns, and statutory tax
  reporting are external. GNL accepts tax amounts and tax codes as journal attributes only.
- **Treasury and cash management.** Bank account management, payment execution, bank statement
  import, bank reconciliation, cash positioning, and forecasting belong to Cash and Bank.
- **Subledger calculations.** Supplier invoice matching and ACP aging, customer dunning and ACR aging,
  fixed-asset depreciation schedules, and payroll gross-to-net are owned by the respective
  subledgers. GNL does not recompute them; it validates and records the journals they send.
- **Foreign-currency revaluation and financial-statement translation.** Rate publication, unrealized
  revaluation, and translation are owned by MultiCurrency. GNL accepts the resulting journals.
- **Post-dated cheque custody and lifecycle.** Registration, custody, maturity, clearing, dishonour,
  and discounting are owned by PostDatedCheques. GNL records the journals only.
- **Statutory report layouts and jurisdiction-specific filings.** GNL provides statement definitions
  and the data; statutory format mappings are configuration.
- **User-interface layout, navigation, technology, database design, API protocols, infrastructure,
  performance, and security implementation.**
- **Payroll, HRS, and asset master data.** GNL holds no employee, asset, or supplier master data.

### 1.5 Actors and Roles

| Actor | Business responsibility |
|---|---|
| General Ledger Accountant | Captures and submits manual journals, maintains recurring journals and schedules, runs allocations, prepares statements, performs close tasks. |
| Financial Controller | Approves journals above threshold, authorizes period reopen, signs off the close, approves prior-period adjustments. |
| Chief Financial Officer | Approves accounting policy, approves annual statements and year-end close, approves budget versions and overrides beyond tolerance. |
| Cost Accountant | Maintains dimensions, statistical drivers, allocation rules, and allocation bases. |
| Treasury Accountant | Posts bank-related and intercompany settlement journals instructed by treasury; does not manage cash. |
| Subsidiary Accountant | Posts journals in a secondary or statutory ledger for one legal entity and prepares that entity's intercompany entries. |
| Budget Controller | Maintains budget versions and commitments, monitors availability, and requests overrides. |
| Journal Approver | Approves journals under the approval matrix; may be the controller, CFO, or a delegated senior accountant. |
| Close Coordinator | Owns the close checklist, assigns tasks, monitors gates, and escalates blockers. |
| Internal Auditor | Reviews journals, approvals, reopen evidence, and reconciliations; holds read-only access. |
| External Auditor | Obtains ledger evidence and statement support; holds read-only access for an audit period. |
| Financial Systems Administrator | Maintains business configuration — chart of accounts, calendars, account purposes, sequences, approval policy — and holds no posting or approval rights. |
| Posting Source (service actor) | A subledger or currency module that submits journals under the contract in §7.2 and §7.6. |

### 1.6 Definitions Used in This Specification

| Term | Meaning in this specification |
|---|---|
| Ledger | An accounting book for one legal entity, with one functional currency, one chart of accounts, and one fiscal calendar. A legal entity may have several ledgers for different accounting bases. |
| Chart of accounts | The structured set of accounts used by a ledger, with account types and natural balances. |
| Account | A posting destination within a chart, identified by an account code. |
| Account purpose | A stable business role (for example `AP_TRADE`) that configuration maps to an account in each ledger, so that posting sources never depend on account codes. |
| Control account | An account whose balance must agree with a subledger or a register (for example trade payables). Only postings carrying the account's purpose may reach it. |
| Dimension | An analytical axis attached to journal lines (for example cost centre or project) with a defined value hierarchy. |
| Fiscal calendar | The definition of fiscal years and periods for a ledger. |
| Accounting period | A dated posting window within a fiscal year, with one of five statuses. |
| Adjustment period | An extra period after the last normal period of a fiscal year, used only for year-end adjustments. |
| Journal entry | A balanced set of debit and credit lines posted to one ledger on one posting date. |
| Journal line | One debit or credit to one account with dimensions and optional partner, tax code, and memo. |
| Source event | The business event in a posting source that causes exactly one journal in a ledger, identified by `source_event_id`. |
| Journal source | The registered origin of a journal (a module code plus document type) with its allowed purposes and control requirements. |
| Posting date | The accounting date that selects the period. |
| Document date | The business date of the underlying document. |
| Functional currency | The currency in which a ledger keeps its books and in which every journal must balance. |
| Transaction currency | The currency of the underlying document, which may differ from the functional currency. |
| Rate | A conversion factor quoted as 1 unit of the source currency equals `rate` units of the target currency, with a rate type and effective date. *(Shared definition, locally restated.)* |
| Reversal | A new journal that mirrors every line of a posted journal with debit and credit exchanged. |
| Allocation | A rule-driven distribution of a cost or revenue pool to targets by percentage or driver. |
| Accrual | An expense or revenue recognised before the related document is received or issued. |
| Deferral | A prepayment or advance receipt recognised in the balance sheet and released to profit or loss over time. |
| Recurring journal | A template that generates journals on a schedule. |
| Intercompany pair | The two sides of a transaction between two legal entities, recorded as due-from in one ledger and due-to in the other. |
| Elimination | A group-level journal that removes intercompany balances and unrealised intercompany profit from combined statements. |
| Retained earnings | The equity account that accumulates prior-year results and adjustments. |
| Current-year result | The equity account that holds the current fiscal year's profit or loss until the year-end transfer. |
| Opening balance | The locked balance of a balance-sheet account at the start of a fiscal year. |
| Close run | A controlled execution of the period-end checklist for one ledger and period. |
| Year-end run | A controlled execution of the fiscal-year close for one ledger. |
| Statement definition | A configured set of rows and columns that produces a financial statement from ledger balances. |
| Budget commitment | A reservation of budget for an expected or committed expenditure, reducing available budget. |
| Trial balance | The list of accounts with opening, debit, credit, and closing balances whose debits equal credits. |

## 2. Domain Model

### 2.1 Owned Entities

**Tenancy and exact decimals.** Every entity below is tenant-scoped and implicitly carries an
immutable `tenant_id` (UUID) unless it is explicitly marked `global`. `tenant_id` is the leading
component of every primary key, natural unique key, and composite foreign key. Every monetary, rate,
quantity, percentage, and hours value is an exact decimal (Java `BigDecimal` equivalent; PostgreSQL
`NUMERIC`), never binary floating point. The JSON notation is logical; see Appendix D.


A ledger is the accounting container; the chart, purposes, dimensions, and calendar are shared
reference data that a ledger binds to. Every monetary field uses the `money` notation
`{"amount": "<decimal string>", "currency": "<ISO 4217 code>"}`. *(Shared definition, locally
restated.)*

```json
{
  "name": "ChartOfAccounts",
  "kind": "reference_entity",
  "description": "A structured set of accounts that one or more ledgers use.",
  "identity": ["chart_id"],
  "fields": [
    {"name": "chart_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "chart_code", "type": "string(16)", "required": true, "immutable": true,
     "description": "Business code, unique across the enterprise."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "structure", "type": "enum(TREE|FLAT)", "required": true, "immutable": true},
    {"name": "account_code_format", "type": "string(40)", "required": true,
     "description": "Permitted account-code pattern, for example 6 digits with an optional 2-digit suffix."},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Archived)", "required": true}
  ],
  "invariants": [
    "account_code_format admits every account_code in the chart",
    "a chart with status Active is referenced by at least one ledger"
  ],
  "lifecycle": "Draft, then Active once at least one postable account exists, then Archived when no ledger references it."
}
```

```json
{
  "name": "Account",
  "kind": "reference_entity",
  "description": "A posting destination in a chart of accounts.",
  "identity": ["account_id"],
  "fields": [
    {"name": "account_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "chart_id", "type": "ref(ChartOfAccounts)", "required": true, "immutable": true},
    {"name": "account_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "account_type", "type": "enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE)", "required": true,
     "description": "Drives statement placement and the natural balance."},
    {"name": "natural_balance", "type": "enum(DEBIT|CREDIT)", "required": true,
     "description": "DEBIT for ASSET and EXPENSE; CREDIT for LIABILITY, EQUITY and REVENUE. A contra account declares the opposite."},
    {"name": "parent_account_code", "type": "string(20)", "required": false},
    {"name": "level", "type": "int", "required": true, "min": 1},
    {"name": "is_postable", "type": "bool", "required": true,
     "description": "Only postable accounts accept journal lines."},
    {"name": "allow_manual_posting", "type": "bool", "required": true,
     "description": "False for control accounts and system-maintained accounts."},
    {"name": "currency_restriction", "type": "string(3)", "required": false,
     "description": "If set, only transaction amounts in this currency may post here."},
    {"name": "default_purpose", "type": "string(40)", "required": false},
    {"name": "blocked", "type": "bool", "required": true},
    {"name": "block_reason", "type": "string(200)", "required": false},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Blocked|Archived)", "required": true}
  ],
  "invariants": [
    "is_postable = true implies the account has no active child account",
    "natural_balance is DEBIT for ASSET and EXPENSE accounts unless the account is explicitly flagged contra",
    "account_code is unique within its chart and is never reused",
    "effective_to is null or later than effective_from"
  ],
  "lifecycle": "Active, then Blocked (no new postings), then Archived when no period is open that could post to it."
}
```

```json
{
  "name": "AccountPurposeMapping",
  "kind": "reference_entity",
  "description": "Binds one account purpose to an account in one ledger for a date range.",
  "identity": ["mapping_id"],
  "fields": [
    {"name": "mapping_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "purpose_code", "type": "string(40)", "required": true, "immutable": true,
     "description": "A value of the purpose catalogue in §7.6.3."},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "cardinality", "type": "enum(SINGLE|MULTIPLE)", "required": true,
     "description": "SINGLE purposes (for example RETAINED_EARNINGS) have exactly one active account per ledger; MULTIPLE purposes (for example AP_TRADE) may have several."},
    {"name": "is_control", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Superseded)", "required": true}
  ],
  "invariants": [
    "at most one active mapping exists for a SINGLE purpose in a ledger on any date",
    "the mapped account belongs to the chart referenced by the ledger",
    "is_control = true implies the mapped account has allow_manual_posting = false"
  ],
  "lifecycle": "Active, then Superseded when a later-dated mapping replaces it; historical postings keep the account actually used."
}
```

```json
{
  "name": "Dimension",
  "kind": "reference_entity",
  "description": "An analytical axis used to classify journal lines.",
  "identity": ["dimension_id"],
  "fields": [
    {"name": "dimension_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "dimension_code", "type": "string(20)", "required": true, "immutable": true,
     "description": "For example COST_CENTER, PROFIT_CENTER, PROJECT, REGION."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "allow_hierarchy", "type": "bool", "required": true},
    {"name": "requires_balanced_posting", "type": "bool", "required": true,
     "description": "If true, the debits and credits carrying each value of this dimension must be equal within a journal."},
    {"name": "required_for_account_types", "type": "array(enum(ASSET|LIABILITY|EQUITY|REVENUE|EXPENSE))", "required": true},
    {"name": "status", "type": "enum(Active|Archived)", "required": true}
  ],
  "invariants": [
    "requires_balanced_posting = true is only used for dimensions that represent full responsibility centres"
  ],
  "lifecycle": "Active, then Archived when no open period accepts postings using it."
}
```

```json
{
  "name": "DimensionValue",
  "kind": "reference_entity",
  "description": "A permitted value of a dimension, optionally within a hierarchy.",
  "identity": ["value_id"],
  "fields": [
    {"name": "value_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "dimension_id", "type": "ref(Dimension)", "required": true, "immutable": true},
    {"name": "value_code", "type": "string(24)", "required": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "parent_value_id", "type": "ref(DimensionValue)", "required": false},
    {"name": "legal_entity_id", "type": "uuid", "required": false,
     "description": "Restricts the value to one legal entity when set."},
    {"name": "valid_from", "type": "date", "required": true},
    {"name": "valid_to", "type": "date", "required": false},
    {"name": "status", "type": "enum(Active|Blocked|Archived)", "required": true}
  ],
  "invariants": [
    "value_code is unique within its dimension",
    "a parent value belongs to the same dimension and the hierarchy contains no cycle"
  ],
  "lifecycle": "Active, then Blocked for new postings, then Archived."
}
```

```json
{
  "name": "Ledger",
  "kind": "aggregate_root",
  "description": "An accounting book for one legal entity and one accounting basis.",
  "identity": ["ledger_id"],
  "fields": [
    {"name": "ledger_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_code", "type": "string(16)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "legal_entity_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Identifier of the legal entity that owns the books; attributes are held in LegalEntityView."},
    {"name": "ledger_type", "type": "enum(PRIMARY|SECONDARY|TAX|STATUTORY|MANAGEMENT)", "required": true},
    {"name": "accounting_basis", "type": "enum(IFRS|LOCAL_GAAP|TAX|MANAGEMENT|OTHER)", "required": true,
     "description": "Business basis of the book; the standards framework is configuration, not logic."},
    {"name": "functional_currency", "type": "string(3)", "required": true,
     "description": "ISO 4217 code; immutable once the ledger has a posted journal."},
    {"name": "chart_id", "type": "ref(ChartOfAccounts)", "required": true},
    {"name": "fiscal_calendar_id", "type": "ref(FiscalCalendar)", "required": true},
    {"name": "parent_ledger_id", "type": "ref(Ledger)", "required": false,
     "description": "Set for a secondary, tax, statutory, or management book derived from a primary ledger."},
    {"name": "derivation_mode", "type": "enum(NONE|COPY_POSTINGS|POST_ADJUSTMENTS)", "required": true,
     "description": "How the book receives entries from its parent."},
    {"name": "status", "type": "enum(Planned|Active|Suspended|Archived)", "required": true},
    {"name": "activated_on", "type": "date", "required": false},
    {"name": "archived_on", "type": "date", "required": false}
  ],
  "invariants": [
    "exactly one ledger with ledger_type PRIMARY and status Active exists per legal entity",
    "parent_ledger_id is null when ledger_type = PRIMARY",
    "a secondary ledger's functional_currency may differ from its parent's",
    "functional_currency and chart_id cannot change after the first posted journal"
  ],
  "lifecycle": "GNL-SM-001"
}
```

```json
{
  "name": "FiscalCalendar",
  "kind": "reference_entity",
  "description": "Defines fiscal years and their periods.",
  "identity": ["calendar_id"],
  "fields": [
    {"name": "calendar_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "calendar_code", "type": "string(16)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "year_variant", "type": "enum(CALENDAR|APR_MAR|JUL_JUN|FOUR_FOUR_FIVE|CUSTOM)", "required": true},
    {"name": "periods_per_year", "type": "int", "required": true, "allowed": [12, 13]},
    {"name": "adjustment_periods", "type": "int", "required": true, "allowed": [0, 1, 2]},
    {"name": "first_fiscal_month", "type": "int", "required": true, "min": 1, "max": 12},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "status", "type": "enum(Active|Archived)", "required": true}
  ],
  "invariants": [
    "periods_per_year - adjustment_periods normal periods exactly cover each fiscal year without gap or overlap",
    "adjustment periods lie after the last normal period and before the next fiscal year"
  ],
  "lifecycle": "Active, then Archived when no ledger uses it."
}
```

```json
{
  "name": "AccountingPeriod",
  "kind": "aggregate_root",
  "description": "A dated posting window in one ledger, with an enforced status.",
  "identity": ["period_id"],
  "fields": [
    {"name": "period_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "calendar_id", "type": "ref(FiscalCalendar)", "required": true, "immutable": true},
    {"name": "fiscal_year", "type": "int", "required": true, "immutable": true},
    {"name": "period_number", "type": "int", "required": true, "immutable": true,
     "description": "1..12 for normal periods, 13 and above for adjustment periods."},
    {"name": "period_type", "type": "enum(NORMAL|ADJUSTMENT)", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "status", "type": "enum(Future|Open|SoftClosed|Closed|PermanentlyClosed)", "required": true},
    {"name": "adjustment_allowed", "type": "bool", "required": true},
    {"name": "status_changed_at", "type": "datetime", "required": false},
    {"name": "status_changed_by", "type": "uuid", "required": false},
    {"name": "reopen_count", "type": "int", "required": true, "default": 0},
    {"name": "last_reopen_reason", "type": "string(400)", "required": false}
  ],
  "invariants": [
    "periods of a ledger never overlap and have no gap within a fiscal year",
    "status = Future implies no journal has a posting_date in the period",
    "status = PermanentlyClosed is terminal for the period"
  ],
  "lifecycle": "GNL-SM-002"
}
```

```json
{
  "name": "JournalSource",
  "kind": "reference_entity",
  "description": "The registered origin of journals, with the posting behaviour GNL enforces for it.",
  "identity": ["source_id"],
  "fields": [
    {"name": "source_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "source_module", "type": "enum(GNL|ACP|ACR|CSB|FAS|PYR|PDC|MCR)", "required": true, "immutable": true},
    {"name": "source_code", "type": "string(32)", "required": true, "immutable": true,
     "description": "For example AP_SUPPLIER_INVOICE."},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "allowed_entry_types", "type": "array(enum(STANDARD|REVERSAL|ADJUSTMENT|ACCRUAL|DEFERRAL|ALLOCATION|RECURRING|INTERCOMPANY|ELIMINATION|YEAR_END|OPENING|RECLASSIFICATION))", "required": true},
    {"name": "allowed_purposes", "type": "array(string(40))", "required": true,
     "description": "Purposes this source may use; an empty list means every non-control purpose."},
    {"name": "required_control_purposes", "type": "array(string(40))", "required": true,
     "description": "Control purposes that must appear with a declared control movement."},
    {"name": "requires_control_movement", "type": "bool", "required": true},
    {"name": "max_batch_size", "type": "int", "required": true, "max": 500},
    {"name": "status", "type": "enum(Active|Suspended|Retired)", "required": true}
  ],
  "invariants": [
    "every required_control_purpose is flagged is_control in AccountPurposeMapping",
    "source_module + source_code is unique"
  ],
  "lifecycle": "Active, then Suspended (journals rejected with GNL-E-002), then Retired; retired sources remain readable for history."
}
```

```json
{
  "name": "JournalTemplate",
  "kind": "reference_entity",
  "description": "A reusable, pre-defined journal layout for manual or scheduled entry.",
  "identity": ["template_id"],
  "fields": [
    {"name": "template_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "template_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true},
    {"name": "description", "type": "string(400)", "required": false},
    {"name": "lines", "type": "array(object)", "required": true, "min_items": 2,
     "description": "Each line: account_code or account_purpose, side (DEBIT|CREDIT), amount_basis (FIXED|VARIABLE|PERCENT_OF_BASE), fixed_amount, percentage, default_dimensions, memo."},
    {"name": "default_dimensions", "type": "object", "required": false},
    {"name": "version", "type": "int", "required": true, "min": 1},
    {"name": "status", "type": "enum(Draft|Active|Retired)", "required": true}
  ],
  "invariants": [
    "the template's fixed lines balance when every VARIABLE line is zero",
    "a template change increments version; posted journals keep the version they used"
  ],
  "lifecycle": "Draft, then Active, then Retired; retired templates cannot generate new journals."
}
```

```json
{
  "name": "JournalEntry",
  "kind": "aggregate_root",
  "description": "A balanced accounting entry posted to one ledger.",
  "identity": ["journal_id"],
  "fields": [
    {"name": "journal_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "journal_number", "type": "string(32)", "required": true, "immutable": true,
     "description": "Business-visible number from the ledger's journal sequence."},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "entry_type", "type": "enum(STANDARD|REVERSAL|ADJUSTMENT|ACCRUAL|DEFERRAL|ALLOCATION|RECURRING|INTERCOMPANY|ELIMINATION|YEAR_END|OPENING|RECLASSIFICATION)", "required": true},
    {"name": "posting_date", "type": "date", "required": true, "immutable": true},
    {"name": "document_date", "type": "date", "required": true},
    {"name": "period_id", "type": "ref(AccountingPeriod)", "required": true, "immutable": true},
    {"name": "fiscal_year", "type": "int", "required": true, "immutable": true},
    {"name": "source_module", "type": "enum(GNL|ACP|ACR|CSB|FAS|PYR|PDC|MCR)", "required": true, "immutable": true},
    {"name": "source_document_type", "type": "string(32)", "required": true, "immutable": true},
    {"name": "source_document_id", "type": "uuid", "required": false, "immutable": true},
    {"name": "source_document_number", "type": "string(40)", "required": false},
    {"name": "source_event_id", "type": "uuid", "required": true, "immutable": true,
     "description": "Unique per ledger; the idempotency key of the posting source."},
    {"name": "batch_id", "type": "uuid", "required": false,
     "description": "Inbound submission that carried the journal."},
    {"name": "description", "type": "string(400)", "required": true},
    {"name": "transaction_currency", "type": "string(3)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "exchange_rate", "type": "object", "required": false,
     "description": "Required when transaction_currency differs from functional_currency: rate, rate_type, effective_date, from_currency, to_currency, source."},
    {"name": "lines", "type": "array(JournalLine)", "required": true, "min_items": 2},
    {"name": "control_movement", "type": "array(object)", "required": false,
     "description": "Declared net movement per control purpose: {account_purpose, net_amount, currency}."},
    {"name": "reverses_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "reversed_by_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "reversal_rule", "type": "enum(NONE|SAME_PERIOD|NEXT_PERIOD|SPECIFIED_DATE)", "required": true},
    {"name": "reversal_date", "type": "date", "required": false},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Posted|Reversed|Rejected|Cancelled)", "required": true},
    {"name": "approval_steps", "type": "array(object)", "required": false,
     "description": "Evidence: step_no, required_role, decision, actor_id, decided_at, comment."},
    {"name": "attachments", "type": "array(object)", "required": false,
     "description": "Evidence metadata: attachment_id, file_name, hash, classification."},
    {"name": "reason_code", "type": "string(24)", "required": false,
     "description": "Mandatory for adjustment, reclassification, prior-period, and reopen postings."},
    {"name": "created_by", "type": "uuid", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "posted_by", "type": "uuid", "required": true},
    {"name": "posted_at", "type": "datetime", "required": true}
  ],
  "invariants": [
    "SUM(lines.debit) = SUM(lines.credit) in functional currency at posting",
    "at least one debit line and one credit line carry a non-zero amount",
    "source_event_id is unique per ledger",
    "reverses_journal_id is null unless entry_type = REVERSAL",
    "a journal with status Posted is immutable except for the reversal links",
    "control_movement covers every control purpose present in lines"
  ],
  "lifecycle": "GNL-SM-003"
}
```

```json
{
  "name": "JournalLine",
  "kind": "entity",
  "description": "One debit or credit within a journal, with its dimensions and currency detail.",
  "identity": ["journal_id", "line_no"],
  "fields": [
    {"name": "journal_id", "type": "ref(JournalEntry)", "required": true, "immutable": true},
    {"name": "line_no", "type": "int", "required": true, "immutable": true, "min": 1},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "account_purpose", "type": "string(40)", "required": true},
    {"name": "debit", "type": "money", "required": true,
     "description": "Functional-currency debit; zero when the line is a credit."},
    {"name": "credit", "type": "money", "required": true,
     "description": "Functional-currency credit; zero when the line is a debit."},
    {"name": "transaction_amount", "type": "money", "required": false,
     "description": "Amount in the transaction currency when it differs from the functional currency."},
    {"name": "exchange_rate", "type": "rate", "required": false},
    {"name": "dimensions", "type": "object", "required": true,
     "description": "Map of dimension_code to value_code."},
    {"name": "partner_id", "type": "uuid", "required": false},
    {"name": "tax_code", "type": "string(32)", "required": false},
    {"name": "memo", "type": "string(200)", "required": false},
    {"name": "is_statistical", "type": "bool", "required": true, "default": false},
    {"name": "statistical_quantity", "type": "decimal(18,4)", "required": false,
     "description": "Quantity for statistical lines; statistical lines carry zero debit and credit."}
  ],
  "invariants": [
    "exactly one of debit and credit is greater than zero, unless is_statistical = true and both are zero",
    "debit.currency = credit.currency = journal.functional_currency",
    "transaction_amount and exchange_rate are present when transaction_currency differs from functional_currency",
    "the account's currency_restriction, when set, equals transaction_amount.currency"
  ]
}
```

```json
{
  "name": "RecurringJournal",
  "kind": "aggregate_root",
  "description": "A journal template that generates journals on a schedule.",
  "identity": ["recurring_id"],
  "fields": [
    {"name": "recurring_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "recurring_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "template_id", "type": "ref(JournalTemplate)", "required": false},
    {"name": "lines", "type": "array(object)", "required": true, "min_items": 2,
     "description": "Account or purpose, side, amount_basis (FIXED|VARIABLE), fixed_amount, dimensions, memo."},
    {"name": "frequency", "type": "enum(WEEKLY|MONTHLY|QUARTERLY|SEMIANNUAL|ANNUAL|ON_DEMAND)", "required": true},
    {"name": "interval_count", "type": "int", "required": true, "min": 1, "max": 12},
    {"name": "day_of_month", "type": "int", "required": false, "min": 1, "max": 31},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": false},
    {"name": "next_run_date", "type": "date", "required": false},
    {"name": "last_run_date", "type": "date", "required": false},
    {"name": "auto_reverse", "type": "bool", "required": true},
    {"name": "reversal_rule", "type": "enum(NONE|SAME_PERIOD|NEXT_PERIOD|SPECIFIED_DATE)", "required": true},
    {"name": "missed_run_policy", "type": "enum(CATCH_UP|SKIP|BLOCK)", "required": true},
    {"name": "approval_required", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Completed|Cancelled)", "required": true},
    {"name": "generated_journal_ids", "type": "array(uuid)", "required": false}
  ],
  "invariants": [
    "exactly one journal exists per recurring_id and scheduled occurrence date",
    "generated journals reference their recurring_id through source_document_id",
    "a change to lines or amounts affects only occurrences generated after the change date"
  ],
  "lifecycle": "GNL-SM-004"
}
```

```json
{
  "name": "AllocationRule",
  "kind": "aggregate_root",
  "description": "A rule that distributes a pool to targets by fixed percentage, driver, or sequential/reciprocal services.",
  "identity": ["rule_id"],
  "fields": [
    {"name": "rule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "method", "type": "enum(FIXED_PERCENTAGE|DRIVER|STEP_DOWN|RECIPROCAL)", "required": true},
    {"name": "pool", "type": "array(object)", "required": true,
     "description": "Pool definition: account_code, purpose_code, dimension_scope, cost_center; the pool amount is the period movement of these accounts."},
    {"name": "targets", "type": "array(object)", "required": true, "min_items": 2,
     "description": "target_ref, target_type (ACCOUNT|COST_CENTER|PROFIT_CENTER|DIMENSION), share_percent, driver_value, sequence."},
    {"name": "driver_code", "type": "string(24)", "required": false,
     "description": "Statistical driver used when method = DRIVER, STEP_DOWN, or RECIPROCAL."},
    {"name": "basis", "type": "enum(PERIOD_ACTUAL|YEAR_TO_DATE_ACTUAL|BUDGET|STATISTICAL_QUANTITY)", "required": true},
    {"name": "residual_method", "type": "enum(ROUNDING_ACCOUNT|LARGEST_TARGET|LAST_TARGET)", "required": true},
    {"name": "offset_purpose", "type": "string(40)", "required": true,
     "description": "Purpose of the credit line that clears the pool."},
    {"name": "auto_reverse", "type": "bool", "required": true},
    {"name": "effective_from", "type": "date", "required": true},
    {"name": "effective_to", "type": "date", "required": false},
    {"name": "max_iterations", "type": "int", "required": false, "default": 50},
    {"name": "tolerance", "type": "decimal(18,4)", "required": false, "default": "0.01"},
    {"name": "status", "type": "enum(Draft|Active|Suspended|Retired)", "required": true}
  ],
  "invariants": [
    "for FIXED_PERCENTAGE, shares sum to 100.0000 percent within 0.0001",
    "for STEP_DOWN, targets carry a distinct sequence and a pool never receives after it has been allocated",
    "for RECIPROCAL, the target set includes at least one cross-service relationship"
  ],
  "lifecycle": "Draft, then Active, then Suspended or Retired; a rule with posted runs is never deleted."
}
```

```json
{
  "name": "AllocationRun",
  "kind": "aggregate_root",
  "description": "One execution of an allocation rule for one period, with its computed shares and journal.",
  "identity": ["run_id"],
  "fields": [
    {"name": "run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "rule_id", "type": "ref(AllocationRule)", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "period_id", "type": "ref(AccountingPeriod)", "required": true, "immutable": true},
    {"name": "run_number", "type": "int", "required": true, "min": 1},
    {"name": "basis_amount", "type": "money", "required": true},
    {"name": "shares", "type": "array(object)", "required": true,
     "description": "target_ref, driver_value, computed_amount, rounded_amount, residual_applied."},
    {"name": "residual_amount", "type": "decimal(18,4)", "required": true},
    {"name": "residual_target", "type": "string(40)", "required": false},
    {"name": "journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "iteration_count", "type": "int", "required": false},
    {"name": "convergence_delta", "type": "decimal(18,4)", "required": false},
    {"name": "status", "type": "enum(Calculated|Posted|Discarded|Reversed|Failed)", "required": true},
    {"name": "calculated_by", "type": "uuid", "required": true},
    {"name": "calculated_at", "type": "datetime", "required": true},
    {"name": "posted_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "SUM(shares.rounded_amount) = basis_amount",
    "a run is posted at most once for a rule and period; a second run requires the first to be reversed",
    "iteration_count is present only for RECIPROCAL runs"
  ],
  "lifecycle": "GNL-SM-005"
}
```

```json
{
  "name": "AccrualSchedule",
  "kind": "aggregate_root",
  "description": "A time-spread schedule for a prepaid expense, deferred revenue, or accrual.",
  "identity": ["schedule_id"],
  "fields": [
    {"name": "schedule_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "schedule_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "schedule_type", "type": "enum(PREPAID_EXPENSE|DEFERRED_REVENUE|ACCRUAL)", "required": true},
    {"name": "description", "type": "string(200)", "required": true},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "start_date", "type": "date", "required": true},
    {"name": "end_date", "type": "date", "required": true},
    {"name": "spreading_basis", "type": "enum(EQUAL_MONTHS|ACTUAL_DAYS|CUSTOM)", "required": true},
    {"name": "installment_count", "type": "int", "required": true, "min": 2},
    {"name": "installments", "type": "array(object)", "required": true,
     "description": "seq, period_id, amount, posted_journal_id, reversal_journal_id."},
    {"name": "target_account_code", "type": "string(20)", "required": true,
     "description": "Expense or revenue account released by the schedule."},
    {"name": "offset_purpose", "type": "string(40)", "required": true,
     "description": "PREPAID_EXPENSE, DEFERRED_REVENUE, or ACCRUAL_LIABILITY."},
    {"name": "default_dimensions", "type": "object", "required": false},
    {"name": "auto_reverse", "type": "bool", "required": true},
    {"name": "status", "type": "enum(Draft|Active|Completed|Terminated|Suspended)", "required": true},
    {"name": "terminated_on", "type": "date", "required": false},
    {"name": "remaining_amount", "type": "money", "required": true}
  ],
  "invariants": [
    "SUM(installments.amount) = total_amount",
    "installment periods are consecutive periods of the ledger's calendar",
    "remaining_amount = total_amount - SUM(posted installments)",
    "a schedule whose installments are fully posted has status Completed"
  ],
  "lifecycle": "GNL-SM-006"
}
```

```json
{
  "name": "IntercompanyPair",
  "kind": "aggregate_root",
  "description": "The two sides of a transaction between legal entities, tracked for matching, elimination, and settlement.",
  "identity": ["pair_id"],
  "fields": [
    {"name": "pair_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "initiating_ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "counterparty_legal_entity_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "counterparty_ledger_id", "type": "ref(Ledger)", "required": false,
     "description": "Known when the counterparty ledger is in this GNL instance."},
    {"name": "direction", "type": "enum(RECEIVABLE|PAYABLE)", "required": true,
     "description": "RECEIVABLE means the initiating entity is the seller/creditor."},
    {"name": "document_reference", "type": "string(64)", "required": true},
    {"name": "transaction_amount", "type": "money", "required": true},
    {"name": "matching_amount", "type": "money", "required": false},
    {"name": "difference", "type": "money", "required": true, "default": "0.00"},
    {"name": "due_from_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "due_to_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "match_status", "type": "enum(Unmatched|PartiallyMatched|Matched|Disputed)", "required": true},
    {"name": "elimination_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "settlement_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "pricing_markup_percent", "type": "decimal(9,4)", "required": false},
    {"name": "status", "type": "enum(Open|Eliminated|Settled|Cancelled)", "required": true}
  ],
  "invariants": [
    "difference = counterparty reported amount - transaction_amount in transaction currency",
    "match_status = Matched implies ABS(difference) <= the configured intercompany tolerance",
    "an elimination journal exists only for a Matched pair",
    "settlement_journal_id and elimination_journal_id are never both set on the same pair"
  ],
  "lifecycle": "Open, then Matched or Disputed, then Eliminated (group reporting) or Settled (cash), then closed."
}
```

```json
{
  "name": "BudgetVersion",
  "kind": "aggregate_root",
  "description": "A budget for one ledger, fiscal year, and version type, with controlled lines.",
  "identity": ["version_id"],
  "fields": [
    {"name": "version_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "version_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "fiscal_year", "type": "int", "required": true, "immutable": true},
    {"name": "version_type", "type": "enum(ORIGINAL|REVISED|FORECAST)", "required": true},
    {"name": "control_mode", "type": "enum(OFF|WARN|BLOCK)", "required": true},
    {"name": "tolerance_percent", "type": "decimal(5,2)", "required": true, "default": "0.00"},
    {"name": "lines", "type": "array(object)", "required": true,
     "description": "account_code, period_id, dimensions, amount, currency."},
    {"name": "total_amount", "type": "money", "required": true},
    {"name": "status", "type": "enum(Draft|Submitted|Approved|Active|Superseded|Closed)", "required": true},
    {"name": "approved_by", "type": "uuid", "required": false},
    {"name": "approved_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "total_amount = SUM(lines.amount)",
    "at most one version per ledger and fiscal year has status Active",
    "a version with control_mode other than OFF must be Active to enforce control"
  ],
  "lifecycle": "GNL-SM-007"
}
```

```json
{
  "name": "BudgetCommitment",
  "kind": "aggregate_root",
  "description": "A reservation of budget for an expected or committed expenditure.",
  "identity": ["commitment_id"],
  "fields": [
    {"name": "commitment_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "budget_version_id", "type": "ref(BudgetVersion)", "required": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "period_id", "type": "ref(AccountingPeriod)", "required": true},
    {"name": "dimensions", "type": "object", "required": true},
    {"name": "amount", "type": "money", "required": true},
    {"name": "consumed_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "released_amount", "type": "money", "required": true, "default": "0.00"},
    {"name": "source_module", "type": "string(8)", "required": false},
    {"name": "source_document_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Open|PartiallyConsumed|Consumed|Released|Cancelled)", "required": true}
  ],
  "invariants": [
    "consumed_amount + released_amount <= amount",
    "status = Released implies released_amount = amount - consumed_amount",
    "available budget for a line = budget amount - actual - SUM(open commitments)"
  ],
  "lifecycle": "Open, then PartiallyConsumed or Consumed when actual postings arrive, or Released/Cancelled."
}
```

```json
{
  "name": "CloseTask",
  "kind": "entity",
  "description": "One checklist item in a close run, with owner, dependency, and gate behaviour.",
  "identity": ["task_id"],
  "fields": [
    {"name": "task_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "close_run_id", "type": "ref(CloseRun)", "required": true},
    {"name": "sequence", "type": "int", "required": true},
    {"name": "name", "type": "string(160)", "required": true},
    {"name": "category", "type": "enum(SUBLEDGER|RECONCILIATION|ADJUSTMENT|ALLOCATION|REVIEW|SIGN_OFF)", "required": true},
    {"name": "owner_role", "type": "string(40)", "required": true},
    {"name": "dependency_task_ids", "type": "array(uuid)", "required": false},
    {"name": "gate_type", "type": "enum(NONE|CONTROL_RECONCILIATION|JOURNAL_COMPLETENESS|MANUAL_ATTESTATION)", "required": true},
    {"name": "gate_parameter", "type": "object", "required": false,
     "description": "For CONTROL_RECONCILIATION: source_module and control purposes with tolerance."},
    {"name": "blocking", "type": "bool", "required": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Blocked|Completed|Waived)", "required": true},
    {"name": "evidence", "type": "string(1000)", "required": false},
    {"name": "completed_by", "type": "uuid", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "a task cannot complete while a dependency task is not Completed or Waived",
    "a blocking task with gate_type other than NONE cannot be Waived",
    "Waived requires a reason and controller authority"
  ],
  "lifecycle": "NotStarted, InProgress, Blocked, Completed, or Waived."
}
```

```json
{
  "name": "CloseRun",
  "kind": "aggregate_root",
  "description": "A controlled period-end close execution for one ledger and period.",
  "identity": ["close_run_id"],
  "fields": [
    {"name": "close_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "period_id", "type": "ref(AccountingPeriod)", "required": true, "immutable": true},
    {"name": "run_type", "type": "enum(SOFT_CLOSE|PERIOD_END|YEAR_END)", "required": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|PendingSignOff|SignedOff|Reopened)", "required": true},
    {"name": "started_at", "type": "datetime", "required": false},
    {"name": "checklist", "type": "array(CloseTask)", "required": true},
    {"name": "gate_results", "type": "array(object)", "required": false,
     "description": "gate_type, passed, difference, evaluated_at."},
    {"name": "signed_off_by", "type": "uuid", "required": false},
    {"name": "signed_off_at", "type": "datetime", "required": false},
    {"name": "reopened_reason", "type": "string(400)", "required": false},
    {"name": "reopen_count", "type": "int", "required": true, "default": 0}
  ],
  "invariants": [
    "status = SignedOff implies every blocking task is Completed and every gate passed",
    "a period reaches Closed only through a CloseRun with status SignedOff",
    "the checklist is snapshotted at start; later template changes do not alter a running close"
  ],
  "lifecycle": "GNL-SM-008"
}
```

```json
{
  "name": "YearEndRun",
  "kind": "aggregate_root",
  "description": "The controlled fiscal-year close for one ledger, including retained-earnings roll-forward.",
  "identity": ["year_end_run_id"],
  "fields": [
    {"name": "year_end_run_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "fiscal_year", "type": "int", "required": true, "immutable": true},
    {"name": "status", "type": "enum(NotStarted|InProgress|Blocked|Completed|Reopened)", "required": true},
    {"name": "result_amount", "type": "money", "required": false,
     "description": "Current-year result transferred to retained earnings; positive is profit."},
    {"name": "retained_earnings_opening", "type": "money", "required": false},
    {"name": "prior_period_adjustment_total", "type": "money", "required": false},
    {"name": "dividends_declared", "type": "money", "required": false},
    {"name": "transfers", "type": "money", "required": false,
     "description": "Transfers to or from reserves, signed."},
    {"name": "retained_earnings_closing", "type": "money", "required": false},
    {"name": "closing_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "transfer_journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "opening_balance_count", "type": "int", "required": false},
    {"name": "completed_by", "type": "uuid", "required": false},
    {"name": "completed_at", "type": "datetime", "required": false}
  ],
  "invariants": [
    "retained_earnings_closing = retained_earnings_opening + prior_period_adjustment_total + result_amount + transfers - dividends_declared",
    "status = Completed implies every normal and adjustment period of the fiscal year is Closed or PermanentlyClosed",
    "opening balances of the next fiscal year equal the closing balance-sheet balances"
  ],
  "lifecycle": "GNL-SM-009"
}
```

```json
{
  "name": "FinancialStatementDefinition",
  "kind": "reference_entity",
  "description": "A configured statement layout that maps ledger balances to report rows.",
  "identity": ["definition_id"],
  "fields": [
    {"name": "definition_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "definition_code", "type": "string(24)", "required": true, "immutable": true},
    {"name": "name", "type": "string(120)", "required": true},
    {"name": "statement_type", "type": "enum(BALANCE_SHEET|INCOME_STATEMENT|CASH_FLOW_INDIRECT|EQUITY|TRIAL_BALANCE|CUSTOM)", "required": true},
    {"name": "ledger_scope", "type": "array(uuid)", "required": false,
     "description": "Ledgers this definition may run for; empty means any ledger with a compatible chart."},
    {"name": "rows", "type": "array(object)", "required": true,
     "description": "row_no, label, row_type (ACCOUNT_RANGE|PURPOSE|CALCULATION|HEADER|TOTAL|BLANK), account_from, account_to, sign, formula, indent_level, comparative_allowed."},
    {"name": "column_set", "type": "array(enum(PERIOD|YEAR_TO_DATE|COMPARATIVE|BUDGET|VARIANCE))", "required": true},
    {"name": "version", "type": "int", "required": true, "min": 1},
    {"name": "status", "type": "enum(Draft|Active|Retired)", "required": true}
  ],
  "invariants": [
    "every ACCOUNT_RANGE row references accounts that exist in the chart it is used with",
    "a TOTAL row references only rows above it",
    "a definition with status Active has balanced debits and credits across its mapped ranges for every account type"
  ],
  "lifecycle": "Draft, then Active, then Retired; a version change preserves the prior definition for restatement."
}
```

```json
{
  "name": "AccountBalance",
  "kind": "derived_entity",
  "description": "Period opening, movement, and closing balances for one account, derived from posted journals.",
  "identity": ["ledger_id", "account_code", "period_id"],
  "fields": [
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true},
    {"name": "account_code", "type": "string(20)", "required": true},
    {"name": "period_id", "type": "ref(AccountingPeriod)", "required": true},
    {"name": "fiscal_year", "type": "int", "required": true},
    {"name": "opening_debit", "type": "money", "required": true},
    {"name": "opening_credit", "type": "money", "required": true},
    {"name": "period_debit", "type": "money", "required": true},
    {"name": "period_credit", "type": "money", "required": true},
    {"name": "closing_debit", "type": "money", "required": true},
    {"name": "closing_credit", "type": "money", "required": true},
    {"name": "last_journal_id", "type": "ref(JournalEntry)", "required": false}
  ],
  "invariants": [
    "closing_debit = opening_debit + period_debit",
    "closing_credit = opening_credit + period_credit",
    "for every period: SUM(closing_debit) = SUM(closing_credit) across all accounts",
    "the balance is rebuildable from posted journals and opening balances; it is never edited directly"
  ]
}
```

```json
{
  "name": "OpeningBalance",
  "kind": "aggregate_root",
  "description": "The locked balance of one balance-sheet account at the start of a fiscal year.",
  "identity": ["opening_balance_id"],
  "fields": [
    {"name": "opening_balance_id", "type": "uuid", "required": true, "immutable": true},
    {"name": "ledger_id", "type": "ref(Ledger)", "required": true, "immutable": true},
    {"name": "fiscal_year", "type": "int", "required": true, "immutable": true},
    {"name": "account_code", "type": "string(20)", "required": true, "immutable": true},
    {"name": "debit", "type": "money", "required": true},
    {"name": "credit", "type": "money", "required": true},
    {"name": "source", "type": "enum(MIGRATION|YEAR_END_CARRY_FORWARD|MANUAL_ADJUSTMENT)", "required": true},
    {"name": "journal_id", "type": "ref(JournalEntry)", "required": false},
    {"name": "status", "type": "enum(Draft|Posted)", "required": true},
    {"name": "locked", "type": "bool", "required": true}
  ],
  "invariants": [
    "SUM(debit) = SUM(credit) across the opening balances of a ledger and fiscal year",
    "only balance-sheet accounts (ASSET, LIABILITY, EQUITY) carry opening balances",
    "a locked opening balance cannot change; correction requires a posted journal in the open period"
  ]
}
```

### 2.2 External Entity Views

GNL stores a local snapshot of the minimum external data it needs. The views below are local
definitions; no requirement in this specification depends on reading another module's specification.

```json
{
  "name": "LegalEntityView",
  "owner": "Organization master data (external to GNL)",
  "purpose": "Identify the entity that owns a ledger and its statutory attributes.",
  "fields": [
    {"name": "legal_entity_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "registration_country", "type": "string(2)", "required": true},
    {"name": "functional_currency", "type": "string(3)", "required": true},
    {"name": "fiscal_calendar_id", "type": "uuid", "required": false},
    {"name": "parent_entity_id", "type": "uuid", "required": false},
    {"name": "status", "type": "enum(Active|Inactive|Liquidated)", "required": true}
  ],
  "freshness": "Read when a ledger is created and when statutory attributes change; GNL snapshots legal_name and registration_country on the ledger.",
  "fallback": "If the organization master is unavailable, GNL accepts manually entered entity attributes at ledger creation and marks them as manually maintained. Ledger operation is unaffected."
}
```

```json
{
  "name": "CurrencyView",
  "owner": "MultiCurrency (external to GNL)",
  "purpose": "Determine the ISO 4217 minor units and rounding mode used to round functional amounts.",
  "fields": [
    {"name": "code", "type": "string(3)", "required": true},
    {"name": "name", "type": "string(80)", "required": true},
    {"name": "minor_units", "type": "int", "required": true, "min": 0, "max": 4},
    {"name": "rounding_mode", "type": "enum(HALF_UP|HALF_EVEN|DOWN)", "required": true},
    {"name": "active", "type": "bool", "required": true}
  ],
  "freshness": "Read when a ledger or journal is created; minor units are snapshotted on the journal.",
  "fallback": "GNL holds a local ISO 4217 table for USD, EUR, GBP, JPY, KWD, SAR, AED, CHF, CNY, INR, and CAD with their official minor units, and uses 2 decimals with half-up rounding for any other code. GNL remains fully operable without MultiCurrency."
}
```

```json
{
  "name": "ExchangeRateView",
  "owner": "MultiCurrency (external to GNL)",
  "purpose": "Provide the rate that converts a transaction currency to the ledger's functional currency.",
  "fields": [
    {"name": "from_currency", "type": "string(3)", "required": true},
    {"name": "to_currency", "type": "string(3)", "required": true},
    {"name": "rate_type", "type": "enum(SPOT|BUYING|SELLING|AVERAGE|HISTORICAL|BUDGET|CONTRACT)", "required": true},
    {"name": "effective_date", "type": "date", "required": true},
    {"name": "rate", "type": "rate", "required": true},
    {"name": "source", "type": "string(40)", "required": true}
  ],
  "freshness": "Read when a foreign-currency journal is posted; the rate used is snapshotted on the journal.",
  "fallback": "The journal submitter supplies the rate and its source with the journal. GNL accepts a manually entered rate if it is within the configured rate-age window and records the source as MANUAL. No revaluation or translation is produced by GNL."
}
```

```json
{
  "name": "BusinessPartnerView",
  "owner": "Business partner master data (external to GNL)",
  "purpose": "Identify a customer, supplier, or intercompany partner on journal lines for reporting and intercompany matching.",
  "fields": [
    {"name": "partner_id", "type": "uuid", "required": true},
    {"name": "legal_name", "type": "string(200)", "required": true},
    {"name": "partner_type", "type": "enum(CUSTOMER|SUPPLIER|INTERCOMPANY|OTHER)", "required": true},
    {"name": "status", "type": "enum(Active|Inactive|Blocked)", "required": true}
  ],
  "freshness": "Validated when a journal is submitted; GNL stores partner_id only and resolves the name at reporting time.",
  "fallback": "If the partner master is unavailable, GNL accepts any well-formed partner_id and stores it without validation. The partner dimension is optional unless an account or source requires it."
}
```

### 2.3 Entity Relationships

| Relationship | Cardinality | Business meaning |
|---|---|---|
| `Ledger` → `ChartOfAccounts` | many-to-one | Several ledgers may share one chart, so account definitions are consistent across books. |
| `Ledger` → `FiscalCalendar` | many-to-one | A ledger's periods come from exactly one calendar. |
| `Ledger` → `AccountingPeriod` | one-to-many | Period status is per ledger, so two ledgers may have different open periods on the same date. |
| `Ledger` → `AccountPurposeMapping` | one-to-many | Each ledger maps purposes to its own accounts. |
| `ChartOfAccounts` → `Account` | one-to-many | Accounts are defined once per chart and reused. |
| `Dimension` → `DimensionValue` | one-to-many | Values form an optional hierarchy. |
| `Account` → `Dimension` | many-to-many | Per-account dimension requirements live on the account and on the dimension. |
| `JournalEntry` → `JournalLine` | one-to-many (minimum two) | A journal is a balanced set of lines. |
| `JournalEntry` → `AccountingPeriod` | many-to-one | The posting date selects exactly one period. |
| `JournalEntry` → `JournalEntry` | self, optional | A reversal references the journal it reverses and the original references its reversal. |
| `JournalSource` → `JournalEntry` | one-to-many | Source rules apply to every journal of that source. |
| `RecurringJournal` → `JournalEntry` | one-to-many | Each scheduled occurrence produces one journal. |
| `AllocationRule` → `AllocationRun` | one-to-many | A rule may run once per period. |
| `AllocationRun` → `JournalEntry` | one-to-one | A posted run has exactly one journal. |
| `AccrualSchedule` → `JournalEntry` | one-to-many | Each installment produces a journal, optionally with an auto-reversal. |
| `IntercompanyPair` → `JournalEntry` | one-to-many | Due-from, due-to, elimination, and settlement journals. |
| `CloseRun` → `CloseTask` | one-to-many | The checklist for the close. |
| `CloseRun` → `AccountingPeriod` | many-to-one | A close run acts on one period. |
| `YearEndRun` → `JournalEntry` | one-to-many | Closing and transfer journals. |
| `YearEndRun` → `OpeningBalance` | one-to-many | Carry-forward balances for the next year. |
| `BudgetVersion` → `BudgetCommitment` | one-to-many | Commitments consume a version's budget. |
| `FinancialStatementDefinition` → `Account` | many-to-many | Rows aggregate account ranges. |

### 2.4 State Machines and Lifecycles

| ID | State machine | Meaning |
|---|---|---|
| GNL-SM-001 | Ledger lifecycle | From planned book to archived book. |
| GNL-SM-002 | Accounting period lifecycle | The posting gate, including soft close and reopen. |
| GNL-SM-003 | Journal lifecycle | From draft to posted or reversed. |
| GNL-SM-004 | Recurring journal lifecycle | From definition to completion. |
| GNL-SM-005 | Allocation run lifecycle | From calculation to posting or reversal. |
| GNL-SM-006 | Accrual schedule lifecycle | From definition to completion or termination. |
| GNL-SM-007 | Budget version lifecycle | From draft to active control and supersession. |
| GNL-SM-008 | Close run lifecycle | From start to sign-off and reopen. |
| GNL-SM-009 | Year-end run lifecycle | From start to completion and reopen. |

**GNL-SM-001 — Ledger lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create ledger | Legal entity exists; chart and calendar assigned; functional currency valid | Planned | Ledger record created; no periods open. |
| Planned | Activate ledger | At least one postable account mapped for `RETAINED_EARNINGS` and `CURRENT_YEAR_RESULT`; opening balance loaded or zero accepted; periods generated | Active | `activated_on` set; first period becomes `Open` when its start date arrives. |
| Active | Suspend ledger | No unposted journals and no open close run | Suspended | Posting rejected with GNL-E-009; reporting remains available. |
| Suspended | Resume ledger | Controller approval | Active | Posting resumes. |
| Active | Archive ledger | All periods `Closed` or `PermanentlyClosed`; no open commitments | Archived | Read-only; terminal. |

**GNL-SM-002 — Accounting period lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Generate periods | Calendar and fiscal year exist | Future | Periods created in date order. |
| Future | Open period | Prior period is `SoftClosed`, `Closed`, or `PermanentlyClosed`, or this is the first period of the ledger; ledger `Active` | Open | `evt.gnl.period.status_changed`. |
| Open | Soft close | Close run with `SOFT_CLOSE` signed off; all blocking gates passed | SoftClosed | Normal postings stop; adjustments by authorized roles remain possible. |
| SoftClosed | Reopen | Controller authority; reason recorded; within reopen window | Open | `reopen_count` incremented; audit evidence. |
| SoftClosed | Close | `PERIOD_END` close run signed off; no open adjustments | Closed | Normal and adjustment postings stop. |
| Open | Close directly | `PERIOD_END` close run signed off; all gates passed; controller chooses direct close | Closed | Normal postings stop; the soft-close step is skipped and evidenced in the close run. |
| Closed | Reopen | Controller authority plus CFO approval; reason code; within reopen window | Open | `reopen_count` incremented; evidence stored; `evt.gnl.period.status_changed`. |
| Closed | Permanently close | Fiscal year closed by `YearEndRun`, or statutory lock date reached | PermanentlyClosed | Terminal; no posting or reopen. |

**GNL-SM-003 — Journal lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Capture | Ledger `Active`; at least two lines | Draft | Journal number reserved. |
| Draft | Submit | Balanced; accounts, purposes, dimensions, and period validate | Submitted | Approval request raised when threshold met. |
| Submitted | Approve | Approver authorized; SoD satisfied | Approved | Approval evidence stored. |
| Submitted | Reject | Approver decides | Rejected | Reason stored; journal returns to `Draft` on correction. |
| Approved | Post | Period accepts posting; validation passes at posting time | Posted | Balances updated; `evt.gnl.journal.posted`. |
| Draft | Cancel | Actor abandons the journal | Cancelled | Journal number retired, never reused. |
| Posted | Reverse | Reversal journal posted in an accepting period | Reversed | Original immutable; `reversed_by_journal_id` set; `evt.gnl.journal.reversed`. |

**GNL-SM-004 — Recurring journal lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Define | Template lines balance; start date valid | Draft | Next run date computed. |
| Draft | Activate | Approver authorized when `approval_required` | Active | Included in generation runs. |
| Active | Suspend | Actor with maintain rights | Suspended | No generation until resumed. |
| Suspended | Resume | Actor with maintain rights | Active | Missed-run policy evaluated on resume. |
| Active | Complete | `end_date` reached and all occurrences generated | Completed | Terminal. |
| Active | Cancel | No posted journal depends on future occurrences | Cancelled | Terminal. |

**GNL-SM-005 — Allocation run lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Calculate | Rule `Active`; period `Open` or `SoftClosed`; pool amount available | Calculated | Shares stored; no ledger effect. |
| Calculated | Post | Debits equal credits to the pool; period accepts posting | Posted | Journal posted; pool and targets updated. |
| Calculated | Discard | Actor discards the calculation | Discarded | No ledger effect. |
| Posted | Reverse | Reversal posted | Reversed | Journal reversed; a new run may be calculated for the period. |

**GNL-SM-006 — Accrual schedule lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create | Installments sum to total; start before end | Draft | Schedule visible but not posted. |
| Draft | Activate | First period accepts posting | Active | First installment journal posted. |
| Active | Post installment | Installment period accepts posting | Active | Journal posted; `remaining_amount` reduced. |
| Active | Complete | All installments posted | Completed | Remaining amount zero; terminal. |
| Active | Terminate | Controller approval; remaining amount posted in one journal | Terminated | Early termination journal posted. |
| Active | Suspend | No further installments generated | Suspended | Resumes to `Active`. |

**GNL-SM-007 — Budget version lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Create | Ledger and fiscal year valid | Draft | Lines editable. |
| Draft | Submit | Total equals sum of lines | Submitted | Approval request raised. |
| Submitted | Approve | CFO or delegate | Approved | Locked for editing. |
| Approved | Activate | No other active version of the same type for the year | Active | Budget control uses this version. |
| Active | Supersede | A replacement version activates | Superseded | Read-only; used for variance comparison. |
| Active | Close | Fiscal year closed | Closed | Read-only. |

**GNL-SM-008 — Close run lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Start | Period is `Open` or `SoftClosed` | InProgress | Checklist snapshotted; tasks assigned. |
| InProgress | Request sign-off | All blocking tasks `Completed`; gates passed | PendingSignOff | Controller notified. |
| PendingSignOff | Sign off | Controller or CFO; no blocking exception | SignedOff | Period moves to `SoftClosed` or `Closed` per run type. |
| SignedOff | Reopen | Controller authority; period reopened | Reopened | New close run required; evidence retained. |

**GNL-SM-009 — Year-end run lifecycle**

| From | Business event | Guard | To | Side effects |
|---|---|---|---|---|
| (none) | Start | All periods of the fiscal year `Closed`; all subledger gates passed | InProgress | Result computation begins. |
| InProgress | Complete | Closing and transfer journals posted; opening balances generated and balanced | Completed | `evt.gnl.year.closed`; new fiscal year periods `Future`. |
| InProgress | Block | A blocking gate fails | Blocked | Reason recorded; no partial carry-forward. |
| Completed | Reopen | CFO approval and audit reason | Reopened | Reversal of closing and transfer journals; correction cycle. |

### 2.5 Key Invariants

| ID | Invariant | Checked |
|---|---|---|
| GNL-INV-001 | For every posted journal, `SUM(debit) = SUM(credit)` in the ledger's functional currency. | At posting, continuously. |
| GNL-INV-002 | For every ledger and period, the sum of all account closing debits equals the sum of all closing credits. | At posting and at close. |
| GNL-INV-003 | A `source_event_id` occurs at most once per ledger. | At journal acceptance. |
| GNL-INV-004 | No posted journal exists with a posting date in a period that was never `Open` or `SoftClosed` with authority. | At posting. |
| GNL-INV-005 | Every posted line's account belongs to the ledger's chart and was postable and unblocked on the posting date. | At posting. |
| GNL-INV-006 | For every control purpose, the sum of posted journal movements equals the subledger's certified control total at period close, within tolerance. | At close gate. |
| GNL-INV-007 | The balance of a control account equals the sum of the open items of the owning subledger at close. | At close gate. |
| GNL-INV-008 | `retained_earnings_closing = opening + prior-period adjustments + result + transfers - dividends` for every completed year-end run. | At year-end completion. |
| GNL-INV-009 | Opening balances of a fiscal year equal the closing balances of balance-sheet accounts of the prior year. | At year-end completion. |
| GNL-INV-010 | An allocation run's rounded shares sum exactly to its basis amount. | At calculation. |
| GNL-INV-011 | An accrual schedule's installments sum exactly to its total amount. | At creation and at each posting. |
| GNL-INV-012 | A posted journal is never modified; only reversal, reclassification, or a new journal changes balances. | Continuously. |
| GNL-INV-013 | Statistical lines never contribute to any financial balance, trial balance total, or statement amount. | At posting and reporting. |
| GNL-INV-014 | Every budget commitment's consumed and released amounts never exceed its amount. | At commitment update. |

## 3. Functional Requirements

Requirements are grouped by capability. Each requirement states one business decision. Rules cited as
`GNL-BR-nnn` are defined in §4.1; errors cited as `GNL-E-nnn` are defined in §4.4.

### 3.1 Ledger and Book Setup

#### GNL-FR-001 — Create a ledger

- **Priority:** Must
- **Actors:** Financial Systems Administrator, Financial Controller
- **Statement:** The module shall create a ledger for one legal entity with a unique ledger code, a
  ledger type, an accounting basis, a functional currency, a chart of accounts, and a fiscal
  calendar, and shall keep it in status `Planned` until it is activated.
- **Preconditions:** The legal entity is known to GNL through `LegalEntityView` or is entered manually;
  the chart and calendar exist.
- **Trigger:** A new book is required for a legal entity.
- **Outcome:** A `Ledger` exists in status `Planned`; no journal can be posted to it.
- **Rules:** GNL-BR-001, GNL-BR-002
- **Acceptance criteria:**
  1. Given an active legal entity and an active chart, when a primary ledger is created with
     functional currency USD and calendar `CAL-12`, then the ledger exists in `Planned` and no period
     is `Open`.
  2. Given a legal entity that already has an active primary ledger, when a second primary ledger is
     created for the same entity, then the module rejects it with GNL-E-002.
  3. Given a ledger with a posted journal, when the functional currency is changed, then the module
     rejects it with GNL-E-015.

#### GNL-FR-002 — Maintain parallel ledgers for different accounting bases

- **Priority:** Must
- **Actors:** Financial Systems Administrator, Subsidiary Accountant
- **Statement:** The module shall allow secondary, tax, statutory, and management ledgers to be
  attached to a primary ledger, each with its own functional currency, chart of accounts, calendar,
  and accounting basis, and shall record how each book receives entries from its parent.
- **Preconditions:** The parent ledger exists and is `Active` or `Planned`.
- **Trigger:** A statutory, tax, or management book is required in addition to the primary book.
- **Outcome:** A child `Ledger` exists with `parent_ledger_id` and `derivation_mode` set to
  `COPY_POSTINGS` or `POST_ADJUSTMENTS`.
- **Rules:** GNL-BR-003, GNL-BR-004
- **Acceptance criteria:**
  1. Given a primary USD ledger, when a statutory ledger in EUR with a local chart is created as a
     child, then both ledgers exist, and a journal posted to one does not appear in the other.
  2. Given a child ledger with `derivation_mode = COPY_POSTINGS`, when a journal posts to the parent,
     then a corresponding journal is generated in the child in the child's functional currency and is
     traceable to the parent journal.
  3. Given a child ledger, when an attempt is made to make it the primary ledger of the legal entity,
     then the module rejects it with GNL-E-002.

#### GNL-FR-003 — Control ledger activation and suspension

- **Priority:** Must
- **Actors:** Financial Controller, Financial Systems Administrator
- **Statement:** The module shall activate a ledger only when it has an active `RETAINED_EARNINGS`
  mapping, an active `CURRENT_YEAR_RESULT` mapping, at least one postable account, generated periods,
  and a balanced opening balance, and shall block all posting when a ledger is `Suspended`.
- **Preconditions:** The ledger is `Planned` or `Suspended`.
- **Trigger:** The ledger is ready for use, or must be frozen.
- **Outcome:** Ledger status `Active` or `Suspended`; posting is permitted or rejected accordingly.
- **Rules:** GNL-BR-005, GNL-BR-006
- **Acceptance criteria:**
  1. Given a planned ledger with the two required purpose mappings, a postable account, generated
     periods, and opening debits equal to opening credits, when it is activated, then the ledger is
     `Active` and its first period becomes `Open` on its start date.
  2. Given a planned ledger whose opening debits exceed credits by 0.01 USD, when activation is
     attempted, then the module rejects it with GNL-E-001 and the ledger remains `Planned`.
  3. Given an `Active` ledger with an unposted draft journal, when suspension is attempted, then the
     module rejects it with GNL-E-015.

#### GNL-FR-004 — Load and post opening balances

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall record opening balances for balance-sheet accounts of a fiscal
  year, require opening debits to equal opening credits, and lock them once the ledger is activated
  or the fiscal year has begun.
- **Preconditions:** The fiscal year has no posted journals, or the opening balance is a year-end
  carry-forward generated by the module.
- **Trigger:** Initial ledger load, or the start of a new fiscal year.
- **Inputs:** One row per account: account code, debit or credit, currency, source.
- **Outcome:** `OpeningBalance` records in status `Posted` and `locked = true`.
- **Rules:** GNL-BR-007, GNL-BR-008
- **Acceptance criteria:**
  1. Given opening balances with total debits 581,000.00 USD and total credits 581,000.00 USD, when
     they are posted, then the ledger's opening trial balance is in balance and the records are
     locked.
  2. Given opening balances where a revenue account carries 12,000.00 USD, when they are posted,
     then the module rejects them with GNL-E-002 because profit-and-loss accounts cannot carry opening
     balances.
  3. Given a locked opening balance, when a correction is attempted, then the module rejects it with
     GNL-E-015 and the correction must be posted as a journal in an open period.

### 3.2 Chart of Accounts, Account Purposes, and Dimensions

#### GNL-FR-005 — Maintain the chart of accounts

- **Priority:** Must
- **Actors:** Financial Systems Administrator, Financial Controller
- **Statement:** The module shall maintain accounts in a chart of accounts with a unique account
  code, an account type (`ASSET`, `LIABILITY`, `EQUITY`, `REVENUE`, `EXPENSE`), a natural balance, a
  parent account, a postable flag, and an effective period, and shall prevent changes that would
  reinterpret posted balances.
- **Preconditions:** The chart exists.
- **Trigger:** A new account is required, or an account must be renamed or blocked.
- **Outcome:** An `Account` in status `Active`, `Blocked`, or `Archived`.
- **Rules:** GNL-BR-009, GNL-BR-010
- **Acceptance criteria:**
  1. Given an active chart, when account `640500` is created as an `EXPENSE` account with natural
     balance `DEBIT` and `is_postable = true`, then journals can post to it.
  2. Given an account with posted movements, when its account type is changed from `EXPENSE` to
     `ASSET`, then the module rejects it with GNL-E-015.
  3. Given a parent account with an active child, when the parent is made postable, then the module
     rejects it with GNL-E-002.

#### GNL-FR-006 — Enforce account posting attributes

- **Priority:** Must
- **Actors:** Financial Systems Administrator
- **Statement:** The module shall reject journal lines that use an account which is not postable, is
  blocked on the posting date, belongs to a different chart than the ledger's, or falls outside its
  effective dates.
- **Preconditions:** A journal line references an account code.
- **Trigger:** Journal validation or posting.
- **Rules:** GNL-BR-011, GNL-BR-012
- **Acceptance criteria:**
  1. Given an active postable account effective from 2026-01-01, when a journal dated 2026-04-30
     posts to it, then the line is accepted.
  2. Given an account blocked with reason "under review", when a journal posts to it, then the module
     rejects it with GNL-E-003 and identifies the account and the block reason.
  3. Given a journal dated 2025-12-15 for an account effective from 2026-01-01, when validation runs,
     then the module rejects it with GNL-E-002.

#### GNL-FR-007 — Map account purposes to accounts and designate control accounts

- **Priority:** Must
- **Actors:** Financial Systems Administrator, Financial Controller
- **Statement:** The module shall map each account purpose in the catalogue of §7.6.3 to exactly one
  account (for single-cardinality purposes) or to a controlled set of accounts (for multiple-
  cardinality purposes) per ledger and effective date, and shall designate control accounts that only
  purpose-bearing postings may reach.
- **Preconditions:** The chart contains the accounts; the ledger exists.
- **Trigger:** A new ledger, a statutory remapping, or an account restructuring.
- **Outcome:** `AccountPurposeMapping` records; control accounts flagged with `is_control = true`.
- **Rules:** GNL-BR-013, GNL-BR-014, GNL-BR-015
- **Acceptance criteria:**
  1. Given a ledger with no mapping for `AP_TRADE`, when an ACP journal carrying `AP_TRADE` is
     submitted, then the module rejects it with GNL-E-005.
  2. Given `RETAINED_EARNINGS` mapped to account `310000` from 2026-01-01, when a second active
     mapping for `RETAINED_EARNINGS` is created for the same ledger and date, then the module rejects
     it with GNL-E-002.
  3. Given account `200000` mapped as the control account for `AP_TRADE`, when a manual journal posts
     directly to `200000` without `AP_TRADE`, then the module rejects it with GNL-E-007.

#### GNL-FR-008 — Maintain dimensions and dimension values

- **Priority:** Must
- **Actors:** Financial Systems Administrator, Cost Accountant
- **Statement:** The module shall maintain dimensions and their values with effective dates, optional
  hierarchy, and legal-entity restriction, and shall reject journal lines whose dimension code or
  value is unknown, inactive, or outside its validity dates.
- **Preconditions:** The dimension exists for the ledger's scope.
- **Trigger:** A new analytical axis or value is required.
- **Outcome:** `Dimension` and `DimensionValue` records.
- **Rules:** GNL-BR-016, GNL-BR-017
- **Acceptance criteria:**
  1. Given dimension `COST_CENTER` with values `CC-100` and `CC-200`, when a journal line carries
     `{"COST_CENTER": "CC-100"}`, then the line is accepted.
  2. Given a value valid to 2026-03-31, when a journal dated 2026-04-15 uses it, then the module
     rejects it with GNL-E-008.
  3. Given a dimension with `requires_balanced_posting = true`, when a standard journal debits `CC-100`
     by 1,000.00 and credits `CC-200` by 1,000.00, then the module rejects it with GNL-E-001.

#### GNL-FR-009 — Enforce dimension requirements per account

- **Priority:** Must
- **Actors:** Financial Systems Administrator, General Ledger Accountant
- **Statement:** The module shall require configured dimensions on journal lines according to the
  account type and the account's own requirement set, and shall not accept a journal where a required
  dimension is missing.
- **Preconditions:** Dimension requirements are configured for the account or account type.
- **Trigger:** Journal validation at submit and at post.
- **Rules:** GNL-BR-018, GNL-BR-019
- **Acceptance criteria:**
  1. Given `COST_CENTER` is required for all `EXPENSE` accounts, when an expense line without a cost
     centre is submitted, then the module rejects it with GNL-E-008.
  2. Given `PROJECT` is required only for account `150100`, when a line posts to `640000` without a
     project, then the line is accepted.
  3. Given a required dimension value that is blocked, when the journal is submitted, then the module
     rejects it with GNL-E-008.

### 3.3 Fiscal Calendar and Periods

#### GNL-FR-010 — Define fiscal calendars and generate periods

- **Priority:** Must
- **Actors:** Financial Systems Administrator
- **Statement:** The module shall generate, for each fiscal year of a ledger, consecutive normal
  periods and any configured adjustment periods from the ledger's fiscal calendar, with no gap and no
  overlap, and shall keep them in status `Future` until opened.
- **Preconditions:** A calendar exists with a year variant, periods per year, and adjustment periods.
- **Trigger:** A new fiscal year is required for a ledger.
- **Outcome:** `AccountingPeriod` records for the year in status `Future`.
- **Rules:** GNL-BR-020, GNL-BR-021
- **Acceptance criteria:**
  1. Given calendar `CAL-12` with 12 normal periods and one adjustment period, when fiscal year 2026
     is generated for a ledger, then 13 periods exist, period 12 ends 2026-12-31, and period 13 is
     dated 2026-12-31 with type `ADJUSTMENT`.
  2. Given generated periods for 2026, when generation is repeated, then the module does not create
     duplicates and reports the existing periods.
  3. Given a calendar with a second adjustment period, when the periods are generated, then period 14
     exists and only one adjustment period may be open at a time (GNL-E-010 otherwise).

#### GNL-FR-011 — Control period status and the posting gate

- **Priority:** Must
- **Actors:** Financial Controller, Close Coordinator, General Ledger Accountant
- **Statement:** The module shall accept a posting only when its period is `Open`, or `SoftClosed`
  with adjustment authority, or an `ADJUSTMENT` period with year-end authority, and shall reject
  postings to `Future`, `Closed`, and `PermanentlyClosed` periods with a business error naming the
  period and its status.
- **Preconditions:** The period exists for the ledger.
- **Trigger:** Journal posting or reversal.
- **Rules:** GNL-BR-022, GNL-BR-023, GNL-BR-024
- **Acceptance criteria:**
  1. Given period 2026-04 is `Open`, when a balanced journal dated 2026-04-30 posts, then it is
     accepted and the period movement increases.
  2. Given period 2026-03 is `Closed`, when a journal dated 2026-03-31 posts, then the module rejects
     it with GNL-E-009 and the journal remains unposted.
  3. Given period 2026-04 is `SoftClosed`, when a user without adjustment authority posts a normal
     journal, then the module rejects it with GNL-E-009; the same journal with adjustment authority and
     a reason code is accepted.

#### GNL-FR-012 — Reopen a closed period with authority and evidence

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer
- **Statement:** The module shall reopen a `SoftClosed` period with controller authority, and a
  `Closed` period with controller authority plus CFO approval when the period was already signed off,
  in each case with a reason code and a written justification, within the configured reopen window,
  and shall record the actor, timestamp, prior status, new status, and reason as permanent audit
  evidence.
- **Preconditions:** The period is `SoftClosed` or `Closed`; the fiscal year is not permanently
  closed.
- **Trigger:** A correction must be posted to a closed period.
- **Outcome:** Period status `Open`; `reopen_count` incremented; `evt.gnl.period.status_changed`
  published.
- **Rules:** GNL-BR-025, GNL-BR-026
- **Acceptance criteria:**
  1. Given period 2026-05 is `Closed` and the reopen window is 5 days, when the controller reopens it
     with CFO approval on 2026-06-03 with reason `AUDIT_ADJUSTMENT`, then the period is `Open`, the
     reopen is evidenced, and a subsequent journal posts to it.
  2. Given a `Closed` period and an actor without reopen authority, when reopen is attempted, then the
     module rejects it with GNL-E-014.
  3. Given a `PermanentlyClosed` period, when reopen is attempted, then the module rejects it with
     GNL-E-010 and the period remains permanently closed.

#### GNL-FR-013 — Maintain adjustment periods

- **Priority:** Should
- **Actors:** Financial Controller, General Ledger Accountant
- **Statement:** The module shall restrict adjustment periods to journals of entry type `ADJUSTMENT`,
  `YEAR_END`, `ELIMINATION`, or `RECLASSIFICATION`, and to reversals of such entries, each with a
  reason code, shall require year-end authority to post to them, and shall close them as part of the
  fiscal-year close.
- **Preconditions:** The ledger's calendar defines at least one adjustment period.
- **Trigger:** A year-end adjustment must be separated from normal-period activity.
- **Rules:** GNL-BR-027, GNL-BR-028
- **Acceptance criteria:**
  1. Given adjustment period 13 for 2026 is `Open`, when an `ADJUSTMENT` journal with reason code
     `YEAR_END_TAX` posts, then it is accepted and appears separately from period 12 in the trial
     balance.
  2. Given the same period, when a `STANDARD` journal posts without year-end authority, then the
     module rejects it with GNL-E-011.
  3. Given the fiscal year is closed, when the adjustment period still shows an unposted draft, then
     the year-end run blocks with GNL-E-026.

### 3.4 Manual Journals

#### GNL-FR-014 — Capture a manual journal

- **Priority:** Must
- **Actors:** General Ledger Accountant, Subsidiary Accountant, Treasury Accountant
- **Statement:** The module shall capture a manual journal with a ledger, posting date, document date,
  description, transaction currency, at least two lines carrying an account, an account purpose,
  debit or credit, dimensions, and optional partner, tax code, memo, attachment, reason code, and
  statistical line with a quantity and no financial amount, and shall hold it in status `Draft` until
  submitted.
- **Preconditions:** The ledger is `Active`; the chart and purposes are configured.
- **Trigger:** A business event must be recorded directly in the ledger.
- **Outcome:** `JournalEntry` in `Draft` with a reserved journal number.
- **Rules:** GNL-BR-029, GNL-BR-030, GNL-BR-031
- **Acceptance criteria:**
  1. Given an active ledger, when a two-line journal debiting `620000` rent 3,500.00 USD and crediting
     `210000` accrued liabilities 3,500.00 USD is captured for 2026-04-30, then a `Draft` journal
     exists with two balanced lines.
  2. Given a journal with a single line, when it is submitted, then the module rejects it with
     GNL-E-001.
  3. Given a journal whose debit total is 3,500.00 USD and credit total is 3,450.00 USD, when
     submission is attempted, then the module rejects it with GNL-E-001 and states the difference of
     50.00 USD.
  4. Given a balanced two-line journal with an additional statistical line of 1,000.0 m², when it is
     captured, then the statistical line carries zero debit and credit, is stored with its quantity,
     and the journal remains balanced.

#### GNL-FR-015 — Approve a manual journal under the approval matrix

- **Priority:** Must
- **Actors:** Journal Approver, Financial Controller, Chief Financial Officer
- **Statement:** The module shall require approval for manual journals at or above the configured
  threshold, apply the configured approval steps by amount band and entry type, and reject an approval
  by the preparer or by an actor who does not hold the required role.
- **Preconditions:** The journal is `Submitted`; an approval policy applies.
- **Trigger:** Submission of a journal above threshold.
- **Outcome:** `Approved` journal with approval evidence, or `Rejected` with reason.
- **Rules:** GNL-BR-032, GNL-BR-033, GNL-BR-034
- **Acceptance criteria:**
  1. Given a threshold of 10,000.00 USD, when a journal of 12,500.00 USD is submitted, then it requires
     controller approval before posting.
  2. Given the same journal, when the preparer attempts to approve it, then the module rejects the
     approval with GNL-E-016.
  3. Given a threshold of 10,000.00 USD and a journal of 4,000.00 USD below that threshold with approval
     not required by entry type, when it
     is submitted, then it proceeds directly to `Approved` with the system approval step recorded.

#### GNL-FR-016 — Post a manual journal

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall post an approved journal only after revalidating balance, accounts,
  purposes, dimensions, control-account restrictions, and period status at the posting date, and shall
  make the posted journal immutable.
- **Preconditions:** Journal is `Approved`.
- **Trigger:** Posting is requested.
- **Outcome:** `Posted` journal; account balances updated; `evt.gnl.journal.posted` published.
- **Rules:** GNL-BR-035, GNL-BR-036, GNL-BR-037, GNL-BR-038
- **Acceptance criteria:**
  1. Given an approved journal dated 2026-04-30 for 3,500.00 USD in an open period, when it is posted,
     then the accrued liabilities account increases by 3,500.00 and the journal becomes immutable.
  2. Given an approved foreign-currency journal with transaction lines of 333.33 EUR, 333.33 EUR, and
     333.34 EUR at rate 1.0869565 to USD, when it is posted, then the functional lines are 362.32,
     362.32, and 362.33 USD, the 0.01 USD residual is posted to the `ROUNDING` purpose, and the
     journal balances at 1,086.97 USD.
  3. Given an approved journal whose period was closed after approval, when posting is attempted, then
     the module rejects it with GNL-E-009 and the journal remains `Approved`.

#### GNL-FR-017 — Reverse a posted journal

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall reverse a posted journal by creating a new journal that mirrors every
  line with debit and credit exchanged, references the original, carries a reason code, and posts to a
  period selected by the configured reversal rule, and shall prevent a second reversal of the same
  journal.
- **Preconditions:** The original journal is `Posted` and not already `Reversed`.
- **Trigger:** A posted entry must be corrected or cancelled.
- **Outcome:** Reversal journal `Posted`; original status `Reversed`; `evt.gnl.journal.reversed`.
- **Rules:** GNL-BR-039, GNL-BR-040, GNL-BR-041
- **Acceptance criteria:**
  1. Given a posted journal of 3,500.00 USD in period 2026-04 and reversal rule `SAME_PERIOD`, when it
     is reversed on 2026-04-30, then a reversal journal exists with reversed debit and credit, both
     journals net to zero, and the original is `Reversed`.
  2. Given the same journal and reversal rule `NEXT_PERIOD`, when it is reversed at period close, then
     the reversal posts on 2026-05-01 in period 2026-05.
  3. Given an already reversed journal, when a second reversal is attempted, then the module rejects it
     with GNL-E-015.

#### GNL-FR-018 — Maintain and use journal templates

- **Priority:** Should
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall maintain versioned journal templates with fixed and variable lines,
  default dimensions, and default purpose mappings, and shall use a template only in the ledger for
  which it is defined.
- **Preconditions:** The ledger is `Active`.
- **Trigger:** A recurring journal layout is needed.
- **Outcome:** `JournalTemplate` in `Draft`, `Active`, or `Retired`.
- **Rules:** GNL-BR-042, GNL-BR-043
- **Acceptance criteria:**
  1. Given an active template with one fixed debit of 1,200.00 USD and one variable credit, when a
     journal is created from it with a variable amount of 1,200.00 USD, then the journal balances and
     references the template version.
  2. Given a template whose fixed lines do not balance when variable lines are zero, when activation
     is attempted, then the module rejects it with GNL-E-001.
  3. Given a template retired after use, when a new journal is created from it, then the module rejects
     it with GNL-E-015 while existing journals remain readable.

### 3.5 Journal Acceptance from Subledgers

#### GNL-FR-019 — Accept a single inbound journal

- **Priority:** Must
- **Actors:** Posting Source (service actor), General Ledger Accountant
- **Statement:** The module shall accept a journal submitted under the contract of §7.2 and §7.6,
  validate its envelope, source registration, lines, account purposes, control movement, dimensions,
  rate, and period, and post it exactly once, returning either a posted journal identifier or a
  business rejection naming the reason.
- **Preconditions:** The source is registered and `Active`; the ledger is `Active`; the envelope
  version is supported.
- **Trigger:** Receipt of a journal submission from a posting source.
- **Inputs:** Journal envelope per §7.6.1 containing exactly one journal.
- **Outcome:** Journal `Posted` with `source_event_id` recorded, or a rejection result with a GNL error.
- **Rules:** GNL-BR-044, GNL-BR-045, GNL-BR-046, GNL-BR-047
- **Interfaces:** EXT-GNL-ACP-01, EXT-GNL-ACR-01, EXT-GNL-CSB-01, EXT-GNL-FAS-01, EXT-GNL-PYR-01,
  EXT-GNL-PDC-01, EXT-GNL-MCR-01
- **Acceptance criteria:**
  1. Given an ACP supplier-invoice journal with debits and credits of 1,000.00 USD in an open period,
     when it is submitted, then GNL posts it once, returns `journal_id` and `journal_number`, and the
     ACP control account increases by 1,000.00 USD.
  2. Given the same journal with a line total debit of 1,000.00 USD and credit of 999.99 USD, when it
     is submitted, then GNL rejects it with GNL-E-001 and posts nothing.
  3. Given a journal whose declared `AP_TRADE` control movement is 1,000.00 USD but whose `AP_TRADE`
     line is 900.00 USD, when it is submitted, then GNL rejects it with GNL-E-006.

#### GNL-FR-020 — Accept a batch with per-journal results

- **Priority:** Must
- **Actors:** Posting Source (service actor)
- **Statement:** The module shall accept a batch of journals, evaluate each journal independently
  unless the batch is declared atomic, post every valid journal, reject only the invalid journals,
  and return a result for every journal with its own status, journal identifier, and error.
- **Preconditions:** The batch size does not exceed the source's configured maximum.
- **Trigger:** A posting source submits more than one journal in one envelope.
- **Outcome:** A result list in journal order; accepted journals posted; rejected journals not posted.
- **Rules:** GNL-BR-048, GNL-BR-049, GNL-BR-050
- **Acceptance criteria:**
  1. Given a non-atomic batch of three journals where the second has a closed-period date, when it is
     submitted, then journals one and three are posted, journal two is rejected with GNL-E-009, and the
     response returns `accepted_count = 2` and `rejected_count = 1`.
  2. Given an atomic batch with the same three journals, when it is submitted, then no journal is
     posted and the response returns the first business error with `posted_count = 0`.
  3. Given a batch of 600 journals for a source whose maximum is 500, when it is submitted, then the
     whole envelope is rejected with GNL-E-027 and nothing is posted.

#### GNL-FR-021 — Replay a source event idempotently

- **Priority:** Must
- **Actors:** Posting Source (service actor)
- **Statement:** The module shall identify a source event by `ledger_id` and `source_event_id`, return
  the original posted journal with `duplicate = true` when an identical event is replayed, post nothing
  new, and reject a replay whose payload differs from the original.
- **Preconditions:** A journal with the same `source_event_id` exists or does not exist.
- **Trigger:** A posting source retries after a timeout or after a lost response.
- **Outcome:** Original result returned; no double posting; or GNL-E-004 when the payload conflicts.
- **Rules:** GNL-BR-051, GNL-BR-052, GNL-BR-053
- **Acceptance criteria:**
  1. Given a journal accepted for source event `SE-1001`, when the identical envelope is replayed,
     then GNL returns the same `journal_id` with `duplicate = true` and the account balance is unchanged.
  2. Given the same source event replayed with a different amount, when the replay is received, then
     GNL rejects it with GNL-E-004 and leaves the original journal unchanged.
  3. Given the same `source_event_id` submitted to a different ledger, when it is accepted, then GNL
     posts it as a distinct journal because idempotency is scoped per ledger.

#### GNL-FR-022 — Reconcile subledger source events to posted journals

- **Priority:** Must
- **Actors:** General Ledger Accountant, Close Coordinator, Internal Auditor
- **Statement:** The module shall record the source-event count and control-account balance declared
  by each posting source for a period, compare them with the journals actually posted for that source
  and period, and report missing, excess, and rejected source events as a reconciliation break.
- **Preconditions:** Journals exist for the source and period, or the source certifies a zero balance.
- **Trigger:** Period-end close, or an on-demand reconciliation request.
- **Outcome:** A reconciliation result per source and control purpose with counts, amounts, and breaks.
- **Rules:** GNL-BR-054, GNL-BR-055
- **Interfaces:** EXT-GNL-ACP-03, EXT-GNL-ACR-03, EXT-GNL-CSB-03, EXT-GNL-FAS-03, EXT-GNL-PYR-03,
  EXT-GNL-PDC-03
- **Acceptance criteria:**
  1. Given ACP certifies 42 posted invoices and an `AP_TRADE` closing balance of 86,500.00 USD for
     2026-04 and GNL's `AP_TRADE` control balance is 86,500.00 USD, when reconciliation runs, then it
     reports `Reconciled` with zero difference.
  2. Given ACP certifies 42 events but GNL holds 41 journals, when reconciliation runs, then it reports a
     break of one missing source event and the period close gate fails with GNL-E-024.
  3. Given a source event rejected earlier at posting, when reconciliation runs, then the rejection is
     reported as an open item with its error code and the source is asked to resubmit or reverse.

### 3.6 Recurring Journals

#### GNL-FR-023 — Define a recurring journal

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall define a recurring journal with balanced template lines, a frequency
  and interval, a start date, an optional end date, an amount mode (`FIXED` or `VARIABLE`), an
  auto-reversal flag and reversal rule, a missed-run policy, and an approval requirement, and shall
  compute the next run date.
- **Preconditions:** The ledger is `Active`; the template lines reference valid accounts or purposes.
- **Trigger:** A periodic entry must be generated automatically.
- **Outcome:** `RecurringJournal` in `Draft` or `Active`.
- **Rules:** GNL-BR-056, GNL-BR-057
- **Acceptance criteria:**
  1. Given a monthly recurring journal starting 2026-01-31 with no end date, when it is activated,
     then `next_run_date` is 2026-01-31.
  2. Given a recurring journal whose lines balance to 0.00 USD, when activation is attempted with
     `FIXED` amounts, then it is rejected with GNL-E-001.
  3. Given an end date of 2026-06-30, when the occurrence of 2026-06-30 has been generated, then the
     recurring journal becomes `Completed` and no further occurrence is generated.

#### GNL-FR-024 — Generate recurring journal occurrences with missed-run handling

- **Priority:** Must
- **Actors:** General Ledger Accountant
- **Statement:** The module shall generate one journal per due occurrence of an active recurring
  journal, record the occurrence date on the journal, apply the configured missed-run policy when a run
  date has passed, and never generate the same occurrence twice.
- **Preconditions:** The recurring journal is `Active`; the occurrence period accepts posting.
- **Trigger:** Scheduled generation run, or an actor's generation request.
- **Outcome:** Posted or draft journals per occurrence, with `source_document_id` referencing the
  recurring journal.
- **Rules:** GNL-BR-058, GNL-BR-059, GNL-BR-060
- **Acceptance criteria:**
  1. Given a monthly recurring journal with a fixed debit of 2,000.00 USD, when April 2026 is
     generated, then one journal dated 2026-04-30 exists with the fixed lines and `next_run_date`
     becomes 2026-05-31.
  2. Given the generation job did not run in May and June and the missed-run policy is `CATCH_UP`,
     when generation runs on 2026-07-05, then journals dated 2026-05-31 and 2026-06-30 are generated
     and the July occurrence remains scheduled.
  3. Given the same occurrence is generated twice, when the second request runs, then no second journal
     is created and the existing journal identifier is returned.

#### GNL-FR-025 — Change, suspend, or end a recurring journal

- **Priority:** Should
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall apply changes to an active recurring journal only from a stated
  effective date, preserve the version used by already generated journals, and record suspension,
  resumption, and cancellation with actor and reason.
- **Preconditions:** The recurring journal exists and is not `Completed`.
- **Trigger:** A change in amount, account, schedule, or business need.
- **Outcome:** New version effective from the stated date; prior journals unchanged.
- **Rules:** GNL-BR-061, GNL-BR-062
- **Acceptance criteria:**
  1. Given an active recurring journal with a 2,000.00 USD monthly amount, when the amount is changed
     to 2,500.00 USD effective 2026-07-01, then the July occurrence is 2,500.00 USD and the June
     occurrence remains 2,000.00 USD.
  2. Given a suspended recurring journal, when a generation run executes, then no occurrence is
     generated and the suspension is reported in the generation log.
  3. Given a recurring journal with a generated journal for the current period, when cancellation is
     attempted, then the module rejects it with GNL-E-015 until the generated journal is reversed.

### 3.7 Allocations and Distributions

#### GNL-FR-026 — Define an allocation rule

- **Priority:** Must
- **Actors:** Cost Accountant, Financial Controller
- **Statement:** The module shall define an allocation rule with a pool, at least two targets, an
  allocation method (`FIXED_PERCENTAGE`, `DRIVER`, `STEP_DOWN`, `RECIPROCAL`), a basis, a residual
  method, and an offset purpose, and shall validate that fixed percentages sum to 100 percent and that
  step-down sequences are acyclic.
- **Preconditions:** The ledger is `Active`; pool accounts and target dimensions exist.
- **Trigger:** Costs or revenues must be distributed on a repeatable basis.
- **Outcome:** `AllocationRule` in `Draft` or `Active`.
- **Rules:** GNL-BR-063, GNL-BR-064, GNL-BR-065
- **Acceptance criteria:**
  1. Given fixed percentages 50.0000, 30.0000, and 20.0000, when the rule is activated, then it is
     accepted and the pool is allocable.
  2. Given fixed percentages 50.0000, 30.0000, and 19.9999, when activation is attempted, then the
     module rejects it with GNL-E-017.
  3. Given a step-down rule where target A is sequenced after target B and B after A, when activation
     is attempted, then the module rejects it with GNL-E-017.

#### GNL-FR-027 — Run fixed-percentage and driver-based allocations

- **Priority:** Must
- **Actors:** Cost Accountant, General Ledger Accountant
- **Statement:** The module shall calculate each target's share of the pool from fixed percentages or
  from driver values, round each share to the functional currency minor unit, assign any rounding
  residual according to the configured residual method, and produce a balanced allocation journal
  whose debits and credits equal the pool amount.
- **Preconditions:** The rule is `Active`; the period is `Open` or `SoftClosed` with authority; the pool
  has a non-zero balance in the period.
- **Trigger:** Allocation is requested during close or on demand.
- **Outcome:** `AllocationRun` in `Calculated` or `Posted` with shares, residual, and journal.
- **Rules:** GNL-BR-066, GNL-BR-067, GNL-BR-068
- **Acceptance criteria:**
  1. Given a pool of 100,000.00 USD and three targets with equal driver values, when the allocation is
     calculated, then each target receives 33,333.33 USD and the 0.01 USD residual is added to the
     target selected by the residual method, giving shares of 33,333.34, 33,333.33, 33,333.33 and a
     balanced journal of 100,000.00 USD.
  2. Given driver values 17, 11, and 6 for a pool of 100,000.00 USD, when the allocation is calculated,
     then the shares are 50,000.00, 32,352.94, and 17,647.06 USD and their sum is 100,000.00 USD.
  3. Given a pool of 100,000.00 USD and a target set whose rounded shares sum to 99,999.99 USD when the
     residual method is `ROUNDING_ACCOUNT`, when the run is posted, then the 0.01 USD residual posts to
     the `ROUNDING` purpose and the journal balances.

#### GNL-FR-028 — Run step-down and reciprocal allocations

- **Priority:** Should
- **Actors:** Cost Accountant, General Ledger Accountant
- **Statement:** The module shall allocate service-department pools in sequence for step-down rules,
  and shall solve reciprocal allocations iteratively until the change in every share is within the
  configured tolerance, recording the iteration count and final delta.
- **Preconditions:** The rule is `Active`; drivers for every service relationship exist; the period
  accepts posting.
- **Trigger:** Close of a period that requires service-cost distribution.
- **Outcome:** `AllocationRun` with sequenced or converged shares and a balanced journal.
- **Rules:** GNL-BR-069, GNL-BR-070, GNL-BR-071
- **Acceptance criteria:**
  1. Given an IT pool of 60,000.00 USD allocated 20 percent to Facilities and 80 percent to production,
     and a Facilities pool of 40,000.00 USD, when the step-down runs, then Facilities receives 12,000.00
     USD, its pool becomes 52,000.00 USD, and production receives 30,000.00 + 18,000.00 + 31,200.00 +
     20,800.00 = 100,000.00 USD.
  2. Given reciprocal cross-charges of 20 percent from IT to Facilities and 10 percent from Facilities
     to IT, when the run converges, then the total allocated equals 100,000.00 USD and the iteration
     count and final delta are recorded on the run.
  3. Given a reciprocal rule that does not converge within the configured maximum iterations, when the
     run executes, then it fails with GNL-E-019 and no journal is produced.

#### GNL-FR-029 — Review, post, and reverse an allocation run

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall present a calculated allocation run for review with pool amount,
  shares, residual, and targets, post it only once per rule and period, and reverse a posted run with a
  mirrored journal before allowing a replacement run.
- **Preconditions:** The run is `Calculated` or `Posted`.
- **Trigger:** Close procedure, or a correction to a posted allocation.
- **Outcome:** Run `Posted` or `Reversed`; journal posted or reversed.
- **Rules:** GNL-BR-072, GNL-BR-073
- **Acceptance criteria:**
  1. Given a calculated run of 100,000.00 USD, when it is posted, then exactly one allocation journal
     exists for the rule and period and the run shows `Posted`.
  2. Given a posted run, when a second run for the same rule and period is posted without reversing
     the first, then the module rejects it with GNL-E-018.
  3. Given a posted run, when it is reversed and a new run is calculated, then the new run posts
     successfully and both journals remain traceable.

### 3.8 Accruals and Deferrals

#### GNL-FR-030 — Create an accrual or deferral schedule

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall create a schedule for a prepaid expense, deferred revenue, or accrual
  with a total amount, a start and end date, a spreading basis, an installment count, a target account,
  and an offset purpose, and shall require the installments to sum exactly to the total.
- **Preconditions:** The ledger is `Active`; the offset purpose is mapped; the target account is
  postable.
- **Trigger:** A payment or receipt covers more than one accounting period.
- **Outcome:** `AccrualSchedule` in `Draft` with computed installments.
- **Rules:** GNL-BR-074, GNL-BR-075
- **Acceptance criteria:**
  1. Given a prepaid insurance premium of 24,000.00 USD for 2026-04-01 to 2027-03-31 spread equally
     over 12 months, when the schedule is created, then 12 installments of 2,000.00 USD exist and their
     sum is 24,000.00 USD.
  2. Given a total of 10,000.00 USD over 3 months with a custom split of 4,000.00, 3,000.00, and
     2,500.00 USD, when the schedule is created, then the module rejects it with GNL-E-020 and states the
     500.00 USD difference.
  3. Given an end date earlier than the start date, when the schedule is created, then the module
     rejects it with GNL-E-020.

#### GNL-FR-031 — Generate and reverse schedule installments

- **Priority:** Must
- **Actors:** General Ledger Accountant
- **Statement:** The module shall generate each installment in its period, post the release or accrual
  journal, optionally generate the configured auto-reversal, and reduce the remaining amount, and shall
  not generate an installment twice for the same period.
- **Preconditions:** The schedule is `Active`; the installment period accepts posting.
- **Trigger:** Period open, or an explicit generation request.
- **Outcome:** Installment journal posted, `remaining_amount` reduced, schedule `Completed` when zero.
- **Rules:** GNL-BR-076, GNL-BR-077, GNL-BR-078
- **Acceptance criteria:**
  1. Given an active schedule with a 2,000.00 USD monthly release and auto-reversal off, when the April
     installment is generated, then 2,000.00 USD is released from prepaid expense to insurance expense
     and `remaining_amount` becomes 22,000.00 USD.
  2. Given the same schedule after nine installments, when the December installment is generated, then
     cumulative released expense is 18,000.00 USD and the remaining prepaid balance is 6,000.00 USD.
  3. Given an installment already generated for 2026-04, when generation is requested again for that
     period, then no second journal is created and the existing journal is reported.

#### GNL-FR-032 — Terminate or adjust a schedule early

- **Priority:** Should
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall terminate a schedule before its end date by posting the remaining
  unamortized amount in the termination period, and shall adjust a schedule by revising future
  installments without changing installments already posted.
- **Preconditions:** The schedule is `Active`; a termination or adjustment reason is recorded.
- **Trigger:** Contract termination, refund, or a change in the deferral period.
- **Outcome:** Schedule `Terminated` with a final journal, or revised future installments.
- **Rules:** GNL-BR-079, GNL-BR-080
- **Acceptance criteria:**
  1. Given a schedule with 6,000.00 USD unamortized at 2026-09-30, when it is terminated effective
     2026-09-30 with controller approval, then a 6,000.00 USD release is posted in September and the
     schedule is `Terminated` with `remaining_amount = 0.00`.
  2. Given a schedule with installments posted through 2026-06, when the total is adjusted downward by
     3,000.00 USD effective 2026-07, then only the remaining installments change and posted amounts are
     preserved.
  3. Given a termination without approval, when it is submitted, then the module rejects it with
     GNL-E-013.

### 3.9 Intercompany Accounting

#### GNL-FR-033 — Post a balanced intercompany journal

- **Priority:** Must
- **Actors:** Subsidiary Accountant, Treasury Accountant, Financial Controller
- **Statement:** The module shall post an intercompany transaction as a pair of entries — a due-from
  entry in the creditor ledger and a due-to entry in the debtor ledger — with the same transaction
  currency amount, counterparty legal entity, document reference, and pricing markup, and shall reject
  a pair whose two sides do not agree.
- **Preconditions:** Both ledgers are `Active` or the counterparty ledger is external; the
  `INTERCOMPANY_RECEIVABLE` and `INTERCOMPANY_PAYABLE` purposes are mapped.
- **Trigger:** A sale, service charge, cost recharge, or loan between legal entities.
- **Outcome:** `IntercompanyPair` in status `Open` with due-from and due-to journals.
- **Rules:** GNL-BR-081, GNL-BR-082, GNL-BR-083
- **Acceptance criteria:**
  1. Given a 12,000.00 USD service charge from entity A to entity B, when the pair is posted, then A
     records a due-from of 12,000.00 USD and revenue of 12,000.00 USD, B records expense of 12,000.00
     USD and a due-to of 12,000.00 USD, and the pair is `Open`.
  2. Given the same transaction where A's due-from is 12,000.00 USD and B's due-to is 11,950.00 USD,
     when the pair is validated, then the module rejects it with GNL-E-021.
  3. Given a pair with a 10 percent markup on a 10,000.00 USD cost, when it is posted, then the charge
     is 11,000.00 USD and the markup percentage is stored on the pair.

#### GNL-FR-034 — Match intercompany due-to and due-from balances

- **Priority:** Must
- **Actors:** Subsidiary Accountant, General Ledger Accountant
- **Statement:** The module shall match each due-from balance against the corresponding due-to balance
  by counterparty, document reference, and transaction currency, classify the pair as `Matched`,
  `PartiallyMatched`, or `Disputed`, and quantify any difference against the configured tolerance.
- **Preconditions:** At least one intercompany pair exists with both sides posted.
- **Trigger:** Period-end intercompany reconciliation, or an on-demand match.
- **Outcome:** Updated `match_status`, `matching_amount`, and `difference` per pair.
- **Rules:** GNL-BR-084, GNL-BR-085
- **Acceptance criteria:**
  1. Given a pair with 12,000.00 USD on both sides, when matching runs, then the pair is `Matched` with
     `difference = 0.00`.
  2. Given a pair where the counterparty recorded 11,950.00 USD, when matching runs with tolerance
     0.00, then the pair is `Disputed` with a difference of 50.00 USD and is reported.
  3. Given a pair where only the creditor side is posted, when matching runs, then the pair remains
     `Unmatched` and is listed as an open intercompany item.

#### GNL-FR-035 — Eliminate intercompany balances and unrealised margin

- **Priority:** Must
- **Actors:** Financial Controller, General Ledger Accountant
- **Statement:** The module shall produce elimination journals that remove matched intercompany
  receivable and payable balances, intercompany revenue and expense, and unrealised intercompany margin
  held in inventory, and shall do so only for pairs classified `Matched`.
- **Preconditions:** The pair is `Matched`; the elimination period is `Open`.
- **Trigger:** Group reporting close.
- **Outcome:** `ELIMINATION` journal posted; pair status `Eliminated`.
- **Rules:** GNL-BR-086, GNL-BR-087, GNL-BR-088
- **Acceptance criteria:**
  1. Given a matched pair of 12,000.00 USD, when elimination runs, then the elimination journal debits
     `INTERCOMPANY_PAYABLE` 12,000.00 and credits `INTERCOMPANY_RECEIVABLE` 12,000.00, and separately
     debits revenue 12,000.00 and credits expense 12,000.00, totalling 24,000.00 on each side.
  2. Given a sale of 12,000.00 USD with a cost of 10,000.00 USD where half the goods remain in the
     buyer's inventory, when margin elimination runs, then 1,000.00 USD of unrealised margin is removed
     from inventory and cost of sales.
  3. Given an `Unmatched` pair, when elimination is attempted, then the module rejects it with GNL-E-022.

#### GNL-FR-036 — Settle an intercompany balance

- **Priority:** Should
- **Actors:** Treasury Accountant, Subsidiary Accountant
- **Statement:** The module shall settle a matched intercompany balance by posting a settlement pair
  that reduces due-from and due-to and records the cash or clearing movement, and shall prevent
  settlement of a disputed or unmatched pair without controller override.
- **Preconditions:** The pair is `Matched` and open.
- **Trigger:** Cash settlement or intercompany netting.
- **Outcome:** Settlement journals posted; pair status `Settled`.
- **Rules:** GNL-BR-089, GNL-BR-090
- **Acceptance criteria:**
  1. Given a matched pair of 12,000.00 USD, when it is settled in full, then the due-from and due-to
     balances return to zero and the pair is `Settled`.
  2. Given a partial settlement of 5,000.00 USD, when it is posted, then 7,000.00 USD remains open on
     both sides and the pair stays `Matched`.
  3. Given a `Disputed` pair, when settlement is attempted without override, then the module rejects it
     with GNL-E-022.

### 3.10 Reclassification and Prior-Period Correction

#### GNL-FR-037 — Post a reclassification journal

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall post a reclassification journal that moves an amount between accounts
  or dimensions within the same period without changing the period's profit or loss, and shall require
  a reason code and approval under the journal approval matrix.
- **Preconditions:** The period is `Open` or `SoftClosed` with authority.
- **Trigger:** An amount was posted to the wrong account or dimension.
- **Outcome:** `RECLASSIFICATION` journal posted; affected balances revised; profit unchanged.
- **Rules:** GNL-BR-091, GNL-BR-092
- **Acceptance criteria:**
  1. Given 4,000.00 USD of rent recorded in `640000` that belongs in `620000`, when a reclassification
     journal is posted, then `620000` increases by 4,000.00, `640000` decreases by 4,000.00, and total
     expenses are unchanged.
  2. Given a reclassification that would change the net result, when it is submitted, then the module
     rejects it with GNL-E-001.
  3. Given a reclassification without a reason code, when it is submitted, then the module rejects it
     with GNL-E-001.

#### GNL-FR-038 — Correct a prior-period error

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer
- **Statement:** The module shall record a material prior-period error as a prior-period adjustment that
  posts to the `PRIOR_PERIOD_ADJUSTMENT` purpose mapped to retained earnings, requires controller or
  CFO approval and a reason code, and reports the adjustment separately from current-year profit or
  loss.
- **Preconditions:** The error relates to a prior fiscal year; the current period is `Open` or the prior
  year's adjustment period is open with authority.
- **Trigger:** Discovery of an error after the prior year's statements were approved.
- **Outcome:** `ADJUSTMENT` journal posted to retained earnings; disclosure record created.
- **Rules:** GNL-BR-093, GNL-BR-094, GNL-BR-095
- **Acceptance criteria:**
  1. Given depreciation understated by 4,000.00 USD in 2025, discovered in 2026, when the prior-period
     adjustment posts, then retained earnings decreases by 4,000.00 USD, 2026 profit is unchanged, and
     the adjustment is disclosed as prior-period.
  2. Given the same correction with an actor who is not the controller or CFO, when approval is
     attempted, then the module rejects it with GNL-E-014.
  3. Given a prior-period adjustment posted to a profit-and-loss account, when it is submitted, then the
     module rejects it with GNL-E-001.

### 3.11 Period-End Close

#### GNL-FR-039 — Maintain a close checklist with dependencies and owners

- **Priority:** Must
- **Actors:** Close Coordinator, Financial Controller
- **Statement:** The module shall provide a close checklist per ledger and period with sequenced tasks,
  an owner role, task dependencies, a blocking flag, and a gate type, and shall prevent a task from
  completing while its dependencies are open.
- **Preconditions:** The ledger is `Active`; the period is `Open` or `SoftClosed`.
- **Trigger:** Start of the period-end close.
- **Outcome:** `CloseRun` in `InProgress` with a snapshotted `CloseTask` list.
- **Rules:** GNL-BR-096, GNL-BR-097
- **Acceptance criteria:**
  1. Given a checklist of eight tasks where "Reconcile ACP control" depends on "ACP subledger closed",
     when the ACP subledger task is open, then the reconciliation task cannot be completed.
  2. Given a blocking gate task, when an actor attempts to waive it, then the module rejects it with
     GNL-E-023.
  3. Given a completed task, when a later task's dependency is reopened, then the later task returns to
     `Blocked` and is reported.

#### GNL-FR-040 — Enforce subledger reconciliation gates before close

- **Priority:** Must
- **Actors:** Close Coordinator, Financial Controller, General Ledger Accountant
- **Statement:** The module shall evaluate, for every posting source and control purpose, whether the
  GNL control-account balance equals the subledger's certified control total for the period within the
  configured tolerance, and shall block the close when any gate fails.
- **Preconditions:** Journals and certifications exist for the period.
- **Trigger:** Request for close sign-off, or an explicit gate evaluation.
- **Outcome:** Gate results per source and purpose; `PendingSignOff` only when every gate passes.
- **Rules:** GNL-BR-098, GNL-BR-099
- **Interfaces:** EXT-GNL-ACP-03, EXT-GNL-ACR-03, EXT-GNL-CSB-03, EXT-GNL-FAS-03, EXT-GNL-PYR-03,
  EXT-GNL-PDC-03
- **Acceptance criteria:**
  1. Given an ACP control account balance of 62,000.00 USD and an ACP certified total of 62,000.00 USD,
     when the gate is evaluated, then it passes with difference 0.00.
  2. Given an ACP certified total of 62,015.00 USD and a tolerance of 0.00, when sign-off is requested,
     then the close is blocked with GNL-E-024 and the 15.00 USD break is reported.
  3. Given a failed gate, when the accountant posts a correcting journal that clears the break and
     re-evaluates, then the gate passes and the close proceeds.

#### GNL-FR-041 — Clear suspense and clearing accounts before close

- **Priority:** Should
- **Actors:** General Ledger Accountant, Financial Controller
- **Statement:** The module shall report the balance and aging of every account mapped to `SUSPENSE`,
  `ROUNDING`, `BANK_TRANSIT`, `INTERCOMPANY_SUSPENSE`, and `ALLOCATION_CLEARING`, and shall require a
  documented clearance or an approved carry-forward reason before the period can be closed.
- **Preconditions:** Period is in close.
- **Trigger:** Close checklist task "Clear suspense and clearing accounts".
- **Outcome:** Clearance evidence per account; close gate result.
- **Rules:** GNL-BR-100, GNL-BR-101
- **Acceptance criteria:**
  1. Given a suspense balance of 1,250.00 USD with all items identified, when a reclassification journal
     clears it, then the balance becomes 0.00 and the task can complete.
  2. Given an unexplained suspense balance of 300.00 USD, when close is requested, then the gate fails
     and the close remains `InProgress`.
  3. Given a documented carry-forward of 300.00 USD approved by the controller, when close is requested,
     then the gate passes with the carry-forward recorded as evidence.

#### GNL-FR-042 — Execute close, sign off, and lock the period

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer, Close Coordinator
- **Statement:** The module shall move a period to `SoftClosed` or `Closed` only when a close run is
  `SignedOff` by an authorized actor, all blocking tasks are complete, and all gates have passed, and
  shall publish the new period status to posting sources.
- **Preconditions:** Close run is `PendingSignOff`; signer holds close authority.
- **Trigger:** Controller sign-off.
- **Outcome:** Period status changed; `evt.gnl.period.status_changed` published; posting gate updated.
- **Rules:** GNL-BR-102, GNL-BR-103, GNL-BR-104
- **Acceptance criteria:**
  1. Given a signed-off `PERIOD_END` close run for 2026-04, when sign-off is recorded, then period
     2026-04 becomes `Closed`, and a journal dated 2026-04-30 is rejected with GNL-E-009.
  2. Given an open blocking task, when sign-off is attempted, then the module rejects it with GNL-E-023.
  3. Given the same actor prepared the final adjusting journal and is the only approver, when sign-off
     is attempted, then the module rejects it with GNL-E-016.

### 3.12 Year-End Close

#### GNL-FR-043 — Run year-end close and roll retained earnings

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer
- **Statement:** The module shall close a fiscal year by transferring every profit-and-loss account
  balance to `CURRENT_YEAR_RESULT`, transferring the result to `RETAINED_EARNINGS`, and computing the
  retained-earnings roll-forward from opening retained earnings, prior-period adjustments, the current
  result, transfers, and dividends.
- **Preconditions:** Every normal and adjustment period of the fiscal year is `Closed`; all close gates
  passed.
- **Trigger:** Year-end close is started for a fiscal year.
- **Outcome:** `YearEndRun` `Completed`; closing and transfer journals posted; `evt.gnl.year.closed`
  published.
- **Rules:** GNL-BR-105, GNL-BR-106, GNL-BR-107, GNL-BR-108
- **Acceptance criteria:**
  1. Given revenue of 1,200,000.00 USD and expenses of 1,104,000.00 USD, when year-end close runs, then
     the closing journal transfers 96,000.00 USD to `CURRENT_YEAR_RESULT`, the transfer journal moves
     96,000.00 USD to `RETAINED_EARNINGS`, and every profit-and-loss account closes at zero.
  2. Given opening retained earnings of 203,000.00 USD, a prior-period adjustment of −4,000.00 USD, a
     result of 96,000.00 USD, and dividends of 30,000.00 USD, when the roll-forward is computed, then
     closing retained earnings is 265,000.00 USD.
  3. Given an open period in the fiscal year, when year-end close is attempted, then the module blocks
     with GNL-E-026 and posts no closing journal.

#### GNL-FR-044 — Generate opening balances for the next fiscal year

- **Priority:** Must
- **Actors:** Financial Controller, General Ledger Accountant
- **Statement:** The module shall generate, from the closing balances of balance-sheet accounts, locked
  opening balances for the next fiscal year, open profit-and-loss accounts at zero, and verify that
  opening debits equal opening credits before the new year can accept postings.
- **Preconditions:** The year-end run is `Completed`.
- **Trigger:** Completion of year-end close.
- **Outcome:** `OpeningBalance` records for the new year; next-year periods generated as `Future`.
- **Rules:** GNL-BR-109, GNL-BR-110
- **Acceptance criteria:**
  1. Given closing assets of 812,000.00 USD and closing liabilities of 347,000.00 USD with equity of
     465,000.00 USD, when opening balances are generated, then they equal 812,000.00 USD on each side
     and every profit-and-loss account opens at 0.00.
  2. Given a year-end run that failed after posting the closing journal but before carry-forward, when
     the run is completed later, then opening balances are generated once and a duplicate generation is
     prevented.
  3. Given opening balances already locked, when a manual change is attempted, then the module rejects
     it with GNL-E-015.

#### GNL-FR-045 — Handle fiscal-year change and comparatives

- **Priority:** Should
- **Actors:** Financial Controller, Financial Systems Administrator
- **Statement:** The module shall support a change of fiscal-year variant for a future year only, shall
  preserve prior-year periods unchanged, and shall present comparatives from the ledger's stored
  balances and definitions rather than by recomputing them from current configuration.
- **Preconditions:** The new fiscal year has no posted journals.
- **Trigger:** A statutory change in year end, or a calendar change.
- **Outcome:** New periods per the new variant; comparatives rendered from historical balances.
- **Rules:** GNL-BR-111, GNL-BR-112
- **Acceptance criteria:**
  1. Given a calendar change from December to March year end effective fiscal year 2027, when the
     change is applied, then fiscal year 2026 remains January to December and a transition fiscal year
     2027 covers 2027-01-01 to 2027-03-31, created once and with no existing period altered.
  2. Given a balance sheet for 2026 prepared under the old variant, when comparatives for 2026 are
     shown in 2027, then the 2026 amounts are unchanged and no period is recomputed.
  3. Given a change requested for the current, already-open fiscal year, when it is submitted, then the
     module rejects it with GNL-E-009.

### 3.13 Financial Reporting

#### GNL-FR-046 — Produce a trial balance and ledger detail

- **Priority:** Must
- **Actors:** General Ledger Accountant, Financial Controller, External Auditor
- **Statement:** The module shall produce a trial balance for a ledger and period showing opening
  debit and credit, period debit and credit, and closing debit and credit per account, proving that
  total debits equal total credits, and shall provide ledger detail from any account balance to the
  posted journal lines that make it up.
- **Preconditions:** The period exists; journals are posted.
- **Trigger:** Reporting request at close or on demand.
- **Outcome:** Trial balance in balance; drill-down to journal lines.
- **Rules:** GNL-BR-113, GNL-BR-114
- **Acceptance criteria:**
  1. Given the March 2026 ledger data of §5.2, when the trial balance is produced, then total closing
     debits and credits are both 900,000.00 USD and each account shows its opening, movement, and
     closing balance.
  2. Given an account closing balance of 132,000.00 USD, when the balance is drilled down, then the
     contributing journal lines total 132,000.00 USD and each line opens its journal.
  3. Given a period with no journals, when the trial balance is produced, then opening balances are
     shown and totals still agree.

#### GNL-FR-047 — Produce a balance sheet and income statement from statement definitions

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer, External Auditor
- **Statement:** The module shall produce a balance sheet and an income statement from the active
  statement definition for the ledger, respect each row's account range, purpose, sign convention, and
  calculation formula, and show the current-year result within equity so that the balance sheet agrees
  to the trial balance.
- **Preconditions:** An active statement definition exists for the ledger's chart; the period is closed
  or in close.
- **Trigger:** Statement request for a period or fiscal year.
- **Outcome:** Statements whose assets equal liabilities plus equity and whose income statement net
  result equals the current-year result.
- **Rules:** GNL-BR-115, GNL-BR-116, GNL-BR-117
- **Acceptance criteria:**
  1. Given the March 2026 data, when the balance sheet is produced, then assets are 536,000.00 USD,
     liabilities are 118,000.00 USD, and equity is 418,000.00 USD including the current-year result of
     15,000.00 USD.
  2. Given the same data, when the income statement is produced, then revenue is 280,000.00 USD,
     expenses are 265,000.00 USD, and the net result is 15,000.00 USD.
  3. Given a statement definition whose rows omit an account range holding 10,000.00 USD, when the
     statement is produced, then the module reports an out-of-balance warning naming the unmapped
     amount and does not present the statement as balanced.

#### GNL-FR-048 — Produce the statement of changes in equity and the indirect cash flow statement

- **Priority:** Must
- **Actors:** Financial Controller, Chief Financial Officer, External Auditor
- **Statement:** The module shall produce a statement of changes in equity from equity-account
  movements and a cash flow statement using the indirect method, starting from the period result and
  adjusting for non-cash items and movements in working capital, and shall reconcile the closing cash
  balance to the balance sheet.
- **Preconditions:** A cash-flow definition maps accounts and purposes to operating, investing, and
  financing categories.
- **Trigger:** Statutory reporting or management reporting request.
- **Outcome:** Equity statement and cash flow statement that reconcile to the trial balance.
- **Rules:** GNL-BR-118, GNL-BR-119, GNL-BR-120
- **Acceptance criteria:**
  1. Given the March 2026 data, when the indirect cash flow statement is produced, then operating cash
     flow is 0.00 USD (15,000.00 result + 9,000.00 depreciation − 48,000.00 receivables − 6,000.00
     inventory + 16,000.00 payables + 14,000.00 accruals), investing is −20,000.00 USD, and net cash
     movement is −20,000.00 USD from an opening 125,000.00 to a closing 105,000.00 USD.
  2. Given the same data, when the equity statement is produced, then it shows opening equity of
     403,000.00 USD, the 15,000.00 USD current-year result, and closing equity of 418,000.00 USD.
  3. Given an unmapped cash-flow category for a material balance movement, when the statement is
     produced, then the module reports the unmapped movement and does not present the statement as
     reconciled.

### 3.14 Budgetary Control

#### GNL-FR-049 — Maintain budget versions and budget lines

- **Priority:** Must
- **Actors:** Budget Controller, Chief Financial Officer
- **Statement:** The module shall maintain budget versions for a ledger and fiscal year by account,
  period, and dimension, with version type, control mode, tolerance, submission and approval, and shall
  allow only one active version of a given type per year.
- **Preconditions:** The ledger and fiscal year exist; accounts and dimensions are active.
- **Trigger:** Annual budgeting or a budget revision.
- **Outcome:** `BudgetVersion` in `Draft`, `Submitted`, `Approved`, `Active`, `Superseded`, or `Closed`.
- **Rules:** GNL-BR-121, GNL-BR-122, GNL-BR-123
- **Acceptance criteria:**
  1. Given budget lines of 60,000.00 and 60,000.00 USD for two periods, when the version is submitted,
     then its total is 120,000.00 USD and it requires approval.
  2. Given an active version for 2026, when a second version of the same type is activated, then the
     module rejects it with GNL-E-002.
  3. Given a budget version with control mode `BLOCK`, when an expenditure commitment exceeds available
     budget plus tolerance, then the commitment is rejected with GNL-E-025.

#### GNL-FR-050 — Check budget availability and manage commitments

- **Priority:** Must
- **Actors:** Budget Controller, General Ledger Accountant
- **Statement:** The module shall calculate available budget for an account, period, and dimension as
  budget minus actual posted expenditure minus open commitments plus releases, apply the configured
  tolerance, allow a commitment within the tolerance only with override authority, and reject a
  commitment above it.
- **Preconditions:** An active budget version with control mode `WARN` or `BLOCK` applies.
- **Trigger:** A commitment is requested, or an actual posting consumes budget.
- **Outcome:** `BudgetCommitment` created or rejected; available budget updated.
- **Rules:** GNL-BR-124, GNL-BR-125, GNL-BR-126, GNL-BR-127
- **Acceptance criteria:**
  1. Given a budget of 120,000.00 USD, actual expenditure of 78,500.00 USD, and open commitments of
     30,000.00 USD, when availability is computed, then available budget is 11,500.00 USD.
  2. Given the same data, a tolerance of 5 percent (6,000.00 USD), and a requested commitment of
     15,000.00 USD, when it is submitted, then it is allowed only with controller override because it
     exceeds available budget but not the 17,500.00 USD commitment ceiling.
  3. Given the same data and the first commitment approved, when a second commitment of 4,000.00 USD is
     requested, then cumulative commitments of 19,000.00 USD exceed the ceiling and the module rejects
     it with GNL-E-025.

### 3.15 Multi-Book and GAAP Differences

#### GNL-FR-051 — Post GAAP adjustment journals in a parallel ledger

- **Priority:** Must
- **Actors:** Subsidiary Accountant, Financial Controller
- **Statement:** The module shall post adjustment journals in a secondary, tax, statutory, or
  management ledger independently of the primary ledger, with their own accounts, periods, and
  approvals, and shall not alter the primary ledger's balances.
- **Preconditions:** The child ledger is `Active` with `derivation_mode = POST_ADJUSTMENTS`.
- **Trigger:** An accounting treatment differs between two books.
- **Outcome:** Adjustment journal posted only in the target ledger.
- **Rules:** GNL-BR-128, GNL-BR-129
- **Acceptance criteria:**
  1. Given a primary ledger and a tax ledger, when a 9,000.00 USD depreciation difference is posted in
     the tax ledger, then the tax ledger's expense differs by 9,000.00 USD and the primary ledger is
     unchanged.
  2. Given an adjustment journal posted to the child ledger, when the primary ledger's trial balance is
     produced, then it excludes the adjustment.
  3. Given an adjustment journal using an account that exists only in the child ledger's chart, when it
     is submitted, then it is accepted in the child ledger and rejected in the primary ledger with
     GNL-E-002.

#### GNL-FR-052 — Derive a secondary ledger from a primary ledger

- **Priority:** Should
- **Actors:** Financial Systems Administrator, Subsidiary Accountant
- **Statement:** The module shall derive a child ledger's journals from primary-ledger journals when
  `derivation_mode = COPY_POSTINGS`, converting amounts to the child's functional currency at the
  configured rate type and date, and shall mark each derived journal with its parent journal reference.
- **Preconditions:** The child ledger is `Active`; a rate is available for each foreign amount.
- **Trigger:** A journal posts to the parent ledger.
- **Outcome:** Derived journal in the child ledger, traceable to the parent.
- **Rules:** GNL-BR-130, GNL-BR-131, GNL-BR-132
- **Acceptance criteria:**
  1. Given a parent journal of 1,000.00 USD and a child ledger in EUR with rate 1 USD = 0.92 EUR, when
     the journal posts, then the child receives a 920.00 EUR journal referencing the parent.
  2. Given a missing rate for a derived journal, when derivation runs, then the child journal is held as
     `Draft` and reported, and the parent posting is not rolled back.
  3. Given a parent journal already derived, when derivation is repeated, then no duplicate child
     journal is created.

#### GNL-FR-053 — Reconcile and report book differences

- **Priority:** Must
- **Actors:** Financial Controller, Subsidiary Accountant, External Auditor
- **Statement:** The module shall compare a child ledger with its parent by account and period, explain
  each difference by derivation source or adjustment journal, and report unexplained differences.
- **Preconditions:** Both ledgers have balances for the period.
- **Trigger:** Period-end or statutory reporting.
- **Outcome:** Reconciliation of book differences with explanations.
- **Rules:** GNL-BR-133, GNL-BR-134
- **Acceptance criteria:**
  1. Given a parent ledger balance of 100,000.00 USD and a child ledger balance of 92,000.00 EUR at a
     closing rate of 1 USD = 0.92 EUR, when the comparison runs, then the translated child balance is
     100,000.00 USD and the difference is 0.00.
  2. Given an unexplained difference of 5,000.00 USD, when the comparison runs, then it is reported as
     unexplained and the book reconciliation status is not `Reconciled`.
  3. Given a difference fully explained by a 9,000.00 USD tax adjustment, when the comparison runs, then
     the difference is classified as `TAX_ADJUSTMENT` and the books reconcile.

### 3.16 Ledger Governance, Audit, and Segregation of Duties

#### GNL-FR-054 — Protect posted journals and retain audit evidence

- **Priority:** Must
- **Actors:** Internal Auditor, External Auditor, Financial Controller
- **Statement:** The module shall make every posted journal, its lines, approvals, reversal links, and
  source references immutable, record who created, approved, posted, reversed, or reopened each item and
  when, and retain the evidence for the configured statutory period.
- **Preconditions:** A journal is posted.
- **Trigger:** Any attempted change to a posted journal, or an audit inquiry.
- **Outcome:** Change rejected; complete audit trail available.
- **Rules:** GNL-BR-135, GNL-BR-136, GNL-BR-137
- **Acceptance criteria:**
  1. Given a posted journal, when an attempt is made to change a line amount, then the module rejects it
     with GNL-E-015 and the original amount remains.
  2. Given a journal posted on 2026-04-30 by actor A and approved by actor B, when the audit trail is
     viewed, then both actors, roles, and timestamps are shown.
  3. Given a reversal, when the audit trail of the original is viewed, then it shows the reversal
     journal, actor, reason code, and date.

#### GNL-FR-055 — Enforce segregation of duties and ledger authority

- **Priority:** Must
- **Actors:** Financial Controller, Financial Systems Administrator, Internal Auditor
- **Statement:** The module shall enforce that the preparer of a manual journal cannot approve it, that
  the approver cannot also post it, that only authorized roles may reopen periods, waive close tasks,
  post to control accounts, or override budget tolerance, and shall report any conflicting role
  assignment.
- **Preconditions:** Roles are assigned to actors.
- **Trigger:** Approval, posting, reopen, waiver, override, or role assignment.
- **Outcome:** Action allowed or rejected with a segregation-of-duties error.
- **Rules:** GNL-BR-138, GNL-BR-139, GNL-BR-140
- **Acceptance criteria:**
  1. Given actor A prepared a journal and holds the approver role, when A attempts to approve it, then
     the module rejects the approval with GNL-E-016.
  2. Given actor B approved a journal, when B attempts to post it, then the module rejects the posting
     with GNL-E-016 unless B is the designated posting service actor.
  3. Given an actor holds both "journal preparer" and "period reopen authority", when the role
     assignment is reviewed, then the module reports the conflict as a segregation-of-duties finding.

## 4. Business Rules and Calculations

### 4.1 Rule Catalog

Rules are enforced at the timing shown. "Posting" means the moment a journal becomes `Posted`;
"acceptance" means the inbound journal contract of §7.6.

#### Ledger and book rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-001 | A legal entity has exactly one `PRIMARY` ledger, and a ledger code is unique per legal entity. | All ledgers | Ledger creation and activation | GNL-E-002 |
| GNL-BR-002 | `ledger_type`, `functional_currency`, `chart_id`, and `fiscal_calendar_id` are immutable once a journal has posted to the ledger. | All ledgers | Ledger maintenance | GNL-E-015 |
| GNL-BR-003 | A child ledger is never `PRIMARY`; its parent is a `PRIMARY` or `SECONDARY` ledger of the same legal entity. | Parallel ledgers | Ledger creation | GNL-E-002 |
| GNL-BR-004 | `COPY_POSTINGS` derives every parent journal; `POST_ADJUSTMENTS` accepts only `ADJUSTMENT`, `RECLASSIFICATION`, and `YEAR_END` journals. | Parallel ledgers | Journal acceptance | GNL-E-002 |
| GNL-BR-005 | Activation requires active `RETAINED_EARNINGS` and `CURRENT_YEAR_RESULT` mappings, a postable account, generated periods, and opening debits equal to opening credits. | All ledgers | Activation | GNL-E-001 |
| GNL-BR-006 | A suspended ledger rejects posting but remains readable; suspension requires no unposted journal and no open close run. | All ledgers | Suspension | GNL-E-009 |
| GNL-BR-007 | Opening balances exist only for `ASSET`, `LIABILITY`, and `EQUITY` accounts and balance per ledger and fiscal year. | Opening balances | Posting of opening balances | GNL-E-001 |
| GNL-BR-008 | Opening balances lock at activation or at the start of the fiscal year; later correction is a posted journal in an open period. | Opening balances | Activation and period open | GNL-E-015 |

#### Chart of accounts, purposes, and dimensions

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-009 | An account code is unique within its chart, immutable, and never reused. | All accounts | Account maintenance | GNL-E-002 |
| GNL-BR-010 | An account's type is immutable once it has posted movements; its natural balance follows its type unless it is explicitly flagged as a contra account. | All accounts | Account maintenance | GNL-E-015 |
| GNL-BR-011 | A postable account has no active child account; a parent with active children is not postable. | All accounts | Account maintenance and posting | GNL-E-002 |
| GNL-BR-012 | A journal line uses an account in the ledger's chart that is postable, unblocked, and effective on the posting date. | All journals | Acceptance and posting | GNL-E-002 / GNL-E-003 |
| GNL-BR-013 | A `SINGLE` purpose maps to exactly one account per ledger per date; a `MULTIPLE` purpose maps to a controlled set; mappings never overlap in time. | All ledgers | Mapping maintenance and posting | GNL-E-002 |
| GNL-BR-014 | A control account is flagged `is_control` and rejects direct manual posting. | Control accounts | Posting | GNL-E-007 |
| GNL-BR-015 | A purpose must be actively mapped in the ledger before a journal using it is accepted. | All journals | Acceptance and posting | GNL-E-005 |
| GNL-BR-016 | A dimension code and value must exist, be active, and be valid on the posting date. | All journals | Acceptance and posting | GNL-E-008 |
| GNL-BR-017 | When a dimension has `requires_balanced_posting`, debits and credits for each value must be equal within the journal, except for `ALLOCATION`, `ELIMINATION`, and `YEAR_END` journals where cross-value movement is the purpose. | All journals | Acceptance and posting | GNL-E-001 |
| GNL-BR-018 | Dimensions required by an account or by its account type must be present on every line. | All journals | Acceptance and posting | GNL-E-008 |
| GNL-BR-019 | A blocked dimension value cannot be used on a new posting; existing postings keep it. | All journals | Posting | GNL-E-008 |

#### Fiscal calendar and period rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-020 | Periods of a ledger are consecutive, non-overlapping, and cover each fiscal year completely. | All ledgers | Generation | GNL-E-002 |
| GNL-BR-021 | Period generation is idempotent per ledger and fiscal year; an existing year is reported, not duplicated. | All ledgers | Generation | GNL-E-002 |
| GNL-BR-022 | Only `Open` accepts normal postings; `SoftClosed` accepts adjustment postings from roles holding adjustment authority. | All periods | Posting | GNL-E-009 |
| GNL-BR-023 | `Closed` and `PermanentlyClosed` accept no postings; `Future` accepts none until opened. | All periods | Posting | GNL-E-009 |
| GNL-BR-024 | `PermanentlyClosed` is irreversible. | All periods | Status change | GNL-E-010 |
| GNL-BR-025 | Reopening a `Closed` period requires controller authority and, for a period already signed off, CFO approval; both require a reason code and written justification. | All periods | Reopen | GNL-E-014 |
| GNL-BR-026 | Reopen is allowed only within the configured reopen window and while the fiscal year is not permanently closed. | All periods | Reopen | GNL-E-010 |
| GNL-BR-027 | An adjustment period accepts only `ADJUSTMENT`, `YEAR_END`, `ELIMINATION`, and `RECLASSIFICATION` journals, and reversals of such entries, with a reason code and year-end authority. | Adjustment periods | Posting | GNL-E-011 |
| GNL-BR-028 | At most one adjustment period per fiscal year is `Open` at a time. | Adjustment periods | Status change | GNL-E-010 |

#### Journal rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-029 | A journal has at least two lines and at least one debit and one credit. | All journals | Acceptance and posting | GNL-E-001 |
| GNL-BR-030 | The transaction currency defaults to the ledger's functional currency; a different currency requires a rate. | All journals | Acceptance | GNL-E-012 |
| GNL-BR-031 | A journal requires a description, a posting date, a document date, and for non-manual entry types a source document reference. | All journals | Acceptance | GNL-E-001 |
| GNL-BR-032 | Manual journals at or above the configured threshold require approval before posting. | Manual journals | Approval | GNL-E-013 |
| GNL-BR-033 | Approval steps follow the matrix by entry type and absolute functional debit total. | Manual journals | Approval | GNL-E-013 |
| GNL-BR-034 | An approver holds the required role, is not the preparer, and is not the actor who will post the journal. | Manual journals | Approval | GNL-E-016 |
| GNL-BR-035 | Posting revalidates every rule at the posting date; a journal valid at submit may still be rejected at post. | All journals | Posting | GNL-E-009 |
| GNL-BR-036 | A journal number is reserved at capture, assigned in the ledger's sequence, and never reused, including after cancellation. | All journals | Capture and posting | GNL-E-002 |
| GNL-BR-037 | A posted journal is immutable in amounts, accounts, dates, dimensions, and description. | All journals | Posting and after | GNL-E-015 |
| GNL-BR-038 | A journal belongs to exactly one ledger and balances in that ledger's functional currency. | All journals | Acceptance and posting | GNL-E-001 |
| GNL-BR-039 | A reversal mirrors every line, swaps debit and credit, references the original, and carries a reason code. | Reversals | Reversal | GNL-E-015 |
| GNL-BR-040 | A journal is reversed at most once, and a reversal journal is not itself reversed. | Reversals | Reversal | GNL-E-015 |
| GNL-BR-041 | The reversal date follows `SAME_PERIOD` when the period accepts posting, otherwise the first open date of the next open period, or a specified open date. | Reversals | Reversal | GNL-E-009 |
| GNL-BR-042 | A template balances when variable lines are zero, is scoped to one ledger, and is versioned on change. | Templates | Template maintenance | GNL-E-001 |
| GNL-BR-043 | A retired template generates no journals; journals already generated remain valid. | Templates | Journal capture | GNL-E-015 |

#### Inbound acceptance rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-044 | The envelope version must be supported; an unknown major version is rejected for the whole submission. | All submissions | Acceptance | GNL-E-002 |
| GNL-BR-045 | `source_module` and `source_document_type` must be registered and `Active` in `JournalSource`. | All submissions | Acceptance | GNL-E-002 |
| GNL-BR-046 | Every journal carries `source_event_id`, `source_document_type`, `posting_date`, `description`, and at least two lines. | All submissions | Acceptance | GNL-E-001 |
| GNL-BR-047 | Each required control purpose appears with a declared `control_movement` equal to the net movement of the journal's lines for that purpose. | All submissions | Acceptance | GNL-E-006 |
| GNL-BR-048 | A non-atomic batch posts every valid journal and rejects invalid journals individually, in submission order. | Batches | Acceptance | GNL-E-006 |
| GNL-BR-049 | An atomic batch posts all journals or none; the first business error is returned and no journal is posted. | Batches | Acceptance | Per cause |
| GNL-BR-050 | A batch never exceeds the source's configured maximum size. | Batches | Acceptance | GNL-E-027 |
| GNL-BR-051 | `(ledger_id, source_event_id)` is unique. | All submissions | Acceptance | GNL-E-004 |
| GNL-BR-052 | A replay of an identical source event returns the original journal with `duplicate = true` and posts nothing. | All submissions | Acceptance | — |
| GNL-BR-053 | A replay with different content under the same source event is rejected and does not alter the original. | All submissions | Acceptance | GNL-E-004 |
| GNL-BR-054 | Reconciliation compares the certified source-event count and control total with posted journals per source, purpose, and period. | All sources | Close gate and on demand | GNL-E-024 |
| GNL-BR-055 | Missing, excess, and rejected source events are reconciliation breaks that block the close gate. | All sources | Close gate | GNL-E-024 |

#### Recurring journal rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-056 | Fixed recurring lines balance; variable amounts are balanced when the occurrence is generated. | Recurring journals | Definition and generation | GNL-E-001 |
| GNL-BR-057 | The next run date is the first scheduled occurrence on or after the start date that has not been generated. | Recurring journals | Definition and generation | GNL-E-002 |
| GNL-BR-058 | Exactly one journal exists per recurring journal and occurrence date. | Recurring journals | Generation | GNL-E-018 |
| GNL-BR-059 | `CATCH_UP` generates each missed occurrence, `SKIP` generates only the current occurrence, and `BLOCK` stops generation until the gap is resolved. | Recurring journals | Generation | GNL-E-009 |
| GNL-BR-060 | A generated journal references the recurring journal and the template version used. | Recurring journals | Generation | GNL-E-002 |
| GNL-BR-061 | Changes apply only to occurrences after the effective date; generated journals are never altered. | Recurring journals | Maintenance | GNL-E-015 |
| GNL-BR-062 | Cancellation requires that no generated journal for a future occurrence remains unreversed. | Recurring journals | Cancellation | GNL-E-015 |

#### Allocation rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-063 | A pool is defined by accounts, purposes, and dimension scope, and its amount is the period movement for the chosen basis. | Allocations | Run | GNL-E-017 |
| GNL-BR-064 | Fixed percentages sum to 100.0000 percent within 0.0001. | Fixed allocations | Rule activation | GNL-E-017 |
| GNL-BR-065 | A step-down sequence is acyclic and each pool is allocated exactly once. | Step-down | Rule activation | GNL-E-017 |
| GNL-BR-066 | Share = pool × driver value ÷ total driver values, or pool × percentage. | Allocations | Run | GNL-E-017 |
| GNL-BR-067 | Each share rounds to the functional currency minor unit; the residual is the pool minus the sum of rounded shares. | Allocations | Run | GNL-E-017 |
| GNL-BR-068 | The residual is assigned according to the rule's residual method; `ROUNDING_ACCOUNT` posts it to the `ROUNDING` purpose. | Allocations | Run | GNL-E-017 |
| GNL-BR-069 | In step-down, a service pool receives upstream allocations before it is allocated, and receives nothing afterwards. | Step-down | Run | GNL-E-017 |
| GNL-BR-070 | Reciprocal allocations are solved simultaneously or iterated until the largest share change is at or below tolerance. | Reciprocal | Run | GNL-E-019 |
| GNL-BR-071 | A run that fails to converge within the maximum iterations is rejected and posts nothing. | Reciprocal | Run | GNL-E-019 |
| GNL-BR-072 | At most one run may be `Posted` per rule and period; rerun requires reversal of the prior run. | Allocations | Posting | GNL-E-018 |
| GNL-BR-073 | An allocation journal debits targets and credits the pool for equal totals. | Allocations | Posting | GNL-E-017 |

#### Accrual and deferral rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-074 | Installments sum exactly to the schedule total. | All schedules | Creation and posting | GNL-E-020 |
| GNL-BR-075 | `EQUAL_MONTHS` assigns equal amounts and places the residual in the final installment; `ACTUAL_DAYS` uses day proportions of the schedule period. | All schedules | Creation | GNL-E-020 |
| GNL-BR-076 | Installments post in consecutive periods, one per period. | All schedules | Generation | GNL-E-009 |
| GNL-BR-077 | An auto-reversal posts on the first day of the next period and mirrors the accrual. | Accruals | Generation | GNL-E-009 |
| GNL-BR-078 | Generation is idempotent per schedule and installment sequence. | All schedules | Generation | GNL-E-018 |
| GNL-BR-079 | Early termination posts the unamortized remainder in the termination period. | All schedules | Termination | GNL-E-020 |
| GNL-BR-080 | An adjustment changes only future installments; posted installments are unchanged. | All schedules | Adjustment | GNL-E-015 |

#### Intercompany rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-081 | Both sides of an intercompany pair use the same transaction currency and the same pre-markup amount. | Intercompany | Pair posting | GNL-E-021 |
| GNL-BR-082 | The creditor side uses `INTERCOMPANY_RECEIVABLE` and the debtor side `INTERCOMPANY_PAYABLE`, each with the counterparty partner identifier. | Intercompany | Pair posting | GNL-E-021 |
| GNL-BR-083 | Markup = cost × markup percent; charge = cost + markup, rounded to the transaction currency minor unit. | Intercompany | Pair posting | GNL-E-021 |
| GNL-BR-084 | Matching is by counterparty legal entity, document reference, and transaction currency. | Intercompany | Matching | GNL-E-022 |
| GNL-BR-085 | A difference within tolerance yields `PartiallyMatched` or `Matched`; beyond tolerance it yields `Disputed`. | Intercompany | Matching | GNL-E-022 |
| GNL-BR-086 | Elimination is produced only for `Matched` pairs. | Intercompany | Elimination | GNL-E-022 |
| GNL-BR-087 | Balance elimination debits `INTERCOMPANY_PAYABLE` and credits `INTERCOMPANY_RECEIVABLE` for the matched amount. | Intercompany | Elimination | GNL-E-021 |
| GNL-BR-088 | Unrealised margin elimination removes the seller's margin on goods still held by the buyer from inventory and cost of sales. | Intercompany | Elimination | GNL-E-021 |
| GNL-BR-089 | Settlement reduces due-from and due-to and records the cash or clearing movement on both sides. | Intercompany | Settlement | GNL-E-021 |
| GNL-BR-090 | A disputed or unmatched pair is settled only with controller override and a reason code. | Intercompany | Settlement | GNL-E-022 |

#### Reclassification and correction rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-091 | A reclassification moves amounts between accounts or dimensions and leaves total debits, credits, and net result unchanged. | Reclassifications | Posting | GNL-E-001 |
| GNL-BR-092 | A reclassification requires a reason code and approval under the journal approval matrix. | Reclassifications | Approval | GNL-E-013 |
| GNL-BR-093 | A prior-period adjustment posts to `PRIOR_PERIOD_ADJUSTMENT`, mapped to retained earnings, and never to a profit-and-loss account. | Prior-period corrections | Posting | GNL-E-001 |
| GNL-BR-094 | A prior-period adjustment requires controller or CFO approval and a reason code. | Prior-period corrections | Approval | GNL-E-014 |
| GNL-BR-095 | A prior-period adjustment is reported separately from the current-year result. | Prior-period corrections | Reporting | — |

#### Close rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-096 | The close checklist is snapshotted at close start; later template changes do not alter a running close. | Close runs | Start | GNL-E-002 |
| GNL-BR-097 | A task cannot complete while a dependency is incomplete; reopening a dependency re-blocks its dependents. | Close runs | Task completion | GNL-E-023 |
| GNL-BR-098 | A period moves to `SoftClosed` or `Closed` only through a `SignedOff` close run. | Close runs | Sign-off | GNL-E-023 |
| GNL-BR-099 | A subledger gate passes only when the GNL control balance equals the certified subledger total within tolerance. | Close runs | Gate evaluation | GNL-E-024 |
| GNL-BR-100 | `SUSPENSE`, `ROUNDING`, `BANK_TRANSIT`, `INTERCOMPANY_SUSPENSE`, and `ALLOCATION_CLEARING` balances must be cleared or carry-forward must be approved. | Close runs | Gate evaluation | GNL-E-023 |
| GNL-BR-101 | A blocking gate task cannot be waived. | Close runs | Task waiver | GNL-E-023 |
| GNL-BR-102 | Sign-off requires controller authority and every blocking task complete. | Close runs | Sign-off | GNL-E-014 |
| GNL-BR-103 | A soft-close sign-off moves the period to `SoftClosed`; a period-end sign-off moves it to `Closed`. | Close runs | Sign-off | GNL-E-009 |
| GNL-BR-104 | The actor who prepared the final adjusting journal does not sign off the close. | Close runs | Sign-off | GNL-E-016 |

#### Year-end rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-105 | Year-end close requires every normal and adjustment period of the fiscal year to be `Closed`. | Year-end | Start | GNL-E-026 |
| GNL-BR-106 | The closing entry transfers every profit-and-loss balance to `CURRENT_YEAR_RESULT`, leaving zero balances. | Year-end | Closing | GNL-E-001 |
| GNL-BR-107 | The transfer entry moves `CURRENT_YEAR_RESULT` to `RETAINED_EARNINGS`. | Year-end | Transfer | GNL-E-001 |
| GNL-BR-108 | `retained_earnings_closing = opening + prior-period adjustments + result + transfers − dividends`. | Year-end | Completion | GNL-E-001 |
| GNL-BR-109 | Opening balances are generated only from balance-sheet closing balances; profit-and-loss accounts open at zero. | Year-end | Carry-forward | GNL-E-001 |
| GNL-BR-110 | Opening balances are generated once and locked; regeneration requires a reopened year-end run. | Year-end | Carry-forward | GNL-E-015 |
| GNL-BR-111 | A fiscal-year variant change applies only to a fiscal year with no posted journal. | Fiscal calendars | Calendar change | GNL-E-009 |
| GNL-BR-112 | Comparatives come from stored balances and definitions, not from recomputation under current configuration. | Reporting | Reporting | — |

#### Reporting and budget rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-113 | A trial balance must prove; when it does not, the difference is reported and the statement is not presented as final. | Trial balance | Reporting | — |
| GNL-BR-114 | Drill-down from an account balance equals the sum of the contributing posted journal lines. | All reports | Reporting | — |
| GNL-BR-115 | Every postable account is covered by exactly one primary statement row in the active definition for its statement type. | Statements | Reporting | — |
| GNL-BR-116 | The balance sheet presents assets equal to liabilities plus equity, including the current-year result. | Balance sheet | Reporting | — |
| GNL-BR-117 | The income statement net result equals the movement of `CURRENT_YEAR_RESULT` for the period. | Income statement | Reporting | — |
| GNL-BR-118 | The equity statement shows opening balance, movements by category, and closing balance for each equity account. | Equity statement | Reporting | — |
| GNL-BR-119 | The indirect cash flow statement starts from the period result and adjusts for non-cash items and working-capital movements. | Cash flow | Reporting | — |
| GNL-BR-120 | Closing cash in the cash flow statement equals the cash and cash-equivalent balances in the balance sheet. | Cash flow | Reporting | — |
| GNL-BR-121 | A budget version total equals the sum of its lines and is fixed at submission. | Budgets | Submission | GNL-E-001 |
| GNL-BR-122 | Only one version per ledger, fiscal year, and version type is `Active`. | Budgets | Activation | GNL-E-002 |
| GNL-BR-123 | An `Active` version with control mode `WARN` or `BLOCK` enforces availability. | Budgets | Commitment | GNL-E-025 |
| GNL-BR-124 | Available budget = budget − actual − open commitments + releases. | Budgets | Commitment and posting | GNL-E-025 |
| GNL-BR-125 | Tolerance amount = tolerance percent × budget amount. | Budgets | Commitment | GNL-E-025 |
| GNL-BR-126 | A commitment is accepted when amount ≤ available + tolerance; between available and the ceiling it requires override authority. | Budgets | Commitment | GNL-E-025 |
| GNL-BR-127 | Actual postings consume open commitments oldest first and never consume more than the commitment amount. | Budgets | Posting | GNL-E-025 |

#### Multi-book rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-128 | A child ledger's journals are independent and never modify the parent ledger. | Parallel ledgers | Posting | GNL-E-015 |
| GNL-BR-129 | An adjustment journal in a child ledger may use an account that exists only in the child's chart. | Parallel ledgers | Posting | GNL-E-002 |
| GNL-BR-130 | `COPY_POSTINGS` derives every parent journal into the child at the configured rate type and date. | Parallel ledgers | Posting | GNL-E-002 |
| GNL-BR-131 | Derivation is idempotent per parent journal. | Parallel ledgers | Posting | GNL-E-018 |
| GNL-BR-132 | A missing rate holds the derived journal as `Draft` and does not roll back the parent posting. | Parallel ledgers | Posting | GNL-E-012 |
| GNL-BR-133 | Book comparison translates the child at the closing rate and explains differences by derivation or adjustment source. | Parallel ledgers | Reporting | — |
| GNL-BR-134 | An unexplained difference prevents a `Reconciled` book-comparison status. | Parallel ledgers | Reporting | — |

#### Governance rules

| ID | Rule | Scope | Timing | Error |
|---|---|---|---|---|
| GNL-BR-135 | Posted journals, lines, and approvals are immutable. | All journals | After posting | GNL-E-015 |
| GNL-BR-136 | The audit trail records actor, role, timestamp, action, before and after summary, and reason for every controlled action. | All objects | Every controlled action | — |
| GNL-BR-137 | Retention follows the configured statutory period and a legal hold suspends deletion. | All objects | Retention | — |
| GNL-BR-138 | A journal preparer does not approve it, and an approver does not post it. | Manual journals | Approval and posting | GNL-E-016 |
| GNL-BR-139 | Reopen, waiver, control-account posting, and budget override each require the specific authority named in §9.2. | All objects | Action | GNL-E-014 |
| GNL-BR-140 | Conflicting role assignments are reported as segregation-of-duties findings. | Roles | Role review | GNL-E-016 |

### 4.2 Calculation Rules

All monetary results round to the target currency's minor units with half-up rounding unless a
statutory mode is configured; intermediate arithmetic keeps at least six decimal places. Amounts are
never combined across currencies without conversion. *(Shared definition, locally restated.)*

#### GNL-CALC-001 — Account balance and trial balance

- **Inputs:** Opening balance per account, posted journal lines for the period, account natural balance.
- **Formula:**
  - `closing_debit = opening_debit + SUM(lines.debit)`
  - `closing_credit = opening_credit + SUM(lines.credit)`
  - `signed_balance = (closing_debit − closing_credit) × sign`, where `sign = +1` for a debit-natural
    account and `−1` for a credit-natural account; a positive signed balance is a normal balance.
- **Rounding:** Each line is already rounded at posting; no further rounding.
- **Sign convention:** Debit-positive in the trial balance columns; the signed balance is used in
  statements so that a credit balance in a liability is positive.
- **Worked example (March 2026, ledger `NW-PRIMARY`, USD):**

| Account | Opening Dr | Opening Cr | Period Dr | Period Cr | Closing Dr | Closing Cr |
|---|---|---|---|---|---|---|
| 100000 Cash | 5,000.00 | 0.00 | 0.00 | 0.00 | 5,000.00 | 0.00 |
| 101000 Bank | 120,000.00 | 0.00 | 232,000.00 | 252,000.00 | 100,000.00 | 0.00 |
| 110000 Trade receivables | 84,000.00 | 0.00 | 280,000.00 | 232,000.00 | 132,000.00 | 0.00 |
| 120000 Inventory | 60,000.00 | 0.00 | 156,000.00 | 150,000.00 | 66,000.00 | 0.00 |
| 130000 Prepaid expenses | 12,000.00 | 0.00 | 0.00 | 0.00 | 12,000.00 | 0.00 |
| 150000 Property, plant and equipment | 300,000.00 | 0.00 | 20,000.00 | 0.00 | 320,000.00 | 0.00 |
| 159000 Accumulated depreciation | 0.00 | 90,000.00 | 0.00 | 9,000.00 | 0.00 | 99,000.00 |
| 200000 Trade payables | 0.00 | 46,000.00 | 140,000.00 | 156,000.00 | 0.00 | 62,000.00 |
| 210000 Accrued liabilities | 0.00 | 9,000.00 | 0.00 | 14,000.00 | 0.00 | 23,000.00 |
| 220000 Intercompany payable | 0.00 | 15,000.00 | 0.00 | 0.00 | 0.00 | 15,000.00 |
| 230000 Deferred revenue | 0.00 | 18,000.00 | 0.00 | 0.00 | 0.00 | 18,000.00 |
| 300000 Share capital | 0.00 | 200,000.00 | 0.00 | 0.00 | 0.00 | 200,000.00 |
| 310000 Retained earnings | 0.00 | 203,000.00 | 0.00 | 0.00 | 0.00 | 203,000.00 |
| 400000 Revenue | 0.00 | 0.00 | 0.00 | 280,000.00 | 0.00 | 280,000.00 |
| 500000 Cost of sales | 0.00 | 0.00 | 150,000.00 | 0.00 | 150,000.00 | 0.00 |
| 610000 Salaries expense | 0.00 | 0.00 | 72,000.00 | 0.00 | 72,000.00 | 0.00 |
| 620000 Rent expense | 0.00 | 0.00 | 18,000.00 | 0.00 | 18,000.00 | 0.00 |
| 630000 Depreciation expense | 0.00 | 0.00 | 9,000.00 | 0.00 | 9,000.00 | 0.00 |
| 640000 Utilities expense | 0.00 | 0.00 | 6,000.00 | 0.00 | 6,000.00 | 0.00 |
| 700000 Interest expense | 0.00 | 0.00 | 2,000.00 | 0.00 | 2,000.00 | 0.00 |
| 800000 Income tax expense | 0.00 | 0.00 | 8,000.00 | 0.00 | 8,000.00 | 0.00 |
| **Total** | **581,000.00** | **581,000.00** | **1,093,000.00** | **1,093,000.00** | **900,000.00** | **900,000.00** |

- **Edge cases:** An account with no movement shows opening equal to closing. A contra-asset account
  (accumulated depreciation) keeps a credit closing balance and is presented as a negative asset. A
  period with only opening balances still proves.

#### GNL-CALC-002 — Journal functional amount and rounding residual

- **Inputs:** Transaction amount, exchange rate with direction, functional currency minor units.
- **Formula:** `functional_line = ROUND_HALF_UP(transaction_amount × rate, MINOR_UNITS(functional))`.
  `residual = ROUND(document_total × rate) − SUM(functional_line)`.
- **Rounding point:** Once per line, at posting; the residual is then posted to the `ROUNDING` purpose
  on the side that makes the journal balance.
- **Sign convention:** Debit and credit are positive amounts; the rate is quoted as 1 unit of the
  transaction currency equals `rate` units of the functional currency.
- **Worked example:** EUR journal of 1,000.00 split 333.33 / 333.33 / 333.34 at 1 EUR = 1.0869565 USD.
  Lines convert to 362.32 / 362.32 / 362.33 = 1,086.97; document total converts to 1,086.96; residual
  0.01 USD is credited to `ROUNDING`.
- **Edge cases:** A rate with fewer than 12 significant digits is rejected. A zero rate or a negative
  rate is rejected. A currency with zero minor units (JPY) rounds to whole units. When the residual is
  zero, no rounding line is created.

#### GNL-CALC-003 — Allocation share and residual

- **Inputs:** Pool amount, target shares or driver values, residual method, functional minor units.
- **Formula:**
  - `share_i = pool × share_percent_i ÷ 100`, or `share_i = pool × driver_i ÷ SUM(driver)`
  - `rounded_share_i = ROUND_HALF_UP(share_i, MINOR_UNITS)`
  - `residual = pool − SUM(rounded_share_i)`
- **Residual assignment:** `LARGEST_TARGET` adds the residual to the largest rounded share;
  `LAST_TARGET` adds it to the final target in sequence; `ROUNDING_ACCOUNT` posts it separately to
  the `ROUNDING` purpose. Ties are broken by the lowest target code.
- **Worked example:** Pool 100,000.00 USD, three targets with equal driver values 1,000 m² each.
  Shares 33,333.3333 each; rounded 33,333.33 each; sum 99,999.99; residual 0.01; with
  `LARGEST_TARGET` the tie is broken by target code and CC-100 receives 33,333.34. Debits
  33,333.34 + 33,333.33 + 33,333.33 = 100,000.00 = credit to the pool.
- **Edge cases:** A zero pool produces no journal. A target with a zero driver value receives nothing
  unless it is the only target. Negative pools (revenue allocations) follow the same arithmetic with
  the signs reversed on both sides.

#### GNL-CALC-004 — Installment spread

- **Inputs:** Total amount, start date, end date, spreading basis, installment count, currency.
- **Formula:**
  - `EQUAL_MONTHS`: `installment_i = ROUND(total ÷ n, minor)` for i < n; `installment_n = total − SUM(previous)`.
  - `ACTUAL_DAYS`: `installment_i = ROUND(total × days_i ÷ total_days, minor)`; the final installment
    absorbs the residual.
- **Worked example:** 24,000.00 USD from 2026-04-01 to 2027-03-31 over 12 equal months → 2,000.00 per
  month. A 10,000.00 USD schedule over 3 unequal months of 30, 31, and 30 days: 3,296.70, 3,406.59,
  3,296.71 (sum 10,000.00).
- **Edge cases:** A one-month schedule is not a deferral and is rejected. The final installment is
  never negative. A leap day increases `total_days` and is allocated pro rata.

#### GNL-CALC-005 — Retained-earnings roll-forward

- **Inputs:** Opening retained earnings, prior-period adjustment total, current-year result, transfers,
  dividends declared.
- **Formula:** `closing_RE = opening_RE + prior_period_adjustments + result + transfers − dividends`.
- **Sign convention:** A profit and a credit transfer are positive; a loss, a debit adjustment, and a
  dividend are negative.
- **Worked example:** opening 203,000.00; prior-period adjustment −4,000.00; result +96,000.00;
  transfers 0.00; dividends −30,000.00 → closing 265,000.00 USD.
- **Edge cases:** A loss produces a negative result and reduces retained earnings; if retained earnings
  would become negative, the module still rolls forward but reports a negative-equity warning. A
  restatement of comparatives does not change the current-year roll-forward except through the
  prior-period adjustment line.

#### GNL-CALC-006 — Budget availability and commitment ceiling

- **Inputs:** Budget amount, actual posted amount, open commitments, released commitments, tolerance
  percent, control mode.
- **Formula:** `available = budget − actual − SUM(open commitments) + SUM(releases)`;
  `tolerance = ROUND(budget × tolerance_percent ÷ 100, minor)`;
  `ceiling = available + tolerance`.
- **Worked example:** budget 120,000.00; actual 78,500.00; open commitments 30,000.00 → available
  11,500.00; tolerance 5 percent = 6,000.00; ceiling 17,500.00. A 15,000.00 commitment is above
  available and below the ceiling, so it requires controller override. A further 4,000.00 commitment
  raises commitments to 19,000.00 and exceeds the ceiling, so it is rejected.
- **Edge cases:** Control mode `OFF` skips the check. A negative available budget blocks every
  commitment except a release. Tolerance is never applied to the budget itself.

#### GNL-CALC-007 — Intercompany markup and matching difference

- **Inputs:** Cost, markup percent, transaction currency, counterparty reported amount.
- **Formula:** `markup = ROUND(cost × markup_percent ÷ 100, minor)`; `charge = cost + markup`;
  `difference = counterparty_reported − charge`.
- **Worked example:** cost 10,000.00 USD, markup 10 percent → markup 1,000.00, charge 11,000.00;
  counterparty reported 11,000.00 → difference 0.00. If the counterparty reported 10,950.00, the
  difference is −50.00 and the pair is `Disputed` at zero tolerance.
- **Edge cases:** A markup of zero is allowed for pure cost recharges. A negative markup (transfer at
  a discount) is allowed only with controller approval. The difference is always expressed in the
  transaction currency.

#### GNL-CALC-008 — Period result and current-year result

- **Inputs:** Posted revenue and expense balances for the period or year to date.
- **Formula:** `period_result = SUM(revenue credits − revenue debits) − SUM(expense debits − expense credits)`.
  `current_year_result = opening current-year result + SUM(period results)`.
- **Worked example:** March 2026 revenue 280,000.00 and expenses 265,000.00 → period result
  15,000.00. Full year 2026 revenue 1,200,000.00 and expenses 1,104,000.00 → 96,000.00.
- **Edge cases:** A period with no revenue produces a loss. Statistical lines are excluded. The result
  is presented in equity as `CURRENT_YEAR_RESULT` until the year-end transfer.

#### GNL-CALC-009 — Indirect cash flow derivation

- **Inputs:** Period result, non-cash charges, movements in working-capital accounts, investing and
  financing movements, opening and closing cash.
- **Formula:** `operating = result + non_cash_charges − increase_in_receivables − increase_in_inventory
  − increase_in_prepayments + increase_in_payables + increase_in_accruals + increase_in_deferred_revenue`;
  `net_change = operating + investing + financing`; `closing_cash = opening_cash + net_change`.
- **Worked example (Q1 2026):** 15,000.00 + 9,000.00 − 48,000.00 − 6,000.00 + 16,000.00 + 14,000.00 =
  0.00 operating; investing −20,000.00; financing 0.00; net change −20,000.00; opening cash 125,000.00;
  closing cash 105,000.00.
- **Edge cases:** An increase in a working-capital asset is a use of cash and carries a negative sign.
  A non-cash acquisition is disclosed separately and excluded from investing. FX effects on cash are
  shown separately when a foreign-currency bank account exists.

#### GNL-CALC-010 — Closing entry total

- **Inputs:** All profit-and-loss account balances for the fiscal year.
- **Formula:** `closing_total = SUM(credit balances) − SUM(debit balances)`; the closing journal credits
  `CURRENT_YEAR_RESULT` for a profit and debits it for a loss.
- **Worked example:** Revenue 1,200,000.00 credit; expenses 1,104,000.00 debit → closing total
  96,000.00 credit to `CURRENT_YEAR_RESULT`; the transfer journal then debits `CURRENT_YEAR_RESULT`
  96,000.00 and credits `RETAINED_EARNINGS` 96,000.00.
- **Edge cases:** A zero result produces a zero closing entry, which the module records as evidence but
  does not post. An account with both debit and credit movements in the year is closed at its net
  balance.

### 4.3 Validation Rules

| ID | Validation | Applied to | Timing | Error |
|---|---|---|---|---|
| GNL-VAL-001 | Debits equal credits in functional currency | Every journal | Submit and post | GNL-E-001 |
| GNL-VAL-002 | At least two lines and at least one debit and one credit | Every journal | Accept, submit, post | GNL-E-001 |
| GNL-VAL-003 | Account exists in the ledger's chart and is postable | Every line | Accept and post | GNL-E-002 |
| GNL-VAL-004 | Account is not blocked and is effective on the posting date | Every line | Post | GNL-E-003 |
| GNL-VAL-005 | Account purpose is actively mapped in the ledger | Every line | Accept and post | GNL-E-005 |
| GNL-VAL-006 | Control purposes equal the declared control movement | Every journal with control lines | Accept and post | GNL-E-006 |
| GNL-VAL-007 | Control accounts are not used by manual journals | Manual journals | Post | GNL-E-007 |
| GNL-VAL-008 | Required dimensions present and values active and in range | Every line | Accept and post | GNL-E-008 |
| GNL-VAL-009 | Balance-preserving dimension constraint satisfied | Journals on balanced dimensions | Post | GNL-E-001 |
| GNL-VAL-010 | Period accepts the posting for the entry type and authority | Every journal | Post | GNL-E-009 |
| GNL-VAL-011 | Period is not permanently closed | Every journal | Post and reopen | GNL-E-010 |
| GNL-VAL-012 | Adjustment-period entry type and authority | Adjustment postings | Post | GNL-E-011 |
| GNL-VAL-013 | Exchange rate present, positive, and within the rate-age window when foreign | Foreign-currency journals | Accept and post | GNL-E-012 |
| GNL-VAL-014 | Approval complete and approver authorized | Manual journals above threshold | Post | GNL-E-013 |
| GNL-VAL-015 | Actor holds the required authority for the action | Reopen, waiver, prior-period, settlement override | Action | GNL-E-014 |
| GNL-VAL-016 | Record is not immutable for the attempted change | All posted and locked records | Action | GNL-E-015 |
| GNL-VAL-017 | Preparer, approver, and poster are distinct where required | Manual journals and close sign-off | Approval, posting, sign-off | GNL-E-016 |
| GNL-VAL-018 | Allocation rule is complete and shares or sequences valid | Allocation rules | Activation and run | GNL-E-017 |
| GNL-VAL-019 | No duplicate run, occurrence, or installment | Allocations, recurring, schedules | Generation and posting | GNL-E-018 |
| GNL-VAL-020 | Source event is unique or an identical replay | All inbound journals | Acceptance | GNL-E-004 |
| GNL-VAL-021 | Batch size within the source maximum | All inbound batches | Acceptance | GNL-E-027 |
| GNL-VAL-022 | Schedule and allocation totals reconcile to their pool or total | Allocations and schedules | Run and posting | GNL-E-017 / GNL-E-020 |
| GNL-VAL-023 | Subledger gate and suspense clearance satisfied | Close runs | Sign-off | GNL-E-023 / GNL-E-024 |
| GNL-VAL-024 | Budget availability and authority for override | Commitments and postings | Commitment | GNL-E-025 |
| GNL-VAL-025 | Year-end prerequisites satisfied | Year-end runs | Start and completion | GNL-E-026 |

### 4.4 Error Catalog

| ID | Class | Condition | Business message | Recovery |
|---|---|---|---|---|
| GNL-E-001 | `VALIDATION` | Journal is unbalanced, has fewer than two lines, lacks a required field, or violates a balance-preserving rule. | "The journal does not balance or is incomplete; debits and credits must be equal in the ledger currency." | Correct the lines or amounts and resubmit. |
| GNL-E-002 | `VALIDATION` | Ledger, account, chart, or purpose configuration is invalid, conflicting, or unknown (including a second primary ledger or a second single-cardinality mapping). | "The ledger or account configuration does not permit this entry." | Correct the configuration or the referenced account and retry. |
| GNL-E-003 | `POLICY` | Account is blocked for posting. | "Account {code} is blocked: {reason}." | Use an open account or have the block lifted with authority. |
| GNL-E-004 | `DUPLICATE` | The same source event is replayed with different content. | "Source event {id} was already posted with different content." | Reverse the original or submit a new source event. |
| GNL-E-005 | `VALIDATION` | Account purpose is not mapped in the ledger on the posting date. | "Purpose {purpose} is not mapped to an account in this ledger." | Map the purpose or correct the line. |
| GNL-E-006 | `VALIDATION` | Control-account movement declared by the source differs from the journal's control lines, or a batch mixes journals that cannot post. | "Control movement for {purpose} is {declared} but the journal posts {actual}." | Correct the control lines or the declared movement. |
| GNL-E-007 | `POLICY` | A manual journal posts directly to a control account. | "Account {code} is a control account and cannot be posted manually." | Post through the owning subledger or use the designated control-posting authority. |
| GNL-E-008 | `VALIDATION` | A required dimension is missing, or a dimension code or value is unknown, inactive, blocked, or outside its validity dates. | "Dimension {dimension} is required or invalid for this line." | Supply a valid value. |
| GNL-E-009 | `PERIOD` | The period or ledger does not accept the posting (future, closed, soft-closed without authority, suspended ledger). | "Period {period} is {status} and cannot accept this posting." | Change the posting date, obtain authority, or reopen the period. |
| GNL-E-010 | `PERIOD` | The period is permanently closed or the state change is irreversible. | "Period {period} is permanently closed and cannot be reopened." | Post to the current open period as a correction. |
| GNL-E-011 | `POLICY` | An adjustment-period posting lacks the permitted entry type or year-end authority. | "Adjustment period {period} accepts only year-end adjustments with authority." | Use an authorized adjustment entry or post to a normal open period. |
| GNL-E-012 | `RATE` | A foreign-currency journal has no usable rate, or foreign-currency posting is disabled. | "A valid exchange rate is required for {currency} to {functional} on {date}." | Provide an approved rate or enable foreign-currency posting. |
| GNL-E-013 | `APPROVAL` | Approval is missing, incomplete, or given by an unauthorized actor. | "This journal requires approval by {role} before posting." | Obtain the required approval. |
| GNL-E-014 | `POLICY` | The actor lacks the specific authority for reopen, waiver, prior-period correction, control posting, or override. | "Your role does not hold the authority required for this action." | Obtain authority or ask an authorized actor to act. |
| GNL-E-015 | `IMMUTABLE` | The record is posted, locked, or in a state that forbids the change. | "This record is final and cannot be changed." | Reverse and re-enter, or use the permitted correction path. |
| GNL-E-016 | `APPROVAL` | Segregation of duties is violated (preparer approves, approver posts, preparer signs off). | "The same actor cannot perform both steps of this control." | Assign the step to another authorized actor. |
| GNL-E-017 | `VALIDATION` | Allocation rule or run is invalid: shares do not total 100, sequence is cyclic, or shares do not reconcile to the pool. | "The allocation does not reconcile to its pool." | Correct the rule or recalculate. |
| GNL-E-018 | `DUPLICATE` | A run, recurring occurrence, or schedule installment already exists for the period. | "This run or occurrence has already been posted." | Reverse the existing run or use the generated journal. |
| GNL-E-019 | `VALIDATION` | Reciprocal allocation did not converge within the maximum iterations. | "Reciprocal allocation did not converge; check the driver values." | Correct drivers or increase the iteration limit with authority. |
| GNL-E-020 | `VALIDATION` | Schedule installments do not sum to the total, or the dates are invalid. | "The schedule does not reconcile to its total amount." | Correct the installments or the total. |
| GNL-E-021 | `VALIDATION` | The two sides of an intercompany pair do not agree, or a pair journal is unbalanced. | "The intercompany pair is out of balance by {amount}." | Correct the counterparty entry or the charge. |
| GNL-E-022 | `RECONCILIATION` | The intercompany pair is unmatched or disputed, so elimination or settlement is not allowed. | "The pair is not matched and cannot be eliminated or settled." | Match the pair or obtain controller override. |
| GNL-E-023 | `RECONCILIATION` | A close gate or blocking task is not satisfied. | "The close cannot proceed: {gate} has not passed." | Complete the gate task or clear the exception. |
| GNL-E-024 | `RECONCILIATION` | The GNL control balance differs from the certified subledger total beyond tolerance. | "The {purpose} control account differs from the subledger by {amount}." | Investigate, post a correction, and re-certify. |
| GNL-E-025 | `POLICY` | Budget availability is insufficient and no override authority is held. | "Budget for {account}/{dimension} is insufficient by {amount}." | Request an override, revise the budget, or cancel the commitment. |
| GNL-E-026 | `POLICY` | Year-end prerequisites are not met. | "The fiscal year cannot close: {reason}." | Complete the open periods, gates, or journals. |
| GNL-E-027 | `VALIDATION` | The submission exceeds the source's maximum batch size. | "The submission contains {count} journals; the maximum is {max}." | Split the submission. |

## 5. Algorithms

Algorithms are written in neutral pseudocode. Money keeps its currency; adding different currencies is
an error. `ROUND_HALF_UP(x, c)` rounds to `c` decimal places, ties away from zero.
`MINOR_UNITS(currency)` returns the ISO 4217 minor-unit scale. *(Shared definition, locally restated.)*

`CONVERT(amount, from, to, rate, date)` = `ROUND_HALF_UP(amount × rate, MINOR_UNITS(to))`, where the
rate is quoted as 1 unit of `from` = `rate` units of `to` with a rate type and effective date;
triangulation goes through the functional currency and rounds only at the final step.
`NATURAL_NET(lines, purpose)` returns the net movement of the lines carrying a purpose in the natural
sign of that purpose's account type — debit-positive for `ASSET` and `EXPENSE`, credit-positive for
`LIABILITY`, `EQUITY`, and `REVENUE`. `PERIOD_ACCEPTS(period, entry_type, authorities)` applies the
gate table of §7.6.7.

### 5.1 GNL-ALG-001 — Validate and post a journal

```text
ALGORITHM GNL-ALG-001 — Validate and post a journal

INPUT:
  submission: JournalSubmission        // envelope per §7.6.1, one or more journals
  ledger: Ledger
OUTPUT:
  results: list<JournalResult>         // one per journal, in submission order
  posted_count, rejected_count

PRECONDITIONS:
  - submission.envelope_version is supported
  - ledger.status = Active

POSTCONDITIONS:
  - every accepted journal is Posted exactly once and balances in functional currency
  - every rejected journal has a GNL error and no balance effect
  - a replay returns the original journal_id with duplicate = true

STEPS:
  1. IF submission.envelope_version.major > SUPPORTED_MAJOR THEN RAISE GNL-E-002
  2. IF COUNT(submission.journals) > source.max_batch_size THEN RAISE GNL-E-027
  3. LET atomic := submission.atomic_batch
  4. FOR EACH j IN submission.journals ORDER BY submitted sequence:
       5. LET existing := FIND JournalEntry WHERE ledger_id = ledger.id
                            AND source_event_id = j.source_event_id
       6. IF existing EXISTS THEN
              IF HASH(j) = existing.payload_hash THEN
                  APPEND Result{Accepted, existing.journal_id, duplicate: true} TO results
                  CONTINUE
              ELSE RAISE GNL-E-004
       7. IF j.lines < 2 OR COUNT(debits) = 0 OR COUNT(credits) = 0 THEN RAISE GNL-E-001
       8. LET period := PERIOD_CONTAINING(ledger, j.posting_date)
       9. IF period NOT EXISTS THEN RAISE GNL-E-009
      10. IF NOT PERIOD_ACCEPTS(period, j.entry_type, actor.authorities) THEN RAISE GNL-E-009
      11. FOR EACH line IN j.lines:
              LET account := ACCOUNT(ledger.chart, line.account_code)
              IF account NOT postable OR account.chart <> ledger.chart THEN RAISE GNL-E-002
              IF account.blocked OR NOT EFFECTIVE(account, j.posting_date) THEN RAISE GNL-E-003
              LET mapping := ACTIVE_MAPPING(ledger, line.account_purpose, j.posting_date)
              IF mapping NOT EXISTS THEN RAISE GNL-E-005
              IF mapping.is_control AND j.source_module = GNL AND NOT actor.control_posting THEN
                  RAISE GNL-E-007
              VALIDATE_DIMENSIONS(line, account, j.posting_date)   // GNL-E-008
              IF line.currency <> ledger.functional_currency THEN
                  LET line.functional := CONVERT(line.amount, line.currency,
                                                 ledger.functional_currency, j.rate, j.posting_date)
      12. LET residual := ROUND(TOTAL(j.transaction_amount) × j.rate) − SUM(line.functional)
      13. IF residual <> 0 THEN ADD_ROUNDING_LINE(j, residual)          // GNL-CALC-002
      14. IF SUM(j.debit) <> SUM(j.credit) THEN RAISE GNL-E-001
      15. FOR EACH control IN j.control_movement:
              IF control.net_amount <> NATURAL_NET(j.lines, control.account_purpose)
                  THEN RAISE GNL-E-006
      16. IF j.reverses_journal_id IS NOT NULL THEN
              VALIDATE_REVERSAL(j)                                      // GNL-ALG-011
      17. IF atomic AND a prior journal in the batch was rejected THEN ROLLBACK ALL
      18. POST(j): assign journal_number, status := Posted, posted_at := now
      19. UPDATE AccountBalance OPENING/PERIOD/CLOSING for every line
      20. PUBLISH evt.gnl.journal.posted
      21. APPEND Result{Accepted, j.journal_id, duplicate: false} TO results
  22. RETURN results, posted_count, rejected_count

ERRORS:
  - GNL-E-001 unbalanced or incomplete journal
  - GNL-E-002 unsupported envelope, unregistered source, invalid account
  - GNL-E-003 blocked account
  - GNL-E-004 duplicate source event with different content
  - GNL-E-005 unmapped purpose
  - GNL-E-006 control movement mismatch
  - GNL-E-007 manual posting to a control account
  - GNL-E-008 invalid dimension
  - GNL-E-009 period or ledger does not accept posting
  - GNL-E-027 batch too large

EXAMPLE:
  Journal JE-2026-004182, posting date 2026-04-30, period 2026-04 (Open):
    line 1: 620000 Rent expense, debit 3,500.00 USD, COST_CENTER CC-100
    line 2: 210000 Accrued liabilities, credit 3,500.00 USD
  Step 14: 3,500.00 = 3,500.00 → balanced. Step 15: no control purpose. Posted once.
  A replay of the same source event returns JE-2026-004182 with duplicate = true.
  A second journal with credit 3,450.00 fails at step 14 with GNL-E-001 (difference 50.00 USD).
```

### 5.2 GNL-ALG-002 — Build a trial balance

```text
ALGORITHM GNL-ALG-002 — Build a trial balance

INPUT:
  ledger: Ledger
  period: AccountingPeriod
  include_statistical: bool
OUTPUT:
  rows: list<TrialBalanceRow>
  totals: {debit, credit, balanced}

PRECONDITIONS:
  - period belongs to ledger
POSTCONDITIONS:
  - SUM(rows.closing_debit) = SUM(rows.closing_credit)
  - rows.opening + rows.period = rows.closing for every account

STEPS:
  1. LET rows := empty
  2. FOR EACH postable account IN ledger.chart ORDER BY account_code:
       3. LET opening := OPENING_BALANCE(ledger, account, period.fiscal_year)   // 0 if none
       4. LET movement := SUM(posted lines WHERE account = account AND period <= period)
       5. LET row := {account_code, opening_debit: opening.debit,
                       opening_credit: opening.credit,
                       period_debit: movement.debit - prior_movement.debit,
                       period_credit: movement.credit - prior_movement.credit}
       6. LET row.closing_debit := row.opening_debit + row.period_debit
       7. LET row.closing_credit := row.opening_credit + row.period_credit
       8. IF row.closing_debit <> 0 AND row.closing_credit <> 0 THEN
              NET_ONE_SIDE(row)                         // net debit against credit, keep one side
       9. IF include_statistical = false THEN EXCLUDE statistical-only accounts
      10. APPEND row TO rows
  11. LET totals := SUM(rows.closing_debit), SUM(rows.closing_credit)
  12. RETURN rows, {debit: totals.debit, credit: totals.credit,
                    balanced: totals.debit = totals.credit}

ERRORS:
  - reports an out-of-balance difference rather than raising; the difference is shown on the report

EXAMPLE:
  March 2026, ledger NW-PRIMARY: closing debits 900,000.00 USD, closing credits 900,000.00 USD,
  balanced = true. Account 110000 shows opening 84,000.00, period debit 280,000.00,
  period credit 232,000.00, closing debit 132,000.00.
```

### 5.3 GNL-ALG-003 — Generate recurring journal occurrences

```text
ALGORITHM GNL-ALG-003 — Generate recurring journal occurrences

INPUT:
  recurring: RecurringJournal
  run_date: date
  policy: enum(CATCH_UP | SKIP | BLOCK)
OUTPUT:
  generated: list<JournalEntry>
  skipped_occurrences: list<date>

PRECONDITIONS:
  - recurring.status = Active
  - recurring.start_date <= run_date
POSTCONDITIONS:
  - one journal per occurrence date; no occurrence generated twice
  - recurring.next_run_date is the first future occurrence

STEPS:
  1. LET due := OCCURRENCES(recurring, FROM recurring.next_run_date, TO run_date)
  2. IF due IS EMPTY THEN RETURN empty, empty
  3. IF policy = SKIP THEN LET due := [LAST(due)]
  4. IF policy = BLOCK AND COUNT(due) > 1 THEN RAISE GNL-E-009
  5. FOR EACH occurrence IN due ORDER BY date:
       6. IF JOURNAL_EXISTS(recurring.id, occurrence) THEN
              APPEND existing TO skipped_occurrences
              CONTINUE
       7. LET journal := BUILD_FROM_TEMPLATE(recurring, occurrence)
       8. IF recurring.amount_mode = VARIABLE THEN
              journal := APPLY_VARIABLE_AMOUNTS(journal, recurring.variable_inputs)
       9. VALIDATE_AND_POST(journal)                         // GNL-ALG-001
      10. IF recurring.auto_reverse THEN
              SCHEDULE_REVERSAL(journal, recurring.reversal_rule)
      11. APPEND journal TO generated
  12. LET recurring.last_run_date := MAX(due)
  13. LET recurring.next_run_date := NEXT_OCCURRENCE(recurring, after MAX(due))
  14. IF recurring.end_date IS NOT NULL AND next_run_date > end_date THEN
          recurring.status := Completed
  15. RETURN generated, skipped_occurrences

ERRORS:
  - GNL-E-009 when the occurrence period does not accept posting and policy = BLOCK
  - GNL-E-018 when an occurrence already has a journal

EXAMPLE:
  Monthly recurring journal, fixed 2,000.00 USD debit to rent, start 2026-01-31, next run 2026-05-31.
  Generation runs on 2026-07-05 with CATCH_UP → occurrences 2026-05-31 and 2026-06-30 are posted;
  next_run_date becomes 2026-07-31. A second run on the same date generates nothing.
```

### 5.4 GNL-ALG-004 — Compute allocation shares

```text
ALGORITHM GNL-ALG-004 — Compute allocation shares

INPUT:
  rule: AllocationRule
  period: AccountingPeriod
OUTPUT:
  run: AllocationRun                // shares, residual, journal draft

PRECONDITIONS:
  - rule.status = Active
  - period accepts posting for the run's journal
  - pool amount <> 0
POSTCONDITIONS:
  - SUM(shares.rounded_amount) = pool
  - SUM(debits) = SUM(credits) in the allocation journal

STEPS:
  1. LET pool := POOL_AMOUNT(rule, period)                 // per basis: period movement or budget
  2. IF pool = 0 THEN RAISE GNL-E-017
  3. IF rule.method = FIXED_PERCENTAGE THEN
          LET raw_i := pool × target.share_percent_i ÷ 100
     ELSE
          LET total_driver := SUM(rule.targets.driver_value)
          IF total_driver = 0 THEN RAISE GNL-E-017
          LET raw_i := pool × target.driver_value_i ÷ total_driver
  4. FOR EACH target: LET rounded_i := ROUND_HALF_UP(raw_i, MINOR_UNITS(ledger.functional_currency))
  5. LET residual := pool − SUM(rounded_i)
  6. IF residual <> 0 THEN
          IF residual_method = LARGEST_TARGET THEN ADD residual TO target with MAX(rounded)
          ELSE IF residual_method = LAST_TARGET THEN ADD residual TO final target
          ELSE CREATE rounding line with purpose ROUNDING for residual
  7. LET journal := {entry_type: ALLOCATION, posting_date: period.end_date,
                     lines: [debit target_i rounded_i; credit pool account pool]}
  8. RETURN run{shares, residual, journal}

ERRORS:
  - GNL-E-017 when the pool is zero, shares do not total 100, or no driver value exists
  - GNL-E-019 only for reciprocal rules (see GNL-ALG-005)

EXAMPLE:
  pool 100,000.00 USD, three targets with driver 1,000 each:
  raw 33,333.3333 each → rounded 33,333.33 each → sum 99,999.99 → residual 0.01
  LARGEST_TARGET with a tie broken by code → CC-100 gets 33,333.34
  Journal: debit 640500/CC-100 33,333.34; debit 640500/CC-200 33,333.33;
           debit 640500/CC-300 33,333.33; credit 640500/CC-POOL 100,000.00.
```

### 5.5 GNL-ALG-005 — Solve step-down and reciprocal allocations

```text
ALGORITHM GNL-ALG-005 — Solve step-down and reciprocal allocations

INPUT:
  rule: AllocationRule
  pools: map<service_center, money>
  relationships: list<{from, to, share_percent}>
OUTPUT:
  allocation: map<target, money>
  iterations, max_delta

PRECONDITIONS:
  - total of outgoing shares from each service center <= 100 percent
POSTCONDITIONS:
  - SUM(allocation to final targets) = SUM(pools)
  - no pool allocated twice

STEPS:
  1. IF rule.method = STEP_DOWN THEN
       2. ORDER service centers BY target.sequence
       3. FOR EACH center IN order:
              LET distributable := pools[center] + received[center]
              FOR EACH relationship FROM center:
                    LET amount := ROUND(distributable × share_percent ÷ 100, minor)
                    ADD amount TO pools[to] IF to is a service center
                    ADD amount TO allocation[to] IF to is a final target
              SET received[center] := 0 after allocation
       4. RETURN allocation, iterations: 1, max_delta: 0
  5. ELSE                                     // RECIPROCAL
       6. LET untargeted := SUM(pools)
       7. LET iteration := 0
       8. REPEAT
              LET prior := COPY(allocation)
              FOR EACH center ORDER BY sequence:
                    LET distributable := pools[center]
                    FOR EACH relationship INTO center:
                          LET distributable := distributable + received[center]
                    FOR EACH relationship FROM center:
                          LET amount := distributable × share_percent ÷ 100
                          ADD amount TO allocation[to] OR received[to]
              LET max_delta := MAX(ABS(allocation[t] − prior[t]))
              LET iteration := iteration + 1
          UNTIL max_delta <= rule.tolerance OR iteration >= rule.max_iterations
  9. IF max_delta > rule.tolerance THEN RAISE GNL-E-019
 10. LET residual := SUM(pools) − SUM(allocation)
 11. ASSIGN residual per rule.residual_method
 12. RETURN allocation, iteration, max_delta

ERRORS:
  - GNL-E-019 when the reciprocal solution does not converge
  - GNL-E-017 when a step-down sequence is cyclic or shares exceed 100 percent

EXAMPLE:
  IT pool 60,000.00; Facilities pool 40,000.00.
  IT → Facilities 20 percent, Assembly 50 percent, Packing 30 percent.
  Facilities → IT 10 percent, Assembly 60 percent, Packing 30 percent.
  Solved totals: IT 65,306.122449; Facilities 53,061.224490.
  Assembly 32,653.061224 + 31,836.734694 = 64,489.795918 → 64,489.80.
  Packing 19,591.836735 + 15,918.367347 = 35,510.204082 → 35,510.20.
  Sum 100,000.00; iterations 8; max_delta 0.0041.
```

### 5.6 GNL-ALG-006 — Generate schedule installments and reversals

```text
ALGORITHM GNL-ALG-006 — Generate schedule installments and reversals

INPUT:
  schedule: AccrualSchedule
  through_period: AccountingPeriod
OUTPUT:
  generated: list<JournalEntry>

PRECONDITIONS:
  - schedule.status = Active
  - SUM(installments.amount) = schedule.total_amount
POSTCONDITIONS:
  - each installment posts once, in its own period
  - remaining_amount = total_amount − SUM(posted installments)
  - on completion, status = Completed

STEPS:
  1. LET due := installments WHERE period <= through_period AND posted_journal_id IS NULL
  2. FOR EACH installment IN due ORDER BY seq:
       3. IF JOURNAL_EXISTS(schedule.id, installment.seq) THEN CONTINUE
       4. LET journal := {entry_type: schedule.type, posting_date: installment.period.end_date,
                          lines: [target account, installment.amount, side per schedule type],
                                 [offset purpose, installment.amount, opposite side]}
       5. POST(journal)                                          // GNL-ALG-001
       6. SET installment.posted_journal_id := journal.id
       7. IF schedule.auto_reverse THEN
              LET reversal_date := FIRST_DAY_OF_NEXT_PERIOD(installment.period)
              POST_REVERSAL(journal, reversal_date)               // GNL-ALG-011
       8. SET schedule.remaining_amount := remaining_amount − installment.amount
  9. IF remaining_amount = 0 THEN schedule.status := Completed
 10. RETURN generated

ERRORS:
  - GNL-E-020 when installments do not reconcile
  - GNL-E-009 when the installment period does not accept posting
  - GNL-E-018 when an installment already exists

EXAMPLE:
  Prepaid insurance 24,000.00 USD, 12 installments of 2,000.00 from April 2026.
  Through December 2026: nine journals debit insurance expense 2,000.00 and credit prepaid expense
  2,000.00. remaining_amount = 24,000.00 − 18,000.00 = 6,000.00. Status remains Active until March 2027.
```

### 5.7 GNL-ALG-007 — Match and eliminate intercompany pairs

```text
ALGORITHM GNL-ALG-007 — Match and eliminate intercompany pairs

INPUT:
  pairs: list<IntercompanyPair>
  tolerance: money
  as_of_period: AccountingPeriod
OUTPUT:
  matched: list<IntercompanyPair>
  breaks: list<IntercompanyBreak>
  elimination_journal: JournalEntry

PRECONDITIONS:
  - both sides of each candidate pair are posted, or the pair is explicitly one-sided
POSTCONDITIONS:
  - every pair is Matched, PartiallyMatched, or Disputed
  - elimination removes only matched amounts and balances to zero

STEPS:
  1. GROUP pairs BY (counterparty_legal_entity, document_reference, transaction_currency)
  2. FOR EACH group:
       3. LET receivable := SUM(due_from amounts)
       4. LET payable := SUM(due_to amounts)
       5. LET difference := payable − receivable
       6. IF ABS(difference) <= tolerance THEN status := Matched
          ELSE IF MIN(receivable, payable) > 0 THEN status := PartiallyMatched
          ELSE status := Disputed
       7. SET pair.matching_amount := MIN(receivable, payable); pair.difference := difference
       8. IF status = Disputed THEN APPEND break TO breaks
  9. LET matched_total := SUM(matching_amount WHERE status IN (Matched, PartiallyMatched))
 10. LET elim := {entry_type: ELIMINATION, posting_date: as_of_period.end_date, lines: []}
 11. ADD debit INTERCOMPANY_PAYABLE matched_total; credit INTERCOMPANY_RECEIVABLE matched_total
 12. ADD debit intercompany revenue matched_total; credit intercompany expense matched_total
 13. FOR EACH pair WITH unrealised margin in buyer inventory:
          ADD debit cost of sales margin_amount; credit inventory margin_amount
 14. POST(elim)                                                // GNL-ALG-001
 15. RETURN matched, breaks, elim

ERRORS:
  - GNL-E-021 when a pair's own due-to and due-from journals do not balance
  - GNL-E-022 when elimination is requested for an unmatched pair

EXAMPLE:
  Entity A due-from 12,000.00 USD; entity B due-to 12,000.00 USD; tolerance 0.00.
  difference 0.00 → Matched. Elimination: debit INTERCOMPANY_PAYABLE 12,000.00;
  credit INTERCOMPANY_RECEIVABLE 12,000.00; debit revenue 12,000.00; credit expense 12,000.00.
  If half of the goods with a 2,000.00 margin remain in B's inventory, an additional line removes
  1,000.00 from inventory and cost of sales.
```

### 5.8 GNL-ALG-008 — Year-end close and retained-earnings roll-forward

```text
ALGORITHM GNL-ALG-008 — Year-end close and retained-earnings roll-forward

INPUT:
  ledger: Ledger
  fiscal_year: int
OUTPUT:
  run: YearEndRun
  closing_journal, transfer_journal: JournalEntry
  opening_balances: list<OpeningBalance>

PRECONDITIONS:
  - every normal and adjustment period of fiscal_year is Closed
  - every close gate for the final period passed
POSTCONDITIONS:
  - every profit-and-loss account has zero balance
  - retained_earnings_closing = opening + adjustments + result + transfers − dividends
  - opening balances of fiscal_year + 1 equal closing balance-sheet balances

STEPS:
  1. LET pl := profit-and-loss accounts with non-zero balance for fiscal_year
  2. LET result := SUM(credit balances) − SUM(debit balances)
  3. IF result <> 0 THEN
          LET closing := BUILD_JOURNAL(entry_type YEAR_END, date fiscal_year.end,
                          debit each debit-balance P&L account, credit each credit-balance P&L account,
                          balance to CURRENT_YEAR_RESULT)
          POST(closing)                                       // GNL-ALG-001
  4. IF result <> 0 THEN
          LET transfer := BUILD_JOURNAL(entry_type YEAR_END, date fiscal_year.end,
                          debit CURRENT_YEAR_RESULT result, credit RETAINED_EARNINGS result)
          POST(transfer)
  5. LET opening_RE := BALANCE(RETAINED_EARNINGS, first day of fiscal_year)
  6. LET adjustments := SUM(PRIOR_PERIOD_ADJUSTMENT postings in fiscal_year)
  7. LET dividends := SUM(dividend postings against RETAINED_EARNINGS in fiscal_year)
  8. LET transfers := SUM(reserve transfers against RETAINED_EARNINGS in fiscal_year)
  9. LET closing_RE := opening_RE + adjustments + result + transfers − dividends
 10. FOR EACH balance-sheet account:
          CREATE OpeningBalance{year: fiscal_year + 1, debit/credit: closing balance, locked: true}
 11. IF SUM(opening debits) <> SUM(opening credits) THEN RAISE GNL-E-001
 12. SET run.status := Completed; PUBLISH evt.gnl.year.closed
 13. RETURN run, closing, transfer, opening_balances

ERRORS:
  - GNL-E-026 when a period of the fiscal year is not closed or a gate failed
  - GNL-E-001 when opening balances do not balance

EXAMPLE:
  Revenue 1,200,000.00; expenses 1,104,000.00 → result 96,000.00.
  Closing journal: debit revenue 1,200,000.00; credit each expense 1,104,000.00;
  credit CURRENT_YEAR_RESULT 96,000.00.
  Transfer: debit CURRENT_YEAR_RESULT 96,000.00; credit RETAINED_EARNINGS 96,000.00.
  opening RE 203,000.00 − prior-period adjustment 4,000.00 + result 96,000.00 − dividends 30,000.00
  = closing RE 265,000.00. Opening balances: assets 812,000.00 = liabilities 347,000.00 + equity
  465,000.00 (share capital 200,000.00 + retained earnings 265,000.00).
```

### 5.9 GNL-ALG-009 — Check budget availability and record a commitment

```text
ALGORITHM GNL-ALG-009 — Check budget availability and record a commitment

INPUT:
  request: {account, period, dimensions, amount, requester}
  version: BudgetVersion
OUTPUT:
  commitment: BudgetCommitment
  available_before, available_after, override_required: bool

PRECONDITIONS:
  - version.status = Active and version.fiscal_year = period.fiscal_year
POSTCONDITIONS:
  - open commitments never exceed the commitment ceiling without override
  - available_after = available_before − amount for an accepted commitment

STEPS:
  1. IF version.control_mode = OFF THEN CREATE commitment and RETURN accepted
  2. LET budget := BUDGET_LINE(version, account, period, dimensions)
  3. LET actual := SUM(posted amounts for account, period, dimensions)
  4. LET open := SUM(commitments WHERE status IN (Open, PartiallyConsumed))
  5. LET released := SUM(releases)
  6. LET available := budget − actual − open + released
  7. LET tolerance := ROUND(budget × version.tolerance_percent ÷ 100, minor)
  8. LET ceiling := available + tolerance
  9. IF request.amount <= available THEN CREATE commitment, status Open
     ELSE IF request.amount <= ceiling THEN
              REQUIRE override authority; IF absent RAISE GNL-E-025
              CREATE commitment with override evidence
     ELSE RAISE GNL-E-025
 10. RETURN commitment, available, available − amount, override_required

ERRORS:
  - GNL-E-025 when the commitment exceeds available budget plus tolerance

EXAMPLE:
  budget 120,000.00; actual 78,500.00; open commitments 30,000.00 → available 11,500.00.
  tolerance 5 percent = 6,000.00 → ceiling 17,500.00.
  Request 15,000.00: above available, below ceiling → accepted with controller override.
  Second request 4,000.00: commitments become 19,000.00 > 17,500.00 → GNL-E-025.
```

### 5.10 GNL-ALG-010 — Reconcile a subledger control account

```text
ALGORITHM GNL-ALG-010 — Reconcile a subledger control account

INPUT:
  source_module: enum
  ledger: Ledger
  period: AccountingPeriod
  certification: {event_count, control_balances: map<purpose, money>}
OUTPUT:
  result: {status, differences: list<Break>, missing_events, excess_events}

PRECONDITIONS:
  - control purposes for the source are mapped in the ledger
POSTCONDITIONS:
  - result.status = Reconciled only when every difference is within tolerance
  - every break names the purpose, declared amount, GNL amount, and difference

STEPS:
  1. FOR EACH purpose IN source.required_control_purposes:
       2. LET gl_balance := CLOSING_BALANCE(control account for purpose, period,
                                             natural sign)
       3. LET declared := certification.control_balances[purpose]
       4. LET difference := declared − gl_balance
       5. IF ABS(difference) > tolerance THEN APPEND Break{purpose, declared, gl_balance, difference}
  6. LET gl_count := COUNT(posted journals WHERE source = source AND period = period)
  7. LET missing := certification.event_count − gl_count
  8. IF missing <> 0 THEN APPEND Break{event_count, declared, gl_count, missing}
  9. LET rejected := rejected submissions for the source and period
 10. LET status := Reconciled IF breaks IS EMPTY ELSE Break
 11. RETURN result

ERRORS:
  - GNL-E-024 when the gate is evaluated and a break exists

EXAMPLE:
  ACP certifies 42 events and an AP_TRADE closing control balance of 86,500.00 USD for 2026-04.
  GNL's AP_TRADE control balance is 86,500.00 → difference 0.00; status Reconciled.
  If GNL holds 41 journals, the result reports one missing event and the close gate fails with GNL-E-024.
```

### 5.11 GNL-ALG-011 — Reverse a posted journal

```text
ALGORITHM GNL-ALG-011 — Reverse a posted journal

INPUT:
  original: JournalEntry
  rule: enum(SAME_PERIOD | NEXT_PERIOD | SPECIFIED_DATE)
  requested_date: date (optional)
  reason_code: string
OUTPUT:
  reversal: JournalEntry

PRECONDITIONS:
  - original.status = Posted
  - original.reversed_by_journal_id IS NULL
POSTCONDITIONS:
  - reversal mirrors every line with debit and credit exchanged
  - original.status = Reversed; original.reversed_by_journal_id = reversal.id

STEPS:
  1. IF original.entry_type = REVERSAL THEN RAISE GNL-E-015
  2. IF original.reversed_by_journal_id IS NOT NULL THEN RAISE GNL-E-015
  3. LET date := SELECT_REVERSAL_DATE(rule, original, requested_date)
  4. LET period := PERIOD_CONTAINING(original.ledger, date)
  5. IF NOT PERIOD_ACCEPTS(period, REVERSAL, actor.authorities) THEN RAISE GNL-E-009
  6. LET reversal := COPY(original) WITH
          status: Draft, entry_type: REVERSAL, posting_date: date,
          reverses_journal_id: original.id, reversal_rule: NONE,
          lines: FOR EACH line: {debit: line.credit, credit: line.debit, dimensions unchanged}
  7. ASSIGN reason_code; VALIDATE_AND_POST(reversal)
  8. SET original.status := Reversed; original.reversed_by_journal_id := reversal.id
  9. RETURN reversal

ERRORS:
  - GNL-E-015 when the journal is already reversed or is itself a reversal
  - GNL-E-009 when the selected reversal date is not in an accepting period

EXAMPLE:
  Original journal posted 2026-04-30 for 3,500.00 (debit rent, credit accrued liabilities).
  Rule SAME_PERIOD and period 2026-04 still Open → reversal dated 2026-04-30:
  debit accrued liabilities 3,500.00; credit rent 3,500.00. Net effect on April is zero.
  With NEXT_PERIOD the reversal posts 2026-05-01 in period 2026-05.
```

### 5.12 GNL-ALG-012 — Evaluate close gates and sign off

```text
ALGORITHM GNL-ALG-012 — Evaluate close gates and sign off

INPUT:
  close_run: CloseRun
  period: AccountingPeriod
OUTPUT:
  status: enum(PendingSignOff | Blocked | SignedOff)
  gate_results: list

PRECONDITIONS:
  - period.status IN (Open, SoftClosed)
POSTCONDITIONS:
  - SignedOff only when every blocking task is Completed and every gate passed
  - period status changes only through sign-off

STEPS:
  1. FOR EACH task IN close_run.checklist ORDER BY sequence:
       2. IF task.dependencies NOT ALL (Completed | Waived) THEN task.status := Blocked; CONTINUE
       3. IF task.gate_type = CONTROL_RECONCILIATION THEN
              LET result := RECONCILE(task.gate_parameter)          // GNL-ALG-010
              IF NOT result.passed THEN APPEND failure TO gate_results
       4. IF task.gate_type = JOURNAL_COMPLETENESS THEN
              IF EXISTS unposted approved journals OR rejected source events in period THEN
                  APPEND failure TO gate_results
       5. IF task.gate_type = MANUAL_ATTESTATION AND task.evidence IS EMPTY THEN
              APPEND failure TO gate_results
  6. IF gate_results HAS failure THEN
          IF gate_enforcement = BLOCK THEN RETURN Blocked, gate_results
          ELSE record warning
  7. IF ANY blocking task NOT Completed THEN RETURN InProgress, gate_results
  8. IF actor <> close_authority THEN RAISE GNL-E-014
  9. IF actor prepared the last adjusting journal THEN RAISE GNL-E-016
 10. SET close_run.status := SignedOff; period.status := target status
 11. PUBLISH evt.gnl.period.status_changed, evt.gnl.close.completed
 12. RETURN SignedOff, gate_results

ERRORS:
  - GNL-E-023 when a gate or blocking task fails
  - GNL-E-014 when the signer lacks authority
  - GNL-E-016 when the signer prepared the final adjustment

EXAMPLE:
  Period 2026-04: ACP gate 0.00 difference, ACR gate 0.00, CSB gate 0.00, FAS gate 0.00, PYR gate 0.00,
  PDC gate 0.00, suspense cleared. All eight blocking tasks Completed → PendingSignOff.
  Controller signs off → period 2026-04 becomes Closed; a later journal dated 2026-04-30 is rejected
  with GNL-E-009.
```

## 6. End-to-End Processes

### 6.1 GNL-PROC-001 — Daily journal acceptance

**Trigger:** A posting source submits journals after a business event. **Actors:** Posting Source,
General Ledger Accountant. **Frequency:** Continuous.

1. The source builds the envelope per §7.6.1, including source event identifiers and control movement.
2. GNL validates the envelope, source registration, and batch size.
3. GNL validates and posts each journal, returning a result per journal.
4. GNL records rejected journals with their error; the source corrects and resubmits under a new source
   event or the same event with identical content.
5. GNL updates control-account balances and account balances; `evt.gnl.journal.posted` is published.
6. The accountant reviews the daily postings report and follows up on rejections older than one
   business day.

**Outputs:** Posted journals, rejection log, daily posting report. **Controls:** source registration,
control-movement validation, idempotent replay, rejection follow-up.

### 6.2 GNL-PROC-002 — Monthly period-end close

**Trigger:** The period's business activity is complete. **Actors:** Close Coordinator, General Ledger
Accountant, Financial Controller, subsidiary accountants.

1. The Close Coordinator starts the close run; the checklist is snapshotted.
2. Subledger tasks complete: ACP, ACR, CSB, FAS, PYR, and PDC certify their control totals for the period.
3. GNL reconciles each control account to the certified total (GNL-ALG-010); breaks are investigated and
   corrected.
4. Recurring journals are generated (GNL-ALG-003); accruals and deferrals are posted (GNL-ALG-006).
5. Allocations are calculated, reviewed, and posted (GNL-ALG-004, GNL-ALG-005).
6. Adjusting and reclassification journals are posted with reason codes.
7. Suspense, rounding, transit, intercompany suspense, and allocation clearing accounts are cleared or
   carry-forward is approved.
8. The trial balance is produced and proves; the income statement and balance sheet are reviewed against
   expectations.
9. The controller signs off; the period moves to `Closed`; `evt.gnl.period.status_changed` is published.
10. Evidence — checklist, gate results, reconciliation reports, trial balance, statements — is retained.

**Outputs:** Closed period, signed close evidence, statements. **Controls:** reconciliation gates,
sign-off authority, SoD between preparer and signer, suspense clearance.

### 6.3 GNL-PROC-003 — Year-end close

**Trigger:** The last period of the fiscal year is closed. **Actors:** Financial Controller, CFO,
General Ledger Accountant.

1. The controller starts the year-end run; GNL verifies every normal and adjustment period is `Closed`
   and every gate passed.
2. The final trial balance and statements are produced and reviewed; comparatives are confirmed.
3. Year-end accruals and deferrals are posted with their reversal dated the first day of the new fiscal
   year, so that the new year starts without stale accruals.
4. The closing entry transfers profit and loss to `CURRENT_YEAR_RESULT` (GNL-ALG-008).
5. The transfer entry moves `CURRENT_YEAR_RESULT` to `RETAINED_EARNINGS`.
6. The retained-earnings roll-forward is computed and reviewed (GNL-CALC-005).
7. Opening balances for the next fiscal year are generated, balanced, and locked.
8. The next fiscal year's periods are generated as `Future`; the first is opened at the year start.
9. The CFO signs off; `evt.gnl.year.closed` is published.

**Outputs:** Completed year-end run, closing and transfer journals, opening balances, closed fiscal year.
**Controls:** Prerequisite checks, CFO sign-off, balanced carry-forward, audit evidence.

### 6.4 GNL-PROC-004 — Manual journal lifecycle

**Trigger:** A direct ledger entry is required. **Actors:** General Ledger Accountant, approver.

1. The accountant captures the journal with accounts, purposes, dimensions, and evidence.
2. GNL validates balance, accounts, dimensions, and period at submission.
3. If the amount is at or above threshold, the approval matrix routes the journal to an authorized
   approver who is not the preparer.
4. The approver approves or rejects with a comment.
5. The accountant posts the approved journal; GNL revalidates at posting.
6. The journal becomes immutable; the audit trail records capture, approval, and posting.
7. A correction is made by reversal and re-entry, not by editing.

**Outputs:** Posted journal, approval evidence. **Controls:** Threshold approval, SoD, immutability.

### 6.5 GNL-PROC-005 — Allocation and accrual cycle

**Trigger:** Close checklist task for allocations and accruals. **Actors:** Cost Accountant, General
Ledger Accountant.

1. The cost accountant confirms driver values and statistical data for the period.
2. GNL calculates each allocation run; the accountant reviews shares, residual, and targets.
3. The controller reviews runs above the configured amount and approves.
4. GNL posts the allocation journals.
5. Accrual and deferral schedules generate their installments and reversals.
6. Posted runs and schedules are reported with their evidence.
7. A correction requires reversal of the run or termination of the schedule.

**Outputs:** Allocation and schedule journals, run evidence. **Controls:** Rule approval, residual
assignment, one run per rule and period, review threshold.

### 6.6 GNL-PROC-006 — Intercompany matching and elimination

**Trigger:** Period end, before the group reporting close. **Actors:** Subsidiary Accountants,
Financial Controller.

1. Each entity posts its intercompany due-to and due-from entries with the counterparty identifier and
   document reference.
2. GNL groups pairs by counterparty, document reference, and currency.
3. GNL matches amounts, records differences, and classifies pairs.
4. Disputed pairs are investigated; entities post corrections or agree the difference.
5. Matched pairs are eliminated through elimination journals, including unrealised margin.
6. Settlement, where cash moves, is recorded as a separate pair of journals.
7. The intercompany matching report is retained as close evidence.

**Outputs:** Matched pairs, elimination journals, break list. **Controls:** Matching tolerance,
controller override for disputed settlement, elimination only on matched pairs.

## 7. External Interfaces and Self-Containment

### 7.1 Ownership and Dependency Boundary

**Self-containment statement.** This specification is implementable without any other module
specification. Required peers: none. Optional peers: MultiCurrency (MCR) and the posting subledgers
Accounts Payable (ACP), Accounts Receivable (ACR), Cash and Bank (CSB), Fixed Assets (FAS), Payroll (PYR),
and Post-Dated Cheques (PDC); their contracts are defined in §7.2 and §7.6, and their degraded modes in
§7.7. GNL is fully operable with no peer: manual journals, a single currency, and manually maintained
control balances are supported by this document alone.

GNL owns the following business data and is the only writer of it:

| Owned data | Notes |
|---|---|
| Ledgers, ledger relationships, accounting basis | Status and derivation mode per book. |
| Chart of accounts, accounts, account purposes, purpose mappings | Including control-account designation. |
| Dimensions and dimension values | Including hierarchies and per-account requirements. |
| Fiscal calendars, accounting periods, period status | Including reopen evidence. |
| Journal entries, journal lines, approvals, reversals | All sources, including GNL's own. |
| Journal sources and their posting rules | The registry that makes acceptance deterministic. |
| Recurring journals, templates, allocation rules and runs, accrual schedules | Including generated journals. |
| Intercompany pairs, matching results, elimination journals | Within the ledgers GNL holds. |
| Budget versions, budget lines, commitments | Basic budgetary control. |
| Close runs, close tasks, year-end runs | Including sign-off evidence. |
| Opening balances and derived account balances | Opening balances are locked records; balances are derived. |
| Financial statement definitions | Rows, columns, sign conventions. |

GNL reads or snapshots, but never writes, the data in §2.2: legal entity attributes, currency minor
units, exchange rates, and business partner identity.

| Interface | Direction | Dependency | Purpose | Defined in |
|---|---|---|---|---|
| EXT-GNL-ACP-01 | Inbound | Optional | Accept supplier-invoice, payment, credit-note, and withholding journals | §7.2, §7.6 |
| EXT-GNL-ACR-01 | Inbound | Optional | Accept customer-invoice, receipt, and write-off journals | §7.2, §7.6 |
| EXT-GNL-CSB-01 | Inbound | Optional | Accept bank, cash, transfer, and reconciliation journals | §7.2, §7.6 |
| EXT-GNL-FAS-01 | Inbound | Optional | Accept capitalization, depreciation, disposal, and impairment journals | §7.2, §7.6 |
| EXT-GNL-PYR-01 | Inbound | Optional | Accept payroll commitment and payment journals | §7.2, §7.6 |
| EXT-GNL-PDC-01 | Inbound | Optional | Accept cheque clearing, dishonour, and discounting journals | §7.2, §7.6 |
| EXT-GNL-MCR-01 | Inbound | Optional | Accept revaluation and translation journals | §7.2, §7.6 |
| EXT-GNL-ACP-02 | Outbound | Optional | Period and account validation inquiry (same contract for ACR, CSB, FAS, PYR, PDC) | §7.3 |
| EXT-GNL-MCR-02 | Outbound | Optional | Ledger balance and journal inquiry for revaluation and translation | §7.3 |
| EXT-GNL-ACP-03 | Inbound | Optional | Subledger control certification for close (same contract for ACR, CSB, FAS, PYR, PDC) | §7.2 |

Two rules govern every interface: GNL never writes a peer's data, and no peer writes GNL's data except
through the interfaces below. A journal rejected by GNL has no effect on the peer's document; the peer
keeps its document unposted and retains the error for correction and retry.

### 7.2 Required Inbound Interfaces

**Required inbound interfaces: none.** GNL has no Required peer. The interfaces below are Optional but
are the only permitted way for a subledger to place an accounting fact in the ledger. When a peer is
absent, GNL remains fully usable (§7.7).

All inbound journal interfaces share one contract: the request is the envelope of §7.6.1, the success
result is a per-journal acceptance with `journal_id` and `journal_number`, failure semantics are the
error catalogue of §4.4, the idempotency key is `(ledger_id, source_event_id)`, and the standalone stub
accepts balanced journals into a local ledger, rejects duplicates and closed periods, and returns a
deterministic journal identifier. GNL stores the journal, its lines, the source references, and the
posting evidence; it assumes nothing about the peer's document beyond what the envelope declares. Each
block below states only what differs for that source.

#### EXT-GNL-ACP-01 — Accept supplier journals (v1.0.0)

- **Direction:** Inbound request (ACP → GNL); GNL owns the accepted contract.
- **Dependency:** Optional.
- **Owner:** GNL (accepts, validates, posts). Consumer: ACP.
- **Purpose:** Record the accounting consequence of a posted supplier invoice, credit note, payment,
  prepayment, withholding settlement, or write-off.
- **Trigger:** The ACP documents reach their posted state and ACP submits a journal envelope.
- **Request:** Journal envelope per §7.6.1 with `source_module = ACP` and one journal per source event.
- **Success result:** Per-journal `Accepted` with `journal_id`, `journal_number`, `posted_at`;
  `duplicate = false` on first acceptance.
- **Business errors:** GNL-E-001, GNL-E-002, GNL-E-003, GNL-E-004, GNL-E-005, GNL-E-006, GNL-E-008, GNL-E-009,
  GNL-E-012, GNL-E-027.
- **Idempotency:** `(ledger_id, source_event_id)` is the idempotency key; an identical replay returns
  the original journal with `duplicate = true`; a conflicting replay is rejected with GNL-E-004.
- **Timing:** ACP submits before it reports the document as posted. If GNL rejects, the ACP document
  remains unposted and the error is available to the ACP actor.
- **Data ownership:** GNL stores the journal, its lines, the source references, and the approval and
  posting evidence. GNL does not store ACP invoice content and does not assume ACP item-level detail.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-001 to CTS-GNL-008.

#### EXT-GNL-ACR-01 — Accept customer journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** ACR.
- **Purpose:** Record customer invoice, credit note, receipt, unapplied cash, write-off, and bad-debt
  journals.
- **Trigger:** ACR posts a customer document or applies a receipt.
- **Contract:** Journal envelope per §7.6.1 with `source_module = ACR`; control purposes `AR_TRADE`,
  `AR_UNAPPLIED_CASH`, `AR_ADVANCE`; see §7.6.5 for the source requirements.
- **Errors and idempotency:** As EXT-GNL-ACP-01, with ACR-specific control purposes.
- **Timing:** Before ACR reports the document as posted; a rejection leaves the ACR document unposted.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-009 to CTS-GNL-013.

#### EXT-GNL-CSB-01 — Accept bank and cash journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** CSB.
- **Purpose:** Record bank charges, interest, transfers, cash counts, and reconciliation adjustments.
- **Trigger:** CSB completes a bank or cash transaction or a reconciliation adjustment.
- **Contract:** Journal envelope per §7.6.1 with `source_module = CSB`; control purposes `BANK_MAIN`,
  `CASH_MAIN`, `PETTY_CASH`, `BANK_TRANSIT`.
- **Errors and idempotency:** As EXT-GNL-ACP-01.
- **Timing:** At the CSB transaction's posting; reconciliation adjustments are submitted when the
  reconciliation is signed off.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-014 to CTS-GNL-017.

#### EXT-GNL-FAS-01 — Accept fixed-asset journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** FAS.
- **Purpose:** Record capitalization, depreciation runs, transfers, impairment, revaluation, and
  disposal journals, one journal per run or asset event.
- **Trigger:** FAS completes a capitalization, depreciation run, transfer, impairment, revaluation, or
  disposal.
- **Contract:** Journal envelope per §7.6.1 with `source_module = FAS`; control purposes `ASSET_COST`,
  `ACCUMULATED_DEPRECIATION`, `CIP`; a depreciation run is one journal per ledger and period.
- **Errors and idempotency:** As EXT-GNL-ACP-01; the run identifier is the source event for a run.
- **Timing:** Before FAS reports the run as posted; a rejected run is corrected and resubmitted under a
  new source event.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-018 to CTS-GNL-021.

#### EXT-GNL-PYR-01 — Accept payroll journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** PYR.
- **Purpose:** Record payroll commitment (expense and liabilities), payroll payment, and payroll
  reversal journals.
- **Trigger:** A payroll run is committed, paid, or reversed.
- **Contract:** Journal envelope per §7.6.1 with `source_module = PYR`; control purposes
  `PAYROLL_PAYABLE`, `PAYROLL_TAX_PAYABLE`, `SOCIAL_INSURANCE_PAYABLE`, `PAYROLL_CLEARING`.
- **Errors and idempotency:** As EXT-GNL-ACP-01; the payroll run identifier is the source document.
- **Timing:** Commitment at approval; payment journal at payment execution.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-022 to CTS-GNL-025.

#### EXT-GNL-PDC-01 — Accept cheque journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** PDC.
- **Purpose:** Record cheque deposit, clearing, dishonour, endorsement, and discounting journals.
- **Trigger:** A cheque changes state in a way with an accounting consequence.
- **Contract:** Journal envelope per §7.6.1 with `source_module = PDC`; control purposes
  `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`, `PDC_DISHONOURED`,
  `PDC_DISCOUNTING_LIABILITY`, `PDC_CHEQUE_IN_HAND`, and `PDC_ENDORSEMENT_CLEARING`; income purpose
  `PDC_FEE_INCOME`; standalone-ledger purposes `PDC_LOCAL_RECEIVABLE` and `PDC_LOCAL_PAYABLE` are
  accepted only when the ledger is configured for PDC-led operation.
- **Errors and idempotency:** As EXT-GNL-ACP-01.
- **Timing:** At the cheque event; a bounce journal is submitted when the dishonour is confirmed.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-026 to CTS-GNL-029.

#### EXT-GNL-MCR-01 — Accept revaluation and translation journals (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** MCR.
- **Purpose:** Record unrealised revaluation and financial-statement translation postings produced by
  MultiCurrency, including their balancing entries.
- **Trigger:** An MCR revaluation or translation run completes.
- **Contract:** Journal envelope per §7.6.1 with `source_module = MCR` and `entry_type = ADJUSTMENT`;
  lines use `FX_GAIN_UNREALIZED`, `FX_LOSS_UNREALIZED`, `TRANSLATION_RESERVE`, and the revalued
  balance-sheet purposes. MCR declares no subledger control movement.
- **Errors and idempotency:** As EXT-GNL-ACP-01; the MCR run identifier is the source event.
- **Timing:** After the MCR run completes and before statements are issued.
- **Standalone stub:** Accept balanced journals into a local stub chart and ledger, store them, and return a deterministic journal identifier; reject duplicates, unbalanced journals, and closed periods.
- **Conformance scenarios:** §7.8, CTS-GNL-030 to CTS-GNL-033.

#### EXT-GNL-ACP-03 — Subledger control certification (v1.0.0)

- **Direction:** Inbound; **Dependency:** Optional; **Owner:** GNL; **Consumer:** ACP, ACR, CSB, FAS, PYR,
  PDC. The same contract is identified as `EXT-GNL-ACR-03`, `EXT-GNL-CSB-03`, `EXT-GNL-FAS-03`,
  `EXT-GNL-PYR-03`, and `EXT-GNL-PDC-03`.
- **Purpose:** Declare, for a ledger and period, the number of posted source events and the closing
  control-account balance per control purpose, so that GNL can reconcile the control account before
  close.
- **Trigger:** The subledger completes its own period-end procedure.
- **Request:**

```json
{
  "certification_id": "uuid",
  "source_module": "ACP",
  "ledger_id": "uuid",
  "fiscal_year": 2026,
  "period_number": 4,
  "period_end": "2026-04-30",
  "event_count": 42,
  "control_balances": [
    {"account_purpose": "AP_TRADE", "closing_balance": "86500.00", "currency": "USD"},
    {"account_purpose": "AP_WITHHOLDING_PAYABLE", "closing_balance": "3200.00", "currency": "USD"}
  ],
  "certified_by": "uuid",
  "certified_at": "2026-05-02T10:15:00+04:00",
  "replaces_certification_id": null
}
```

- **Response:** `{ "certification_id": "...", "status": "Recorded|Superseded", "recorded_at": "..." }`
- **Business errors:** GNL-E-002 (unknown purpose or ledger), GNL-E-009 (ledger suspended), GNL-E-006
  (control purpose not declared by the source).
- **Idempotency:** A repeated certification for the same source, ledger, and period replaces the prior
  one only when `replaces_certification_id` matches; otherwise it is recorded as a new version and the
  latest is used for the gate.
- **Timing:** Submitted before the close gate is evaluated; late certification re-opens the gate.
- **Data ownership:** GNL stores the certification as reconciliation evidence; it never writes the
  subledger's totals.
- **Standalone stub:** Record the certification against a locally maintained control balance; when no certification exists, the gate fails with GNL-E-024.
- **Conformance scenarios:** §7.8, CTS-GNL-034 to CTS-GNL-037.

**Interface identifier family.** The contracts above are repeated for each peer so that every peer has
its own versioned identifier, stub, and conformance evidence. The identifiers below denote the same
contract as the named block; only the peer and the source registration differ.

| Identifier | Peer | Contract defined by | Version |
|---|---|---|---|
| EXT-GNL-ACP-01 | ACP | The block above | 1.0.0 |
| EXT-GNL-ACR-01 | ACR | The block above EXT-GNL-ACR-01 | 1.0.0 |
| EXT-GNL-CSB-01 | CSB | The block above EXT-GNL-CSB-01 | 1.0.0 |
| EXT-GNL-FAS-01 | FAS | The block above EXT-GNL-FAS-01 | 1.0.0 |
| EXT-GNL-PYR-01 | PYR | The block above EXT-GNL-PYR-01 | 1.0.0 |
| EXT-GNL-PDC-01 | PDC | The block above EXT-GNL-PDC-01 | 1.0.0 |
| EXT-GNL-MCR-01 | MCR | The block above EXT-GNL-MCR-01 | 1.0.0 |
| EXT-GNL-ACR-02 | ACR | EXT-GNL-ACP-02 in §7.3 | 1.0.0 |
| EXT-GNL-CSB-02 | CSB | EXT-GNL-ACP-02 in §7.3 | 1.0.0 |
| EXT-GNL-FAS-02 | FAS | EXT-GNL-ACP-02 in §7.3 | 1.0.0 |
| EXT-GNL-PYR-02 | PYR | EXT-GNL-ACP-02 in §7.3 | 1.0.0 |
| EXT-GNL-PDC-02 | PDC | EXT-GNL-ACP-02 in §7.3 | 1.0.0 |
| EXT-GNL-ACP-03 | ACP | The certification block above | 1.0.0 |
| EXT-GNL-ACR-03 | ACR | The certification block above | 1.0.0 |
| EXT-GNL-CSB-03 | CSB | The certification block above | 1.0.0 |
| EXT-GNL-FAS-03 | FAS | The certification block above | 1.0.0 |
| EXT-GNL-PYR-03 | PYR | The certification block above | 1.0.0 |
| EXT-GNL-PDC-03 | PDC | The certification block above | 1.0.0 |

### 7.3 Provided Outbound Interfaces

#### EXT-GNL-ACP-02 — Period and account validation inquiry (v1.0.0)

- **Direction:** Outbound inquiry (posting peer → GNL). The same contract is provided as
  `EXT-GNL-ACR-02`, `EXT-GNL-CSB-02`, `EXT-GNL-FAS-02`, `EXT-GNL-PYR-02`, and `EXT-GNL-PDC-02`.
- **Dependency:** Optional; a peer may instead validate against the last period-status event it
  received and rely on GNL's rejection at posting.
- **Owner:** GNL. Consumer: any posting module.
- **Purpose:** Let a peer confirm, before it commits its own document, that a posting date falls in an
  accepting period and that an account or purpose is valid in a ledger.
- **Trigger:** The peer prepares a posting.
- **Request:** `{ledger_id, posting_date, entry_type, account_codes[], purpose_codes[]}`
- **Response:**

```json
{
  "ledger_id": "uuid",
  "posting_date": "2026-04-30",
  "period_id": "uuid",
  "period_status": "Open",
  "accepts_entry_type": true,
  "adjustment_authority_required": false,
  "accounts": [{"account_code": "610100", "valid": true, "reason": null}],
  "purposes": [{"purpose_code": "AP_EXPENSE", "valid": true, "account_code": "610100"}],
  "answered_at": "2026-04-30T09:00:00+04:00"
}
```

- **Business errors:** GNL-E-002 unknown ledger or account; GNL-E-009 when the date falls outside any
  period of the ledger.
- **Idempotency:** Read-only; repeating the request returns the same answer while the underlying
  configuration is unchanged. The response is advisory and never authorizes a posting.
- **Timing:** At the peer's preparation time; GNL revalidates at posting.
- **Standalone stub:** Return the period status and account validity held by the requesting module's
  local configuration; if the peer has none, the inquiry returns `period_status = "Unknown"` and the
  peer proceeds to submit, relying on acceptance or rejection.
- **Conformance scenarios:** §7.8, CTS-GNL-038 to CTS-GNL-041.

#### EXT-GNL-MCR-02 — Ledger balance and journal inquiry (v1.0.0)

- **Direction:** Outbound inquiry (MCR → GNL).
- **Dependency:** Optional.
- **Owner:** GNL. Consumer: MCR.
- **Purpose:** Provide the ledger balances and posted journals that MCR needs to compute revaluation and
  translation, and to trace its resulting journals back to their source.
- **Trigger:** An MCR revaluation or translation run starts, or MCR reconciles a completed run.
- **Request:** `{ledger_id, as_of_date, account_purposes[], include_journal_ids: bool}`
- **Response:** `{ledger_id, as_of_date, balances: [{account_code, purpose, debit, credit, currency}], journals: [{journal_id, source_module, posting_date, lines_summary}]}`
- **Business errors:** GNL-E-002 unknown ledger. A suspended ledger still answers read inquiries.
- **Idempotency:** Read-only and repeatable; balances are as of the requested date and do not change
  after the period is permanently closed.
- **Timing:** Before the MCR run computes, and again after MCR posts its result to confirm.
- **Data ownership:** MCR may store the returned balances as run evidence; it must not assume GNL will
  accept a journal without validation.
- **Standalone stub:** Return balances from the local ledger store; when the ledger does not exist, return GNL-E-002.
- **Conformance scenarios:** §7.8, CTS-GNL-042 to CTS-GNL-045.

### 7.4 Published Events

All events are business facts in the past tense. Consumers must tolerate unknown optional fields and
must be idempotent by `event_id`. Ordering is per key.

```json
{
  "event": "evt.gnl.journal.posted",
  "version": "1.0.0",
  "trigger": "A journal commits as Posted in a ledger",
  "key": "ledger_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "journal_id": "uuid",
    "journal_number": "string(32)",
    "ledger_id": "uuid",
    "fiscal_year": 2026,
    "period_id": "uuid",
    "posting_date": "2026-04-30",
    "entry_type": "STANDARD",
    "source_module": "ACP",
    "source_document_type": "SUPPLIER_INVOICE",
    "source_document_id": "uuid",
    "source_event_id": "uuid",
    "functional_currency": "USD",
    "total_debit": "1000.00",
    "total_credit": "1000.00",
    "lines_summary": [
      {"account_code": "610100", "account_purpose": "AP_EXPENSE", "debit": "1000.00", "credit": "0.00"}
    ],
    "posted_by": "uuid",
    "posted_at": "2026-04-30T18:02:11+04:00"
  }
}
```

```json
{
  "event": "evt.gnl.journal.reversed",
  "version": "1.0.0",
  "trigger": "A reversal journal commits against a posted journal",
  "key": "ledger_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "journal_id": "uuid",
    "reversal_journal_id": "uuid",
    "ledger_id": "uuid",
    "reversal_date": "2026-04-30",
    "reason_code": "string(24)",
    "reversed_by": "uuid",
    "reversed_at": "datetime"
  }
}
```

```json
{
  "event": "evt.gnl.period.status_changed",
  "version": "1.0.0",
  "trigger": "An accounting period changes status",
  "key": "ledger_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "ledger_id": "uuid",
    "period_id": "uuid",
    "fiscal_year": 2026,
    "period_number": 4,
    "from_status": "Open",
    "to_status": "Closed",
    "effective_at": "datetime",
    "reason_code": "string(24)",
    "changed_by": "uuid"
  }
}
```

```json
{
  "event": "evt.gnl.close.completed",
  "version": "1.0.0",
  "trigger": "A close run is signed off",
  "key": "ledger_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "close_run_id": "uuid",
    "ledger_id": "uuid",
    "period_id": "uuid",
    "run_type": "PERIOD_END",
    "signed_off_by": "uuid",
    "signed_off_at": "datetime",
    "gate_results_summary": [{"gate_type": "CONTROL_RECONCILIATION", "passed": true}]
  }
}
```

```json
{
  "event": "evt.gnl.year.closed",
  "version": "1.0.0",
  "trigger": "A year-end run completes with closing and transfer journals posted",
  "key": "ledger_id",
  "idempotency_key": "event_id",
  "payload": {
    "event_id": "uuid",
    "year_end_run_id": "uuid",
    "ledger_id": "uuid",
    "fiscal_year": 2026,
    "retained_earnings_journal_id": "uuid",
    "result_amount": "96000.00",
    "retained_earnings_closing": "265000.00",
    "functional_currency": "USD",
    "completed_by": "uuid",
    "completed_at": "datetime"
  }
}
```

| Event | Primary consumers | Duplicate behaviour | Out-of-order behaviour |
|---|---|---|---|
| `evt.gnl.journal.posted` | Reporting, MCR, FAS | Ignore by `event_id`; a journal identifier is processed once. | Consumers order by `posting_date` and `journal_number`; a late event updates balances for its period and does not rewrite a later period. |
| `evt.gnl.journal.reversed` | Reporting, MCR | Ignore by `event_id`. | A reversal received before its original is held and applied when the original arrives. |
| `evt.gnl.period.status_changed` | All posting modules | Ignore by `event_id`; the latest `effective_at` per period wins. | Apply only if the event is newer than the stored status; older events are ignored. |
| `evt.gnl.close.completed` | Reporting, subledgers | Ignore by `event_id`. | A close completion for an earlier period does not reopen a later period. |
| `evt.gnl.year.closed` | Reporting, MCR, FAS | Ignore by `event_id`. | A year-close event for an earlier year is applied before computing comparatives for later years. |

### 7.5 Consumed Events

| Event | Producer | Version | Use in GNL | Duplicate behaviour | Out-of-order behaviour | Unknown-event behaviour |
|---|---|---|---|---|---|---|
| `evt.mcr.rate.published` | MCR | 1.0.0 | Refresh the local rate cache used to validate foreign-currency journals. | Ignore by `event_id`; the rate key keeps the latest published value for the effective date. | An older rate for the same key and date does not overwrite a newer one. | Ignore and record an informational audit entry. |
| `evt.mcr.revaluation.completed` | MCR | 1.0.0 | Link revaluation journals to the MCR run and mark the FX reconciliation task ready. | Ignore by `event_id`. | A late run completion still links its journals; it does not change posted amounts. | Ignore and record. |
| `evt.mcr.translation.completed` | MCR | 1.0.0 | Mark translation evidence available for reporting and close. | Ignore by `event_id`. | Applied to the run's `as_of_date`; does not alter closed periods. | Ignore and record. |

Consumed events never create or modify a journal in GNL. A revaluation or translation becomes an
accounting fact only when MCR submits it through EXT-GNL-MCR-01. Ordering keys are
`from_currency + to_currency + rate_type` for rate events and `ledger_id` for revaluation and
translation events; an event for an earlier `as_of_date` never overwrites a later one.

### 7.6 General Ledger Posting Contract

This section is both (a) the complete acceptance contract for inbound journals from every posting
source, and (b) the posting-template contract for journals GNL originates. Money, rate, and period
conventions are *(shared definitions, locally restated)*.

#### 7.6.1 Envelope

One submission carries one or more journals. A submission is the unit of transport and of batch
behaviour; each journal inside it is the unit of validation and posting.

```json
{
  "envelope_version": "1.0.0",
  "submission_id": "uuid",
  "source_module": "ACP",
  "ledger_id": "uuid",
  "atomic_batch": false,
  "submitted_by": "uuid",
  "submitted_at": "2026-04-30T17:40:00+04:00",
  "journals": [
    {
      "source_event_id": "uuid",
      "source_document_type": "SUPPLIER_INVOICE",
      "source_document_id": "uuid",
      "source_document_number": "SI-2026-00421",
      "entry_type": "STANDARD",
      "posting_date": "2026-04-30",
      "document_date": "2026-04-28",
      "description": "Supplier invoice SI-2026-00421 — office supplies",
      "transaction_currency": "USD",
      "exchange_rate": null,
      "reversal_rule": "NONE",
      "reverses_journal_id": null,
      "reason_code": null,
      "lines": [
        {"line_no": 1, "account_code": "610100", "account_purpose": "AP_EXPENSE",
         "debit": "1000.00", "credit": "0.00", "currency": "USD",
         "transaction_amount": "1000.00", "exchange_rate": null,
         "dimensions": {"COST_CENTER": "CC-100"}, "partner_id": "uuid",
         "tax_code": "VAT20", "memo": "Office supplies", "is_statistical": false},
        {"line_no": 2, "account_code": "200000", "account_purpose": "AP_TRADE",
         "debit": "0.00", "credit": "1000.00", "currency": "USD",
         "transaction_amount": "1000.00", "exchange_rate": null,
         "dimensions": {"COST_CENTER": "CC-100"}, "partner_id": "uuid",
         "tax_code": null, "memo": null, "is_statistical": false}
      ],
      "control_movement": [
        {"account_purpose": "AP_TRADE", "net_amount": "1000.00", "currency": "USD"}
      ],
      "attachments": [{"attachment_id": "uuid", "file_name": "SI-2026-00421.pdf",
                       "hash": "sha256:...", "classification": "FINANCIAL"}]
    }
  ]
}
```

| Envelope field | Type | Required | Rule |
|---|---|---|---|
| `envelope_version` | `string(12)` | Yes | Semantic version; the major version must be supported (GNL-BR-044). |
| `submission_id` | `uuid` | Yes | Unique per submission; used for support and duplicate-submission diagnosis. |
| `source_module` | `enum(GNL\|ACP\|ACR\|CSB\|FAS\|PYR\|PDC\|MCR)` | Yes | Must match every journal's source and the registered source. |
| `ledger_id` | `uuid` | Yes | One ledger per submission; a journal never mixes ledgers (GNL-BR-038). |
| `atomic_batch` | `bool` | Yes | `true` = all-or-nothing; `false` = per-journal results (GNL-BR-048, GNL-BR-049). |
| `submitted_by` / `submitted_at` | `uuid` / `datetime` | Yes | Evidence of the submitting actor or service. |
| `journals` | `array(JournalSubmission)` | Yes | 1 to the source's `max_batch_size`. |

#### 7.6.2 Journal and line

| Journal field | Type | Required | Rule |
|---|---|---|---|
| `source_event_id` | `uuid` | Yes | Unique per ledger; the idempotency key (GNL-BR-051). |
| `source_document_type` | `string(32)` | Yes | Registered for the source (GNL-BR-045). |
| `source_document_id` / `source_document_number` | `uuid` / `string(40)` | Conditional | Required for every non-`MANUAL` entry (GNL-BR-031). |
| `entry_type` | `enum` | Yes | One of the entry types in §7.6.7. |
| `posting_date` | `date` | Yes | Selects the period; must fall inside a period of the ledger. |
| `document_date` | `date` | Yes | Business date of the source document; may precede the posting date. |
| `description` | `string(400)` | Yes | Business meaning of the entry. |
| `transaction_currency` | `string(3)` | Yes | Defaults to the ledger's functional currency. |
| `exchange_rate` | `object` | Conditional | Required when the transaction currency differs from the functional currency: `{rate, rate_type, effective_date, from_currency, to_currency, source}`. |
| `reversal_rule` | `enum(NONE\|SAME_PERIOD\|NEXT_PERIOD\|SPECIFIED_DATE)` | Yes | `NONE` for ordinary entries; set when the source requests automatic reversal. |
| `reverses_journal_id` | `uuid` | Conditional | Required when `entry_type = REVERSAL`. |
| `reason_code` | `string(24)` | Conditional | Required for `ADJUSTMENT`, `RECLASSIFICATION`, `YEAR_END`, and every reversal. |
| `lines` | `array(JournalLine)` | Yes | At least two; balanced in functional currency (GNL-BR-029, GNL-BR-038). |
| `control_movement` | `array(object)` | Conditional | Required when the source declares control purposes; each element is `{account_purpose, net_amount, currency}`. `net_amount` is stated in the account's natural sign: positive increases the payable, receivable, or clearing balance, negative reduces it. It must equal the natural-sign net of the journal's lines for that purpose (GNL-BR-047). |
| `attachments` | `array(object)` | Conditional | Required above the configured attachment threshold; metadata only. |

| Line field | Type | Required | Rule |
|---|---|---|---|
| `line_no` | `int` | Yes | Unique within the journal; ordering is preserved. |
| `account_code` | `string(20)` | Yes | Must exist in the ledger's chart, be postable, unblocked, and effective (GNL-BR-012). |
| `account_purpose` | `string(40)` | Yes | From the catalogue in §7.6.3 and mapped in the ledger (GNL-BR-015). |
| `debit` / `credit` | `money` | Yes | Functional currency; exactly one is greater than zero, except statistical lines. |
| `currency` | `string(3)` | Yes | Equals the ledger's functional currency. |
| `transaction_amount` | `money` | Conditional | Required when the transaction currency differs from the functional currency. |
| `exchange_rate` | `rate` | Conditional | Required with `transaction_amount`. |
| `dimensions` | `object` | Yes | Map of dimension code to value code; required dimensions must be present (GNL-BR-018). |
| `partner_id` | `uuid` | Conditional | Required for intercompany lines and for control purposes that are partner-specific. |
| `tax_code` | `string(32)` | No | Evidence attribute; GNL does not compute tax. |
| `memo` | `string(200)` | No | Business explanation. |
| `is_statistical` / `statistical_quantity` | `bool` / `decimal(18,4)` | No | Statistical lines carry zero debit and credit and never affect balances (GNL-INV-013). |

#### 7.6.3 Account-purpose catalogue

GNL owns this catalogue. Every posting source and every GNL template uses these purpose codes; account
codes are resolved per ledger through `AccountPurposeMapping`. `SINGLE` means exactly one active
account per ledger; `MULTIPLE` means a controlled set of accounts (for example one bank account per
bank). `Control` means the account's balance must reconcile to a subledger or register.

| Purpose | Account type | Natural side | Cardinality | Control | Typical source |
|---|---|---|---|---|---|
| `RETAINED_EARNINGS` | EQUITY | CREDIT | SINGLE | No | GNL |
| `CURRENT_YEAR_RESULT` | EQUITY | CREDIT | SINGLE | No | GNL |
| `PRIOR_PERIOD_ADJUSTMENT` | EQUITY | CREDIT | SINGLE | No | GNL |
| `SUSPENSE` | ASSET or LIABILITY | DEBIT | MULTIPLE | No | GNL |
| `ROUNDING` | ASSET or LIABILITY | DEBIT | SINGLE | No | All |
| `ALLOCATION_POOL` | EXPENSE or REVENUE | DEBIT | MULTIPLE | No | GNL |
| `ALLOCATION_CLEARING` | ASSET or LIABILITY | DEBIT | MULTIPLE | No | GNL |
| `ACCRUAL_LIABILITY` | LIABILITY | CREDIT | MULTIPLE | No | GNL |
| `PREPAID_EXPENSE` | ASSET | DEBIT | MULTIPLE | No | GNL |
| `DEFERRED_REVENUE` | LIABILITY | CREDIT | MULTIPLE | No | GNL |
| `INTERCOMPANY_RECEIVABLE` | ASSET | DEBIT | MULTIPLE | Yes | GNL |
| `INTERCOMPANY_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | Yes | GNL |
| `INTERCOMPANY_SUSPENSE` | ASSET or LIABILITY | DEBIT | MULTIPLE | No | GNL |
| `FX_GAIN_REALIZED` | REVENUE | CREDIT | MULTIPLE | No | Transaction owner |
| `FX_LOSS_REALIZED` | EXPENSE | DEBIT | MULTIPLE | No | Transaction owner |
| `FX_GAIN_UNREALIZED` | REVENUE | CREDIT | MULTIPLE | No | MCR |
| `FX_LOSS_UNREALIZED` | EXPENSE | DEBIT | MULTIPLE | No | MCR |
| `TRANSLATION_RESERVE` | EQUITY | CREDIT | MULTIPLE | No | MCR |
| `AP_TRADE` | LIABILITY | CREDIT | MULTIPLE | Yes | ACP |
| `AP_ADVANCE` | ASSET | DEBIT | MULTIPLE | Yes | ACP |
| `AP_GR_IR` | LIABILITY | CREDIT | MULTIPLE | Yes | ACP |
| `AP_WITHHOLDING_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | Yes | ACP |
| `AP_DISCOUNT_RECEIVED` | REVENUE | CREDIT | MULTIPLE | No | ACP |
| `AP_WRITE_OFF` | EXPENSE | DEBIT | MULTIPLE | No | ACP |
| `AP_RETURN` | ASSET | DEBIT | MULTIPLE | No | ACP |
| `AP_PREPAYMENT` | ASSET | DEBIT | MULTIPLE | No | ACP |
| `AP_EXPENSE` | EXPENSE | DEBIT | MULTIPLE | No | ACP |
| `AP_INVENTORY` | ASSET | DEBIT | MULTIPLE | No | ACP |
| `AP_INPUT_TAX` | ASSET | DEBIT | MULTIPLE | No | ACP |
| `AR_TRADE` | ASSET | DEBIT | MULTIPLE | Yes | ACR |
| `AR_UNAPPLIED_CASH` | LIABILITY | CREDIT | MULTIPLE | Yes | ACR |
| `AR_ADVANCE` | LIABILITY | CREDIT | MULTIPLE | No | ACR |
| `AR_WRITE_OFF` | EXPENSE | DEBIT | MULTIPLE | No | ACR |
| `AR_BAD_DEBT_EXPENSE` | EXPENSE | DEBIT | MULTIPLE | No | ACR |
| `AR_DISCOUNT_ALLOWED` | EXPENSE | DEBIT | MULTIPLE | No | ACR |
| `AR_INTEREST_INCOME` | REVENUE | CREDIT | MULTIPLE | No | ACR |
| `AR_DEPOSIT` | LIABILITY | CREDIT | MULTIPLE | No | ACR |
| `AR_REVENUE` | REVENUE | CREDIT | MULTIPLE | No | ACR |
| `AR_OUTPUT_TAX` | LIABILITY | CREDIT | MULTIPLE | No | ACR |
| `BANK_MAIN` | ASSET | DEBIT | MULTIPLE | Yes | CSB |
| `CASH_MAIN` | ASSET | DEBIT | MULTIPLE | Yes | CSB |
| `PETTY_CASH` | ASSET | DEBIT | MULTIPLE | Yes | CSB |
| `BANK_TRANSIT` | ASSET | DEBIT | MULTIPLE | Yes | CSB |
| `BANK_CHARGES` | EXPENSE | DEBIT | MULTIPLE | No | CSB |
| `BANK_INTEREST_INCOME` | REVENUE | CREDIT | MULTIPLE | No | CSB |
| `BANK_INTEREST_EXPENSE` | EXPENSE | DEBIT | MULTIPLE | No | CSB |
| `BANK_UNRECONCILED` | ASSET or LIABILITY | DEBIT | MULTIPLE | No | CSB |
| `ASSET_COST` | ASSET | DEBIT | MULTIPLE | Yes | FAS |
| `ACCUMULATED_DEPRECIATION` | ASSET (contra) | CREDIT | MULTIPLE | Yes | FAS |
| `DEPRECIATION_EXPENSE` | EXPENSE | DEBIT | MULTIPLE | No | FAS |
| `ASSET_DISPOSAL_GAIN` | REVENUE | CREDIT | MULTIPLE | No | FAS |
| `ASSET_DISPOSAL_LOSS` | EXPENSE | DEBIT | MULTIPLE | No | FAS |
| `IMPAIRMENT_LOSS` | EXPENSE | DEBIT | MULTIPLE | No | FAS |
| `ACCUMULATED_IMPAIRMENT` | ASSET (contra) | CREDIT | MULTIPLE | No | FAS |
| `REVALUATION_SURPLUS` | EQUITY | CREDIT | MULTIPLE | No | FAS |
| `CIP` | ASSET | DEBIT | MULTIPLE | Yes | FAS |
| `PAYROLL_EXPENSE` | EXPENSE | DEBIT | MULTIPLE | No | PYR |
| `PAYROLL_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | Yes | PYR |
| `PAYROLL_TAX_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | Yes | PYR |
| `SOCIAL_INSURANCE_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | Yes | PYR |
| `BENEFIT_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | No | PYR |
| `GARNISHMENT_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | No | PYR |
| `EMPLOYEE_LOAN_RECEIVABLE` | ASSET | DEBIT | MULTIPLE | No | PYR |
| `PAYROLL_CLEARING` | LIABILITY | CREDIT | MULTIPLE | Yes | PYR |
| `PDC_RECEIVED_CLEARING` | ASSET | DEBIT | MULTIPLE | Yes | PDC |
| `PDC_ISSUED_CLEARING` | LIABILITY | CREDIT | MULTIPLE | Yes | PDC |
| `PDC_DISHONOURED` | ASSET | DEBIT | MULTIPLE | No | PDC |
| `PDC_DISCOUNTING_LIABILITY` | LIABILITY | CREDIT | MULTIPLE | No | PDC |
| `PDC_CHEQUE_IN_HAND` | ASSET | DEBIT | MULTIPLE | Yes | PDC |
| `PDC_ENDORSEMENT_CLEARING` | ASSET | DEBIT | MULTIPLE | Yes | PDC |
| `PDC_FEE_INCOME` | INCOME | CREDIT | MULTIPLE | No | PDC |
| `PDC_LOCAL_RECEIVABLE` | ASSET | DEBIT | MULTIPLE | No | PDC |
| `PDC_LOCAL_PAYABLE` | LIABILITY | CREDIT | MULTIPLE | No | PDC |

The following purposes are GNL-only and are not accepted from a subledger: `RETAINED_EARNINGS`,
`CURRENT_YEAR_RESULT`, `PRIOR_PERIOD_ADJUSTMENT`, `ALLOCATION_POOL`, `ALLOCATION_CLEARING`,
`ACCRUAL_LIABILITY`, `PREPAID_EXPENSE`, `DEFERRED_REVENUE`, `INTERCOMPANY_*`. A subledger journal
carrying one of these is rejected with GNL-E-005 unless the source is explicitly registered for it.

#### 7.6.4 Acceptance sequence and rejection

GNL evaluates a journal in the following order and stops at the first failure. The order is normative:
it determines which error a source sees when several problems exist.

1. Envelope version supported (GNL-BR-044).
2. Batch size within the source maximum (GNL-BR-050).
3. Source and document type registered and active (GNL-BR-045).
4. Required journal fields present (GNL-BR-046).
5. Duplicate detection by `(ledger_id, source_event_id)` (GNL-BR-051 to GNL-BR-053).
6. Period resolution and status gate (GNL-BR-022, GNL-BR-023).
7. Each line's account: existence, postability, block, effective dates (GNL-BR-012).
8. Each line's purpose: mapping in the ledger (GNL-BR-015).
9. Control-account restriction for manual sources (GNL-BR-014).
10. Dimensions: presence, validity, balance constraint (GNL-BR-016 to GNL-BR-019).
11. Currency and rate: presence, positivity, rate age (GNL-BR-030).
12. Functional conversion and rounding residual (GNL-CALC-002).
13. Balance proof in functional currency (GNL-BR-029, GNL-BR-038).
14. Control movement equal to declared movement (GNL-BR-047).
15. Reversal reference validity when the entry is a reversal (GNL-BR-039 to GNL-BR-041).
16. Posting, numbering, balance update, event publication.

A rejection is atomic for the journal: no line, balance, or number is retained. A rejected journal
leaves the source document unposted. GNL returns the error identifier, the business message, the
offending field or account where applicable, and whether the source may retry.

#### 7.6.5 Per-source requirements

Each source is registered in `JournalSource` with the following minimum behaviour. A source may add
document types only through a new registration version.

| Source | `source_document_type` values | Required control purposes | Permitted entry types | Source-specific requirements |
|---|---|---|---|---|
| ACP | `SUPPLIER_INVOICE`, `SUPPLIER_CREDIT_NOTE`, `SUPPLIER_PAYMENT`, `SUPPLIER_PREPAYMENT`, `SUPPLIER_WRITE_OFF`, `WITHHOLDING_SETTLEMENT` | `AP_TRADE` for invoice, credit note, payment, and write-off; `AP_WITHHOLDING_PAYABLE` for withholding; `AP_ADVANCE` for prepayment | `STANDARD`, `REVERSAL` | One journal per supplier document. A payment journal credits `BANK_MAIN`, `CASH_MAIN`, or `PDC_ISSUED_CLEARING` and debits `AP_TRADE`. A withholding line is present only when a withholding code applies and must equal the declared withholding control movement. |
| ACR | `CUSTOMER_INVOICE`, `CUSTOMER_CREDIT_NOTE`, `RECEIPT`, `RECEIPT_APPLICATION`, `WRITE_OFF`, `BAD_DEBT_WRITE_OFF`, `REFUND` | `AR_TRADE` for invoice, credit note, receipt, and write-off; `AR_UNAPPLIED_CASH` for unapplied receipts; `AR_ADVANCE` for customer advances | `STANDARD`, `REVERSAL` | One journal per customer document. An unapplied receipt credits `AR_UNAPPLIED_CASH`; application moves it to `AR_TRADE`. A write-off debits `AR_WRITE_OFF` or `AR_BAD_DEBT_EXPENSE`. |
| CSB | `BANK_TRANSACTION`, `CASH_TRANSACTION`, `BANK_TRANSFER`, `BANK_CHARGE`, `INTEREST`, `RECONCILIATION_ADJUSTMENT`, `CASH_COUNT` | `BANK_MAIN`, `CASH_MAIN`, `PETTY_CASH`, or `BANK_TRANSIT` for the account moved | `STANDARD`, `ADJUSTMENT`, `REVERSAL` | A reconciliation adjustment requires a reason code and approval. A transfer debits and credits two bank or cash accounts within the same ledger. A cash count posts the variance with the count reference. |
| FAS | `CAPITALIZATION`, `DEPRECIATION_RUN`, `ASSET_TRANSFER`, `IMPAIRMENT`, `REVALUATION`, `DISPOSAL` | `ASSET_COST`, `ACCUMULATED_DEPRECIATION`, or `CIP` for the asset movement | `STANDARD`, `ADJUSTMENT`, `REVERSAL` | A depreciation run is one journal per ledger and period whose total equals the run's posted depreciation. An asset transfer changes only dimensions, never the account total. |
| PYR | `PAYROLL_COMMITMENT`, `PAYROLL_PAYMENT`, `PAYROLL_REVERSAL` | `PAYROLL_PAYABLE`, `PAYROLL_TAX_PAYABLE`, `SOCIAL_INSURANCE_PAYABLE`, `PAYROLL_CLEARING` | `STANDARD`, `REVERSAL` | One commitment journal per payroll run; the payment journal clears `PAYROLL_PAYABLE` against `BANK_MAIN` or `PAYROLL_CLEARING`. The commitment must cite the payroll run identifier. |
| PDC | `CHEQUE_REGISTRATION`, `CHEQUE_DEPOSIT`, `CHEQUE_CLEARING`, `CHEQUE_BOUNCE`, `CHEQUE_ENDORSEMENT`, `CHEQUE_REPLACEMENT`, `CHEQUE_CANCELLATION`, `CHEQUE_RETURN`, `CHEQUE_DISCOUNT`, `CHEQUE_FEE`, `CHEQUE_FX` | `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`, `PDC_CHEQUE_IN_HAND`, `PDC_ENDORSEMENT_CLEARING`, `PDC_DISHONOURED`, or `PDC_DISCOUNTING_LIABILITY` | `STANDARD`, `REVERSAL` | Every journal cites the cheque identifier. A bounce journal reverses the clearing and records the dishonour and any bank charge separately. |
| MCR | `REVALUATION_RUN`, `TRANSLATION_RUN` | None | `ADJUSTMENT`, `REVERSAL` | Must cite the MCR run identifier. Lines use `FX_GAIN_UNREALIZED`, `FX_LOSS_UNREALIZED`, `TRANSLATION_RESERVE`, and the revalued balance-sheet purpose. GNL does not compute revaluation or translation. |

#### 7.6.6 GNL posting templates

These are the templates GNL applies to its own postings. Amounts are in the ledger's functional
currency; each template produces a balanced journal.

| Template | Business event | Debit | Credit | Amount basis | Dimensions | Timing | Entry type |
|---|---|---|---|---|---|---|---|
| T-01 | Manual journal | As captured | As captured | Captured amounts | As captured | Posting date | `STANDARD` or as captured |
| T-02 | Reversal | Mirrored credit lines | Mirrored debit lines | Original amounts | Original dimensions | Per reversal rule | `REVERSAL` |
| T-03 | Recurring occurrence | Template debit lines | Template credit lines | Fixed or variable per occurrence | Template defaults | Occurrence date | `RECURRING` |
| T-04 | Allocation run | Target account (purpose `ALLOCATION_POOL`) per target | Pool account (purpose `ALLOCATION_POOL`) | Computed share | Target dimensions; pool dimension on the credit | Period end | `ALLOCATION` |
| T-05 | Accrual recognition | Expense or revenue target | `ACCRUAL_LIABILITY` | Installment amount | Schedule default dimensions | Period end | `ACCRUAL` |
| T-06 | Accrual reversal | `ACCRUAL_LIABILITY` | Expense or revenue target | Installment amount | Reversed dimensions | First day of next period | `REVERSAL` |
| T-07 | Prepaid expense payment | `PREPAID_EXPENSE` | `BANK_MAIN`, `CASH_MAIN`, or `AP_TRADE` | Payment or invoice amount | Cost centre or project | Payment date | `STANDARD` |
| T-08 | Prepaid expense release | Expense target | `PREPAID_EXPENSE` | Installment amount | Schedule dimensions | Period end | `DEFERRAL` |
| T-09 | Deferred revenue receipt | `BANK_MAIN` or `AR_TRADE` | `DEFERRED_REVENUE` | Receipt amount | Sales dimensions | Receipt date | `STANDARD` |
| T-10 | Deferred revenue release | `DEFERRED_REVENUE` | Revenue target | Installment amount | Schedule dimensions | Period end | `DEFERRAL` |
| T-11 | Reclassification | Correct target account | Wrong source account | Amount to move | Target dimensions | Open period | `RECLASSIFICATION` |
| T-12 | Prior-period adjustment | `PRIOR_PERIOD_ADJUSTMENT` | Balance-sheet account | Correction amount | Original dimensions | Open period or adjustment period | `ADJUSTMENT` |
| T-13 | Intercompany charge — creditor | `INTERCOMPANY_RECEIVABLE` | Intercompany revenue or `AR_REVENUE` | Charge including markup | Counterparty partner, entity dimensions | Transaction date | `INTERCOMPANY` |
| T-14 | Intercompany charge — debtor | Expense or asset account | `INTERCOMPANY_PAYABLE` | Charge including markup | Counterparty partner, entity dimensions | Transaction date | `INTERCOMPANY` |
| T-15 | Intercompany settlement | Creditor: `BANK_MAIN`; debtor: `INTERCOMPANY_PAYABLE` | Creditor: `INTERCOMPANY_RECEIVABLE`; debtor: `BANK_MAIN` | Settled amount | Counterparty partner | Settlement date | `INTERCOMPANY` |
| T-16 | Intercompany elimination | `INTERCOMPANY_PAYABLE`; intercompany revenue; cost of sales for margin | `INTERCOMPANY_RECEIVABLE`; intercompany expense; inventory for margin | Matched amount and margin | Group elimination dimensions | Group period end | `ELIMINATION` |
| T-17 | Year-end closing | Revenue accounts (debit balances) | Expense accounts (credit balances) and `CURRENT_YEAR_RESULT` for a profit, or debit `CURRENT_YEAR_RESULT` for a loss | Account balances | None; account totals only | Fiscal year end | `YEAR_END` |
| T-18 | Year-end transfer | `CURRENT_YEAR_RESULT` | `RETAINED_EARNINGS` | Current-year result | None | Fiscal year end | `YEAR_END` |
| T-19 | Opening balance carry-forward | No journal | No journal | Closing balance-sheet balances | Original dimensions | First day of new year | `OPENING` records only |
| T-20 | Budget commitment | No journal | No journal | Commitment amount | Budget dimensions | Commitment date | Commitment record only |

A business event with no accounting consequence has no template. Specifically: budget commitments and
statistical quantities produce no journal; opening balance carry-forward produces `OpeningBalance`
records and no journal; a close run, a sign-off, and a period status change produce no journal.

#### 7.6.7 Period gate, reversal, and adjustment rules

| Entry type | `Open` | `SoftClosed` with adjustment authority | `Closed` | `PermanentlyClosed` | `ADJUSTMENT` period with year-end authority |
|---|---|---|---|---|---|
| `STANDARD` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `RECURRING` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `ACCRUAL` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `DEFERRAL` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `ALLOCATION` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `INTERCOMPANY` | Accepted | Accepted with reason | Rejected | Rejected | Rejected |
| `RECLASSIFICATION` | Accepted | Accepted with reason | Rejected | Rejected | Accepted |
| `ADJUSTMENT` | Accepted | Accepted with reason | Rejected | Rejected | Accepted |
| `ELIMINATION` | Accepted | Accepted with reason | Rejected | Rejected | Accepted |
| `YEAR_END` | Accepted | Rejected | Rejected | Rejected | Accepted |
| `REVERSAL` | Accepted | Accepted with reason | Rejected | Rejected | Accepted when the original was an adjustment |
| `OPENING` | Not a journal; opening balances are records (T-19) | Not applicable | Not applicable | Not applicable | Not applicable |

Reversal date selection: `SAME_PERIOD` reverses on the original posting date if that period accepts
posting; otherwise the next open date. `NEXT_PERIOD` uses the first day of the next period that accepts
posting. `SPECIFIED_DATE` uses the supplied date and is rejected if that period does not accept the
reversal. The reversal rule is chosen by the source or by configuration, recorded on the journal, and
never changed after posting.

#### 7.6.8 Rounding and residual rules

1. Each line's functional amount is rounded once, at posting, to `MINOR_UNITS(functional_currency)`
   with half-up rounding unless a statutory mode is configured.
2. The journal must balance exactly in functional currency. A residual arising from conversion is
   posted to the account mapped to `ROUNDING`, on the side that balances the journal.
3. GNL never inserts an unnamed rounding line. If `ROUNDING` is not mapped and a residual exists, the
   journal is rejected with GNL-E-005.
4. A document-level residual (document total converted minus the sum of converted lines) is assigned to
   the largest debit line only when the ledger's rounding residual policy is `LARGEST_LINE`; otherwise
   it goes to `ROUNDING`.
5. Allocation and schedule residuals follow GNL-CALC-003 and GNL-CALC-004 and are never left implicit.
6. Tax amounts are accepted as given by the source and are not recomputed by GNL.

#### 7.6.9 Idempotency, replay, partial batches, and response

`(ledger_id, source_event_id)` is the idempotency key. A replay with an identical payload returns the
original result; a replay with a different payload is rejected. GNL computes the payload hash over the
normalized journal (lines, amounts, dates, dimensions, control movement) and stores it with the journal.

The response returns one result per submitted journal, in submission order:

```json
{
  "submission_id": "uuid",
  "ledger_id": "uuid",
  "envelope_version": "1.0.0",
  "results": [
    {
      "source_event_id": "uuid",
      "status": "Accepted",
      "journal_id": "uuid",
      "journal_number": "JE-2026-004182",
      "duplicate": false,
      "posted_at": "2026-04-30T17:41:03+04:00"
    },
    {
      "source_event_id": "uuid",
      "status": "Rejected",
      "journal_id": null,
      "journal_number": null,
      "duplicate": false,
      "error_code": "GNL-E-009",
      "error_class": "PERIOD",
      "message": "Period 2026-03 is Closed and cannot accept this posting.",
      "field": "posting_date",
      "retryable": false
    }
  ],
  "accepted_count": 1,
  "rejected_count": 1,
  "posted_count": 1
}
```

- **Non-atomic batch:** every valid journal posts; invalid journals are rejected individually; the
  response reports both counts. The batch itself is never partially rolled back.
- **Atomic batch:** the first rejection causes the whole batch to be discarded; `posted_count = 0` and
  the response carries the first error.
- **Retry:** `retryable = true` only for transient conditions (a suspension lifted, a rate published, a
  period reopened). Validation, duplicate, and policy errors are not retryable without a correction.
- **Duplicate submission:** an identical `submission_id` received twice is processed once; the second
  response reflects the stored results.

#### 7.6.10 Control-account validation

1. Every control purpose in a journal must be declared in `control_movement` with a net amount in the
   functional currency, stated in the account's natural sign (positive increases the control balance).
   The natural-sign net of the journal's lines for that purpose must equal the declared amount to the
   minor unit; otherwise GNL-E-006.
2. The account mapped to a control purpose must be flagged `is_control` in the ledger. A line using a
   control purpose on a non-control account is rejected with GNL-E-002.
3. A manual journal (source `GNL`) may post to a control account only with the control-posting authority
   and a reason code; otherwise GNL-E-007.
4. The control account's posted balance is compared, at period close, with the subledger's certified
   total for the same purpose, ledger, and period within the configured tolerance (GNL-ALG-010).
5. A break is quantified as `certified total − GNL closing control balance` and is reported per purpose
   with the affected source events; it blocks close under `BLOCK` enforcement (GNL-E-024).
6. Corrections to a control break follow the owning subledger's procedure; GNL records the resulting
   journal under the same contract and does not adjust the control account directly.

### 7.7 Standalone and Degraded Modes

GNL has no Required peer and is fully operational alone. In standalone mode the ledger supports manual
journals, a single functional currency, a complete chart of accounts with purposes and dimensions,
fiscal calendars and period control, recurring journals, allocations, accruals, intercompany entries
between ledgers held in the same GNL instance, close with manual attestation, year-end close, all
statements, and basic budgetary control. Control accounts are then maintained by manual journals posted
with the control-posting authority, and reconciliation is a documented manual procedure evidenced in
the close checklist.

| Peer absent | Capability lost | What still works | How the actor is informed | Retained for later | Production allowed |
|---|---|---|---|---|---|
| MCR | Automatic rates, revaluation, translation. Foreign-currency journals require a manually entered rate within the rate-age window. | Single-currency ledgers entirely; foreign journals with manual rate and source evidence; all statements in functional currency. | The rate field reports "manual rate — MultiCurrency unavailable" and the rate source is stored as `MANUAL`. Revaluation tasks show "not available without MultiCurrency". | Journal, manual rate, rate source, and date are stored so the revaluation can be computed later. | Yes, with single-currency or manual-rate policy; no unrealized revaluation is produced. |
| ACP | Supplier invoices, payments, and withholding journals. | Manual journals can record supplier liabilities and payments; `AP_TRADE` is maintained manually with control-posting authority. | The ACP reconciliation gate shows "no ACP certification received" and falls back to manual attestation. | Manual journals and attestation evidence; a later ACP integration can post correcting journals. | Yes, with manual control balances; ACP control reconciliation becomes a documented manual procedure. |
| ACR | Customer invoices, receipts, and write-off journals. | Manual journals record receivables, receipts, and write-offs; `AR_TRADE` and `AR_UNAPPLIED_CASH` maintained manually. | As ACP: gate falls back to manual attestation. | Manual journals and attestation evidence. | Yes. |
| CSB | Bank and cash transaction journals and bank-account control. | Manual journals record bank charges, interest, transfers, and cash counts; bank accounts mapped to `BANK_MAIN` as control accounts. | Bank reconciliation gate shows "no CSB certification". | Manual journals and statements. | Yes, with manual bank reconciliation outside GNL. |
| FAS | Capitalization, depreciation, disposal, and impairment journals. | Manual journals record asset movements; `ASSET_COST` and `ACCUMULATED_DEPRECIATION` maintained manually. | Asset reconciliation gate shows "no FAS certification". | Manual journals; depreciation schedules can be attached as evidence. | Yes, with a manual fixed-asset register. |
| PYR | Payroll commitment and payment journals. | Manual journals record payroll expense and liabilities; `PAYROLL_*` purposes mapped and posted manually. | Payroll gate shows "no PYR certification". | Manual journals and payroll reports as attachments. | Yes, with payroll calculated outside GNL. |
| PDC | Cheque clearing and dishonour journals. | Manual journals record cheque clearing and dishonour; `PDC_*` clearing accounts maintained manually. | Cheque reconciliation gate shows "no PDC certification". | Manual journals and cheque references. | Yes, with a manual cheque register. |

When a peer later becomes available, GNL accepts its journals through the normal contract without
reprocessing history: the peer submits a first source event or a reconciliation correction, and the
control account is reconciled from that point forward. Previously posted manual journals remain valid
and are not rewritten.

### 7.8 Contract Test Scenarios

Each scenario is executable against the interface stubs defined in §7.2 and §7.3, with no peer module
present. `Accepted` means the journal is posted once and balances.

**EXT-GNL-ACP-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-001 | Balanced supplier-invoice journal, open period, valid accounts and `AP_TRADE` movement 1,000.00 | Accepted; `journal_id` returned; ACP control balance +1,000.00. |
| CTS-GNL-002 | Same envelope replayed byte-for-byte | `duplicate = true`, same `journal_id`, no second posting. |
| CTS-GNL-003 | Same `source_event_id` with amount changed to 1,100.00 | Rejected with GNL-E-004; original unchanged. |
| CTS-GNL-004 | Journal dated in a `Closed` period | Rejected with GNL-E-009; no journal, no number retained. |
| CTS-GNL-005 | Journal debits 1,000.00, credits 999.99 | Rejected with GNL-E-001; difference 0.01 stated. |
| CTS-GNL-006 | Declared `AP_TRADE` movement 1,000.00 but control line 900.00 | Rejected with GNL-E-006. |
| CTS-GNL-007 | Payment journal crediting a blocked bank account | Rejected with GNL-E-003. |
| CTS-GNL-008 | Non-atomic batch of three, second journal invalid | Two posted, one rejected; `accepted_count = 2`, `rejected_count = 1`. |

**EXT-GNL-ACR-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-009 | Customer invoice with `AR_TRADE` 2,400.00 in an open period | Accepted; ACR control +2,400.00. |
| CTS-GNL-010 | Unapplied receipt crediting `AR_UNAPPLIED_CASH` 500.00 | Accepted; unapplied cash control +500.00. |
| CTS-GNL-011 | Invoice journal that omits the declared `AR_TRADE` control movement | Rejected with GNL-E-006. |
| CTS-GNL-012 | Journal using `AR_REVENUE` on an unmapped purpose in the ledger | Rejected with GNL-E-005. |
| CTS-GNL-013 | Receipt application dated in a `SoftClosed` period by an actor without adjustment authority | Rejected with GNL-E-009. |

**EXT-GNL-CSB-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-014 | Bank charge 45.00 debiting `BANK_CHARGES` and crediting `BANK_MAIN` | Accepted; bank control −45.00. |
| CTS-GNL-015 | Transfer between two bank accounts of 10,000.00 | Accepted; both bank accounts updated, total unchanged. |
| CTS-GNL-016 | Reconciliation adjustment without a reason code | Rejected with GNL-E-001. |
| CTS-GNL-017 | Cash count variance journal referencing the count | Accepted; variance posted to the configured purpose. |

**EXT-GNL-FAS-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-018 | Depreciation run journal of 9,000.00 for 2026-03 | Accepted; `DEPRECIATION_EXPENSE` +9,000.00, `ACCUMULATED_DEPRECIATION` +9,000.00. |
| CTS-GNL-019 | Same run submitted twice under the same run identifier | Second is a duplicate; no double depreciation. |
| CTS-GNL-020 | Capitalization journal with a cost centre dimension that is inactive | Rejected with GNL-E-008. |
| CTS-GNL-021 | Disposal journal that leaves `ASSET_COST` with a remaining balance | Accepted but reported on the asset reconciliation gate as a break. |

**EXT-GNL-PYR-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-022 | Payroll commitment of gross 72,000.00 with net 54,000.00 and liabilities 18,000.00 | Accepted; `PAYROLL_EXPENSE` +72,000.00, liabilities +18,000.00, `PAYROLL_PAYABLE` +54,000.00. |
| CTS-GNL-023 | Payment journal clearing `PAYROLL_PAYABLE` against `BANK_MAIN` | Accepted; payable reduced to zero. |
| CTS-GNL-024 | Payroll journal that posts to `PAYROLL_EXPENSE` without the required cost centre | Rejected with GNL-E-008. |
| CTS-GNL-025 | Reversal of a payroll commitment in a closed period | Rejected with GNL-E-009; reversal must post in an open period. |

**EXT-GNL-PDC-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-026 | Cheque deposit moving 5,000.00 from `PDC_RECEIVED_CLEARING` to `BANK_MAIN` | Accepted; clearing −5,000.00, bank +5,000.00. |
| CTS-GNL-027 | Bounce journal with bank charge 25.00 | Accepted; clearing reversed and charge posted separately. |
| CTS-GNL-028 | Cheque journal without a cheque reference | Rejected with GNL-E-001. |
| CTS-GNL-029 | Discounting journal recording `PDC_DISCOUNTING_LIABILITY` | Accepted; liability and net proceeds balanced. |

**EXT-GNL-MCR-01**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-030 | Revaluation journal of 200.00 gain in an open period | Accepted; `FX_GAIN_UNREALIZED` +200.00. |
| CTS-GNL-031 | Same MCR run resubmitted | Duplicate; no double revaluation. |
| CTS-GNL-032 | Revaluation journal with a `STANDARD` entry type | Rejected with GNL-E-002. |
| CTS-GNL-033 | Translation journal posting to `TRANSLATION_RESERVE` | Accepted; reserve movement recorded. |

**EXT-GNL-ACP-03 (and ACR/CSB/FAS/PYR/PDC variants)**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-034 | Certification of 42 events and 86,500.00 for `AP_TRADE` matching posted journals | Recorded; gate passes with difference 0.00. |
| CTS-GNL-035 | Certification where GNL holds 41 journals | Recorded; gate fails with a missing-event break. |
| CTS-GNL-036 | Repeat certification with `replaces_certification_id` | Supersedes the prior certification; gate uses the latest. |
| CTS-GNL-037 | Certification for an unregistered control purpose | Rejected with GNL-E-006. |

**EXT-GNL-ACP-02 (and ACR/CSB/FAS/PYR/PDC variants)**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-038 | Inquiry for 2026-04-30 in an open period | `period_status = "Open"`, `accepts_entry_type = true`. |
| CTS-GNL-039 | Inquiry for a date in a permanently closed period | `period_status = "PermanentlyClosed"`, `accepts_entry_type = false`. |
| CTS-GNL-040 | Inquiry for an account not in the ledger's chart | `valid = false` with reason `UNKNOWN_ACCOUNT`. |
| CTS-GNL-041 | Inquiry for an unmapped purpose | `valid = false` with reason `UNMAPPED_PURPOSE`. |

**EXT-GNL-MCR-02**

| ID | Scenario | Expected result |
|---|---|---|
| CTS-GNL-042 | Balance inquiry at a period end | Balances equal the trial balance closing balances. |
| CTS-GNL-043 | Inquiry for a date after the last posted journal | Returns the latest balances with `as_of_date` unchanged. |
| CTS-GNL-044 | Inquiry including journals | Returns journal identifiers and line summaries that reconcile to the balances. |
| CTS-GNL-045 | Inquiry for an unknown ledger | Rejected with GNL-E-002. |

## 8. Reports and Inquiries

Every report states the business question, grain, parameters, columns, totals, drill-down target, and
reconciliation purpose. Layout is not specified.

| ID | Report | Business question | Grain | Parameters | Columns | Totals and drill-down |
|---|---|---|---|---|---|---|
| GNL-RPT-001 | Trial balance | Do the books balance for the period, and what is each account's movement? | One row per postable account | Ledger, fiscal year, period, account range, include zero balances, include statistical | Account code, name, type, opening debit, opening credit, period debit, period credit, closing debit, closing credit, currency | Total debit and credit for each column with a balanced/unbalanced indicator. Drill-down to GNL-RPT-002. |
| GNL-RPT-002 | General ledger detail | What journals make up this account balance? | One row per posted journal line | Ledger, account range, period range, dimensions, source, partner, include statistical | Posting date, journal number, source module, document reference, description, line memo, debit, credit, running balance, dimensions, partner, currency | Debit and credit totals and closing balance per account. Drill-down to the journal and its source reference. |
| GNL-RPT-003 | Account balance inquiry | What is the current balance and recent movement of one account? | One row per account and period | Ledger, account, period range, dimensions | Period, opening balance, period debit, period credit, closing balance, journal count, last journal | Closing balance per period. Drill-down to GNL-RPT-002. |
| GNL-RPT-004 | Balance sheet | What does the entity own, owe, and hold in equity at a date? | One row per statement row | Ledger, as-of date, comparative period, statement definition | Row label, current amount, comparative amount, variance, variance percent; assets, liabilities, equity subtotals | Total assets, total liabilities, total equity; must satisfy assets = liabilities + equity. Drill-down to account balances. |
| GNL-RPT-005 | Income statement | What did the entity earn in the period? | One row per statement row | Ledger, period or year to date, comparative, budget version | Row label, current period, year to date, comparative, budget, variance, variance percent | Revenue, expense, gross profit, operating result, net result. Must equal the `CURRENT_YEAR_RESULT` movement. |
| GNL-RPT-006 | Statement of changes in equity | How did each equity component move during the period? | One row per equity account or equity category | Ledger, fiscal year, comparative | Opening balance, current-year result, prior-period adjustments, transfers, dividends, other movements, closing balance, per category | Total equity opening and closing; closing must equal the balance sheet equity. |
| GNL-RPT-007 | Statement of cash flows (indirect) | How did cash move, and what reconciles profit to operating cash? | One row per cash-flow line | Ledger, period range, comparative, cash-flow definition | Line label, current period, comparative; operating, investing, financing subtotals; net change; opening cash, closing cash | Net change must equal closing cash minus opening cash and reconcile to `BANK_MAIN` and `CASH_MAIN` balances. |
| GNL-RPT-008 | Journal register | Which journals were posted, by whom, and with what approval? | One row per journal | Ledger, period, source, entry type, status, amount range, actor | Journal number, posting date, document date, entry type, source, document reference, description, debit total, currency, status, prepared by, approved by, posted by, reversal reference | Journal count and debit total by source and entry type. Drill-down to the journal lines and audit trail. |
| GNL-RPT-009 | Journal audit trail | Who did what to this journal or period, and when? | One row per audit event | Object type, object identifier, date range, actor, action | Timestamp, actor, role, action, object, before summary, after summary, reason code, source | Count by action. Drill-down to the affected journal or period. |
| GNL-RPT-010 | Dimension report | How did each cost centre, profit centre, or project perform? | One row per dimension value and account | Ledger, dimension, dimension values, period range, account range | Dimension value, account, opening, debit, credit, closing, budget, variance, utilization | Totals per dimension and account; unallocated amounts shown separately. |
| GNL-RPT-011 | Budget versus actual and commitments | Is spending within budget, and what is still available? | One row per budget line (account, period, dimension) | Ledger, fiscal year, budget version, period range, account range | Account, dimension, period, budget, actual, open commitments, releases, available, utilization percent, tolerance, override count | Budget, actual, commitments, available totals. Drill-down to actual journals and commitment records. |
| GNL-RPT-012 | Subledger reconciliation | Does each control account agree with its subledger? | One row per source and control purpose | Ledger, period, source, purpose, tolerance | Source, purpose, GNL opening, GNL movement, GNL closing, certified total, difference, event count declared, event count posted, rejected count, status | Difference totals; status `Reconciled` or `Break`. Drill-down to the break list and source events. |
| GNL-RPT-013 | Intercompany matching | Do intercompany balances agree, and what is eliminated? | One row per intercompany pair | Ledger or entity pair, period, counterparty, status | Counterparty, document reference, currency, due-from, due-to, matching amount, difference, status, markup, elimination journal, settlement journal | Totals by counterparty; unmatched and disputed totals. Drill-down to the pair's journals. |
| GNL-RPT-014 | Recurring journal schedule and exceptions | What will be generated next, and what was missed? | One row per recurring journal or occurrence | Ledger, frequency, status, date range | Code, name, frequency, next run date, last run date, occurrences generated, missed occurrences, last journal, status | Count of due, generated, and missed occurrences. Drill-down to generated journals. |
| GNL-RPT-015 | Allocation run report | How was the pool distributed, and where did the residual go? | One row per target within a run | Ledger, rule, period, run | Rule, method, pool amount, target, driver value, share percent, computed amount, rounded amount, residual applied, journal number, status, iteration count | Pool total, allocated total, residual. Drill-down to the allocation journal. |
| GNL-RPT-016 | Close status and checklist | Is the period ready to close, and who owns each task? | One row per close task | Ledger, period, close run | Sequence, task, category, owner role, dependency, status, blocking flag, gate type, gate result, completed by, completed at, evidence | Tasks complete, blocking tasks open, gates passed or failed. Drill-down to gate evidence and reconciliation reports. |
| GNL-RPT-017 | Multi-book comparison | Where do two books differ, and why? | One row per account | Primary ledger, child ledger, period, rate type | Account, primary balance, child balance, child translated, difference, explanation source, status | Difference totals by explanation category; `Reconciled` only when every difference is explained. Drill-down to adjustment journals. |

Report rules:

- Reports read posted journals and locked opening balances only. A draft or rejected journal never
  appears.
- Statistical lines appear only when the report explicitly requests them and never change a total.
- Every report shows the ledger, functional currency, and period or as-of date it was run for.
- Drill-down is always available from a statement row to the trial balance and from a balance to the
  journal and the source document reference.
- Reports for a permanently closed period are reproducible from stored data without recalculation under
  changed configuration; statement definitions are versioned for this reason.

## 9. Controls, Audit, and Compliance

### 9.1 Segregation of Duties

| Capability pair | Why it must be separated |
|---|---|
| Prepare a manual journal / approve the same journal | Prevents an actor from creating and authorizing an accounting entry alone. |
| Approve a manual journal / post the same journal | Prevents a single actor from completing the full maker-checker cycle. |
| Prepare journals / hold period reopen authority | Prevents an actor from reopening a period to hide or insert an entry. |
| Maintain the chart of accounts or purpose mappings / prepare journals | Prevents self-serving configuration that redirects balances. |
| Maintain an allocation rule / approve its run | Prevents a rule author from redistributing costs without review. |
| Maintain or activate a budget / approve an override above tolerance | Prevents budget author from authorizing own overspend. |
| Prepare the close or final adjusting journal / sign off the close | Prevents self-certification of the close. |
| Hold control-account posting authority / certify the subledger reconciliation | Prevents an actor from adjusting a control account and certifying the result. |
| Administer roles and configuration / hold any posting or approval role | Prevents a configuration actor from granting themselves posting authority. |

### 9.2 Approval Matrix

| Action | Amount or condition | Required approval |
|---|---|---|
| Manual journal | Below 1,000.00 USD equivalent | No approval; system step recorded. |
| Manual journal | 1,000.00 to 9,999.99 USD equivalent | General Ledger Supervisor. |
| Manual journal | 10,000.00 to 99,999.99 USD equivalent | Financial Controller. |
| Manual journal | 100,000.00 USD equivalent or more | Financial Controller and CFO (two steps). |
| Any journal to a control account or to `SUSPENSE` | Any amount | Financial Controller, with reason code. |
| Prior-period adjustment | Any amount | Financial Controller or CFO, with reason code. |
| Reclassification | Any amount | Financial Controller when above the manual-journal threshold. |
| Period reopen | `SoftClosed` period | Financial Controller. |
| Period reopen | `Closed` or signed-off period | Financial Controller and CFO. |
| Allocation run | Pool of 50,000.00 USD equivalent or more | Financial Controller review before posting. |
| Budget override | Between available budget and the commitment ceiling | Financial Controller, recorded on the commitment. |
| Close sign-off | Any period | Financial Controller; CFO for year-end. |
| Year-end close | Any fiscal year | CFO. |

Approval amounts are compared in the ledger's functional currency at the posting-date rate. A delegate
may act only when delegation is recorded and has not expired; delegation never overrides segregation of
duties.

### 9.3 Audit Trail

The following are immutable after the event and retained as evidence: posted journals and lines; the
approval steps with actor, role, timestamp, and decision; reversal links and reason codes; period status
changes with actor, prior status, new status, and reopen reason; close run checklist snapshots, gate
results, and sign-off; year-end run computations and the retained-earnings roll-forward; allocation run
shares and residual; schedule installments and terminations; budget approvals and overrides; source
event identifiers and payload hashes; and the certification record used for each reconciliation gate.

The audit trail records actor, role, timestamp, action, object, before and after summary, and reason for
every controlled action (GNL-BR-136). Internal and external auditors hold read-only access to journals,
approvals, reopen evidence, reconciliations, and statements for the audit period. Access to the audit
trail is itself recorded.

### 9.4 Reconciliation and Period Controls

| Reconciliation | Frequency | Tolerance | Break handling |
|---|---|---|---|
| `AP_TRADE` control balance versus ACP certified open-item total | Every period close and on demand | Zero; a documented rounding difference is permitted only with controller approval | Investigate, correct in ACP, resubmit the certification, re-evaluate the gate. |
| `AR_TRADE` control balance versus ACR certified total | Every period close and on demand | Zero | As ACP. |
| `BANK_MAIN` and `CASH_MAIN` versus bank and cash reconciliation | Every period close | Zero at sign-off; unresolved items aged | Carry reconciling items with aging; escalate items older than the configured age. |
| `ASSET_COST` and `ACCUMULATED_DEPRECIATION` versus asset register | Every period close | Zero | Correct through FAS transfer or adjustment journal. |
| `PDC_RECEIVED_CLEARING`, `PDC_ISSUED_CLEARING`, `PDC_CHEQUE_IN_HAND`, and `PDC_DISHONOURED` versus cheque register | Every period close | Zero | Investigate cheque status; correct the register. |
| `PAYROLL_*` liabilities versus payroll run and payments | Every payroll run and period close | Zero | Hold or correct the next run. |
| FX revaluation journals versus the MCR run | Every revaluation run | Zero | Re-run or post a correcting journal. |
| Source-event count versus posted journal count | Every period close | Zero | Replay missing events; investigate duplicates and rejections. |

Period controls: a period accepts postings only in `Open`, or in `SoftClosed` with adjustment authority.
`Future` periods are opened in date order only after the prior period is at least `SoftClosed`.
`PermanentlyClosed` is terminal. Reopen requires authority, reason, and evidence, is limited to the
configured window, and is reported in the close status report. The close gate enforcement mode decides
whether a failed gate blocks sign-off or only warns; production configuration uses `BLOCK` for control
reconciliations.

### 9.5 Compliance and Retention

- The accounting basis of each ledger is stated (`IFRS`, `LOCAL_GAAP`, `TAX`, `MANAGEMENT`, `OTHER`) and
  governs which statement definitions and adjustment books apply. Jurisdiction-specific statutory
  formats are configuration, not universal rules.
- Retention of journals, approvals, period status history, reconciliations, and statements follows the
  configured statutory period per jurisdiction. A default of seven years after the end of the fiscal
  year applies where no stricter local rule is configured; jurisdictions with a longer requirement
  override it by configuration.
- A legal hold suspends deletion for the held objects regardless of the retention period.
- Statements issued for a closed period are reproducible from stored data for the retention period, even
  if the chart or definitions later change.
- Audit access is granted for the audit period and recorded; access ends when the audit engagement
  closes or the access period expires.
- Prior-period corrections and restatements are disclosed separately from the current-year result, with
  the reason code, the affected prior period, and the approval evidence retained.

## 10. Configuration Parameters

Configuration is business policy. Each parameter has a scope (enterprise, legal entity, ledger, or
journal source) and takes effect as stated. A change is recorded in the audit trail with actor, prior
value, new value, and effective date.

| ID | Parameter | Type | Default | Allowed values | Scope | Business effect | Effective |
|---|---|---|---|---|---|---|---|
| GNL-CFG-001 | Allow foreign-currency journals | bool | `false` in standalone; `true` when MCR is present | true/false | Ledger | When false, only functional-currency journals are accepted; a foreign journal is rejected with GNL-E-012. | Immediately; existing journals unaffected. |
| GNL-CFG-002 | Required rate type and maximum rate age | object | `{rate_type: SPOT, max_age_days: 2}` | Any rate type; 0 to 30 days | Ledger | Selects the rate used to validate a foreign-currency journal and how old a rate may be. A manual rate beyond the age is rejected. | Immediately. |
| GNL-CFG-003 | Manual journal approval threshold | money | 1,000.00 USD equivalent | 0 to 1,000,000.00 | Ledger | Journals at or above the threshold require approval; below it a system approval step is recorded. | From the next journal submitted. |
| GNL-CFG-004 | Approval matrix by entry type and amount band | policy | Four bands per §9.2 | Any ordered set of bands and roles | Ledger | Determines which roles must approve which journal. | From the next submission; journals already submitted keep their routed steps. |
| GNL-CFG-005 | Journal number sequence | string pattern | `JE-{YYYY}-{NNNNNN}` | Pattern with year and sequence tokens | Ledger | Business number assigned to journals; reset policy is annual or never. | From the next posted journal; numbers are never reused. |
| GNL-CFG-006 | Default reversal rule | enum | `NEXT_PERIOD` | `SAME_PERIOD`, `NEXT_PERIOD`, `SPECIFIED_DATE` | Ledger or source | Selects the reversal date when the journal does not specify one. | From the next reversal. |
| GNL-CFG-007 | Rounding residual policy | enum | `ROUNDING_ACCOUNT` | `ROUNDING_ACCOUNT`, `LARGEST_LINE` | Ledger | Determines whether a conversion residual posts to the rounding account or to the largest debit line. | From the next conversion. |
| GNL-CFG-008 | Reopen window and authority | object | `{max_days_after_close: 5, roles: [Financial Controller, Chief Financial Officer]}` | 0 to 30 days; role list | Ledger | Sets how long after close a period may be reopened and who may reopen it. | Immediately. |
| GNL-CFG-009 | Adjustment period enabled | bool | `true` | true/false | Ledger / calendar | Enables period 13 and year-end adjustment postings. | From the next fiscal year generated. |
| GNL-CFG-010 | Close gate enforcement | enum | `BLOCK` | `BLOCK`, `WARN` | Ledger | A failed control reconciliation blocks sign-off, or only warns. Production uses `BLOCK`. | From the next gate evaluation. |
| GNL-CFG-011 | Subledger reconciliation tolerance | money | 0.00 | 0.00 to 1,000.00 | Ledger and purpose | Maximum difference accepted as reconciled between a control account and its certification. | From the next certification. |
| GNL-CFG-012 | Recurring missed-run policy | enum | `CATCH_UP` | `CATCH_UP`, `SKIP`, `BLOCK` | Ledger | Controls what happens when scheduled occurrences were missed. | From the next generation run. |
| GNL-CFG-013 | Allocation residual method | enum | `LARGEST_TARGET` | `LARGEST_TARGET`, `LAST_TARGET`, `ROUNDING_ACCOUNT` | Ledger | Determines where the rounding residual of an allocation goes. | From the next allocation run. |
| GNL-CFG-014 | Reciprocal convergence tolerance and iteration limit | object | `{tolerance: 0.01, max_iterations: 50}` | Tolerance 0.001 to 1.00; 5 to 500 iterations | Ledger | A reciprocal allocation must converge within these limits or fail. | From the next run. |
| GNL-CFG-015 | Budget control mode | enum | `BLOCK` | `OFF`, `WARN`, `BLOCK` | Budget version | Whether budget availability blocks, warns, or is not checked. | At version activation. |
| GNL-CFG-016 | Budget tolerance percent | decimal(5,2) | 0.00 | 0.00 to 20.00 | Budget version | Percentage above available budget that may be committed with override authority. | At version activation. |
| GNL-CFG-017 | Intercompany matching tolerance | money | 0.00 | 0.00 to 10,000.00 | Ledger pair | Maximum difference accepted when matching due-to and due-from. | From the next match. |
| GNL-CFG-018 | Intercompany elimination mode | enum | `MANUAL` | `AUTO`, `MANUAL` | Ledger pair | Whether elimination journals are generated automatically for matched pairs at close or prepared by the controller. | From the next close. |
| GNL-CFG-019 | Deferral spreading basis | enum | `EQUAL_MONTHS` | `EQUAL_MONTHS`, `ACTUAL_DAYS` | Ledger | Default method for spreading prepaid expense and deferred revenue. | From the next schedule. |
| GNL-CFG-020 | Statutory retention period | int (years) | 7 | 5 to 20, by jurisdiction | Legal entity | How long accounting records are retained; a legal hold overrides deletion. | Immediately for new records; existing records keep the longer of the old and new period. |

## 11. Edge Cases and Error Handling

| Case | Behaviour |
|---|---|
| A journal is approved and the period closes before posting | Posting is rejected with GNL-E-009; the journal remains `Approved` and can be re-dated with approval, or reversed and re-entered in an open period. |
| A reversal date falls in a closed period | `SAME_PERIOD` falls back to the next open date; `SPECIFIED_DATE` is rejected with GNL-E-009 and the actor must choose an open date. |
| A zero-amount or single-line journal | Rejected with GNL-E-001. A journal must have at least one debit and one credit. |
| A negative amount on a line | Rejected with GNL-E-001; the line must use the opposite side instead. |
| A journal containing only statistical lines | Rejected with GNL-E-001; statistical lines must accompany at least one financial line. |
| Posting date equals a period start or end | The date belongs to the period whose range contains it inclusively; no ambiguity is permitted at period boundaries. |
| A backdated journal into an open prior period | Accepted; the period and all later opening balances are recalculated from posted journals, and reports for later periods reflect the change. |
| A backdated journal into a prior fiscal year that is still open | Accepted only when the prior year is not permanently closed; comparatives are restated from stored balances and the adjustment is reported. |
| Two reopen cycles on the same period | Each reopen requires fresh evidence; `reopen_count` increases and the close status report shows every cycle. |
| A year-end run while a prior year is reopened | Blocked with GNL-E-026 until the prior year is closed again. |
| A currency with zero minor units (JPY) | Conversion rounds to whole units; a residual smaller than one unit is posted to `ROUNDING` when non-zero. |
| A negative allocation pool (revenue distribution) | Shares keep their sign; debits and credits reverse sides; the journal still balances and the pool clears to zero. |
| A posted allocation run whose target set later changes | The posted run is unaffected; a new rule version and a new run are required, after reversing the prior run. |
| A schedule total not divisible by the installment count | The final installment absorbs the rounding difference so the total is exact. |
| An intercompany pair in different functional currencies | The difference caused by translation is classified as an FX difference by MCR, not as an intercompany break; the pair matches in transaction currency. |
| A manual journal to a control account with authority but wrong control movement | Rejected with GNL-E-006 before the authority is considered. |
| Opening balances that do not balance | Activation is blocked with GNL-E-001; the difference must be corrected before the ledger is used. |
| A source rejected for a closed period after the subledger already marked its document posted | The subledger must unpost the document; GNL reports the rejection in the reconciliation break list until it is resolved. |
| A rate published after a journal posted | The posted journal keeps its snapshotted rate; later rate changes do not rewrite it. |
| A dimension value archived after use | Existing postings keep the value; new postings are rejected with GNL-E-008. |
| A close task reopened after sign-off | The close run returns to `Reopened`; the period is reopened with authority, and a new sign-off is required. |

## 12. Assumptions and Open Questions

### 12.1 Assumptions

1. A legal entity has one functional currency for a given ledger and does not change it after the first
   posting.
2. Period status is maintained per ledger; two ledgers of the same legal entity may have different open
   periods.
3. Account purposes are the only stable interface between a posting source and the chart of accounts;
   sources never send account codes that GNL must interpret differently by ledger.
4. A source event produces at most one journal per ledger. A correction in the source is a new source
   event.
5. Approvals are captured as evidence in GNL; the approval routing mechanism is out of scope.
6. Statutory statement formats and tax filing are configuration or external processes.
7. Consolidation begins where GNL ends: GNL eliminates matched intercompany balances and unrealised
   margin, and a separate consolidation process consumes the result.

### 12.2 Open Questions

| ID | Question | Impact | Suggested resolution |
|---|---|---|---|
| GNL-OQ-001 | Should a conversion residual post to the `ROUNDING` account or to the largest line by default? | Affects where small differences accumulate and how reporting explains them. | Keep `ROUNDING_ACCOUNT` as the default for auditability; review after the first multi-currency close. |
| GNL-OQ-002 | Should statistical-only journals (for example headcount or floor area) be allowed as journals, or only as dimension attributes? | Affects driver maintenance for allocations and the meaning of "journal". | Model statistical quantities as line attributes and reject statistical-only journals; revisit if management reporting needs memo journals. |
| GNL-OQ-003 | Should any role be allowed to post manually to a control account? | A manual control posting can hide a reconciliation break. | Restrict to the Financial Controller with reason code and a mandatory reconciliation note; consider removing the ability entirely. |
| GNL-OQ-004 | Should reciprocal allocations be solved simultaneously or iteratively? | Affects reproducibility and audit explanation of shares. | Use the simultaneous solution when the relationship matrix is available and iterative refinement otherwise; record the method and delta on the run. |
| GNL-OQ-005 | What statutory retention period applies where no local rule is configured? | Affects deletion and legal hold behaviour. | Default to seven years after fiscal year end, with jurisdiction overrides; confirm with legal counsel per deployment. |
| GNL-OQ-006 | Should a fiscal calendar support one or two adjustment periods? | Affects year-end flexibility and period numbering. | Support up to two and default to one; review with the first statutory audit. |

## 13. Sources and Derivation Notes

### 13.1 Public Sources Consulted

| # | Source | Publisher | URL | Accessed | What it informed |
|---|---|---|---|---|---|
| S1 | General ledger home page (Dynamics 365 Finance documentation) | Microsoft Learn | https://learn.microsoft.com/en-us/dynamics365/finance/general-ledger/general-ledger | 2026-12-06 | The ledger as a register of debit and credit entries classified by chart of accounts; fixed versus variable allocations; year-end closing transactions; dimensions and account balances. |
| S2 | Main account types (Dynamics 365 Finance documentation) | Microsoft Learn | https://learn.microsoft.com/en-us/dynamics365/finance/general-ledger/main-account-types | 2026-12-06 | Account types (profit and loss, revenue, expense, balance sheet, asset, liability, equity) and the rule that profit-and-loss accounts determine the year-end result. |
| S3 | IAS 1 Presentation of Financial Statements | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-1-presentation-of-financial-statements/ | 2026-12-06 | Complete set of financial statements, comparative amounts, structure of the statement of financial position, and the statement of changes in equity. |
| S4 | IAS 7 Statement of Cash Flows | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-7-statement-of-cash-flows/ | 2026-12-06 | Operating, investing, and financing classification and the indirect method of deriving operating cash flow. |
| S5 | IAS 8 Basis of Preparation of Financial Statements | IFRS Foundation | https://www.ifrs.org/issued-standards/list-of-standards/ias-8-basis-of-preparation-of-financial-statements/ | 2026-12-06 | Prior-period errors, retrospective correction, and the distinction between policy changes, estimate changes, and error corrections. |

No source code, repository, database schema, or vendor internal design document was used. Sources were
read for terminology and common business practice; every requirement in this specification is the
project's own business analysis.

### 13.2 Derivation Notes

- **(S)** The characterization of the ledger as a register of debit and credit entries classified by a
  chart of accounts, and the distinction between fixed and variable allocations (S1).
- **(S)** The account-type set and the rule that profit-and-loss accounts produce the year-end result
  (S2).
- **(S)** The required statement set, comparatives, and the equity statement (S3); the indirect cash-flow
  method and activity classification (S4); retrospective correction of prior-period errors (S5).
- **(D)** The four-state-plus-permanent period lifecycle, the adjustment period, reopen windows, and the
  evidence requirements are the project's design, informed by common close practice.
- **(D)** The journal envelope, account-purpose catalogue, control-movement declaration, idempotency by
  source event, and partial-batch semantics are the project's interface design.
- **(D)** The allocation methods, residual assignment, and reciprocal convergence approach are the
  project's business analysis of cost-allocation practice.
- **(D)** The retained-earnings roll-forward formula and its worked example are the project's derivation
  from the statement-of-changes-in-equity requirement; the specific amounts are illustrative.
- **(D)** The approval matrix amounts, tolerances, and retention defaults are illustrative policy values,
  intended to be configured per deployment and jurisdiction.
- **(D)** Multi-book derivation modes, book-difference explanation categories, and reconciliation gates
  are the project's design for parallel ledgers and subledger control.

## Appendix A. Requirement Index

| ID | Title | Priority | Section |
|---|---|---|---|
| GNL-FR-001 | Create a ledger | Must | 3.1 |
| GNL-FR-002 | Maintain parallel ledgers for different accounting bases | Must | 3.1 |
| GNL-FR-003 | Control ledger activation and suspension | Must | 3.1 |
| GNL-FR-004 | Load and post opening balances | Must | 3.1 |
| GNL-FR-005 | Maintain the chart of accounts | Must | 3.2 |
| GNL-FR-006 | Enforce account posting attributes | Must | 3.2 |
| GNL-FR-007 | Map account purposes to accounts and designate control accounts | Must | 3.2 |
| GNL-FR-008 | Maintain dimensions and dimension values | Must | 3.2 |
| GNL-FR-009 | Enforce dimension requirements per account | Must | 3.2 |
| GNL-FR-010 | Define fiscal calendars and generate periods | Must | 3.3 |
| GNL-FR-011 | Control period status and the posting gate | Must | 3.3 |
| GNL-FR-012 | Reopen a closed period with authority and evidence | Must | 3.3 |
| GNL-FR-013 | Maintain adjustment periods | Should | 3.3 |
| GNL-FR-014 | Capture a manual journal | Must | 3.4 |
| GNL-FR-015 | Approve a manual journal under the approval matrix | Must | 3.4 |
| GNL-FR-016 | Post a manual journal | Must | 3.4 |
| GNL-FR-017 | Reverse a posted journal | Must | 3.4 |
| GNL-FR-018 | Maintain and use journal templates | Should | 3.4 |
| GNL-FR-019 | Accept a single inbound journal | Must | 3.5 |
| GNL-FR-020 | Accept a batch with per-journal results | Must | 3.5 |
| GNL-FR-021 | Replay a source event idempotently | Must | 3.5 |
| GNL-FR-022 | Reconcile subledger source events to posted journals | Must | 3.5 |
| GNL-FR-023 | Define a recurring journal | Must | 3.6 |
| GNL-FR-024 | Generate recurring journal occurrences with missed-run handling | Must | 3.6 |
| GNL-FR-025 | Change, suspend, or end a recurring journal | Should | 3.6 |
| GNL-FR-026 | Define an allocation rule | Must | 3.7 |
| GNL-FR-027 | Run fixed-percentage and driver-based allocations | Must | 3.7 |
| GNL-FR-028 | Run step-down and reciprocal allocations | Should | 3.7 |
| GNL-FR-029 | Review, post, and reverse an allocation run | Must | 3.7 |
| GNL-FR-030 | Create an accrual or deferral schedule | Must | 3.8 |
| GNL-FR-031 | Generate and reverse schedule installments | Must | 3.8 |
| GNL-FR-032 | Terminate or adjust a schedule early | Should | 3.8 |
| GNL-FR-033 | Post a balanced intercompany journal | Must | 3.9 |
| GNL-FR-034 | Match intercompany due-to and due-from balances | Must | 3.9 |
| GNL-FR-035 | Eliminate intercompany balances and unrealised margin | Must | 3.9 |
| GNL-FR-036 | Settle an intercompany balance | Should | 3.9 |
| GNL-FR-037 | Post a reclassification journal | Must | 3.10 |
| GNL-FR-038 | Correct a prior-period error | Must | 3.10 |
| GNL-FR-039 | Maintain a close checklist with dependencies and owners | Must | 3.11 |
| GNL-FR-040 | Enforce subledger reconciliation gates before close | Must | 3.11 |
| GNL-FR-041 | Clear suspense and clearing accounts before close | Should | 3.11 |
| GNL-FR-042 | Execute close, sign off, and lock the period | Must | 3.11 |
| GNL-FR-043 | Run year-end close and roll retained earnings | Must | 3.12 |
| GNL-FR-044 | Generate opening balances for the next fiscal year | Must | 3.12 |
| GNL-FR-045 | Handle fiscal-year change and comparatives | Should | 3.12 |
| GNL-FR-046 | Produce a trial balance and ledger detail | Must | 3.13 |
| GNL-FR-047 | Produce a balance sheet and income statement from statement definitions | Must | 3.13 |
| GNL-FR-048 | Produce the statement of changes in equity and the indirect cash flow statement | Must | 3.13 |
| GNL-FR-049 | Maintain budget versions and budget lines | Must | 3.14 |
| GNL-FR-050 | Check budget availability and manage commitments | Must | 3.14 |
| GNL-FR-051 | Post GAAP adjustment journals in a parallel ledger | Must | 3.15 |
| GNL-FR-052 | Derive a secondary ledger from a primary ledger | Should | 3.15 |
| GNL-FR-053 | Reconcile and report book differences | Must | 3.15 |
| GNL-FR-054 | Protect posted journals and retain audit evidence | Must | 3.16 |
| GNL-FR-055 | Enforce segregation of duties and ledger authority | Must | 3.16 |

## Appendix B. Glossary

| Term | Definition |
|---|---|
| Account | A posting destination within a chart of accounts, identified by an immutable code. |
| Account balance | The derived opening, movement, and closing amounts of an account for a period. |
| Account purpose | A stable business role mapped by configuration to an account in each ledger. |
| Accounting basis | The framework a ledger is kept under: IFRS, local GAAP, tax, management, or other. |
| Accounting period | A dated posting window within a fiscal year with a controlled status. |
| Accrual | Recognition of an expense or revenue before the related document exists or is received. |
| Adjustment period | An additional period after the last normal period, used for year-end adjustments. |
| Allocation | Distribution of a pool of cost or revenue to targets by percentage, driver, or service relationship. |
| Allocation run | One execution of an allocation rule for a period, with shares, residual, and journal. |
| Audit trail | The recorded history of who did what, when, and why for controlled actions. |
| Backdated journal | A journal whose posting date falls in an earlier, still-open period. |
| Balance sheet | A statement of assets, liabilities, and equity at a date. |
| Budget commitment | A reservation of budget for expected or committed expenditure. |
| Chart of accounts | The structured set of accounts used by one or more ledgers. |
| Close run | A controlled execution of the period-end checklist for a ledger and period. |
| Closing entry | The year-end journal that transfers profit-and-loss balances to the current-year result. |
| Control account | An account whose balance must agree with a subledger or register. |
| Current-year result | The equity account holding the current fiscal year's profit or loss until transfer. |
| Deferral | A prepayment or advance receipt held in the balance sheet and released over time. |
| Derivation mode | How a child ledger receives entries: copy of parent postings, or adjustments only. |
| Dimension | An analytical axis attached to journal lines, such as cost centre or project. |
| Document date | The business date of the underlying document. |
| Driver | A statistical quantity used to apportion a pool, such as headcount or floor area. |
| Elimination | A group-level journal removing intercompany balances and unrealised margin. |
| Entry type | The business category of a journal, such as standard, accrual, or year-end. |
| Fiscal calendar | The definition of fiscal years and periods for a ledger. |
| Functional currency | The currency in which a ledger keeps its books and in which journals balance. |
| Intercompany pair | The two sides of a transaction between legal entities, tracked for matching and elimination. |
| Journal entry | A balanced set of debit and credit lines posted to one ledger on one date. |
| Journal line | One debit or credit to one account with dimensions and optional attributes. |
| Journal source | The registered origin of journals, with its allowed purposes and control requirements. |
| Opening balance | A locked balance-sheet balance at the start of a fiscal year. |
| Period gate | The rule set that decides whether a period accepts a given entry type and authority. |
| Posting date | The accounting date that selects the period. |
| Prior-period adjustment | A correction of a material error from a prior fiscal year, posted to retained earnings. |
| Reclassification | A journal moving an amount between accounts or dimensions without changing profit. |
| Reciprocal allocation | Allocation between service centres that serve each other, solved simultaneously or iteratively. |
| Recurring journal | A template that generates journals on a schedule. |
| Residual | The difference between a pool or total and the sum of its rounded shares or installments. |
| Retained earnings | The equity account accumulating prior-year results, adjustments, transfers, and dividends. |
| Revaluation | Recognition of unrealized exchange differences on open monetary items, owned by MultiCurrency. |
| Reversal | A new journal mirroring a posted journal with debit and credit exchanged. |
| Segregation of duties | The rule that incompatible steps of a control are performed by different actors. |
| Source event | The business event in a posting source that produces exactly one journal per ledger. |
| Statement definition | A configured set of rows and columns producing a financial statement from balances. |
| Statistical line | A journal line carrying a quantity and no financial amount. |
| Step-down allocation | Sequential allocation of service-centre pools in a fixed order. |
| Subledger | A subsidiary ledger (ACP, ACR, CSB, FAS, PYR, PDC) whose balances are controlled by GNL accounts. |
| Suspense account | An account holding amounts awaiting identification or correction before close. |
| Transaction currency | The currency of the underlying document. |
| Translation | Conversion of a whole set of financial statements into another currency, owned by MultiCurrency. |
| Trial balance | The list of accounts with opening, debit, credit, and closing balances proving that debits equal credits. |
| Year-end run | The controlled close of a fiscal year, including closing entries and carry-forward. |

## Appendix C. Standalone Build Checklist

A team implementing GNL alone can build and accept the module with the following kit. No other module
specification or implementation is required.

1. **Configuration seed:** one legal entity, one primary ledger in a single currency, a chart of
   accounts with at least the account types in §2.1, one fiscal calendar with 12 normal periods and one
   adjustment period, and mappings for every purpose in §7.6.3 that the implementation uses.
2. **Purpose mappings:** at minimum `RETAINED_EARNINGS`, `CURRENT_YEAR_RESULT`, `ROUNDING`, `SUSPENSE`,
   `ACCRUAL_LIABILITY`, `PREPAID_EXPENSE`, `DEFERRED_REVENUE`, `ALLOCATION_POOL`, and the two
   intercompany purposes, so that every GNL template in §7.6.6 can execute.
3. **Journal entry and validation:** capture, submit, approve, post, reverse per §3.4 and GNL-ALG-001,
   with the error catalog of §4.4.
4. **Period engine:** period generation, status transitions, posting gate, and reopen evidence per
   §3.3 and GNL-SM-002.
5. **Posted journal, line, and balance storage:** sufficient to reproduce the trial balance of
   GNL-CALC-001 exactly.
6. **Recurring engine:** definition, generation, missed-run policies, and idempotency per GNL-ALG-003.
7. **Allocation engine:** fixed percentage, driver, step-down, and reciprocal per GNL-ALG-004 and
   GNL-ALG-005, with residual assignment.
8. **Schedule engine:** installment spreading, generation, auto-reversal, termination per GNL-ALG-006.
9. **Intercompany:** pair posting, matching, elimination, settlement per §3.9 and GNL-ALG-007.
10. **Close:** checklist, gates, sign-off, period lock per §3.11 and GNL-ALG-012.
11. **Year-end:** closing, transfer, roll-forward, opening balances per §3.12 and GNL-ALG-008.
12. **Reporting:** trial balance, ledger detail, balance sheet, income statement, equity statement,
    indirect cash flow per §8 and the worked examples of §4.2.
13. **Budget control:** version, lines, commitments, availability per §3.14 and GNL-ALG-009.
14. **Controls:** approval matrix, SoD checks, immutability, audit trail per §9.
15. **Stubs:** a subledger journal feeder that sends the envelope of §7.6.1, a control-certification
    sender per EXT-GNL-ACP-03, and a rate/period inquiry per EXT-GNL-ACP-02, so that the contract scenarios
    of §7.8 can execute without any peer module.
16. **Acceptance evidence:** the worked examples in §4.2, §5, and §7 must reproduce the stated numbers
    exactly, including the 900,000.00 USD trial balance, the 100,000.00 USD allocation with its 0.01 USD
    residual, and the 265,000.00 USD closing retained earnings.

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

**Global data in this module:** no owned global entity; currency and country references are read-only global data.

Every other entity is tenant-scoped: `tenant_id UUID NOT NULL`, primary key `(tenant_id, id)`, and
every natural unique key begins with `tenant_id`. Composite foreign keys include `tenant_id`, and
tenant-scoped indexes lead with it. No cross-tenant reference is permitted.

Where an event or interface payload example in the main sections omits `tenant_id`, the common
envelope carries it; the envelope field is mandatory even when the illustrative payload is shortened.

Representative natural keys (entity definitions remain authoritative):

| Entity / record | Natural unique key |
|---|---|
| JournalEntry | `(tenant_id, ledger_id, journal_number); unique source event (tenant_id, ledger_id, source_event_id)` |
| Account | `(tenant_id, chart_of_accounts_id, account_code)` |
| AccountingPeriod | `(tenant_id, ledger_id, fiscal_year, period_number)` |
| AllocationRule | `(tenant_id, ledger_id, rule_code, effective_from)` |
| RecurringJournal | `(tenant_id, ledger_id, template_code)` |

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

